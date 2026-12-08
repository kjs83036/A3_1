"""블러 크기에 따라 배경과 종이 테두리의 밝기 기울기가 어떻게 변하는지 잰다."""
from pathlib import Path

import cv2
import numpy as np

from scanner.brightness import to_gray
from scanner.filters import convolve_at, gradient, smooth
from scanner.images import load_image, resize_long
from scanner.labels import true_corners

SIZES = (1, 3, 7, 15)


def prepare(name):
    """줄인 회색조 사진과 같은 배율로 맞춘 정답 좌표."""
    small, scale = resize_long(load_image(Path("data/photos") / name))
    return to_gray(small), true_corners(name) * scale


def border_masks(shape, corners):
    """정답 테두리 선(두께 3)과 종이에서 10~30픽셀 떨어진 배경 띠."""
    hull = cv2.convexHull(np.int32(corners))
    inside = np.zeros(shape[:2], np.uint8)
    cv2.fillConvexPoly(inside, hull, 255)
    line = np.zeros(shape[:2], np.uint8)
    cv2.polylines(line, [hull], True, 255, 3)
    near = cv2.dilate(inside, np.ones((21, 21), np.uint8))
    far = cv2.subtract(cv2.dilate(inside, np.ones((61, 61), np.uint8)), near)
    return line, far

if __name__ == "__main__":
    gray, corners = prepare("dizaj-0023.jpg")
    kernel = cv2.getGaussianKernel(7, 0) @ cv2.getGaussianKernel(7, 0).T
    print("직접 계산", round(convolve_at(gray, kernel, 300, 200), 2), "OpenCV", smooth(gray, 7)[300, 200])
    for name in ("dizaj-0318.jpg", "docscanner-D10-S4.jpg", "dizaj-0023.jpg", "dizaj-0599.jpg"):
        gray, corners = prepare(name)
        line, far = border_masks(gray.shape, corners)
        for size in SIZES:
            strength = gradient(smooth(gray, size))
            edge, back = strength[line > 0].mean(), strength[far > 0].mean()
            print(name[:-4], "블러", size, "테두리", round(float(edge)), "배경", round(float(back)), "비율", round(float(edge / back), 1))
    gray, _ = prepare("dizaj-0023.jpg")
    crops = [cv2.resize(smooth(gray, size)[300:500, 100:300], (300, 300)) for size in SIZES]
    Path("out").mkdir(exist_ok=True)
    cv2.imwrite("out/blur-0023.png", np.hstack(crops))