"""앵커 사진과 명함 사진을 기본 설정으로 찾아 편다."""
from pathlib import Path

import cv2
import numpy as np

from scanner.brightness import to_gray
from scanner.document import find_document
from scanner.edges import close_gaps, detect_edges
from scanner.geometry import flatten, map_point, order_corners
from scanner.images import load_image, resize_long
from scanner.sheet import tile

NAMES = ("dizaj-0318.jpg", "docscanner-D10-S4.jpg", "dizaj-0029.jpg", "dizaj-0023.jpg", "dizaj-0539.jpg", "docscanner-D02-S2.jpg")

if __name__ == "__main__":
    tiles = []
    for name in NAMES:
        small, _ = resize_long(load_image(Path("data/photos") / name))
        quad = find_document(close_gaps(detect_edges(to_gray(small), 7, 50, 150), 5))
        if quad is None:
            print(name[:-4], "사각형 없음")
            continue
        flat, matrix = flatten(small, quad)
        ordered = order_corners(quad)
        corners = [[round(value) for value in map_point(matrix, point)] for point in (ordered[0], ordered[2])]
        print(name[:-4], "크기", flat.shape[1], "x", flat.shape[0], "비율", round(flat.shape[1] / flat.shape[0], 2), "좌상·우하 →", corners)
        tiles.append(tile(flat, name[:-4], 300))
    Path("out").mkdir(exist_ok=True)
    cv2.imwrite("out/flat-anchors.jpg", np.hstack(tiles))