"""앵커 4장에서 엣지 지도와 찾은 문서 사각형을 나란히 저장한다."""
from pathlib import Path

import cv2
import numpy as np

from scanner.brightness import to_gray
from scanner.document import draw_quad, find_document
from scanner.edge_grid import ANCHORS, edge_tile
from scanner.edges import detect_edges
from scanner.images import load_image, resize_long
from scanner.sheet import tile

if __name__ == "__main__":
    rows = []
    for name in ANCHORS:
        small, _ = resize_long(load_image(Path("data/photos") / name))
        edges = detect_edges(to_gray(small), 7, 50, 150)
        quad = find_document(edges)
        print(name[:-4], "후보 없음" if quad is None else "사각형 " + str(quad.tolist()))
        rows.append(np.hstack([tile(draw_quad(small, quad), name[:-4], 300), edge_tile(edges, "edges")]))
    Path("out").mkdir(exist_ok=True)
    cv2.imwrite("out/find-anchors.jpg", np.vstack(rows))