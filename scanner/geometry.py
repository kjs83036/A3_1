"""네 꼭짓점 정렬과 원근 변환으로 기울어진 문서를 펴는 기하 계산."""
import cv2
import numpy as np



def order_corners(points):
    """네 점을 좌상·우상·우하·좌하 순서의 float32 (4, 2) 배열로 바꾼다."""
    corners = np.asarray(points, dtype=np.float32).reshape(4, 2)
    if len(np.unique(corners, axis=0)) != 4:
        raise ValueError("서로 다른 네 점이 필요합니다.")
    center = corners.mean(axis=0)
    angles = np.arctan2(corners[:, 1] - center[1], corners[:, 0] - center[0])
    clockwise = corners[np.argsort(angles)]
    mid_y = (clockwise[:, 1] + np.roll(clockwise[:, 1], -1)) / 2
    return np.roll(clockwise, -int(np.argmin(mid_y)), axis=0)


def target_size(corners):
    """좌상·우상·우하·좌하 순서의 네 점에서 결과 사진의 (너비, 높이)."""
    top_left, top_right, bottom_right, bottom_left = corners
    width = max(np.linalg.norm(top_right - top_left), np.linalg.norm(bottom_right - bottom_left))
    height = max(np.linalg.norm(bottom_left - top_left), np.linalg.norm(bottom_right - top_right))
    if width < 2 or height < 2:
        raise ValueError("문서가 너무 작아 펼 수 없습니다.")
    return round(width), round(height)



def flatten(image, corners):
    """네 꼭짓점 안의 문서를 정면에서 본 직사각형으로 편 사진과 변환 행렬."""
    ordered = order_corners(corners)
    width, height = target_size(ordered)
    destination = np.array([[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]], np.float32)
    matrix = cv2.getPerspectiveTransform(ordered, destination)
    return cv2.warpPerspective(image, matrix, (width, height)), matrix


def map_point(matrix, point):
    """동차 좌표 [x, y, 1]에 행렬을 곱하고 w로 나눠 옮겨진 점 (x', y')를 구한다."""
    u, v, w = matrix @ np.array([point[0], point[1], 1.0])
    return u / w, v / w