"""조건표의 사진 20장을 한 장의 모아보기 이미지로 만든다."""
from pathlib import Path

import cv2
import numpy as np

from scanner.cases import CASES
from scanner.images import load_image, resize_long


def tile(image, label, cell=240):
    """사진을 cell 크기 흰 칸에 넣고 위에 라벨을 쓴다."""
    small, _ = resize_long(image, cell)
    canvas = np.full((cell + 30, cell, 3), 255, np.uint8)
    canvas[30:30 + small.shape[0], :small.shape[1]] = small
    cv2.putText(canvas, label, (4, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
    return canvas


if __name__ == "__main__":
    tiles = [tile(load_image(Path("data/photos") / row[0]), row[1] + " " + row[0][:-4]) for row in CASES]
    rows = [np.hstack(tiles[i:i + 5]) for i in range(0, len(tiles), 5)]
    Path("out").mkdir(exist_ok=True)
    cv2.imwrite("out/sheet.jpg", np.vstack(rows))
    print("저장: out/sheet.jpg", np.vstack(rows).shape)