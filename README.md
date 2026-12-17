# 나만의 용돈 기입장

**수입과 지출을 기록하고, 월 예산과 실제 지출을 비교하는 Python 콘솔 가계부입니다.** 거래 관리, 검색, 월별 요약, 카테고리, 예산, CSV 가져오기·내보내기까지 미션의 필수 기능 10개와 백업·반복 거래·콘솔 표·원자적 저장 보너스 4개를 구현했습니다.

거래는 프로그램을 종료해도 JSONL 파일에 남습니다. 잘못된 CSV는 배치 전체를 취소하고, 거래 수정·삭제 중 파일 교체가 실패하면 기존 내용을 보존합니다. 기본 목록은 최신 거래 20건을 한 줄씩 읽어 표시합니다.

[실행하기](#실행하기) · [평가 시연](#평가-시연) · [요구사항 대응표](#요구사항-대응표) · [설계와 구현](#설계와-구현) · [저장 파일과 CSV](#저장-파일과-csv) · [검증 결과](#검증-결과) · [프로젝트 이력](#프로젝트-이력)

## Enter로 전체 데모 진행하기

Windows에서는 저장소 폴더의 [`demo.cmd`](demo.cmd)를 더블클릭하세요. 터미널에서는 저장소 루트에서 [`demo.py`](demo.py)를 실행합니다. Python 3.10 이상이 필요합니다.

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
| 3-3 | CSV 식비 두 건의 문자열 연결과 정수 합산 비교, 검색·월 요약 45,000원 대조, 잘못된 금액 거부 |
| 4-1 | 점심 거래를 CSV와 JSONL로 비교하고 저장 형식 선택 근거 설명 |
| 4-2 | 10만 건 처리 시간·메모리 비교, 선택 재측정 |
| 4-3 | 잘못된 CSV 3행 보고 및 반영 전후 SHA-256 비교 |
| 5-1 | ZIP 복원 후 파일 4개와 예산 확인 |
| 5-2 | 윤년 2월 말일 처리와 중복 생성 방지 |
| 5-3 | 한글 헤더와 금액 열의 표시 폭 측정 |
| 5-4 | 파일 교체 실패를 직접 주입하고 원본과 임시 파일 확인 |

## 동료평가표로 확인하기

평가 화면의 항목 순서에 따라 아래 결과를 확인할 수 있습니다. 각 질문을 받았을 때 말할 답변, 실행할 명령, 이어서 물어볼 질문은 [동료평가 16문항 상세 답변과 보너스 시연](docs/evaluation-answers.md)에 정리했습니다.

| 평가표 항목 | 시연하거나 설명할 핵심 근거 |
| --- | --- |
| 1. 기능과 오류 처리 · 7문항 | 샘플 5건을 가져와 1월 지출 215,000원을 확인합니다. 추가한 거래의 ID로 수정·삭제하고, 새 프로세스에서 거래·카테고리·예산을 다시 읽습니다. 사용 중인 카테고리 삭제와 잘못된 CSV는 오류·힌트·종료 코드 1을 확인합니다. |
| 2. 구조와 안전한 변경 · 3문항 | 거래일 수정 한 건을 따라가며 CLI 입력, 서비스 검증, 불변 모델 교체, 저장소의 임시 파일 쓰기와 원자적 교체를 설명합니다. 교체 실패 테스트는 원본 바이트를 비교합니다. |
| 3. Python 구현 원리 · 3문항 | 둘째 행이 손상된 파일에서 조회 한도를 1과 2로 바꾸어 제너레이터의 읽기 범위를 확인합니다. 실패한 명령에 `--debug`를 붙여 시간 측정·로그·예외 처리 순서를 보고, CSV 문자열이 검증된 정수 금액으로 바뀌는 과정을 설명합니다. |
| 4. 설계 선택과 확장 · 3문항 | JSONL과 CSV로 같은 거래의 태그를 표현해 비교합니다. 10만 건 가져오기 7.483초의 병합 과정을 설명하고, 정상 행 다음에 오류 행을 넣어 전체 취소와 원본 해시 보존을 확인합니다. |
| 5. 보너스 크레딧 | 31일 반복 규칙을 윤년 2월에 두 번 적용해 29일 거래 한 건을 확인합니다. 백업 복구, 한글 표 정렬, 파일 교체 실패 테스트도 개별 시연할 수 있습니다. |

## 실행하기

Python **3.10 이상**이 필요합니다. 프로그램과 테스트 모두 표준 라이브러리로 실행됩니다. 저장소를 내려받아 `README.md`와 `budget_app/`이 보이는 위치에서 실행합니다.

```text
python --version
python -m budget_app --help
python -m budget_app category add
python -m budget_app add
python -m budget_app list --limit 3
```

1. `category add`에서 `food`를 등록합니다. 최초 데이터 폴더의 카테고리는 비어 있습니다.
2. `add`에서 `2024-01-15`, `expense`, `food`, `15000`, `점심`, `meal,work`를 차례대로 입력합니다. 메모와 태그는 Enter만 눌러 생략할 수 있습니다.
3. `[저장 완료] id=TX-…`가 표시됩니다. 수정이나 삭제에 쓸 ID는 언제든 `list`나 `search`에서 확인할 수 있습니다.

기본 저장 위치는 현재 디렉터리의 `./data`입니다. 자료를 분리할 때는 `python -m budget_app --data-dir 경로 명령`처럼 옵션을 명령 앞에 둡니다. 모든 명령과 하위 명령에 `--help`가 있습니다. 예를 들어 `python -m budget_app budget set --help`로 예산의 입력 형식을 확인할 수 있습니다.

## 평가 시연

아래 PowerShell 블록을 저장소 루트의 **같은 터미널에서 순서대로** 실행합니다. 첫 블록이 실행마다 `demo-data/` 아래 새 시연 폴더를 선택하므로 개인 가계부와 평가 데이터가 분리됩니다. 다른 셸에서는 `$demo` 대신 빈 폴더 경로를 지정하고 `category add`, `add`, `recurring add`에 값을 한 줄씩 입력하면 됩니다.

### 1. 샘플 가져오기와 월별 계산

PowerShell에서 `@ledger`는 아래에 한 번 저장한 실행 옵션을 펼칩니다. 예를 들어 `python @ledger list`는 시연 폴더의 거래를 조회합니다. 한글이 깨지면 같은 터미널에서 `$env:PYTHONIOENCODING = "utf-8"`을 한 번 실행하세요.

```powershell
$demo = Join-Path (Get-Location).Path ("demo-data/manual-" + (Get-Date -Format 'yyyyMMdd-HHmmss-ffffff'))
Write-Output $demo
$ledger = '-m', 'budget_app', '--data-dir', $demo
foreach ($name in @('food', 'transport', 'rent', 'salary')) {
    $name | python @ledger category add
}
python @ledger import --from examples/january.csv
python @ledger budget set --month 2024-01 --amount 500000
python @ledger summary --month 2024-01 --top 3
```

[샘플 CSV](examples/january.csv)는 거래일이 섞여 있는 5건입니다. 가져오기에서 `[완료] imported=5, skipped=0`을 확인하고, 요약을 아래 출력과 대조합니다.

```text
[2024-01 월별 요약]
총 수입: 3,000,000원
총 지출: 215,000원
잔액: 2,785,000원
예산: 500,000원 (사용률 43.0%)
예산 초과 아님
지출 TOP 3
1) rent 150,000원
2) food 45,000원
3) transport 20,000원
```

식비 두 건 `15,000 + 30,000`을 먼저 합산한 뒤 카테고리 순위를 매깁니다. 예산을 200,000원으로 바꾸면 사용률 **107.5%**, 초과액 **15,000원**이 표시됩니다. 거래가 없는 달은 `데이터 없음`과 0원 합계를 출력합니다.

```powershell
python @ledger budget set --month 2024-01 --amount 200000
python @ledger budget get --month 2024-01
python @ledger summary --month 2024-01 --top 3
```

### 2. 최신순 목록, 다중 검색, CSV 내보내기

```powershell
python @ledger list --limit 3
python @ledger search --from 2024-01-15 --to 2024-01-31 --category food --type expense --q 점심 --tag meal

$export = Join-Path $demo 'january-export.csv'
python @ledger export --out $export --from 2024-01-15 --to 2024-01-30
Get-Content -Encoding UTF8 -LiteralPath $export
```

- **목록**은 1월 30일, 15일, 14일 거래 순서입니다.
- **검색**은 1월 15일 `점심, 음료 포함` 한 건입니다. 시작일을 포함하고, 카테고리·타입·메모·태그 조건을 모두 만족합니다.
- **내보내기**는 헤더 다음에 1월 30일과 15일 거래 두 건을 담습니다. 쉼표가 들어간 메모와 태그 셀은 큰따옴표로 감쌉니다.

### 3. 대화형 추가부터 수정·삭제까지

```powershell
$added = @('2024-01-20', 'expense', 'food', '1200', 'review snack', 'review,snack') |
    python @ledger add
$added
$id = [regex]::Match(($added -join "`n"), 'TX-[0-9a-f]{32}').Value
if (-not $id) { throw 'The added entry did not return an ID.' }

python @ledger update --id $id --date 2024-01-31 --amount 2500 --memo 'review snack after update'
python @ledger list --limit 1
python @ledger delete --id $id
python @ledger search --tag review
```

수정 때 추가와 같은 ID가 표시됩니다. `list --limit 1`에서 1월 31일과 `2,500`을 확인합니다. 삭제 이후 같은 태그로 검색하면 `거래 데이터 없음`이 표시됩니다. 새 명령 프로세스에서도 결과가 이어지는지 확인하는 절차입니다.

### 4. CSV 오류와 사용 중인 카테고리 보호

```powershell
$bad = Join-Path $demo 'bad.csv'
@('date,type,category,amount', '2024-01-22,expense,food,1000', '2024-01-23,expense,food,0') |
    Set-Content -Encoding utf8 -LiteralPath $bad
$transactions = Join-Path $demo 'transactions.jsonl'
$before = (Get-FileHash -LiteralPath $transactions).Hash
python @ledger import --from $bad
$LASTEXITCODE
$before -eq (Get-FileHash -LiteralPath $transactions).Hash

'food' | python @ledger category remove
$LASTEXITCODE
python @ledger category list
```

가져오기는 3행의 금액 `0`에 대해 `[오류]`와 `[힌트]`를 출력합니다. 종료 코드는 `1`, 해시 비교는 `True`입니다. 2행이 유효해도 전체 배치가 취소되었다는 증거입니다. `food`는 기존 거래가 쓰고 있어 삭제가 차단되며, 종료 코드 `1`과 함께 목록에 계속 표시됩니다.

### 5. 반복 거래, 중복 방지, 백업 복구

```powershell
@('31', 'expense', 'rent', '50000', 'monthly rent', 'monthly') |
    python @ledger recurring add
python @ledger recurring apply --month 2024-02
python @ledger recurring apply --month 2024-02
python @ledger search --from 2024-02-29 --to 2024-02-29
python @ledger backup

$archive = Get-ChildItem -LiteralPath (Join-Path $demo 'backups') -Filter 'ledger_*.zip' |
    Sort-Object LastWriteTime -Descending | Select-Object -First 1
$restored = Join-Path $demo 'restored'
Expand-Archive -LiteralPath $archive.FullName -DestinationPath $restored
python -m budget_app --data-dir $restored list --limit 1
python -m budget_app --data-dir $restored budget get --month 2024-01
```

처음 적용하면 `생성=1건, 기존=0건`, 다시 적용하면 `생성=0건, 기존=1건`을 표시합니다. 2월 31일에 해당하는 규칙은 윤년 말일인 2월 29일에 기록됩니다. 복구 폴더에서는 동일한 최신 거래와 1월 예산 `200,000원`을 확인할 수 있습니다.

## 요구사항 대응표

아래 명령은 모두 `python -m budget_app` 뒤에 이어서 입력합니다. ‘확인 기준’은 평가할 때 관찰할 결과입니다.

| 필수 기능 | 명령과 옵션 | 확인 기준 |
| --- | --- | --- |
| 거래 추가 | `add` | 날짜·타입·카테고리·금액·메모·태그를 대화형으로 입력하면 고유 ID가 표시됩니다. |
| 거래 목록 | `list --limit 3` | 거래일 최신순입니다. 같은 날은 등록 시각과 ID의 내림차순입니다. 기본 한도는 20건입니다. |
| 거래 검색 | `search --from 2024-01-01 --to 2024-01-31 --category food --type expense --q 점심 --tag meal` | 지정한 조건을 모두 만족하는 거래를 최신순으로 표시합니다. 기간의 양 끝을 포함하며, 검색은 시작일 또는 종료일만 지정해도 됩니다. |
| 월별 요약 | `summary --month 2024-01 --top 3` | 총수입·총지출·잔액·카테고리별 지출 순위를 표시합니다. 기본 순위 개수는 5이며 지출 합계가 같으면 이름순입니다. |
| 예산 설정·조회 | `budget set --month 2024-01 --amount 500000` / `budget get --month 2024-01` | 다시 실행해도 월 예산을 읽습니다. `summary`에서 사용률과 초과 여부를 표시합니다. |
| 카테고리 관리 | `category add` / `category list` / `category remove` | 추가·삭제는 대화형입니다. 이름은 대소문자를 구분하며 중복 등록과 참조 중인 이름의 삭제를 막습니다. |
| 거래 수정 | `update --id ID --date 2024-01-31 --amount 2500` | 지정한 필드만 갱신합니다. 날짜 변경은 조회 위치에 반영되고 ID는 유지됩니다. |
| 거래 삭제 | `delete --id ID` | 한 건을 제거합니다. 수정·삭제에 존재하지 않는 ID를 넣으면 원인과 확인 방법을 표시합니다. |
| CSV 가져오기 | `import --from examples/january.csv` | 필수 열과 입력값을 검증하고 성공 건수를 표시합니다. 오류가 있으면 행 위치를 알려 주고 배치를 취소합니다. |
| CSV 내보내기 | `export --out january.csv --month 2024-01` | 지정 기간 거래를 최신순 CSV로 만들고 건수를 표시합니다. 0건이어도 헤더를 저장합니다. |

| 보너스 | 검증 방법 |
| --- | --- |
| 백업 | `backup` 후 UTC 타임스탬프가 포함된 ZIP을 열면 데이터 JSONL 4개를 확인할 수 있습니다. |
| 반복 거래 | `recurring add`, `recurring list`, `recurring apply --month 2024-02`, `recurring remove --id RULE_ID`를 지원합니다. 월급·월세처럼 매월 같은 거래를 규칙으로 관리합니다. |
| 출력 표 정렬 | `list` 또는 `search`에서 헤더, 금액의 오른쪽 정렬과 한글 이름을 고려한 표시 폭을 확인할 수 있습니다. |
| 원자적 저장 | CSV 오류의 해시 비교나 자동 테스트의 `os.replace()` 실패 주입으로 원본 보존을 확인할 수 있습니다. |

### 옵션과 입력 규칙

- **날짜·금액**은 실제 달력의 `YYYY-MM-DD`, 양수 정수인 원 단위 금액을 받습니다. 월은 `YYYY-MM`, 거래 타입은 `income` 또는 `expense`입니다. 빈 카테고리 목록에서는 `category add`부터 안내합니다.
- **검색**은 메모의 부분 일치와 태그 하나의 전체 일치를 지원합니다. 예를 들어 `--q lunch`는 `Lunch with team`을 찾고, `--tag meal`은 `MEAL`을 찾습니다. `mealtime`은 전체 일치 조건을 통과하지 않습니다.
- **수정**은 옵션 방식입니다. `--date`, `--type`, `--category`, `--amount`, `--memo`, `--tags` 중 하나 이상을 지정합니다. `--memo=`나 `--tags=`로 해당 값을 비울 수 있습니다.
- **내보내기**는 `--month` 또는 `--from`과 `--to`의 조합을 받습니다. 월과 완전한 기간을 함께 지정하면 교집합을 사용합니다. 출력 파일의 상위 폴더는 존재해야 하며 같은 경로의 파일은 성공 시 교체됩니다.
- **반복 거래**는 `(규칙 ID, 대상 월)`로 같은 거래 ID를 계산합니다. 해당 거래가 남아 있으면 재적용할 때 건너뜁니다. 이미 생성된 거래를 삭제하면 다음 적용에서 다시 생성할 수 있습니다. 규칙을 삭제한 뒤에도 생성해 둔 거래는 유지됩니다.
- **종료 코드**는 정상 `0`, 입력이나 파일 오류 `1`, Ctrl+C `130`입니다. 오류 메시지는 이유와 해결 힌트를 제공합니다. PowerShell은 `$LASTEXITCODE`, Bash 계열은 `$?`로 결과를 확인합니다.

## 설계와 구현

```mermaid
flowchart LR
    User["사용자 입력"] --> CLI["CLI · 명령 해석과 오류 처리"]
    CLI --> Service["서비스 · 거래와 예산 규칙"]
    Service --> Models["모델 · dataclass와 값 검증"]
    Service --> Storage["저장소 · 스트리밍과 원자적 교체"]
    Service --> CSV["CSV 읽기와 쓰기"]
    Service --> Backup["ZIP 백업"]
    Storage --> Files[("JSONL 파일 4개")]
    CLI --> Table["콘솔 표"]
```

| 모듈 | 평가할 때 볼 부분 |
| --- | --- |
| [`__main__.py`](budget_app/__main__.py) · [`cli.py`](budget_app/cli.py) | `python -m budget_app` 진입점, `argparse` 옵션 정의, 대화형 입력, `@handle_errors` 적용 |
| [`models.py`](budget_app/models.py) | `Transaction`, `RecurringRule` 데이터 클래스, 타입 힌트, `valid_date`, `positive_int`, 검색 조건 결합 |
| [`service.py`](budget_app/service.py) | 카테고리 참조 보호, 월별 집계, 예산·반복 거래 정책, CSV와 백업 작업 위임 |
| [`csv_io.py`](budget_app/csv_io.py) | CSV 헤더·인코딩·행 번호 처리, 거래 변환과 출력 |
| [`backup.py`](budget_app/backup.py) | ZIP 백업 생성 및 내보내기 대상 보호 |
| [`storage.py`](budget_app/storage.py) | `read_rows`와 `iter_transactions`, 정렬 파일 병합, `atomic_path`, `.ledger.lock` |
| [`formatting.py`](budget_app/formatting.py) | 거래 표를 한 행씩 표시하고 한글 폭과 금액 정렬을 계산 |

**공통 처리와 책임 경계**　[거래 모델](budget_app/models.py#L103-L143)은 CLI와 CSV가 공유하는 `from_input()`으로 입력을 정리하고, 직접 생성한 거래에도 `__post_init__()` 검증을 적용합니다. [월별 보고서](budget_app/service.py#L27-L47)는 사용률과 초과액을 계산하고 CLI는 표시만 맡습니다. [서비스](budget_app/service.py#L50-L57)는 거래·카테고리·예산·반복 규칙을 각각 담당하는 네 저장소에 읽기와 쓰기를 맡깁니다.

### 최신순을 유지하는 제너레이터

정렬 키는 **거래일, 등록 시각, ID**입니다. 쓰기 과정에서 기존 정렬 흐름과 새 거래 흐름을 `heapq.merge`로 병합해 저장 순서를 유지합니다. `read_rows()`는 JSONL을 한 줄 읽고 해석해 `yield`하며, `iter_transactions()`가 거래 하나씩 전달합니다. 아래 조회는 N건까지만 요청하고 `closing`으로 읽던 파일을 닫습니다. [목록 조회 코드](budget_app/cli.py#L92)

```python
with closing(service.latest(limit)) as rows:
    print_transactions(rows, service.categories())
```

| 작업 | 처리 비용과 메모리에 두는 데이터 |
| --- | --- |
| `list --limit k` | 거래를 최대 k건 읽습니다. 처리 중인 거래와 카테고리 목록을 사용합니다. |
| `search` | 최대 전체 거래를 훑고, 조건을 통과한 행을 출력할 때마다 전달합니다. |
| `summary` | 거래를 순회해 월 수입·지출을 누적하고 지출 카테고리별 합계만 따로 모아 정렬합니다. |
| 단건 추가·수정·삭제 | 정렬 순서와 파일 교체 규칙을 유지하기 위해 기존 거래 파일을 재작성합니다. |
| `import` | 입력 1,024건씩 정렬해 임시 JSONL에 기록하고, 임시 파일 최대 16개를 한 번에 병합합니다. 정렬용 거래 묶음과 각 병합 입력의 다음 행을 메모리에 둡니다. |

### 데이터 모델과 예외 처리

`Transaction`은 `@dataclass(frozen=True)`로 정의합니다. 수정은 `dataclasses.replace()`로 변경본을 만들고 기존 ID를 유지합니다. `Literal["income", "expense"]`, `amount: int`, `tags: tuple[str, ...]`는 코드가 기대하는 값을 표현합니다. `positive_int()`와 `valid_type()`은 실제 CLI·CSV 입력을 실행 중에 검사합니다.

`@handle_errors`를 `main()`에 적용해 잘못된 옵션, 입력 중단, 파일 오류를 한 곳에서 이유·힌트·종료 코드로 바꿉니다. 거래 CRUD와 예산 계산은 서비스가 담당하므로 각 업무 함수에서 사용자 메시지 형식을 반복해서 구현할 필요가 없습니다. [데코레이터 코드](budget_app/cli.py#L28)

### 쓰기 실패와 동시 접근 처리

1. 대상과 **같은 디렉터리**에 임시 파일을 만듭니다.
2. 결과 전체를 쓰고 스트림을 닫은 뒤 `os.fsync()`로 임시 파일 내용을 동기화합니다.
3. `os.replace()`가 성공하면 대상 경로가 완성된 새 파일을 가리킵니다. 실패하면 기존 경로에 원본 파일이 남습니다.
4. 명령 실행 중에는 데이터 폴더의 `.ledger.lock`에 운영체제 파일 잠금을 획득합니다. 이미 사용 중이면 두 번째 명령은 힌트와 함께 종료합니다.

CSV 가져오기는 모든 행의 검증과 정렬을 마친 뒤 거래 파일을 교체합니다. 백업도 같은 폴더 잠금 안에서 네 JSONL 파일을 읽어 ZIP을 생성합니다. 복구를 확인할 때는 ZIP을 빈 폴더에 풀고 `--data-dir`로 그 폴더를 지정합니다. [원자적 교체 코드](budget_app/storage.py#L27) · [잠금 코드](budget_app/storage.py#L67)

## 저장 파일과 CSV

**앱은 JSONL 4개를 원본으로 사용하고, CSV로 거래를 주고받습니다.** [가져오기](budget_app/service.py#L142-L146)는 CSV를 검증해 새 거래로 등록하고, [내보내기](budget_app/service.py#L148-L152)는 기간별 거래를 표로 복사합니다. 내보낸 CSV를 수정해도 원본은 그대로입니다. 거래 ID·등록 시각·카테고리 목록·월 예산·반복 규칙까지 복원하려면 [ZIP 백업](budget_app/backup.py#L19-L28)을 사용하세요.

CSV는 한 셀에 적은 `"monthly,housing"`을 문자열 하나로 읽습니다. 두 태그로 복원하려면 앱이 분리 규칙을 따로 정해야 합니다. JSONL은 반복 규칙의 거래 내용을 객체로, 그 안의 태그를 배열로 보존하므로 원본 저장에 선택했습니다. 단순한 예산과 카테고리도 같은 형식으로 관리해 읽기와 검증, 안전한 저장 코드를 공유합니다. CSV는 스프레드시트에서 거래를 비교하기 쉽습니다. [문항 4-1의 형식별 비교와 파일 흐름](docs/evaluation-answers.md#4-1-jsonl과-csv의-장단점은-무엇이고-왜-jsonl을-선택했는가)

기본 데이터 폴더의 영구 저장 형식은 **UTF-8 JSONL**입니다. 한 줄에 JSON 객체 하나를 보관하며, 첫 명령 실행 시 없는 파일을 초기화합니다. 아래 경로는 `--data-dir`을 쓸 경우 해당 폴더를 기준으로 바뀝니다.

| 파일 | 한 줄의 구조 |
| --- | --- |
| `data/transactions.jsonl` | `id`, `type`, `date`, `amount`, `category`, `memo`, `tags`, `created_at`. 날짜는 ISO 문자열, 등록 시각은 UTC, 금액은 정수, 태그는 문자열 배열입니다. |
| `data/categories.jsonl` | `{"name":"food"}`처럼 카테고리 한 건을 기록합니다. |
| `data/budgets.jsonl` | `{"month":"2024-01","amount":500000}`처럼 월별 예산을 기록합니다. |
| `data/recurring.jsonl` | `id`, `day`, `details`를 기록합니다. `details`는 타입·금액·카테고리·메모·태그입니다. |

```json
{"id":"TX-0123456789abcdef0123456789abcdef","type":"expense","date":"2024-01-15","amount":15000,"category":"food","memo":"점심","tags":["meal"],"created_at":"2026-12-08T09:00:00.000000+00:00"}
```

`.ledger.lock`은 동시 실행 제어용 파일이며, 백업은 `data/backups/ledger_<UTC 타임스탬프>.zip`에 생성됩니다. 기본 `data/`와 로컬 시연용 `demo-data/`는 Git에서 제외됩니다.

### 가져오기·내보내기 스키마

CSV는 UTF-8, 쉼표 구분, 헤더 포함 형식입니다. 내보내기는 아래 순서로 작성하며, 가져오기는 헤더 이름으로 열을 선택하고 UTF-8 BOM도 허용합니다.

| 열 | 필수 여부 | 값 |
| --- | --- | --- |
| `date` | 필수 | `YYYY-MM-DD` |
| `type` | 필수 | `income` 또는 `expense` |
| `category` | 필수 | 등록된 카테고리 이름 |
| `amount` | 필수 | 양수 정수. 예를 들어 `15000` |
| `memo` | 선택 | 문자열이나 빈 셀. 쉼표나 줄바꿈이 있으면 큰따옴표로 감쌉니다. |
| `tags` | 선택 | 쉼표로 구분한 이름 목록. 여러 값이 있으면 셀 전체를 큰따옴표로 감쌉니다. |

```csv
date,type,category,amount,memo,tags
2024-01-15,expense,food,15000,"점심, 음료 포함","meal,work"
```

`import`는 행마다 새 ID를 발급하므로 같은 CSV를 다시 가져오면 새 거래가 추가됩니다. 원래 거래 ID와 예산·카테고리·반복 규칙을 한 번에 옮길 때는 백업 ZIP을 사용합니다. 실제 평가 입력은 [샘플 CSV](examples/january.csv)에서 확인할 수 있습니다.

## 검증 결과

### 사전평가 후속 검증

2026-12-08 19:17 사전평가 결과는 **14/16**이었습니다. 아래는 당시 미통과한 두 항목의 변경 이력과 재평가 절차입니다.

#### 항목 12 · 실행 로그, 예외 처리, 시간 측정

| 적용 위치 | 담당하는 일 | 평가자가 관찰할 결과 |
| --- | --- | --- |
| `@handle_errors` → `main(argv)` | 인자 해석부터 명령 실행까지 예외를 사용자 메시지와 종료 코드로 변환 | 잘못된 옵션도 이유와 힌트를 출력 |
| `@log_execution` → `execute(args)` | 명령 시작·완료를 기록하고 실패 시 예외 종류와 원인을 기록한 뒤 다시 전달 | 성공 시 `complete`, 실패 시 `failed` |
| `@measure_time` → 같은 `execute(args)` | `perf_counter()`를 호출 전후에 읽고 `finally`에서 밀리초 차이를 기록 | 성공·실패 양쪽에 `elapsed_ms` 표시 |

호출 순서는 예외 처리 → 인자 해석 → 실행 로그 → 시간 측정 → 저장소 세션과 명령입니다. 시간 측정 범위에는 잠금과 파일 작업이 포함됩니다. 인자 해석 단계에서 거부된 명령은 실행 단계에 들어가기 전에 종료됩니다. [데코레이터 구현](budget_app/diagnostics.py) · [CLI 진입점](budget_app/cli.py)

```text
python -m budget_app --debug list --limit 1
python @ledger --debug list --limit 0
python -m budget_app --debug budget set --month 2024-01 --amount 500000 2>> budget-debug.log
```

일반 실행은 결과를 stdout에, 오류와 힌트를 stderr에 표시합니다. 전역 옵션 `--debug`는 stderr에 시간과 로그 레벨을 추가합니다. 마지막 명령처럼 stderr를 파일에 누적하면 예산 저장이 성공한 시각과 월, 이전 값, 새 값을 확인할 수 있습니다. 같은 방식으로 교체 실패 시 운영체제 예외 원인을 기록할 수 있습니다.

| 종료 코드 | 의미 |
| --- | --- |
| 0 | 정상 완료 또는 도움말 |
| 1 | 잘못된 입력, 파일 접근·교체 오류 등 |
| 130 | Ctrl+C로 중단 |

#### 항목 15 · 거래 100,000건의 병목

**1,024건은 CSV 가져오기에서만 쓰는 정렬 묶음의 최대 크기입니다.** 과제에서 요구한 `list`와 `search`는 최신순으로 저장된 파일을 제너레이터로 한 건씩 읽습니다. 순서가 섞인 CSV도 최신순으로 저장하려고 [가져오기 단계](budget_app/storage.py#L162-L192)에서만 여러 건을 모아 정렬합니다. 묶음 크기는 구현에서 선택했습니다.

재현 명령은 `python tools/benchmark.py`입니다. 임시 폴더에서 366일에 걸친 지출 100,000건을 날짜가 섞인 CSV로 만들고 각 명령을 새 Python 프로세스에서 실행합니다. 아래 값은 Windows에서 한 차례 측정한 경과 시간이며 프로세스 시작 비용을 포함합니다. 검색은 일치하지 않는 메모, 요약은 1월로 고정해 출력 비용을 작게 유지합니다. [측정 코드](tools/benchmark.py)

| 작업 | 실측 | 읽기·쓰기와 병목 |
| --- | ---: | --- |
| 빈 저장소로 import | 7.483초 | 1,024행씩 정렬한 98개 런을 16개씩 합쳐 7개로 만들고 최종 병합합니다. 임시 JSONL 직렬화·재해석과 반복 디스크 쓰기가 발생합니다. |
| list --limit 20 | 0.892초 | 앞의 20건만 해석합니다. 짧은 작업에서는 CLI 시작 시간도 포함됩니다. |
| 일치 결과 없는 search | 0.734초 | 10만 줄을 읽고 JSON 해석·모델 검증·키워드 비교를 수행합니다. |
| 한 달 summary | 0.777초 | 전체를 순회해 선택한 월의 카테고리 합계만 메모리에 유지합니다. |

이 입력의 CSV는 **3,000,027바이트**, 최종 JSONL은 **19,700,000바이트**였습니다. JSONL에는 필드명과 새 거래 ID, UTC 등록 시각, 빈 메모·태그도 들어갑니다. 빈 저장소에서는 런 생성·중간 병합·최종 저장 각각이 전체 데이터 한 벌을 쓰므로 JSONL 쓰기량은 약 **59.1 MB**입니다. 이는 알고리즘으로 계산한 논리적 쓰기량이며 운영체제 캐시와 파일시스템 메타데이터는 측정 범위 밖입니다. 메모리에는 정렬 중인 최대 1,024건, 병합 입력별 다음 행과 런 경로 목록이 필요합니다.

#### 10만 건 개선 실험 결과

[별도 실험 코드](tools/compare_performance.py)로 기본 구현과 실험 구현을 4회씩 번갈아 실행했습니다. 아래는 Windows 11, Python 3.12.10에서 측정한 중앙값입니다. 위 CLI 측정과 달리 수입·지출, 서로 다른 금액과 메모를 넣은 CSV를 사용하며 프로세스 시작과 화면 출력을 제외했습니다. [회차별 측정값](docs/performance-results.csv) · [검증 및 한계](docs/evaluation-answers.md#4-2-거래-10만-건에서-병목은-어디이고-어떻게-개선할-것인가)

| 작업 | 기본 | 실험 | 변화 |
| --- | ---: | ---: | ---: |
| CSV 가져오기 | 6.5367초 | 4.6730초 | 28.5% 단축 |
| 12월 메모 검색 | 0.8426초 | 0.0695초 | 91.8% 단축 |
| 12월 요약 | 0.8850초 | 0.0836초 | 90.6% 단축 |
| 기간 없는 불일치 검색 | 0.8225초 | 0.8832초 | 7.4% 증가 |
| 1월 요약 | 0.7704초 | 0.8027초 | 4.2% 증가 |
| 가져오기 최대 메모리 | 26.12 MiB | 32.87 MiB | 6.76 MiB 증가 |
| 조회 프로세스 최대 메모리 | 23.65 MiB | 23.67 MiB | 0.03 MiB 증가 |

**판단**　정렬 묶음을 1,024건에서 8,192건으로 늘리면 중간 병합을 한 단계 줄이는 대신 메모리를 더 씁니다. 최신순 파일에서 날짜 하한을 지나면 멈추는 방식은 최근 거래 조회에 유리합니다. 다만 생략한 구간의 손상을 감지하지 못하므로 기본 앱은 그대로 유지했습니다. 전체 순회가 필요한 두 작업에서는 이득이 없었고, 4회의 차이만으로 지속적인 성능 저하를 단정하기 어렵습니다.

**재현**　저장소 루트에서 `python -m tools.compare_performance`로 측정하고 `python -m unittest tools.test_compare_performance`로 경계값과 실패 사례를 확인합니다. 임시 폴더에 생성한 데이터만 사용합니다.

| 추가 개선 후보 | 적용 조건과 검증 방법 |
| --- | --- |
| 날짜 범위 조기 종료와 월별 바이트 오프셋 인덱스 | 거래일 내림차순을 이용해 시작일보다 오래된 행에서 종료하거나 월 시작 위치로 이동합니다. 파일 교체마다 인덱스 세대를 검증하고 오래된 인덱스는 전체 순회로 복구합니다. 동일 검색 결과와 해석한 행 수로 평가합니다. |
| 월별 파일 분할 | 단건 변경 시 해당 월만 재작성할 수 있습니다. 월을 넘기는 날짜 수정에는 두 파일을 함께 복구할 수 있는 커밋 기록이 필요합니다. 날짜 이동 도중 장애를 주입해 유실·중복을 검사합니다. |
| 병렬 정렬과 압축된 임시 런 | CPU가 병목인 환경에서는 독립 청크 정렬을 제한된 프로세스에 분배할 수 있습니다. 저장 공간이 부족하면 임시 런 단위 압축을 시험합니다. 같은 입력에서 경과 시간·최대 메모리·임시 공간을 함께 비교하며, 동시 작업 증가에 따른 디스크 경합도 확인합니다. |

### 구현 위치와 입력 정책

명령은 `build_parser()`에서 CLI 함수로 연결됩니다. `LedgerService`가 거래 변경·요약과 CSV 작업 순서를 정합니다. CSV 변환은 [csv_io.py](budget_app/csv_io.py), 최신순 읽기와 교체는 `TransactionRepository`가 담당합니다. 빈 폴더에서는 `DataFiles.session()`이 잠금을 잡고 누락된 JSONL을 생성한 뒤 명령을 실행합니다.

| 인터페이스 | 반환값 및 실패 계약 |
| --- | --- |
| `LedgerService.search(criteria: TransactionFilter) -> Iterator[Transaction]` | 조건을 통과한 거래를 최신순으로 전달하며 레코드 해석 오류는 소비 시점에 발생합니다. |
| `LedgerService.import_csv(source: Path) -> int` | 전체 반영 건수. 검증 실패는 `LedgerError`, 파일 접근 실패는 `OSError`로 전달합니다. |
| `LedgerService.summary(month: str, top: int) -> MonthlySummary` | 월 수입·지출·순위와 설정된 예산을 반환합니다. |

현재 가져오기 정책은 전체 성공 시 반영입니다. 부분 성공 모드를 확장한다면 `--skip-errors`로 명시한 경우에만 유효 행을 임시 파일에 모으고, 제외된 행 번호·사유와 반영 건수를 보고하도록 설계할 수 있습니다. 원본 파일 교체가 실패하면 성공 건수도 0으로 처리해야 합니다.

Windows의 Python 3.12에서 초기 제출본의 CLI 테스트 13개에 리뷰 사례 3개와 진단 로그 테스트 1개를 추가해 **CLI 17개**를 검증했습니다. 이번 리팩터링에서 [서비스 테스트 6개](tests/test_service.py)를 추가해 기본 테스트는 **총 23개**입니다. 테스트는 `TemporaryDirectory`로 실행마다 데이터를 분리하고, 실제 명령의 stdout·stderr·종료 코드와 저장 파일을 검사합니다. [CLI 테스트 코드](tests/test_cli.py)

```text
python -m unittest discover -s tests -v
```

| 검증 항목 | 합격 기준 |
| --- | --- |
| 도움말과 초기 실행 | 루트부터 하위 명령까지 `--help`가 동작합니다. 초기 데이터 파일이 자동으로 생기고 빈 카테고리의 등록 안내가 표시됩니다. |
| CRUD와 검색 | 같은 거래일의 등록 순서, 조회 제한, 다중 조건의 교집합, 날짜 수정에 따른 재정렬, 없는 ID 처리를 확인합니다. |
| 입력 검증 | 잘못된 날짜, 타입, 미등록 카테고리, 0·음수·소수 금액과 도중 입력 종료 후에도 원본이 바뀌지 않습니다. |
| 예산과 집계 | 정상 월, 빈 월, 100% 사용, 초과 경고, 카테고리 TOP N을 검사합니다. |
| CSV 교환 | 쉼표·줄바꿈·UTF-8 BOM, 기간 경계, 중복 가져오기 ID, 임시 정렬 파일 병합과 일부 정상 행이 있는 오류 배치를 검증합니다. |
| 파일 교체와 잠금 | `os.replace()` 실패 시 원본 바이트와 임시 파일 정리를 확인합니다. 잠금 중인 폴더에 두 번째 CLI가 실행되면 종료 코드 `1`을 확인합니다. |
| 반복 거래와 백업 | 윤년 말일 보정과 같은 달 재적용을 검사합니다. ZIP의 네 파일을 각각 백업 당시 원본과 바이트 단위로 비교합니다. |

위 시연에 포함된 PowerShell 블록 6개를 README에서 추출해 순서대로 실행했습니다. 예시 요약과 실제 출력이 일치했고, 오류 전후 파일 해시와 백업 복구 결과도 확인했습니다. 별도의 제출본 검증에서는 입력 순서가 섞인 CSV **17,500건**을 가져와 거래일 내림차순과 기본 목록 20건 제한을 확인했습니다.

## 프로젝트 이력

| 날짜 | 변경 | 평가에서 확인할 내용 |
| --- | --- | --- |
| 2026-12-08 | [최초 구현 및 제출](https://github.com/hollith7-web/budget-ledger/commit/6a9c71eedd0b523e0fcd8cae7fae297015de4e44) | CLI·모델·서비스·저장소를 작성하고 필수 10개와 보너스 4개를 구현했습니다. 샘플 CSV, 통합 테스트, 동료평가 문답을 함께 올렸습니다. |
| 2026-12-08 | [README 평가 절차 보강](https://github.com/hollith7-web/budget-ledger/commit/b48ea048d771954a51f9a87c2e96d9e8a216d250) | 요구사항 대응표에 확인 기준을 연결하고, 샘플 거래부터 실패 전후 해시 비교·백업 복구까지 실행 순서와 예상 결과를 기록했습니다. |
| 2026-12-08 | 과제 원문 대조 리뷰 | 미등록 카테고리 검색과 백업 덮어쓰기를 수정했습니다. 두 오류의 회귀 테스트와 목록 스트리밍의 중단 지점을 확인하는 테스트를 추가했습니다. |
| 2026-12-08 | AI 사전평가 후속 수정 | 실행 로그·예외·시간 측정의 책임을 분리하고 100,000건 실측 및 개선 후보를 기록했습니다. |
| 2026-12-17 | 성능 비교 실험 | 별도 코드로 10만 건을 4회씩 비교하고 메모리 비용과 조기 종료의 손상 감지 한계를 확인했습니다. |
| 2026-12-17 | 클래스 책임 분리 | 서비스 직접 호출 시 잘못된 값이 저장되던 문제를 수정했습니다. 거래 입력을 공통화하고 네 저장소, CSV·백업 모듈, 월별 보고서로 역할을 분리했습니다. |

구현 과정에서 먼저 거래 입력과 저장 계약을 정하고, 최신순 조회를 위해 쓰기 시점에 정렬을 유지하도록 했습니다. 그 위에 검색·월별 집계·예산을 추가한 뒤, CSV 일괄 등록과 수정·삭제의 실패 경로를 임시 파일 교체로 처리했습니다. 마지막으로 반복 거래·백업을 같은 저장 정책에 연결하고 실제 CLI 테스트를 작성했습니다. [전체 Git 커밋 이력](https://github.com/hollith7-web/budget-ledger/commits/main/)

발표와 질의응답을 연습할 때는 코드 예시와 예상 문답 12개를 정리한 [동료평가 가이드](docs/peer-review.md)를 참고할 수 있습니다.

### 동료평가에서 재현할 리뷰 결과

| 과제의 평가 기준 | 수정 전 관찰 | 현재 동작과 검증 근거 |
| --- | --- | --- |
| 존재하지 않는 카테고리 입력 검증 | `food`만 등록한 뒤 `search --category foood`를 실행하면 ‘거래 데이터 없음’과 종료 코드 0을 반환했습니다. | 오타는 등록되지 않은 이름이라는 오류와 해결 힌트, 종료 코드 1을 반환합니다. 등록된 `food`에 거래가 0건인 경우에는 정상 종료합니다. 두 경우를 같은 테스트에서 대조합니다. |
| 백업을 통한 복구 가능성 | `backup`이 생성한 ZIP을 `export --out`에 지정하면 정상 종료하며 백업을 CSV로 교체했습니다. | 데이터 폴더의 백업 경로를 확인해 해당 출력을 거부합니다. 종료 코드 1과 실행 전후 ZIP 전체 바이트의 일치를 검사합니다. |
| 제너레이터의 읽기 중단 | 기존 최신순·건수 검사는 화면 결과를 확인했습니다. 추가 행을 실제로 해석하는지는 별도 실험이 필요했습니다. | 임시 거래 파일의 정상 첫 행 뒤에 손상된 둘째 행을 붙였습니다. `--limit 1`은 첫 거래를 반환하고 정상 종료하며, `--limit 2`는 둘째 행에서 파일명·행 번호와 함께 오류를 반환합니다. |

세 사례만 골라 실행하려면 저장소 루트에서 다음 명령을 사용합니다. 각 테스트가 임시 폴더를 생성하므로 평가자가 백업이나 거래 파일을 직접 변경할 필요가 없습니다.

```text
python -m unittest discover -s tests -k unknown_category -v
python -m unittest discover -s tests -k preserves_existing_backup -v
python -m unittest discover -s tests -k stops_before_decoding -v
```
