"""데이터셋이 제공한 정답 꼭짓점 좌표(원본 크기 기준)를 읽는다."""
import json
from pathlib import Path

import numpy as np


def true_corners(name, folder="data/labels"):
    """사진 이름의 정답 네 꼭짓점을 (4, 2) 배열로 돌려준다. 순서는 파일에 적힌 대로다."""
    folder = Path(folder)
    if name.startswith("dizaj-"):
        values = (folder / (name[:-4] + ".csv")).read_text().split(",")[:8]
        return np.array(values, dtype=float).reshape(4, 2)
    doc, level = name[len("docscanner-"):-4].split("-")
    for line in (folder / "docscanner-test.jsonl").read_text().splitlines():
        item = json.loads(line)
        if item["doc"] == doc and item["level"] == level:
            return np.array(item["corners"], dtype=float)
    raise KeyError(f"정답 좌표가 없습니다: {name}")