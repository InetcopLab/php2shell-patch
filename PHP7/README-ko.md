# PHP2Shell PHP 7 백포트 패치

한국어 | [English](README.md)

### 취약점 요약

PHP2Shell은 PHP 요청 사이에서 발생할 수 있는 Use-After-Free 문제와 관련됩니다. \
multipart 본문을 파싱하던 중 메모리 부족으로 요청 초기화가 중단되거나 업로드 진행 상태가 제대로 정리되지 않으면,
이후 요청이 해제된 요청 메모리를 참조할 수 있습니다.
관련 보안 권고는 [CVE-2026-109618](https://github.com/php/php-src/security/advisories/GHSA-w8hw-w9fx-j79w)과 [CVE-2026-109619](https://github.com/php/php-src/security/advisories/GHSA-6wmf-4rv5-p3rp)입니다.

---

이 문서에는 PHP 7용 PHP2Shell 백포트 패치와 검증 기록을 정리했습니다.\
AI는 PHP 7.3.33 패치를 생성했습니다. 7.0.33·7.1.33·7.2.34·7.4.33용은 이를 각 버전의 코드 문맥에 맞게 조정했습니다.\
패치는 실험 단계에 있으며, PHP 프로젝트의 공식 릴리스나 공급업체의 보안 업데이트가 아닙니다.\
**검증 결과와 시험 범위는 아래에서 확인할 수 있습니다.**

---

### AI 생성 및 책임 고지

> ⚠️ **경고**
>
> **패치 사용에 따른 위험과 배포 결과에 대한 책임은 패치를 적용하는 측에 있습니다.** PHP 7.0–7.4는 지원이 종료된 버전입니다. AI가 생성한 코드에는 결함이 있거나 일부 취약 경로가 누락될 수 있습니다. 시험 결과는 명시한 빌드와 입력에만 해당합니다.
> [CVE-2026-109618](https://github.com/php/php-src/security/advisories/GHSA-w8hw-w9fx-j79w)과 [CVE-2026-109619](https://github.com/php/php-src/security/advisories/GHSA-6wmf-4rv5-p3rp)의 완전한 해결이나 다른 구성과의 호환성, 향후 보안 지원을 보증하지 않습니다. 배포하기 전에 대상 소스와 확장을 기준으로 diff를 검토하고, 환경을 백업한 뒤 다시 검증하세요.

---

### 패치 파일

이 절의 패치 파일은 다음 다섯 버전만을 대상으로 하며, 각 파일은 해당 버전의 수정되지 않은 소스에 적용하는 누적 패치입니다.

| 대상 PHP 버전 | 패치 파일 | 비고 |
| --- | --- | --- |
| PHP 7.0.33 | [`php-7.0.33-php2shell.patch`](patches/php-7.0.33-php2shell.patch) | 구형 세션·파서 문맥에 맞게 조정하고 공개 역직렬화 구조체의 크기를 유지; 업로드 종료 후 세션 정리 포함 |
| PHP 7.1.33 | [`php-7.1.33-php2shell.patch`](patches/php-7.1.33-php2shell.patch) | 세션 INI 복원과 구형 `php`·`php_binary` 읽기 문맥 조정 |
| PHP 7.2.34 | [`php-7.2.34-php2shell.patch`](patches/php-7.2.34-php2shell.patch) | 세션 모듈 선택과 직렬화 항목 처리 문맥 조정 |
| PHP 7.3.33 | [`php-7.3.33-php2shell.patch`](patches/php-7.3.33-php2shell.patch) | AI가 생성한 기준 패치 |
| PHP 7.4.33 | [`php-7.4.33-php2shell.patch`](patches/php-7.4.33-php2shell.patch) | 기존 날짜 모듈 종료 훅과 역직렬화 코드 문맥 조정 |

파일별 SHA-256은 [SHA256SUMS.txt](SHA256SUMS.txt)에서 확인할 수 있습니다.

---

### 패치 적용

수정되지 않은 PHP 소스에 다음 순서로 적용할 수 있습니다.

1. `git apply --check`로 적용 가능 여부를 확인합니다.
2. `git apply`로 패치를 적용합니다.
3. 사용 중인 SAPI에 맞춰 빌드합니다.
4. 실제 서비스가 새 모듈 또는 실행 파일을 로드하는지 확인합니다.

다음은 위의 단계 중 PHP 7.0.33의 패치 적용까지의 예시입니다. `PATCH_REPO`에는 체크아웃한 디렉터리의 경로를 지정합니다. 공식 7.0.33 소스 압축 파일의 줄 끝 형식 차이를 처리하기 위해 공백 옵션을 사용합니다.

```sh
cd php-7.0.33
PATCH_REPO=/absolute/path/to/php2shell-patch/PHP7
git apply --check --ignore-space-change --whitespace=nowarn "$PATCH_REPO/patches/php-7.0.33-php2shell.patch"
git apply --ignore-space-change --whitespace=nowarn "$PATCH_REPO/patches/php-7.0.33-php2shell.patch"
```

---

### 검증 기록

검증 환경과 기록은 다음과 같습니다.
- **빌드 환경:** Ubuntu 22.04.5 x86_64
- **빌드 결과물:** 각 버전의 Apache mod_php, FPM, CGI, CLI를 AddressSanitizer(ASan)로 빌드. 웹 입력은 해당 웹 SAPI에서 실행
- **컴파일 옵션:** `-O1 -g -fno-omit-frame-pointer -fsanitize=address` (일부 빌드는 `-g3` 사용)
- **ASan 확인:** 빌드 기록에서 `__asan_init` 심볼과 ASan 런타임 연결 확인
- **실행 조건:** 분리된 웹 서비스에서 요청 처리 작업자 1개
- **결과:** [검증 결과 요약(JSON)](evidence/test-results-summary.json)과 [버전별 기록](evidence/)

#### 버전별 빌드 소스

버전별 패치 적용 전 PHP 소스 압축 파일의 SHA-256은 다음과 같습니다.

| PHP 소스 압축 파일 | SHA-256 |
| --- | --- |
| `php-7.0.33.tar.xz` | `ab8c5be6e32b1f8d032909dedaaaa4bbb1a209e519abb01a52ce3914f9a13d96` |
| `php-7.1.33.tar.xz` | `bd7c0a9bd5433289ee01fd440af3715309faf583f75832b64fe169c100d52968` |
| `php-7.2.34.tar.xz` | `409e11bc6a2c18707dfc44bc61c820ddfd81e17481470f3405ee7822d8379903` |
| `php-7.3.33.tar.xz` | `166eaccde933381da9516a2b70ad0f447d7cec4b603d07b9a916032b215b90cc` |
| `php-7.4.33.tar.xz` | `924846abf93bc613815c55dd3f5809377813ac62a9ec4eb3778675b82a27b927` |

#### 공격 차단

| PHP | 패치 상태 | 시험한 SAPI | 업로드·세션 입력 | ASan 보고 | 업로드 종료 후 객체 콜백 |
| --- | --- | --- | --- | --- | --- |
| 7.0.33 | 적용 | mod, fpm, cgi | 441/441 PASS | 0건 | mod·fpm 각각 0/2 |
| 7.1.33 | 적용 | mod, fpm, cgi | 441/441 PASS | 0건 | 0/2 |
| 7.2.34 | 적용 | mod, fpm, cgi | 441/441 PASS | 0건 | 0/2 |
| 7.3.33 | 적용 | mod, fpm, cgi | 441/441 PASS | 0건 | 0/2 |
| 7.4.33 | 적용 | mod, fpm, cgi | 433/433 PASS | 0건 | 0/2 |

#### 기능 작동

| PHP | 패치 상태 | 시험한 SAPI | Multipart 업로드·세션 | 진행률·취소 결합 | 공식 `rfc1867.phpt` |
| --- | --- | --- | --- | --- | --- |
| 7.0.33 | 적용 | mod, fpm, cgi | 정상 기능 확인 | mod·fpm 각각 2/2 | PASS |
| 7.1.33 | 적용 | mod, fpm, cgi | 정상 기능 확인 | mod·fpm 각각 2/2 | PASS |
| 7.2.34 | 적용 | mod, fpm, cgi | 정상 기능 확인 | mod·fpm 각각 2/2 | PASS |
| 7.3.33 | 적용 | mod, fpm, cgi | 정상 기능 확인 | mod·fpm 각각 2/2 | PASS |
| 7.4.33 | 적용 | mod, fpm, cgi | 정상 기능 확인 | mod·fpm 각각 2/2 | PASS |

기능 입력은 진행률 정리, 재업로드, 세션 값 보존, 취소를 포함합니다. 공식 `rfc1867.phpt`는 PHP 원본 소스에 포함된 시험이며 CLI 빌드로 실행했습니다.

---

### 검사 도구와 증거 자료

#### 검사 도구

| 도구 | 위치 | 내용 |
| --- | --- | --- |
| 원본 전체 공격 체인 PoC | [78ResearchLab 저장소](https://github.com/78ResearchLab/PHP2Shell-Full-Chain-Exploit) | 78ResearchLab에서 제공한 도구 |
| 패치 파일 검사기 | [check-patches.py](tools/check-patches.py) | SHA-256과 선택적 적용 가능 여부 확인 |
| 공식 RFC1867 PHPT | PHP 소스의 `ext/session/tests/rfc1867.phpt`: [7.0.33](https://github.com/php/php-src/blob/php-7.0.33/ext/session/tests/rfc1867.phpt), [7.1.33](https://github.com/php/php-src/blob/php-7.1.33/ext/session/tests/rfc1867.phpt), [7.2.34](https://github.com/php/php-src/blob/php-7.2.34/ext/session/tests/rfc1867.phpt), [7.3.33](https://github.com/php/php-src/blob/php-7.3.33/ext/session/tests/rfc1867.phpt), [7.4.33](https://github.com/php/php-src/blob/php-7.4.33/ext/session/tests/rfc1867.phpt) | PHP에서 제공하는 테스트 도구입니다. |

#### 증거 자료

| 자료 | 위치 | 내용 |
| --- | --- | --- |
| 패치 적용 빌드의 기록 | [버전별 증거 폴더](evidence/) | `evidence/<버전>/<SAPI>/`에 시험 판정 JSON |
| 업로드 상태·취소 결과 | [7.0.33 mod_php](evidence/7.0.33/MOD/post-upload-object-callback.json), [버전별 폴더](evidence/) | 객체 콜백과 진행률·취소 관찰값 |
| 검증 결과 요약 | [JSON 요약](evidence/test-results-summary.json) | 다섯 버전의 결과와 시험 범위 |
