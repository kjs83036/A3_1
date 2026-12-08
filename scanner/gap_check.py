"""닫기 크기에 따라 0318의 모서리 틈과 20장의 문서 후보 수가 어떻게 바뀌는지 본다."""
from pathlib import Path

import cv2
import numpy as np

from scanner.brightness import to_gray
from scanner.cases import CASES
from scanner.document import find_document
from scanner.edges import close_gaps, detect_edges
from scanner.images import load_image, resize_long


def edges_of(name):
    """줄인 사진에 블러 7, Canny 50/150을 적용한 엣지 지도."""
    small, _ = resize_long(load_image(Path("data/photos") / name))
    return detect_edges(to_gray(small), 7, 50, 150)


def count_found(cases, size):
    """조건표 모양 목록(cases)에서 닫기 크기 size로 후보가 나온 사진 수."""
    found = [case for case in cases if find_document(close_gaps(edges_of(case[0]), size)) is not None]
    return len(found)


if __name__ == "__main__":
    corner = edges_of("dizaj-0318.jpg")[50:95, 590:635]
    views = [cv2.resize(view, None, fx=6, fy=6, interpolation=cv2.INTER_NEAREST) for view in (corner, close_gaps(corner, 5))]
    Path("out").mkdir(exist_ok=True)
    cv2.imwrite("out/gap-0318.png", np.hstack([views[0], np.full((270, 6), 128, np.uint8), views[1]]))
    for size in (0, 3, 5):
        counts, found = {}, []
        for row in CASES:
            if find_document(close_gaps(edges_of(row[0]), size)) is not None:
                counts[row[1]] = counts.get(row[1], 0) + 1
                found.append(row[0][:-4])
        print("닫기", size, "후보", len(found), "장", counts)
        print("   ", " ".join(found))