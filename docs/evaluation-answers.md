# 실제 동료평가 문항과 발표용 답변

## 데모 실행법

Python 3.10 이상과 PowerShell을 사용합니다. 저장소를 내려받고 README.md가 보이는 폴더에서 아래 블록을 **한 번** 실행하세요. 같은 터미널에서 원하는 문항의 데모를 골라 실행할 수 있습니다. 처음부터 다시 하려면 준비 블록을 다시 실행해 새 임시 폴더를 만듭니다.

PowerShell에서 `@ledger`는 아래에 한 번 저장한 실행 옵션을 펼칩니다. 예를 들어 `python @ledger list`는 임시 폴더의 거래를 조회합니다. 한글이 깨지면 같은 터미널에서 `$env:PYTHONIOENCODING = "utf-8"`을 한 번 실행하세요.

```powershell
$demo = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString('N'))
$ledger = '-m', 'budget_app', '--data-dir', $demo
foreach ($name in 'food','transport','rent','salary') {
    $name | python @ledger category add
}
python @ledger import --from examples/january.csv
python @ledger budget set --month 2024-01 --amount 500000
python @ledger summary --month 2024-01 --top 3
```

**준비 완료 기준**　가져오기 5건, 수입 3,000,000원, 지출 215,000원, 잔액 2,785,000원, 사용률 43.0%입니다. 같은 폴더에서 import만 반복하면 거래가 추가됩니다. 각 문항의 테스트는 자체 임시 폴더를 사용합니다. 의도한 오류는 바로 다음 줄의 종료 코드까지 확인하세요.

