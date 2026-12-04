#!/usr/bin/env python3
"""Upload a prepared dummy file and inspect PHP session upload progress locally."""
from __future__ import annotations

import argparse
import hashlib
import http.client
import re
import socket
import sys
import tempfile
import threading
import time
import uuid
from pathlib import Path

PROBE_BYTES = b'<?php\n/* PHP 5.0-compatible functional upload and session probe. */\nheader(\'Content-Type: text/plain; charset=UTF-8\');\n$mode = isset($_GET[\'mode\']) ? $_GET[\'mode\'] : \'\';\n$session_name = session_name();\n$progress_name = ini_get(\'session.upload_progress.name\');\n$progress_prefix = ini_get(\'session.upload_progress.prefix\');\n\nif ($mode == \'init\') {\n    if (!session_start()) {\n        echo "session_start=failed\\n";\n        exit;\n    }\n    $_SESSION[\'php2shell_lab_marker\'] = \'ready\';\n    echo \'php_version=\', PHP_VERSION, "\\n";\n    echo \'guard_loaded=\', (extension_loaded(\'hp_uploadprogress_guard\') || extension_loaded(\'rfc1867_guard\') || extension_loaded(\'php_rfc1867_guard\')) ? \'yes\' : \'no\', "\\n";\n    echo \'session_start=ok\', "\\n";\n    echo \'session_id=\', session_id(), "\\n";\n    echo \'session_name=\', $session_name, "\\n";\n    echo \'save_handler=\', session_module_name(), "\\n";\n    echo \'save_path=\', session_save_path(), "\\n";\n    echo \'progress_enabled=\', ini_get(\'session.upload_progress.enabled\'), "\\n";\n    echo \'progress_cleanup=\', ini_get(\'session.upload_progress.cleanup\'), "\\n";\n    echo \'progress_name=\', $progress_name, "\\n";\n    echo \'progress_prefix=\', $progress_prefix, "\\n";\n    echo \'progress_freq=\', ini_get(\'session.upload_progress.freq\'), "\\n";\n    echo \'progress_min_freq=\', ini_get(\'session.upload_progress.min_freq\'), "\\n";\n    echo \'post_max_size=\', ini_get(\'post_max_size\'), "\\n";\n    echo \'upload_max_filesize=\', ini_get(\'upload_max_filesize\'), "\\n";\n    session_write_close();\n    exit;\n}\n\nif ($mode == \'upload\') {\n    $session_ok = session_start();\n    echo \'php_version=\', PHP_VERSION, "\\n";\n    echo \'session_start=\', $session_ok ? \'ok\' : \'failed\', "\\n";\n    echo \'session_id=\', session_id(), "\\n";\n    echo \'session_roundtrip=\', ($session_ok && isset($_SESSION[\'php2shell_lab_marker\']) &&\n        $_SESSION[\'php2shell_lab_marker\'] == \'ready\') ? \'ok\' : \'failed\', "\\n";\n    echo \'form_note=\', isset($_POST[\'note\']) ? $_POST[\'note\'] : \'\', "\\n";\n    if (isset($_FILES[\'dummy\'])) {\n        $file = $_FILES[\'dummy\'];\n        echo "file_present=yes\\n";\n        echo \'upload_error=\', $file[\'error\'], "\\n";\n        echo \'upload_size=\', $file[\'size\'], "\\n";\n        $uploaded = $file[\'error\'] == 0 && is_uploaded_file($file[\'tmp_name\']);\n        echo \'is_uploaded_file=\', $uploaded ? \'yes\' : \'no\', "\\n";\n        echo \'file_md5=\', $uploaded ? md5_file($file[\'tmp_name\']) : \'\', "\\n";\n        echo \'upload_temp_removed=\', $uploaded && unlink($file[\'tmp_name\']) && !file_exists($file[\'tmp_name\']) ? \'yes\' : \'no\', "\\n";\n    } else {\n        echo "file_present=no\\n";\n    }\n    $token = isset($_POST[$progress_name]) ? $_POST[$progress_name] : \'\';\n    $key = $progress_prefix . $token;\n    echo \'progress_token_present=\', $token != \'\' ? \'yes\' : \'no\', "\\n";\n    echo \'progress_key_after=\', ($token != \'\' && isset($_SESSION[$key])) ? \'present\' : \'absent\', "\\n";\n    session_write_close();\n    exit;\n}\n\nif ($mode == \'cleanup\') {\n    $ok = session_start();\n    if ($ok && isset($_SESSION[\'php2shell_lab_marker\']) && $_SESSION[\'php2shell_lab_marker\'] == \'ready\') {\n        $_SESSION = array(); echo \'test_session_removed=\', session_destroy() ? \'yes\' : \'no\', "\\n";\n    } else { echo "test_session_removed=no\\n"; }\n    exit;\n}\n\nheader(\'HTTP/1.1 400 Bad Request\');\necho "unsupported_mode\\n";\n'
PROBE_NAME = "__php2shell_multipart_probe_" + hashlib.sha256(PROBE_BYTES).hexdigest()[:12] + ".php"
SIZE = 1024 * 1024
PATTERN = b"PHP2Shell multipart function test\n"

