"""20장의 밝기 분포와 종이 경계 밝기 차를 표와 그래프로 남긴다."""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from scanner.brightness import border_contrast, border_rings, brightness_stats, histogram, to_gray
from scanner.cases import CASES
from scanner.images import load_image, resize_long
from scanner.labels import true_corners


def measure(name):
    """줄인 사진의 회색조와 밝기 통계(정답 좌표 기준 종이 밝기·경계 밝기 차 포함)."""
    small, scale = resize_long(load_image(Path("data/photos") / name))
    gray = to_gray(small)
    corners = true_corners(name) * scale
    stats = brightness_stats(gray)
    stats["contrast"] = border_contrast(gray, corners)
    inner, _ = border_rings(gray.shape, corners)
    stats["paper"] = float(gray[inner > 0].mean())
    return gray, stats

if __name__ == "__main__":
    Path("out").mkdir(exist_ok=True)
    figure, axes = plt.subplots(4, 5, figsize=(15, 10), sharex=True)
    rows = []
    shares = {"easy": [], "hard": []}
    for ax, case in zip(axes.ravel(), CASES):
        gray, stats = measure(case[0])
        share = histogram(gray) / gray.size
        shares["easy" if case[1] == "easy" else "hard"].append(share)
        row = [case[0], case[1]] + [round(stats[key], 2) for key in ("mean", "spread", "dark", "paper", "contrast")]
        rows.append(row)
        print(row)
        ax.plot(share)
        ax.set_title(case[1] + " " + case[0][:-4] + " contrast " + str(round(stats["contrast"])), fontsize=8)
    figure.tight_layout()
    figure.savefig("out/histograms.png")
    with open("out/brightness.csv", "w", newline="") as file:
        csv.writer(file).writerows([["image", "group", "mean", "spread", "dark", "paper", "contrast"]] + rows)

    plt.figure(figsize=(8, 4))
    for key in ("easy", "hard"):
        plt.plot(np.mean(shares[key], axis=0), label=key + " (" + str(len(shares[key])) + ")")
    plt.xlabel("brightness (0-255)")
    plt.ylabel("share of pixels")
    plt.legend()
    plt.savefig("out/easy-vs-hard.png")
    print("저장: out/histograms.png, out/easy-vs-hard.png, out/brightness.csv")