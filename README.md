# 나만의 용돈 기입장

터미널에서 수입·지출을 기록하고, 기간별로 검색하거나 월 예산과 지출을 비교하는 Python 가계부입니다.

[동료평가 가이드](docs/peer-review.md)에서 요구사항별 확인 기준, 시연 절차, 코드와 연결한 개념 설명, 예상 질문과 답변을 볼 수 있습니다.

## 실행 방법

Python **3.10 이상**과 표준 라이브러리만 사용합니다. 저장소를 내려받고 `README.md`와 `budget_app` 폴더가 보이는 위치에서 터미널을 엽니다.

```text
python --version
python -m budget_app --help
python -m budget_app category add
python -m budget_app add
python -m budget_app list --limit 3
```

1. `category add`에서 `food`를 입력해 카테고리를 등록합니다. 초기 카테고리 목록은 비어 있습니다.
2. `add`가 차례로 묻는 항목에 `2024-01-15`, `expense`, `food`, `15000`, `점심`, `meal,work`를 한 줄씩 입력합니다. 메모나 태그를 생략할 때는 Enter만 누릅니다.
3. 저장 성공 메시지의 `TX-...`가 해당 거래의 ID입니다. 이후 `list`와 `search`에서도 확인할 수 있습니다.

모든 명령과 하위 명령에 `--help`를 붙일 수 있습니다. 기본 데이터 폴더는 명령을 실행한 디렉터리의 `./data`입니다. 다른 폴더를 쓰려면 전역 옵션을 명령 앞에 둡니다.

```text
python -m budget_app --data-dir demo-data category add
python -m budget_app --data-dir demo-data category list
python -m budget_app --data-dir demo-data summary --help
```

## 주요 명령

| 기능 | 명령 예 | 동작 |
| --- | --- | --- |
| 거래 추가 | `python -m budget_app add` | 날짜, 타입, 카테고리, 금액, 메모, 태그를 대화형으로 입력합니다. |
| 목록 | `python -m budget_app list --limit 3` | 거래일 최신순으로 표시합니다. 같은 날은 등록 시각이 최신인 거래부터 표시합니다. 기본 20건입니다. |
| 검색 | `python -m budget_app search --from 2024-01-01 --to 2024-01-31 --category food --type expense --q 점심 --tag meal` | 입력한 모든 조건이 일치해야 합니다. 기간의 양 끝을 포함하며 시작일이나 종료일만 지정할 수도 있습니다. 메모는 부분 일치, 태그는 태그 하나 전체가 일치해야 합니다. 메모와 태그는 대소문자를 구분하지 않습니다. |
| 요약 | `python -m budget_app summary --month 2024-01 --top 3` | 총수입, 총지출, 잔액, 지출 카테고리 순위를 표시합니다. 기본 순위 개수는 5입니다. 합계가 같은 카테고리는 이름순으로 정렬합니다. |
| 예산 설정 | `python -m budget_app budget set --month 2024-01 --amount 500000` | 월 예산을 등록하거나 교체합니다. 양수 정수로 입력합니다. |
| 예산 조회 | `python -m budget_app budget get --month 2024-01` | 월 예산을 확인합니다. `summary`는 설정된 예산의 사용률을 표시하고, 지출이 예산보다 클 때 경고합니다. |
| 카테고리 | `python -m budget_app category add` / `category list` / `category remove` | 추가와 삭제는 이름을 대화형으로 입력합니다. 사용 중인 거래나 반복 규칙이 있으면 삭제를 막습니다. 이름은 대소문자를 구분합니다. |
| 수정 | `python -m budget_app update --id ID --amount 18000 --memo 간식` | 옵션 방식으로 고정했습니다. `ID`를 실제 거래 ID로 바꿉니다. 수정할 항목을 하나 이상 지정합니다. |
| 삭제 | `python -m budget_app delete --id ID` | ID 한 건을 삭제합니다. 수정·삭제에 존재하지 않는 ID를 입력하면 원인과 해결 힌트를 출력합니다. |
| 가져오기 | `python -m budget_app import --from examples/january.csv` | CSV 거래를 검증하고 추가한 건수를 표시합니다. 샘플에는 `food`, `transport`, `rent`, `salary` 등록이 필요합니다. |
| 내보내기 | `python -m budget_app export --out january.csv --month 2024-01` | 지정한 기간의 거래를 최신순으로 UTF-8 CSV로 저장하고 건수를 표시합니다. |

수정 옵션은 `--date`, `--type`, `--category`, `--amount`, `--memo`, `--tags`입니다. 생략한 필드의 값과 거래 ID는 유지합니다. `--memo=`와 `--tags=`는 값을 비울 때 사용합니다. 날짜를 수정하면 조회 순서에 바로 반영됩니다.

`export`에는 `--month YYYY-MM` 또는 `--from YYYY-MM-DD --to YYYY-MM-DD`가 필요합니다. 월과 완전한 기간을 함께 제출하면 두 조건의 교집합을 쓰고, 기간을 지정할 때는 양 끝 날짜를 모두 넣습니다. `--out`의 상위 폴더는 미리 만들고, 동일 경로의 기존 CSV는 내보내기 성공 시 교체됩니다. 일치하는 거래가 0건이면 헤더만 저장합니다.

날짜는 실제 달력에 존재해야 하고 금액은 0보다 큰 원 단위 정수입니다. 입력이 잘못되면 이유와 해결 힌트를 출력한 뒤 종료하므로 예시를 참고해 명령을 다시 실행합니다. 정상 종료 코드는 `0`, 오류는 `1`, Ctrl+C는 `130`입니다. PowerShell에서는 직전 종료 코드를 `$LASTEXITCODE`로 확인할 수 있습니다.

