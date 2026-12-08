"""사진 파일을 배열로 읽고 크기를 맞춘다."""
import cv2


def load_image(path):
    """사진을 (높이, 너비, 3) 배열로 읽는다. 읽을 수 없으면 FileNotFoundError."""
    image = cv2.imread(str(path))
    if image is None:
        raise FileNotFoundError(f"사진을 읽을 수 없습니다: {path}")
    return image


def resize_long(image, long_side=800):
    """긴 변이 long_side가 되도록 줄인 사진과 배율을 돌려준다(이미 작으면 그대로)."""
    if long_side <= 0:
        raise ValueError("long_side는 양수여야 합니다.")
    height, width = image.shape[:2]
    scale = long_side / max(height, width)
    if scale >= 1:
        return image.copy(), 1.0
    size = (round(width * scale), round(height * scale))
    return cv2.resize(image, size, interpolation=cv2.INTER_AREA), scale