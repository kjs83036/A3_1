"""엣지 지도에서 문서로 보이는 볼록 사각형을 고른다."""
import cv2
import numpy as np


def find_document(edges, min_area=0.05):
    """면적이 사진의 min_area 이상인 볼록 사각형 중 가장 큰 것의 네 점(없으면 None)."""
    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    for contour in sorted(contours, key=cv2.contourArea, reverse=True):
        if cv2.contourArea(contour) < min_area * edges.size:
            break
        polygon = cv2.approxPolyDP(contour, 0.02 * cv2.arcLength(contour, True), True)
        if len(polygon) == 4 and cv2.isContourConvex(polygon):
            return polygon.reshape(4, 2)
    return None



def draw_quad(image, quad, color=(0, 0, 255)):
    """사진 복사본에 사각형을 두께 3으로 그린다(quad가 None이면 그리지 않음)."""
    preview = image.copy()
    if quad is not None:
        cv2.polylines(preview, [np.int32(quad)], True, color, 3)
    return preview