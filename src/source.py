"""근거 문서를 하나의 소문자 색인으로 만든다."""
import pathlib


class Index:
    def __init__(self, text):
        self._t = text.lower()

    def has(self, term):
        return term.lower() in self._t

    def count(self, term):
        return self._t.count(term.lower())


def load(paths):
    """`.md` 와 `.hwpx` 를 이어붙여 색인 하나를 만든다."""
    from src import hwpx
    buf = []
    for p in paths:
        path = pathlib.Path(p)
        if path.suffix.lower() == ".hwpx":
            buf.append(hwpx.text(str(path)))
        else:
            buf.append(path.read_text(encoding="utf-8", errors="replace"))
    return Index("\n".join(buf))
