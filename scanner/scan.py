"""사진 한 장을 원본·전처리·엣지·윤곽·스캔 결과 다섯 단계로 처리한다."""
import cv2

from scanner.brightness import to_gray
from scanner.document import draw_quad, find_document
from scanner.edges import close_gaps, detect_edges
from scanner.filters import smooth
from scanner.geometry import flatten
from scanner.images import resize_long

WORK_SIZE = 800
DEFAULT = (7, 50, 150, 5)  # (블러, Canny low, Canny high, 닫기)


def binarize(gray, block=31, offset=10):
    """주변 block×block 가중 평균 - offset을 기준으로 흑백(0/255)으로 바꾼다."""
    return cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, block, offset)



def scan(image, settings=DEFAULT):
    """사진 한 장의 처리 단계를 사전으로 돌려준다. 문서를 못 찾으면 flat·result는 None."""
    blur, low, high, close = settings
    small, scale = resize_long(image, WORK_SIZE)
    gray = to_gray(small)
    edges = close_gaps(detect_edges(gray, blur, low, high), close)
    quad = find_document(edges)
    stages = {"original": small, "preprocessed": smooth(gray, blur), "edges": edges, "scale": scale}
    stages.update({"contours": draw_quad(small, quad), "corners": quad, "flat": None, "result": None})
    if quad is not None:
        stages["flat"], _ = flatten(gray, quad)
        stages["result"] = binarize(stages["flat"])
    return stages