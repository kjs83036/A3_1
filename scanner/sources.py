"""과제 입력 자료(사진·정답 좌표)의 파일 이름과 SHA-256 목록."""
import hashlib
from pathlib import Path

PHOTOS = {
    "dizaj-0318.jpg": "4f6ad3f106f4bc9175e9431d95336c0fb03ac44857b47ce8353f6da91a76733e",
    "dizaj-0698.jpg": "86c2fd0255fbd553886a8154caad1bc4abd033ee7e274a40ae533ad4b9af5d31",
    "dizaj-0445.jpg": "b62d9a669fedf03bcc0f211eae37c1689f8ceacace4939bcac0f366edfc538ff",
    "dizaj-0539.jpg": "6038ceb6de3e324464236e07a97bc9d6fec9f50d1c1728b743f321df728f936a",
    "dizaj-1095.jpg": "ea01b023fb386893a91ba20277d335f342148f4425a72d9ab019f78fb302c0e0",
    "docscanner-D02-S4.jpg": "3adb82641a30a30e00aa051bf82cda5a192c5842287ea54b3313a0e9b217de7c",
    "docscanner-D07-S4.jpg": "560c24d943918e435589d2a3121e6b8f546dc0924725c752da3b6dd85280e710",
    "docscanner-D10-S4.jpg": "282c2f26511e0d45b7363eaebb1e78168b7e3afbf82aa565c6e8538a4698ece2",
    "docscanner-D17-S4.jpg": "7b9ea3da6a3b621e15d8d3b5cccbac1f30ae3d2c998937d22e4543d914cf4ac9",
    "docscanner-D18-S4.jpg": "08a84e7cdeb2ab861e84ed0adcb650ec712710146e115d298337a323fe16b6ce",
    "dizaj-0028.jpg": "28d96bcd9e3abc2301b6918b8d6f19b48a86e91ca24e027b8e46b0e9b025e603",
    "dizaj-0029.jpg": "2463a60e848db86d67c417dc8c84f0cb942f7bc04ad55a1a2f65a8e549611078",
    "dizaj-0120.jpg": "0d803da7e3a14e33849e32c0a34dc6b6e538c3998eb7a520c60feff1f253c152",
    "dizaj-1091.jpg": "61e51e8fbd56d51b7dabd5688c74b806b512c032230c3c534a4a664a5e194f0a",
    "dizaj-0025.jpg": "4d993896e2e1a088b53db35b317ecdb3e1742dda78bf335b7c41558e3719a532",
    "dizaj-0023.jpg": "5c8a11fc7852f0ac4d5be85c34308f70bd1b71e27b3b7635cd65cb2a98e21bfe",
    "dizaj-0599.jpg": "0d282cd75c25363fe8da86083325ff555243370ab8c6c757e547ac68391e9b7a",
    "dizaj-0632.jpg": "542410511f5e48884dca7ebcb29b8efcbab348ed069b37ba38cc599072b6817a",
    "dizaj-0775.jpg": "9684059ec33b454185ca5d1ba9eb5b45023af1d32547d11627236e2e40626adf",
    "dizaj-0843.jpg": "1aa373d330216798b337083e0c706a9040a4863f83e447028f67b4123ad6d451",
    "docscanner-D02-S2.jpg": "94856e0e9f21b75f6f3b07a27125e82da4593cf36685539450b5fa68310bbb10",
}

LABELS = {
    "dizaj-0318.csv": "d3b2bb07afbd3f8a903663d49893002c11bd131c92f152bf37971a8d73679c58",
    "dizaj-0698.csv": "bdf6849659611be644a20fd33172439bc84acbb48143d61370a808cc416184e5",
    "dizaj-0445.csv": "df2de3c2e6bf6a690708d489702112945f3ab7dddcd4668ddcf48d6e87e87383",
    "dizaj-0539.csv": "07de4f03aa57e93bc9f548ee131bbff6ba072793191c5d1fbde1e236fe6e9137",
    "dizaj-1095.csv": "fabbae730817f5d966b4fd48065091a0fc4a3533ab731e9f8a3944bbe530d69c",
    "dizaj-0028.csv": "5dcf6152f0772dbe855af34d7519824ee64b9537a75eba0792c0c44119c07138",
    "dizaj-0029.csv": "eaefc8047b3b872d31c6a089dda1dd4cc7403bb551823c2cc307a0cab5082299",
    "dizaj-0120.csv": "ff36f6a9d9d30c4e6606a6e09514b461295fc8b7290b7ae6c253a16b6a88bca4",
    "dizaj-1091.csv": "454a83d8f8ca9f82e386b1d410cfa288db56e5428db5bbcb6aa39bc5a71902ca",
    "dizaj-0025.csv": "15f7eb93173b6821581cd58ac3ed35849b4a33f0d654fb57e56362a8f7f86a0a",
    "dizaj-0023.csv": "3b10801923c141585e9cdb661466e0d240cf78014a2ca0e34f54d584858c83fd",
    "dizaj-0599.csv": "6601aff6e34d3414db4bc5cf1015e1da83ae5c4d452974a07ab046dc0126b699",
    "dizaj-0632.csv": "9e7e534cea8251f761ce4a6fa30c0d5d2f2da7e3d28ae749a7f00103296fca19",
    "dizaj-0775.csv": "a824de77837af61a76e92967f13f347a8f6fa74588cd143ead9b1feccb86f11f",
    "dizaj-0843.csv": "21c8ac1af6817a194156d55d2c9114201f366baa7547a8dafc044c73e3ee53df",
    "docscanner-test.jsonl": "f89a2aa907456899197f198c0042891f1bdc075590ed996901e28d289cbe83e0",
}

def find_problems(folder, expected):
    """없거나 내용이 원본과 다른 파일 이름을 목록으로 돌려준다."""
    folder = Path(folder)
    problems = []
    for name, digest in expected.items():
        path = folder / name
        if not path.is_file():
            problems.append(name)
        elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            problems.append(name)
    return problems

if __name__ == "__main__":
    problems = find_problems("data/photos", PHOTOS) + find_problems("data/labels", LABELS)
    for name in problems:
        print("확인 필요:", name)
    print("사진", len(PHOTOS), "장과 좌표 파일", len(LABELS), "개를 확인했다. 문제:", len(problems))
    if problems:
        raise SystemExit(1)