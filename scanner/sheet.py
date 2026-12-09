"""선택한 사진의 모아보기 이미지를 만든다."""
import argparse
from pathlib import Path

import cv2
import numpy as np

from scanner.cases import add_photo_argument, photo_inputs
from scanner.images import load_image, resize_long


def tile(image, label, cell=240):
    """사진을 cell 크기 흰 칸에 넣고 위에 라벨을 쓴다."""
    small, _ = resize_long(image, cell)
    canvas = np.full((cell + 30, cell, 3), 255, np.uint8)
    canvas[30:30 + small.shape[0], :small.shape[1]] = small
    cv2.putText(canvas, label, (4, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
    return canvas


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="사진 모아보기 이미지를 저장한다.")
    add_photo_argument(parser)
    args = parser.parse_args()
    photos, cases, out = photo_inputs(args.photos_v2)
    tiles = []
    for index, (name, group, *_) in enumerate(cases, 1):
        label = f"{group} {index}" if args.photos_v2 else f"{group} {Path(name).stem}"
        tiles.append(tile(load_image(photos / name), label))
    tiles.extend(np.full_like(tiles[0], 255) for _ in range(-len(tiles) % 5))
    rows = [np.hstack(tiles[i:i + 5]) for i in range(0, len(tiles), 5)]
    sheet = np.vstack(rows)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "sheet.jpg"
    cv2.imwrite(str(path), sheet)
    print("저장", path, sheet.shape)
