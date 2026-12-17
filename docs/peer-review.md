# 용돈 기입장 동료평가 가이드

[프로젝트 README](../README.md)에서 설치 조건, 전체 명령 예시, 저장 형식과 CSV 스키마를 확인할 수 있습니다. 이 문서는 평가자가 기능을 재현하고, 구현자가 코드와 설계 선택을 설명할 때 사용합니다.

## 데모 실행법

**발표용 PC에서 바로 실행하기** · PowerShell을 열고 아래 두 줄을 함께 붙여넣습니다. 첫 줄의 `cd`는 `demo.py`가 있는 폴더로 이동하고, 두 번째 줄은 필수 16문항과 보너스 4문항 시연을 시작합니다.

```powershell
cd "$HOME\Documents\Codex\2026-12-08\new-chat-2\outputs\budget-ledger"
python demo.py
```

**다른 PC에서 처음 실행하기** · Git과 Python 3.10 이상이 설치되어 있다면 저장소를 받을 위치에서 다음 명령을 실행합니다. 이미 내려받았다면 첫 줄을 건너뛰고 `cd` 뒤에 실제 저장소 경로를 지정합니다.

```powershell
git clone https://github.com/hollith7-web/budget-ledger.git
cd budget-ledger
python demo.py
```

Windows에서는 [`demo.cmd`](../demo.cmd)를 더블클릭해도 됩니다.

**발표 중 명령을 하나씩 보여주려면** 저장소 폴더에서 `python demo.py --step`을 실행하세요. 예산 문항부터 시작하려면 `python demo.py 1-4 --step`을 실행합니다. Enter를 누를 때마다 다음 명령이 실행되고 문항 끝에서는 다음 문항으로 이동합니다.

**화면 읽는 법**　CLI를 실행할 때마다 번호, 전체 명령과 옵션, 자동 입력값이 있으면 입력 순서, 실제 출력, 종료 코드를 한 묶음으로 표시합니다. 예를 들어 1-1의 첫 명령은 다음과 같습니다.

> **01 · 명령 실행**<br>
> `python -m budget_app --data-dir ledger import --from january.csv`<br>
> **실행 결과**　`[완료] imported=5, skipped=0`<br>
> **종료 코드**　`0`

각 문항의 임시 폴더에서 `ledger`는 시연 원본, `restored`는 복원본입니다. 샘플 입력 파일은 데모가 준비합니다. Python 객체 비교나 파일 검증은 실행한 코드와 결과를 표시합니다. 기본 실행인 `python demo.py`와 Windows 더블클릭은 한 문항의 명령을 연속 실행합니다.

- **Enter**로 다음 문항에 넘어갑니다. 5-4에서 Enter를 누르면 마칩니다.
- **문항 번호 입력 후 Enter**로 바로 이동합니다. 예를 들어 `3-1`을 입력하면 제너레이터 시연이 열립니다. 처음부터 해당 문항을 열려면 `python demo.py 3-1`을 실행하세요.
- **R 입력 후 Enter**로 현재 문항을 다시 실행하고, **Q 입력 후 Enter**로 종료합니다.
- **4-2**는 저장된 10만 건 실험 결과를 읽어 중앙값을 계산합니다. 이 화면에서 **B 입력 후 Enter**로 새로 측정할 수 있습니다. 수 분이 걸립니다.

