"""후보를 걸러 발화할 것만 남긴다."""
import re

from src import candidates, terms, zones

# 사업마다 바뀌지 않는 문서 작업 어휘다. 한 번 적으면 끝난다.
META = {"rfp", "ppt", "pptx", "pdf", "md", "docx", "hwpx",
        "p1", "p2", "p3", "claude", "todo", "n/a", "ok"}

# 「MSA 미적용으로 정리됨」처럼 안 쓴다고 쓴 문장
NEGATION = re.compile(r"미적용|적용하지|해당\s*없|제외|0건|없다|아니다|삭제|안 쓴다|쓰지 않")


class Finding:
    def __init__(self, file, line_no, term, kind):
        self.file = file
        self.line_no = line_no
        self.term = term
        self.kind = kind

    def __repr__(self):
        return "Finding(%r, %d, %r, %r)" % (self.file, self.line_no, self.term, self.kind)


def scan(text, idx, words, file=""):
    lines = text.split("\n")
    zs = zones.classify(text)
    out = []
    for no, (line, z) in enumerate(zip(lines, zs), 1):
        if z != "본문":
            continue
        if NEGATION.search(line):
            continue
        seen = set()
        for t in candidates.extract(line):
            k = t.lower()
            if k in seen or k in META or idx.has(t):
                continue
            seen.add(k)
            out.append(Finding(file, no, t, "자동"))
        for w in terms.find(line, words, idx):
            if w.lower() in seen:
                continue
            seen.add(w.lower())
            out.append(Finding(file, no, w, "목록"))
    return out
