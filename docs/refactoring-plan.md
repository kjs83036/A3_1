# 책임 분리·계층 구조 개선 계획

> 상태: **PLANNED** (진단 완료, 코드 변경 없음)
> 작성일: 2026-12-09
> 계기: 평가 피드백 — "책임 분리와 코드 계층이 제대로 나뉘어 있지 않아 코드 흐름을 따라가기 어렵다"

## 1. 요약

함수 하나하나는 짧고 docstring도 있지만, `scanner/` 아래 28개 파일이 **역할 구분 없이 한 폴더에 평평하게** 놓여 있고, 진입점·실험 스크립트끼리 서로 import하면서 **의존 방향이 섞여 있다.** 그래서 "실제 처리 흐름이 어디이고, 이 함수가 그 흐름에 쓰이는가"를 매번 코드를 열어 확인해야 한다.

## 2. 진단

### 2.1 성격이 다른 파일이 한 폴더에 섞여 있음

| 역할 | 파일 |
|---|---|
| 핵심 처리 | `scan`, `edges`, `filters`, `document`, `geometry`, `images` |
| 실행 진입점 | `cli`, `app`, `explore` |
| 평가·실험 | `evaluate`, `experiment`, `survey`, `sheet` |
| 데이터·설정 | `cases`, `labels`, `sources`, `dev_photos` |
| 보고서 그림 스크립트 | `binary_check`, `blur_check`, `find_check`, `gap_check`, `warp_check`, `edge_grid`, `timing` |

README의 폴더 구성 표가 "`*_check.py` 등은 탐색용"이라고 말로 설명하고 있다. 구조가 역할을 드러내지 못한다는 신호다.

### 2.2 의존 방향이 거꾸로이거나 옆으로 얽힘

- [app.py](../scanner/app.py) → `cli`(`save_stages`, `STAGE_NAMES`), `explore`(`ignore`): 진입점이 다른 진입점에 의존한다.
- [edge_grid.py](../scanner/edge_grid.py) → `blur_check.prepare`, [find_check.py](../scanner/find_check.py) → `edge_grid`: 실험 스크립트끼리 사슬로 이어져 있다.
- `warp_check`, `find_check`, `edge_grid` → `sheet.tile`: 실행 스크립트를 라이브러리처럼 가져다 쓴다.

### 2.3 함수가 엉뚱한 모듈에 있음

| 함수 | 현재 위치 | 문제 |
|---|---|---|
| `to_gray` | [brightness.py](../scanner/brightness.py) (밝기 분석) | 핵심 파이프라인이 분석 모듈에 의존한다 |
| `binarize` | [scan.py](../scanner/scan.py) (조립 담당) | 처리 단계 하나가 오케스트레이터 안에 있다 |
| `draw_quad` | [document.py](../scanner/document.py) (검출) | 시각화가 검출 로직과 섞여 있다 |
| `convolve_at`, `gradient` | [filters.py](../scanner/filters.py) | 파이프라인에서 쓰지 않고 `blur_check`만 사용한다 |
| `threshold_labels` | [edges.py](../scanner/edges.py) | 파이프라인에서 쓰지 않는다(학습용). `low < high` 검증이 `detect_edges`와 중복된다 |
| `map_point` | [geometry.py](../scanner/geometry.py) | `warp_check`만 사용한다 |

### 2.4 파이프라인이 `scan()` 밖에서 다시 조립됨

`gap_check`, `warp_check`, `find_check`가 `resize → gray → detect_edges → close_gaps → find_document`를 각자 다시 잇는다. `scan()`을 고쳐도 이 스크립트들에는 반영되지 않고, 진짜 흐름이 어디인지 헷갈린다.

### 2.5 데이터 계약이 암묵적

- 설정이 위치 기반 튜플 `(7, 50, 150, 5)`이고, `DEFAULT[3]`, `blur, low, high, close = settings`처럼 인덱스로 접근한다.
- `scan()`은 이미지, 메타데이터(`scale`, `corners`), 시각화(`contours`)가 섞인 키 9개짜리 dict를 돌려준다. 어떤 키가 있는지 알려면 구현을 읽어야 한다.

### 2.6 핵심 로직이 `if __name__ == "__main__":` 안에 있음

- `evaluate`, `experiment`, `survey`의 출력·집계·CSV 저장이 main 블록에 그대로 있어 테스트·재사용이 불가능하다.
- [evaluate.py](../scanner/evaluate.py)의 `evaluate()` 하나가 처리, 정답 좌표 배율 변환, 판정, 리뷰 이미지 저장(파일 IO)을 모두 맡는다.

### 2.7 경로·설정이 흩어져 있음

- `cases.PHOTO_DIR`은 `__file__` 기준 절대경로다.
- `labels`의 `"data/labels"`, `sources`의 `"data/photos"`, 출력 `"out/..."`은 현재 작업 폴더 기준 상대경로다.
- [cases.py](../scanner/cases.py) 한 파일에 조건표 데이터, 경로 설정, argparse 헬퍼(`add_photo_argument`)가 함께 있다.

## 3. 목표 구조

