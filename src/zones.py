"""줄이 어느 구역에 속하는지 본다.

본문이 아닌 곳의 언급은 대개 편집 메모다 — 「이걸 저걸로 바꿔라」의 왼쪽 항.
"""
import re

CHECKBOX = re.compile(r"- \[[ xX]\]")


def of(line):
    """줄 하나만 보고 판정한다. 프론트매터는 여기서 알 수 없다."""
    s = line.lstrip()
    if s.startswith(">"):
        return "인용"
    if s.startswith("|"):
        return "표"
    if CHECKBOX.match(s):
        return "체크박스"
    if s.startswith("#") or s.startswith("---"):
        return "머리말"
    return "본문"


def classify(text):
    """문서를 받아 줄마다 구역을 돌려준다.

    프론트매터는 줄 모양이 아니라 문서 위치다. 첫 줄이 `---` 일 때
    그다음 `---` 까지만 프론트매터로 본다. 닫는 구분선이 없으면
    프론트매터가 없었던 것으로 친다 — 본문을 통째로 잃는 쪽이 더 나쁘다.
    """
    lines = text.split("\n")
    end = -1
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                end = i
                break
    out = []
    for i, line in enumerate(lines):
        if 0 < i < end:
            out.append("프론트매터")
        else:
            out.append(of(line))
    return out
