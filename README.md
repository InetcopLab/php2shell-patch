# PHP2Shell backport patch

[한국어](README-ko.md) | English

This repository provides PHP2Shell backport patches and validation records for PHP 5 and PHP 7.\
We used AI to generate the patches, drawing on recent upstream PHP fixes and existing community backports.\
The [PHP 5 guide](PHP5/README.md) and [PHP 7 guide](PHP7/README.md) explain how to apply each patch and what we tested.

---

### AI generation and responsibility

> ⚠️ **Warning**
>
> **The party applying a patch is responsible for the risks of its use and the outcome of deployment.** AI-generated code may contain defects or miss vulnerable paths. Test results apply only to the specified builds and inputs. They do not guarantee complete remediation of [CVE-2026-109618](https://github.com/php/php-src/security/advisories/GHSA-w8hw-w9fx-j79w) and [CVE-2026-109619](https://github.com/php/php-src/security/advisories/GHSA-6wmf-4rv5-p3rp), compatibility with other configurations, or future security support. Before deployment, review the diff against the target source and extensions, back up the environment, and validate it again.

---

### Vulnerability summary

PHP2Shell concerns a use-after-free condition that can occur across PHP requests. \
If request initialization stops because of an out-of-memory condition while parsing a multipart body, or upload-progress state is not cleaned up properly, a later request may reference freed request memory.
The related security advisories are [CVE-2026-109618](https://github.com/php/php-src/security/advisories/GHSA-w8hw-w9fx-j79w) and [CVE-2026-109619](https://github.com/php/php-src/security/advisories/GHSA-6wmf-4rv5-p3rp).

| Item | Summary |
| --- | --- |
| Weakness | Use-after-free, CWE-416 |
| Impact | Remote code execution under exploitable conditions |
| Upstream fixed releases | PHP 8.2.35, 8.3.36, 8.4.27, 8.5.12 |

### Affected versions

| PHP branch | Affected upstream releases | First fixed upstream release |
| --- | --- | --- |
| 8.5 | Through 8.5.11 | 8.5.12 |
| 8.4 | Through 8.4.26 | 8.4.27 |
| 8.3 | Through 8.3.35 | 8.3.36 |
| 8.2 | Through 8.2.34 | 8.2.35 |
| 5.4–8.1 | Older unsupported branches | No new upstream release |

### Available patches by PHP version

| PHP version | Availability | Last updated (YYYY-MM-DD) | Patch file and validation records |
| --- | --- | --- | --- |
| 5.4.45 | Available | 2026-12-03 | [Patch file](PHP5/patches/php-5.4.45-php2shell.patch) · [Validation logs](PHP5/evidence/5.4.45/) |
| 5.5.38 | Available | 2026-12-03 | [Patch file](PHP5/patches/php-5.5.38-php2shell.patch) · [Validation logs](PHP5/evidence/5.5.38/) |
| 5.6.40 | Available | 2026-12-03 | [Patch file](PHP5/patches/php-5.6.40-php2shell.patch) · [Validation logs](PHP5/evidence/5.6.40/) |
| 7.0.33 | Available | 2026-12-14 | [Patch file](PHP7/patches/php-7.0.33-php2shell.patch) · [Validation records](PHP7/evidence/) |
| 7.1.33 | Available | 2026-12-14 | [Patch file](PHP7/patches/php-7.1.33-php2shell.patch) · [Validation records](PHP7/evidence/) |
| 7.2.34 | Available | 2026-12-14 | [Patch file](PHP7/patches/php-7.2.34-php2shell.patch) · [Validation records](PHP7/evidence/) |
| 7.3.33 | Available | 2026-12-14 | [Patch file](PHP7/patches/php-7.3.33-php2shell.patch) · [Validation records](PHP7/evidence/) |
| 7.4.33 | Available | 2026-12-14 | [Patch file](PHP7/patches/php-7.4.33-php2shell.patch) · [Validation records](PHP7/evidence/) |

### Patch feedback

Please share feedback on these patches through [GitHub Issues](https://github.com/InetcopLab/php2shell-patch/issues).
