"""닫기 크기를 고를 때 쓴 개발용 사진 70장(평가용 20장과 겹치지 않음)을 받는다."""
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen

DATASET = "https://data.mendeley.com/public-api/datasets/x3nm4cxr83"
HEADERS = {"User-Agent": "doc-scanner-tutorial"}  # 이름 없는 요청은 서버가 거절한다
DEV = """
0003 0030 0031 0085 0087 0111 0145 0147 0149 0158 0159 0160 0169 0176 0177
0196 0198 0204 0212 0238 0292 0294 0302 0304 0309 0329 0331 0337 0338 0341
0363 0370 0377 0385 0394 0408 0417 0438 0561 0576 0594 0628 0647 0661 0675
0683 0728 0746 0768 0780 0834 0837 0850 0859 0867 0882 0930 0965 0973 0975
0981 0982 0995 1020 1029 1040 1055 1078 1102 1106
""".split()
DEV_CASES = [(f"dizaj-{number}.jpg", "dev") for number in DEV]


def fetch(url):
    """주소의 내용을 바이트로 받는다."""
    with urlopen(Request(url, headers=HEADERS)) as response:
        return response.read()



def download_dev(photos="data/photos", labels="data/labels"):
    """데이터셋 v3 목록에서 70장의 사진과 정답 좌표를 받고, 목록의 해시와 같은지 확인한다."""
    meta = json.loads(fetch(DATASET))
    if meta["version"] != 3:
        raise SystemExit(f"데이터셋 버전이 3이 아닙니다: {meta['version']}")
    files = {item["filename"]: item["content_details"] for item in meta["files"]}
    for number in DEV:
        for ext, folder in (("jpg", photos), ("csv", labels)):
            path = Path(folder) / f"dizaj-{number}.{ext}"
            info = files[f"({int(number)}).{ext}"]
            if not path.is_file():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(fetch(info["download_url"]))
            if hashlib.sha256(path.read_bytes()).hexdigest() != info["sha256_hash"]:
                raise SystemExit(f"원본과 내용이 다릅니다. 지우고 다시 실행하세요: {path}")
        print(number, end=" ", flush=True)
    print(f"\n{len(DEV)}장 완료")


if __name__ == "__main__":
    download_dev()