## CSV 스키마

UTF-8, 쉼표 구분, 헤더 포함 형식입니다. 내보내기는 아래 열 순서로 작성합니다. 가져오기는 헤더 이름으로 열을 선택하고 UTF-8 BOM도 허용합니다.

| 열 | 필수 | 값과 예 |
| --- | --- | --- |
| `date` | 예 | `YYYY-MM-DD`, 예 `2024-01-15` |
| `type` | 예 | `income` 또는 `expense` |
| `category` | 예 | 미리 등록된 카테고리, 예 `food` |
| `amount` | 예 | 양수 정수, 예 `15000` |
| `memo` | 선택 | 문자열 또는 빈 셀. 쉼표나 줄바꿈은 CSV 큰따옴표로 감쌉니다. |
| `tags` | 선택 | 쉼표로 구분한 문자열. 여러 태그는 `"meal,work"`처럼 셀 전체를 큰따옴표로 감쌉니다. |

```csv
date,type,category,amount,memo,tags
2024-01-15,expense,food,15000,"점심, 음료 포함","meal,work"
```

각 행에는 새 거래 ID가 부여됩니다. 같은 CSV를 다시 가져오면 새 거래가 추가됩니다. 한 행이라도 잘못되면 첫 오류의 CSV 행 위치를 알려주고 이번 배치 전체를 취소합니다. 내보낸 CSV는 거래 교환에 사용하고, 원래 ID와 예산·카테고리·반복 규칙을 포함해 보관할 때는 `backup`을 사용합니다.

## 저장 파일과 처리 방식

처음 실행할 때 없는 파일을 초기화합니다. 데이터는 UTF-8 **JSONL**로 저장하며 한 줄마다 JSON 객체 하나가 있습니다.

| 파일 | 한 줄의 구조 | 예 |
| --- | --- | --- |
| `data/transactions.jsonl` | `id`, `type`, `date`, `amount`, `category`, `memo`, `tags`, `created_at` | 날짜는 문자열, 금액은 정수, 태그는 문자열 배열, 등록 시각은 UTC입니다. |
| `data/categories.jsonl` | `name` | `{"name":"food"}` |
| `data/budgets.jsonl` | `month`, `amount` | `{"month":"2024-01","amount":500000}` |
| `data/recurring.jsonl` | `id`, `day`, `details` | `details`는 타입, 금액, 카테고리, 메모, 태그를 담습니다. |

거래 파일은 거래일, 등록 시각, ID를 기준으로 내림차순을 유지합니다. `list`는 제너레이터로 앞에서 N건만, `search`는 한 줄씩 해석해 일치하는 거래만 출력합니다. 요약은 거래별 금액을 누적하고 카테고리 합계만 순위를 매깁니다. 가져오기는 일정 크기의 묶음을 임시 JSONL에 정렬하고 기존 파일과 병합합니다.

거래 추가·수정·삭제와 가져오기는 새 파일을 같은 디렉터리의 임시 경로에 완성하고 `os.replace`로 교체합니다. 교체 전에 실패하면 원본은 그대로 유지됩니다. `.ledger.lock`은 동일 폴더에서 CLI 명령이 겹쳐 실행되는 것을 막는 잠금 파일입니다. 데이터 파일은 프로그램 명령을 통해 변경하세요.

## 백업과 반복 거래

```text
python -m budget_app backup
python -m budget_app recurring add
python -m budget_app recurring list
python -m budget_app recurring apply --month 2024-02
python -m budget_app recurring remove --id RULE_ID
```

- `backup`은 `data/backups/ledger_<UTC 타임스탬프>.zip`에 데이터 JSONL 4개를 보관합니다. 백업 확인이나 복구에는 ZIP 내용을 새 데이터 폴더에 풀고 `python -m budget_app --data-dir 복구폴더 list`로 실행합니다. 잠금은 해당 폴더에 새로 생성됩니다.
- `recurring add`에서 매월 일자, 타입, 카테고리, 금액, 메모, 태그를 입력합니다. `apply`는 지정한 달의 거래를 만들고, 31일 같이 존재하지 않는 일자는 그 달 마지막 날에 기록합니다. 같은 규칙과 같은 달에 해당하는 거래가 남아 있으면 건너뜁니다. 생성한 거래를 삭제하고 다시 적용하면 복원에 해당하는 새 기록이 생성됩니다. 규칙 삭제 후에도 이미 생성한 거래는 유지됩니다.

## 샘플 검증과 코드 구조

빈 데이터 폴더에 `food`, `transport`, `rent`, `salary`를 등록한 뒤 `examples/january.csv`를 가져옵니다. 예산을 `500000`으로 설정하고 `summary --month 2024-01 --top 3`을 실행하면 총수입 **3,000,000원**, 총지출 **215,000원**, 잔액 **2,785,000원**, 예산 사용률 **43.0%**가 표시됩니다. 예산을 `200000`으로 변경하면 **15,000원 초과** 경고를 확인할 수 있습니다.

| 모듈 | 역할 |
| --- | --- |
| `__main__.py`, `cli.py` | 실행 진입점, 인자, 대화형 입력, 출력, `@handle_errors`와 종료 코드 |
| `models.py` | 불변 데이터 클래스, 공통 검증, 검색 조건 |
| `service.py` | 수정·검색·집계·예산·CSV·반복 기록의 업무 규칙 |
| `storage.py` | JSONL 제너레이터, 거래 정렬·병합, 파일 교체와 잠금 |
| `formatting.py` | 한글 표시 폭을 고려한 콘솔 테이블 |

다음 명령은 임시 데이터 폴더를 사용해 정상·오류 시나리오를 실행합니다.

```text
python -m unittest discover -s tests -v
```
