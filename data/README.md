# 데이터 출처와 라이선스

`photos/`의 기존 사진과 `labels/`의 정답 좌표는 원 저작자의 라이선스를 따른다. 내용은 원본과 같고 파일 이름만 바꿨다. 원본 주소는 [다운로드 명령](../docs/download-commands.txt)에 있다.

| 파일 | 출처 | 라이선스 |
|---|---|---|
| `photos/dizaj-*.jpg`, `labels/dizaj-*.csv` | Shima Dizaj (2020), *A New Image Dataset for Document Corner Localization*, Mendeley Data v3, DOI [10.17632/x3nm4cxr83.3](https://doi.org/10.17632/x3nm4cxr83.3) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `photos/docscanner-*.jpg`, `labels/docscanner-test.jsonl` | Prj2-DocScanner, *DocScanner*, Hugging Face 커밋 `7144ca1` | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) |

- `docscanner-*` 파일은 상업적으로 사용할 수 없다.
- 원본 사진에 들어 있던 EXIF 메타데이터는 해시 확인을 위해 그대로 두었다.
- 개발용 Dizaj 사진 70장은 저장소에 넣지 않았다. 필요하면 `python -m scanner.dev_photos`로 받는다.

추가 테스트 사진을 다운로드한 뒤 압축을 풀고 이미지 파일을 `photos_v2/`에 넣는다. 저장소 루트에서 `python -m scanner.evaluate --photos-v2`를 실행한다. [추가 테스트 사진 다운로드](https://download.codyssey.kr/cv19_test_images.zip)
