# Official `rfc1867.phpt` target identity

These are the official PHP session `rfc1867.phpt` runs for the current `patch-2-1` files. The 5.4.45 and 5.5.38 runs were performed in Ubuntu 24.04 Docker on a Windows host on 2026-12-04. Their console output identifies the CLI test harness. The 5.6.40 c03 run was performed on server 118 on 2026-12-01; its output identifies both the CLI runner and the CGI request target.

| PHP | Current patch SHA-256 | Result | Log |
| --- | --- | --- | --- |
| 5.4.45 | `d6d43b28a7404a290c37b4afe6b2c84f27254dfab7b02f95c15a116d91ccecbc` | 1/1 PASS | [PHPT log](5.4.45/official-rfc1867-phpt.log) |
| 5.5.38 | `eb0cf3c63c2f1cf65bc6b2498696907d07d754703e8698df7f79aa11d6d9afed` | 1/1 PASS | [PHPT log](5.5.38/official-rfc1867-phpt.log) |
| 5.6.40 | `80c4f07aa9120c3ad5ed766247e54cf812d4a9d13c585a8b2d0d7e7f334e9d45` | 1/1 PASS, CGI request target | [PHPT log](5.6.40/official-rfc1867-phpt.log) |

The SAPI-specific [test summary](test-results-summary.json) records the other three test categories. PHPT results are recorded once per version, not replicated into MOD/FPM/CGI folders.
