"""블러와 Canny로 종이 테두리 후보 선(엣지)을 찾는다."""
import cv2
import numpy as np

from scanner.filters import smooth

def threshold_labels(strength, low, high):
    """기울기 배열을 0(버림)·1(약한 후보)·2(확실한 엣지)로 나눈다. 임계값은 0 <= low < high."""
    if low < 0 or low >= high:
        raise ValueError("Canny 임계값은 0 <= low < high 여야 합니다.")
    labels = np.zeros(strength.shape, np.uint8)
    labels[strength >= low] = 1
    labels[strength >= high] = 2
    return labels

def detect_edges(gray, blur, low, high):
    """블러 후 Canny로 0/255 엣지 지도를 만든다. 임계값은 0 <= low < high."""
    if low < 0 or low >= high:
        raise ValueError("Canny 임계값은 0 <= low < high 여야 합니다.")
    smoothed = smooth(gray, blur)
    edges = cv2.Canny(smoothed, low, high)
    return edges



def close_gaps(edges, size):
    """크기 size 정사각 커널로 닫기(팽창 후 침식)를 해 작은 틈을 메운다. 0이면 복사본."""
    if size < 0:
        raise ValueError("닫기 크기는 0 이상이어야 합니다.")
    if size == 0:
        return edges.copy()
    kernel = np.ones((size, size), np.uint8)
    grown = cv2.dilate(edges, kernel)
    return cv2.erode(grown, kernel)