[20문항 순서와 문항별 실행법 보기](evaluation-answers.md#데모-실행법)

## 요구사항별 확인 기준

| 요구사항 | 평가자가 확인할 동작 |
| --- | --- |
| `add` | 날짜, 타입, 카테고리, 금액, 메모, 태그를 대화형으로 입력하면 거래 ID가 출력됩니다. 잘못된 날짜, 미등록 카테고리, 금액 0은 오류입니다. |
| `list` | 최신 거래일부터 최대 `--limit`건을 출력합니다. 기본 20건이며, 같은 거래일에는 최근 등록한 거래가 먼저 표시됩니다. |
| `search` | `--from`, `--to`, `--category`, `--type`, `--q`, `--tag`를 모두 지원합니다. 지정한 조건의 교집합을 최신순으로 출력합니다. |
| `summary` | 월의 총수입, 총지출, 잔액, 카테고리별 지출 순위를 표시합니다. `--top` 기본값은 5이며, 빈 달에는 ‘데이터 없음’이 나옵니다. |
| `budget` | `set`으로 월 예산을 저장하고 `get`으로 확인할 수 있습니다. `summary`에는 사용률과 예산 초과 여부가 표시됩니다. |
| `category` | 대화형 추가·삭제와 목록 조회가 가능합니다. 거래나 반복 규칙에서 사용 중인 이름은 삭제를 막습니다. |
| `update` | `--id`에 수정할 옵션을 붙이면 지정한 값이 바뀝니다. 날짜를 바꾸면 조회 위치도 바뀝니다. |
| `delete` | `--id`로 거래 한 건을 제거합니다. 없는 ID로 수정하거나 삭제하면 원인과 해결 힌트를 표시합니다. |
| `import` | UTF-8 CSV를 검증해 반영 건수를 표시합니다. 행 하나라도 잘못되면 오류가 난 행을 알려주고 배치 전체를 취소합니다. |
| `export` | 월 또는 시작일·종료일을 모두 지정해 UTF-8 CSV를 생성합니다. 0건일 때도 헤더가 있는 파일을 생성합니다. |

모든 명령과 하위 명령에는 `--help`가 있습니다. 저장 폴더 기본값은 `./data`이며 명령 앞의 `--data-dir`로 변경합니다. 없는 JSONL 파일은 초기화하고, 첫 거래 전에 `category add`로 카테고리를 등록합니다. 정상 종료 코드는 `0`, 오류는 `1`, Ctrl+C는 `130`입니다. 차례로 [CLI](../budget_app/cli.py)와 [저장소](../budget_app/storage.py)에서 확인할 수 있습니다.

보너스는 타임스탬프가 붙은 ZIP 백업, 대상 월에 반복 거래 일괄 생성, 한글 폭을 고려한 콘솔 표, 임시 파일을 이용한 원자적 교체까지 구현했습니다. [서비스](../budget_app/service.py), [콘솔 표](../budget_app/formatting.py), [저장소](../budget_app/storage.py)를 참고하세요.

## 3분 시연

1. 빈 데이터 폴더에서 아래 명령을 네 번 실행하고 등록 화면에 `food`, `transport`, `rent`, `salary`를 한 번씩 입력합니다.

   ```text
   python -m budget_app --data-dir demo-data category add
   ```

2. [샘플 거래](../examples/january.csv)를 가져오고 1월 통계를 확인합니다.

   ```text
   python -m budget_app --data-dir demo-data import --from examples/january.csv
   python -m budget_app --data-dir demo-data budget set --month 2024-01 --amount 500000
   python -m budget_app --data-dir demo-data summary --month 2024-01 --top 3
   ```

   가져오기 결과는 5건입니다. 총수입은 3,000,000원, 총지출은 215,000원, 잔액은 2,785,000원입니다. 순위는 `rent` 150,000원, `food` 45,000원, `transport` 20,000원이며 예산 사용률은 43.0%입니다.

3. 예산 초과와 기간·메모·태그 검색을 확인합니다.

   ```text
   python -m budget_app --data-dir demo-data budget set --month 2024-01 --amount 200000
   python -m budget_app --data-dir demo-data summary --month 2024-01
   python -m budget_app --data-dir demo-data search --from 2024-01-15 --to 2024-01-31 --category food --type expense --q 점심 --tag meal
   ```

   요약에는 107.5% 사용률과 15,000원 초과 경고가 표시됩니다. 검색에는 1월 15일 점심 거래 한 건이 나옵니다. `category remove`에서 `food`를 입력하면 사용 중인 카테고리라는 오류를 확인할 수 있습니다.

4. 아래 명령으로 내보낸 CSV의 헤더와 데이터 건수를 확인한 뒤 백업 ZIP의 내용도 확인합니다.

   ```text
   python -m budget_app --data-dir demo-data export --out january-demo.csv --month 2024-01
   python -m budget_app --data-dir demo-data backup
   ```

## 코드와 연결한 개념 설명

### 데이터 모델과 계층별 책임

| 모듈 | 역할과 예 |
| --- | --- |
| [`__main__.py`](../budget_app/__main__.py), [`cli.py`](../budget_app/cli.py) | 인자를 읽고 상호작용을 처리합니다. `main()`의 반환값을 `SystemExit`에 전달합니다. |
| [`models.py`](../budget_app/models.py) | `Transaction`, `TransactionDetails`, 공통 검증, 검색 조건을 정의합니다. |
| [`service.py`](../budget_app/service.py) | 거래 갱신, 사용 중인 카테고리 삭제 제한, 예산 계산, CSV 처리처럼 업무 규칙을 적용합니다. |
| [`storage.py`](../budget_app/storage.py) | JSONL 읽기·쓰기, 정렬된 병합, 임시 파일 교체와 폴더별 잠금을 담당합니다. |
| [`formatting.py`](../budget_app/formatting.py) | 거래를 표 한 행으로 출력합니다. 숫자를 오른쪽 정렬하고 한글의 표시 폭을 계산합니다. |

`add`는 입력을 `TransactionDetails`로 묶어 `LedgerService.add()`에 전달합니다. 서비스가 등록 카테고리를 확인한 뒤 `Transaction.create()`로 ID와 UTC 등록 시각을 붙이고, 저장소가 파일에 반영합니다. `@dataclass(frozen=True)`인 거래는 필드에 다시 대입할 수 없습니다. `update`는 `dataclasses.replace()`로 변경된 거래를 만들며, 같은 ID를 유지해 기존 거래를 계속 식별할 수 있습니다.

```python
TransactionType = Literal["income", "expense"]
amount: int
tags: tuple[str, ...] = ()
```

`Literal`은 지원하는 거래 타입 두 가지를, `int`는 금액을 정수로 표현한다는 계약을 알려줍니다. CLI와 CSV에서 들어오는 값은 문자열이므로 실행 중에는 `valid_type()`과 `positive_int()`가 실제 값을 검증합니다. 예를 들어 `0`은 정수로 변환되지만 양수 조건에 실패합니다. [모델의 공통 검증 함수](../budget_app/models.py)를 참고하세요.

### JSONL 스트리밍과 최신순 조회

거래, 카테고리, 예산, 반복 규칙은 UTF-8 JSONL 파일 4개에 보관합니다. JSONL은 줄마다 독립된 JSON 객체가 있어서 파일 전체를 해석하지 않고 거래 한 건씩 꺼낼 수 있습니다. `iter_transactions()`를 호출하면 제너레이터가 생기며, 호출자가 다음 항목을 요청할 때 한 줄을 읽고 `yield`에서 일시 정지합니다.

```python
with closing(service.repository.iter_transactions()) as rows:
    print_transactions(islice(rows, min(limit, sys.maxsize)), service.categories())
```

`list`는 `islice`로 앞의 N건만 읽습니다. `closing`은 마지막 줄까지 소비하지 않더라도 파일 핸들이 닫히도록 제너레이터를 정리합니다. `search`는 `TransactionFilter.matches()`에 통과한 거래만 전달합니다. 기간 경계는 날짜를 포함하고, 메모는 부분 일치, 태그는 개별 태그 전체가 일치해야 합니다. 메모와 태그 비교에는 `casefold()`를 사용합니다.

쓰기 시점에는 정렬 키 `(거래일, 등록 시각, ID)`의 내림차순을 유지합니다. 예를 들어 1월 15일 거래를 31일로 수정할 때 기존 행을 제외하고 수정본을 새 위치에 병합합니다. 날짜와 등록 시각은 고정된 ISO 형식이므로 문자열 비교로도 시간 순서를 유지합니다. 조회 시점의 `sort()`가 필요 없어 최신순을 유지하면서 결과를 한 건씩 출력할 수 있습니다.

| 작업 | 거래 파일을 읽는 양과 임시 데이터 |
| --- | --- |
| `list --limit k` | 거래 줄 최대 k건을 읽습니다. |
| `search` | 최대 전체 거래를 검사하며, 일치하는 거래를 순서대로 출력합니다. |
| `summary` | 거래를 한 줄씩 검사하고 월의 수입·지출·카테고리별 합계를 누적합니다. |
| 단건 추가·수정·삭제 | 기존 파일을 순회해 정렬된 새 파일을 완성합니다. |
| `import` | CSV를 1,024건씩 임시 JSONL에 정렬합니다. 임시 파일들을 최대 16개씩 병합한 뒤 기존 파일과 합칩니다. |

### 원자적 교체, 잠금, 오류 처리

`atomic_path()`는 대상 파일과 같은 폴더에 임시 파일을 만듭니다. 작성한 파일을 닫고 `os.fsync()`로 내보낸 다음 `os.replace()`를 호출해 대상 경로를 한 번에 교체합니다. 그래서 생성·검증·교체에 실패하면 원본 경로에 기존 파일이 유지됩니다. `.ledger.lock`의 운영체제 파일 잠금은 다른 CLI 명령이 같은 폴더에서 동시에 실행되어 갱신이 겹치는 상황을 막습니다. [저장소의 `atomic_path()`와 `DataFiles.session()`](../budget_app/storage.py)에서 확인할 수 있습니다.

CSV 가져오기는 필수 열의 존재를 확인한 뒤 날짜, 타입, 양수 금액, 카테고리를 검증합니다. 2행이 정상이어도 3행 금액이 0이면 배치 전체를 취소합니다. CSV에서 메모나 태그 값에 쉼표를 포함할 때는 `"meal,work"`처럼 셀을 큰따옴표로 감쌉니다.

```python
@handle_errors
def main(argv: list[str] | None = None) -> int:
```

[`handle_errors`](../budget_app/cli.py)는 `main`을 감싸 명령 해석, 대화형 입력, 파일 접근에서 생긴 오류를 같은 `[오류]`와 `[힌트]` 형식으로 출력합니다. `functools.wraps`는 감싸기 전 함수의 이름 등 메타데이터를 보존합니다. 호출자는 종료 코드로 성공과 실패를 판별할 수 있습니다.

### 예산과 반복 거래 규칙

- 잔액은 `총수입 − 총지출`입니다. 카테고리별 지출을 합산하고 그 합계가 큰 순서로 순위를 매깁니다. 샘플의 식비는 15,000원과 30,000원을 합한 45,000원입니다.
- 예산 사용률은 `총지출 ÷ 예산 × 100`입니다. 경고 조건은 정수 금액으로 `총지출 > 예산`을 비교합니다. 표시 사용률이 소수 첫째 자리에서 100.0%로 반올림되어도 실제 지출이 크면 초과 경고가 나옵니다.
- `recurring apply --month`는 규칙 ID와 월을 조합해 일정한 거래 ID를 만들고 기존 거래가 있으면 건너뜁니다. 같은 규칙을 같은 달에 다시 적용해도 중복되지 않습니다. 달에 지정한 날짜가 없으면 그 달의 마지막 날을 사용합니다.
- `backup`은 JSONL 네 파일을 같은 시점에 ZIP으로 묶습니다. 복구를 확인할 때는 빈 폴더에 풀고 `--data-dir`로 지정해 거래나 예산을 조회합니다.

## 예시 문답

### 1. JSONL을 쓴 이유는 무엇인가요?

거래 한 건이 JSON 객체 한 줄에 들어가서 앞의 몇 건만 읽거나 한 행씩 검사하기 쉽기 때문입니다. 예를 들어 `list --limit 3`은 제너레이터에서 거래를 3건 받은 뒤 바로 종료합니다.

### 2. 서비스와 저장소를 왜 분리했나요?

서비스는 ‘사용 중인 카테고리는 삭제를 막는다’ 같은 업무 규칙을 판단합니다. 저장소는 거래를 JSONL로 읽고 쓰며 정렬과 파일 교체를 담당합니다. 새 명령을 추가해도 이런 규칙과 I/O 코드를 여러 곳에 복제할 필요가 없습니다.

### 3. 타입 힌트가 잘못된 금액을 막아 주나요?

`amount: int`는 개발자와 검사 도구에 정수라는 계약을 알려줍니다. 실행 중에는 `positive_int()`로 검사합니다. CSV에 `-3000`이 들어가면 금액 검증에서 오류가 나고 배치가 취소됩니다.

### 4. `yield`와 `return`의 차이를 코드로 설명해 주세요.

`iter_transactions()`의 `yield`는 거래 하나를 전달하고 제너레이터가 파일을 읽던 지점에서 멈춥니다. 다음 반복에서 그 지점부터 이어집니다. `get()`의 `return`은 일치하는 ID의 거래를 찾아 함수 실행을 끝냅니다.

### 5. 전체를 읽지 않고 어떻게 최신순을 유지하나요?

거래를 저장할 때 정렬 순서를 유지합니다. 1월 30일, 15일, 12일이 있을 때 15일 거래의 날짜를 31일로 고치면 새 파일에서 31일이 첫 행에 들어갑니다. 조회는 저장된 순서대로 한 줄씩 읽으면 됩니다.

### 6. `--q lunch`와 `--tag meal`을 같이 입력하면요?

메모에 `Lunch`가 들어 있고 태그 하나가 `meal`인 거래만 반환합니다. `MEAL`도 일치하지만 `mealtime`은 개별 태그 전체가 일치하는 조건에서 제외됩니다. 날짜나 타입을 추가하면 그 조건도 동시에 만족해야 합니다.

### 7. 임시 파일을 쓰거나 교체하는 중에 오류가 나면요?

원본 옆의 임시 파일에서 작업한 후 마지막에 경로를 교체합니다. 테스트에서는 `os.replace()`를 실패시키고 명령이 오류로 끝나는지, 원본 파일이 바이트 단위로 보존되는지 확인했습니다.

### 8. 같은 CSV를 두 번 가져오면 ID도 같아지나요?

가져올 때마다 새 ID를 발급하므로 내용이 같은 거래가 두 건 생길 수 있습니다. 원본 ID와 예산·카테고리·반복 규칙을 함께 옮겨야 할 때는 백업 ZIP을 사용합니다.

### 9. 거래가 없는 달과 예산을 정확히 다 쓴 달은 어떻게 나오나요?

거래가 없는 달은 ‘데이터 없음’과 합계 0원을 표시합니다. 예산이 설정되어 있다면 사용률은 0.0%입니다. 지출이 예산과 같으면 100.0% 사용률을 표시하고 초과 경고를 띄우지 않습니다.

### 10. 매월 31일로 등록하고 2월에 여러 번 적용하면요?

2024년 2월에는 말일인 29일에 거래가 생성됩니다. 해당 월과 규칙을 통해 같은 거래 ID를 계산하므로 이미 해당 거래가 있으면 건너뜁니다. 생성한 거래를 삭제한 뒤 다시 적용하면 다시 생성할 수 있습니다.

### 11. 왜 `@handle_errors`를 썼나요?

데코레이터로 진입점을 감싸 모든 명령의 오류 메시지와 종료 코드 처리를 한 곳에 모았습니다. 테스트는 공통으로 `[오류]`와 `[힌트]`가 있고 종료 코드가 `1`인지 확인할 수 있습니다.

### 12. 백업으로 복구할 수 있는지 어떻게 확인하나요?

ZIP을 빈 폴더에 풀고 `python -m budget_app --data-dir 복구폴더 list`를 실행해 거래를 조회합니다. `budget get`과 `recurring list`로 예산과 반복 규칙도 비교합니다. 자동 테스트는 ZIP의 각 파일이 백업 시점의 원본과 바이트 단위로 일치하는지 확인합니다.

## 검증 재현

```text
python -m unittest discover -s tests -v
```

CLI 통합 테스트 17개는 실제 명령 실행과 실패 후 파일 보존을 검사합니다. 리뷰에서 추가한 세 사례는 미등록 카테고리 검색, 백업 ZIP 덮어쓰기 방지, 조회 한도에서의 스트리밍 중단입니다. 입력 순서가 섞인 CSV 거래 17,500건을 가져오는 별도 검증에서도 전체 결과가 거래일 내림차순으로 출력됐습니다. [통합 테스트 코드](../tests/test_cli.py)와 [리뷰 결과](../README.md#동료평가에서-재현할-리뷰-결과)를 참고하세요.

사전평가 후속 질문으로 “검증 실패에도 시간이 찍히는 이유는 무엇인가요?”를 사용할 수 있습니다. measure_time의 finally가 먼저 실행되고, log_execution이 예외 종류를 기록한 뒤 handle_errors가 종료 코드로 변환합니다. 10만 건 병목은 README의 실측 표와 tools/benchmark.py로 재현합니다.
