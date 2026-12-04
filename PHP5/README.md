# PHP2Shell backport patch candidates for PHP 5

[한국어](README-ko.md) | English

### Vulnerability summary

PHP2Shell is associated with a use-after-free condition that can occur across PHP requests. \
If request initialization stops because memory is exhausted while parsing a multipart body, or upload progress state is not cleaned up properly,
a later request may reference freed request memory.
The related security advisories are [CVE-2026-109618](https://github.com/php/php-src/security/advisories/GHSA-w8hw-w9fx-j79w) and [CVE-2026-109619](https://github.com/php/php-src/security/advisories/GHSA-6wmf-4rv5-p3rp).

---

This document presents PHP2Shell backport patch candidates and validation records for PHP 5.\
AI generated the PHP 5.6.40 patch candidate using recent PHP fixes and external backports as references. The patch files for PHP 5.5.38 and 5.4.45 were prepared from it.\
The patch candidates are experimental and are not official PHP releases or vendor security updates.\
**Validation results and the scope of testing are documented below.**

---

### AI generation and responsibility

> ⚠️ **Warning**
>
> **The party applying a patch is responsible for the risks of its use and the outcome of deployment.** PHP 5.4–5.6 are end-of-life releases. AI-generated code may contain defects or miss vulnerable paths. Test results apply only to the specified builds and inputs.
> Complete remediation of [CVE-2026-109618](https://github.com/php/php-src/security/advisories/GHSA-w8hw-w9fx-j79w) and [CVE-2026-109619](https://github.com/php/php-src/security/advisories/GHSA-6wmf-4rv5-p3rp), compatibility with other configurations, and future security support are not guaranteed. Before deployment, review the diff against the target source and extensions, back up the environment, and retest.

---

### Patch files

The patch files in this section target only the following three versions.

| Target PHP version | Patch file | Notes |
| --- | --- | --- |
| PHP 5.6.40 | [`php-5.6.40-php2shell.patch`](patches/php-5.6.40-php2shell.patch) | AI-generated patch candidate |
| PHP 5.5.38 | [`php-5.5.38-php2shell.patch`](patches/php-5.5.38-php2shell.patch) | Identical to the PHP 5.6.40 patch file |
| PHP 5.4.45 | [`php-5.4.45-php2shell.patch`](patches/php-5.4.45-php2shell.patch) | Adjusted the RSHUTDOWN hunk position and `mod_user_names` context from the PHP 5.6.40 patch file |

File SHA-256 hashes are listed in [SHA256SUMS.txt](SHA256SUMS.txt).

---

### Applying a patch

Follow these steps in an unmodified PHP source tree of the matching version.

1. Check whether the patch applies with `patch --dry-run --fuzz=0`.
2. Apply it with `patch --fuzz=0`.
3. Build for the SAPI you use.
4. Verify that the running service loads the new module or executable.

The following example covers the patch application steps for PHP 5.6.40. Set `PATCH_REPO` to the path of your checkout.

```sh
cd php-5.6.40
PATCH_REPO=/absolute/path/to/labs-work/php2shell/PHP5
patch --dry-run --fuzz=0 -p1 < "$PATCH_REPO/patches/php-5.6.40-php2shell.patch"
patch --fuzz=0 -p1 < "$PATCH_REPO/patches/php-5.6.40-php2shell.patch"
```

---

### Validation record

The validation environment and records are as follows.

- **Build environment:** Ubuntu 14.04 x86_64
- **Build artifacts:** Apache mod_php, FPM, and CGI for each PHP version, built with AddressSanitizer (ASan)
- **Compiler flags:** `-O1 -g -fsanitize=address -fno-omit-frame-pointer`
- **ASan check:** All nine binaries loaded `libasan.so.0` and exposed the `__asan_init` symbol
- **Runtime:** One request worker
- **Results:** [Validation results summary (JSON)](evidence/test-results-summary.json) and [per-version logs](evidence/)

#### Source archives by version

The SHA-256 hashes of the PHP source archives before patching are listed below.

| PHP source archive | SHA-256 |
| --- | --- |
| `php-5.4.45.tar.gz` | `25bc4723955f4e352935258002af14a14a9810b491a19400d76fcdfa9d04b28f` |
| `php-5.5.38.tar.xz` | `cb527c44b48343c8557fe2446464ff1d4695155a95601083e5d1f175df95580f` |
| `php-5.6.40.tar.xz` | `1369a51eee3995d7fbd1c5342e5cc917760e276d561595b6052b21ace2656d1c` |

#### Attack blocking

| PHP | Patch status | SAPI tested | 78ResearchLab PoC | Post-RINIT probe |
| --- | --- | --- | --- | --- |
| 5.6.40 | Unpatched | mod, fpm, cgi | ASan logs generated | ASan logs generated |
| 5.6.40 | Patched | mod, fpm, cgi | No ASan logs generated | No ASan logs generated |
| 5.5.38 | Patched | mod, fpm, cgi | No ASan logs generated | No ASan logs generated |
| 5.4.45 | Patched | mod, fpm, cgi | No ASan logs generated | No ASan logs generated |

#### Functionality

| PHP | Patch status | SAPI tested | Multipart upload and session | RFC1867 input replay | Official `rfc1867.phpt` |
| --- | --- | --- | --- | --- | --- |
| 5.6.40 | Unpatched | mod, fpm, cgi | Normal functionality confirmed | Normal functionality confirmed | Normal functionality confirmed |
| 5.6.40 | Patched | mod, fpm, cgi | Normal functionality confirmed | Normal functionality confirmed | Normal functionality confirmed |
| 5.5.38 | Patched | mod, fpm, cgi | Normal functionality confirmed | Normal functionality confirmed | Normal functionality confirmed |
| 5.4.45 | Patched | mod, fpm, cgi | Normal functionality confirmed | Normal functionality confirmed | Normal functionality confirmed |

The official `rfc1867.phpt` is a PHP-provided test run with CGI. See the [PHPT overview](https://wiki.php.net/qa/testfesttalk).

---

### Test tools and evidence

#### Test tools

| Tool | Location | Description |
| --- | --- | --- |
| Original full exploit-chain PoC | [78ResearchLab repository](https://github.com/78ResearchLab/PHP2Shell-Full-Chain-Exploit) | Tool provided by 78ResearchLab to demonstrate the vulnerability. |
| Post-RINIT probe | [Python runner](tools/test-post-rinit-uaf.py), [PHP template](tools/post-rinit-uaf-probe.php.in) | Probe written for this project. |
| Upload functionality probe | [multipart_port.py](tools/multipart_port.py) | Functionality probe written for this project. |
| Official RFC1867 PHPT | PHP source `rfc1867.phpt`: [5.4.45](https://github.com/php/php-src/blob/PHP-5.4.45/ext/session/tests/rfc1867.phpt), [5.5.38](https://github.com/php/php-src/blob/PHP-5.5.38/ext/session/tests/rfc1867.phpt), [5.6.40](https://github.com/php/php-src/blob/PHP-5.6.40/ext/session/tests/rfc1867.phpt) | Test provided by PHP. |

#### Evidence

| Material | Location | Description |
| --- | --- | --- |
| Patched build logs | [Per-version evidence folder](evidence/) | Results of the tests above are in `evidence/<version>/<SAPI>/`. |
| Unpatched build ASan logs | [PHP 5.6.40 reference](evidence/5.6.40-unpatched-reference/) | |
