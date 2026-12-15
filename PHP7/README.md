# PHP2Shell backport patch for PHP 7

[한국어](README-ko.md) | English

### Vulnerability summary

PHP2Shell is associated with a use-after-free condition that can occur across PHP requests. \
If request initialization stops because memory is exhausted while parsing a multipart body, or upload progress state is not cleaned up properly,
a later request may reference freed request memory.
The related security advisories are [CVE-2026-109618](https://github.com/php/php-src/security/advisories/GHSA-w8hw-w9fx-j79w) and [CVE-2026-109619](https://github.com/php/php-src/security/advisories/GHSA-6wmf-4rv5-p3rp).

---

This document presents PHP2Shell backport patch and validation records for PHP 7.\
AI generated the PHP 7.3.33 patch. The files for 7.0.33, 7.1.33, 7.2.34, and 7.4.33 were prepared from it by adjusting each version's code context.\
The patches are experimental and are not official PHP releases or vendor security updates.\
**Validation results and the scope of testing are documented below.**

---

### AI generation and responsibility

> ⚠️ **Warning**
>
> **The party applying a patch is responsible for the risks of its use and the outcome of deployment.** PHP 7.0–7.4 are end-of-life releases. AI-generated code may contain defects or miss vulnerable paths. Test results apply only to the specified builds and inputs.
> Complete remediation of [CVE-2026-109618](https://github.com/php/php-src/security/advisories/GHSA-w8hw-w9fx-j79w) and [CVE-2026-109619](https://github.com/php/php-src/security/advisories/GHSA-6wmf-4rv5-p3rp), compatibility with other configurations, and future security support are not guaranteed. Before deployment, review the diff against the target source and extensions, back up the environment, and retest.

---

### Patch files

The patch files in this section target only the following five versions. Each file is a cumulative patch for unmodified source of the matching version.

| Target PHP version | Patch file | Notes |
| --- | --- | --- |
| PHP 7.0.33 | [`php-7.0.33-php2shell.patch`](patches/php-7.0.33-php2shell.patch) | Adapted older session/parser context while preserving the public unserializer structure; includes post-upload session cleanup |
| PHP 7.1.33 | [`php-7.1.33-php2shell.patch`](patches/php-7.1.33-php2shell.patch) | Adapted session INI restoration and older `php`/`php_binary` reader context |
| PHP 7.2.34 | [`php-7.2.34-php2shell.patch`](patches/php-7.2.34-php2shell.patch) | Adapted session module selection and serializer entry handling |
| PHP 7.3.33 | [`php-7.3.33-php2shell.patch`](patches/php-7.3.33-php2shell.patch) | AI-generated reference patch |
| PHP 7.4.33 | [`php-7.4.33-php2shell.patch`](patches/php-7.4.33-php2shell.patch) | Adapted the existing date post-deactivation hook and unserializer context |

File SHA-256 hashes are listed in [SHA256SUMS.txt](SHA256SUMS.txt).

---

### Applying a patch

Follow these steps in an unmodified PHP source tree of the matching version.

1. Check whether the patch applies with `git apply --check`.
2. Apply it with `git apply`.
3. Build for the SAPI you use.
4. Verify that the running service loads the new module or executable.

The following example covers the patch application steps for PHP 7.0.33. Set `PATCH_REPO` to the path of your checkout. The whitespace options accommodate line endings in the official 7.0.33 source archive.

```sh
cd php-7.0.33
PATCH_REPO=/absolute/path/to/php2shell-patch/PHP7
git apply --check --ignore-space-change --whitespace=nowarn "$PATCH_REPO/patches/php-7.0.33-php2shell.patch"
git apply --ignore-space-change --whitespace=nowarn "$PATCH_REPO/patches/php-7.0.33-php2shell.patch"
```

---

### Validation record

The validation environment and records are as follows.

- **Build environment:** Ubuntu 22.04.5 x86_64
- **Build artifacts:** Apache mod_php, FPM, CGI, and CLI for each PHP version, built with AddressSanitizer (ASan); web inputs were run through web SAPIs
- **Compiler flags:** `-O1 -g -fno-omit-frame-pointer -fsanitize=address` (some builds used `-g3`)
- **ASan check:** Build records verify the `__asan_init` symbol and ASan runtime linkage
- **Runtime:** Isolated web services with one request worker
- **Results:** [Validation results summary (JSON)](evidence/test-results-summary.json) and [per-version records](evidence/)

#### Source archives by version

The SHA-256 hashes of the PHP source archives before patching are listed below.

| PHP source archive | SHA-256 |
| --- | --- |
| `php-7.0.33.tar.xz` | `ab8c5be6e32b1f8d032909dedaaaa4bbb1a209e519abb01a52ce3914f9a13d96` |
| `php-7.1.33.tar.xz` | `bd7c0a9bd5433289ee01fd440af3715309faf583f75832b64fe169c100d52968` |
| `php-7.2.34.tar.xz` | `409e11bc6a2c18707dfc44bc61c820ddfd81e17481470f3405ee7822d8379903` |
| `php-7.3.33.tar.xz` | `166eaccde933381da9516a2b70ad0f447d7cec4b603d07b9a916032b215b90cc` |
| `php-7.4.33.tar.xz` | `924846abf93bc613815c55dd3f5809377813ac62a9ec4eb3778675b82a27b927` |

#### Attack blocking

| PHP | Patch status | SAPI tested | Upload/session inputs | ASan reports | Object callbacks after upload |
| --- | --- | --- | --- | --- | --- |
| 7.0.33 | Patched | mod, fpm, cgi | 441/441 PASS | 0 | mod and fpm, 0/2 each |
| 7.1.33 | Patched | mod, fpm, cgi | 441/441 PASS | 0 | 0/2 |
| 7.2.34 | Patched | mod, fpm, cgi | 441/441 PASS | 0 | 0/2 |
| 7.3.33 | Patched | mod, fpm, cgi | 441/441 PASS | 0 | 0/2 |
| 7.4.33 | Patched | mod, fpm, cgi | 433/433 PASS | 0 | 0/2 |

#### Functionality

| PHP | Patch status | SAPI tested | Multipart upload and session | Progress and cancel | Official `rfc1867.phpt` |
| --- | --- | --- | --- | --- | --- |
| 7.0.33 | Patched | mod, fpm, cgi | Normal functionality confirmed | mod and fpm, 2/2 each | PASS |
| 7.1.33 | Patched | mod, fpm, cgi | Normal functionality confirmed | mod and fpm, 2/2 each | PASS |
| 7.2.34 | Patched | mod, fpm, cgi | Normal functionality confirmed | mod and fpm, 2/2 each | PASS |
| 7.3.33 | Patched | mod, fpm, cgi | Normal functionality confirmed | mod and fpm, 2/2 each | PASS |
| 7.4.33 | Patched | mod, fpm, cgi | Normal functionality confirmed | mod and fpm, 2/2 each | PASS |

The functional inputs include progress cleanup, repeat uploads, session value preservation, and cancellation. The official `rfc1867.phpt` is included in the unmodified PHP source and was run with the CLI build.

---

### Test tools and evidence

#### Test tools

| Tool | Location | Description |
| --- | --- | --- |
| Original full exploit-chain PoC | [78ResearchLab repository](https://github.com/78ResearchLab/PHP2Shell-Full-Chain-Exploit) | Tool provided by 78ResearchLab |
| Patch package checker | [check-patches.py](tools/check-patches.py) | Verifies SHA-256 hashes and optionally checks patch applicability |
| Official RFC1867 PHPT | PHP source `ext/session/tests/rfc1867.phpt`: [7.0.33](https://github.com/php/php-src/blob/php-7.0.33/ext/session/tests/rfc1867.phpt), [7.1.33](https://github.com/php/php-src/blob/php-7.1.33/ext/session/tests/rfc1867.phpt), [7.2.34](https://github.com/php/php-src/blob/php-7.2.34/ext/session/tests/rfc1867.phpt), [7.3.33](https://github.com/php/php-src/blob/php-7.3.33/ext/session/tests/rfc1867.phpt), [7.4.33](https://github.com/php/php-src/blob/php-7.4.33/ext/session/tests/rfc1867.phpt) | Test supplied by PHP. |

#### Evidence

| Material | Location | Description |
| --- | --- | --- |
| Patched build records | [Per-version evidence folder](evidence/) | `evidence/<version>/<SAPI>/` contains test verdict JSON |
| Upload state and cancellation results | [7.0.33 mod_php](evidence/7.0.33/MOD/post-upload-object-callback.json), [version folders](evidence/) | Object callback and progress/cancel observations |
| Validation summary | [JSON summary](evidence/test-results-summary.json) | Five-version results and their scope |
