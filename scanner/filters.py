"""컨볼루션을 한 픽셀에서 직접 계산하고, 가우시안 블러로 사진 전체에 적용한다."""
import cv2
import numpy as np



def convolve_at(gray, kernel, y, x):
    """(y, x)를 가운데 둔 이웃과 커널의 내적(곱해서 모두 더한 값)."""
    half = kernel.shape[0] // 2
    if y < half or x < half or y + half >= gray.shape[0] or x + half >= gray.shape[1]:
        raise ValueError("커널이 사진 밖으로 나갑니다.")
    patch = gray[y - half:y + half + 1, x - half:x + half + 1].astype(float)
    return float((patch * kernel).sum())



def smooth(gray, size):
    """크기 size×size 가우시안 블러. size는 1 이상의 홀수이고 1이면 원본 복사본."""
    if size < 1 or size % 2 == 0:
        raise ValueError("블러 크기는 1 이상의 홀수여야 합니다.")
    if size == 1:
        return gray.copy()
    return cv2.GaussianBlur(gray, (size, size), 0)

def gradient(gray):
    """이웃 픽셀 사이 밝기 변화의 크기(Sobel 가로·세로 기울기를 합친 길이)."""
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1)
    return cv2.magnitude(gx, gy)