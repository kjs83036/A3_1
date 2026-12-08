"""정답 좌표로 문서 검출 성공을 판정하고 조건별로 집계한다."""
import argparse
import csv
from pathlib import Path

import cv2
import numpy as np

from scanner.cases import CASES, EXTRA_CASES, GROUPS
from scanner.document import draw_quad
from scanner.geometry import order_corners
from scanner.images import load_image
from scanner.labels import true_corners
from scanner.scan import DEFAULT, scan



def judge(found, truth, shape):
    """(성공 여부, IoU, 최대 꼭짓점 오차 ÷ 대각선). 성공은 IoU 0.9 이상이고 오차 3% 이하."""
    if found is None:
        return False, 0.0, None
    masks = []
    for quad in (found, truth):
        mask = np.zeros(shape[:2], np.uint8)
        cv2.fillConvexPoly(mask, cv2.convexHull(np.int32(quad)), 1)
        masks.append(mask)
    iou = (masks[0] & masks[1]).sum() / (masks[0] | masks[1]).sum()
    gaps = np.linalg.norm(order_corners(found) - order_corners(truth), axis=1)
    error = gaps.max() / np.hypot(shape[0], shape[1])
    return bool(iou >= 0.9 and error <= 0.03), float(iou), float(error)



def evaluate(settings=DEFAULT, names=None, review="out/review", cases=CASES):
    """조건표(cases)의 사진(names가 있으면 그 사진만)을 처리·판정한 행 리스트."""
    rows = []
    for name, group, *_ in cases:
        if names and name not in names:
            continue
        stages = scan(load_image(Path("data/photos") / name), settings)
        truth = true_corners(name) * stages["scale"]
        ok, iou, error = judge(stages["corners"], truth, stages["original"].shape)
        rows.append({"image": name, "group": group, "found": stages["corners"] is not None,
                     "ok": ok, "iou": round(iou, 3), "error": None if error is None else round(error, 3)})
        if review:
            Path(review).mkdir(parents=True, exist_ok=True)
            marked = draw_quad(draw_quad(stages["original"], truth, (0, 200, 0)), stages["corners"])
            cv2.imwrite(str(Path(review) / (name[:-4] + ".jpg")), marked)
    return rows


def tally(rows):
    """묶음별과 전체(all)의 [성공 수, 사진 수]."""
    counts = {}
    for row in rows:
        for key in (row["group"], "all"):
            counts.setdefault(key, [0, 0])
            counts[key][0] += row["ok"]
            counts[key][1] += 1
    return counts



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="기본 설정으로 사진을 처리하고 정답 좌표로 판정한다.")
    parser.add_argument("--only", nargs="*", help="평가할 사진 이름(생략하면 20장 전체)")
    only = parser.parse_args().only
    rows = evaluate(names=only, cases=CASES + EXTRA_CASES if only else CASES)
    for row in rows:
        print(row["group"], row["image"][:-4], "성공" if row["ok"] else "실패", "IoU", row["iou"], "오차", row["error"])
    counts = tally(rows)
    for group in GROUPS + ("all",):
        if group in counts:
            success, total = counts[group]
            print(group, success, "/", total, "=", round(100 * success / total), "%")
    Path("out").mkdir(exist_ok=True)
    with open("out/results.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)