"""트랙바로 블러와 Canny 임계값을 바꾸며 엣지를 실시간으로 본다(내 컴퓨터의 Python에서 실행)."""
import sys

import cv2
import numpy as np

from scanner.brightness import to_gray
from scanner.edges import detect_edges
from scanner.images import load_image, resize_long

WINDOW = "Edges (q: quit)"


def ignore(value):
    """트랙바가 움직일 때 할 일이 없음을 나타낸다."""


def read_settings():
    """트랙바 위치를 (블러, low, high)로 읽는다. 블러는 홀수, high는 low보다 크게 맞춘다."""
    blur = cv2.getTrackbarPos("Blur", WINDOW) * 2 + 1
    low = cv2.getTrackbarPos("Low", WINDOW)
    high = max(cv2.getTrackbarPos("High", WINDOW), low + 1)
    return blur, low, high


if __name__ == "__main__":
    gray = to_gray(resize_long(load_image(sys.argv[1]))[0])
    cv2.namedWindow(WINDOW)
    cv2.createTrackbar("Blur", WINDOW, 3, 15, ignore)
    cv2.createTrackbar("Low", WINDOW, 50, 255, ignore)
    cv2.createTrackbar("High", WINDOW, 150, 255, ignore)
    while True:
        blur, low, high = read_settings()
        cv2.imshow(WINDOW, np.hstack([gray, detect_edges(gray, blur, low, high)]))
        if cv2.waitKey(30) & 0xFF == ord("q"):
            break
    cv2.destroyAllWindows()