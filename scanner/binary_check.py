"""D10의 전역·적응형 이진화를 비교하고, 0318 스캔본을 저장한 뒤 다시 읽는다."""
from pathlib import Path

import cv2
import numpy as np

from scanner.images import load_image
from scanner.scan import binarize, scan

if __name__ == "__main__":
    Path("out").mkdir(exist_ok=True)
    flat = scan(load_image("data/photos/docscanner-D10-S4.jpg"))["flat"]
    _, global_result = cv2.threshold(flat, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    adaptive = binarize(flat)
    for label, result in (("전역(Otsu)", global_result), ("적응형", adaptive)):
        print(label, "검정 비율", round(float((result == 0).mean()), 3))
    cv2.imwrite("out/binary-D10.png", np.hstack([flat, global_result, adaptive]))
    cv2.imwrite("out/scan-0318.png", scan(load_image("data/photos/dizaj-0318.jpg"))["result"])
    print("다시 읽은 스캔본", cv2.imread("out/scan-0318.png", cv2.IMREAD_GRAYSCALE).shape)