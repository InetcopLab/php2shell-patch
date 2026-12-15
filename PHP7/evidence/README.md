# PHP 7 validation records

| Material | Location | Contents |
| --- | --- | --- |
| Overall test results | [test-results-summary.json](test-results-summary.json) | Patch hashes, upload/session results, post-upload object callback checks, progress/cancel checks, and PHPT totals for five versions |
| PHP 7.0.33 | [7.0.33/](7.0.33/) | Final patched-build summary, SAPI verdicts, and separate post-upload callback observations |
| PHP 7.1.33 | [7.1.33/](7.1.33/) | Patched-build summary and SAPI verdicts |
| PHP 7.2.34 | [7.2.34/](7.2.34/) | Patched-build summary and SAPI verdicts |
| PHP 7.3.33 | [7.3.33/](7.3.33/) | Patched-build summary and SAPI verdicts |
| PHP 7.4.33 | [7.4.33/](7.4.33/) | Patched-build summary and SAPI verdicts |

Each version has `summary.json`, `official-phpt-summary.txt`, and `MOD/`, `FPM/`, and `CGI/` folders. The SAPI folders contain case-level verdicts; mod_php and FPM also contain the combined progress/cancel result. PHP 7.0.33 additionally has the post-upload object callback result in both SAPI folders.

These publication records retain the observed counts and outcomes. Local server paths and internal run labels were omitted from the original test output when preparing this repository.
