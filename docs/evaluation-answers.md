# 실제 동료평가 문항과 발표용 답변

## 전체 명령어 한눈에 보기

[데모 실행법과 폴더 이동](#데모-실행법) · [샘플 5건으로 직접 실습](#문항별로-직접-실행하기) · [CLI 명령 정의](../budget_app/cli.py#L234-L289)

**발표할 때** 저장소 루트에서 아래 명령 중 하나를 실행합니다. 샘플과 거래 ID는 데모가 준비합니다.

| 목적 | PowerShell 명령 |
| --- | --- |
| 20문항을 문항별로 진행 | `python demo.py` |
| 명령 하나씩 멈춰서 설명 | `python demo.py --step` |
| 특정 문항부터 시작 | `python demo.py 4-3 --step` · 번호를 바꿔 사용 |
| 저장된 JSONL·CSV·ZIP 확인 | `explorer.exe .\demo-data` |

**직접 실행할 때**　저장소 루트에서 `python -m budget_app` 뒤에 원하는 명령을 붙입니다. 변수 선언은 필요 없습니다.

| 사용 목적 | 같은 목록 조회 명령의 차이 |
| --- | --- |
| 기본 가계부 `data/` 조회 | `python -m budget_app list` |
| 별도 폴더 `demo-data/practice/` 조회 | `python -m budget_app --data-dir demo-data/practice list` |
| [문항별 실습 준비](#문항별로-직접-실행하기) 후 샘플 조회 | `python @ledger list`는 `python -m budget_app --data-dir "$demo" list`와 같습니다. |

**아래 표의 명령은 기본 가계부에 적용됩니다.** 실습용으로 분리하려면 모든 명령에 같은 `--data-dir`을 명령명 앞에 넣으세요. 새 폴더에서 거래를 추가하려면 먼저 `category add`로 카테고리를 등록하세요. `TX-실제ID`와 `RC-실제ID`는 각각 `list`와 `recurring list`에 표시된 전체 ID로 바꿔 사용합니다.

### 가계부 명령 18개

| 평가 문항 | 기능 | 기본 명령어 |
| --- | --- | --- |
| 1-1 | 거래 추가 · 날짜, 유형, 카테고리, 금액, 메모, 태그 입력 | `python -m budget_app add` |
| 1-1, 3-1 | 최신 거래 3건 조회 · 기본 20건 | `python -m budget_app list --limit 3` |
| 1-1, 3-1 | 식비 중 점심 메모와 meal 태그가 있는 거래 검색 | `python -m budget_app search --category food --q 점심 --tag meal` |
| 1-1, 2-3 | 거래 금액 수정 | `python -m budget_app update --id TX-실제ID --amount 4500` |
| 1-1, 2-3 | 거래 삭제 | `python -m budget_app delete --id TX-실제ID` |
| 1-4 | 월별 수입·지출·예산과 지출 상위 3개 · 기본 5개 | `python -m budget_app summary --month 2024-01 --top 3` |
| 1-3 | 카테고리 추가 · 이름 입력 | `python -m budget_app category add` |
| 1-2, 1-3 | 카테고리 목록 | `python -m budget_app category list` |
| 1-3 | 미사용 카테고리 삭제 · 이름 입력 | `python -m budget_app category remove` |
| 1-4 | 월 예산 설정 또는 변경 | `python -m budget_app budget set --month 2024-01 --amount 200000` |
| 1-2, 1-4 | 저장한 예산 조회 | `python -m budget_app budget get --month 2024-01` |
| 1-5, 4-3 | 샘플 CSV 가져오기 · food, transport, rent, salary 등록 필요 | `python -m budget_app import --from examples/january.csv` |
| 1-5, 4-1 | 1월 거래를 현재 폴더에 내보내기 | `python -m budget_app export --month 2024-01 --out january-out.csv` |
| 5-1 | JSONL 4개를 ZIP으로 백업 | `python -m budget_app backup` |
| 5-2 | 반복 규칙 등록 · 매월 일자와 거래 내용 입력 | `python -m budget_app recurring add` |
| 5-2 | 반복 규칙과 ID 조회 | `python -m budget_app recurring list` |
| 5-2 | 지정한 달의 반복 거래 생성 | `python -m budget_app recurring apply --month 2024-02` |
| 5-2 | 반복 규칙 삭제 | `python -m budget_app recurring remove --id RC-실제ID` |

> **시연 주의**　위 표는 순서대로 전부 실행하는 스크립트가 아닙니다. 같은 CSV를 다시 가져오면 새 ID가 발급되어 거래가 중복됩니다. 수정·삭제는 직접 추가한 거래의 ID로 시연하세요.

<details>
<summary>검색·수정·내보내기 옵션 전체 보기</summary>

- **검색**　`--from`, `--to`, `--category`, `--type`, `--q`(메모), `--tag`를 조합합니다. 지정한 조건에 모두 맞는 거래를 찾습니다. 시작일과 종료일은 포함하며 한쪽 날짜만 지정해도 됩니다.
- **수정**　`--id`와 함께 `--date`, `--type`, `--category`, `--amount`, `--memo`, `--tags` 중 하나 이상을 지정합니다. `--memo=` 또는 `--tags=`로 값을 비웁니다.
- **내보내기**　월 단위는 `--month`, 날짜 범위는 `--from`과 `--to`를 함께 사용합니다. 두 방식 모두 `--out`으로 저장할 파일을 지정합니다.
- **입력 형식**　날짜는 `YYYY-MM-DD`, 월은 `YYYY-MM`, 유형은 `income` 또는 `expense`, 금액은 양의 정수입니다. 카테고리는 미리 등록하고 태그는 쉼표로 구분합니다.

```powershell
python -m budget_app search --from 2024-01-15 --to 2024-01-30 --type expense
python -m budget_app update --id TX-실제ID --date 2024-01-16 --type expense --category food --memo "점심 식사" --tags "meal,weekdays"
python -m budget_app export --from 2024-01-15 --to 2024-01-30 --out range.csv
```

</details>

<details>
<summary>도움말, 오류와 종료 코드, 테스트, 10만 건 성능 측정 명령 보기</summary>

| 목적 | 명령 |
| --- | --- |
| 전체 도움말 | `python -m budget_app --help` |
| 명령별 도움말 | `python -m budget_app search --help` |
| 저장 폴더 직접 지정 · 생략 시 기본값은 `data/` | `python -m budget_app --data-dir demo-data/practice list` |
| 3-2 실행 로그와 경과 시간 | `python -m budget_app --debug list --limit 1` |
| 1-6 의도적으로 입력 오류 발생 | `python -m budget_app list --limit 0` |
| 1-7 직전 종료 코드 확인 · 성공 0, 오류 1, Ctrl+C 130 | `$LASTEXITCODE` |
| CLI 17개와 서비스 6개 | `python -m unittest discover -s tests -v` |
| 성능 실험 검증 테스트 3개 | `python -m unittest tools.test_compare_performance -v` |
| 4-2 기본 CLI 성능 측정 | `python tools/benchmark.py` |
| 4-2 기본 구현과 실험 구현 비교 | `python -m tools.compare_performance` |

</details>

## 데모 실행법

### Enter로 전체 데모 진행하기

Windows에서는 저장소 폴더의 [`demo.cmd`](../demo.cmd)를 더블클릭하세요. 터미널에서는 저장소 루트에서 [`demo.py`](../demo.py)를 실행합니다. Python 3.10 이상이 필요합니다.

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

**발표 중 명령을 하나씩 보여주려면** 저장소 폴더에서 `python demo.py --step`을 실행하세요. 예산 문항부터 시작하려면 `python demo.py 1-4 --step`을 실행합니다. Enter를 누를 때마다 다음 명령이 실행되고 문항 끝에서는 다음 문항으로 이동합니다.

**화면 읽는 법**　문항 번호와 확인 목적을 먼저 읽고, 실행 명령 아래에서 입력 데이터와 결과를 비교하세요. 거래일·유형·카테고리·금액 등은 데모가 채우므로 직접 입력할 필요가 없습니다. 마지막 줄에 검증 결과와 종료 코드가 표시됩니다.

예를 들어 **1-1의 두 번째 실행**에서는 간식비 3,500원을 등록합니다. `python -m budget_app --data-dir ledger add` 아래에 입력한 여섯 항목이 표시되고, 저장이 끝나면 발급된 거래 ID와 종료 코드 0이 나옵니다. 다음 수정 명령이 같은 ID를 쓰는지 확인하세요.

**저장 위치**　시연 결과는 종료 후에도 `demo-data/실행시각/문항번호/`에 남습니다. 실행할 때마다 새 폴더를 만들고, 같은 문항을 다시 열면 `1-5-repeat-2`처럼 별도로 보관합니다. 개인 가계부 `data/`와 분리되며 Git에는 올라가지 않습니다. 프로젝트 폴더에서 `explorer.exe .\demo-data`로 확인하세요.

| 확인할 파일 | 문항 폴더 안의 위치 |
| --- | --- |
| 원본 거래·카테고리·예산·반복 규칙 | `ledger/`의 JSONL 4개 |
| 1-5 내보내기와 다시 가져오기 | `lunch.csv`, `imported/transactions.jsonl` · 원본 5건 유지 |
| 3-1 손상된 둘째 행 시연 | `broken/transactions.jsonl` · 원본과 분리 |
| 5-1 ZIP 백업과 복원본 | `ledger/backups/`, `restored/` |

Python 객체 비교나 파일 검증은 실행한 코드와 결과를 표시합니다. 기본 실행인 `python demo.py`와 Windows 더블클릭은 한 문항의 명령을 연속 실행합니다.

- **Enter**로 다음 문항에 넘어갑니다. 5-4에서 Enter를 누르면 마칩니다.
- **문항 번호 입력 후 Enter**로 바로 이동합니다. 예를 들어 `3-1`을 입력하면 제너레이터 시연이 열립니다. 처음부터 해당 문항을 열려면 `python demo.py 3-1`을 실행하세요.
- **R 입력 후 Enter**로 현재 문항을 다시 실행하고, **Q 입력 후 Enter**로 종료합니다.
- **4-2**는 저장된 10만 건 실험 결과를 읽어 중앙값을 계산합니다. 이 화면에서 **B 입력 후 Enter**로 새로 측정할 수 있습니다. 수 분이 걸립니다.

| 문항 | 화면에서 확인할 내용 |
| --- | --- |
| 1-1 | 8개 명령 실행, 수정 후 동일 ID 삭제, 기간 내보내기 2건 |
| 1-2 | JSONL 4개와 새 프로세스에서 읽은 거래·카테고리·예산 |
| 1-3 | practice 추가·목록·삭제, 사용 중인 food 삭제 차단 |
| 1-4 | 사용률 43.0%, 100.0%, 107.5%에서 경고 여부 비교 |
| 1-5 | UTF-8 CSV 6열, 쉼표가 든 메모와 두 태그 왕복 |
| 1-6 | 잘못된 한도와 누락 파일에 대한 오류·힌트 |
| 1-7 | 오류 직후 코드 1과 정상 조회 코드 0 |
| 2-1 | 8개 모듈의 역할, 수정 후 최신순 조회, CLI·CSV 입력 변환 비교 |
| 2-2 | 객체와 ID 비교, 잘못된 요청 3개 거부와 원본 보존, 수정 후 재조회 |
| 2-3 | 동시 접근 차단과 교체 실패 시 원본 보존 테스트 |
| 3-1 | 둘째 행 손상 시 한도 1과 2의 차이, 복합 검색 테스트 |
| 3-2 | 정상·실패 시 데코레이터의 로그 순서와 경과 시간 |
| 3-3 | 타입 선언과 실제 변환값 비교, 잘못된 금액 거부 |
| 4-1 | 점심 거래를 CSV와 JSONL로 비교하고 저장 형식 선택 근거 설명 |
| 4-2 | 10만 건 처리 시간·메모리 비교, 선택 재측정 |
| 4-3 | 잘못된 CSV 3행 보고 및 반영 전후 SHA-256 비교 |
| 5-1 | ZIP 복원 후 파일 4개와 예산 확인 |
| 5-2 | 윤년 2월 말일 처리와 중복 생성 방지 |
| 5-3 | 한글 헤더와 금액 열의 표시 폭 측정 |
| 5-4 | 파일 교체 실패를 직접 주입하고 원본과 임시 파일 확인 |

### 문항별로 직접 실행하기

Python 3.10 이상과 PowerShell을 사용합니다. 저장소를 내려받고 README.md가 보이는 폴더에서 아래 **데모 준비 명령 보기**를 펼쳐 한 번 실행하세요. 같은 터미널에서 원하는 문항의 데모를 골라 실행할 수 있습니다. 처음부터 다시 하려면 준비 블록을 다시 실행해 `demo-data/` 아래 새 시연 폴더를 만듭니다.

PowerShell에서 `@ledger`는 아래에 한 번 저장한 실행 옵션을 펼칩니다. 예를 들어 `python @ledger list`는 시연 폴더의 거래를 조회합니다. 한글이 깨지면 같은 터미널에서 `$env:PYTHONIOENCODING = "utf-8"`을 한 번 실행하세요.

<details>
<summary>데모 준비 명령 보기 · 샘플 5건 불러오기</summary>

```powershell
$demo = Join-Path (Get-Location).Path ("demo-data/manual-" + (Get-Date -Format 'yyyyMMdd-HHmmss-ffffff'))
Write-Output $demo
$ledger = '-m', 'budget_app', '--data-dir', $demo
foreach ($name in 'food','transport','rent','salary') {
    $name | python @ledger category add
}
python @ledger import --from examples/january.csv
python @ledger budget set --month 2024-01 --amount 500000
python @ledger summary --month 2024-01 --top 3
```

</details>

**준비 완료 기준**　가져오기 5건, 수입 3,000,000원, 지출 215,000원, 잔액 2,785,000원, 사용률 43.0%입니다. 같은 폴더에서 import만 반복하면 거래가 추가됩니다. 각 문항의 테스트는 자체 임시 폴더를 사용합니다. 의도한 오류는 바로 다음 줄의 종료 코드까지 확인하세요.

**자동화 테스트**　아래 명령으로 CLI 17개와 서비스 6개, 총 23개 테스트를 한 번에 실행합니다. 직접 값을 입력해 거래를 추가하고 백업을 복구하는 순서는 [README의 5단계 시연](../README.md#평가-시연)에 있습니다. 10만 건 측정은 4-2에서 따로 실행합니다.

<details>
<summary>전체 테스트 실행 명령 보기</summary>

```powershell
python -m unittest discover -s tests -v
```

</details>

2026년 12월에 Windows에서 확인한 결과를 각 문항에 요약했습니다. ID, 시연 경로, 실행 시간은 실행마다 달라집니다. 코드 링크는 시연에 사용한 커밋의 함수와 테스트를 가리킵니다.

## 항목 1. 기능과 오류 처리

### 1-1. add/list/search/summary/export/import/update/delete가 요구사항대로 동작하는가?

**핵심 답변**　“네. 샘플 5건을 가져온 뒤 최신순 목록과 복합 검색 결과를 확인했고, 1월 지출 합계는 215,000원, 1월 15~30일 내보내기는 2건이었습니다. 따로 추가한 거래는 같은 ID로 수정한 뒤 삭제했고, 다시 검색해 사라진 것까지 확인했습니다.”

**자동 시연**　`python demo.py 1-1 --step` · [이 문항의 시연 코드](../demo.py#L150)

**거래 추가**　등록된 카테고리와 날짜를 검사한 뒤 거래를 만들고 저장합니다. 반환된 거래의 ID로 이후 변경을 추적합니다.

<details>
<summary>구현 코드 보기 · LedgerService.add</summary>

[budget_app/service.py · LedgerService.add · 85–89행](../budget_app/service.py#L85-L89)

```python
def add(self, date_value: str, details: TransactionDetails) -> Transaction:
    require_category(details.category, self.categories())
    transaction = Transaction.create(valid_date(date_value), details)
    self.repository.rewrite((transaction,))
    return transaction
```

</details>

**최신순 목록**　저장된 순서에서 지정한 건수만 꺼내 표에 전달합니다.

<details>
<summary>구현 코드 보기 · list_transactions</summary>

[budget_app/cli.py · list_transactions · 92–95행](../budget_app/cli.py#L92-L95)

```python
def list_transactions(service: LedgerService, args: argparse.Namespace) -> None:
    limit = positive_int(args.limit, "조회 건수")
    with closing(service.latest(limit)) as rows:
        print_transactions(rows, service.categories())
```

[budget_app/service.py · 80–83행](../budget_app/service.py#L80-L83)

```python
def latest(self, limit: int) -> Iterator[Transaction]:
    limit = require_positive(limit, "조회 건수")
    with closing(self.repository.iter_transactions()) as rows:
        yield from islice(rows, min(limit, sys.maxsize))
```

</details>

**조건 검색**　각 거래가 조건을 모두 충족할 때만 호출자에게 전달합니다.

<details>
<summary>구현 코드 보기 · LedgerService.search</summary>

[budget_app/service.py · LedgerService.search · 111–116행](../budget_app/service.py#L111-L116)

```python
def search(self, criteria: TransactionFilter) -> Iterator[Transaction]:
    """최신순 일치 거래를 전달한다. 저장 레코드가 손상되면 LedgerError가 발생한다."""
    with closing(self.repository.iter_transactions()) as transactions:
        for transaction in transactions:
            if criteria.matches(transaction):
                yield transaction
```

</details>

**월별 합계**　해당 월의 수입과 지출을 나눠 누적하고, 지출은 카테고리별로 더한 뒤 상위 N개를 고릅니다.

<details>
<summary>구현 코드 보기 · LedgerService.summary</summary>

[budget_app/service.py · LedgerService.summary · 124–132행](../budget_app/service.py#L124-L132)

```python
for transaction in self.search(criteria):
    count += 1
    if transaction.type == "income":
        income += transaction.amount
    else:
        expense += transaction.amount
        expenses[transaction.category] = expenses.get(transaction.category, 0) + transaction.amount
ranking = sorted(expenses.items(), key=lambda item: (-item[1], item[0]))[:top]
return MonthlySummary(count, income, expense, ranking, self.budget(month))
```

</details>

**CSV 내보내기**　헤더를 먼저 쓰고 조건에 맞는 행마다 건수를 하나씩 올립니다.

<details>
<summary>구현 코드 보기 · write_csv</summary>

[budget_app/csv_io.py · write_csv · 38–47행](../budget_app/csv_io.py#L38-L47)

```python
def write_csv(target: Path, rows: Iterable[Transaction]) -> int:
    count = 0
    with atomic_path(target) as staged:
        with staged.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(CSV_COLUMNS)
            for row in rows:
                writer.writerow((row.date, row.type, row.category, row.amount, row.memo, ",".join(row.tags)))
                count += 1
    return count
```

</details>

**CSV 가져오기**　등록 목록을 사용해 행을 검사하고 저장소가 반영한 건수를 반환합니다.

<details>
<summary>구현 코드 보기 · LedgerService.import_csv</summary>

[budget_app/service.py · LedgerService.import_csv · 142–146행](../budget_app/service.py#L142-L146)

```python
def import_csv(self, source: Path) -> int:
    """반영 건수를 반환한다. 행 검증 실패 시 LedgerError와 함께 배치 전체를 취소한다."""
    self.files.check_csv_path(source)
    with closing(csv_transactions(source, self.categories())) as transactions:
        return self.repository.merge_batch(transactions)
```

</details>

**거래 수정**　기존 ID의 행을 제외하면서 수정본 한 건을 병합합니다.

<details>
<summary>구현 코드 보기 · LedgerService.update</summary>

[budget_app/service.py · LedgerService.update · 104–105행](../budget_app/service.py#L104-L105)

```python
self.repository.rewrite((updated,), remove_id=current.id)
return updated
```

</details>

**거래 삭제**　대상을 먼저 찾고 해당 ID만 제외해 파일을 다시 씁니다.

<details>
<summary>구현 코드 보기 · LedgerService.delete</summary>

[budget_app/service.py · LedgerService.delete · 107–109행](../budget_app/service.py#L107-L109)

```python
def delete(self, transaction_id: str) -> None:
    current = self.repository.get(transaction_id)
    self.repository.rewrite(remove_id=current.id)
```

</details>

| 명령 | 평가자가 확인할 관찰값 |
| --- | --- |
| import | 샘플을 한 번 가져오면 `imported=5, skipped=0`입니다. |
| list | 한도를 3으로 주면 1월 30일, 15일, 14일 순서입니다. |
| search | 1월 15~31일, food, expense, 메모 ‘점심’, 태그 meal을 함께 주면 15일 거래 한 건입니다. |
| summary | 수입 3,000,000원, 지출 215,000원, 잔액 2,785,000원입니다. |
| export | 1월 15~30일을 내보내면 양 끝 날짜의 거래 두 건과 헤더가 있습니다. |
| add | 샘플 외에 1월 20일 간식 1,200원을 입력하고 출력된 거래 ID를 복사합니다. |
| update | 같은 ID의 날짜를 31일, 금액을 2,500원으로 고치면 최신 목록의 첫 행으로 이동합니다. |
| delete | 그 ID를 삭제한 후 간식에만 붙인 태그로 검색하면 빈 결과가 나옵니다. |

**추가 질문 · 왜 이 순서인가요?** 샘플만 있는 시점에 합계와 내보내기 건수를 검증하면 기대값이 고정됩니다. 그 뒤 별도 거래로 변경과 삭제를 시연하면 수정 대상도 분명합니다. [실행 명령과 기대 출력](../README.md#평가-시연)

**개념**　CRUD는 거래를 만들고 읽고 고치고 지우는 네 동작입니다. 한 건을 추적할 때는 고유 ID를, 여러 건의 교환과 집계를 확인할 때는 기간·건수·합계를 사용합니다.

<details>
<summary>데모 실행 명령 보기</summary>

```powershell
python @ledger list --limit 3
python @ledger search --category food --tag meal --q 점심
python @ledger export --out (Join-Path $demo 'range.csv') --from 2024-01-15 --to 2024-01-30
python -m unittest discover -s tests -k update_delete -v
```

</details>

**실행 결과**　준비 단계에서 5건을 가져왔습니다. 목록은 30일·15일·14일 순서였고 점심 검색은 15일 1건, 내보내기는 2건이었습니다. 추가·수정·삭제 테스트에서 같은 ID가 수정 뒤 앞쪽으로 이동하고 삭제 후 사라졌습니다.

### 1-2. 재실행 후 거래·카테고리·예산이 유지되는가? 저장 파일은 3개 이상인가?

**핵심 답변**　“네. 거래·카테고리·예산은 재실행해도 유지됩니다. 각각 `transactions.jsonl`, `categories.jsonl`, `budgets.jsonl`에 저장하고, 반복 규칙은 `recurring.jsonl`에 저장해 총 4개입니다. 같은 폴더에서 새 프로세스를 실행해 거래 금액, 카테고리 이름, 설정한 월 예산을 각각 다시 읽었습니다.”

**자동 시연**　`python demo.py 1-2 --step` · [이 문항의 시연 코드](../demo.py#L187)

**영구 저장 대상**　거래·카테고리·예산·반복 규칙에 각각 독립된 경로를 둡니다. 백업도 이 네 경로를 사용합니다.

<details>
<summary>구현 코드 보기 · DataFiles.records</summary>

[budget_app/storage.py · DataFiles.records · 99–101행](../budget_app/storage.py#L99-L101)

```python
@property
def records(self) -> tuple[Path, ...]:
    return self.transactions, self.categories, self.budgets, self.recurring
```

</details>

**재실행 시 초기화**　잠금을 얻은 뒤 없는 파일만 빈 상태로 만듭니다. 기존 파일이 있으면 초기화 단계를 건너뜁니다.

<details>
<summary>구현 코드 보기 · DataFiles.session</summary>

[budget_app/storage.py · DataFiles.session · 117–120행](../budget_app/storage.py#L117-L120)

```python
for path in self.records:
    if not path.exists():
        replace_rows(path, ())
yield
```

</details>

**예산 재조회**　새 프로세스가 예산 파일을 열어 월이 일치하는 금액을 반환하므로 이전 명령에서 저장한 값이 보입니다.

<details>
<summary>구현 코드 보기 · LedgerService.budget</summary>

[budget_app/service.py · LedgerService.budget · 139–140행](../budget_app/service.py#L139-L140)

```python
def budget(self, month: str) -> int | None:
    return self.budget_store.get(valid_month(month))
```

[budget_app/storage.py · 225–229행](../budget_app/storage.py#L225-L229)

```python
def get(self, month: str) -> int | None:
    with closing(read_rows(self.path, decode_budget)) as budgets:
        for key, amount in budgets:
            if key == month:
                return amount
```

</details>

**판정**　첫 시연 블록 직후라면 최신 거래는 1월 30일, 목록에는 food·rent·salary·transport가 있고 예산은 500,000원입니다. 예산 변경 블록까지 실행했다면 200,000원이 맞습니다. 빈 폴더에서는 잠금을 얻은 뒤 누락된 파일을 생성합니다. 파일 수와 실제 값의 복원을 함께 확인합니다. [저장소](../budget_app/storage.py)

**개념**　영속성은 프로세스가 종료된 뒤에도 저장한 값을 다시 읽을 수 있는 성질입니다. 파일이 존재하는지와 그 안의 값이 복원되는지를 함께 검사합니다.

<details>
<summary>데모 실행 명령 보기</summary>

```powershell
Get-ChildItem -LiteralPath $demo -Filter '*.jsonl' | Select-Object Name,Length
python @ledger list --limit 1
python @ledger category list
python @ledger budget get --month 2024-01
```

</details>

**실행 결과**　JSONL 4개가 보였습니다. 새 프로세스에서 각각 1월 30일 식비 30,000원, food·rent·salary·transport, 1월 예산 500,000원을 읽었습니다.

### 1-3. category add/list/remove와 사용 중인 카테고리 보호는 어떻게 확인하는가?

**핵심 답변**　“먼저 `practice`를 추가하고 목록에서 확인한 뒤 삭제합니다. 다음으로 거래가 있는 `food`를 삭제하면 종료 코드 1과 함께 삭제가 거부되고 이름이 목록에 남습니다. 거래가 없어도 반복 규칙이 그 이름을 쓰면 삭제를 막습니다.”

**자동 시연**　`python demo.py 1-3 --step` · [이 문항의 시연 코드](../demo.py#L205)

**목록과 등록**　이름을 파일에서 읽어 집합으로 만들고, 중복 이름을 거절한 뒤 새 이름을 합쳐 저장합니다.

<details>
<summary>구현 코드 보기 · LedgerService.categories</summary>

[budget_app/service.py · LedgerService.categories · 58–67행](../budget_app/service.py#L58-L67)

```python
def categories(self) -> set[str]:
    return self.category_store.all()

def add_category(self, name: str) -> str:
    name = valid_category(name)
    categories = self.categories()
    if name in categories:
        raise LedgerError(f"이미 등록된 카테고리입니다 ({name!r}).", "category list에서 기존 이름을 확인하세요.")
    self.category_store.save(categories | {name})
    return name
```

[budget_app/storage.py · 203–211행](../budget_app/storage.py#L203-L211)

```python
@dataclass(frozen=True)
class CategoryRepository:
    path: Path

    def all(self) -> set[str]:
        return set(read_rows(self.path, decode_category))

    def save(self, categories: set[str]) -> None:
        replace_rows(self.path, ({"name": name} for name in sorted(categories)))
```

</details>

**삭제 판단**　먼저 거래를 검색하고 이어서 반복 규칙을 확인합니다. 두 검사 중 하나라도 예외가 발생하면 마지막 저장문까지 도달하지 않습니다.

<details>
<summary>구현 코드 보기 · LedgerService.remove_category</summary>

[budget_app/service.py · LedgerService.remove_category · 69–78행](../budget_app/service.py#L69-L78)

```python
def remove_category(self, name: str) -> str:
    categories = self.categories()
    name = require_category(name, categories)
    with closing(self.repository.iter_transactions()) as transactions:
        if any(transaction.category == name for transaction in transactions):
            raise LedgerError(f"거래가 사용 중인 카테고리입니다 ({name!r}).", "search --category로 거래를 찾고 update --id ID --category 대체이름으로 등록된 카테고리에 옮기세요.")
    if any(rule.details.category == name for rule in self.rules()):
        raise LedgerError(f"반복 규칙이 사용 중인 카테고리입니다 ({name!r}).", "recurring list로 확인하고 관련 규칙을 삭제하세요.")
    self.category_store.save(categories - {name})
    return name
```

</details>

**판정**　practice는 삭제되고 샘플의 food는 남습니다. 마지막 코드는 1입니다. food를 정리하려면 해당 거래를 검색하고 각각의 ID에 `update --id ID --category 대체이름`을 적용합니다. 반복 규칙이 쓰는 이름이라면 규칙도 먼저 정리해야 합니다. [삭제 정책](../budget_app/service.py)

**개념**　참조 무결성은 거래와 반복 규칙에 기록된 카테고리 이름이 등록 목록에 존재하도록 유지하는 규칙입니다. 삭제 허용과 차단을 모두 검사해야 합니다.

<details>
<summary>데모 실행 명령 보기</summary>

```powershell
'practice' | python @ledger category add
python @ledger category list
'practice' | python @ledger category remove
'food' | python @ledger category remove
$LASTEXITCODE
```

</details>

**실행 결과**　practice는 추가 후 목록에 나타나고 삭제에 성공했습니다. food 삭제는 사용 중이라는 안내와 코드 1로 끝났습니다. 반복 규칙만 참조하는 경우도 자동 테스트에서 차단됐습니다.

### 1-4. budget set이 저장되고 summary에 사용률과 초과 여부가 나오는가?

**핵심 답변**　“네. `budget set`으로 저장한 예산을 새 프로세스에서 `budget get`으로 다시 확인했습니다. `summary`는 총지출을 예산으로 나눈 백분율을 표시하고 지출이 예산보다 클 때 경고합니다. 215,000원을 쓴 달에 예산이 200,000원이면 사용률 107.5%, 초과액 15,000원입니다.”

**자동 시연**　`python demo.py 1-4 --step` · [이 문항의 시연 코드](../demo.py#L223)

**예산 저장**　서비스가 월과 예산의 양수 여부를 먼저 확인하고 `BudgetRepository`가 월을 키로 금액을 갱신합니다. 같은 월을 다시 설정하면 해당 월의 값이 바뀝니다.

<details>
<summary>구현 코드 보기 · LedgerService.set_budget</summary>

[budget_app/service.py · LedgerService.set_budget · 134–137행](../budget_app/service.py#L134-L137)

```python
def set_budget(self, month: str, amount: int) -> None:
    month = valid_month(month)
    previous = self.budget_store.set(month, require_positive(amount, "예산"))
    logging.getLogger("budget_app").debug("budget month=%s previous=%s new=%d", month, previous, amount)
```

[budget_app/storage.py · 214–229행](../budget_app/storage.py#L214-L229)

```python
@dataclass(frozen=True)
class BudgetRepository:
    path: Path

    def set(self, month: str, amount: int) -> int | None:
        budgets = dict(read_rows(self.path, decode_budget))
        previous = budgets.get(month)
        budgets[month] = amount
        replace_rows(self.path, ({"month": key, "amount": value} for key, value in sorted(budgets.items())))
        return previous

    def get(self, month: str) -> int | None:
        with closing(read_rows(self.path, decode_budget)) as budgets:
            for key, amount in budgets:
                if key == month:
                    return amount
```

</details>

**사용률과 경고**　[`MonthlySummary`](../budget_app/service.py#L27-L47)가 사용률과 초과액을 계산하고 CLI가 결과를 표시합니다. 표시용 비율은 소수 첫째 자리로 반올림합니다. 경고는 원 단위 지출과 예산을 직접 비교하므로 정확히 100%일 때는 발생하지 않습니다.

<details>
<summary>구현 코드 보기 · summary</summary>

[budget_app/cli.py · summary · 132–138행](../budget_app/cli.py#L132-L138)

```python
used = report.usage_rate
if used is not None:
    print(f"예산: {report.budget:,}원 (사용률 {used:.1f}%)")
    if report.over_budget_by:
        print(f"[경고] 예산 초과 ({report.over_budget_by:,}원)")
    else:
        print("예산 초과 아님")
```

[budget_app/service.py · 27–47행](../budget_app/service.py#L27-L47)

```python
@dataclass
class MonthlySummary:
    count: int
    income: int
    expense: int
    top_expenses: list[tuple[str, int]]
    budget: int | None

    @property
    def balance(self) -> int:
        return self.income - self.expense

    @property
    def usage_rate(self) -> Decimal | None:
        if self.budget is None:
            return None
        return Decimal(self.expense) * 100 / self.budget

    @property
    def over_budget_by(self) -> int:
        return 0 if self.budget is None else max(0, self.expense - self.budget)
```

</details>

| 같은 지출 215,000원에서 설정할 예산 | 사용률 | 확인할 결과 |
| ---: | ---: | --- |
| 500,000원 | 43.0% | 예산 이내 |
| 215,000원 | 100.0% | 초과 경고 없음 |
| 200,000원 | 107.5% | 15,000원 초과 경고 |

**시연**　각 금액으로 `budget set --month 2024-01 --amount 금액`을 실행한 뒤 새 명령으로 `budget get --month 2024-01`과 `summary --month 2024-01`을 실행합니다. 예산이 설정된 빈 달은 합계 0원, 사용률 0.0%입니다. [경계값 테스트](../tests/test_cli.py)

**개념**　사용률은 총지출을 예산으로 나눈 백분율입니다. 초과액은 지출에서 예산을 뺀 양수 차이입니다. 수입과 잔액은 이 계산에 들어가지 않습니다.

<details>
<summary>데모 실행 명령 보기</summary>

```powershell
foreach ($amount in 500000,215000,200000,500000) {
    python @ledger budget set --month 2024-01 --amount $amount
    python @ledger summary --month 2024-01
}
```

</details>

**실행 결과**　43.0%, 100.0%, 107.5% 순으로 표시됐습니다. 초과 경고는 200,000원일 때만 15,000원으로 나왔습니다. 마지막 설정으로 시연 예산을 500,000원으로 복원했습니다.

### 1-5. import/export가 명시된 CSV 스키마를 지키는가?

**핵심 답변**　“네. UTF-8로 내보낸 첫 행은 `date,type,category,amount,memo,tags`입니다. 가져올 때 앞의 네 열은 필수이고 메모와 태그는 생략할 수 있습니다. 헤더 이름으로 열을 찾으며 UTF-8 BOM도 허용합니다. 쉼표가 들어간 메모와 태그를 내보냈다가 다시 읽어 두 값이 보존되는지 확인했습니다.”

**자동 시연**　`python demo.py 1-5 --step` · [이 문항의 시연 코드](../demo.py#L234)

**교환 스키마**　필수 네 열 뒤에 선택 열인 메모와 태그를 붙여 출력 순서를 고정합니다.

<details>
<summary>구현 코드 보기 · budget_app/service.py</summary>

[budget_app/csv_io.py · 10–11행](../budget_app/csv_io.py#L10-L11)

```python
CSV_REQUIRED = ("date", "type", "category", "amount")
CSV_COLUMNS = (*CSV_REQUIRED, "memo", "tags")
```

</details>

**입력 인코딩과 헤더**　UTF-8 BOM을 허용하고 필수 열 누락과 중복된 헤더 이름을 검사합니다.

<details>
<summary>구현 코드 보기 · csv_transactions</summary>

[budget_app/csv_io.py · csv_transactions · 15–23행](../budget_app/csv_io.py#L15-L23)

```python
with source.open(encoding="utf-8-sig", newline="") as stream:
    reader = csv.DictReader(stream, strict=True)
    try:
        headers = reader.fieldnames or []
        missing = set(CSV_REQUIRED).difference(headers)
        if missing:
            raise LedgerError(f"필수 CSV 열이 없습니다 ({', '.join(sorted(missing))}).", "date,type,category,amount 헤더를 포함하세요.")
        if len(set(headers)) != len(headers):
            raise LedgerError("CSV에 중복된 열 이름이 있습니다.", "각 열에 서로 다른 이름을 사용하세요.")
```

</details>

**출력 인코딩과 인용 처리**　UTF-8 파일에 csv.writer로 헤더와 거래를 기록합니다. 태그들을 한 셀로 합치면 writer가 쉼표가 든 셀에 큰따옴표를 붙입니다.

<details>
<summary>구현 코드 보기 · write_csv</summary>

[budget_app/csv_io.py · write_csv · 38–47행](../budget_app/csv_io.py#L38-L47)

```python
def write_csv(target: Path, rows: Iterable[Transaction]) -> int:
    count = 0
    with atomic_path(target) as staged:
        with staged.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(CSV_COLUMNS)
            for row in rows:
                writer.writerow((row.date, row.type, row.category, row.amount, row.memo, ",".join(row.tags)))
                count += 1
    return count
```

</details>

<details>
<summary>CSV 예시 보기 · 점심 거래 1건</summary>

```csv
date,type,category,amount,memo,tags
2024-01-15,expense,food,15000,"점심, 음료 포함","meal,weekdays"
```

</details>

**추가 질문 · 쉼표를 기준으로 직접 자르면 어떻게 되나요?** 이 예에서 메모와 태그가 각각 두 열로 쪼개집니다. 표준 csv 모듈은 따옴표로 감싼 범위를 한 셀로 복원합니다. 그 뒤 tags 셀 안의 두 이름을 분리합니다. 왕복 시 날짜·타입·금액·카테고리·메모·태그를 대조하고, import가 새 ID를 발급한다는 점도 설명합니다. [교환 코드](../budget_app/service.py)

**개념**　CSV 스키마는 열 이름과 순서, 필수 여부, 값 해석 방법을 정의합니다. 인용 부호는 셀 안의 쉼표와 열 경계를 구분합니다.

<details>
<summary>데모 실행 명령 보기</summary>

```powershell
$csv = Join-Path $demo 'lunch.csv'
python @ledger export --out $csv --from 2024-01-15 --to 2024-01-15
Get-Content -Encoding UTF8 -LiteralPath $csv
python -m unittest discover -s tests -k csv_round_trip -v
```

</details>

**실행 결과**　헤더 6열과 위 예시의 데이터 1행이 출력됐습니다. 왕복 테스트에서 메모와 두 태그가 보존되고 재등록된 거래에는 새 ID가 생겼습니다.

### 1-6. 잘못된 입력이나 파일 오류에서 스택트레이스 없이 이유와 힌트를 출력하는가?

**핵심 답변**　“네. 잘못된 입력과 파일 오류 모두 스택트레이스 없이 `[오류]`와 `[힌트]`를 표준 오류에 출력합니다. 조회 한도에 0을 넣으면 양수 입력을 안내하고, 없는 CSV를 지정하면 파일 경로와 접근 권한을 확인하도록 안내합니다.”

**자동 시연**　`python demo.py 1-6 --step` · [이 문항의 시연 코드](../demo.py#L256)

**입력 오류 발생**　숫자로만 구성되고 0보다 커야 값을 반환합니다. 실패하면 원인과 입력 예시를 LedgerError에 담습니다.

<details>
<summary>구현 코드 보기 · positive_int</summary>

[budget_app/models.py · positive_int · 52–58행](../budget_app/models.py#L52-L58)

```python
def positive_int(value: str, field: str) -> int:
    try:
        if re.fullmatch(r"[0-9]+", value.strip()):
            return require_positive(int(value), field)
    except ValueError:
        pass
    raise LedgerError(f"{field} 값이 올바르지 않습니다 ({value!r}).", "0보다 큰 정수를 입력하세요. 예: 15000")
```

</details>

**입력 오류 처리**　사용자 입력 오류에서는 예외에 저장한 힌트를 그대로 가져옵니다.

<details>
<summary>구현 코드 보기 · handle_errors</summary>

[budget_app/cli.py · handle_errors · 34–35행](../budget_app/cli.py#L34-L35)

```python
except LedgerError as error:
    reason, hint = str(error), error.hint
```

</details>

**파일 오류 처리**　파일 접근 오류에서는 운영체제가 전한 원인에 경로와 권한을 확인하는 안내를 붙입니다.

<details>
<summary>구현 코드 보기 · handle_errors</summary>

[budget_app/cli.py · handle_errors · 41–42행](../budget_app/cli.py#L41-L42)

```python
except OSError as error:
    reason, hint = f"파일 또는 장치에 접근할 수 없습니다 ({error}).", "경로, 접근 권한, 여유 공간과 다른 프로그램에서 파일을 열었는지 확인하세요."
```

</details>

**사용자에게 전달**　두 경로가 여기서 합쳐집니다. 이유와 힌트를 표준 오류로 보내고 종료 코드를 반환합니다.

<details>
<summary>구현 코드 보기 · handle_errors</summary>

[budget_app/cli.py · handle_errors · 45–47행](../budget_app/cli.py#L45-L47)

```python
print(f"[오류] {printable(reason)}", file=sys.stderr)
print(f"[힌트] {printable(hint)}", file=sys.stderr)
return exit_code
```

</details>

**판정**　첫 명령은 양수 정수를 입력하라는 힌트, 둘째는 파일 경로·권한을 확인하라는 힌트가 나옵니다. 각 결과에 `[오류]`와 `[힌트]`가 있고 Python의 `Traceback`이 사용자 화면에 출력되지 않는지 봅니다. [예외 처리](../budget_app/cli.py)

**개념**　입력 오류는 값의 규칙을 위반한 경우이고 파일 오류는 읽기·쓰기 요청을 운영체제가 처리하지 못한 경우입니다. 두 경우 모두 사용자가 고칠 수 있는 단서를 전달합니다.

<details>
<summary>데모 실행 명령 보기</summary>

```powershell
python @ledger list --limit 0
python @ledger import --from (Join-Path $demo 'missing.csv')
```

</details>

**실행 결과**　한도 0은 양수 정수 입력 힌트를, 없는 CSV는 경로·접근 권한 확인 힌트를 표시했습니다. 두 출력 모두 오류와 힌트 두 줄이었고 스택트레이스가 없었습니다.

### 1-7. 오류가 발생했을 때 종료 코드가 0이 아님을 어떻게 확인하는가?

**핵심 답변**　“명령이 끝난 직후 PowerShell에서 `$LASTEXITCODE`를 확인합니다. `list --limit 0`은 1, `list --limit 1`은 0입니다. Ctrl+C로 입력을 중단하면 130을 반환하도록 구현했습니다.”

**자동 시연**　`python demo.py 1-7 --step` · [이 문항의 시연 코드](../demo.py#L265)

**성공 경로**　핸들러가 정상적으로 끝나고 세션을 닫으면 0을 반환합니다.

<details>
<summary>구현 코드 보기 · execute</summary>

[budget_app/cli.py · execute · 294–298행](../budget_app/cli.py#L294-L298)

```python
def execute(args: argparse.Namespace) -> int:
    files = DataFiles(args.data_dir.resolve())
    with files.session():
        args.handler(LedgerService(files), args)
    return 0
```

</details>

**오류 코드 결정**　오류 기본값은 1입니다. 키보드 중단은 130이고 입력 스트림이 끝난 경우는 1입니다.

<details>
<summary>구현 코드 보기 · handle_errors</summary>

[budget_app/cli.py · handle_errors · 31–38행](../budget_app/cli.py#L31-L38)

```python
exit_code = 1
try:
    return function(*args, **kwargs)
except LedgerError as error:
    reason, hint = str(error), error.hint
except (KeyboardInterrupt, EOFError) as error:
    reason, hint = "입력이 중단되었습니다.", "명령을 다시 실행하고 입력을 끝까지 완료하세요."
    exit_code = 130 if isinstance(error, KeyboardInterrupt) else 1
```

</details>

**실패 경로**　오류 안내 뒤에 결정한 종료 코드를 호출자에게 돌려줍니다.

<details>
<summary>구현 코드 보기 · handle_errors</summary>

[budget_app/cli.py · handle_errors · 45–47행](../budget_app/cli.py#L45-L47)

```python
print(f"[오류] {printable(reason)}", file=sys.stderr)
print(f"[힌트] {printable(hint)}", file=sys.stderr)
return exit_code
```

</details>

**셸에 전달**　패키지 진입점이 main의 반환값을 SystemExit에 넘깁니다. 이 값이 PowerShell에서 확인하는 종료 코드입니다.

<details>
<summary>구현 코드 보기 · budget_app/__main__.py</summary>

[budget_app/__main__.py · 3–4행](../budget_app/__main__.py#L3-L4)

```python
if __name__ == "__main__":
    raise SystemExit(main())
```

</details>

**판정**　차례대로 1과 0입니다. 종료 코드는 다음 외부 명령을 실행하기 전에 읽어야 합니다. Ctrl+C 중단은 130이며 Bash에서는 직전 결과를 `echo $?`로 확인합니다. [실행 진입점](../budget_app/__main__.py)

**개념**　종료 코드는 프로세스가 호출한 셸에 반환하는 숫자입니다. 화면 문구를 해석하지 않고도 자동화가 성공과 실패를 판별할 수 있습니다.

<details>
<summary>데모 실행 명령 보기</summary>

```powershell
python @ledger list --limit 0
$LASTEXITCODE
python @ledger list --limit 1
$LASTEXITCODE
```

</details>

**실행 결과**　잘못된 한도 직후 1, 정상 조회 직후 0이 출력됐습니다. 두 값을 각각 명령 직후에 읽었습니다.

## 항목 2. 모듈과 책임 경계

### 2-1. 코드를 3개 이상 모듈로 어떻게 나눴는가?

**핵심 답변**　“프로그램을 역할에 따라 여덟 개의 핵심 모듈로 나눴습니다. [`cli.py`](../budget_app/cli.py)는 명령과 입력, [`service.py`](../budget_app/service.py)는 거래·예산 규칙, [`models.py`](../budget_app/models.py)는 데이터 구조와 값 검증, [`storage.py`](../budget_app/storage.py)는 파일 읽기와 쓰기를 맡습니다. [`formatting.py`](../budget_app/formatting.py)는 콘솔 표를 만들고 [`diagnostics.py`](../budget_app/diagnostics.py)는 실행 로그와 시간을 기록합니다. [`csv_io.py`](../budget_app/csv_io.py)는 CSV 변환, [`backup.py`](../budget_app/backup.py)는 ZIP 백업을 담당합니다.”

**자동 시연**　`python demo.py 2-1 --step` · [이 문항의 시연 코드](../demo.py#L274)

**모듈을 나눈 기준**　모듈은 관련 함수와 클래스를 모은 파이썬 파일입니다. 이 프로젝트에서는 명령마다 파일을 만드는 대신 **같은 이유로 바뀌는 코드**를 한 파일에 모았습니다. 예를 들어 `add`와 `import`는 입력 방식이 다르지만 둘 다 같은 기준으로 거래 금액을 검사해야 합니다.

| 바꾸려는 내용 | 담당 모듈과 진입점 | 다음 단계로 전달하는 것 |
| --- | --- | --- |
| 명령 옵션, 질문 순서 | [cli.py · update](../budget_app/cli.py#L111-L114) | ID와 사용자가 지정한 변경값 |
| 수정 허용 조건, 처리 순서 | [service.py · LedgerService.update](../budget_app/service.py#L91-L105) | 검증한 수정본과 교체할 ID |
| 양수 금액, 태그, 정렬 기준 | [models.py · TransactionDetails](../budget_app/models.py#L103-L127) | 정수 금액과 태그 튜플을 가진 객체 |
| 파일 잠금, 최신순 병합과 교체 | [storage.py · rewrite](../budget_app/storage.py#L156-L160) | 다음 실행에도 유지되는 JSONL |
| 한글 열 너비, 금액 표시 | [formatting.py · print_transactions](../budget_app/formatting.py#L26) | 조회 결과를 담은 콘솔 표 |
| 명령 로그, 소요 시간 | [diagnostics.py · log_execution과 measure_time](../budget_app/diagnostics.py#L12) | 디버그 모드에서 확인할 실행 기록 |
| CSV 헤더와 열 변환 | [csv_io.py · csv_transactions와 write_csv](../budget_app/csv_io.py#L14-L47) | 가져올 거래를 한 건씩 전달하거나 내보낸 건수를 반환 |
| 백업 대상과 ZIP 생성 | [backup.py](../budget_app/backup.py#L13) | 생성한 백업 파일 경로 |

#### 거래 날짜를 바꾸면 어떤 파일을 거치나요?

**① 실행과 잠금**　[`execute()`](../budget_app/cli.py#L292-L298)가 [`DataFiles.session()`](../budget_app/storage.py#L107-L120)을 열어 같은 데이터 폴더의 잠금을 먼저 잡습니다. 이 안에서 서비스를 만들고 명령을 실행하므로 다른 명령이 조회와 교체 사이에 끼어들지 못합니다. 실행 로그와 시간 측정은 데코레이터가 담당합니다.

<details>
<summary>코드 보기 · 명령 실행 전 잠금과 서비스 생성</summary>

[budget_app/cli.py · 292–298행](../budget_app/cli.py#L292-L298)

```python
@log_execution
@measure_time
def execute(args: argparse.Namespace) -> int:
    files = DataFiles(args.data_dir.resolve())
    with files.session():
        args.handler(LedgerService(files), args)
    return 0
```

[budget_app/storage.py · 107–120행](../budget_app/storage.py#L107-L120)

```python
@contextmanager
def session(self) -> Iterator[None]:
    self.directory.mkdir(parents=True, exist_ok=True)
    with self.lock_path.open("a+b") as lock:
        try:
            lock_file(lock)
        except OSError as error:
            if error.errno not in {errno.EACCES, errno.EAGAIN, errno.EDEADLK}:
                raise
            raise LedgerError("다른 명령이 이 데이터 폴더를 사용 중입니다.", "진행 중인 명령이 끝난 뒤 다시 실행하세요.") from None
        for path in self.records:
            if not path.exists():
                replace_rows(path, ())
        yield
```

</details>

**② 변경 요청 구성 · [cli.py](../budget_app/cli.py#L111-L114)**　사용자가 지정한 옵션만 모아 서비스에 전달합니다. 옵션 이름이나 출력 문구가 바뀌면 여기부터 봅니다.

<details>
<summary>구현 코드 보기 · update</summary>

[budget_app/cli.py · update · 111–114행](../budget_app/cli.py#L111-L114)

```python
def update(service: LedgerService, args: argparse.Namespace) -> None:
    changes = {key: getattr(args, key) for key in EDITABLE_FIELDS if getattr(args, key) is not None}
    transaction = service.update(args.id, changes)
    print(f"[수정 완료] id={transaction.id}")
```

</details>

**③ 수정 판단 · [service.py](../budget_app/service.py#L91-L105)와 [models.py](../budget_app/models.py#L20)**　기존 거래를 불러오고 수정 항목이 있는지 검사합니다. 날짜가 주어지지 않으면 기존 값을 사용합니다.

<details>
<summary>구현 코드 보기 · LedgerService.update</summary>

[budget_app/service.py · LedgerService.update · 91–105행](../budget_app/service.py#L91-L105)

```python
def update(self, transaction_id: str, changes: dict[str, str]) -> Transaction:
    current = self.repository.get(transaction_id)
    if not changes:
        raise LedgerError("수정할 항목이 없습니다.", "update --help에서 변경할 옵션을 확인하세요.")
    updated = replace(
        current,
        date=valid_date(changes.get("date", current.date)),
        type=valid_type(changes.get("type", current.type)),
        category=require_category(changes.get("category", current.category), self.categories()),
        amount=positive_int(changes["amount"], "금액") if "amount" in changes else current.amount,
        memo=changes.get("memo", current.memo),
        tags=split_tags(changes["tags"]) if "tags" in changes else current.tags,
    )
    self.repository.rewrite((updated,), remove_id=current.id)
    return updated
```

</details>

**④ 파일 반영 · [storage.py](../budget_app/storage.py#L156-L160)**　수정본과 기존 거래를 합쳐 쓰는 일은 저장소가 맡습니다. 읽기와 쓰기 구현을 확인할 때 CLI 옵션을 따라갈 필요가 없습니다.

<details>
<summary>구현 코드 보기 · TransactionRepository.rewrite</summary>

[budget_app/storage.py · TransactionRepository.rewrite · 156–160행](../budget_app/storage.py#L156-L160)

```python
def rewrite(self, additions: Iterable[Transaction] = (), *, remove_id: str | None = None) -> None:
    with atomic_path(self.path) as staged:
        with closing(self.iter_transactions()) as existing:
            retained = (transaction for transaction in existing if transaction.id != remove_id)
            write_transactions(staged, newest_first(retained, additions))
```

</details>

**⑤ 별도 list 명령으로 확인 · [formatting.py](../budget_app/formatting.py#L26)**　`update`는 수정 완료를 알립니다. 이후 `list`를 실행하면 변경된 순서로 표가 나옵니다.　금액 열의 폭을 바꾸려면 표를 구성하는 이 부분을 조정합니다. 숫자를 계산하는 월별 집계와 분리됩니다.

<details>
<summary>구현 코드 보기 · print_transactions</summary>

[budget_app/formatting.py · print_transactions · 29–32행](../budget_app/formatting.py#L29-L32)

```python
def format_row(transaction_id: str, date: str, kind: str, name: str, amount: str, memo: str, tags: str) -> str:
    cells = (align(transaction_id, 35), align(date, 10), align(kind, 7), align(name, category_width),
             align(amount, 13, right=True), memo, tags)
    return " | ".join(cells)
```

</details>

#### 왜 나눴고 어떤 중복이 줄었나요?

**무엇을 공통으로 묶었나요?**　CLI와 CSV가 거래를 만드는 코드를 [`TransactionDetails.from_input()`](../budget_app/models.py#L120-L127)에 모았습니다. CLI는 잘못된 금액을 입력하는 즉시 안내하기 위해 먼저 정수로 변환합니다. CSV는 문자열을 넘기고 같은 검증 함수를 사용합니다. 태그 분리와 모델 생성이 한곳에서 이루어집니다.

<details>
<summary>코드 보기 · CLI와 CSV에서 같은 거래 생성 함수 호출</summary>

[budget_app/cli.py · 75–82행](../budget_app/cli.py#L75-L82)

```python
def ask_details(categories: set[str]) -> TransactionDetails:
    type_value = valid_type(input("타입(income/expense): "))
    print(f"등록 카테고리: {', '.join(sorted(categories))}")
    category_name = require_category(input("카테고리: "), categories)
    amount = positive_int(input("금액(양수 정수): "), "금액")
    memo = input("메모(선택): ")
    tags = input("태그(쉼표로 구분, 선택): ")
    return TransactionDetails.from_input(type_value, category_name, amount, memo, tags)
```

[budget_app/csv_io.py · 27–31행](../budget_app/csv_io.py#L27-L31)

```python
details = TransactionDetails.from_input(
    row["type"], row["category"], row["amount"], row.get("memo") or "", row.get("tags") or "",
)
require_category(details.category, categories)
yield Transaction.create(valid_date(row["date"]), details)
```

[budget_app/models.py · 120–127행](../budget_app/models.py#L120-L127)

```python
@staticmethod
def from_input(kind: str, category: str, amount: str | int, memo: str = "", tags: str = "") -> TransactionDetails:
    """CLI가 검사한 정수와 CSV 셀을 동일한 거래 모델로 변환한다."""
    return TransactionDetails(
        type=valid_type(kind),
        amount=positive_int(amount, "금액") if isinstance(amount, str) else amount,
        category=category, memo=memo, tags=split_tags(tags),
    )
```

</details>

**파일 처리는 어디로 옮겼나요?**　서비스는 조회 조건과 작업 순서를 정하고 CSV의 열 순서와 파일 쓰기는 [csv_io.py](../budget_app/csv_io.py), 백업 경로 보호와 ZIP 압축은 [backup.py](../budget_app/backup.py)에서 처리합니다.

<details>
<summary>코드 보기 · 서비스의 위임과 CSV·ZIP 파일 생성</summary>

[budget_app/service.py · 142–155행](../budget_app/service.py#L142-L155)

```python
def import_csv(self, source: Path) -> int:
    """반영 건수를 반환한다. 행 검증 실패 시 LedgerError와 함께 배치 전체를 취소한다."""
    self.files.check_csv_path(source)
    with closing(csv_transactions(source, self.categories())) as transactions:
        return self.repository.merge_batch(transactions)

def export_csv(self, target: Path, window: DateWindow) -> int:
    self.files.check_csv_path(target)
    protect_backup(self.files, target)
    with closing(self.search(TransactionFilter(window=window))) as rows:
        return write_csv(target, rows)

def backup(self) -> Path:
    return create_backup(self.files)
```

[budget_app/csv_io.py · 38–47행](../budget_app/csv_io.py#L38-L47)

```python
def write_csv(target: Path, rows: Iterable[Transaction]) -> int:
    count = 0
    with atomic_path(target) as staged:
        with staged.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(CSV_COLUMNS)
            for row in rows:
                writer.writerow((row.date, row.type, row.category, row.amount, row.memo, ",".join(row.tags)))
                count += 1
    return count
```

[budget_app/backup.py · 13–28행](../budget_app/backup.py#L13-L28)

```python
def protect_backup(files: DataFiles, target: Path) -> None:
    destination = target.resolve()
    if destination.parent == (files.directory / "backups").resolve() and destination.match(BACKUP_PATTERN):
        raise LedgerError("백업 ZIP을 CSV로 덮어쓸 수 없습니다.", "--out에 별도의 CSV 파일 이름을 지정하세요.")


def create_backup(files: DataFiles) -> Path:
    folder = files.directory / "backups"
    folder.mkdir(exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    path = folder / f"ledger_{timestamp}.zip"
    with atomic_path(path) as staged:
        with ZipFile(staged, "w", compression=ZIP_DEFLATED) as archive:
            for source in files.records:
                archive.write(source, arcname=source.name)
    return path
```

</details>

**추가 질문 · 왜 나눴나요?**　“한 가지 규칙이 바뀌었을 때 고칠 곳을 쉽게 찾고, 여러 명령이 같은 규칙을 쓰도록 모듈을 나눴습니다. 예를 들어 거래 추가, 수정, CSV 가져오기에 날짜 검사 코드를 각각 작성하면 한 곳만 수정했을 때 같은 날짜가 어떤 명령에서는 통과하고 다른 명령에서는 거부될 수 있습니다. 그래서 세 경로가 모두 [`models.py`](../budget_app/models.py)의 [`valid_date()`](../budget_app/models.py#L20)를 호출하도록 했습니다. 날짜 오류가 생기면 이 함수에 입력값을 직접 넣어 확인한 다음, 각 명령이 오류를 제대로 처리하는지 검사할 수 있습니다.” [날짜 검증](../budget_app/models.py#L20) · [거래 추가](../budget_app/cli.py#L85) · [거래 수정](../budget_app/service.py#L91) · [CSV 가져오기](../budget_app/csv_io.py#L14)

**공통 날짜 검증**　형식과 달력상 존재 여부를 한 함수에서 확인합니다. 이 함수만 호출해 윤년 경계를 테스트할 수 있습니다.

<details>
<summary>구현 코드 보기 · valid_date</summary>

[budget_app/models.py · valid_date · 20–27행](../budget_app/models.py#L20-L27)

```python
def valid_date(value: str) -> str:
    value = value.strip()
    try:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            raise ValueError
        return date.fromisoformat(value).isoformat()
    except ValueError:
        raise LedgerError(f"날짜가 올바르지 않습니다 ({value!r}).", "실제로 존재하는 날짜를 YYYY-MM-DD로 입력하세요. 예: 2024-02-29") from None
```

</details>

**추가 경로의 재사용**　새 거래를 만들 때도 같은 날짜 검사를 거칩니다.

<details>
<summary>구현 코드 보기 · LedgerService.add</summary>

[budget_app/service.py · LedgerService.add · 85–87행](../budget_app/service.py#L85-L87)

```python
def add(self, date_value: str, details: TransactionDetails) -> Transaction:
    require_category(details.category, self.categories())
    transaction = Transaction.create(valid_date(date_value), details)
```

</details>

**가져오기 경로의 재사용**　CSV에 적힌 날짜도 같은 함수를 통과합니다. 검사 기준을 바꾸는 위치가 한곳으로 모입니다.

<details>
<summary>구현 코드 보기 · csv_transactions</summary>

[budget_app/csv_io.py · csv_transactions · 31–31행](../budget_app/csv_io.py#L31-L31)

```python
yield Transaction.create(valid_date(row["date"]), details)
```

</details>

**추가 질문 · 모듈 분리가 테스트에 어떤 도움이 되나요?**　윤년 처리를 점검한다면 파일을 만들거나 콘솔에 거래를 입력할 필요 없이 `valid_date("2024-02-29")`는 통과하고 `valid_date("2023-02-29")`는 `LedgerError`를 발생시키는지 확인할 수 있습니다. 그다음 CLI 테스트에서 잘못된 날짜를 입력했을 때 종료 코드가 1인지, 기존 파일이 보존됐는지 확인합니다. 이렇게 단계별로 검사하면 날짜 계산과 파일 처리 중 어디에서 문제가 생겼는지 좁힐 수 있습니다. [입력 오류와 파일 보존 테스트](../tests/test_cli.py#L121)

#### 데모에서 무엇을 확인했나요?

1. [거래 수정 통합 테스트](../demo.py#L284-L285)에서 날짜를 1월 7일로 바꾼 거래가 6일 거래보다 앞에 표시됐습니다. 금액 5,000원과 변경된 유형도 확인했습니다.
2. [공통 변환 비교](../demo.py#L286-L293)에서 정수 `15000`과 문자열 `"15000"`을 각각 넣자 두 결과가 같았습니다. `meal, work, meal`은 두 경우 모두 `("meal", "work")`로 정리됐습니다.

데모는 두 입력 형식을 직접 비교합니다. [별도 테스트](../tests/test_service.py#L60-L69)는 대화형 입력 함수와 실제 CSV 파일 읽기까지 거쳐 같은 거래 내용이 만들어지는지 검사합니다.

<details>
<summary>코드 보기 · 두 입력 형식과 실제 입력 경로 비교</summary>

[demo.py · 284–293행](../demo.py#L284-L293)

```python
print("날짜를 바꾸면 조회 순서도 바뀌는지 통합 테스트로 확인합니다.")
self.test("test_update_delete_and_protection")
self.action("공통 입력 처리", 'TransactionDetails.from_input("expense", "food", amount, "점심", "meal, work, meal")',
            goal="CLI가 넘기는 정수와 CSV가 넘기는 문자열로 같은 거래 내용이 만들어지는지 비교합니다.")
direct = TransactionDetails.from_input("expense", "food", 15000, "점심", "meal, work, meal")
imported = TransactionDetails.from_input("expense", "food", "15000", "점심", "meal, work, meal")
print("CLI 입력 결과", direct)
print("CSV 입력 결과", imported)
check(direct == imported and direct.tags == ("meal", "work"), "공통 변환 결과 불일치")
return "수정 후 최신순 유지 · 두 입력 경로의 금액과 중복 제거된 태그가 일치합니다."
```

[tests/test_service.py · 60–69행](../tests/test_service.py#L60-L69)

```python
def test_interactive_and_csv_fields_match(self):
    responses = ["expense", "food", "15000", "점심", "meal, work, meal"]
    with patch("builtins.input", side_effect=responses), redirect_stdout(io.StringIO()):
        details = ask_details({"food"})
    source = self.files.directory / "input.csv"
    source.write_text('date,type,category,amount,memo,tags\n'
                      '2024-01-15,expense,food,15000,점심,"meal, work, meal"\n', encoding="utf-8")
    row, = csv_transactions(source, {"food"})
    self.assertEqual(details.tags, ("meal", "work"))
    self.assertEqual(details, TransactionDetails(row.type, row.amount, row.category, row.memo, row.tags))
```

</details>

### 2-2. 최소 두 클래스의 책임 경계를 어떻게 정했는가?

**핵심 답변**　“한 건의 값만 보고 판단할 수 있는 것은 [models.py의 `TransactionDetails`와 `Transaction`](../budget_app/models.py#L103-L174), 다른 거래나 등록 목록까지 확인해야 하는 것은 [service.py의 `LedgerService`](../budget_app/service.py#L50-L105), ID를 찾고 파일에 반영하는 일은 [storage.py의 `TransactionRepository`](../budget_app/storage.py#L136-L160)에 맡겼습니다. **판단에 어떤 정보가 필요한가**를 기준으로 나눴습니다.”

**자동 시연**　`python demo.py 2-2 --step` · [객체 비교 → 잘못된 요청 거부 → 정상 수정 후 재조회](../demo.py#L295-L345)

**2-1과 어떻게 다른가요?**　2-1은 관련 코드를 어느 파일에 모았는지 묻습니다. 2-2는 그 안의 객체가 무엇을 알고 어디까지 결정하는지 묻습니다. 예를 들어 같은 [service.py](../budget_app/service.py)에 있어도 `LedgerService`는 거래를 모으고 `MonthlySummary`는 집계된 숫자로 사용률을 계산합니다.

#### 앱 클래스 14개 한눈에 보기

클래스 이름을 누르면 선언 위치로, 파일 이름을 누르면 파일 전체로 이동합니다.

**입력과 오류 처리**

| 클래스 · 선언 위치 | 맡은 일 | 사용 예 |
| --- | --- | --- |
| [`Parser`](../budget_app/cli.py#L52) · [cli.py](../budget_app/cli.py) | 명령과 옵션을 해석하고 잘못된 사용법을 앱의 오류 형식으로 바꿉니다. | 없는 옵션을 쓰면 도움말을 안내합니다. |
| [`LedgerError`](../budget_app/models.py#L14) · [models.py](../budget_app/models.py) | 실패 원인과 해결 힌트를 함께 담는 예외입니다. | 거래 ID가 없으면 목록에서 ID를 확인하라는 힌트를 전달합니다. |

**거래와 반복 규칙**

| 클래스 · 선언 위치 | 맡은 일 | 사용 예 |
| --- | --- | --- |
| [`TransactionDetails`](../budget_app/models.py#L104) · [models.py](../budget_app/models.py) | 거래에 공통으로 필요한 값과 검증 규칙을 담습니다. | 식비 지출 15,000원과 메모, 태그를 담습니다. |
| [`Transaction`](../budget_app/models.py#L147) · [models.py](../budget_app/models.py) | 거래 내용에 ID·거래일·등록 시각을 붙이고 정렬 기준을 제공합니다. | 같은 날 같은 금액을 두 번 결제해도 ID로 구별합니다. |
| [`RecurringRule`](../budget_app/models.py#L178) · [models.py](../budget_app/models.py) | 매달 적용할 일자와 거래 내용을 묶어 둡니다. | 매월 15일에 적용할 구독료 규칙을 보관합니다. |

**검색과 월별 요약**

| 클래스 · 선언 위치 | 맡은 일 | 사용 예 |
| --- | --- | --- |
| [`DateWindow`](../budget_app/models.py#L199) · [models.py](../budget_app/models.py) | 날짜가 지정한 월 또는 시작일·종료일 범위에 드는지 검사합니다. | 1월 31일은 1월 조회에 포함하고 2월 1일은 제외합니다. |
| [`TransactionFilter`](../budget_app/models.py#L213) · [models.py](../budget_app/models.py) | 기간·카테고리·유형·메모·태그 중 지정한 조건을 모두 만족하는지 검사합니다. | 1월 식비 중 메모에 ‘점심’이 있는 거래를 고릅니다. |
| [`LedgerService`](../budget_app/service.py#L50) · [service.py](../budget_app/service.py) | 여러 자료를 조회해 업무 규칙을 적용하고 저장소에 변경을 요청합니다. | 거래나 반복 규칙에서 쓰는 카테고리의 삭제를 막습니다. |
| [`MonthlySummary`](../budget_app/service.py#L28) · [service.py](../budget_app/service.py) | 월별 집계 결과를 담고 잔액·예산 사용률·초과액을 계산합니다. | 예산 10,000원에 지출 12,000원이면 사용률 120%, 초과액 2,000원입니다. |

**데이터 폴더와 저장소**

| 클래스 · 선언 위치 | 맡은 일 | 사용 예 |
| --- | --- | --- |
| [`DataFiles`](../budget_app/storage.py#L80) · [storage.py](../budget_app/storage.py) | 파일 경로와 폴더 잠금을 관리하고 누락된 파일을 만듭니다. | 빈 폴더에서 처음 실행하면 JSONL 4개를 준비합니다. |
| [`TransactionRepository`](../budget_app/storage.py#L136) · [storage.py](../budget_app/storage.py) | 거래를 최신순으로 읽고 ID로 찾거나 거래 파일을 다시 씁니다. | 수정 전 행을 빼고 수정본을 새 날짜 순서에 맞춰 넣습니다. |
| [`CategoryRepository`](../budget_app/storage.py#L204) · [storage.py](../budget_app/storage.py) | 등록된 카테고리 이름을 읽고 저장합니다. | 다시 실행해도 추가한 식비 카테고리가 목록에 나옵니다. |
| [`BudgetRepository`](../budget_app/storage.py#L215) · [storage.py](../budget_app/storage.py) | 월별 예산을 조회하고 설정합니다. | 1월 예산만 바꾸고 2월 예산은 유지합니다. |
| [`RecurringRepository`](../budget_app/storage.py#L234) · [storage.py](../budget_app/storage.py) | 반복 규칙 목록을 읽고 저장합니다. | 다음 실행에도 매월 15일 구독료 규칙을 불러옵니다. |

**검색 예시**　‘1월 식비 중 점심’을 찾을 때 [`LedgerService.search()`](../budget_app/service.py#L111-L116)가 [거래 저장소](../budget_app/storage.py#L140-L147)에서 한 건씩 받습니다. [`TransactionFilter.matches()`](../budget_app/models.py#L220)는 [`DateWindow.contains()`](../budget_app/models.py#L204-L209)에 1월인지 묻고, 카테고리와 메모까지 일치한 거래만 서비스가 전달합니다.

<details>
<summary>데모·성능 실험·테스트에 쓰는 보조 클래스 6개</summary>

| 클래스 · 선언 위치 | 맡은 일 | 사용 예 |
| --- | --- | --- |
| [`Demo`](../demo.py#L43) · [demo.py](../demo.py) | 동료평가 문항별 시연을 진행하고 결과를 확인합니다. | 2-2에서 거래를 수정한 뒤 파일을 다시 열어 확인합니다. |
| [`EarlyStopLedger`](../tools/compare_performance.py#L26) · [compare_performance.py](../tools/compare_performance.py) | 최신순 파일에서 조회 시작일보다 오래된 거래를 만나면 읽기를 멈추는 실험용 서비스입니다. | 12월만 조회하면 11월 거래에서 멈춥니다. 기본 앱에는 적용하지 않았습니다. |
| [`Counters`](../tools/compare_performance.py#L48) · [compare_performance.py](../tools/compare_performance.py) | Windows의 메모리 측정값을 받는 함수 내부 자료 구조입니다. | 성능 실험에서 최대 메모리 사용량을 구합니다. |
| [`LedgerCliTests`](../tests/test_cli.py#L25) · [test_cli.py](../tests/test_cli.py) | 실제 CLI 명령의 출력과 종료 코드, 파일 상태를 검사합니다. | 잘못된 입력 후 기존 파일이 유지되는지 확인합니다. |
| [`ServiceTests`](../tests/test_service.py#L17) · [test_service.py](../tests/test_service.py) | 모델과 서비스를 직접 호출해 업무 규칙을 검사합니다. | 0원 예산을 거부하고 이전 예산을 보존하는지 확인합니다. |
| [`ExperimentTests`](../tools/test_compare_performance.py#L13) · [test_compare_performance.py](../tools/test_compare_performance.py) | 성능 실험의 결과와 조기 종료의 한계를 검사합니다. | 읽지 않은 뒷부분의 손상을 감지하지 못하는 경우를 확인합니다. |

</details>

#### 거래 한 건을 저장할 때 누가 무엇을 판단하나요?

| 상황 | 판단에 필요한 정보 | 담당 클래스와 결과 |
| --- | --- | --- |
| 지출 금액이 0원 | 금액 자체 | [TransactionDetails](../budget_app/models.py#L111-L118)가 객체 생성 중 거부 |
| 금액은 1,000원인데 `unknown` 카테고리가 없음 | 현재 가계부의 등록 목록 | [LedgerService](../budget_app/service.py#L85-L89)가 목록을 조회해 등록 여부를 검사하고 저장 중단 |
| 유효한 거래를 새로 등록 | 거래 내용, 거래일, 식별 정보 | [Transaction.create](../budget_app/models.py#L152-L159)가 ID와 등록 시각을 붙여 거래 생성 |
| 같은 ID의 금액을 수정 | 원래 거래와 변경할 필드 | [LedgerService.update](../budget_app/service.py#L91-L105)가 기존 ID와 등록 시각을 유지한 수정본 생성 |
| 수정본을 다음 실행에도 유지 | 파일 경로, 기존 행과 정렬 순서 | [TransactionRepository.rewrite](../budget_app/storage.py#L156-L160)가 이전 행을 제외하고 수정본을 병합 |

**① 왜 거래 내용과 거래를 두 클래스로 나눴나요?**　[`TransactionDetails`](../budget_app/models.py#L103-L118)는 유형·금액·카테고리·메모·태그만 담습니다. 예를 들어 매달 15일에 낼 구독료는 금액과 카테고리가 정해져 있어도 이번 달 거래가 아직 발생하지 않았을 수 있습니다. [`RecurringRule`](../budget_app/models.py#L177-L195)은 이 내용과 반복할 일을 보관합니다. [`Transaction`](../budget_app/models.py#L146-L159)은 같은 필드를 상속하고 실제 거래를 구별할 ID·날짜·등록 시각을 추가합니다. 그래서 반복 규칙을 만들 때 가짜 거래 ID나 날짜를 채울 필요가 없습니다.

<details>
<summary>코드 보기 · 공통 거래 내용, 실제 거래, 반복 규칙</summary>

[budget_app/models.py · 103–118행](../budget_app/models.py#L103-L118)

```python
@dataclass(frozen=True)
class TransactionDetails:
    type: TransactionType
    amount: int
    category: str
    memo: str = ""
    tags: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        require_positive(self.amount, "금액")
        object.__setattr__(self, "type", valid_type(self.type))
        object.__setattr__(self, "category", valid_category(self.category))
        if not isinstance(self.memo, str) or not isinstance(self.tags, tuple) or not all(
            isinstance(tag, str) for tag in self.tags
        ):
            raise LedgerError("메모 또는 태그 형식이 올바르지 않습니다.", "문자열 메모와 문자열 튜플을 사용하세요.")
```

[budget_app/models.py · 146–159행](../budget_app/models.py#L146-L159)

```python
@dataclass(frozen=True, kw_only=True)
class Transaction(TransactionDetails):
    id: str
    date: str
    created_at: str

    @classmethod
    def create(cls, date_value: str, details: TransactionDetails, transaction_id: str | None = None) -> Transaction:
        return cls(
            details.type, details.amount, details.category, details.memo, details.tags,
            id=transaction_id or f"TX-{uuid4().hex}", date=date_value,
            created_at=datetime.now(timezone.utc).isoformat(timespec="microseconds"),
        )
```

[budget_app/models.py · 177–185행](../budget_app/models.py#L177-L185)

```python
@dataclass(frozen=True)
class RecurringRule:
    id: str
    day: int
    details: TransactionDetails

    def __post_init__(self) -> None:
        valid_day(self.day)
```

</details>

**② 왜 모델에서 카테고리 등록 여부까지 검사하지 않나요?**　이름이 빈 문자열인지는 [모델의 값 검사](../budget_app/models.py#L70-L75)만으로 알 수 있습니다. 하지만 `food`가 등록됐는지는 데이터 폴더마다 다릅니다. [서비스](../budget_app/service.py#L85-L89)가 현재 목록을 구해 [`require_category()`](../budget_app/models.py#L77-L81)에 넘깁니다. 따라서 거래 객체를 만들 때마다 파일을 열 필요가 없고 CSV에서도 같은 함수에 목록을 전달할 수 있습니다.

<details>
<summary>코드 보기 · 이름 형식 검사와 등록 목록 대조</summary>

[budget_app/models.py · 70–81행](../budget_app/models.py#L70-L81)

```python
def valid_category(value: str) -> str:
    value = value.strip() if isinstance(value, str) else ""
    if not value or not value.isprintable():
        raise LedgerError("카테고리 이름이 비어 있거나 제어 문자가 들어 있습니다.", "표시할 수 있는 이름을 입력하세요. 예: food")
    return value


def require_category(name: str, categories: set[str]) -> str:
    name = valid_category(name)
    if name not in categories:
        raise LedgerError(f"등록되지 않은 카테고리입니다 ({name!r}).", "category list로 확인하거나 category add로 먼저 등록하세요.")
    return name
```

[budget_app/service.py · 85–89행](../budget_app/service.py#L85-L89)

```python
def add(self, date_value: str, details: TransactionDetails) -> Transaction:
    require_category(details.category, self.categories())
    transaction = Transaction.create(valid_date(date_value), details)
    self.repository.rewrite((transaction,))
    return transaction
```

[budget_app/csv_io.py · 27–31행](../budget_app/csv_io.py#L27-L31)

```python
details = TransactionDetails.from_input(
    row["type"], row["category"], row["amount"], row.get("memo") or "", row.get("tags") or "",
)
require_category(details.category, categories)
yield Transaction.create(valid_date(row["date"]), details)
```

</details>

**③ 여러 파일에 걸친 규칙은 누가 맡나요?**　카테고리 삭제를 예로 들면 [`LedgerService.remove_category()`](../budget_app/service.py#L69-L78)가 기존 거래와 반복 규칙을 확인합니다. 거래가 한 건도 없어도 다음 달 반복 규칙이 참조 중이면 삭제를 막습니다. 카테고리 저장소가 다른 두 파일의 구조까지 알 필요가 없습니다.

<details>
<summary>코드 보기 · 사용 중인 카테고리 보호와 반복 규칙 삭제 후 재시도</summary>

[budget_app/service.py · 69–78행](../budget_app/service.py#L69-L78)

```python
def remove_category(self, name: str) -> str:
    categories = self.categories()
    name = require_category(name, categories)
    with closing(self.repository.iter_transactions()) as transactions:
        if any(transaction.category == name for transaction in transactions):
            raise LedgerError(f"거래가 사용 중인 카테고리입니다 ({name!r}).", "search --category로 거래를 찾고 update --id ID --category 대체이름으로 등록된 카테고리에 옮기세요.")
    if any(rule.details.category == name for rule in self.rules()):
        raise LedgerError(f"반복 규칙이 사용 중인 카테고리입니다 ({name!r}).", "recurring list로 확인하고 관련 규칙을 삭제하세요.")
    self.category_store.save(categories - {name})
    return name
```

[tests/test_service.py · 71–86행](../tests/test_service.py#L71-L86)

```python
def test_rule_and_category_stores(self):
    self.service.add_category("rent")
    details = TransactionDetails("expense", 100, "rent")
    for day in (0, 32, True, 2.5):
        with self.assertRaises(LedgerError):
            self.service.add_rule(day, details)
    self.assertEqual(self.service.rules(), [])
    rule = self.service.add_rule(31, details)
    reopened = LedgerService(self.files)
    self.assertEqual(reopened.rules(), [rule])
    with self.assertRaises(LedgerError):
        reopened.remove_category("rent")
    reopened.remove_rule(rule.id)
    reopened.remove_category("rent")
    self.assertEqual(self.service.categories(), {"food"})
    self.assertEqual(self.service.rules(), [])
```

</details>

**각 파일을 누가 관리하나요?**　[`LedgerService`](../budget_app/service.py#L50-L57)는 어떤 변경을 허용할지 결정합니다. 각 저장소는 담당 파일의 형식과 읽고 쓰는 방법을 압니다.

| 저장소 | 담당 파일 | 주요 메서드 |
| --- | --- | --- |
| [TransactionRepository](../budget_app/storage.py#L136-L192) | `transactions.jsonl` | `iter_transactions`, `get`, `rewrite`, `merge_batch` |
| [CategoryRepository](../budget_app/storage.py#L203-L211) | `categories.jsonl` | `all`, `save` |
| [BudgetRepository](../budget_app/storage.py#L214-L229) | `budgets.jsonl` | `get`, `set` |
| [RecurringRepository](../budget_app/storage.py#L233-L241) | `recurring.jsonl` | `all`, `save` |

<details>
<summary>코드 보기 · 서비스와 네 저장소 연결</summary>

[budget_app/service.py · 50–57행](../budget_app/service.py#L50-L57)

```python
class LedgerService:
    def __init__(self, files: DataFiles) -> None:
        self.files = files
        self.repository = TransactionRepository(files.transactions)
        self.category_store = CategoryRepository(files.categories)
        self.budget_store = BudgetRepository(files.budgets)
        self.rule_store = RecurringRepository(files.recurring)
```

[budget_app/storage.py · 203–241행](../budget_app/storage.py#L203-L241)

```python
@dataclass(frozen=True)
class CategoryRepository:
    path: Path

    def all(self) -> set[str]:
        return set(read_rows(self.path, decode_category))

    def save(self, categories: set[str]) -> None:
        replace_rows(self.path, ({"name": name} for name in sorted(categories)))


@dataclass(frozen=True)
class BudgetRepository:
    path: Path

    def set(self, month: str, amount: int) -> int | None:
        budgets = dict(read_rows(self.path, decode_budget))
        previous = budgets.get(month)
        budgets[month] = amount
        replace_rows(self.path, ({"month": key, "amount": value} for key, value in sorted(budgets.items())))
        return previous

    def get(self, month: str) -> int | None:
        with closing(read_rows(self.path, decode_budget)) as budgets:
            for key, amount in budgets:
                if key == month:
                    return amount
        return None


@dataclass(frozen=True)
class RecurringRepository:
    path: Path

    def all(self) -> list[RecurringRule]:
        return list(read_rows(self.path, RecurringRule.from_row))

    def save(self, rules: Iterable[RecurringRule]) -> None:
        replace_rows(self.path, (rule.to_row() for rule in rules))
```

</details>

#### 15,000원을 2,500원으로 수정하면 원본은 어떻게 되나요?

**1. 조회**　[`TransactionRepository.get()`](../budget_app/storage.py#L149-L154)이 ID에 맞는 거래를 찾아 반환합니다. ID가 없으면 오류가 발생하므로 수정본을 쓰는 단계까지 가지 않습니다.

<details>
<summary>코드 보기 · 기존 거래 조회</summary>

[budget_app/storage.py · 149–154행](../budget_app/storage.py#L149-L154)

```python
def get(self, transaction_id: str) -> Transaction:
    with closing(self.iter_transactions()) as rows:
        for transaction in rows:
            if transaction.id == transaction_id:
                return transaction
    raise LedgerError(f"해당 ID의 거래가 없습니다 ({transaction_id!r}).", "list 또는 search로 거래 ID를 확인하세요.")
```

</details>

**2. 수정본 생성**　[`LedgerService.update()`](../budget_app/service.py#L91-L105)는 `"2500"`을 양의 정수로 변환하고 `replace()`로 새 거래 객체를 만듭니다. `frozen=True` 덕분에 기존 객체의 금액을 실수로 덮어쓰면 오류가 납니다. **객체는 두 개지만 거래 ID는 하나**입니다. 이 시점에 메모리의 원본은 여전히 15,000원입니다.

<details>
<summary>코드 보기 · 변경한 필드만 반영하고 ID와 등록 시각 유지</summary>

[budget_app/models.py · 146–150행](../budget_app/models.py#L146-L150)

```python
@dataclass(frozen=True, kw_only=True)
class Transaction(TransactionDetails):
    id: str
    date: str
    created_at: str
```

[budget_app/service.py · 91–105행](../budget_app/service.py#L91-L105)

```python
def update(self, transaction_id: str, changes: dict[str, str]) -> Transaction:
    current = self.repository.get(transaction_id)
    if not changes:
        raise LedgerError("수정할 항목이 없습니다.", "update --help에서 변경할 옵션을 확인하세요.")
    updated = replace(
        current,
        date=valid_date(changes.get("date", current.date)),
        type=valid_type(changes.get("type", current.type)),
        category=require_category(changes.get("category", current.category), self.categories()),
        amount=positive_int(changes["amount"], "금액") if "amount" in changes else current.amount,
        memo=changes.get("memo", current.memo),
        tags=split_tags(changes["tags"]) if "tags" in changes else current.tags,
    )
    self.repository.rewrite((updated,), remove_id=current.id)
    return updated
```

</details>

**3. 파일 반영**　[`rewrite()`](../budget_app/storage.py#L156-L160)는 기존 ID의 행을 제외한 뒤 [`order_key`](../budget_app/models.py#L172-L174)를 기준으로 수정본을 병합합니다. 임시 파일 쓰기가 성공해야 [`os.replace()`](../budget_app/storage.py#L26-L36)가 원본 경로를 교체합니다. 객체의 `frozen=True`는 메모리에서의 변경을 막고, 임시 파일과 교체 절차는 디스크에 불완전한 결과가 남는 것을 막습니다.

<details>
<summary>코드 보기 · 최신순 비교, 기존 행 제외, 임시 파일 교체</summary>

[budget_app/models.py · 172–174행](../budget_app/models.py#L172-L174)

```python
@property
def order_key(self) -> tuple[str, str, str]:
    return self.date, self.created_at, self.id
```

[budget_app/storage.py · 128–133행](../budget_app/storage.py#L128-L133)

```python
def newest_first(*streams: Iterable[Transaction]) -> Iterator[Transaction]:
    return heapq.merge(*streams, key=lambda transaction: transaction.order_key, reverse=True)


def write_transactions(path: Path, transactions: Iterable[Transaction]) -> None:
    write_rows(path, (asdict(transaction) for transaction in transactions))
```

[budget_app/storage.py · 156–160행](../budget_app/storage.py#L156-L160)

```python
def rewrite(self, additions: Iterable[Transaction] = (), *, remove_id: str | None = None) -> None:
    with atomic_path(self.path) as staged:
        with closing(self.iter_transactions()) as existing:
            retained = (transaction for transaction in existing if transaction.id != remove_id)
            write_transactions(staged, newest_first(retained, additions))
```

[budget_app/storage.py · 26–36행](../budget_app/storage.py#L26-L36)

```python
@contextmanager
def atomic_path(target: Path) -> Iterator[Path]:
    with NamedTemporaryFile(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent, delete=False) as temporary:
        staged = Path(temporary.name)
    try:
        yield staged
        with staged.open("r+b") as stream:
            os.fsync(stream.fileno())
        os.replace(staged, target)
    finally:
        staged.unlink(missing_ok=True)
```

</details>

#### 책임을 나누면서 실제로 개선된 점은 무엇인가요?

**CLI를 건너뛰어도 잘못된 금액이 저장되지 않습니다.**　이전에는 CLI에서만 차단하던 0원 거래와 예산을 직접 호출로 저장할 수 있었습니다. 이제 거래는 [객체 생성 시](../budget_app/models.py#L111-L118), 예산은 [서비스의 설정 단계](../budget_app/service.py#L134-L137)에서 같은 양수 규칙을 적용합니다. 오류가 나면 기존 거래와 예산이 보존되는지도 검사합니다.

<details>
<summary>코드 보기 · 공통 양수 검사와 저장 전후 비교</summary>

[budget_app/models.py · 40–43행](../budget_app/models.py#L40-L43)

```python
def require_positive(value: int, field: str) -> int:
    if type(value) is not int or value <= 0:
        raise LedgerError(f"{field} 값이 올바르지 않습니다 ({value!r}).", "0보다 큰 정수를 입력하세요. 예: 15000")
    return value
```

[budget_app/models.py · 111–118행](../budget_app/models.py#L111-L118)

```python
def __post_init__(self) -> None:
    require_positive(self.amount, "금액")
    object.__setattr__(self, "type", valid_type(self.type))
    object.__setattr__(self, "category", valid_category(self.category))
    if not isinstance(self.memo, str) or not isinstance(self.tags, tuple) or not all(
        isinstance(tag, str) for tag in self.tags
    ):
        raise LedgerError("메모 또는 태그 형식이 올바르지 않습니다.", "문자열 메모와 문자열 튜플을 사용하세요.")
```

[budget_app/service.py · 134–137행](../budget_app/service.py#L134-L137)

```python
def set_budget(self, month: str, amount: int) -> None:
    month = valid_month(month)
    previous = self.budget_store.set(month, require_positive(amount, "예산"))
    logging.getLogger("budget_app").debug("budget month=%s previous=%s new=%d", month, previous, amount)
```

[tests/test_service.py · 30–47행](../tests/test_service.py#L30-L47)

```python
def test_direct_transaction_validation(self):
    before = self.files.transactions.read_bytes()
    for amount in (0, -1, True, 1.5, "1000"):
        with self.subTest(amount=amount), self.assertRaises(LedgerError):
            self.service.add("2024-01-01", TransactionDetails("expense", amount, "food"))
    with self.assertRaises(LedgerError):
        self.service.update(self.item.id, {"amount": "0"})
    self.assertEqual(self.files.transactions.read_bytes(), before)
    self.assertEqual(list(self.service.latest(1)), [self.item])

def test_invalid_budget_preserves_previous_value(self):
    self.service.set_budget("2024-01", 50000)
    before = self.files.budgets.read_bytes()
    for month, amount in (("2024-13", 1), ("2024-01", 0), ("2024-01", -5), ("2024-01", True)):
        with self.subTest(month=month, amount=amount), self.assertRaises(LedgerError):
            self.service.set_budget(month, amount)
    self.assertEqual(self.files.budgets.read_bytes(), before)
    self.assertEqual(self.service.budget("2024-01"), 50000)
```

</details>

**표시 형식이 바뀌어도 예산 초과 판정은 같습니다.**　[`MonthlySummary`](../budget_app/service.py#L28-L47)는 지출과 예산만으로 사용률과 초과액을 각각 계산합니다. 예산 14,999원에 지출 15,000원이면 소수점 첫째 자리까지 표시한 사용률은 `100.0%`입니다. 그래도 지출에서 예산을 직접 빼면 1원 초과이므로 경고가 나옵니다. CLI는 계산 결과를 표시합니다.

<details>
<summary>코드 보기 · 반올림과 초과 판정을 분리한 계산 및 경계 테스트</summary>

[budget_app/service.py · 35–47행](../budget_app/service.py#L35-L47)

```python
@property
def balance(self) -> int:
    return self.income - self.expense

@property
def usage_rate(self) -> Decimal | None:
    if self.budget is None:
        return None
    return Decimal(self.expense) * 100 / self.budget

@property
def over_budget_by(self) -> int:
    return 0 if self.budget is None else max(0, self.expense - self.budget)
```

[tests/test_service.py · 49–58행](../tests/test_service.py#L49-L58)

```python
def test_summary_boundary_and_rounding(self):
    empty = self.service.summary("2024-01", 3)
    self.assertIsNone(empty.usage_rate)
    self.assertEqual(empty.over_budget_by, 0)
    for budget, excess in ((30000, 0), (15000, 0), (14999, 1)):
        self.service.set_budget("2024-01", budget)
        report = self.service.summary("2024-01", 3)
        self.assertEqual(report.usage_rate, Decimal(1500000) / budget)
        self.assertEqual(report.over_budget_by, excess)
    self.assertEqual(f"{report.usage_rate:.1f}", "100.0")
```

</details>

| 변경 요청 | 먼저 확인할 클래스와 이유 | 얻는 장점 |
| --- | --- | --- |
| 같은 날짜 거래의 순서 기준 변경 | [Transaction.order_key](../budget_app/models.py#L173)가 한 거래의 비교 값을 만듭니다. | 정렬과 병합이 같은 기준을 공유합니다. 기준이 바뀌면 기존 파일의 순서도 새 기준에 맞는지 확인해야 합니다. |
| 카테고리 삭제 조건 추가 | [LedgerService.remove_category](../budget_app/service.py#L69)가 거래와 반복 규칙의 사용 여부를 함께 판단합니다. | 정책을 한곳에서 읽고 사용 중인 경우와 미사용인 경우를 나눠 검증할 수 있습니다. |
| 거래 파일의 쓰기 방식 개선 | [TransactionRepository.rewrite](../budget_app/storage.py#L156)가 기존 행과 새 거래를 병합합니다. | 추가·수정·삭제가 같은 쓰기 절차를 재사용하므로 공통 경로에서 안전성을 개선할 수 있습니다. |

#### 데모 결과는 어떻게 해석하나요?

| 단계 | 실행 결과 | 확인한 책임 |
| --- | --- | --- |
| [객체 비교](../demo.py#L295-L308) | `15000 2500 True False` | 원본 15,000원, 수정본 2,500원, 같은 ID, 서로 다른 객체 |
| [잘못된 요청 3개](../demo.py#L309-L330) | 0원 거래·미등록 카테고리·0원 예산을 거부하고 JSONL 4개가 모두 이전과 바이트 단위로 일치 | 모델과 서비스가 저장 전에 오류를 차단 |
| [정상 수정 후 재조회](../demo.py#L332-L345) | 세션을 닫고 다시 열어 1월 15일 거래의 2,500원과 기존 ID·등록 시각 확인 | 저장소가 실제 파일에 수정본 반영 |

<details>
<summary>시연 코드 보기 · 객체, 거부된 요청, 저장 후 재조회</summary>

[demo.py · 295–308행](../demo.py#L295-L308)

```python
def q2_2(self):
    self.action("Python · 객체 생성과 수정본 비교",
                'details = TransactionDetails("expense", 15000, "food")\n'
                'original = Transaction.create("2024-01-15", details)\n'
                'edited = replace(original, amount=2500)')
    details = TransactionDetails("expense", 15000, "food")
    original = Transaction.create("2024-01-15", details)
    edited = replace(original, amount=2500)
    print("TransactionDetails · 입력한 금액, 유형, 카테고리", details)
    print("Transaction · 날짜와 ID를 부여한 거래", original)
    print("replace(original, amount=2500) →", edited)
    print("원본 금액 / 수정 금액 / 같은 ID / 같은 객체")
    print(original.amount, edited.amount, original.id == edited.id, original is edited)
    check(original.amount == 15000 and edited.id == original.id and original is not edited, "객체 복사")
```

[demo.py · 309–330행](../demo.py#L309-L330)

```python
self.action("모델과 서비스의 검증 경계",
            'TransactionDetails("expense", 0, "food")\n'
            'service.add("2024-01-15", TransactionDetails("expense", 1000, "unknown"))\n'
            'service.set_budget("2024-01", 0)',
            goal="CLI를 거치지 않고 호출해도 잘못된 값을 저장 전에 차단하는지 확인합니다.")
with self.files.session():
    service = LedgerService(self.files)
    before = [path.read_bytes() for path in self.files.records]
    for label, operation in (
        ("모델 · 0원 거래", lambda: TransactionDetails("expense", 0, "food")),
        ("서비스 · 미등록 카테고리", lambda: service.add(
            "2024-01-15", TransactionDetails("expense", 1000, "unknown"))),
        ("서비스 · 0원 예산", lambda: service.set_budget("2024-01", 0)),
    ):
        try:
            operation()
        except LedgerError as error:
            print(f"  {label} → 거부 · {error}")
        else:
            raise RuntimeError(f"{label} 검증 누락")
    check(before == [path.read_bytes() for path in self.files.records], "원본 변경")
    print("[검증] JSONL 4개의 내용이 모두 그대로입니다.")
```

[demo.py · 332–345행](../demo.py#L332-L345)

```python
self.action("정상 수정과 저장소 재조회",
            'service.update(item.id, {"amount": "2500"})\n'
            'LedgerService(files).repository.get(item.id)',
            goal="시연용 1월 15일 식비를 수정하고 저장된 금액과 ID를 새 저장소에서 확인합니다.")
with self.files.session():
    service = LedgerService(self.files)
    item = next(t for t in service.latest(5) if t.date == "2024-01-15")
    service.update(item.id, {"amount": "2500"})
with self.files.session():
    saved = LedgerService(self.files).repository.get(item.id)
check(saved.amount == 2500 and saved.id == item.id and saved.created_at == item.created_at,
      "수정 결과 불일치")
print(f"  {saved.id} · {item.amount:,}원 → {saved.amount:,}원 · 등록 시각 유지")
return "모델은 한 건의 값, 서비스는 업무 규칙, 저장소는 파일 반영과 재조회를 맡습니다."
```

</details>

### 2-3. 파일 기반 update/delete를 어떻게 안전하게 처리했는가?

**핵심 답변**　“수정과 삭제는 같은 폴더의 잠금을 잡고 ID를 확인한 뒤, 대상 행을 제외한 결과를 임시 파일에 씁니다. 수정할 때는 같은 ID의 수정본을 정렬 위치에 다시 넣습니다. 쓰기와 동기화가 끝난 뒤에만 `os.replace()`를 호출하므로 그 전에 실패하면 원본이 보존됩니다. 잠금은 두 명령이 서로의 갱신을 덮어쓰는 일을 막습니다.”

**자동 시연**　`python demo.py 2-3 --step` · [이 문항의 시연 코드](../demo.py#L347)

**명령이 세션에 진입하는 곳**　수정과 삭제 모두 같은 데이터 폴더의 세션에 들어갑니다. 이때 with 블록 안의 핸들러는 세션 준비가 끝난 뒤 실행됩니다.

<details>
<summary>구현 코드 보기 · execute</summary>

[budget_app/cli.py · execute · 294–298행](../budget_app/cli.py#L294-L298)

```python
def execute(args: argparse.Namespace) -> int:
    files = DataFiles(args.data_dir.resolve())
    with files.session():
        args.handler(LedgerService(files), args)
    return 0
```

</details>

**데이터 폴더 잠금 획득**　세션은 잠금 파일을 열고 lock_file을 호출합니다. 다른 명령이 폴더를 사용하고 있으면 오류를 반환하므로 ID 조회 단계에 들어가지 않습니다.

<details>
<summary>구현 코드 보기 · DataFiles.session</summary>

[budget_app/storage.py · DataFiles.session · 108–116행](../budget_app/storage.py#L108-L116)

```python
def session(self) -> Iterator[None]:
    self.directory.mkdir(parents=True, exist_ok=True)
    with self.lock_path.open("a+b") as lock:
        try:
            lock_file(lock)
        except OSError as error:
            if error.errno not in {errno.EACCES, errno.EAGAIN, errno.EDEADLK}:
                raise
            raise LedgerError("다른 명령이 이 데이터 폴더를 사용 중입니다.", "진행 중인 명령이 끝난 뒤 다시 실행하세요.") from None
```

</details>

**운영체제 잠금**　Windows에서는 파일의 첫 바이트를, 그 외 지원 환경에서는 파일을 배타적으로 잠급니다. 잠금 파일을 열어 둔 동안 다른 CLI의 동시 갱신을 막습니다.

<details>
<summary>구현 코드 보기 · lock_file</summary>

[budget_app/storage.py · lock_file · 67–76행](../budget_app/storage.py#L67-L76)

```python
def lock_file(stream: BinaryIO) -> None:
    stream.seek(0)
    if os.name == "nt":
        import msvcrt

        msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl

        fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
```

</details>

**수정 대상 ID 확인**　수정에서는 가장 먼저 저장소의 get으로 기존 거래를 찾습니다. 그 다음 변경할 필드가 있는지 검사합니다.

<details>
<summary>구현 코드 보기 · LedgerService.update</summary>

[budget_app/service.py · LedgerService.update · 91–94행](../budget_app/service.py#L91-L94)

```python
def update(self, transaction_id: str, changes: dict[str, str]) -> Transaction:
    current = self.repository.get(transaction_id)
    if not changes:
        raise LedgerError("수정할 항목이 없습니다.", "update --help에서 변경할 옵션을 확인하세요.")
```

</details>

**삭제 대상 ID 확인**　삭제도 get이 성공해야 다음 줄의 rewrite가 실행됩니다.

<details>
<summary>구현 코드 보기 · LedgerService.delete</summary>

[budget_app/service.py · LedgerService.delete · 107–109행](../budget_app/service.py#L107-L109)

```python
def delete(self, transaction_id: str) -> None:
    current = self.repository.get(transaction_id)
    self.repository.rewrite(remove_id=current.id)
```

</details>

**실제 ID 비교와 실패 처리**　저장소는 거래를 한 줄씩 확인합니다. 일치한 거래를 즉시 반환하며 끝까지 찾지 못하면 조회 방법을 담은 오류를 발생시킵니다.

<details>
<summary>구현 코드 보기 · TransactionRepository.get</summary>

[budget_app/storage.py · TransactionRepository.get · 149–154행](../budget_app/storage.py#L149-L154)

```python
def get(self, transaction_id: str) -> Transaction:
    with closing(self.iter_transactions()) as rows:
        for transaction in rows:
            if transaction.id == transaction_id:
                return transaction
    raise LedgerError(f"해당 ID의 거래가 없습니다 ({transaction_id!r}).", "list 또는 search로 거래 ID를 확인하세요.")
```

</details>

**수정본 구성**　replace로 검증된 변경본을 만들고 기존 ID를 제외 대상으로 지정합니다. 삭제에서는 위에서 본 것처럼 추가할 수정본을 넘기지 않습니다.

<details>
<summary>구현 코드 보기 · LedgerService.update</summary>

[budget_app/service.py · LedgerService.update · 95–105행](../budget_app/service.py#L95-L105)

```python
updated = replace(
    current,
    date=valid_date(changes.get("date", current.date)),
    type=valid_type(changes.get("type", current.type)),
    category=require_category(changes.get("category", current.category), self.categories()),
    amount=positive_int(changes["amount"], "금액") if "amount" in changes else current.amount,
    memo=changes.get("memo", current.memo),
    tags=split_tags(changes["tags"]) if "tags" in changes else current.tags,
)
self.repository.rewrite((updated,), remove_id=current.id)
return updated
```

</details>

**임시 파일에 결과 기록**　기존 행 중 대상 ID만 제외합니다. 수정본이 있으면 최신순으로 병합하고 결과를 임시 경로에 씁니다.

<details>
<summary>구현 코드 보기 · TransactionRepository.rewrite</summary>

[budget_app/storage.py · TransactionRepository.rewrite · 156–160행](../budget_app/storage.py#L156-L160)

```python
def rewrite(self, additions: Iterable[Transaction] = (), *, remove_id: str | None = None) -> None:
    with atomic_path(self.path) as staged:
        with closing(self.iter_transactions()) as existing:
            retained = (transaction for transaction in existing if transaction.id != remove_id)
            write_transactions(staged, newest_first(retained, additions))
```

</details>

**원본 교체와 정리**　임시 파일은 대상과 같은 폴더에 만듭니다. yield에서 위 쓰기 코드가 실행됩니다. 정상 복귀하면 fsync로 동기화한 뒤 os.replace로 교체합니다. 쓰기 중 예외가 나면 교체를 건너뛰고 finally에서 임시 경로를 정리합니다.

<details>
<summary>구현 코드 보기 · atomic_path</summary>

[budget_app/storage.py · atomic_path · 27–36행](../budget_app/storage.py#L27-L36)

```python
def atomic_path(target: Path) -> Iterator[Path]:
    with NamedTemporaryFile(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent, delete=False) as temporary:
        staged = Path(temporary.name)
    try:
        yield staged
        with staged.open("r+b") as stream:
            os.fsync(stream.fileno())
        os.replace(staged, target)
    finally:
        staged.unlink(missing_ok=True)
```

</details>

**실패를 실제로 검사하는 방법**　교체 시점에 권한 오류를 일으킵니다. 명령이 실패하고 원본 바이트가 유지되며 임시 파일이 정리됐는지 따로 검증합니다.

<details>
<summary>테스트 코드 보기 · LedgerCliTests.test_atomic_replace_failure_and_protected_export_path</summary>

[tests/test_cli.py · LedgerCliTests.test_atomic_replace_failure_and_protected_export_path · 251–255행](https://github.com/hollith7-web/budget-ledger/blob/01768de31b71fdb8c16ea65431124169adc24277/tests/test_cli.py#L251-L255)

```python
before = self.files.transactions.read_bytes()
with patch("budget_app.storage.os.replace", side_effect=PermissionError("교체 실패")), redirect_stderr(StringIO()):
    self.assertEqual(main(["--data-dir", str(self.data), "delete", "--id", item]), 1)
self.assertEqual(self.files.transactions.read_bytes(), before)
self.assertFalse(list(self.data.glob("*.tmp")))
```

</details>

**추가 질문 · 원자적 교체와 잠금이 둘 다 필요한 이유는요?** 교체는 완성된 파일을 한 번에 보이게 합니다. 잠금은 두 명령이 같은 옛 파일을 읽고 따로 결과를 만들어 나중 쓰기가 먼저 쓰기를 지워 버리는 상황을 막습니다. 교체 실패 시 원본 바이트가 같은지, 다른 명령이 잠금 중일 때 종료 코드 1인지 별도 테스트로 확인합니다. [저장소](../budget_app/storage.py) · [실패 주입 테스트](../tests/test_cli.py)

**개념**　원자적 교체는 완성된 새 파일을 대상 경로에 한 번에 반영하는 방식입니다. 동시 실행 잠금은 두 명령이 오래된 상태를 바탕으로 각자 덮어쓰는 일을 막습니다.

<details>
<summary>데모 실행 명령 보기</summary>

```powershell
python -m unittest discover -s tests -k atomic_replace_failure -v
python -m unittest discover -s tests -k file_lock -v
```

</details>

**실행 결과**　두 테스트가 각각 OK였습니다. 교체 실패를 강제로 발생시킨 삭제는 코드 1을 반환했고 원본 바이트가 같았습니다. 잠금 중 두 번째 명령은 차단되고 잠금을 해제한 후 정상 실행됐습니다.

## 항목 3. Python 구현 원리

### 3-1. list/search 스트리밍을 어떻게 구현했고 왜 유리한가?

**핵심 답변**　“목록과 검색 모두 거래를 한 건씩 받아 처리합니다. 목록은 요청한 건수에서 멈추고, 검색은 조건에 맞는 거래만 화면에 보냅니다. 거래 전체를 메모리에 쌓거나 조회할 때 다시 정렬할 필요가 없습니다.”

**① 한 줄씩 읽기**　[`read_rows()`](../budget_app/storage.py#L39-L53)가 JSONL 한 줄을 해석합니다. [`iter_transactions()`](../budget_app/storage.py#L140-L147)는 그 결과가 최신순인지 확인하고 `yield transaction`으로 거래 한 건을 전달합니다.

<details>
<summary>코드 보기 · JSONL 한 줄이 거래 한 건으로 전달되는 과정</summary>

[storage.py · read_rows · 39–53행](../budget_app/storage.py#L39-L53)

```python
def read_rows(path: Path, decode: Callable[[dict[str, object]], T]) -> Iterator[T]:
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise ValueError("JSON 객체가 필요합니다.")
                yield decode(row)
            except (ValueError, KeyError, LedgerError) as error:
                raise LedgerError(
                    f"{path.name} {line_number}행을 읽을 수 없습니다. {error}",
                    "데이터 폴더를 복사해 보존한 뒤 해당 행을 확인하거나 정상 백업으로 복구하세요.",
                ) from None
```

[storage.py · iter_transactions · 140–147행](../budget_app/storage.py#L140-L147)

```python
def iter_transactions(self) -> Iterator[Transaction]:
    previous_key: tuple[str, str, str] | None = None
    with closing(read_rows(self.path, Transaction.from_row)) as rows:
        for transaction in rows:
            if previous_key is not None and transaction.order_key >= previous_key:
                raise LedgerError("거래 저장 파일의 순서가 올바르지 않거나 동일한 거래가 반복됩니다.", "정상 백업으로 복구하거나 CSV로 작성해 import 하세요.")
            previous_key = transaction.order_key
            yield transaction
```

</details>

**② 목록에서 멈추기**　[`list --limit 2`](../budget_app/cli.py#L92-L95)를 실행하면 [`LedgerService.latest()`](../budget_app/service.py#L80-L83)의 `islice`가 두 건만 요청합니다. 세 번째 거래는 해석하지 않고 `closing`이 제너레이터를 닫습니다.

<details>
<summary>코드 보기 · list_transactions에서 latest 호출 → islice로 조회 건수 제한</summary>

[cli.py · list_transactions · 92–95행](../budget_app/cli.py#L92-L95)

```python
def list_transactions(service: LedgerService, args: argparse.Namespace) -> None:
    limit = positive_int(args.limit, "조회 건수")
    with closing(service.latest(limit)) as rows:
        print_transactions(rows, service.categories())
```

[budget_app/service.py · 80–83행](../budget_app/service.py#L80-L83)

```python
def latest(self, limit: int) -> Iterator[Transaction]:
    limit = require_positive(limit, "조회 건수")
    with closing(self.repository.iter_transactions()) as rows:
        yield from islice(rows, min(limit, sys.maxsize))
```

</details>

**③ 검색에서 골라내기**　[`search()`](../budget_app/service.py#L111-L116)는 `criteria.matches(transaction)`이 참일 때만 거래를 전달합니다. 첫 식비를 찾은 뒤에도 다음 식비가 있을 수 있어 기본 앱은 끝까지 검사합니다. **결과를 모아 두지 않아 메모리를 아끼지만, 검사할 행 수까지 줄어드는 것은 아닙니다.**

<details>
<summary>코드 보기 · search에서 조건을 통과한 거래만 yield</summary>

[service.py · LedgerService.search · 111–116행](../budget_app/service.py#L111-L116)

```python
def search(self, criteria: TransactionFilter) -> Iterator[Transaction]:
    """최신순 일치 거래를 전달한다. 저장 레코드가 손상되면 LedgerError가 발생한다."""
    with closing(self.repository.iter_transactions()) as transactions:
        for transaction in transactions:
            if criteria.matches(transaction):
                yield transaction
```

</details>

**④ 최신순을 유지하는 방법**　[거래 저장 시](../budget_app/storage.py#L156-L160) 기존 거래와 새 거래를 [`newest_first()`](../budget_app/storage.py#L128-L129)로 합칩니다. 정렬 기준은 거래일, 등록 시각, ID 순입니다. 그래서 목록과 검색은 파일 순서대로 읽으면 됩니다.

<details>
<summary>코드 보기 · 정렬 기준과 최신순 병합 저장</summary>

[models.py · Transaction.order_key · 172–174행](../budget_app/models.py#L172-L174)

```python
@property
def order_key(self) -> tuple[str, str, str]:
    return self.date, self.created_at, self.id
```

[storage.py · newest_first · 128–129행](../budget_app/storage.py#L128-L129)

```python
def newest_first(*streams: Iterable[Transaction]) -> Iterator[Transaction]:
    return heapq.merge(*streams, key=lambda transaction: transaction.order_key, reverse=True)
```

[storage.py · TransactionRepository.rewrite · 156–160행](../budget_app/storage.py#L156-L160)

```python
def rewrite(self, additions: Iterable[Transaction] = (), *, remove_id: str | None = None) -> None:
    with atomic_path(self.path) as staged:
        with closing(self.iter_transactions()) as existing:
            retained = (transaction for transaction in existing if transaction.id != remove_id)
            write_transactions(staged, newest_first(retained, additions))
```

</details>

**자동 시연**　`python demo.py 3-1 --step` · [이 문항의 시연 코드](../demo.py#L353)

**제너레이터란?**　다음 값을 요청할 때마다 계산을 이어 가는 반복자입니다. Python에서 함수 본문에 `yield`가 있으면 호출할 때 제너레이터 객체가 만들어집니다. 파일을 여는 코드도 첫 값을 요청할 때 실행됩니다. [파일을 여는 위치](../budget_app/storage.py#L39-L48)

**거래가 다섯 건인데 한도는 두 건이라면?**

| 순서 | 실제로 일어나는 일 |
| --- | --- |
| 1. 반복 시작 | 출력 함수의 `for`문이 첫 값을 요청합니다. 반복문이 내부적으로 `next()`를 호출합니다. |
| 2. 첫 번째 `yield` | 1월 30일 거래를 전달합니다. 제너레이터는 파일 위치와 지역 변수를 기억한 채 멈춥니다. |
| 3. 다음 요청 | 멈췄던 지점부터 이어서 1월 15일 거래를 전달합니다. |
| 4. 한도 도달 | `islice`가 세 번째 거래를 요청하지 않고 종료합니다. `closing`이 제너레이터를 닫아 파일을 해제합니다. |

**추가 질문 · 왜 return으로 한 건씩 반환하지 않았나요?**　일반 함수가 `return`하면 그 호출은 끝납니다. `yield`는 다음 요청 때 이어서 읽을 위치를 보존합니다. 반대로 특정 ID를 한 번만 찾는 `get()`은 첫 일치에서 바로 `return`하는 편이 목적에 맞습니다. 끝까지 읽은 제너레이터를 처음부터 다시 순회하려면 새로 만들어야 합니다. [ID 조회](../budget_app/storage.py#L149-L154)

**두 번째 행을 읽었는지 검사**　정상 첫 행 뒤에 손상된 행을 둡니다. 한도를 1에서 2로 바꿨을 때만 오류가 발생하면 첫 조회가 두 번째 행을 해석하지 않았음을 확인할 수 있습니다.

<details>
<summary>테스트 코드 보기 · LedgerCliTests.test_list_limit_stops_before_decoding_next_record</summary>

[tests/test_cli.py · LedgerCliTests.test_list_limit_stops_before_decoding_next_record · 75–82행](https://github.com/hollith7-web/budget-ledger/blob/01768de31b71fdb8c16ea65431124169adc24277/tests/test_cli.py#L75-L82)

```python
def test_list_limit_stops_before_decoding_next_record(self) -> None:
    self.register("food")
    first = self.add("2024-01-15")
    with self.files.transactions.open("a", encoding="utf-8") as stream:
        stream.write("invalid JSON\n")
    self.assertIn(first, self.run_cli("list", "--limit", "1").stdout)
    error = self.run_cli("list", "--limit", "2", code=1)
    self.assertIn("transactions.jsonl 2행", error.stderr)
```

</details>

<details>
<summary>데모 실행 명령 보기</summary>

```powershell
python -m unittest discover -s tests -k stops_before_decoding -v
python -m unittest discover -s tests -k search_combines -v
```

</details>

**실행 결과**　손상된 둘째 행 앞에서 한도 1은 성공하고 2는 둘째 행 오류를 반환했습니다. 복합 검색 테스트에서는 조건이 맞는 두 거래만 최신순으로 남았습니다.

### 3-2. 어떤 공통 기능을 데코레이터로 분리했고 왜 필요한가?

**핵심 답변**　“예외 처리, 실행 로그, 시간 측정을 데코레이터로 분리했습니다. 세 기능 모두 조회·수정·삭제가 실행되는 앞뒤에서 같은 방식으로 동작해야 합니다. 명령마다 코드를 복사하면 한 곳에서만 실패 로그를 빠뜨리거나 오류가 났는데도 성공 코드를 돌려줄 수 있습니다. 공통 진입점에 한 번 적용해 새 명령도 같은 규칙을 따르게 했습니다.”

**자동 시연**　`python demo.py 3-2 --step` · [이 문항의 시연 코드](../demo.py#L369)

**데코레이터란?**　함수를 인자로 받아 그 함수에 동작을 덧붙인 함수를 돌려주는 도구입니다. 이 프로젝트에서 `wrapped`는 원래 함수를 호출하기 앞서 준비 작업을 하고, 호출이 끝나면 결과나 예외를 다음 단계로 전달합니다. `@wraps`는 기존 함수의 이름과 설명을 보존합니다. [로그 함수와 wrapped](../budget_app/diagnostics.py#L12-L25)

**왜 공통 함수를 직접 호출하는 것보다 데코레이터가 유리했나요?**　예를 들어 목록 조회에 걸린 시간을 기록하려고 조회 코드 아래에 `log_time()`을 호출한다고 가정해 봅시다. 한도 0을 입력하면 [한도 검사](../budget_app/cli.py#L92-L96)에서 예외가 발생해 맨 아래 호출까지 도달하지 못합니다. 이 문제를 명령마다 해결하려면 매번 시작 시각을 저장하고 `try/finally`를 작성해야 합니다. 데코레이터는 **원래 함수를 호출하는 위치를 감싸므로 실행 전·성공 후·실패 후의 동작을 한곳에서 정할 수 있습니다.** 새로 등록한 명령도 [공통 실행 함수](../budget_app/cli.py#L292-L299)를 통해 호출되면 이 동작을 그대로 받습니다.

<details>
<summary>코드 비교 · 조회 도중 예외가 발생하면 어디까지 실행될까?</summary>

아래는 실패 경로를 설명하기 위한 가상 예시입니다.

```python
start = perf_counter()
args.handler(service, args)  # 한도 0이면 여기서 예외 발생
log_time(perf_counter() - start)  # 실행되지 않음
```

실제 [measure_time 구현](../budget_app/diagnostics.py#L28-L37)의 핵심입니다. 반환하거나 예외가 발생할 때 모두 `finally`를 거칩니다.

```python
        start = perf_counter()
        try:
            return function(args)
        finally:
            logger.debug("timing command=%s elapsed_ms=%.3f", args.handler.__name__, (perf_counter() - start) * 1000)
```

</details>

**왜 세 기능을 각각 나눴나요?**

| 기능과 적용 위치 | 해결하는 문제 | 시연에서 확인할 증거 |
| --- | --- | --- |
| [`@handle_errors` → main](../budget_app/cli.py#L28-L48) | 옵션 해석부터 실패해도 오류·힌트·종료 코드 규칙을 지킵니다. | `--unknown`은 명령에 진입하지 않아도 안내 두 줄과 코드 1이 나옵니다. |
| [`@log_execution` → execute](../budget_app/diagnostics.py#L12-L25) | 어느 명령이 실패했는지 기록하고 예외를 다시 전달해 오류 처리를 계속합니다. | 한도 0에서 `failed` 다음에 사용자 안내가 나옵니다. |
| [`@measure_time` → execute](../budget_app/diagnostics.py#L28-L37) | 실패한 작업도 경과 시간을 남겨 느린 실패를 추적할 수 있습니다. | 한도 1과 0에서 모두 `elapsed_ms`가 보입니다. |

**데코레이터가 꼭 필요한가요?**　공통 실행 함수 안에 직접 `try/finally`를 써도 구현할 수 있습니다. 이 프로젝트에서는 실행 로그와 시간 측정의 적용 범위가 같고 예외 처리의 범위는 더 넓습니다. 각각 이름을 붙여 필요한 위치에 조합하면 로그 형식만 바꿀 때 예외 처리나 거래 코드를 건드릴 필요가 없습니다. 대신 여러 겹 감싸면 실행 순서가 덜 분명해져서 아래 세 경로로 확인합니다.

**두 개를 붙이면 어느 쪽이 먼저 실행되나요?**　정의할 때는 아래쪽부터 감싸므로 `execute = log_execution(measure_time(execute))`와 같습니다. 호출할 때는 바깥쪽 로그 함수부터 들어갑니다. [실제 적용 순서](../budget_app/cli.py#L292-L305)

| 실행 상황 | 순서와 의미 |
| --- | --- |
| 정상 조회 | 시작 로그 → 시간 측정 시작 → 거래 출력 → 경과 시간 → 완료 로그와 코드 0 |
| 한도 0 | 시작 로그 → 검증 예외 → 경과 시간 → 실패 로그 → 오류·힌트와 코드 1 |
| 알 수 없는 옵션 | 인자 해석 중 오류가 나면 `main`의 예외 처리가 동작합니다. `execute` 진입 전이라 실행 시간 로그는 생기지 않습니다. |

**추가 질문 · 실패해도 시간이 나오는 이유는요?**　`finally`는 예외가 호출자에게 전달되기 직전에도 실행됩니다. 로그 함수는 예외를 기록한 뒤 `raise`로 다시 전달합니다. 그래서 실패를 기록하고 사용자에게 해결 방법까지 안내할 수 있습니다. 시간·로그 출력은 `--debug`로 확인합니다. [시간 측정](../budget_app/diagnostics.py#L28-L37)

**예외 처리의 범위**　main에 예외 처리를 적용해 명령 옵션 해석 중의 오류도 처리합니다.

<details>
<summary>구현 코드 보기 · main</summary>

[budget_app/cli.py · main · 301–305행](../budget_app/cli.py#L301-L305)

```python
@handle_errors
def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.debug:
        return execute(args)
```

</details>

**실행 로그와 시간 측정의 범위**　명령을 실행할 때 바깥쪽 로그 함수가 먼저 시작하고 그 안에서 시간 측정이 시작됩니다. 잠금과 실제 명령 처리도 측정에 포함됩니다.

<details>
<summary>구현 코드 보기 · execute</summary>

[budget_app/cli.py · execute · 292–298행](../budget_app/cli.py#L292-L298)

```python
@log_execution
@measure_time
def execute(args: argparse.Namespace) -> int:
    files = DataFiles(args.data_dir.resolve())
    with files.session():
        args.handler(LedgerService(files), args)
    return 0
```

</details>

**실패해도 경과 시간 기록**　안쪽 데코레이터의 finally가 정상 반환과 예외 양쪽에서 실행됩니다. 시작 시각과의 차이를 밀리초로 바꿉니다.

<details>
<summary>구현 코드 보기 · measure_time</summary>

[budget_app/diagnostics.py · measure_time · 28–37행](../budget_app/diagnostics.py#L28-L37)

```python
def measure_time(function: Command) -> Command:
    @wraps(function)
    def wrapped(args: argparse.Namespace) -> int:
        start = perf_counter()
        try:
            return function(args)
        finally:
            logger.debug("timing command=%s elapsed_ms=%.3f", args.handler.__name__, (perf_counter() - start) * 1000)

    return wrapped
```

</details>

**실패를 기록하고 다시 전달**　바깥쪽 데코레이터가 예외 종류와 원인을 기록합니다. raise로 같은 예외를 다시 전달하므로 사용자 오류 처리도 이어집니다.

<details>
<summary>구현 코드 보기 · log_execution</summary>

[budget_app/diagnostics.py · log_execution · 15–23행](../budget_app/diagnostics.py#L15-L23)

```python
name = args.handler.__name__
logger.debug("start command=%s", name)
try:
    result = function(args)
except (Exception, KeyboardInterrupt) as error:
    logger.debug("failed command=%s error=%s reason=%r", name, type(error).__name__, str(error))
    raise
logger.debug("complete command=%s code=%d", name, result)
return result
```

</details>

**최종 오류 표시**　이 단계에서 이유와 해결 방법을 출력합니다. 명령마다 로그와 사용자 안내를 반복해서 작성할 필요가 없습니다.

<details>
<summary>구현 코드 보기 · handle_errors</summary>

[budget_app/cli.py · handle_errors · 45–47행](../budget_app/cli.py#L45-L47)

```python
print(f"[오류] {printable(reason)}", file=sys.stderr)
print(f"[힌트] {printable(hint)}", file=sys.stderr)
return exit_code
```

</details>

<details>
<summary>데모 실행 명령 보기</summary>

```powershell
python @ledger --debug list --limit 1
$LASTEXITCODE
python @ledger --debug list --limit 0
$LASTEXITCODE
python @ledger --debug list --unknown
$LASTEXITCODE
```

</details>

**실행 결과**　정상 조회는 완료 로그와 코드 0, 한도 0은 시간·실패 로그와 코드 1, 잘못된 옵션은 실행 로그 없이 오류·힌트와 코드 1을 확인했습니다.

### 3-3. 타입 힌트의 이점을 실제 코드에서 어떻게 확인했는가?

**핵심 답변**　“[예산 사용률의 반환형](../budget_app/service.py#L39-L43)이 `Decimal | None`이라서, **예산을 설정하지 않은 달에는 사용률 자체가 없다는 점**을 함수 선언만 보고 알 수 있었습니다. 실제로 사용률이 80% 이상인지 바로 비교하는 예제를 작성하자 `mypy`가 실행 전에 ‘`None`일 수도 있어 숫자와 비교할 수 없다’고 지적했습니다. 먼저 사용률이 있는지 확인하니 경고가 사라졌습니다. 이렇게 타입 힌트 덕분에 놓치기 쉬운 예외 상황을 코드를 작성할 때 발견할 수 있었습니다.”

**예산을 안 정한 달과 지출이 없는 달은 다릅니다.** 예산 10,000원에 지출이 없으면 사용률은 0%입니다. 예산을 정하지 않았다면 나눌 기준이 없어 사용률은 `None`입니다. 그래서 [실제 CLI](../budget_app/cli.py#L132-L138)도 `if used is not None`으로 확인한 뒤 사용률을 표시합니다. `if used`로만 검사하면 0%까지 숨기게 됩니다.

<details>
<summary>실제 코드와 비교 실험 보기 · 0%와 예산 미설정 구분</summary>

[사용률 계산 · service.py](../budget_app/service.py#L39-L43)

```python
@property
def usage_rate(self) -> Decimal | None:
    if self.budget is None:
        return None
    return Decimal(self.expense) * 100 / self.budget
```

[사용률 표시 · cli.py](../budget_app/cli.py#L132-L134)

```python
used = report.usage_rate
if used is not None:
    print(f"예산: {report.budget:,}원 (사용률 {used:.1f}%)")
```

**별도 비교 실험**　80% 기준은 타입 검사를 설명하기 위해 붙인 예시입니다. 실제 앱의 예산 초과 경고는 [지출이 예산을 넘은 금액](../budget_app/service.py#L45-L47)을 기준으로 합니다.

```python
from budget_app.service import MonthlySummary

def reached_80(report: MonthlySummary) -> bool:
    used = report.usage_rate
    return used >= 80  # 검사 전 원래 예시
```

마지막 줄을 `return used is not None and used >= 80`으로 바꿔 같은 자료를 다시 검사했습니다.

| 확인 항목 | 바로 비교 | 값이 있을 때만 비교 |
| --- | --- | --- |
| mypy 2.5.0 | 오류 1건 | 오류 0건 |
| 예산 미설정, 지출 8,000원 | 실행 시 `TypeError` | `False` |
| 예산 10,000원, 지출 0원 | `False` | `False` |
| 예산 10,000원, 지출 8,000원 | `True` | `True` |

**타입 힌트는 가능한 값의 종류를 알려 줍니다.** 실행 전 경고는 검사기가 내고, 실행 중 오류를 막는 것은 `is not None` 조건입니다.

</details>

**자동 시연**　`python demo.py 3-3 --step` · [선언과 실제 값 비교](../demo.py#L389-L432) · 아래의 정적 검사는 데모와 별도로 실행했습니다.

#### ① 사람이 읽을 때 무엇이 편해지나요?

예를 들어 CSV에서 읽은 `"15000"`을 어디에 넘길지 결정할 때 함수 본문을 끝까지 읽지 않아도 됩니다.

| 실제 선언 | 읽는 방법 | 코드를 작성할 때 내릴 판단 |
| --- | --- | --- |
| [`from_input(..., amount: str \| int, ...) -> TransactionDetails`](../budget_app/models.py#L120-L127) | `\|`는 둘 중 하나, `->` 뒤는 반환할 값의 타입입니다. | CSV 문자열을 이 함수에 넘기면 거래 내용 객체를 받습니다. |
| [`TransactionDetails.amount: int`](../budget_app/models.py#L103-L109) | 거래 객체의 금액은 정수로 다룹니다. | 생성자를 직접 쓸 때는 정수를 넘기고, 합산할 때는 다시 변환할 필요가 없습니다. |
| [`search(...) -> Iterator[Transaction]`](../budget_app/service.py#L111-L116) | 순회할 때마다 거래 한 건을 받습니다. | 전체 합계는 `for`로 구하고 첫 건만 필요하면 `next(rows, None)`을 씁니다. |
| [`usage_rate -> Decimal \| None`](../budget_app/service.py#L39-L43) | 예산이 없으면 사용률도 없습니다. | [CLI](../budget_app/cli.py#L132-L138)에서 `None`인지 확인한 뒤 퍼센트를 표시합니다. 예산 미설정과 사용률 0%를 구별합니다. |

<details>
<summary>실제 선언과 사용처 보기 · 입력, 거래 금액, 검색, 예산 사용률</summary>

[budget_app/models.py · 103–109행](../budget_app/models.py#L103-L109)

```python
@dataclass(frozen=True)
class TransactionDetails:
    type: TransactionType
    amount: int
    category: str
    memo: str = ""
    tags: tuple[str, ...] = ()
```

[budget_app/models.py · 120–127행](../budget_app/models.py#L120-L127)

```python
@staticmethod
def from_input(kind: str, category: str, amount: str | int, memo: str = "", tags: str = "") -> TransactionDetails:
    """CLI가 검사한 정수와 CSV 셀을 동일한 거래 모델로 변환한다."""
    return TransactionDetails(
        type=valid_type(kind),
        amount=positive_int(amount, "금액") if isinstance(amount, str) else amount,
        category=category, memo=memo, tags=split_tags(tags),
    )
```

[budget_app/service.py · 111–116행](../budget_app/service.py#L111-L116)

```python
def search(self, criteria: TransactionFilter) -> Iterator[Transaction]:
    """최신순 일치 거래를 전달한다. 저장 레코드가 손상되면 LedgerError가 발생한다."""
    with closing(self.repository.iter_transactions()) as transactions:
        for transaction in transactions:
            if criteria.matches(transaction):
                yield transaction
```

[budget_app/service.py · 39–43행](../budget_app/service.py#L39-L43)

```python
@property
def usage_rate(self) -> Decimal | None:
    if self.budget is None:
        return None
    return Decimal(self.expense) * 100 / self.budget
```

[budget_app/cli.py · 132–138행](../budget_app/cli.py#L132-L138)

```python
used = report.usage_rate
if used is not None:
    print(f"예산: {report.budget:,}원 (사용률 {used:.1f}%)")
    if report.over_budget_by:
        print(f"[경고] 예산 초과 ({report.over_budget_by:,}원)")
    else:
        print("예산 초과 아님")
```

</details>

#### ② 오류는 누가 발견하고 누가 출력하나요?

아래는 타입 힌트만 남긴 **설명용 예시**입니다. 파이썬은 `int`라고 적힌 변수에 문자열을 넣어도 이 대입 자체를 막지 않습니다.

```python
amount: int = "15000"
print(type(amount).__name__)  # str
```

| 시점 | 담당 | 실제 동작 |
| --- | --- | --- |
| 코드를 읽을 때 | 개발자와 편집기 | `amount: int`에서 작성자가 기대한 자료형을 파악합니다. |
| 실행 전 검사를 할 때 | 정적 타입 검사기 `mypy` | 코드를 실행하지 않고 선언과 사용법을 비교해 개발자에게 진단을 보여 줍니다. |
| 앱이 입력을 받을 때 | [`positive_int()`와 `require_positive()`](../budget_app/models.py#L40-L58) | 문자열을 정수로 변환하고 0 이하이면 `LedgerError`를 발생시킵니다. |
| 사용자에게 실패를 알릴 때 | [`handle_errors()`](../budget_app/cli.py#L28-L48) | 예외를 받아 `[오류]`와 `[힌트]`를 표준 오류에 출력하고 종료 코드 1을 반환합니다. |

**실제 예산 명령으로 확인한 결과**　`0`은 정수라서 `int`라는 조건을 만족합니다. 예산은 양수여야 한다는 규칙 때문에 [예산 입력 단계](../budget_app/cli.py#L146-L150)에서 거부됩니다.

```text
python -m budget_app --data-dir demo-data/type-demo budget set --month 2024-01 --amount 0
[오류] 예산 값이 올바르지 않습니다 (0).
[힌트] 0보다 큰 정수를 입력하세요. 예: 15000
```

<details>
<summary>코드 보기 · 예산 입력 → 양수 검사 → 예외 발생 → 메시지 출력</summary>

[budget_app/cli.py · 146–150행](../budget_app/cli.py#L146-L150)

```python
def set_budget(service: LedgerService, args: argparse.Namespace) -> None:
    month = valid_month(args.month)
    amount = positive_int(args.amount, "예산")
    service.set_budget(month, amount)
    print(f"[저장 완료] {month} 예산 {amount:,}원")
```

[budget_app/models.py · 52–58행](../budget_app/models.py#L52-L58)

```python
def positive_int(value: str, field: str) -> int:
    try:
        if re.fullmatch(r"[0-9]+", value.strip()):
            return require_positive(int(value), field)
    except ValueError:
        pass
    raise LedgerError(f"{field} 값이 올바르지 않습니다 ({value!r}).", "0보다 큰 정수를 입력하세요. 예: 15000")
```

[budget_app/models.py · 40–43행](../budget_app/models.py#L40-L43)

```python
def require_positive(value: int, field: str) -> int:
    if type(value) is not int or value <= 0:
        raise LedgerError(f"{field} 값이 올바르지 않습니다 ({value!r}).", "0보다 큰 정수를 입력하세요. 예: 15000")
    return value
```

[budget_app/cli.py · 28–48행](../budget_app/cli.py#L28-L48)

```python
def handle_errors(function: Callable[P, int]) -> Callable[P, int]:
    @wraps(function)
    def wrapped(*args: P.args, **kwargs: P.kwargs) -> int:
        exit_code = 1
        try:
            return function(*args, **kwargs)
        except LedgerError as error:
            reason, hint = str(error), error.hint
        except (KeyboardInterrupt, EOFError) as error:
            reason, hint = "입력이 중단되었습니다.", "명령을 다시 실행하고 입력을 끝까지 완료하세요."
            exit_code = 130 if isinstance(error, KeyboardInterrupt) else 1
        except UnicodeDecodeError as error:
            reason, hint = f"UTF-8 데이터를 읽을 수 없습니다 ({error.reason}).", "파일을 UTF-8로 저장한 뒤 다시 시도하세요."
        except OSError as error:
            reason, hint = f"파일 또는 장치에 접근할 수 없습니다 ({error}).", "경로, 접근 권한, 여유 공간과 다른 프로그램에서 파일을 열었는지 확인하세요."
        except Exception as error:
            reason, hint = f"처리 중 오류가 발생했습니다 ({type(error).__name__}: {error}).", "입력과 저장 폴더를 확인한 뒤 다시 실행하세요."
        print(f"[오류] {printable(reason)}", file=sys.stderr)
        print(f"[힌트] {printable(hint)}", file=sys.stderr)
        return exit_code
```

</details>

**그럼 생성자에 문자열을 넣으면 왜 실행 중에도 거부되나요?**　[`__post_init__()`](../budget_app/models.py#L111-L118)이 객체를 만들 때 `require_positive()`를 직접 호출하기 때문입니다. 타입 힌트를 그대로 두고 이 검사를 빼면 `amount: int`만으로 문자열을 차단할 수 없습니다.

<details>
<summary>코드 보기 · 모델의 직접 검사와 잘못된 인자를 넣은 테스트</summary>

[budget_app/models.py · 111–118행](../budget_app/models.py#L111-L118)

```python
def __post_init__(self) -> None:
    require_positive(self.amount, "금액")
    object.__setattr__(self, "type", valid_type(self.type))
    object.__setattr__(self, "category", valid_category(self.category))
    if not isinstance(self.memo, str) or not isinstance(self.tags, tuple) or not all(
        isinstance(tag, str) for tag in self.tags
    ):
        raise LedgerError("메모 또는 태그 형식이 올바르지 않습니다.", "문자열 메모와 문자열 튜플을 사용하세요.")
```

[tests/test_service.py · 30–38행](../tests/test_service.py#L30-L38)

```python
def test_direct_transaction_validation(self):
    before = self.files.transactions.read_bytes()
    for amount in (0, -1, True, 1.5, "1000"):
        with self.subTest(amount=amount), self.assertRaises(LedgerError):
            self.service.add("2024-01-01", TransactionDetails("expense", amount, "food"))
    with self.assertRaises(LedgerError):
        self.service.update(self.item.id, {"amount": "0"})
    self.assertEqual(self.files.transactions.read_bytes(), before)
    self.assertEqual(list(self.service.latest(1)), [self.item])
```

</details>

#### ③ 정적 검사로 실제로 어떤 실수를 찾았나요?

앱의 클래스와 함수를 가져온 예제에 다섯 가지 호출을 작성하고 **mypy 2.5.0으로 검사해 네 가지 오류**를 확인했습니다. 마지막 0원 예시가 두 검사 방식의 차이를 보여 줍니다.

| 검사한 예 | 정적 검사 결과 | 수정 방법 |
| --- | --- | --- |
| 거래 생성자에 `"15000"` 전달 | `str`을 받았지만 `int`가 필요함 | [`from_input()`](../budget_app/models.py#L120-L127)으로 변환하거나 정수 전달 |
| 거래 유형을 `"expnese"`로 오타 | 허용된 두 문자열에 없음 | [`Literal` 선언](../budget_app/models.py#L11)에 맞춰 `"expense"` 사용 |
| `service.search(...)[0]` | 반복자에 인덱스로 접근할 수 없음 | [검색 결과](../budget_app/service.py#L111-L116)를 순회하거나 `next` 사용 |
| `report.usage_rate + 1` | `None`일 가능성이 있음 | [표시 코드](../budget_app/cli.py#L132-L138)처럼 먼저 `is not None` 확인 |
| 거래 생성자에 `0` 전달 | **정적 오류 없음** | [실행 중 양수 검사](../budget_app/models.py#L40-L43)에서 거부 |

<details>
<summary>검사에 사용한 코드와 재현 명령 보기</summary>

아래 코드를 프로젝트 루트의 `probe.py`로 저장하고 `mypy`가 설치된 환경에서 `python -m mypy --follow-imports=silent probe.py`를 실행합니다. 검사 대상은 이 예제 파일입니다. `mypy`는 가계부 실행에 필요한 패키지가 아닙니다.

```python
from budget_app.models import TransactionDetails, TransactionFilter
from budget_app.service import LedgerService, MonthlySummary

def example(service: LedgerService, report: MonthlySummary) -> None:
    TransactionDetails("expense", "15000", "food")
    TransactionDetails("expnese", 15000, "food")
    service.search(TransactionFilter())[0]
    print(report.usage_rate + 1)
    TransactionDetails("expense", 0, "food")
```

결과는 `Found 4 errors in 1 file (checked 1 source file)`입니다. 예제 함수를 호출하지 않아도 검사기가 본문을 분석합니다.

</details>

#### ④ 데모에서 45,000원이 나온 것은 무엇을 확인한 건가요?

**코드에 적어 둔 타입과 변환 결과가 일치하는지 확인했습니다.** [시연 코드](../demo.py#L397-L408)는 `get_type_hints()`로 선언을 읽고 `type()`으로 각 금액의 실제 자료형을 확인합니다. 두 값이 모두 `int`인지, 합계가 맞는지 별도로 비교합니다. `get_type_hints()`는 선언을 읽는 역할만 합니다.

| [샘플 식비 두 건](../examples/january.csv#L2-L5) | 더하는 식 | 결과 |
| --- | --- | --- |
| CSV에서 읽은 문자열 | `'15000' + '30000'` | `'1500030000'` · 글자가 이어짐 |
| 앱이 변환한 정수 | `15000 + 30000` | **45,000원** · 금액이 합산됨 |

<details>
<summary>코드 보기 · 금액 선언 → CSV 변환 → 실제 자료형과 합계 검증</summary>

[budget_app/models.py · 103–109행](../budget_app/models.py#L103-L109)

```python
@dataclass(frozen=True)
class TransactionDetails:
    type: TransactionType
    amount: int
    category: str
    memo: str = ""
    tags: tuple[str, ...] = ()
```

[budget_app/csv_io.py · 27–31행](../budget_app/csv_io.py#L27-L31)

```python
details = TransactionDetails.from_input(
    row["type"], row["category"], row["amount"], row.get("memo") or "", row.get("tags") or "",
)
require_category(details.category, categories)
yield Transaction.create(valid_date(row["date"]), details)
```

[demo.py · 397–408행](../demo.py#L397-L408)

```python
source = self.folder / "january.csv"
with source.open(encoding="utf-8", newline="") as stream:
    left, right = [row["amount"] for row in csv.DictReader(stream) if row["category"] == "food"]
hint = get_type_hints(TransactionDetails)["amount"]
amounts = [t.amount for t in csv_transactions(source, LedgerService(self.files).categories())
           if t.category == "food"]
print(f"  CSV 원문을 그대로 더하면   {left!r} + {right!r} = {left + right!r}  (문자열 연결)")
print(f"  모델의 금액 선언           amount: {hint.__name__}")
print(f"  가져온 금액을 더하면       {amounts[0]:,} + {amounts[1]:,} = {sum(amounts):,}원")
check(hint is int and all(type(n) is hint for n in amounts) and sum(amounts) == 45000,
      "금액 선언과 변환 결과 확인")
print("[검증] 두 값 모두 int입니다. 변환은 positive_int()가 수행합니다.")
```

</details>

[CSV 리더](../budget_app/csv_io.py#L27-L31)가 `from_input()`에 문자열을 넘기면 `positive_int()`가 정수로 바꿉니다. [검색 합계와 월별 요약](../demo.py#L414-L421)에서도 식비가 각각 **45,000원**이었습니다. 이어서 [잘못된 금액 시연](../demo.py#L425-L431)에서 `"0"`, `"-1"`, `"1.5"`를 모두 거부했습니다.

<details>
<summary>코드 보기 · 검색 합계와 월 요약 비교, 잘못된 금액 거부</summary>

[budget_app/service.py · 118–130행](../budget_app/service.py#L118-L130)

```python
def summary(self, month: str, top: int) -> MonthlySummary:
    month = valid_month(month)
    require_positive(top, "순위 건수")
    criteria = TransactionFilter(window=DateWindow(month=month))
    income = expense = count = 0
    expenses: dict[str, int] = {}
    for transaction in self.search(criteria):
        count += 1
        if transaction.type == "income":
            income += transaction.amount
        else:
            expense += transaction.amount
            expenses[transaction.category] = expenses.get(transaction.category, 0) + transaction.amount
```

[demo.py · 414–421행](../demo.py#L414-L421)

```python
service = LedgerService(self.files)
criteria = TransactionFilter(category="food", type="expense")
total = sum(t.amount for t in service.search(criteria))
food = dict(service.summary("2024-01", 3).top_expenses)["food"]
print("  검색 반환형   ", get_type_hints(LedgerService.search)["return"])
print(f"  검색 합계      {total:,}원\n  월 요약 식비    {food:,}원")
check(total == food == sum(amounts), "식비 합계 불일치")
print("[검증] CSV 변환값, 검색 합계, 월 요약의 식비가 일치합니다.")
```

[demo.py · 425–431행](../demo.py#L425-L431)

```python
for raw in ("0", "-1", "1.5"):
    try:
        positive_int(raw, "금액")
    except LedgerError as exc:
        print("  입력 거부", exc)
    else:
        raise RuntimeError("잘못된 금액 허용")
```

</details>

#### ⑤ 타입 힌트의 단점이나 한계는 무엇인가요?

- **선언을 실제 동작과 함께 관리해야 합니다.** 예를 들어 [`iter_transactions()`](../budget_app/storage.py#L140-L147)는 제너레이터를 반환하지만 `Iterator[Transaction]`으로만 표시했습니다. 이 선언은 반복할 수 있다는 사실만 알려 주므로 [`closing()`](../budget_app/storage.py#L149-L154)에 필요한 `close()`가 있는지 검사기가 확인할 수 없습니다.
- **복잡한 타입은 읽기 어렵습니다.** [진단 모듈](../budget_app/diagnostics.py#L9-L14)은 인자를 받아 종료 코드를 반환하는 함수 타입에 `Command`라는 이름을 붙여 반복을 줄였습니다.
- **입력값의 업무 규칙은 별도로 검사해야 합니다.** 0원처럼 자료형이 맞아도 허용되지 않는 값이 있어 실행 중 검증과 테스트를 함께 유지합니다.

<details>
<summary>코드 보기 · 반복자 선언과 close 사용 지점, 함수 타입 별칭</summary>

[budget_app/storage.py · 140–154행](../budget_app/storage.py#L140-L154)

```python
def iter_transactions(self) -> Iterator[Transaction]:
    previous_key: tuple[str, str, str] | None = None
    with closing(read_rows(self.path, Transaction.from_row)) as rows:
        for transaction in rows:
            if previous_key is not None and transaction.order_key >= previous_key:
                raise LedgerError("거래 저장 파일의 순서가 올바르지 않거나 동일한 거래가 반복됩니다.", "정상 백업으로 복구하거나 CSV로 작성해 import 하세요.")
            previous_key = transaction.order_key
            yield transaction

def get(self, transaction_id: str) -> Transaction:
    with closing(self.iter_transactions()) as rows:
        for transaction in rows:
            if transaction.id == transaction_id:
                return transaction
    raise LedgerError(f"해당 ID의 거래가 없습니다 ({transaction_id!r}).", "list 또는 search로 거래 ID를 확인하세요.")
```

[budget_app/diagnostics.py · 9–14행](../budget_app/diagnostics.py#L9-L14)

```python
Command = Callable[[argparse.Namespace], int]


def log_execution(function: Command) -> Command:
    @wraps(function)
    def wrapped(args: argparse.Namespace) -> int:
```

</details>

<details>
<summary>프로젝트 전체의 정적 검사 결과와 예제 검사의 차이</summary>

Windows, Python 3.12.10, mypy 2.5.0에서 `python -m mypy budget_app`을 별도로 실행한 결과는 **3개 파일에서 진단 18건**입니다. 위 예제에서 의도적으로 만든 오류 4건과 별개입니다. [반복자와 closing](../budget_app/storage.py#L140-L154), [운영체제별 잠금 함수](../budget_app/storage.py#L67-L76), [Parser.error의 반환형](../budget_app/cli.py#L52-L54)에서 발생했습니다. 정적 검사 결과만으로 실행 중 같은 수의 실패가 발생한다고 판단할 수는 없습니다.

</details>

## 항목 4. 저장 형식과 규모 확장

### 4-1. JSONL과 CSV의 장단점은 무엇이고 왜 JSONL을 선택했는가?

**CSV와 JSONL 모두 금액 합산, 태그 검색, 한 건씩 읽기가 가능합니다.** 차이는 파일에서 읽은 값을 앱이 사용하는 형태로 바꾸는 과정에 있습니다.

| 형식 | 장점 | 단점 |
| --- | --- | --- |
| **JSONL** | 금액은 정수, 태그는 배열로 저장합니다. 반복 규칙처럼 구조가 복잡한 데이터도 담기 쉽습니다. | 거래마다 필드명이 반복돼 용량이 커질 수 있습니다. 표로 비교하려면 변환이 필요합니다. |
| **CSV** | 열 이름을 한 번만 쓰고, 엑셀에서 여러 거래를 바로 비교할 수 있습니다. | 이 앱에서는 금액을 정수로 바꾸고, 태그가 여러 개면 한 셀에서 다시 분리해야 합니다. |

**왜 JSONL을 선택했나요?**

> **CSV에는 한 셀의 값이 여러 태그로 이루어진 배열인지, 쉼표가 들어간 문자열 하나인지 구별해 주는 표준 표기가 없습니다.** 예를 들어 CSV 리더는 `"monthly,housing"`을 문자열 하나로 읽습니다. 이걸 두 태그로 해석하려면 앱이 ‘태그 열에서는 쉼표로 나눈다’는 규칙을 추가해야 합니다. 반면 JSONL에 `["monthly", "housing"]`으로 저장하면 JSON을 읽는 순간부터 두 항목입니다.
>
> 이 차이가 [반복 규칙](../budget_app/models.py#L177-L195)에서 더 중요했습니다. CSV로 저장하면 매월 적용할 날짜와 거래 내용을 여러 열에 펼친 뒤, 읽을 때 어떤 열이 거래에 속하는지 다시 묶어야 합니다. JSONL은 **적용일은 `day`, 거래 내용은 `details` 객체, 그 안의 태그는 배열**로 저장할 수 있습니다. 그래서 [규칙을 읽을 때](../budget_app/models.py#L186-L192) `details`를 꺼내 [일반 거래와 같은 검증 함수](../budget_app/models.py#L129-L143)에 바로 넘길 수 있습니다.
>
> **이렇게 저장과 복원에 필요한 별도 규칙을 줄이려고 원본은 JSONL로 정했습니다.** 엑셀에서 행과 열로 비교하는 용도에는 [거래 CSV 내보내기](../budget_app/csv_io.py#L38-L47)를 제공합니다.

**반복 규칙이란?**　매달 어떤 거래를 언제 만들지 미리 적어 둔 설정입니다. 예를 들어 **“매월 31일에 월세 150,000원을 지출로 기록한다”**가 규칙입니다. 이 설정을 2024년 2월에 적용해 만든 **“2월 29일 월세 지출 150,000원”**이 실제 거래입니다.

| 같은 월세 규칙을 저장할 때 | JSONL · 현재 앱 | CSV · 비교용 설계 |
| --- | --- | --- |
| 언제 기록할까? | `day`에 숫자 `31` 저장 | `day` 열의 문자열 `'31'`을 정수로 변환 |
| 무엇을 기록할까? | `details` 안에 유형·금액·카테고리·메모·태그를 한 묶음으로 저장 | 다섯 열로 펼쳐 저장하고 읽을 때 거래 내용으로 다시 묶음 |
| 태그가 두 개라면? | `["monthly", "housing"]`으로 두 항목을 구분 | `"monthly,housing"` 한 셀에 넣고 별도의 분리 규칙을 적용 |

<details>
<summary>저장 예시 펼치기 · 같은 월세 규칙을 JSONL 한 줄과 CSV 한 행으로 비교</summary>

**JSONL**　임시 가계부에 [반복 규칙을 등록](../budget_app/service.py#L160-L164)한 뒤 `recurring.jsonl`에서 읽은 한 줄입니다. `day`는 규칙에 속하고 `amount`와 `tags`는 거래 내용인 `details`에 속합니다.

```json
{"id": "RC-f2744fcc232a4cf1857ea6baaef577e2", "day": 31, "details": {"type": "expense", "amount": 150000, "category": "rent", "memo": "월세", "tags": ["monthly", "housing"]}}
```

**CSV**　같은 데이터를 표로 펼치면 다음과 같습니다. 현재 앱의 [CSV 내보내기](../budget_app/service.py#L148-L152)는 날짜가 확정된 거래만 지원합니다. 아래는 반복 규칙까지 CSV로 저장한다면 사용할 수 있는 예시입니다.

```csv
id,day,type,amount,category,memo,tags
RC-f2744fcc232a4cf1857ea6baaef577e2,31,expense,150000,rent,월세,"monthly,housing"
```

CSV 리더는 마지막 셀을 `monthly,housing`이라는 문자열 하나로 읽습니다. 이를 두 태그로 나누려면 앱에서 쉼표를 구분자로 정해야 합니다. JSONL에서는 JSON을 읽는 시점에 두 항목으로 구분됩니다. 두 형식 모두 유효성 검사는 필요합니다.

</details>

**코드에서 얻은 이점**　일반 거래와 반복 규칙이 모두 [`TransactionDetails.from_row()`](../budget_app/models.py#L129-L143)를 사용합니다. 예를 들어 태그 배열을 검사하는 규칙이 바뀌어도 두 곳에 같은 검사 코드를 따로 작성할 필요가 없습니다. CSV에서도 검증 코드를 공유할 수 있지만 그 전에 셀을 해석해 같은 구조로 만드는 단계가 필요합니다.

<details>
<summary>실제 코드 펼치기 · 일반 거래와 반복 규칙을 같은 함수로 검증하는 위치</summary>

[일반 거래 복원](../budget_app/models.py#L160-L169)에서는 거래 한 건을 그대로 넘깁니다.

```python
details = TransactionDetails.from_row(row)
```

[반복 규칙 복원](../budget_app/models.py#L186-L192)에서는 `details`만 꺼내 같은 함수에 넘깁니다.

```python
details = row["details"]
if not isinstance(details, dict):
    raise ValueError("반복 규칙에는 1~31 사이의 일자와 거래 정보가 필요합니다.")
return cls(field_text(row, "id"), day, TransactionDetails.from_row(details))
```

[월별 적용](../budget_app/service.py#L185-L195)에서는 해당 월의 날짜를 정하고 저장한 거래 내용을 재사용합니다.

```python
date_value = f"{month}-{min(last_day, rule.day):02}"
pending.append(Transaction.create(date_value, rule.details, transaction_id))
```

</details>

**CSV로도 같은 결과가 나오나요?**　네. 아래는 같은 점심 거래를 `json.loads()`와 `csv.DictReader`로 읽은 직후의 값입니다.

| 항목 | JSONL을 읽은 값 | CSV를 읽은 값 |
| --- | --- | --- |
| 금액 | `15000` · 정수 | `'15000'` · 문자열 |
| 태그 | `["meal", "weekdays"]` · 두 항목 | `'meal,weekdays'` · 한 셀 |

**실행 결과**　CSV에서 읽은 [금액을 정수로 바꾸고](../budget_app/models.py#L52-L58) [태그를 쉼표로 나누자](../budget_app/models.py#L84-L86) JSONL과 금액·태그·메모가 모두 일치했습니다. JSONL도 [값을 검증하고 태그 배열을 튜플로 변환](../budget_app/models.py#L129-L143)합니다. [같은 거래를 비교한 코드](../demo.py#L434-L454)

**자동 시연**　`python demo.py 4-1 --step` · [이 문항의 시연 코드](../demo.py#L434)

<details>
<summary>코드 보기 · JSONL 저장과 CSV 내보내기, 태그 복원</summary>

[budget_app/storage.py · 56–59행](../budget_app/storage.py#L56-L59)

```python
def write_rows(path: Path, rows: Iterable[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
```

[budget_app/csv_io.py · 38–47행](../budget_app/csv_io.py#L38-L47)

```python
def write_csv(target: Path, rows: Iterable[Transaction]) -> int:
    count = 0
    with atomic_path(target) as staged:
        with staged.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(CSV_COLUMNS)
            for row in rows:
                writer.writerow((row.date, row.type, row.category, row.amount, row.memo, ",".join(row.tags)))
                count += 1
    return count
```

[budget_app/models.py · 84–86행](../budget_app/models.py#L84-L86)

```python
def split_tags(value: str) -> tuple[str, ...]:
    tags = (tag.strip() for tag in value.split(","))
    return tuple(dict.fromkeys(tag for tag in tags if tag))
```

</details>

<details>
<summary>파일별 사용처 · 거래, 카테고리, 예산, 반복 규칙, 백업</summary>

**이 프로젝트에서 어디가 CSV이고 어디가 JSONL인가요?**　앱을 다시 켰을 때 읽는 원본은 [JSONL 파일 4개](../budget_app/storage.py#L83-L101)입니다. CSV는 사용자가 거래를 가져오거나 내보낼 때만 가계부와 연결됩니다.

| 작업 | 실제로 읽고 쓰는 파일 | 이렇게 나눈 이유 |
| --- | --- | --- |
| [거래 추가·수정·삭제·검색](../budget_app/service.py#L85-L117) | `transactions.jsonl` | 수정할 거래를 ID로 찾고, 금액을 합산하고, 여러 태그를 개별 검색합니다. |
| [카테고리 관리](../budget_app/service.py#L58-L78) | `categories.jsonl` | 거래가 아직 없는 카테고리도 유지합니다. 가져올 때 여기에 등록된 이름인지 검사합니다. |
| [월 예산 설정과 조회](../budget_app/service.py#L134-L140) | `budgets.jsonl` | 지출이 없어도 월별 한도를 저장합니다. 월 요약은 거래 파일에서 구한 지출과 이 한도를 비교합니다. |
| [반복 거래 관리](../budget_app/service.py#L157-L164) | `recurring.jsonl` | 매월 적용할 날짜와 거래 내용을 한 규칙으로 저장합니다. 규칙을 적용해 생긴 실제 거래는 거래 파일에 기록합니다. |
| [가져오기](../budget_app/service.py#L142-L146) | [january.csv](../examples/january.csv) → 검증·정렬 → `transactions.jsonl` | 외부 표를 앱에서 쓸 거래로 변환합니다. 정렬 도중 생기는 [임시 JSONL](../budget_app/storage.py#L162-L192)은 작업 후 정리합니다. |
| [내보내기](../budget_app/service.py#L148-L152) | `transactions.jsonl` → 지정한 기간의 CSV | 사용자가 스프레드시트에서 날짜·유형·카테고리·금액·메모·태그 6열을 확인할 수 있습니다. |

**카테고리와 예산은 단순한 표인데도 JSONL인가요?**　두 데이터만 보면 CSV로도 충분합니다. 내부 파일을 JSONL로 통일하면 [한 줄씩 읽고 검증하는 코드](../budget_app/storage.py#L39-L53)와 [파일을 안전하게 교체하는 코드](../budget_app/storage.py#L56-L67)를 공유할 수 있습니다. 파일은 변경 단위에 따라 나눴기 때문에 예산만 바꿀 때 거래 전체를 다시 쓸 필요도 없습니다.

**내보낸 CSV를 고치면 원본도 바뀌나요?**　아닙니다. CSV는 내보낸 시점의 복사본입니다. 다시 가져오면 새 거래 ID를 발급하므로 중복될 수 있습니다. 기존 거래를 고칠 때는 `update --id`를 사용합니다. 전체 복구에는 [JSONL 4개를 담은 ZIP 백업](../budget_app/backup.py#L19-L28)을 사용합니다.

참고로 [performance-results.csv](performance-results.csv)는 10만 건 실험의 시간·메모리 측정표입니다. 가계부 거래로 가져오는 파일이 아닙니다.

</details>

<details>
<summary>추가 질문 · 반복 규칙, 스트리밍, 파일 크기가 선택에 미친 영향</summary>

**반복 규칙이 선택에 어떤 영향을 줬나요?**　매월 31일 월세 규칙은 날짜를 정하는 `day`와 거래 내용인 `details`로 나뉩니다. JSONL에서는 `details` 안에 금액·유형·카테고리·태그를 함께 저장하고 [기존 거래 내용 검증을 재사용](../budget_app/models.py#L177-L192)합니다. CSV로도 별도 열을 정의하면 저장할 수 있지만 이 앱의 [거래 교환용 CSV](../budget_app/service.py#L148-L152)는 반복 규칙과 거래 ID, 생성 시각을 담지 않습니다. 따라서 전체 복구에는 JSONL 4개가 들어 있는 ZIP을 사용합니다.

**스트리밍도 JSONL을 선택한 결정적 이유인가요?**　두 형식 모두 한 건씩 읽을 수 있습니다. 최신순 조회가 빠른 이유는 저장할 때 순서를 맞추고 필요한 수만 읽기 때문입니다. 손상된 행에서도 바로 다음 행을 처리할 수 있는지와 실제로 건너뛸지는 별개입니다. 이 앱은 오류를 보고하고 중단합니다. [JSONL 읽기](../budget_app/storage.py#L39-L53) · [CSV 읽기](../budget_app/csv_io.py#L14-L34)

**수치 해석**　10만 건 샘플에서 CSV는 3,000,027바이트, JSONL은 19,700,000바이트였습니다. CSV가 담은 네 필수 열과 내부 JSONL의 필드 집합이 달라 이 차이에는 ID·시각 등 추가 데이터 비용도 포함됩니다. [CSV 스키마와 저장 구조](../README.md#저장-파일과-csv)

</details>

<details>
<summary>데모 실행 명령 보기</summary>

```powershell
$out = Join-Path $demo 'formats.csv'
python @ledger export --out $out --month 2024-01
Get-Content -Encoding UTF8 $out | Select-String 'weekdays'
Get-Content -Encoding UTF8 (Join-Path $demo 'transactions.jsonl') | Select-String 'weekdays'
```

</details>

### 4-2. 거래 10만 건에서 병목은 어디이고 어떻게 개선할 것인가?

**핵심 답변**　“10만 건에서 가장 오래 걸린 작업은 CSV 가져오기였습니다. 정렬한 임시 파일을 다시 읽고 쓰는 횟수를 줄여 시간을 **28.5%** 단축했습니다. 검색과 월별 요약에서는 날짜순으로 저장된 거래를 끝까지 읽는 게 문제였습니다. 요청한 기간을 지나면 멈추게 바꿔 **12월 요약 시간을 90.6%** 줄였습니다.”

**기본 앱과 별도 실험 코드를 비교한 결과** · [각 4회 측정한 시간의 중앙값](performance-results.csv)

| 작업 | 병목과 개선 방법 | 기본 → 실험 | 시간 단축 |
| --- | --- | ---: | ---: |
| CSV 가져오기 | 임시 파일을 다시 합치는 단계 한 번 생략 | 6.537초 → 4.673초 | **28.5%** |
| 12월 메모 검색 | 11월 거래를 만나면 검색 종료 | 0.843초 → 0.069초 | **91.8%** |
| 12월 요약 | 11월 거래를 만나면 합산 종료 | 0.885초 → 0.084초 | **90.6%** |

**왜 12월 요약이 빨라졌나요?**

실험 파일에는 2024년 거래가 **12월 31일부터 1월 1일까지 최신순**으로 들어 있습니다. 두 코드 모두 첫 줄부터 읽고 12월 거래 8,471건만 합산합니다. 차이는 **언제 읽기를 끝내느냐**입니다.

| 방식 | 파일 첫 줄부터 읽은 순서 | 검사한 거래 |
| --- | --- | ---: |
| [기본 앱](../budget_app/service.py#L111-L130) | 12월 합산 → 11월부터 1월까지도 계속 날짜 확인 | 100,000건 |
| [실험 코드](../tools/compare_performance.py#L26-L40) | 12월 합산 → 11월 30일 거래 한 건을 보고 **즉시 종료** | 8,472건 |

두 결과 모두 12월 지출은 **338,712,654원**이었습니다. 실험 코드는 남은 **91,528건**을 읽어 거래 객체로 변환하는 작업을 생략했습니다. 월별 인덱스는 사용하지 않았습니다.

<details>
<summary>코드 비교 · 기본 검색과 날짜 경계에서 멈추는 실험 검색</summary>

기본 앱은 일치하는 거래를 하나씩 전달합니다. 월 요약도 이 검색을 호출합니다.

[budget_app/service.py · 111–130행](../budget_app/service.py#L111-L130)

```python
def search(self, criteria: TransactionFilter) -> Iterator[Transaction]:
    """최신순 일치 거래를 전달한다. 저장 레코드가 손상되면 LedgerError가 발생한다."""
    with closing(self.repository.iter_transactions()) as transactions:
        for transaction in transactions:
            if criteria.matches(transaction):
                yield transaction

def summary(self, month: str, top: int) -> MonthlySummary:
    month = valid_month(month)
    require_positive(top, "순위 건수")
    criteria = TransactionFilter(window=DateWindow(month=month))
    income = expense = count = 0
    expenses: dict[str, int] = {}
    for transaction in self.search(criteria):
        count += 1
        if transaction.type == "income":
            income += transaction.amount
        else:
            expense += transaction.amount
            expenses[transaction.category] = expenses.get(transaction.category, 0) + transaction.amount
```

실험 코드의 핵심은 `if row.date < lower: break`입니다. 시작일과 같은 날짜는 포함합니다. 시작일과 월이 모두 없으면 기본 검색으로 돌아갑니다.

[tools/compare_performance.py · 26–40행](../tools/compare_performance.py#L26-L40)

```python
class EarlyStopLedger(LedgerService):
    """Assumes a valid newest-first file. Skipped rows are not checked for damage."""

    def search(self, criteria: TransactionFilter) -> Iterator[Transaction]:
        window = criteria.window
        lower = max(window.start or "", window.month or "")
        if not lower:
            yield from super().search(criteria)
            return
        with closing(self.repository.iter_transactions()) as rows:
            for row in rows:
                if row.date < lower:
                    break
                if criteria.matches(row):
                    yield row
```

</details>

**검색하면 첫 번째 일치에서 멈추면 되지 않나요?**

[ID 한 건 조회](../budget_app/storage.py#L149-L154)는 찾자마자 끝납니다. [조건 검색](../budget_app/models.py#L216-L227)은 일치하는 거래를 **전부** 찾아야 합니다. 실험 코드도 더 이상 일치할 수 없다는 근거가 있을 때만 멈춥니다.

| 찾는 조건 | 실험 코드가 멈추는 지점 | 이유 |
| --- | --- | --- |
| 식비만 | 파일 끝 | 날짜순이라 식비가 어느 달에든 다시 나올 수 있습니다. |
| 12월 식비 | 첫 11월 거래 | 이후에 식비가 있어도 12월 거래일 수 없습니다. |
| 6월 식비 | 첫 5월 거래 | 12~7월도 읽어서 지나가고 6월 식비만 집계합니다. |
| 1월 요약 | 파일 끝 | 1월이 실험 파일의 마지막 달이라 줄일 구간이 없습니다. |

**다음에 개선한다면** 자주 찾는 조건에 맞는 인덱스를 검토하겠습니다. 월별 인덱스는 해당 월의 첫 거래 위치를 기록해 앞부분을 건너뜁니다. 카테고리 인덱스는 식비처럼 같은 분류의 거래 위치를 모아 둡니다. 둘 다 현재 구현에는 없으며 파일을 교체할 때 위치 정보도 갱신해야 합니다.

**자동 시연**　`python demo.py 4-2 --step` · [이 문항의 시연 코드](../demo.py#L457)

<details>
<summary>CSV 가져오기 · 1,024건은 무엇이고 왜 제너레이터와 함께 쓰나요?</summary>

**1,024건씩 정렬하라는 과제 조건이 있었나요?**　없었습니다. 과제는 `list`와 `search`에서 파일 전체를 메모리에 올리지 않고 제너레이터로 최신순 결과를 제공하도록 요구했습니다. [`SORT_CHUNK = 1024`](../budget_app/storage.py#L22-L23)는 **CSV 가져오기 도중 한 묶음에 담아 정렬할 거래 수의 상한**입니다. 초기 구현에서 선택한 값이며 최적값으로 입증된 수치는 아닙니다.

**제너레이터를 쓰는데 왜 리스트를 만드나요?**　제너레이터는 다음 거래를 언제 읽을지 제어합니다. 아직 읽지 않은 거래의 날짜까지 알 수는 없습니다. CSV에 1일, 15일, 30일 순으로 들어 있다면 첫 거래를 읽자마자 최종 파일 맨 앞에 쓰는 순간 최신순이 깨집니다. 그래서 입력은 한 건씩 받고, 정렬할 때만 제한된 수를 모읍니다.

| 단계 | 실제 처리 | 메모리에 모으는 범위 |
| --- | --- | --- |
| [CSV 읽기](../budget_app/csv_io.py#L14-L34) | `csv_transactions()`가 각 행을 검증하고 `yield`로 거래를 전달합니다. | 한 번 요청할 때 한 건 |
| [부분 정렬](../budget_app/storage.py#L162-L174) | `islice`로 최대 1,024건을 받아 리스트로 정렬한 뒤 임시 파일에 씁니다. | 정렬 묶음 하나당 최대 1,024건. 입력이 작으면 한 묶음에 모두 들어갑니다. |
| [병합](../budget_app/storage.py#L175-L192) | 정렬된 파일별로 다음 후보를 비교해 가장 최신 거래부터 꺼냅니다. | 한 번에 최대 16개 임시 파일을 합칩니다. 파일 경로와 읽기 버퍼도 필요합니다. |
| [목록](../budget_app/cli.py#L92-L96)과 [검색](../budget_app/service.py#L111-L117) | 이미 최신순인 JSONL에서 한 건씩 꺼냅니다. | 목록은 한도에서 멈추고 검색은 일치하는 거래만 전달합니다. 1,024건을 모으지 않습니다. |

**예시 · 2,500건을 가져오면**　1,024건, 1,024건, 452건을 각각 정렬해 임시 파일 세 개를 만듭니다. 각 파일의 첫 날짜가 15일, 30일, 20일이면 30일을 먼저 쓰고 그 파일의 다음 거래를 읽어 다시 비교합니다. 이렇게 합치면 마지막 묶음에 최신 거래가 있어도 올바른 위치에 들어갑니다. 이 방식을 **외부 병합 정렬**이라고 합니다. 이후 `list --limit 1`은 완성된 파일의 첫 거래만 읽습니다. 3-1에서는 둘째 행이 손상된 파일로 이를 확인할 수 있습니다.

기본 앱은 파일을 한 번에 최대 16개씩 합칩니다. 10만 건을 1,024건씩 나누면 임시 파일이 98개라서 7개로 합친 뒤 최종 병합합니다. 실험에서는 8,192건씩 정렬해 임시 파일이 13개만 생기므로 바로 최종 병합합니다. 중간에 10만 건을 한 차례 더 읽고 쓰는 일이 줄어듭니다.

</details>

<details>
<summary>코드 비교 · CSV 입력, 묶음 정렬과 병합, 조회 한도</summary>

CSV에서 거래를 한 건씩 전달합니다.

[budget_app/csv_io.py · 27–31행](../budget_app/csv_io.py#L27-L31)

```python
details = TransactionDetails.from_input(
    row["type"], row["category"], row["amount"], row.get("memo") or "", row.get("tags") or "",
)
require_category(details.category, categories)
yield Transaction.create(valid_date(row["date"]), details)
```

가져올 때만 정렬할 묶음을 만듭니다.

[budget_app/storage.py · 162–192행](../budget_app/storage.py#L162-L192)

```python
def merge_batch(self, transactions: Iterator[Transaction]) -> int:
    """잘못된 행이 하나라도 있으면 저장 파일을 교체하지 않는다."""
    with TemporaryDirectory(prefix=".import-", dir=self.path.parent) as directory:
        sequence = 0
        count = 0
        runs: list[Path] = []
        while chunk := list(islice(transactions, SORT_CHUNK)):
            run = Path(directory) / f"{sequence}.jsonl"
            chunk.sort(key=lambda transaction: transaction.order_key, reverse=True)
            write_transactions(run, chunk)
            runs.append(run)
            sequence += 1
            count += len(chunk)
        while len(runs) > MERGE_FAN_IN:
            merged_runs = []
            for offset in range(0, len(runs), MERGE_FAN_IN):
                group = runs[offset:offset + MERGE_FAN_IN]
                combined = Path(directory) / f"{sequence}.jsonl"
                with ExitStack() as stack:
                    streams = [stack.enter_context(closing(read_rows(run, Transaction.from_row))) for run in group]
                    write_transactions(combined, newest_first(*streams))
                for run in group:
                    run.unlink()
                merged_runs.append(combined)
                sequence += 1
            runs = merged_runs
        if runs:
            with ExitStack() as stack:
                streams = [stack.enter_context(closing(read_rows(run, Transaction.from_row))) for run in runs]
                self.rewrite(newest_first(*streams))
        return count
```

실험 프로세스에서만 묶음 크기를 바꿉니다.

[tools/compare_performance.py · 23–23행](../tools/compare_performance.py#L23-L23)

```python
CHUNK = 8192
```

[tools/compare_performance.py · 86–90행](../tools/compare_performance.py#L86-L90)

```python
def worker(directory: str, variant: str, task: str) -> None:
    files = storage.DataFiles(Path(directory))
    service = LedgerService(files) if variant == "base" else EarlyStopLedger(files)
    if variant == "trial":
        storage.SORT_CHUNK = CHUNK  # Only in this child process.
```

목록 조회에서는 정렬하지 않고 반복자를 출력 함수에 넘깁니다.

[budget_app/cli.py · 92–95행](../budget_app/cli.py#L92-L95)

```python
def list_transactions(service: LedgerService, args: argparse.Namespace) -> None:
    limit = positive_int(args.limit, "조회 건수")
    with closing(service.latest(limit)) as rows:
        print_transactions(rows, service.categories())
```

[budget_app/service.py · 80–83행](../budget_app/service.py#L80-L83)

```python
def latest(self, limit: int) -> Iterator[Transaction]:
    limit = require_positive(limit, "조회 건수")
    with closing(self.repository.iter_transactions()) as rows:
        yield from islice(rows, min(limit, sys.maxsize))
```

</details>

**왜 기본 앱에는 적용하지 않았나요?**　가져오기의 최대 메모리가 26.12 MiB에서 32.87 MiB로 늘었습니다. 날짜로 일찍 멈추면 건너뛴 구간의 손상도 발견하지 못합니다. [손상된 행을 넣어 확인한 테스트](../tools/test_compare_performance.py)를 참고하세요.

<details>
<summary>전체 측정표와 재현 방법 · 효과가 없었던 조건 포함</summary>

**실험 결과**　Windows 11, Python 3.12.10에서 기본과 실험 순서를 매회 뒤집어 각각 4회 측정했습니다. [회차별 원자료](performance-results.csv)의 중앙값이며 시간 변화율은 반올림 전 값으로 계산했습니다.

| 작업 | 기본 → 실험 | 결과 확인 |
| --- | --- | --- |
| 10만 건 가져오기 | 6.5367초 → 4.6730초 | 10만 건 모두 저장. 생성 시각·ID를 제외한 거래 필드와 순서의 SHA-256 일치 |
| 12월 1일부터 메모 lunch 검색 | 0.8426초 → 0.0695초 | 동일 파일에서 1,210건의 ID와 순서 일치 |
| 12월 요약 | 0.8850초 → 0.0836초 | 8,471건, 지출 338,712,654원 |
| 1월 요약 | 0.7704초 → 0.8027초 | 8,469건, 지출 338,699,271원 |
| 기간 없는 불일치 검색 | 0.8225초 → 0.8832초 | 양쪽 모두 0건 |

1월 요약은 4.2%, 기간 없는 불일치 검색은 7.4% 더 오래 걸렸습니다. 두 경우 모두 10만 건을 검사했으며, 네 번의 실험으로 지속적인 성능 저하를 단정하기는 어렵습니다. 조회 프로세스 전체의 최대 메모리는 23.65 → 23.67 MiB였습니다.

시간은 [서비스 호출 구간](../tools/compare_performance.py#L86-L114)을 측정했습니다. 거래 수는 같은 입력을 다시 생성해 `iter_transactions()`가 전달한 건수를 별도로 세었습니다. 이 수치는 파일을 읽은 바이트 수나 디스크 접근 횟수와 다릅니다.

```powershell
python -m tools.compare_performance
python -m unittest tools.test_compare_performance
```

**어디까지 검증했나요?**　[추가 테스트 3개](../tools/test_compare_performance.py)에서 윤일·시작일·종료일 포함과 태그 조건, 예산을 포함한 요약, 생략된 구간의 손상 감지 차이, 8,193번째 거래 오류 시 원본 보존을 확인했습니다. 시간은 서비스 호출 구간, 메모리는 프로세스 전체의 최대 작업 집합입니다. 임시 디스크 사용량과 CPU별 기여도는 따로 측정하지 않았습니다.

[기존 CLI 벤치마크](../tools/benchmark.py)는 입력 열과 측정 범위가 달라 개선율 계산에서 제외했습니다. [기본 CLI 측정값](../README.md#항목-15--거래-100000건의-병목)과 구분해서 봐 주세요.

</details>

### 4-3. 일부 CSV 행이 깨졌을 때 부분 성공·롤백·리포트를 어떻게 처리하는가?

**핵심 답변**　“부분 성공을 허용하지 않습니다. 한 행이라도 잘못되면 이번 가져오기 전체를 취소하고 기존 가계부를 그대로 유지합니다. 첫 오류의 위치와 원인, 해결 방법을 화면에 표시하고 종료 코드 1을 반환합니다.”

**자동 시연**　`python demo.py 4-3 --step` · [시연 코드](../demo.py#L480-L492)

| [시연 CSV](../demo.py#L481-L483) | 처리 결과 |
| --- | --- |
| 1행 · 헤더 | 필수 열 확인 |
| 2행 · 식비 500원 | 검증 통과. 아직 가계부에 반영되지 않음 |
| 3행 · 식비 0원 | 금액 오류로 중단. 2행까지 포함해 **신규 등록 0건** |

**① 부분 성공을 왜 허용하지 않나요?**

2행의 500원만 저장하면 사용자가 3행을 고쳐 파일 전체를 다시 가져올 때 500원이 중복될 수 있습니다. 그래서 [가져오기 함수](../budget_app/service.py#L142-L146)는 거래를 한 건씩 저장하지 않고 검증 중인 거래들을 한 번의 `merge_batch()` 호출로 넘깁니다. [임시 저장 단계](../budget_app/storage.py#L162-L174)에서 오류가 나면 남은 행을 처리하지 않습니다.

<details>
<summary>코드 보기 · import_csv에서 전체 파일을 한 번에 반영하도록 요청하는 곳</summary>

[budget_app/service.py · 142–146행](../budget_app/service.py#L142-L146)

```python
def import_csv(self, source: Path) -> int:
    """반영 건수를 반환한다. 행 검증 실패 시 LedgerError와 함께 배치 전체를 취소한다."""
    self.files.check_csv_path(source)
    with closing(csv_transactions(source, self.categories())) as transactions:
        return self.repository.merge_batch(transactions)
```

[budget_app/storage.py · 162–174행](../budget_app/storage.py#L162-L174)

```python
def merge_batch(self, transactions: Iterator[Transaction]) -> int:
    """잘못된 행이 하나라도 있으면 저장 파일을 교체하지 않는다."""
    with TemporaryDirectory(prefix=".import-", dir=self.path.parent) as directory:
        sequence = 0
        count = 0
        runs: list[Path] = []
        while chunk := list(islice(transactions, SORT_CHUNK)):
            run = Path(directory) / f"{sequence}.jsonl"
            chunk.sort(key=lambda transaction: transaction.order_key, reverse=True)
            write_transactions(run, chunk)
            runs.append(run)
            sequence += 1
            count += len(chunk)
```

</details>

**② 롤백할 때 이미 읽은 정상 행은 어떻게 되나요?**

정상 행은 메모리나 임시 폴더에만 있습니다. 모든 행을 읽고 병합을 마쳐야 [`rewrite()` 호출](../budget_app/storage.py#L188-L192)에 도달합니다. 3행에서 예외가 발생하면 이 호출을 건너뛰고 임시 폴더가 정리됩니다. **원본을 덮어쓰기 전에 중단하므로 복원할 필요가 없습니다.**

<details>
<summary>코드 보기 · 검증이 끝난 뒤에만 rewrite 호출 → 임시 파일 작성 → os.replace로 교체</summary>

[budget_app/storage.py · 188–192행](../budget_app/storage.py#L188-L192)

```python
if runs:
    with ExitStack() as stack:
        streams = [stack.enter_context(closing(read_rows(run, Transaction.from_row))) for run in runs]
        self.rewrite(newest_first(*streams))
return count
```

[budget_app/storage.py · 156–160행](../budget_app/storage.py#L156-L160)

```python
def rewrite(self, additions: Iterable[Transaction] = (), *, remove_id: str | None = None) -> None:
    with atomic_path(self.path) as staged:
        with closing(self.iter_transactions()) as existing:
            retained = (transaction for transaction in existing if transaction.id != remove_id)
            write_transactions(staged, newest_first(retained, additions))
```

[budget_app/storage.py · 26–36행](../budget_app/storage.py#L26-L36)

```python
@contextmanager
def atomic_path(target: Path) -> Iterator[Path]:
    with NamedTemporaryFile(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent, delete=False) as temporary:
        staged = Path(temporary.name)
    try:
        yield staged
        with staged.open("r+b") as stream:
            os.fsync(stream.fileno())
        os.replace(staged, target)
    finally:
        staged.unlink(missing_ok=True)
```

</details>

**③ 오류 리포트에 무엇이 나오나요?**

[`positive_int()`](../budget_app/models.py#L52-L58)가 0원을 거부하면 [CSV 리더](../budget_app/csv_io.py#L27-L35)가 오류에 줄 번호를 붙입니다. [`handle_errors()`](../budget_app/cli.py#L28-L48)가 아래 두 줄을 표준 오류로 출력하고 종료 코드 1을 반환합니다.

> **[오류]** CSV 3행. 금액 값이 올바르지 않습니다 (0).<br>
> **[힌트]** 0보다 큰 정수를 입력하세요. 예: 15000

현재는 **처음 발견한 오류 한 건**을 화면에 알립니다. 모든 오류를 모은 별도 파일은 생성하지 않습니다. 셀 안에 줄바꿈이 있으면 해당 거래를 다 읽은 시점의 파일 줄 번호가 표시됩니다.

<details>
<summary>코드 보기 · 금액 검사 → CSV 줄 번호 추가 → 오류와 힌트 출력 및 종료 코드 반환</summary>

[budget_app/models.py · 52–58행](../budget_app/models.py#L52-L58)

```python
def positive_int(value: str, field: str) -> int:
    try:
        if re.fullmatch(r"[0-9]+", value.strip()):
            return require_positive(int(value), field)
    except ValueError:
        pass
    raise LedgerError(f"{field} 값이 올바르지 않습니다 ({value!r}).", "0보다 큰 정수를 입력하세요. 예: 15000")
```

[budget_app/csv_io.py · 14–35행](../budget_app/csv_io.py#L14-L35)

```python
def csv_transactions(source: Path, categories: set[str]) -> Iterator[Transaction]:
    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        try:
            headers = reader.fieldnames or []
            missing = set(CSV_REQUIRED).difference(headers)
            if missing:
                raise LedgerError(f"필수 CSV 열이 없습니다 ({', '.join(sorted(missing))}).", "date,type,category,amount 헤더를 포함하세요.")
            if len(set(headers)) != len(headers):
                raise LedgerError("CSV에 중복된 열 이름이 있습니다.", "각 열에 서로 다른 이름을 사용하세요.")
            for row in reader:
                if None in row or any(row[name] is None for name in CSV_REQUIRED):
                    raise LedgerError("CSV 열 개수가 올바르지 않습니다.", '누락된 값을 채우고 쉼표를 포함한 셀은 큰따옴표로 감싸세요.')
                details = TransactionDetails.from_input(
                    row["type"], row["category"], row["amount"], row.get("memo") or "", row.get("tags") or "",
                )
                require_category(details.category, categories)
                yield Transaction.create(valid_date(row["date"]), details)
        except LedgerError as error:
            raise LedgerError(f"CSV {reader.reader.line_num or 1}행. {error}", error.hint) from None
        except csv.Error as error:
            raise LedgerError(f"CSV {reader.reader.line_num or 1}행을 해석할 수 없습니다 ({error}).", "올바른 UTF-8 CSV인지 확인하고 셀의 큰따옴표를 짝지으세요.") from None
```

[budget_app/cli.py · 28–48행](../budget_app/cli.py#L28-L48)

```python
def handle_errors(function: Callable[P, int]) -> Callable[P, int]:
    @wraps(function)
    def wrapped(*args: P.args, **kwargs: P.kwargs) -> int:
        exit_code = 1
        try:
            return function(*args, **kwargs)
        except LedgerError as error:
            reason, hint = str(error), error.hint
        except (KeyboardInterrupt, EOFError) as error:
            reason, hint = "입력이 중단되었습니다.", "명령을 다시 실행하고 입력을 끝까지 완료하세요."
            exit_code = 130 if isinstance(error, KeyboardInterrupt) else 1
        except UnicodeDecodeError as error:
            reason, hint = f"UTF-8 데이터를 읽을 수 없습니다 ({error.reason}).", "파일을 UTF-8로 저장한 뒤 다시 시도하세요."
        except OSError as error:
            reason, hint = f"파일 또는 장치에 접근할 수 없습니다 ({error}).", "경로, 접근 권한, 여유 공간과 다른 프로그램에서 파일을 열었는지 확인하세요."
        except Exception as error:
            reason, hint = f"처리 중 오류가 발생했습니다 ({type(error).__name__}: {error}).", "입력과 저장 폴더를 확인한 뒤 다시 실행하세요."
        print(f"[오류] {printable(reason)}", file=sys.stderr)
        print(f"[힌트] {printable(hint)}", file=sys.stderr)
        return exit_code
```

</details>

**④ 원본이 그대로라는 걸 어떻게 확인했나요?**

[데모](../demo.py#L480-L492)에서 가져오기 전후의 SHA-256이 일치했습니다. [자동 테스트](../tests/test_cli.py#L218-L229)에서는 정렬 묶음을 1건으로 줄여 2행을 임시 파일에 쓴 다음 3행에서 실패하게 했습니다. 원본 파일을 바이트 단위로 비교하고 임시 폴더가 사라진 것까지 확인했습니다.

<details>
<summary>검증 코드 보기 · 데모의 해시 비교와 테스트의 원본·임시 폴더 검사</summary>

[demo.py · 480–492행](../demo.py#L480-L492)

```python
def q4_3(self):
    bad = "date,type,category,amount\n2024-01-01,expense,food,500\n2024-01-02,expense,food,0\n"
    print("정상 행 뒤에 금액이 0인 행을 섞었습니다.\n" + bad)
    (self.folder / "bad.csv").write_text(bad, encoding="utf-8")
    before = hashlib.sha256(self.tx.read_bytes()).hexdigest()
    self.run(
        "잘못된 CSV 가져오기", "3행에 오류가 있으면 앞의 정상 행도 저장되지 않아야 합니다.",
        "import --from bad.csv", error=True, expected="3행")
    after = hashlib.sha256(self.tx.read_bytes()).hexdigest()
    print("[원본 검증] hashlib.sha256(tx.read_bytes()).hexdigest()")
    print("저장 전 SHA-256", before, "\n저장 후 SHA-256", after)
    check(before == after, "원본 변경")
    return "첫 오류의 행 번호·원인·힌트 보고 · 전체 취소로 0건 반영 · 수정 후 전체 재시도 가능"
```

[tests/test_cli.py · 218–229행](../tests/test_cli.py#L218-L229)

```python
def test_bad_csv_rolls_back_even_after_staging_valid_records(self) -> None:
    self.register("food")
    self.add("2024-01-10")
    before = self.files.transactions.read_bytes()
    source = self.base / "bad.csv"
    source.write_text("date,type,category,amount\n2024-01-20,expense,food,13\n2024-01-21,expense,food,0\n", encoding="utf-8-sig")
    stderr = StringIO()
    with patch("budget_app.storage.SORT_CHUNK", 1), redirect_stderr(stderr):
        self.assertEqual(main(["--data-dir", str(self.data), "import", "--from", str(source)]), 1)
    self.assertIn("CSV 3행", stderr.getvalue())
    self.assertEqual(self.files.transactions.read_bytes(), before)
    self.assertFalse(list(self.data.glob(".import-*")))
```

</details>

<details>
<summary>직접 실행하기 · 잘못된 CSV 만들기와 원본 비교</summary>

문서 상단의 문항별 데모 준비 명령을 실행한 뒤 같은 PowerShell 창에서 확인합니다.

```powershell
$bad = Join-Path $demo 'bad.csv'
@('date,type,category,amount','2024-01-01,expense,food,500','2024-01-02,expense,food,0') | Set-Content -Encoding utf8 $bad
$file = Join-Path $demo 'transactions.jsonl'
$before = (Get-FileHash $file).Hash
python @ledger import --from $bad
$LASTEXITCODE
$before -eq (Get-FileHash $file).Hash
python -m unittest discover -s tests -k bad_csv_rolls_back -v
```

예상 결과는 종료 코드 `1`, 해시 비교 `True`, 테스트 `OK`입니다.

</details>

**추가 질문 · 부분 성공이 필요하다면?**　정상 행을 먼저 살릴 수 있는 대신 재시도 때 중복을 막아야 합니다. 선택 기능으로 추가한다면 반영 건수와 제외된 행 번호·사유를 보고하고, 실패한 행만 다시 제출할 수 있게 하겠습니다. 현재는 실패한 파일 전체를 고쳐 다시 제출하면 됩니다.

## 항목 5. 보너스 크레딧을 위한 시연

### 5-1. 백업과 복구

**핵심 답변**　“`backup`으로 같은 시점의 JSONL 4개를 UTC 시각이 붙은 ZIP에 저장합니다. 복구할 때는 빈 폴더에 풀고 그 폴더를 `--data-dir`로 지정합니다. 시연에서는 파일 4개와 1월 예산 500,000원을 확인했습니다.”

**자동 시연**　`python demo.py 5-1 --step` · [이 문항의 시연 코드](../demo.py#L494)

**백업 중 잠금**　백업도 공통 세션 안에서 실행하므로 파일 네 개를 읽는 동안 같은 폴더의 다른 CLI 쓰기를 막습니다.

<details>
<summary>구현 코드 보기 · execute</summary>

[budget_app/cli.py · execute · 294–298행](../budget_app/cli.py#L294-L298)

```python
def execute(args: argparse.Namespace) -> int:
    files = DataFiles(args.data_dir.resolve())
    with files.session():
        args.handler(LedgerService(files), args)
    return 0
```

</details>

**백업 파일 생성**　UTC 시각으로 이름을 만들고 네 파일을 압축합니다. ZIP 작성이 완료된 뒤에만 최종 경로에 반영합니다.

<details>
<summary>구현 코드 보기 · create_backup</summary>

[budget_app/backup.py · create_backup · 19–28행](../budget_app/backup.py#L19-L28)

```python
def create_backup(files: DataFiles) -> Path:
    folder = files.directory / "backups"
    folder.mkdir(exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    path = folder / f"ledger_{timestamp}.zip"
    with atomic_path(path) as staged:
        with ZipFile(staged, "w", compression=ZIP_DEFLATED) as archive:
            for source in files.records:
                archive.write(source, arcname=source.name)
    return path
```

</details>

**개념**　백업은 특정 시점의 파일을 함께 보관하고, 복구는 별도 폴더에서 같은 상태를 읽을 수 있는지 확인하는 과정입니다.

<details>
<summary>데모 실행 명령 보기</summary>

```powershell
python @ledger backup
$zip = Get-ChildItem (Join-Path $demo 'backups') -Filter '*.zip' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$copy = Join-Path $demo ([guid]::NewGuid().ToString('N'))
Expand-Archive -LiteralPath $zip.FullName -DestinationPath $copy
(Get-ChildItem $copy -Filter '*.jsonl').Count
python -m budget_app --data-dir $copy budget get --month 2024-01
```

</details>

**실행 결과**　복구 폴더에 JSONL 4개가 있었고 1월 예산 500,000원을 다시 읽었습니다.

### 5-2. 반복 거래

**핵심 답변**　“반복 규칙은 매달 같은 거래를 만들기 위해 저장해 두는 설정입니다. 등록할 때는 지출이 생기지 않습니다. 원하는 달에 적용하면 그달 거래가 생기고, 같은 규칙을 같은 달에 다시 적용해도 중복으로 기록되지 않습니다.”

**실행 예시 · 매월 31일 월세 150,000원**　거래가 없는 임시 가계부에서 [규칙 등록](../budget_app/service.py#L160-L164)과 [월별 적용](../budget_app/service.py#L173-L195)을 확인했습니다.

| 실행한 명령 | 일어난 일 | 2월 월세 지출 |
| --- | --- | ---: |
| `recurring add` | 31일 월세 규칙만 저장 | 0원 |
| `recurring apply --month 2024-02` | 31일이 없어 윤년의 말일인 29일에 거래 1건 생성 | 150,000원 |
| 같은 달에 한 번 더 적용 | 기존 거래 1건을 발견하고 추가 생성은 건너뜀 | 150,000원 |

**자동 시연**　`python demo.py 5-2 --step` · [이 문항의 시연 코드](../demo.py#L514)

**월별 고유 ID 계산**　달력에서 말일을 얻고 규칙 ID와 대상 월을 조합합니다. 같은 입력에는 같은 UUID가 만들어집니다.

<details>
<summary>구현 코드 보기 · LedgerService.apply_rules</summary>

[budget_app/service.py · LedgerService.apply_rules · 174–180행](../budget_app/service.py#L174-L180)

```python
month = valid_month(month)
year, month_number = map(int, month.split("-"))
last_day = calendar.monthrange(year, month_number)[1]
candidates = {
    f"TX-{uuid5(NAMESPACE_URL, f'budget_app:{rule.id}:{month}').hex}": rule
    for rule in self.rules()
}
```

[budget_app/storage.py · 233–241행](../budget_app/storage.py#L233-L241)

```python
@dataclass(frozen=True)
class RecurringRepository:
    path: Path

    def all(self) -> list[RecurringRule]:
        return list(read_rows(self.path, RecurringRule.from_row))

    def save(self, rules: Iterable[RecurringRule]) -> None:
        replace_rows(self.path, (rule.to_row() for rule in rules))
```

</details>

**중복 방지와 말일 보정**　기존 거래의 ID를 조회해 이미 생성된 거래를 건너뜁니다. 31일 규칙을 윤년 2월에 적용하면 두 값 중 작은 29일을 사용합니다.

<details>
<summary>구현 코드 보기 · LedgerService.apply_rules</summary>

[budget_app/service.py · LedgerService.apply_rules · 183–191행](../budget_app/service.py#L183-L191)

```python
with closing(self.repository.iter_transactions()) as rows:
    existing = {row.id for row in rows if row.id in candidates}
categories = self.categories()
pending = []
for transaction_id, rule in candidates.items():
    if transaction_id not in existing:
        require_category(rule.details.category, categories)
        date_value = f"{month}-{min(last_day, rule.day):02}"
        pending.append(Transaction.create(date_value, rule.details, transaction_id))
```

</details>

**개념**　멱등성은 같은 작업을 반복해도 결과가 한 번 실행한 상태와 같다는 뜻입니다.

<details>
<summary>데모 실행 명령 보기</summary>

```powershell
python -m unittest discover -s tests -k recurring_last_day -v
```

</details>

**실행 결과**　테스트 1개가 통과했습니다. 31일 규칙을 2024년 2월에 적용한 결과는 29일 한 건이고 재적용 시 기존 1건으로 집계됐습니다.

### 5-3. 콘솔 표 정렬

**핵심 답변**　“한글처럼 넓은 문자의 표시 폭을 두 칸으로 계산해 부족한 만큼 공백을 채웁니다. 금액은 오른쪽에 맞춰 30,000원과 3,000,000원처럼 자릿수가 달라도 끝자리가 같은 열에 오도록 했습니다.”

**자동 시연**　`python demo.py 5-3 --step` · [이 문항의 시연 코드](../demo.py#L532)

**표시 폭 계산**　한글처럼 폭이 넓은 문자는 두 칸으로 세고 결합 부호 중 Mn과 Me는 폭을 더하지 않습니다.

<details>
<summary>구현 코드 보기 · display_width</summary>

[budget_app/formatting.py · display_width · 13–18행](../budget_app/formatting.py#L13-L18)

```python
def display_width(text: str) -> int:
    width = 0
    for character in text:
        if category(character) not in {"Mn", "Me"}:
            width += 2 if east_asian_width(character) in {"F", "W"} else 1
    return width
```

</details>

**공백 위치 결정**　목표 폭과 실제 폭의 차이만큼 공백을 만듭니다. 오른쪽 정렬이면 숫자 앞에 붙입니다.

<details>
<summary>구현 코드 보기 · align</summary>

[budget_app/formatting.py · align · 21–23행](../budget_app/formatting.py#L21-L23)

```python
def align(text: str, width: int, *, right: bool = False) -> str:
    padding = " " * max(0, width - display_width(text))
    return padding + text if right else text + padding
```

</details>

**금액 열에 적용**　금액에만 right=True를 지정해 자릿수가 달라도 마지막 숫자가 같은 위치에 오게 합니다.

<details>
<summary>구현 코드 보기 · print_transactions</summary>

[budget_app/formatting.py · print_transactions · 29–32행](../budget_app/formatting.py#L29-L32)

```python
def format_row(transaction_id: str, date: str, kind: str, name: str, amount: str, memo: str, tags: str) -> str:
    cells = (align(transaction_id, 35), align(date, 10), align(kind, 7), align(name, category_width),
             align(amount, 13, right=True), memo, tags)
    return " | ".join(cells)
```

</details>

**개념**　한글과 영문은 터미널에서 사용하는 칸 수가 다를 수 있습니다.

<details>
<summary>데모 실행 명령 보기</summary>

```powershell
python @ledger list --limit 3
```

</details>

**실행 결과**　한글 헤더 아래에 food·food·salary가 표시되고 30,000과 15,000, 3,000,000의 마지막 자리가 같은 열에 놓였습니다.

### 5-4. 원자적 저장

**핵심 답변**　“같은 폴더의 임시 파일에 쓰기를 마친 뒤 os.replace로 원본을 교체합니다. 교체가 실패했을 때 원본이 보존되는지는 권한 오류를 강제로 발생시켜 검증했습니다.”

**자동 시연**　`python demo.py 5-4 --step` · [이 문항의 시연 코드](../demo.py#L542)

**실제 교체 지점**　임시 경로에 결과를 완성한 뒤 os.replace가 원본 경로를 교체합니다. 교체가 실패해도 finally가 실행됩니다.

<details>
<summary>구현 코드 보기 · atomic_path</summary>

[budget_app/storage.py · atomic_path · 27–36행](../budget_app/storage.py#L27-L36)

```python
def atomic_path(target: Path) -> Iterator[Path]:
    with NamedTemporaryFile(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent, delete=False) as temporary:
        staged = Path(temporary.name)
    try:
        yield staged
        with staged.open("r+b") as stream:
            os.fsync(stream.fileno())
        os.replace(staged, target)
    finally:
        staged.unlink(missing_ok=True)
```

</details>

**실패 주입과 검증**　테스트가 os.replace에 권한 오류를 발생시키고 종료 코드, 원본 바이트, 임시 파일 유무를 각각 확인합니다.

<details>
<summary>테스트 코드 보기 · LedgerCliTests.test_atomic_replace_failure_and_protected_export_path</summary>

[tests/test_cli.py · LedgerCliTests.test_atomic_replace_failure_and_protected_export_path · 251–255행](https://github.com/hollith7-web/budget-ledger/blob/01768de31b71fdb8c16ea65431124169adc24277/tests/test_cli.py#L251-L255)

```python
before = self.files.transactions.read_bytes()
with patch("budget_app.storage.os.replace", side_effect=PermissionError("교체 실패")), redirect_stderr(StringIO()):
    self.assertEqual(main(["--data-dir", str(self.data), "delete", "--id", item]), 1)
self.assertEqual(self.files.transactions.read_bytes(), before)
self.assertFalse(list(self.data.glob("*.tmp")))
```

</details>

**개념**　교체 직전까지 원본 파일이 유지되는지를 실패 상황에서 확인합니다.

<details>
<summary>데모 실행 명령 보기</summary>

```powershell
python -m unittest discover -s tests -k atomic_replace_failure -v
```

</details>

**실행 결과**　테스트 1개가 통과했습니다. 명령은 코드 1로 끝났고 원본이 보존됐으며 임시 파일도 정리됐습니다.