def selected_config(port: int, work_root: Path | None, httpd_conf: Path | None) -> Path:
    if httpd_conf is not None:
        configs = [httpd_conf]
    else:
        roots = [work_root] if work_root else [*Path.cwd().parents, Path.cwd(),
                                                 *Path(__file__).resolve().parents]
        configs = sorted({config.resolve() for root in roots if root is not None
                          for config in (root / "labs").glob("*/conf/httpd.conf")})
    matches = []
    for config in configs:
        content = config.read_text(encoding="utf-8", errors="replace")
        match = re.search(r"(?m)^\s*Listen\s+([^\s#]+)", content)
        if match and match.group(1).rsplit(":", 1)[-1] == str(port):
            matches.append(config)
    if len(matches) != 1:
        raise RuntimeError(f"expected one Apache config for port {port}, found {len(matches)}; "
                           "pass --httpd-conf or --webroot")
    return matches[0]


def fixture_bytes(size=SIZE) -> bytes:
    return (PATTERN * (size // len(PATTERN) + 1))[:size]


def sample_size(info):
    limits = [8 * 1024 * 1024]
    for key in ('upload_max_filesize', 'post_max_size'):
        raw = info.get(key, '').strip()
        match = re.fullmatch(r'(\d+)\s*([KMG]?)', raw, re.I)
        if not match: raise ValueError('Cannot read upload limit: ' + key + '=' + raw)
        value = int(match[1]) * (1024 ** ('KMG'.find(match[2].upper()) + 1) if match[2] else 1)
        if value: limits.append(value - (65536 if key == 'post_max_size' else 0))
    size = min(limits)
    if size < 8192: raise ValueError('Upload limit too small for progress fixture')
    return size


def install_probe(port: int, work_root: Path | None, httpd_conf: Path | None,
                  webroot: Path | None) -> Path:
    if webroot is None:
        config = selected_config(port, work_root, httpd_conf)
        content = config.read_text(encoding="utf-8", errors="replace")
        match = re.search(r'(?m)^\s*DocumentRoot\s+(?:"([^"]+)"|(\S+))', content)
        if not match:
            raise RuntimeError(f"DocumentRoot missing from {config}; pass --webroot")
        webroot = Path(match.group(1) or match.group(2))
    if not webroot.is_dir():
        raise RuntimeError(f"DocumentRoot does not exist: {webroot}")
    target = webroot / PROBE_NAME
    payload = PROBE_BYTES
    if target.exists():
        if target.read_bytes() != payload:
            raise RuntimeError(f"Existing probe differs; inspect it before replacing: {target}")
    else:
        target.write_bytes(payload)
        target.chmod(0o644)
    print(f"PROBE_READY path={target} sha256={hashlib.sha256(payload).hexdigest()}", flush=True)
    return target


def request(port: int, path: str, cookie: str = "") -> tuple[int, dict[str, str]]:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        headers = {"Cookie": cookie} if cookie else {}
        connection.request("GET", path, headers=headers)
        response = connection.getresponse()
        data = response.read(8192).decode("utf-8", "replace")
        return response.status, parse_lines(data)
    finally:
        connection.close()


def parse_lines(data: str) -> dict[str, str]:
    parsed: dict[str, str] = {}
    for line in data.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            parsed[key.strip()] = value.strip()
    return parsed


def session_file(info: dict[str, str]) -> Path | None:
    if info.get("save_handler") != "files":
        return None
    sid = info.get("session_id", "")
    if not re.fullmatch(r"[A-Za-z0-9,-]{8,128}", sid):
        return None
    save_path = info.get("save_path", "")
    directory = save_path.rsplit(";", 1)[-1] if save_path else "/tmp"
    if not directory.startswith("/"):
        return None
    return Path(directory) / ("sess_" + sid)


def monitor_progress(path: Path | None, key: str, stop: threading.Event,
                     samples: list[int]) -> None:
    marker = key.encode("ascii", "replace")
    while not stop.is_set():
        if path is not None:
            try:
                data = path.read_bytes()
                if marker in data:
                    match = re.search(rb'bytes_processed.{0,35}?i:(\d+)', data)
                    if match:
                        value = int(match.group(1))
                        if not samples or samples[-1] != value:
                            samples.append(value)
                            print(f'UPLOAD_SERVER_PROGRESS bytes_processed={value}', flush=True)
                    elif not samples:
                        samples.append(0)
            except (OSError, ValueError):
                pass
        stop.wait(0.01)


def upload(port: int, info: dict[str, str], fixture: bytes) -> tuple[int, dict[str, str], list[int], str, Path | None]:
    sid = info["session_id"]
    session_name = info["session_name"]
    progress_name = info.get("progress_name") or "PHP_SESSION_UPLOAD_PROGRESS"
    progress_prefix = info.get("progress_prefix") or "upload_progress_"
    token = uuid.uuid4().hex
    boundary = "php2shell-lab-" + uuid.uuid4().hex
    prefix = (
        f'--{boundary}\r\nContent-Disposition: form-data; name="{progress_name}"\r\n\r\n{token}\r\n'
        f'--{boundary}\r\nContent-Disposition: form-data; name="note"\r\n\r\nlab-upload\r\n'
        f'--{boundary}\r\nContent-Disposition: form-data; name="dummy"; filename="dummy-upload.bin"\r\n'
        'Content-Type: application/octet-stream\r\n\r\n'
    ).encode("ascii")
    suffix = f"\r\n--{boundary}--\r\n".encode("ascii")
    path = session_file(info)
    samples: list[int] = []
    stop = threading.Event()
    watcher = threading.Thread(target=monitor_progress,
                               args=(path, progress_prefix + token, stop, samples), daemon=True)
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    started = time.monotonic()
    watcher.start()
    try:
        connection.putrequest("POST", f"/{PROBE_NAME}?mode=upload")
        connection.putheader("Content-Type", f"multipart/form-data; boundary={boundary}")
        connection.putheader("Content-Length", str(len(prefix) + len(fixture) + len(suffix)))
        connection.putheader("Cookie", f"{session_name}={sid}")
        connection.endheaders()
        connection.send(prefix)
        chunk_size = max(8192, (len(fixture) + 95) // 96)
        for offset in range(0, len(fixture), chunk_size):
            connection.send(fixture[offset:offset + chunk_size])
            sent = min(offset + chunk_size, len(fixture))
            print(f'UPLOAD_TRANSFER sent={sent} total={len(fixture)} percent={sent * 100 / len(fixture):.1f}', flush=True)
            time.sleep(0.125)
        connection.send(suffix)
        response = connection.getresponse()
        body = response.read(8192).decode("utf-8", "replace")
        print(f"UPLOAD_HTTP={response.status} elapsed_ms={round((time.monotonic() - started) * 1000)}", flush=True)
        return response.status, parse_lines(body), samples, token, path
    finally:
        stop.set()
        watcher.join(timeout=1)
        connection.close()


def _run_test(port: int, folder: Path, context: dict, work_root: Path | None,
              httpd_conf: Path | None, webroot: Path | None) -> str:
    with socket.create_connection(("127.0.0.1", port), timeout=2):
        pass
    print(f"TARGET=http://127.0.0.1:{port}/", flush=True)
    install_probe(port, work_root, httpd_conf, webroot)
    status, info = request(port, f"/{PROBE_NAME}?mode=init")
    context['info'] = info
    print(f"INIT_HTTP={status} php={info.get('php_version', 'unknown')} session={info.get('session_start', 'unknown')}", flush=True)
    print(f"SESSION id={info.get('session_id', '')} name={info.get('session_name', '')} handler={info.get('save_handler', '')} path={info.get('save_path', '') or '/tmp'}", flush=True)
    print(f"UPLOAD_PROGRESS_CONFIG enabled={info.get('progress_enabled', '') or 'unavailable'} cleanup={info.get('progress_cleanup', '') or 'unavailable'} name={info.get('progress_name', '') or 'unavailable'} freq={info.get('progress_freq', '') or 'unavailable'} min_freq={info.get('progress_min_freq', '') or 'unavailable'}", flush=True)
    if status != 200 or info.get("session_start") != "ok" or not info.get("session_id") or not info.get("session_name"):
        print("FAIL reason=session_initialization", flush=True)
        return 'FAIL'
    fixture = fixture_bytes(sample_size(info))
    fixture_path = folder / 'dummy-upload.bin'
    fixture_path.write_bytes(fixture)
    print(f"DUMMY_FILE_READY path={fixture_path} size={len(fixture)} sha256={hashlib.sha256(fixture).hexdigest()}", flush=True)
    status, result, samples, token, path = upload(port, info, fixture)
    file_ok = (status == 200 and result.get("file_present") == "yes" and
               result.get("upload_error") == "0" and result.get("is_uploaded_file") == "yes" and
               result.get("upload_size") == str(len(fixture)) and
               result.get("file_md5") == hashlib.md5(fixture).hexdigest() and
               result.get("form_note") == "lab-upload")
    session_ok = (result.get("session_start") == "ok" and
                  result.get("session_id") == info["session_id"] and
                  result.get("session_roundtrip") == "ok")
    progress_on = info.get("progress_enabled", "").lower() in {"1", "on", "yes", "true"}
    progress_ok = progress_on and any(value > 0 for value in samples)
    expected_disabled = (info.get("guard_loaded") == "yes" and not samples and
                         path is not None and path.is_file() and path.stat().st_size > 0)
    cleanup_on = info.get("progress_cleanup", "").lower() in {"1", "on", "yes", "true"}
    file_key_absent = path is None or not path.exists() or (info.get("progress_prefix", "upload_progress_") + token).encode() not in path.read_bytes()
    cleanup_ok = not progress_on or not cleanup_on or (result.get("progress_token_present") == "yes" and
                                                        result.get("progress_key_after") == "absent" and file_key_absent)
    cleanup_status = ("NOT_APPLICABLE" if not progress_on else "DISABLED" if not cleanup_on else
                      "PASS" if cleanup_ok else "FAIL")
    print(f"FILE_UPLOAD={'PASS' if file_ok else 'FAIL'} size={result.get('upload_size', 'missing')} md5={result.get('file_md5', 'missing')}", flush=True)
    print(f"SESSION_ROUNDTRIP={'PASS' if session_ok else 'FAIL'} returned_id={result.get('session_id', 'missing')}", flush=True)
    print(f"UPLOAD_PROGRESS={'PASS' if progress_ok else 'EXPECTED_DISABLED' if expected_disabled else 'NOT_OBSERVED'} samples={len(samples)} first={samples[0] if samples else 'none'} last={samples[-1] if samples else 'none'}", flush=True)
    print(f"PROGRESS_CLEANUP={cleanup_status} after={result.get('progress_key_after', 'unknown')}", flush=True)
    temp_removed = result.get('upload_temp_removed') == 'yes'
    print(f"UPLOAD_TEMP_CLEANUP={'PASS' if temp_removed else 'FAIL'}", flush=True)
    return "FAIL" if not (file_ok and session_ok and cleanup_ok and temp_removed) else "PASS" if progress_ok or expected_disabled else "INCOMPLETE"


def run_test(port: int, work_root: Path | None = None,
             httpd_conf: Path | None = None, webroot: Path | None = None) -> int:
    context = {}; outcome = 'FAIL'; session_clean = True
    try:
        with tempfile.TemporaryDirectory(prefix='php-multipart-sample-') as directory:
            try:
                outcome = _run_test(port, Path(directory), context, work_root, httpd_conf, webroot)
            finally:
                info = context.get('info', {})
                if info.get('session_id') and info.get('session_name'):
                    try:
                        code, cleaned = request(port, f'/{PROBE_NAME}?mode=cleanup', f"{info['session_name']}={info['session_id']}")
                        path = session_file(info)
                        session_clean = code == 200 and cleaned.get('test_session_removed') == 'yes' and (path is None or not path.exists())
                    except (OSError, http.client.HTTPException): session_clean = False
                    print('TEST_SESSION_CLEANUP=' + ('PASS' if session_clean else 'FAIL'), flush=True)
    finally:
        if 'directory' in locals():
            print('SAMPLE_CLEANUP=' + ('PASS' if not Path(directory).exists() else 'FAIL') + ' path=' + directory, flush=True)
    if not session_clean: outcome = 'FAIL'
    print('RESULT=' + outcome, flush=True)
    return 0 if outcome == 'PASS' else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="PHP multipart and session test by lab port")
    parser.add_argument("port", nargs="?", type=int)
    parser.add_argument("--port", dest="flag_port", type=int)
    parser.add_argument("--work-root", type=Path, help="root containing labs/*/conf/httpd.conf")
    parser.add_argument("--httpd-conf", type=Path, help="selected Apache configuration")
    parser.add_argument("--webroot", type=Path, help="PHP DocumentRoot; bypass config discovery")
    args = parser.parse_args()
    port = args.flag_port if args.flag_port is not None else args.port
    if port is None:
        parser.error("provide a port, for example: multipart_port.py 22215")
    return run_test(port, args.work_root, args.httpd_conf, args.webroot)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError, http.client.HTTPException) as error:
        print(f"ERROR: {error}", file=sys.stderr, flush=True)
        raise SystemExit(2)
