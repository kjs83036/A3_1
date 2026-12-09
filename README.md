# 문서 스캐너

휴대폰으로 찍은 문서 사진에서 종이의 네 꼭짓점을 찾아 흑백 스캔 이미지로 펴는 프로그램이다. 학습 과제로 구현했다. 평가와 파라미터 비교 결과는 [분석 보고서](docs/report.md)에서 확인할 수 있다.

> **상태:** 학습 과제 산출물. 기본 설정은 평가용 20장 중 7장(35%)에서 정답 기준을 충족했고, 45° 이상 기울어진 사진에서는 5장 모두 실패했다. 실사용 스캐너가 아니라 고전적 영상 처리 방식의 성능과 한계를 확인하는 실험용 코드다.

## 하는 일

1. **전처리:** 긴 변을 800픽셀 이하로 줄이고 회색조 변환과 가우시안 블러를 적용한다.
2. **문서 찾기:** Canny 엣지에 닫기(팽창 후 침식)를 적용해 틈을 잇고, 면적 5% 이상인 윤곽 중 꼭짓점 4개의 볼록 사각형을 고른다.
3. **펴기와 흑백화:** 네 점을 정렬해 원근을 보정하고 적응형 이진화로 스캔 이미지를 만든다.
4. **평가:** 정답 좌표와 비교해 IoU 0.90 이상, 최대 꼭짓점 오차가 대각선의 3% 이하인지 판정한다.

[처리 코드](scanner/scan.py) · [판정 코드](scanner/evaluate.py)

## 실행 환경

모든 명령은 `doc-scanner/`에서 실행한다. 로컬에서는 Python 3.12 가상환경에 [의존성](requirements.txt)(OpenCV, NumPy, Matplotlib)을 설치한다. 설치할 때만 인터넷이 필요하며 API 키나 별도 설정 파일은 없다.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Docker를 쓰려면 `docker compose build`를 실행하고, 아래의 터미널 명령 앞에 `docker compose run --rm app`을 붙인다. 컨테이너는 화면 출력이 없는 OpenCV를 사용하므로 창 앱은 로컬에서 실행한다. 컨테이너는 네트워크가 꺼진 상태(`network_mode: none`)로 실행되므로 사진 다운로드는 로컬에서 한다. [Dockerfile](Dockerfile) · [compose.yaml](compose.yaml)

## 사진과 좌표 파일

`data/photos/`와 `data/labels/`에 평가용 사진 20장, 보조 사진 1장과 정답 좌표 파일 16개가 있다. 아래 명령은 이 37개 파일의 SHA-256을 확인한다. 자신의 사진을 스캔할 때는 사진 경로만 있으면 된다. 개발용 Dizaj 사진 70장은 닫기 크기 비교에만 쓰며 저장소에는 넣지 않았다.

