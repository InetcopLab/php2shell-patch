# CGI target identity in the official PHPT runs

The official `rfc1867.phpt` runner used a separate PHP CLI executable to drive each test and a PHP CGI executable to handle the request. The retained console logs print an older CGI installation path containing `before-asan`. That path name alone is misleading: the run's recorded `inputs.sha256` assigns the following hashes to the CGI executable, and each equals the patched CGI binary hash in `test-results-summary.json`.

| PHP | CGI executable SHA-256 in PHPT run | Patched CGI SHA-256 in results summary | Match |
| --- | --- | --- | --- |
| 5.4.45 | `31a307d28cdbe1172f325f0abeee64f0af4e4a683ef3ee57dc59456cb9036ba4` | `31a307d28cdbe1172f325f0abeee64f0af4e4a683ef3ee57dc59456cb9036ba4` | Yes |
| 5.5.38 | `f016789e3b7836b0d9faa8deaaf6e24fd9c8eeb9856abd5671a7125500e45763` | `f016789e3b7836b0d9faa8deaaf6e24fd9c8eeb9856abd5671a7125500e45763` | Yes |
| 5.6.40 | `96c789a21ae4e9f80977eed6aaa758e9cd9b1b0e4a7d7f3bff8d5c46b1c61b2d` | `96c789a21ae4e9f80977eed6aaa758e9cd9b1b0e4a7d7f3bff8d5c46b1c61b2d` | Yes |

The corresponding [5.4.45](5.4.45/official-rfc1867-phpt.log), [5.5.38](5.5.38/official-rfc1867-phpt.log), and [5.6.40](5.6.40/official-rfc1867-phpt.log) logs each report one `rfc1867.phpt` PASS. This attestation compares recorded hashes; it does not substitute for a fresh, controlled test.
