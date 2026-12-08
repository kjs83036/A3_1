# 데이터 출처와 라이선스

이 폴더의 사진과 정답 좌표는 이 저장소의 다른 파일과 별개로 원 저작자의 라이선스를 따른다. 내용은 원본과 같고 파일 이름만 바꿨다. 원본 주소는 [다운로드 명령](../docs/download-commands.txt)에 있다.

| 파일 | 출처 | 라이선스 |
|---|---|---|
| `photos/dizaj-*.jpg`, `labels/dizaj-*.csv` | Shima Dizaj (2020), *A New Image Dataset for Document Corner Localization*, Mendeley Data v3, DOI [10.17632/x3nm4cxr83.3](https://doi.org/10.17632/x3nm4cxr83.3) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `photos/docscanner-*.jpg`, `labels/docscanner-test.jsonl` | Prj2-DocScanner, *DocScanner*, Hugging Face 커밋 `7144ca1` | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) |

- `docscanner-*` 파일은 상업적으로 사용할 수 없다.
- 원본 사진에 들어 있던 EXIF 메타데이터는 해시 확인을 위해 그대로 두었다.
- 개발용 Dizaj 사진 70장은 저장소에 넣지 않았다. 필요하면 `python -m scanner.dev_photos`로 받는다.