추가 테스트 사진 20장을 다운로드한 뒤 압축을 풀고 이미지 파일을 `data/photos_v2/`에 넣는다. [추가 테스트 사진 다운로드](https://download.codyssey.kr/cv19_test_images.zip)

```bash
python -m scanner.sources
```

정상 결과:

```text
사진 21 장과 좌표 파일 16 개를 확인했다. 문제: 0
```

없거나 내용이 다른 파일은 `확인 필요: 파일명`으로 표시되고 종료 코드 1로 끝난다. `data/`가 없는 사본에서는 [다운로드 명령](docs/download-commands.txt)을 저장소 최상위 폴더에서 실행한 뒤 해시를 확인한다. 개발용 70장이 필요한 경우에는 인터넷에 연결된 로컬 Python에서 `python -m scanner.dev_photos`를 실행한다.

## 사진 한 장 스캔하기

```bash
python -m scanner.cli data/photos/dizaj-0318.jpg
```

정상 결과:

```text
DOCUMENT_OK / 저장 5 개 → out/app
```

기본 저장 위치는 `out/app/`이다. 파일 이름에 `original`(축소된 입력), `preprocessed`(회색조와 블러), `edges`(닫기를 적용한 엣지), `contours`(후보 윤곽), `result`(흑백 스캔)가 붙는다. 사각형 후보를 찾으면 `DOCUMENT_OK`와 PNG 5개를 남긴다. 후보가 없으면 `NO_DOCUMENT`와 중간 단계 PNG 4개를 남긴다. `DOCUMENT_OK`는 후보를 찾았다는 뜻일 뿐 정답 위치와 일치한다는 뜻은 아니다. 좌표 정답과 비교한 성공 판정은 평가 명령에서 확인한다. [CLI 구현](scanner/cli.py)

기본 설정은 블러 7, Canny 50/150, 닫기 5다. `--blur`, `--low`, `--high`, `--close`로 설정을 바꾸고 `--out`으로 비교 결과를 다른 폴더에 저장할 수 있다. 블러는 양의 홀수, Canny는 `0 <= low < high`를 사용하며, 닫기는 `0`으로 끌 수 있다.

```bash
python -m scanner.cli data/photos/dizaj-0775.jpg --close 3 --out out/close-3
```

## 창에서 설정 바꾸기

```bash
python -m scanner.app data/photos/docscanner-D10-S4.jpg
```

처리 단계 다섯 개가 각각의 창에 표시된다. 트랙바로 블러와 Canny 임계값을 조정하는 동안 닫기는 기본값 5로 유지된다. `s`로 현재 이미지를 `out/app/`에 저장하고 `q`로 종료한다. 실행할 때 사진 경로를 생략하면 입력할 수 있다. [창 앱 구현](scanner/app.py)

## 평가와 테스트

| 명령 | 결과 |
|---|---|
| `python -m scanner.evaluate` | 평가용 20장을 기본 설정으로 판정하고 `out/results.csv`와 정답·검출 윤곽 비교 이미지 `out/review/`를 생성 |
| `python -m scanner.experiment` | 같은 20장에서 기본값을 포함한 7가지 설정을 비교해 `out/experiment.csv`를 생성 |
| `python -m scanner.survey` | 밝기 통계 `out/brightness.csv`와 밝기 분포 그래프 `out/histograms.png`, `out/easy-vs-hard.png`를 생성 |
| `python -m unittest discover -s tests` | 테스트 모듈 자동 탐색 및 실행 |
| `python -m unittest tests/test-cases.py` | 파일명에 하이픈이 있어 자동 탐색에서 빠지는 조건표 테스트 2개를 실행 |

보조 사진은 `python -m scanner.evaluate --only docscanner-D02-S2.jpg`로 확인한다. `--only`도 `out/results.csv`를 덮어쓰므로 20장 결과가 필요하면 전체 평가 명령을 다시 실행한다.

평가 명령은 사진별 `성공`/`실패`와 IoU·오차를 출력한 뒤 촬영 조건별 성공 수를 요약한다. 기본 설정의 기준 결과는 전체 7/20(35%)이며, 조건별 수치와 실패 원인은 [분석 보고서](docs/report.md#2-기본-설정-평가)에 있다. 테스트는 자동 탐색 35개와 조건표 2개가 모두 `OK`이면 정상이다.

추가 사진은 `--photos-v2`로 선택한다. 정답 좌표가 없어 문서 후보의 검출 여부를 기록하며, 실행 결과는 `out/photos_v2/`에 저장한다. `evaluate`의 `--only`에 따옴표로 감싼 파일명을 넘기면 추가 사진 한 장을 선택할 수 있다. 한 장 스캔과 창 앱은 두 폴더의 이미지 경로를 모두 받는다.

```bash
python -m scanner.evaluate --photos-v2
python -m scanner.experiment --photos-v2
python -m scanner.survey --photos-v2
python -m scanner.sheet --photos-v2
```

## 폴더 구성

| 경로 | 내용 |
|---|---|
| `scanner/` | 처리(`scan.py`, `geometry.py`, `edges.py`), 실행(`cli.py`, `app.py`), 평가·실험(`evaluate.py`, `experiment.py`, `survey.py`), 촬영 조건표(`cases.py`). `*_check.py` 등은 보고서 그림을 만든 탐색용 스크립트 |
| `tests/` | `unittest` 테스트 |
| `data/` | 사진과 정답 좌표 |
| `out/` | 실행 결과 CSV와 이미지. 명령을 다시 실행하면 덮어쓴다 |
| `docs/report.md` | 평가·밝기 분석·파라미터 비교 보고서 |

## 문제 해결

| 증상 | 확인할 점 |
|---|---|
| `NO_DOCUMENT` | 종이와 배경의 밝기 차가 작거나 테두리가 끊긴 경우가 많다. `--close 3`, `--low 30 --high 100`, `--blur 5`를 비교해 본다. 보고서에서 7가지 설정 모두 실패한 사진도 있다 |
| `FileNotFoundError: 사진을 읽을 수 없습니다` | 사진 경로를 `doc-scanner/` 기준 상대경로로 줬는지 확인한다 |
| Docker에서 창 앱이 열리지 않음 | 컨테이너는 화면 출력이 없는 OpenCV를 쓴다. 창 앱은 로컬 가상환경에서 실행한다 |
| 테스트 수가 35개보다 적거나 많음 | `tests/test-cases.py`는 자동 탐색에서 빠지므로 별도 명령으로 실행한다 |

## 현재 한계

- 배경 무늬, 문서 안쪽 패널, 겹친 종이가 있으면 면적·볼록성 기준만으로 종이를 구별하지 못해 다른 사각형을 고를 수 있다.
- 꼭짓점 순서를 사진 좌표 기준으로 정하므로 스캔 결과가 뒤집힐 수 있고, 강한 원근에서는 출력 종횡비가 실제 종이와 다를 수 있다.
- 판정 기준은 문서 위치만 평가한다. 글자 가독성·방향·종횡비는 평가하지 않는다.
- 조건별 표본이 5장이라 결과 일반화에 한계가 있다. 자세한 해석은 [보고서 6절](docs/report.md#6-해석과-한계)을 참고한다.

## 검증 범위

로컬 Python 3.12와 OpenCV 5.1.0에서 해시 확인, CLI(`dizaj-0318.jpg` → `DOCUMENT_OK`, `dizaj-1095.jpg` → `NO_DOCUMENT`), 테스트 37개를 실행해 통과했다. Docker 컨테이너 실행과 창·트랙바 직접 조작은 미실행 상태다.

## 자료 출처

- Shima Dizaj (2020), *A New Image Dataset for Document Corner Localization*, Mendeley Data v3, DOI 10.17632/x3nm4cxr83.3, CC BY 4.0.
- Prj2-DocScanner, *DocScanner*, Hugging Face 커밋 7144ca1, CC BY-NC 4.0.

`docscanner-*` 사진은 CC BY-NC 4.0이므로 상업적으로 사용할 수 없다. 파일별 라이선스는 [data/README.md](data/README.md)에 있다.

사진과 정답 좌표는 원 저작자의 라이선스를 따르며, 이 저장소의 다른 파일과 별개로 취급한다.
