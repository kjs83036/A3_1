"""설정을 하나씩 바꿔 20장을 다시 평가하고 기본 설정과 비교한다."""
import csv
from pathlib import Path

from scanner.cases import GROUPS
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



def compare(base_rows, new_rows):
    """(기본에서 실패했다가 새 설정에서 성공한 이름들, 그 반대인 이름들)."""
    gained, lost = [], []
    for base, new in zip(base_rows, new_rows):
        if new["ok"] and not base["ok"]:
            gained.append(base["image"])
        elif base["ok"] and not new["ok"]:
            lost.append(base["image"])
    return gained, lost



if __name__ == "__main__":
    results = {label: evaluate(settings, review=None) for label, settings in SETTINGS.items()}
    base = results["기본"]
    for label, rows in results.items():
        counts = tally(rows)
        groups = " ".join(group + " " + str(counts[group][0]) for group in GROUPS)
        gained, lost = compare(base, rows)
        print(label, SETTINGS[label], "전체", counts["all"][0], "/ 20 |", groups)
        print("    새로 성공:", [name[:-4] for name in gained], "새로 실패:", [name[:-4] for name in lost])
    table = [["image", "group"] + list(SETTINGS)]
    for index, row in enumerate(base):
        table.append([row["image"], row["group"]] + [int(results[label][index]["ok"]) for label in SETTINGS])
    Path("out").mkdir(exist_ok=True)
    with open("out/experiment.csv", "w", newline="") as file:
        csv.writer(file).writerows(table)
    never = [row[0][:-4] for row in table[1:] if sum(row[2:]) == 0]
    print("어떤 설정에서도 실패:", len(never), "장", never)