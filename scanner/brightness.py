"""밝기 분포와 종이 경계의 밝기 차를 잰다."""
import cv2
import numpy as np


def to_gray(image):
    """BGR 사진을 회색조(높이, 너비) 배열로 바꾼다."""
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def histogram(gray):
    """밝기 0~255별 픽셀 수(길이 256 배열)."""
    return cv2.calcHist([gray], [0], None, [256], [0, 256]).ravel()



def brightness_stats(gray):
    """평균 밝기, 10~90 백분위수 폭, 밝기 64 미만 비율."""
    low, high = np.percentile(gray, [10, 90])
    return {
        "mean": float(gray.mean()),
        "spread": float(high - low),
        "dark": float((gray < 64).mean()),
    }


def border_rings(shape, corners, band=15):
    """정답 사각형 테두리의 안쪽 띠와 바깥쪽 띠 마스크(0/255)."""
    inside = np.zeros(shape[:2], np.uint8)
    cv2.fillConvexPoly(inside, cv2.convexHull(np.int32(corners)), 255)
    kernel = np.ones((band, band), np.uint8)
    inner = cv2.subtract(inside, cv2.erode(inside, kernel))
    outer = cv2.subtract(cv2.dilate(inside, kernel), inside)
    return inner, outer


def border_contrast(gray, corners, band=15):
    """테두리 안쪽 띠 평균 밝기 - 바깥쪽 띠 평균 밝기."""
    inner, outer = border_rings(gray.shape, corners, band)
    return float(gray[inner > 0].mean() - gray[outer > 0].mean())