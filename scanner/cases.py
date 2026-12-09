"""사진별 촬영 조건 기록(과제 4-1). 한 줄이 사진 한 장이다."""

from pathlib import Path
from unicodedata import normalize

PHOTO_DIR = Path(__file__).resolve().parents[1] / "data" / "photos"
PHOTO_EXTENSIONS = {".jpg", ".jpeg", ".png"}
PHOTO_V2_DIR = PHOTO_DIR.with_name("photos_v2")
GROUPS = ("easy", "shadow", "tilt", "clutter")

# (파일 이름, 조건 묶음, 조명, 각도, 배경, 문서 종류, 부가 태그)
CASES = [
    ("dizaj-0318.jpg", "easy", "균일", "정면", "단순(녹색 게시판)", "A4", ""),
    ("dizaj-0698.jpg", "easy", "균일", "정면", "단순(어두운 매트)", "A4", ""),
    ("dizaj-0445.jpg", "easy", "균일", "정면", "단순(나무 책상)", "A4", "문서가 화면 대부분"),
    ("dizaj-0539.jpg", "easy", "균일", "정면", "단순(흰 천)", "명함", ""),
    ("dizaj-1095.jpg", "easy", "균일", "정면", "단순(밝은 벽)", "A4", "종이와 벽 밝기 비슷"),
    ("docscanner-D02-S4.jpg", "shadow", "그림자", "약간 비스듬", "단순(나무)", "손글씨", ""),
    ("docscanner-D07-S4.jpg", "shadow", "강한 그림자", "약간 비스듬", "단순(천)", "손글씨", "손 가림"),
    ("docscanner-D10-S4.jpg", "shadow", "그림자 띠", "약간 비스듬", "단순(천)", "손글씨", ""),
    ("docscanner-D17-S4.jpg", "shadow", "그림자", "비스듬", "단순(책상)", "영수증", "어두움"),
    ("docscanner-D18-S4.jpg", "shadow", "대각선 그림자", "비스듬", "단순(책상)", "영수증", "어두움"),
    ("dizaj-0028.jpg", "tilt", "그림자 줄무늬", "추정 59.1도", "보통(책장)", "A4", ""),
    ("dizaj-0029.jpg", "tilt", "그림자 줄무늬", "추정 62.2도", "보통(책장)", "A4", ""),
    ("dizaj-0120.jpg", "tilt", "어두움", "추정 59.3도", "보통(책장)", "A4", "어두움"),
    ("dizaj-1091.jpg", "tilt", "균일", "추정 46.5도", "보통(진열대)", "A4", "유리 반사"),
    ("dizaj-0025.jpg", "tilt", "균일", "추정 47.9도", "복잡(카펫)", "A4", "아래 종이 겹침"),
    ("dizaj-0023.jpg", "clutter", "균일", "추정 46.9도", "복잡(카펫)", "A4", ""),
    ("dizaj-0599.jpg", "clutter", "균일", "정면", "복잡(꽃무늬 카펫)", "책 표지", ""),
    ("dizaj-0632.jpg", "clutter", "균일", "정면", "복잡(식탁보)", "전단", ""),
    ("dizaj-0775.jpg", "clutter", "균일", "회전", "복잡(꽃·유리)", "인쇄물", "유리 반사"),
    ("dizaj-0843.jpg", "clutter", "균일", "회전", "복잡(꽃무늬 천)", "어두운 인쇄물", ""),
]

# 집계에 넣지 않는 보조 사례: 다른 악조건 없이 기울기만 있는 사진
EXTRA_CASES = [
    ("docscanner-D02-S2.jpg", "tilt", "균일", "추정 47.5도", "단순(나무 무늬)", "손글씨", "보조 사례"),
]


def list_cases(folder=PHOTO_V2_DIR):
    """지원하는 이미지 파일을 이름순으로 읽어 기존 조건표 형식으로 반환한다."""
    photos = sorted(Path(folder).iterdir(), key=lambda path: normalize("NFC", path.name))
    return [
        (path.name, "test", "", "", "", "", "")
        for path in photos
        if path.is_file() and path.suffix.lower() in PHOTO_EXTENSIONS
    ]



def add_photo_argument(parser):
    """공통 사진 세트 선택 옵션을 등록한다."""
    parser.add_argument("--photos-v2", action="store_true", help="data/photos_v2의 추가 사진을 처리")


def photo_inputs(photos_v2, include_extra=False):
    """선택한 사진 폴더, 케이스 목록과 결과 폴더를 반환한다."""
    if photos_v2:
        cases = list_cases() if PHOTO_V2_DIR.is_dir() else []
        if not cases:
            raise SystemExit("data/photos_v2에 사진이 없습니다. README.md의 추가 테스트 사진 링크를 확인하세요.")
        return PHOTO_V2_DIR, cases, Path("out/photos_v2")
    return PHOTO_DIR, CASES + EXTRA_CASES if include_extra else CASES, Path("out")
