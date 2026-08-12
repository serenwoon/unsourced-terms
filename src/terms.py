"""순한글 잔재는 형태로 구분이 안 돼서 목록으로 받는다.

목록에 적혀 있어도 근거 문서에 있으면 잔재가 아니다. 손으로 만든 목록에도
구멍이 있다 — 「SDS 0건」이라 적혀 있었는데 근거 문서에 실재한 사례가 있다.
"""
import pathlib


def load(path):
    out = []
    for raw in pathlib.Path(path).read_text(encoding="utf-8").split("\n"):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        out.append(line)
    return out


def find(line, words, idx):
    return [w for w in words if w in line and not idx.has(w)]
