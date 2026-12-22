# PHP2Shell 백포트 패치

한국어 | [English](README.md)

이 저장소는 PHP 5와 PHP 7용 PHP2Shell 백포트 패치와 그 검증 기록을 제공합니다.\
패치는 AI가 PHP 프로젝트의 최신 수정 사항과 외부 백포트 자료를 참고해 생성했습니다.\
버전별 적용 방법과 검증 범위는 [PHP 5 문서](PHP5/README-ko.md)와 [PHP 7 문서](PHP7/README-ko.md)에서 확인할 수 있습니다.

---

### AI 생성 및 책임 고지

> ⚠️ **경고**
>
> **패치 사용에 따른 위험과 배포 결과에 대한 책임은 패치를 적용하는 측에 있습니다.** AI가 생성한 코드에는 결함이 있거나 일부 취약 경로가 누락될 수 있습니다. 시험 결과는 명시한 빌드와 입력에만 해당합니다. [CVE-2026-109618](https://github.com/php/php-src/security/advisories/GHSA-w8hw-w9fx-j79w)과 [CVE-2026-109619](https://github.com/php/php-src/security/advisories/GHSA-6wmf-4rv5-p3rp)의 완전한 해결이나 다른 구성과의 호환성, 향후 보안 지원을 보증하지 않습니다. 배포하기 전에 대상 소스와 확장을 기준으로 diff를 검토하고, 환경을 백업한 뒤 다시 검증하세요.

---

### 취약점 요약

PHP2Shell은 PHP 요청 사이에서 발생할 수 있는 Use-After-Free 문제와 관련됩니다. \
multipart 본문을 파싱하던 중 메모리 부족으로 요청 초기화가 중단되거나 업로드 진행 상태가 제대로 정리되지 않으면, 
이후 요청이 해제된 요청 메모리를 참조할 수 있습니다. 
관련 보안 권고는 [CVE-2026-109618](https://github.com/php/php-src/security/advisories/GHSA-w8hw-w9fx-j79w)과 [CVE-2026-109619](https://github.com/php/php-src/security/advisories/GHSA-6wmf-4rv5-p3rp)입니다.

| 항목 | 내용 |
| --- | --- |
| 결함 유형 | Use-After-Free, CWE-416 |
| 영향 | 악용 가능한 조건에서 원격 코드 실행 |
| 공식 수정 버전 | PHP 8.2.35, 8.3.36, 8.4.27, 8.5.12 |

### 영향받는 버전

| PHP 계열 | 영향받는 원본 릴리스 | 첫 공식 수정 릴리스 |
| --- | --- | --- |
| 8.5 | 8.5.11까지 | 8.5.12 |
| 8.4 | 8.4.26까지 | 8.4.27 |
| 8.3 | 8.3.35까지 | 8.3.36 |
| 8.2 | 8.2.34까지 | 8.2.35 |
| 5.4–8.1 | 지원이 종료된 구버전 계열 | 새 공식 릴리스 없음 |

### 패치를 제공하는 PHP 버전

| PHP 버전 | 제공 상태 | 업데이트 날짜 (YYYY-MM-DD) | 패치 파일과 검증 자료 |
| --- | --- | --- | --- |
| 5.4.45 | 제공 중 | 2026-12-03 | [패치 파일](PHP5/patches/php-5.4.45-php2shell.patch) · [검증 로그](PHP5/evidence/5.4.45/) |
| 5.5.38 | 제공 중 | 2026-12-03 | [패치 파일](PHP5/patches/php-5.5.38-php2shell.patch) · [검증 로그](PHP5/evidence/5.5.38/) |
| 5.6.40 | 제공 중 | 2026-12-03 | [패치 파일](PHP5/patches/php-5.6.40-php2shell.patch) · [검증 로그](PHP5/evidence/5.6.40/) |
| 7.0.33 | 제공 중 | 2026-12-14 | [패치 파일](PHP7/patches/php-7.0.33-php2shell.patch) · [검증 자료](PHP7/evidence/) |
| 7.1.33 | 제공 중 | 2026-12-14 | [패치 파일](PHP7/patches/php-7.1.33-php2shell.patch) · [검증 자료](PHP7/evidence/) |
| 7.2.34 | 제공 중 | 2026-12-14 | [패치 파일](PHP7/patches/php-7.2.34-php2shell.patch) · [검증 자료](PHP7/evidence/) |
| 7.3.33 | 제공 중 | 2026-12-14 | [패치 파일](PHP7/patches/php-7.3.33-php2shell.patch) · [검증 자료](PHP7/evidence/) |
| 7.4.33 | 제공 중 | 2026-12-14 | [패치 파일](PHP7/patches/php-7.4.33-php2shell.patch) · [검증 자료](PHP7/evidence/) |

### 패치 피드백

패치에 대한 의견은 [GitHub Issues](https://github.com/InetcopLab/php2shell-patch/issues)에 남겨 주세요.
