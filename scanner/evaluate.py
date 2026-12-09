"""정답 좌표로 문서 검출 성공을 판정하고 조건별로 집계한다."""
import argparse
import csv
from pathlib import Path
from unicodedata import normalize

import cv2
import numpy as np

from scanner.cases import CASES, GROUPS, PHOTO_DIR, add_photo_argument, photo_inputs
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



def evaluate(settings=DEFAULT, names=None, review="out/review", cases=CASES, *,
             photos=PHOTO_DIR, with_labels=True):
    """조건표(cases)의 사진(names가 있으면 그 사진만)을 처리·판정한 행 리스트."""
    rows = []
    selected = {normalize("NFC", name) for name in names} if names else set()
    for name, group, *_ in cases:
        if selected and normalize("NFC", name) not in selected:
            continue
        stages = scan(load_image(photos / name), settings)
        truth = None
        ok = iou = error = None
        if with_labels:
            truth = true_corners(name) * stages["scale"]
            ok, iou, error = judge(stages["corners"], truth, stages["original"].shape)
        rows.append({"image": name, "group": group, "found": stages["corners"] is not None,
                     "ok": ok, "iou": None if iou is None else round(iou, 3),
                     "error": None if error is None else round(error, 3)})
        if review:
            Path(review).mkdir(parents=True, exist_ok=True)
            marked = draw_quad(draw_quad(stages["original"], truth, (0, 200, 0)), stages["corners"])
            cv2.imwrite(str(Path(review) / (Path(name).stem + ".jpg")), marked)
    return rows


def tally(rows, metric="ok"):
    """묶음별과 전체(all)의 [성공 수, 사진 수]."""
    counts = {}
    for row in rows:
        value = row[metric]
        if value is None:
            continue
        for key in (row["group"], "all"):
            counts.setdefault(key, [0, 0])
            counts[key][0] += value
            counts[key][1] += 1
    return counts



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="기본 설정으로 사진을 처리하고 정답 좌표로 판정한다.")
    add_photo_argument(parser)
    parser.add_argument("--only", nargs="*", help="처리할 사진 이름(생략하면 전체)")
    args = parser.parse_args()
    photos, cases, out = photo_inputs(args.photos_v2, include_extra=bool(args.only))
    rows = evaluate(names=args.only, cases=cases, photos=photos, with_labels=not args.photos_v2,
                    review=out / "review")
    if not rows:
        parser.error("선택한 사진이 없습니다.")
    for row in rows:
        name = Path(row["image"]).stem
        if args.photos_v2:
            print(row["group"], name, "검출" if row["found"] else "미검출")
        else:
            print(row["group"], name, "성공" if row["ok"] else "실패", "IoU", row["iou"], "오차", row["error"])
    if args.photos_v2:
        found, total = tally(rows, "found")["all"]
        print("전체 검출", found, "/", total)
    else:
        counts = tally(rows)
        for group in GROUPS + ("all",):
            if group in counts:
                success, total = counts[group]
                print(group, success, "/", total, "=", round(100 * success / total), "%")
    out.mkdir(parents=True, exist_ok=True)
    with (out / "results.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
