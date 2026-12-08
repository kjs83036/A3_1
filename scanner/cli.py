"""문서 사진을 처리해 다섯 단계 사진을 파일로 저장한다(화면 없는 환경용)."""
import argparse
from pathlib import Path

import cv2

from scanner.images import load_image
from scanner.scan import DEFAULT, scan

STAGE_NAMES = ("original", "preprocessed", "edges", "contours", "result")



def save_stages(stages, folder, stem):
    """다섯 단계 사진을 folder/stem-단계.png로 저장하고 저장한 경로 리스트를 돌려준다."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    saved = []
    for name in STAGE_NAMES:
        if stages[name] is not None:
            path = folder / (stem + "-" + name + ".png")
            cv2.imwrite(str(path), stages[name])
            saved.append(path)
    return saved



def parse_args(argv=None):
    """사진 경로와 설정(블러, Canny low·high, 닫기, 저장 폴더)을 읽는다."""
    parser = argparse.ArgumentParser(description="문서 사진을 찾아 펴고 다섯 단계 사진을 저장한다.")
    parser.add_argument("image", help="사진 경로")
    parser.add_argument("--blur", type=int, default=DEFAULT[0], help="블러 크기(홀수)")
    parser.add_argument("--low", type=int, default=DEFAULT[1], help="Canny low")
    parser.add_argument("--high", type=int, default=DEFAULT[2], help="Canny high")
    parser.add_argument("--close", type=int, default=DEFAULT[3], help="닫기 크기")
    parser.add_argument("--out", default="out/app", help="저장 폴더")
    return parser.parse_args(argv)


if __name__ == "__main__":
    args = parse_args()
    stages = scan(load_image(args.image), (args.blur, args.low, args.high, args.close))
    saved = save_stages(stages, args.out, Path(args.image).stem)
    print("DOCUMENT_OK" if stages["corners"] is not None else "NO_DOCUMENT", "/ 저장", len(saved), "개 →", args.out)