```text
scanner/
  core/          # 순수 영상 처리 — scanner의 다른 패키지를 import하지 않음
    images.py      load_image, resize_long, to_gray
    filters.py     smooth
    edges.py       detect_edges, close_gaps
    document.py    find_document
    geometry.py    order_corners, target_size, flatten
    binarize.py    binarize
    pipeline.py    ScanSettings, ScanResult, scan()
  data/          # 경로·데이터셋 지식
    paths.py       ROOT, PHOTO_DIR, LABEL_DIR, OUT_DIR (모두 ROOT 기준)
    cases.py, labels.py, sources.py, dev_photos.py
  evaluation/    # core + data 사용
    metrics.py     judge, tally, compare (순수 함수)
    runner.py      evaluate (처리+판정만, 파일 저장 없음)
    survey.py      measure, brightness_stats, border_contrast
  viz/           # 그리기·저장
    draw.py        draw_quad, tile, edge_tile
    output.py      save_stages, write_csv
  apps/          # 얇은 진입점, 각각 main(argv) 함수
    cli.py, app.py, explore.py, evaluate.py, experiment.py, survey.py, sheet.py
experiments/     # 보고서 그림 스크립트 — 패키지 밖으로 분리
  blur_check.py, gap_check.py, find_check.py, warp_check.py,
  binary_check.py, edge_grid.py, timing.py
```

```mermaid
flowchart TD
  apps[apps: 진입점] --> evaluation
  apps --> viz
  apps --> core
  experiments[experiments: 보고서 그림] --> evaluation
  experiments --> viz
  experiments --> core
  evaluation --> core
  evaluation --> data
  viz --> core
```

**의존 규칙:** `apps / experiments → evaluation / viz → core`. `data`는 `core`에 의존하지 않는다. 역방향 import와 같은 계층끼리의 import(예: `apps` → `apps`)는 금지한다. README에 이 규칙을 적고, 모듈 import를 검사하는 테스트를 하나 두어 다시 무너지지 않게 한다.

## 4. 코드 수준의 변경

1. **설정·결과를 dataclass로:** `ScanSettings(blur=7, low=50, high=150, close=5)`와 `ScanResult(original, preprocessed, edges, corners, flat, result, scale)`를 만든다. `contours` 그림은 `viz`에서 필요할 때 그린다. `DEFAULT[3]` 같은 인덱스 접근을 없앤다.
2. **실험 스크립트도 `scan()` 사용:** 중간 단계는 `ScanResult`에서 꺼낸다. 파이프라인 조립은 `core/pipeline.py` 한 곳에만 둔다.
3. **main 블록을 `main(argv)` 함수로:** 출력·CSV 저장은 `viz/output.py`로 옮기고, `evaluate()`에서 리뷰 이미지 저장을 분리한다.
4. **학습용 함수 분리:** `convolve_at`, `gradient`, `threshold_labels`는 과제 요구사항이면 `core/learning.py`처럼 이름으로 구분하고, 아니면 `experiments/`로 옮긴다. 중복된 `low < high` 검증은 하나로 합친다.
5. **트랙바 읽기 중복 제거:** `explore.read_settings`와 `app.read_panel`을 공통 헬퍼 하나로 합친다.
6. **README에 "코드 흐름" 절 추가:** 아래 한 줄과 3절의 계층 그림을 넣어, 진입점에서 바로 따라갈 수 있게 한다.

   ```text
   apps.cli.main → core.pipeline.scan → images → filters → edges → document → geometry → binarize
   ```

## 5. 진행 순서

| 단계 | 내용 | 완료 조건 |
|---|---|---|
| 0 | 현재 상태를 기준 커밋으로 남긴다(현재 `main`에 커밋 없음) | `git log`에 기준 커밋 존재 |
| 1 | 동작은 그대로 두고 파일만 3절 구조로 옮긴다 | 테스트 37개 `OK`, `python -m scanner.evaluate` 결과 7/20 유지 |
| 2 | `ScanSettings`/`ScanResult` 도입, main 블록을 `main(argv)`로 분리 | 1단계 조건 유지, 새 함수 단위 테스트 추가 |
| 3 | 실험 스크립트를 `scan()` 기반으로 교체, 의존 규칙 검사 테스트 추가 | 1단계 조건 유지, 의존 규칙 테스트 통과 |
| 4 | README·보고서의 명령 경로와 "코드 흐름" 절 갱신 | README 명령을 그대로 실행해 문서의 정상 결과와 일치 |

## 6. 주의할 점

- 명령 경로가 `python -m scanner.cli` → `python -m scanner.apps.cli` 등으로 바뀌면 README·[report.md](report.md)·테스트의 명령을 함께 고쳐야 한다. 기존 경로에 얇은 래퍼를 남기는 방법도 있다.
- `tests/test-cases.py`처럼 자동 탐색에서 빠지는 테스트도 단계마다 별도로 실행한다.
- 결과 수치(7/20, 조건별 성공 수)가 바뀌면 리팩터링이 동작을 바꾼 것이므로 원인을 찾을 때까지 다음 단계로 넘어가지 않는다.
