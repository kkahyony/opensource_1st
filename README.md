# opensource_1st

오픈소스개발 GitHub Actions / Python CI/CD 실습 저장소

- 강의 예제 워크플로 (GitHub Actions 1·2편)
- OrderLab 실습 Level 1 ~ 5 (Ruff · pytest · GitHub Actions)

---

## 1. 프로젝트 개요

OrderLab = 주문 금액 계산 프로그램을 단계별로 키우면서 테스트랑 CI를 붙여보는 실습

| Level | 기능 | pytest 핵심 | 테스트 수 |
|---|---|---|---|
| 1 | 가격 × 수량 계산 `subtotal()` | assert, 테스트 수집 규칙 | 3 |
| 2 | 할인 · 배송비 `final_total()` | raises, parametrize, 경계값 | 10 |
| 3 | CSV 매출 집계 `revenue_from_csv()` | tmp_path, fixture | 15 |
| 4 | 주문 API (FastAPI) | TestClient, 201 / 404 / 422 | 18 |
| 5 | 정적 보고서 `generate_report.py` | 회귀 테스트 | 18 |

---

## 2. 폴더 구조

```
opensource_1st/
├── .github/workflows/
│   ├── ci.yml                # OrderLab CI (Level 1~5)
│   └── *.yaml / hello.yml    # 강의 예제 워크플로
├── pytest_example/
│   ├── level1/
│   │   ├── orderlab/         # 실제 코드
│   │   ├── tests/            # 테스트 코드
│   │   └── requirements.txt
│   ├── level2/ ...
│   ├── level3/ ...
│   ├── level4/ ...
│   └── level5/
│       ├── data/sample_orders.csv
│       └── generate_report.py
└── README.md
```

- `orderlab/` 는 프로그램, `tests/` 는 기대 동작 검증하는 코드로 분리
- pytest는 `test_*.py` 파일, `test_*()` 함수만 자동으로 찾음

---

## 3. 실행 방법

### 환경
- Python 3.14

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1

cd pytest_example/level5         # 확인할 레벨 폴더로 이동
python -m pip install -r requirements.txt
```

### 검사 / 테스트

```bash
ruff check .                     # 정적 분석 (lint)
ruff format --check .            # 포맷 검사
python -m pytest -q              # 테스트
python -m pytest -v              # 테스트별 상세 결과
python -m pytest --cov=orderlab --cov-report=term-missing   # 커버리지 (Level 3~)
python generate_report.py        # site/index.html 생성 (Level 5)
```

- 로컬에서 고칠 때만 `ruff check . --fix`, `ruff format .` 사용
- CI에서는 `--fix` 없이 검사만 함

📷 로컬 실행 결과

![local pytest](docs/images/local_pytest.png)

---

## 4. CI 파이프라인

`.github/workflows/ci.yml`

```yaml
name: Python CI
on: [push, pull_request]
permissions:
  contents: read
jobs:
  quality:
    strategy:
      fail-fast: false
      matrix:
        level: [level1, level2, level3, level4, level5]
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: pytest_example/${{ matrix.level }}
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.14"
      - run: python -m pip install -r requirements.txt
      - run: ruff check .
      - run: ruff format --check .
      - run: python -m pytest -q
