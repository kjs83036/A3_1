"""이미지 경로를 받아 다섯 처리 단계를 창으로 보이고 트랙바로 설정을 바꾼다(내 컴퓨터에서 실행)."""
import sys
from pathlib import Path

import cv2
import numpy as np

from scanner.cli import STAGE_NAMES, save_stages
from scanner.explore import ignore
from scanner.images import load_image
from scanner.scan import DEFAULT, scan

PANEL = "Trackbars (s: save, q: quit)"


def read_panel():
    """트랙바에서 (블러, low, high, 닫기)를 읽는다. 닫기는 기본값으로 고정한다."""
    blur = cv2.getTrackbarPos("Blur", PANEL) * 2 + 1
    low = cv2.getTrackbarPos("Canny Low", PANEL)
    high = max(cv2.getTrackbarPos("Canny High", PANEL), low + 1)
    return blur, low, high, DEFAULT[3]


def show(stages):
    """다섯 단계를 '번호 단계' 이름의 창에 하나씩 보인다."""
    for number, name in enumerate(STAGE_NAMES, start=1):
        view = stages[name]
        if view is None:
            view = np.zeros((120, 400), np.uint8)
            cv2.putText(view, "no document", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, 255, 2)
        cv2.imshow(str(number) + " " + name, view)

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else input("사진 경로: ")
    image = load_image(path)
    cv2.namedWindow(PANEL)
    cv2.createTrackbar("Blur", PANEL, DEFAULT[0] // 2, 15, ignore)
    cv2.createTrackbar("Canny Low", PANEL, DEFAULT[1], 255, ignore)
    cv2.createTrackbar("Canny High", PANEL, DEFAULT[2], 255, ignore)
    while True:
        stages = scan(image, read_panel())
        show(stages)
        key = cv2.waitKey(50) & 0xFF
        if key == ord("s"):
            print("저장:", [str(saved) for saved in save_stages(stages, "out/app", Path(path).stem)])
        if key == ord("q"):
            break
    cv2.destroyAllWindows()