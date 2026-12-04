# PHP2Shell PHP 5 백포트 패치 후보

한국어 | [English](README.md)

### 취약점 요약

PHP2Shell은 PHP 요청 사이에서 발생할 수 있는 Use-After-Free 문제와 관련됩니다. \
multipart 본문을 파싱하던 중 메모리 부족으로 요청 초기화가 중단되거나 업로드 진행 상태가 제대로 정리되지 않으면, 
이후 요청이 해제된 요청 메모리를 참조할 수 있습니다. 
관련 보안 권고는 [CVE-2026-109618](https://github.com/php/php-src/security/advisories/GHSA-w8hw-w9fx-j79w)과 [CVE-2026-109619](https://github.com/php/php-src/security/advisories/GHSA-6wmf-4rv5-p3rp)입니다.

---

이 문서에는 PHP 5용 PHP2Shell 백포트 패치 후보와 검증 기록을 정리했습니다.\
AI는 최신 PHP 수정과 외부 백포트 자료를 참고해 PHP 5.6.40 패치 후보를 생성했습니다. 5.5.38과 5.4.45용 패치 파일은 이를 바탕으로 준비했습니다.\
패치 후보는 실험 단계에 있으며, PHP 프로젝트의 공식 릴리스나 공급업체의 보안 업데이트가 아닙니다.\
**검증 결과와 시험 범위는 아래에서 확인할 수 있습니다.**

---

### AI 생성 및 책임 고지

> ⚠️ **경고**
>
> **패치 사용에 따른 위험과 배포 결과에 대한 책임은 패치를 적용하는 측에 있습니다.** PHP 5.4–5.6은 지원이 종료된 버전입니다. AI가 생성한 코드에는 결함이 있거나 일부 취약 경로가 누락될 수 있습니다. 시험 결과는 명시한 빌드와 입력에만 해당합니다.
> [CVE-2026-109618](https://github.com/php/php-src/security/advisories/GHSA-w8hw-w9fx-j79w)과 [CVE-2026-109619](https://github.com/php/php-src/security/advisories/GHSA-6wmf-4rv5-p3rp)의 완전한 해결이나 다른 구성과의 호환성, 향후 보안 지원을 보증하지 않습니다. 배포하기 전에 대상 소스와 확장을 기준으로 diff를 검토하고, 환경을 백업한 뒤 다시 검증하세요.

---

### 패치 파일

이 절의 패치 파일은 다음 세 버전만을 대상으로 합니다.

| 대상 PHP 버전 | 패치 파일 | 비고 |
| --- | --- | --- |
| PHP 5.6.40 | [`php-5.6.40-php2shell.patch`](patches/php-5.6.40-php2shell.patch) | AI가 생성한 패치 후보 |
| PHP 5.5.38 | [`php-5.5.38-php2shell.patch`](patches/php-5.5.38-php2shell.patch) | 5.6.40용 패치 파일과 동일한 내용 |
| PHP 5.4.45 | [`php-5.4.45-php2shell.patch`](patches/php-5.4.45-php2shell.patch) | 5.6.40용 패치 파일에서 RSHUTDOWN hunk 위치와 `mod_user_names` 문맥 조정 |

파일별 SHA-256은 [SHA256SUMS.txt](SHA256SUMS.txt)에서 확인할 수 있습니다.

---

### 패치 적용

수정되지 않은 PHP 소스에 다음 순서로 적용할 수 있습니다.

1. `patch --dry-run --fuzz=0`으로 패치 적용 가능 여부를 확인합니다.
2. `patch --fuzz=0`으로 패치를 적용합니다.
3. 사용 중인 SAPI에 맞춰 빌드합니다.
4. 실제 서비스가 새 모듈 또는 실행 파일을 로드하는지 확인합니다.

다음은 위의 단계 중 PHP 5.6.40의 패치 적용까지의 예시 입니다. `PATCH_REPO`에는 체크아웃한 디렉터리의 경로를 지정합니다.

```sh
cd php-5.6.40
PATCH_REPO=/absolute/path/to/labs-work/php2shell/PHP5
patch --dry-run --fuzz=0 -p1 < "$PATCH_REPO/patches/php-5.6.40-php2shell.patch"
patch --fuzz=0 -p1 < "$PATCH_REPO/patches/php-5.6.40-php2shell.patch"
```

---

### 검증 기록

검증 환경과 기록은 다음과 같습니다.
- **빌드 환경:** Ubuntu 14.04 x86_64
- **빌드 결과물:** 각 PHP 버전별 Apache mod_php, FPM, CGI를 AddressSanitizer(ASan)를 적용해 빌드
- **컴파일 옵션:** `-O1 -g -fsanitize=address -fno-omit-frame-pointer`
- **ASan 확인:** 바이너리 9개 모두에서 `libasan.so.0`이 로드되고 `__asan_init` 심볼이 있음을 확인
- **실행 조건:** 요청 처리 워커를 1개로 설정
- **결과:** [검증 결과 요약(JSON)](evidence/test-results-summary.json)과 [버전별 로그](evidence/)에서 확인 가능


#### 버전별 빌드 소스

각 버전에 따른 패치 적용 전 PHP 소스의 압축 파일 SHA-256는 아래와 같습니다.

| PHP 소스 압축 파일 | SHA-256 |
| --- | --- |
| `php-5.4.45.tar.gz` | `25bc4723955f4e352935258002af14a14a9810b491a19400d76fcdfa9d04b28f` |
| `php-5.5.38.tar.xz` | `cb527c44b48343c8557fe2446464ff1d4695155a95601083e5d1f175df95580f` |
| `php-5.6.40.tar.xz` | `1369a51eee3995d7fbd1c5342e5cc917760e276d561595b6052b21ace2656d1c` |


#### 공격 차단

| PHP | 패치 상태 | 시험한 SAPI | 78ResearchLab PoC | Post-RINIT 검사 |
| --- | --- | --- | --- | --- |
| 5.6.40 | 미적용 | mod, fpm, cgi | ASan 로그 생성 | ASan 로그 생성 |
| 5.6.40 | 적용 | mod, fpm, cgi | ASan 로그 미생성 | ASan 로그 미생성 |
| 5.5.38 | 적용 | mod, fpm, cgi | ASan 로그 미생성 | ASan 로그 미생성 |
| 5.4.45 | 적용 | mod, fpm, cgi | ASan 로그 미생성 | ASan 로그 미생성 |


#### 기능 작동

| PHP | 패치 상태 | 시험한 SAPI | Multipart 업로드·세션 | RFC1867 입력 재현 | 공식 `rfc1867.phpt` |
| --- | --- | --- | --- | --- | --- |
| 5.6.40 | 미적용 | mod, fpm, cgi | 정상 기능 확인 | 정상 기능 확인 | 정상 기능 확인 |
| 5.6.40 | 적용 | mod, fpm, cgi | 정상 기능 확인 | 정상 기능 확인 | 정상 기능 확인 |
| 5.5.38 | 적용 | mod, fpm, cgi | 정상 기능 확인 | 정상 기능 확인 | 정상 기능 확인 |
| 5.4.45 | 적용 | mod, fpm, cgi | 정상 기능 확인 | 정상 기능 확인 | 정상 기능 확인 |
* PHPT는 PHP에서 제공하는 테스트 도구로, cgi 에서 작동 [PHPT 설명](https://wiki.php.net/qa/testfesttalk)
---

### 검사 도구와 증거 자료

#### 검사 도구

| 도구 | 위치 | 내용 |
| --- | --- | --- |
| 원본 전체 공격 체인 PoC | [78ResearchLab 저장소](https://github.com/78ResearchLab/PHP2Shell-Full-Chain-Exploit) | 78ResearchLab의 취약점 증명을 위한 도구입니다. |
| Post-RINIT 검사 도구 | [Python 실행기](tools/test-post-rinit-uaf.py), [PHP 템플릿](tools/post-rinit-uaf-probe.php.in) | 이 프로젝트에서 작성한 검사 도구입니다. |
| 업로드 기능 검사 도구 | [multipart_port.py](tools/multipart_port.py) | 이 프로젝트에서 작성한 기능 검사 도구입니다. |
| 공식 RFC1867 PHPT | PHP 소스의 `rfc1867.phpt`: [5.4.45](https://github.com/php/php-src/blob/PHP-5.4.45/ext/session/tests/rfc1867.phpt), [5.5.38](https://github.com/php/php-src/blob/PHP-5.5.38/ext/session/tests/rfc1867.phpt), [5.6.40](https://github.com/php/php-src/blob/PHP-5.6.40/ext/session/tests/rfc1867.phpt) | PHP에서 제공하는 테스트 도구입니다. |

#### 증거 자료

| 자료 | 위치 | 내용 |
| --- | --- | --- |
| 패치 적용 빌드의 실행 로그 | [버전별 증거 폴더](evidence/) | `evidence/<version>/<SAPI>/`에 위 검사 결과가 있습니다. |
| 패치 미적용 빌드의 ASan 로그 | [PHP 5.6.40 참고 자료](evidence/5.6.40-unpatched-reference/) |  |
