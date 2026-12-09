"""설정을 하나씩 바꿔 같은 사진을 다시 처리하고 기본 설정과 비교한다."""
import argparse
import csv
from pathlib import Path

from scanner.cases import GROUPS, add_photo_argument, photo_inputs
from scanner.evaluate import evaluate, tally
from scanner.scan import DEFAULT

SETTINGS = {
    "기본": DEFAULT,
    "낮은 임계값": (7, 30, 100, 5),
    "높은 임계값": (7, 75, 200, 5),
    "약한 블러": (5, 50, 150, 5),
    "강한 블러": (9, 50, 150, 5),
    "닫기 없음": (7, 50, 150, 0),
    "작은 닫기": (7, 50, 150, 3),
}



def compare(base_rows, new_rows, metric="ok"):
    """새 설정에서 선택한 지표의 결과가 좋아진 사진과 나빠진 사진을 반환한다."""
    gained, lost = [], []
    for base, new in zip(base_rows, new_rows):
        before, after = base[metric], new[metric]
        if before is None or after is None:
            continue
        if after and not before:
            gained.append(base["image"])
        elif before and not after:
            lost.append(base["image"])
    return gained, lost



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="설정별 문서 검출 결과를 비교한다.")
    add_photo_argument(parser)
    args = parser.parse_args()
    photos, cases, out = photo_inputs(args.photos_v2)
    results = {
        label: evaluate(settings, review=None, cases=cases, photos=photos, with_labels=not args.photos_v2)
        for label, settings in SETTINGS.items()
    }
    base = results["기본"]
    metric = "found" if args.photos_v2 else "ok"
    outcome = "성공" if metric == "ok" else "검출"
    for label, rows in results.items():
        counts = tally(rows, metric)
        groups = " ".join(group + " " + str(counts[group][0]) for group in GROUPS if group in counts)
        gained, lost = compare(base, rows, metric)
        print(label, SETTINGS[label], "전체", outcome, counts["all"][0], "/", counts["all"][1], "|", groups)
        print("    새로 " + outcome, [Path(name).stem for name in gained], "누락", [Path(name).stem for name in lost])
    columns = list(SETTINGS) if metric == "ok" else [f"{label} 검출" for label in SETTINGS]
    table = [["image", "group"] + columns]
    for index, row in enumerate(base):
        if row[metric] is not None:
            values = [int(rows[index][metric]) for rows in results.values()]
            table.append([row["image"], row["group"]] + values)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "experiment.csv").open("w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerows(table)
    never = [Path(row[0]).stem for row in table[1:] if sum(row[2:]) == 0]
    print("모든 설정에서", "실패" if metric == "ok" else "미검출", len(never), "장", never)