```

- push, PR 올라올 때마다 자동 실행
- 코드가 저장소 루트가 아니라 `pytest_example/levelN` 안에 있어서 `working-directory` 로 레벨 폴더에서 실행하게 함
- matrix로 레벨 5개를 각각 따로 검사 → 어느 레벨이 깨졌는지 바로 보임
- `fail-fast: false` → 한 레벨 실패해도 나머지 레벨은 끝까지 검사
- `permissions: contents: read` → 코드 읽기만 (최소 권한)

---

## 5. 실패 재현 기록

### ❌ 실패 (#2 `fix: 파이프라인 에러 수정`)

![ci fail](docs/images/ci_fail.png)

```
ERROR: Could not open requirements file: [Errno 2] No such file or directory: 'requirements-dev.txt'
Error: Process completed with exit code 1.
```

**원인**
- 워크플로는 저장소 루트에서 `requirements-dev.txt` 를 찾는데
  실제 파일은 `pytest_example/levelN/requirements.txt` 에 있었음 (경로 + 파일명 둘 다 다름)
- pip 설치 단계에서 바로 실패 → 뒤에 ruff, pytest 단계는 실행 안 됨 (skip)

**같이 찾은 문제**
- 패키지 폴더명이 `overlab` 이었음 (오타) → 테스트는 `from orderlab ...` 이라 ModuleNotFoundError 날 상황
- Level 1, 2 테스트 파일명이 `tests_pricing.py` → pytest가 `test_*.py` 만 찾아서 수집 0개
- Level 1 코드 포맷 문제로 `ruff format --check` 실패
- Level 1 테스트가 1개뿐이었음 (정상 / 0 / 음수 3개 필요)

**수정**
- `ci.yml` 에 matrix + `working-directory` 추가, `requirements.txt` 로 변경
- `overlab` → `orderlab` 폴더명 수정, `__init__.py` 추가
- `tests_pricing.py` → `test_pricing.py`
- Level 1 포맷 정리, 0 / 음수 테스트 추가

### ✅ 성공 (#3 `fix:ci yaml 수정 및 테스트`)

![ci success](docs/images/ci_success.png)

- Level 1 ~ 5 quality job 5개 모두 통과
- 전체 29초

📷 일부러 테스트 깨뜨렸을 때 (pytest 실패)

![pytest fail](docs/images/pytest_fail.png)

📷 일부러 import 안 쓰고 넣었을 때 (ruff 실패)

![ruff fail](docs/images/ruff_fail.png)

---

## 6. 트러블슈팅

| 문제 | 원인 | 해결 |
|---|---|---|
| `No such file or directory: 'requirements-dev.txt'` | 워크플로 경로랑 실제 파일 위치/이름 다름 | `working-directory` + `requirements.txt` |
| `ModuleNotFoundError: orderlab` (예정이었음) | 폴더명 오타 `overlab` | `orderlab` 으로 변경 |
| `collected 0 items` (예정이었음) | 파일명 `tests_pricing.py` | `test_pricing.py` 로 변경 |
| `Permission to kkahyony/new.git denied to pai-kh` | 맥에 다른 계정(pai-kh)으로 로그인돼 있었음 | remote URL에 `kkahyony@` 붙이고 토큰으로 로그인 |
| push 403 `denied to kkahyony` | 토큰에 쓰기 권한 없었음 | classic 토큰 `repo`, `workflow` 체크해서 재발급 |
| `.github/workflows/1st/` 예제 실행 안 됨 | 하위 폴더 워크플로는 GitHub가 무시 | `.github/workflows/` 바로 아래로 이동 |

---

## 7. 배운 점

- CI 로그는 위에서부터 실패한 step 하나만 보면 됨. 그 뒤 step은 skip이라 원인 아님
- 워크플로는 기본적으로 저장소 루트에서 실행됨 → 코드가 하위 폴더에 있으면 경로 꼭 맞춰야 함
- pytest는 이름 규칙 안 맞으면 에러도 없이 그냥 0개 수집 → 통과한 것처럼 보일 수 있어서 위험
- 경계값 테스트 (49,999 / 50,000 / 50,001) 같은 거 하나 차이로 버그 잡힘
- 로컬에서 ruff, pytest 먼저 돌리고 push 하는 게 시간 덜 걸림

---

## 8. 결과 링크

- 저장소: https://github.com/kkahyony/opensource_1st
- Actions: https://github.com/kkahyony/opensource_1st/actions
- 실패 실행 (#2): (링크)
- 성공 실행 (#3): (링크)
