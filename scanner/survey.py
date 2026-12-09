"""사진의 밝기 분포와 종이 경계 밝기 차를 표와 그래프로 남긴다."""
import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from scanner.brightness import border_contrast, border_rings, brightness_stats, histogram, to_gray
from scanner.cases import PHOTO_DIR, add_photo_argument, photo_inputs
from scanner.images import load_image, resize_long
from scanner.labels import true_corners


def measure(name, *, photos=PHOTO_DIR, with_labels=True):
    """줄인 사진의 회색조와 밝기 통계(정답 좌표 기준 종이 밝기·경계 밝기 차 포함)."""
    small, scale = resize_long(load_image(photos / name))
    gray = to_gray(small)
    stats = brightness_stats(gray)
    stats["contrast"] = stats["paper"] = None
    if with_labels:
        corners = true_corners(name) * scale
        stats["contrast"] = border_contrast(gray, corners)
        inner, _ = border_rings(gray.shape, corners)
        stats["paper"] = float(gray[inner > 0].mean())
    return gray, stats

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="사진의 밝기 분포를 저장한다.")
    add_photo_argument(parser)
    args = parser.parse_args()
    photos, cases, out = photo_inputs(args.photos_v2)
    out.mkdir(parents=True, exist_ok=True)
    height = (len(cases) + 4) // 5
    figure, axes = plt.subplots(height, 5, figsize=(15, 2.5 * height), sharex=True)
    rows = []
    shares = {"test": []} if args.photos_v2 else {"easy": [], "hard": []}
    for index, (ax, (name, group, *_)) in enumerate(zip(axes.ravel(), cases), 1):
        gray, stats = measure(name, photos=photos, with_labels=not args.photos_v2)
        share = histogram(gray) / gray.size
        bucket = group if group in shares else "hard"
        shares[bucket].append(share)
        values = [stats[key] for key in ("mean", "spread", "dark", "paper", "contrast")]
        row = [name, group] + [None if value is None else round(value, 2) for value in values]
        rows.append(row)
        print(row)
        ax.plot(share)
        title = f"{group} {index}" if args.photos_v2 else f"{group} {Path(name).stem} contrast {round(stats['contrast'])}"
        ax.set_title(title, fontsize=8)
    for ax in axes.ravel()[len(cases):]:
        ax.set_visible(False)
    figure.tight_layout()
    figure.savefig(out / "histograms.png")
    with (out / "brightness.csv").open("w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerows([["image", "group", "mean", "spread", "dark", "paper", "contrast"]] + rows)

    plt.figure(figsize=(8, 4))
    for group, values in shares.items():
        plt.plot(np.mean(values, axis=0), label=f"{group} ({len(values)})")
    plt.xlabel("brightness (0-255)")
    plt.ylabel("share of pixels")
    plt.legend()
    comparison = "brightness-profile.png" if args.photos_v2 else "easy-vs-hard.png"
    plt.savefig(out / comparison)
    print("저장", out / "histograms.png", out / comparison, out / "brightness.csv")
