"""원본과 줄인 사진의 블러 처리 시간을 비교한다."""
import sys
import time

import cv2

from scanner.images import load_image, resize_long


def blur_ms(image, repeat=20):
    """7×7 가우시안 블러 한 번에 걸리는 평균 시간(밀리초)."""
    start = time.perf_counter()
    for _ in range(repeat):
        cv2.GaussianBlur(image, (7, 7), 0)
    return (time.perf_counter() - start) / repeat * 1000


if __name__ == "__main__":
    image = load_image(sys.argv[1])
    small, scale = resize_long(image, 800)
    print("원본", image.shape, "블러", round(blur_ms(image), 2), "ms")
    print("축소", small.shape, "배율", round(scale, 3), "블러", round(blur_ms(small), 2), "ms")