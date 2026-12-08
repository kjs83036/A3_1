"""앵커 사진 4장에 Canny 임계값 세 쌍을 적용해 엣지 지도를 비교한다."""
from pathlib import Path

import cv2
import numpy as np

from scanner.blur_check import prepare
from scanner.brightness import to_gray
from scanner.edges import detect_edges
from scanner.images import load_image
from scanner.sheet import tile

ANCHORS = ("dizaj-0318.jpg", "docscanner-D10-S4.jpg", "dizaj-0029.jpg", "dizaj-0023.jpg")
PAIRS = ((50, 150), (30, 100), (100, 200))


def edge_tile(edges, label):
    """엣지 지도를 3채널로 바꿔 라벨이 붙은 300픽셀 칸으로 만든다."""
    return tile(cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR), label, 300)


if __name__ == "__main__":
    rows = []
    for name in ANCHORS:
        gray, _ = prepare(name)
        tiles = []
        for low, high in PAIRS:
            edges = detect_edges(gray, 7, low, high)
            print(name[:-4], "Canny", low, high, "엣지 비율", round(float((edges > 0).mean()), 3))
            tiles.append(edge_tile(edges, name[:-4] + " " + str(low) + "/" + str(high)))
        rows.append(np.hstack(tiles))
    Path("out").mkdir(exist_ok=True)
    cv2.imwrite("out/edges-grid.jpg", np.vstack(rows))
    small, _ = prepare("dizaj-0318.jpg")
    full = detect_edges(to_gray(load_image("data/photos/dizaj-0318.jpg")), 7, 50, 150)
    thick = cv2.dilate(full, np.ones((9, 9), np.uint8))
    pair = [edge_tile(detect_edges(small, 7, 50, 150), "800px"), edge_tile(thick, "original 4128px")]
    cv2.imwrite("out/edges-0318-full.jpg", np.hstack(pair))
    print("원본 크기 0318 엣지 비율", round(float((full > 0).mean()), 4))