**전체 시연**　아래 명령으로 17개 테스트를 한 번에 실행합니다. 직접 값을 입력해 거래를 추가하고 백업을 복구하는 순서는 [README의 5단계 시연](../README.md#평가-시연)에 있습니다. 10만 건 측정은 4-2에서 따로 실행합니다.

```powershell
python -m unittest discover -s tests -v
```

2026년 12월에 Windows에서 확인한 결과를 각 문항에 요약했습니다. ID, 임시 경로, 실행 시간은 실행마다 달라집니다. 코드 링크는 시연에 사용한 커밋의 함수와 테스트를 가리킵니다.

## 항목 1. 기능과 오류 처리

### 1-1. add/list/search/summary/export/import/update/delete가 요구사항대로 동작하는가?

**개념**　CRUD는 거래를 만들고 읽고 고치고 지우는 네 동작입니다. 한 건을 추적할 때는 고유 ID를, 여러 건의 교환과 집계를 확인할 때는 기간·건수·합계를 사용합니다.

**발표 답변**　“여덟 명령 모두 시연과 테스트에서 기대한 결과를 확인했습니다. 거래 하나가 등록되고 수정되고 사라질 때까지는 ID로 추적합니다. 여러 거래를 모아 검색·집계하거나 CSV로 교환할 때는 날짜, 금액, 건수를 대조합니다.”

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

**코드 근거**　[cli.add](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/cli.py#L87) · [cli.list_transactions](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/cli.py#L94) · [service.search](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L135) · [service.summary](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L142) · [service.export_csv](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L177) · [service.import_csv](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L171) · [service.update](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L115) · [service.delete](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L131) · [테스트 L152](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L152)

**데모 실행**

```powershell
python @ledger list --limit 3
python @ledger search --category food --tag meal --q 점심
python @ledger export --out (Join-Path $demo 'range.csv') --from 2024-01-15 --to 2024-01-30
python -m unittest discover -s tests -k update_delete -v
```

**실행 결과**　준비 단계에서 5건을 가져왔습니다. 목록은 30일·15일·14일 순서였고 점심 검색은 15일 1건, 내보내기는 2건이었습니다. 추가·수정·삭제 테스트에서 같은 ID가 수정 뒤 앞쪽으로 이동하고 삭제 후 사라졌습니다.

### 1-2. 재실행 후 거래·카테고리·예산이 유지되는가? 저장 파일은 3개 이상인가?

**개념**　영속성은 프로세스가 종료된 뒤에도 저장한 값을 다시 읽을 수 있는 성질입니다. 파일이 존재하는지와 그 안의 값이 복원되는지를 함께 검사합니다.

**발표 답변**　“명령마다 Python 프로세스가 종료됩니다. 다음 명령이 같은 데이터 폴더를 열면 거래는 transactions.jsonl, 이름은 categories.jsonl, 월 예산은 budgets.jsonl에서 다시 읽습니다. 반복 규칙까지 포함해 영구 저장 파일이 네 개입니다.”

**판정**　첫 시연 블록 직후라면 최신 거래는 1월 30일, 목록에는 food·rent·salary·transport가 있고 예산은 500,000원입니다. 예산 변경 블록까지 실행했다면 200,000원이 맞습니다. 빈 폴더에서는 잠금을 얻은 뒤 누락된 파일을 생성합니다. 파일 수와 실제 값의 복원을 함께 확인합니다. [저장소](../budget_app/storage.py)

**코드 근거**　[storage.records](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L98) · [storage.session](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L106) · [service.categories](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L84) · [service.budget](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L164) · [테스트 L104](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L104)

**데모 실행**

```powershell
Get-ChildItem -LiteralPath $demo -Filter '*.jsonl' | Select-Object Name,Length
python @ledger list --limit 1
python @ledger category list
python @ledger budget get --month 2024-01
```

**실행 결과**　JSONL 4개가 보였습니다. 새 프로세스에서 각각 1월 30일 식비 30,000원, food·rent·salary·transport, 1월 예산 500,000원을 읽었습니다.

### 1-3. category add/list/remove와 사용 중인 카테고리 보호는 어떻게 확인하는가?

**개념**　참조 무결성은 거래와 반복 규칙에 기록된 카테고리 이름이 등록 목록에 존재하도록 유지하는 규칙입니다. 삭제 허용과 차단을 모두 검사해야 합니다.

**발표 답변**　“새 이름을 등록하면 바로 목록에 나타나고 미사용 이름은 삭제할 수 있습니다. 삭제할 때는 기존 거래와 반복 규칙을 모두 확인합니다. 어느 한쪽이라도 참조하면 삭제를 차단해 다음 조회와 반복 거래 생성에 필요한 이름을 보존합니다.”

**판정**　practice는 삭제되고 샘플의 food는 남습니다. 마지막 코드는 1입니다. food를 정리하려면 해당 거래를 검색하고 각각의 ID에 `update --id ID --category 대체이름`을 적용합니다. 반복 규칙이 쓰는 이름이라면 규칙도 먼저 정리해야 합니다. [삭제 정책](../budget_app/service.py)

**코드 근거**　[service.add_category](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L87) · [service.remove_category](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L95) · [cli.list_categories](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/cli.py#L166) · [테스트 L152](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L152) · [테스트 L264](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L264)

**데모 실행**

```powershell
'practice' | python @ledger category add
python @ledger category list
'practice' | python @ledger category remove
'food' | python @ledger category remove
$LASTEXITCODE
```

**실행 결과**　practice는 추가 후 목록에 나타나고 삭제에 성공했습니다. food 삭제는 사용 중이라는 안내와 코드 1로 끝났습니다. 반복 규칙만 참조하는 경우도 자동 테스트에서 차단됐습니다.

### 1-4. budget set이 저장되고 summary에 사용률과 초과 여부가 나오는가?

**개념**　사용률은 총지출을 예산으로 나눈 백분율입니다. 초과액은 지출에서 예산을 뺀 양수 차이입니다. 수입과 잔액은 이 계산에 들어가지 않습니다.

**발표 답변**　“예산은 월별로 저장합니다. 사용률의 분자는 그달의 총지출입니다. 예산과 지출을 원 단위 정수로 비교해 초과 여부를 결정하고, 화면에 표시할 비율은 소수 첫째 자리까지 계산합니다.”

| 같은 지출 215,000원에서 설정할 예산 | 사용률 | 확인할 결과 |
| ---: | ---: | --- |
| 500,000원 | 43.0% | 예산 이내 |
| 215,000원 | 100.0% | 초과 경고 없음 |
| 200,000원 | 107.5% | 15,000원 초과 경고 |

**시연**　각 금액으로 `budget set --month 2024-01 --amount 금액`을 실행한 뒤 새 명령으로 `budget get --month 2024-01`과 `summary --month 2024-01`을 실행합니다. 예산이 설정된 빈 달은 합계 0원, 사용률 0.0%입니다. [경계값 테스트](../tests/test_cli.py)

**코드 근거**　[service.set_budget](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L157) · [service.summary](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L142) · [cli.summary](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/cli.py#L124) · [테스트 L175](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L175)

**데모 실행**

```powershell
foreach ($amount in 500000,215000,200000,500000) {
    python @ledger budget set --month 2024-01 --amount $amount
    python @ledger summary --month 2024-01
}
```

**실행 결과**　43.0%, 100.0%, 107.5% 순으로 표시됐습니다. 초과 경고는 200,000원일 때만 15,000원으로 나왔습니다. 마지막 설정으로 시연 예산을 500,000원으로 복원했습니다.

### 1-5. import/export가 명시된 CSV 스키마를 지키는가?

**개념**　CSV 스키마는 열 이름과 순서, 필수 여부, 값 해석 방법을 정의합니다. 인용 부호는 셀 안의 쉼표와 열 경계를 구분합니다.

**발표 답변**　“내보낸 첫 줄은 date,type,category,amount,memo,tags입니다. UTF-8로 기록하고 가져올 때는 BOM이 있는 UTF-8도 받습니다. 앞의 네 열이 필수이며 가져오기는 헤더 이름으로 열을 찾습니다.”

```csv
date,type,category,amount,memo,tags
2024-01-15,expense,food,15000,"점심, 음료 포함","meal,weekdays"
```

**추가 질문 · 쉼표를 기준으로 직접 자르면 어떻게 되나요?** 이 예에서 메모와 태그가 각각 두 열로 쪼개집니다. 표준 csv 모듈은 따옴표로 감싼 범위를 한 셀로 복원합니다. 그 뒤 tags 셀 안의 두 이름을 분리합니다. 왕복 시 날짜·타입·금액·카테고리·메모·태그를 대조하고, import가 새 ID를 발급한다는 점도 설명합니다. [교환 코드](../budget_app/service.py)

**코드 근거**　[service.csv_transactions](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L54) · [service.export_csv](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L177) · [models.split_tags](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/models.py#L65) · [테스트 L196](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L196)

**데모 실행**

```powershell
$csv = Join-Path $demo 'lunch.csv'
python @ledger export --out $csv --from 2024-01-15 --to 2024-01-15
Get-Content -Encoding UTF8 -LiteralPath $csv
python -m unittest discover -s tests -k csv_round_trip -v
```

**실행 결과**　헤더 6열과 위 예시의 데이터 1행이 출력됐습니다. 왕복 테스트에서 메모와 두 태그가 보존되고 재등록된 거래에는 새 ID가 생겼습니다.

### 1-6. 잘못된 입력이나 파일 오류에서 스택트레이스 없이 이유와 힌트를 출력하는가?

**개념**　입력 오류는 값의 규칙을 위반한 경우이고 파일 오류는 읽기·쓰기 요청을 운영체제가 처리하지 못한 경우입니다. 두 경우 모두 사용자가 고칠 수 있는 단서를 전달합니다.

**발표 답변**　“입력 검증은 원인과 해결 힌트를 담은 LedgerError를 발생시킵니다. 파일 열기나 교체에서 발생한 OSError도 CLI 진입점의 handle_errors가 받아 stderr에 두 줄로 안내합니다.”

**판정**　첫 명령은 양수 정수를 입력하라는 힌트, 둘째는 파일 경로·권한을 확인하라는 힌트가 나옵니다. 각 결과에 `[오류]`와 `[힌트]`가 있고 Python의 `Traceback`이 사용자 화면에 출력되지 않는지 봅니다. [예외 처리](../budget_app/cli.py)

**코드 근거**　[models.positive_int](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/models.py#L38) · [models.LedgerError](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/models.py#L14) · [cli.handle_errors](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/cli.py#L30) · [테스트 L121](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L121)

**데모 실행**

```powershell
python @ledger list --limit 0
python @ledger import --from (Join-Path $demo 'missing.csv')
```

**실행 결과**　한도 0은 양수 정수 입력 힌트를, 없는 CSV는 경로·접근 권한 확인 힌트를 표시했습니다. 두 출력 모두 오류와 힌트 두 줄이었고 스택트레이스가 없었습니다.

### 1-7. 오류가 발생했을 때 종료 코드가 0이 아님을 어떻게 확인하는가?

**개념**　종료 코드는 프로세스가 호출한 셸에 반환하는 숫자입니다. 화면 문구를 해석하지 않고도 자동화가 성공과 실패를 판별할 수 있습니다.

**발표 답변**　“문구와 별도로 셸이 받은 종료 코드를 확인합니다. main이 반환한 값을 패키지 진입점이 SystemExit에 전달하므로 다른 프로그램도 성공과 실패를 구분할 수 있습니다.”

**판정**　차례대로 1과 0입니다. 종료 코드는 다음 외부 명령을 실행하기 전에 읽어야 합니다. Ctrl+C 중단은 130이며 Bash에서는 직전 결과를 `echo $?`로 확인합니다. [실행 진입점](../budget_app/__main__.py)

**코드 근거**　[cli.handle_errors](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/cli.py#L30) · [cli.main](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/cli.py#L306) · [__main__.SystemExit](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/__main__.py#L4) · [테스트 L94](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L94)

**데모 실행**

```powershell
python @ledger list --limit 0
$LASTEXITCODE
python @ledger list --limit 1
$LASTEXITCODE
```

**실행 결과**　잘못된 한도 직후 1, 정상 조회 직후 0이 출력됐습니다. 두 값을 각각 명령 직후에 읽었습니다.

## 항목 2. 모듈과 책임 경계

### 2-1. 코드를 3개 이상 모듈로 어떻게 나눴는가?

**개념**　모듈은 관련 함수와 클래스를 모은 Python 파일입니다. 같은 이유로 변경되는 코드를 모으면 입력 형식이나 저장 방식이 바뀔 때 수정 범위를 줄일 수 있습니다.

**발표 답변 · 왜 나눴나요?**　“한 가지 규칙이 바뀌었을 때 고칠 곳을 쉽게 찾고, 여러 명령이 같은 규칙을 쓰도록 모듈을 나눴습니다. 예를 들어 거래 추가, 수정, CSV 가져오기에 날짜 검사 코드를 각각 작성하면 한 곳만 수정했을 때 같은 날짜가 어떤 명령에서는 통과하고 다른 명령에서는 거부될 수 있습니다. 그래서 세 경로가 모두 `models.py`의 `valid_date()`를 호출하도록 했습니다. 날짜 오류가 생기면 이 함수에 입력값을 직접 넣어 확인한 다음, 각 명령이 오류를 제대로 처리하는지 검사할 수 있습니다.” [날짜 검증](../budget_app/models.py#L20) · [거래 추가](../budget_app/cli.py#L87) · [거래 수정](../budget_app/service.py#L115) · [CSV 가져오기](../budget_app/service.py#L54)

**발표 답변 · 어떻게 나눴나요?**　“거래일을 수정할 때 `cli.py`는 ID와 변경 옵션을 받고, `service.py`는 기존 거래를 조회해 변경할 필드를 정합니다. `models.py`의 검증 함수가 날짜를 확인하고 `storage.py`가 수정본을 올바른 위치에 기록합니다. 화면 정렬은 `formatting.py`, 실행 진단은 `diagnostics.py`에서 처리합니다.”

**추가 질문 · 모듈 분리가 테스트에 어떤 도움이 되나요?**　윤년 처리를 점검한다면 파일을 만들거나 콘솔에 거래를 입력할 필요 없이 `valid_date("2024-02-29")`는 통과하고 `valid_date("2023-02-29")`는 `LedgerError`를 발생시키는지 확인할 수 있습니다. 그다음 CLI 테스트에서 잘못된 날짜를 입력했을 때 종료 코드가 1인지, 기존 파일이 보존됐는지 확인합니다. 이렇게 단계별로 검사하면 날짜 계산과 파일 처리 중 어디에서 문제가 생겼는지 좁힐 수 있습니다. [입력 오류와 파일 보존 테스트](../tests/test_cli.py#L121)

**추가 질문 · 변경 요청을 어디서 처리하나요?** 출력 금액의 칸 너비를 바꾸면 포맷터를, 사용 중인 카테고리 삭제 조건을 바꾸면 서비스를 봅니다. 파일 교체 순서를 조정할 때는 저장소를 봅니다. 어느 계층이 입력을 받고 어떤 결과를 다음 계층에 넘기는지 실제 update 한 건을 기준으로 설명할 수 있습니다. [CLI](../budget_app/cli.py) · [서비스](../budget_app/service.py) · [저장소](../budget_app/storage.py)

**코드 근거**　[cli.update](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/cli.py#L113) · [service.update](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L115) · [models.valid_date](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/models.py#L20) · [storage.rewrite](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L154) · [formatting.print_transactions](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/formatting.py#L26)

**데모 실행**

```powershell
python -m unittest discover -s tests -k update_delete -v
```

**실행 결과**　테스트 1개가 통과했습니다. 변경한 1월 7일 거래가 6일 거래보다 먼저 표시됐고, 금액 5,000원과 변경한 타입도 확인했습니다. 모듈 경계는 위 링크의 호출 순서로 설명합니다.

### 2-2. 최소 두 클래스의 책임 경계를 어떻게 정했는가?

**개념**　클래스의 책임은 객체가 보유한 정보와 수행하는 연산으로 설명할 수 있습니다. 거래 한 건의 상태, 여러 거래의 저장, 업무 판단은 각각 변경되는 이유가 다릅니다.

**발표 답변 · 왜 이렇게 나눴나요?**　“어떤 정보가 있어야 그 판단을 할 수 있는지, 어떤 요구가 바뀌면 코드를 고쳐야 하는지를 기준으로 정했습니다. 거래 한 건의 정렬 키는 그 거래의 날짜와 등록 시각, ID만 알면 되므로 `Transaction`이 만듭니다. 반면 카테고리 삭제 가능 여부를 판단하려면 여러 거래와 반복 규칙을 함께 봐야 해서 `LedgerService`가 맡습니다. ID를 찾기 위해 파일을 읽거나 수정본을 안전하게 기록하는 작업은 저장 방식에 따라 바뀌므로 `TransactionRepository`에 모았습니다.” [정렬 키](../budget_app/models.py#L136) · [삭제 가능 여부 판단](../budget_app/service.py#L95) · [ID 조회와 재작성](../budget_app/storage.py#L147)

**추가 질문 · 그렇게 나누면 어떤 장점이 있나요?**　“요구가 바뀌었을 때 수정 범위가 줄고, 같은 기능을 여러 명령이 재사용하며, 문제가 생긴 단계도 따로 검사할 수 있습니다. 예를 들어 거래 금액이 0이면 서비스에서 검증에 실패하고, 정상 금액인데 파일 교체 권한이 없으면 저장 단계에서 실패합니다. 사용자가 수정에 실패했다는 같은 결과를 보더라도 두 원인을 각각 재현할 수 있습니다.” [금액 검증](../budget_app/models.py#L38) · [수정 실패 테스트](../tests/test_cli.py#L152) · [교체 실패 테스트](../tests/test_cli.py#L248)

| 변경 요청 | 먼저 확인할 클래스와 이유 | 얻는 장점 |
| --- | --- | --- |
| 같은 날짜 거래의 순서 기준 변경 | [Transaction.order_key](../budget_app/models.py#L136)가 한 거래의 비교 값을 만듭니다. | 정렬과 병합이 같은 기준을 공유합니다. 기준이 바뀌면 기존 파일의 순서도 새 기준에 맞는지 확인해야 합니다. |
| 카테고리 삭제 조건 추가 | [LedgerService.remove_category](../budget_app/service.py#L95)가 거래와 반복 규칙의 사용 여부를 함께 판단합니다. | 정책을 한곳에서 읽고 사용 중인 경우와 미사용인 경우를 나눠 검증할 수 있습니다. |
| 거래 파일의 쓰기 방식 개선 | [TransactionRepository.rewrite](../budget_app/storage.py#L154)가 기존 행과 새 거래를 병합합니다. | 추가·수정·삭제가 같은 쓰기 절차를 재사용하므로 공통 경로에서 안전성을 개선할 수 있습니다. |

**예시**　15일 거래의 금액을 2,500원으로 고치면 서비스가 기존 거래를 가져와 변경 값을 검증합니다. 불변 데이터 클래스에서 replace로 같은 ID를 가진 수정본을 만들고 저장소에 넘깁니다. 저장소는 원래 ID의 행을 제외하고 수정본을 병합합니다. 메모리에서 수정본을 만든 시점과 디스크에 반영된 시점이 구별되므로, 쓰기 실패를 검증하기도 쉽습니다. [모델](../budget_app/models.py) · [수정 로직](../budget_app/service.py)

**코드 근거**　[models.Transaction](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/models.py#L110) · [service.LedgerService](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L79) · [storage.TransactionRepository](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L134) · [service.update](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L115)

**데모 실행**

```powershell
python -c "from dataclasses import replace; from budget_app.models import Transaction, TransactionDetails; a=Transaction.create('2024-01-15', TransactionDetails('expense', 15000, 'food')); b=replace(a, amount=2500); print(a.amount, b.amount, a.id == b.id, a is b)"
```

**실행 결과**　`15000 2500 True False`가 출력됐습니다. 원래 금액이 보존됐고 수정본은 ID가 같은 별도 객체였습니다. 이 실험은 메모리 안에서만 수행합니다.

### 2-3. 파일 기반 update/delete를 어떻게 안전하게 처리했는가?

**개념**　원자적 교체는 완성된 새 파일을 대상 경로에 한 번에 반영하는 방식입니다. 동시 실행 잠금은 두 명령이 오래된 상태를 바탕으로 각자 덮어쓰는 일을 막습니다.

**발표 답변**　“같은 데이터 폴더의 잠금을 먼저 잡고 ID가 있는지 확인합니다. 기존 파일을 읽으면서 대상 행을 제외해 같은 디렉터리의 임시 파일에 씁니다. 수정이면 새 값을 정렬 위치에 병합하고, 삭제면 제외한 결과를 그대로 씁니다. 새 파일을 닫고 fsync한 뒤 os.replace로 경로를 교체합니다.”

**추가 질문 · 원자적 교체와 잠금이 둘 다 필요한 이유는요?** 교체는 완성된 파일을 한 번에 보이게 합니다. 잠금은 두 명령이 같은 옛 파일을 읽고 따로 결과를 만들어 나중 쓰기가 먼저 쓰기를 지워 버리는 상황을 막습니다. 교체 실패 시 원본 바이트가 같은지, 다른 명령이 잠금 중일 때 종료 코드 1인지 별도 테스트로 확인합니다. [저장소](../budget_app/storage.py) · [실패 주입 테스트](../tests/test_cli.py)

**코드 근거**　[service.update](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L115) · [service.delete](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L131) · [storage.rewrite](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L154) · [storage.atomic_path](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L25) · [storage.session](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L106) · [테스트 L248](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L248) · [테스트 L259](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L259)

**데모 실행**

```powershell
python -m unittest discover -s tests -k atomic_replace_failure -v
python -m unittest discover -s tests -k file_lock -v
```

**실행 결과**　두 테스트가 각각 OK였습니다. 교체 실패를 강제로 발생시킨 삭제는 코드 1을 반환했고 원본 바이트가 같았습니다. 잠금 중 두 번째 명령은 차단되고 잠금을 해제한 후 정상 실행됐습니다.

## 항목 3. Python 구현 원리

### 3-1. list/search 스트리밍을 어떻게 구현했고 왜 유리한가?

**개념**　제너레이터는 요청받을 때 다음 값을 계산하는 반복자입니다. yield로 값을 넘기고 실행 위치를 기억하므로 소비자가 충분한 결과를 받으면 읽기를 중단할 수 있습니다.

**발표 답변**　“read_rows는 파일 한 줄을 JSON으로 해석해 yield합니다. 저장소는 Transaction을 하나씩 전달하고, list는 islice로 필요한 건수만 소비합니다. search는 각 거래에 조건을 적용해 일치할 때만 yield합니다. 정렬은 쓰기 시점에 유지하므로 첫 결과를 출력하기 위해 전체 파일을 메모리에 모을 필요가 없습니다.”

**판별 실험**　정상 첫 행 다음에 손상된 JSON을 둔 임시 파일을 사용합니다. 한도 1이면 첫 거래를 정상 표시하고, 한도 2이면 둘째 행을 해석하면서 오류를 냅니다. 이는 화면에 표시할 개수뿐 아니라 읽기 범위까지 제한된다는 증거입니다. 검색 결과가 0건이면 끝까지 훑을 수 있어 메모리 절약과 검색 시간은 따로 평가합니다. [해당 테스트](../tests/test_cli.py)

**코드 근거**　[storage.read_rows](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L37) · [storage.iter_transactions](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L138) · [cli.list_transactions](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/cli.py#L94) · [service.search](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L135) · [models.matches](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/models.py#L180) · [테스트 L75](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L75) · [테스트 L135](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L135)

**데모 실행**

```powershell
python -m unittest discover -s tests -k stops_before_decoding -v
python -m unittest discover -s tests -k search_combines -v
```

**실행 결과**　손상된 둘째 행 앞에서 한도 1은 성공하고 2는 둘째 행 오류를 반환했습니다. 복합 검색 테스트에서는 조건이 맞는 두 거래만 최신순으로 남았습니다.

### 3-2. 어떤 공통 기능을 데코레이터로 분리했고 왜 필요한가?

**개념**　데코레이터는 함수를 감싸 호출 전후에 공통 동작을 추가합니다. 예외가 났을 때도 finally가 실행되므로 실패한 작업의 시간도 기록할 수 있습니다.

**발표 답변**　“handle_errors는 사용자 메시지와 종료 코드, log_execution은 명령 시작·완료·실패 로그, measure_time은 경과 시간을 담당합니다. 예외 처리는 인자 해석까지 감싸고, 로그와 시간 측정은 해석된 명령의 실행을 감쌉니다. 명령을 추가해도 공통 실행 경로를 지나므로 같은 진단 규칙이 적용됩니다.”

**실패 순서를 설명하는 시연**　`python @ledger --debug list --limit 0`을 실행합니다. 시작 로그 후 조회 한도 검증에서 예외가 발생합니다. 안쪽 시간 데코레이터의 finally가 elapsed_ms를 남기고 바깥 실행 로그가 failed를 남긴 뒤, 진입점이 이유·힌트와 코드 1을 전달합니다. 시간은 perf_counter로 측정합니다. [데코레이터](../budget_app/diagnostics.py) · [적용 위치](../budget_app/cli.py)

**코드 근거**　[cli.main](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/cli.py#L306) · [cli.execute](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/cli.py#L298) · [diagnostics.log_execution](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/diagnostics.py#L12) · [diagnostics.measure_time](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/diagnostics.py#L28) · [cli.handle_errors](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/cli.py#L30) · [테스트 L94](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L94)

**데모 실행**

```powershell
python @ledger --debug list --limit 0
$LASTEXITCODE
```

**실행 결과**　start → timing(elapsed_ms) → failed(LedgerError) → [오류] → [힌트] 순으로 나타났고 종료 코드는 1이었습니다.

### 3-3. 타입 힌트의 이점을 실제 코드에서 어떻게 확인했는가?

**개념**　타입 힌트는 값의 자료형과 함수의 입출력을 명시하는 계약입니다. 자료형이 맞는 값 중 어떤 값이 업무 규칙에 맞는지는 실행 중 검증합니다.

**발표 답변**　“LedgerService.search의 반환형 Iterator[Transaction]을 보면 호출자가 거래를 순회해서 사용한다는 계약을 읽을 수 있습니다. TransactionDetails의 amount는 int, tags는 tuple[str, ...]입니다. CSV에서 읽은 문자열 금액은 positive_int를 거친 뒤 모델에 넣으므로 월별 합계에서 정수 덧셈을 사용할 수 있습니다.”

**추가 질문 · amount: int를 붙이면 음수도 막히나요?** 음수 역시 정수입니다. 타입 힌트는 표현 가능한 자료형을 전달하고 양수 조건은 실행 중에 검증합니다. 문자열 ‘15000’은 정수로 변환되고 ‘0’은 오류가 됩니다. 잘못된 금액을 넣은 CLI 테스트에서 오류 코드와 기존 데이터 보존을 확인합니다. 이 테스트가 확인하는 대상은 런타임 검증입니다. [모델과 검증 함수](../budget_app/models.py) · [검색 반환형](../budget_app/service.py)

**코드 근거**　[models.TransactionDetails](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/models.py#L85) · [models.positive_int](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/models.py#L38) · [service.csv_transactions](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L54) · [service.search](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L135) · [테스트 L121](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L121)

**데모 실행**

```powershell
python -c "from typing import get_type_hints; from budget_app.models import positive_int, TransactionDetails; print(get_type_hints(TransactionDetails)['amount']); print(type(positive_int('15000', 'amount')))"
python -m unittest discover -s tests -k validation_and_interrupted -v
```

**실행 결과**　선언된 필드 형식과 실제 변환 결과가 모두 `<class 'int'>`였습니다. 별도 검증 테스트에서 0·음수·소수 입력은 거부되고 기존 거래 파일이 보존됐습니다.

## 항목 4. 저장 형식과 규모 확장

### 4-1. JSONL과 CSV의 장단점은 무엇이고 왜 JSONL을 선택했는가?

**개념**　저장 형식은 데이터 구조를 디스크에 표현하는 규칙입니다. JSONL은 한 줄에 한 객체를, CSV는 행과 열을 사용합니다. 자료형 보존, 공간, 다른 도구와의 교환이 선택 기준입니다.

**발표 답변**　“두 형식 모두 순차적으로 읽을 수 있습니다. 내부 거래에는 문자열 배열인 태그와 정수 금액이 있고 반복 규칙에는 중첩된 details가 있습니다. JSONL은 이 구조를 객체 한 줄로 보존해 저장 모델과 읽기 코드를 단순하게 합니다. CSV는 열 구성이 일정해 표 도구와 거래를 교환하기 편합니다.”

| 판단 기준 | JSONL 영구 저장 | CSV 교환 |
| --- | --- | --- |
| 태그 표현 | JSON 배열에 각 이름을 저장 | 따옴표로 감싼 셀을 읽고 내부 쉼표로 태그 분리 |
| 자료형과 오류 위치 | JSON의 숫자·배열을 해석하고 독립된 한 줄을 검증 | 열 이름과 값 변환 규칙이 필요하고 인용된 줄바꿈은 한 레코드에 포함 가능 |
| 공간과 이동 | 행마다 필드명이 반복되며 내부 ID와 등록 시각도 저장 | 헤더가 한 번만 나오고 교환할 열만 포함 |

**수치 해석**　10만 건 샘플에서 CSV는 3,000,027바이트, JSONL은 19,700,000바이트였습니다. CSV가 담은 네 필수 열과 내부 JSONL의 필드 집합이 달라 이 차이에는 ID·시각 등 추가 데이터 비용도 포함됩니다. [CSV 스키마와 저장 구조](../README.md#저장-파일과-csv)

**코드 근거**　[storage.read_rows](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L37) · [storage.write_rows](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L54) · [service.csv_transactions](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L54) · [service.export_csv](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L177)

**데모 실행**

```powershell
$out = Join-Path $demo 'formats.csv'
python @ledger export --out $out --month 2024-01
Get-Content -Encoding UTF8 $out | Select-String 'weekdays'
Get-Content -Encoding UTF8 (Join-Path $demo 'transactions.jsonl') | Select-String 'weekdays'
```

**실행 결과**　같은 점심 거래에서 CSV는 `"meal,weekdays"` 한 셀, JSONL은 `["meal", "weekdays"]` 배열이었습니다. JSONL에는 거래 ID와 등록 시각도 있었습니다.

### 4-2. 거래 10만 건에서 병목은 어디이고 어떻게 개선할 것인가?

**개념**　병목은 처리량이나 응답 시간을 가장 크게 제한하는 단계입니다. 데이터 건수에 따른 연산량과 실제 실행 시간을 함께 보고, 전체 순회·직렬화·디스크 쓰기 비용을 구분합니다.

**발표 답변**　“Windows에서 날짜가 섞인 10만 건을 빈 저장소로 가져오는 데 7.483초, 일치가 없는 검색에 0.734초, 월별 요약에 0.777초가 걸렸습니다. 가져오기는 1,024건씩 정렬한 98개 임시 파일을 7개로 병합한 뒤 최종 파일을 씁니다. 행을 여러 번 해석하고 직렬화하면서 디스크 쓰기가 늘어납니다.”

**개선안을 선택하는 기준**　월 검색이 빈번하면 내림차순 날짜 경계에서 조기 종료하고 월 첫 행의 바이트 위치를 인덱싱합니다. 파일 교체 뒤 낡은 위치를 쓰지 않도록 인덱스 세대를 함께 확인해야 합니다. 단건 수정이 잦다면 월별 분할로 재작성량을 줄일 수 있지만 월을 넘기는 날짜 변경에는 두 파일을 함께 복구하는 절차가 필요합니다. CPU와 디스크 중 어느 쪽이 병목인지 추가 측정한 뒤 병렬 정렬이나 임시 런 압축을 시험합니다.

**재현과 판정**　`python tools/benchmark.py`를 실행하면 임시 데이터 생성, 실제 CLI 호출과 파일 크기 측정을 반복할 수 있습니다. 개선 전후에는 같은 입력에서 결과 순서·건수, 경과 시간, 임시 공간을 비교합니다. 위 시간은 프로세스 시작 비용을 포함한 한 환경의 관찰값입니다. [벤치마크](../tools/benchmark.py)

**코드 근거**　[benchmark.main](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tools/benchmark.py#L11) · [storage.merge_batch](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L160) · [storage.rewrite](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L154) · [service.search](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L135) · [service.summary](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L142)

**데모 실행**

```powershell
python tools/benchmark.py
```

**실행 결과**　이번 재실행에서 가져오기 7.522초, 목록 20건 0.202초, 불일치 검색 1.241초, 월 요약 1.100초였습니다. CSV 3,000,027바이트와 JSONL 19,700,000바이트를 확인했습니다. 앞의 발표 답변은 README 최초 측정값을 사용합니다.

### 4-3. 일부 CSV 행이 깨졌을 때 부분 성공·롤백·리포트를 어떻게 처리하는가?

**개념**　일괄 처리의 원자성은 한 배치를 통째로 반영하거나 취소하는 성질입니다. 부분 성공 정책은 정상 행을 먼저 반영하므로 재시도 시 중복을 다루는 절차가 추가로 필요합니다.

**발표 답변**　“현재 정책은 한 배치 전체 성공입니다. 2행의 1,000원은 정상이고 3행이 0원이면 3행의 위치·이유·힌트를 표시하고 종료 코드 1을 반환합니다. 앞의 행을 임시 런에 써 두었더라도 원본 거래 파일 교체는 마지막에만 하므로 이번 배치에서 반영된 거래는 0건입니다.”

**어떻게 신뢰를 확인하나요?** README 시연은 가져오기 전후의 원본 SHA 해시를 비교합니다. 자동 테스트는 임시 정렬 묶음 크기를 1로 줄여 정상 행을 이미 임시 파일에 쓴 상황까지 재현합니다. 사용자는 오류를 고치고 배치 전체를 다시 시도할 수 있습니다. 성공한 CSV를 다시 가져오면 새 ID가 발급된다는 정책은 별도로 안내합니다.

**부분 성공을 요구한다면?** 확장안은 명시적 선택 시 유효 행만 모으고 제외된 행 번호·사유·반영 건수를 함께 보고하는 방식입니다. 재시도할 때 성공 행이 중복되는 문제까지 고려해야 합니다. 현재 동작은 첫 오류 보고와 전체 취소입니다. [오류 CSV 시연](../README.md#평가-시연) · [가져오기 구현](../budget_app/service.py)

**코드 근거**　[service.csv_transactions](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L54) · [service.import_csv](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L171) · [storage.merge_batch](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L160) · [storage.atomic_path](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L25) · [테스트 L218](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L218)

**데모 실행**

```powershell
$bad = Join-Path $demo 'broken.csv'
@('date,type,category,amount','2024-01-22,expense,food,1000','2024-01-23,expense,food,0') | Set-Content -Encoding utf8 $bad
$file = Join-Path $demo 'transactions.jsonl'
$before = (Get-FileHash $file).Hash
python @ledger import --from $bad
$LASTEXITCODE
$before -eq (Get-FileHash $file).Hash
```

**실행 결과**　CSV 3행의 금액 오류와 양수 입력 힌트가 나왔습니다. 종료 코드는 1, 해시 비교는 True였습니다. 앞의 정상 행까지 포함해 이번 배치의 반영 건수는 0건입니다.

## 항목 5. 보너스 크레딧을 위한 시연

### 5-1. 백업과 복구

**개념**　백업은 특정 시점의 파일을 함께 보관하고, 복구는 별도 폴더에서 같은 상태를 읽을 수 있는지 확인하는 과정입니다.

**발표 답변**　UTC 시각을 파일명에 넣고 네 JSONL을 ZIP에 저장합니다. 잠금 안에서 파일을 읽으므로 다른 CLI가 중간에 내용을 바꾸지 못합니다.

**코드 근거**　[service.backup](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L194) · [storage.session](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L106) · [테스트 L264](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L264)

**데모 실행**

```powershell
python @ledger backup
$zip = Get-ChildItem (Join-Path $demo 'backups') -Filter '*.zip' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$copy = Join-Path $demo ([guid]::NewGuid().ToString('N'))
Expand-Archive -LiteralPath $zip.FullName -DestinationPath $copy
(Get-ChildItem $copy -Filter '*.jsonl').Count
python -m budget_app --data-dir $copy budget get --month 2024-01
```

**실행 결과**　복구 폴더에 JSONL 4개가 있었고 1월 예산 500,000원을 다시 읽었습니다.

### 5-2. 반복 거래

**개념**　멱등성은 같은 작업을 반복해도 결과가 한 번 실행한 상태와 같다는 뜻입니다.

**발표 답변**　규칙 ID와 월로 거래 ID를 계산합니다. 거래가 이미 있으면 건너뛰고 없는 날짜는 말일로 보정합니다.

**코드 근거**　[service.apply_rules](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/service.py#L223) · [테스트 L264](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L264)

**데모 실행**

```powershell
python -m unittest discover -s tests -k recurring_last_day -v
```

**실행 결과**　테스트 1개가 통과했습니다. 31일 규칙을 2024년 2월에 적용한 결과는 29일 한 건이고 재적용 시 기존 1건으로 집계됐습니다.

### 5-3. 콘솔 표 정렬

**개념**　한글과 영문은 터미널에서 사용하는 칸 수가 다를 수 있습니다.

**발표 답변**　동아시아 문자 폭을 계산해 열의 여백을 맞추고 금액을 오른쪽 정렬합니다.

**코드 근거**　[formatting.display_width](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/formatting.py#L13) · [formatting.align](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/formatting.py#L21) · [formatting.print_transactions](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/formatting.py#L26)

**데모 실행**

```powershell
python @ledger list --limit 3
```

**실행 결과**　한글 헤더 아래에 food·food·salary가 표시되고 30,000과 15,000, 3,000,000의 마지막 자리가 같은 열에 놓였습니다.

### 5-4. 원자적 저장

**개념**　교체 직전까지 원본 파일이 유지되는지를 실패 상황에서 확인합니다.

**발표 답변**　삭제 중 os.replace가 실패하도록 설정하고 원본 바이트와 임시 파일 정리 여부를 비교합니다.

**코드 근거**　[storage.atomic_path](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L25) · [storage.rewrite](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/budget_app/storage.py#L154) · [테스트 L248](https://github.com/hollith7-web/budget-ledger/blob/c22d1418c6a9075c1f1182c2c55cd2f0a7745d8f/tests/test_cli.py#L248)

**데모 실행**

```powershell
python -m unittest discover -s tests -k atomic_replace_failure -v
```

**실행 결과**　테스트 1개가 통과했습니다. 명령은 코드 1로 끝났고 원본이 보존됐으며 임시 파일도 정리됐습니다.
