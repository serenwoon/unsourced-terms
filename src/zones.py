"""줄이 어느 구역에 속하는지 본다.

본문이 아닌 곳의 언급은 대개 편집 메모다 — 「이걸 저걸로 바꿔라」의 왼쪽 항.
"""
import re

CHECKBOX = re.compile(r"- \[[ xX]\]")

# 코드펜스. 여는 줄과 닫는 줄의 울타리 문자와 길이가 맞아야 닫힌다.
FENCE = re.compile(r"^([ \t]*)(`{3,}|~{3,})(.*)$")
# 블록인용 표시. 인용 안에서 연 펜스는 인용 안에서 닫힌다 — 표시를 떼고 봐야 한다.
QUOTE = re.compile(r"^[ \t]*((?:>[ \t]?)+)(.*)$")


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


def _fence_marker(line):
    """그 줄이 펜스 울타리면 (인용깊이, 울타리) 를 낸다. 아니면 None."""
    depth = 0
    body = line
    quoted = QUOTE.match(line)
    if quoted:
        depth = quoted.group(1).count(">")
        body = quoted.group(2)
    fence = FENCE.match(body)
    if not fence:
        return None
    return depth, fence.group(2)


def classify(text):
    """문서를 받아 줄마다 구역을 돌려준다.

    프론트매터와 코드펜스는 줄 모양이 아니라 **문서 위치**다. 그래서 `of()` 가
    아니라 여기서 본다.

    프론트매터 — 첫 줄이 `---` 일 때 그다음 `---` 까지만 본다. 닫는 구분선이
    없으면 프론트매터가 없었던 것으로 친다. 본문을 통째로 잃는 쪽이 더 나쁘다.

    코드펜스 — 펜스 안은 산문이 아니라 코드다. 명령어와 변수 이름을 잔재
    후보로 세면 안 된다. 닫히지 않은 펜스는 문서 끝까지 코드로 본다 -- 여는
    울타리가 있는데 안 닫혔으면 그 아래는 사람이 읽어도 코드다.

    ⚠️ 블록인용 안의 펜스도 센다. 인용 안에서 연 펜스는 인용 안에서 닫히므로
    인용 깊이가 같은 울타리끼리만 짝을 짓는다. (같은 함정을 wikilink-audit 이
    2026-09-03 에 먼저 밟았다.)
    """
    lines = text.split("\n")
    end = -1
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                end = i
                break

    out = []
    open_fence = None          # (인용깊이, 울타리) — 열려 있으면 채워진다
    for i, line in enumerate(lines):
        if 0 < i < end:
            out.append("프론트매터")
            continue

        marker = _fence_marker(line)
        if open_fence is None:
            if marker is not None:
                open_fence = marker
                out.append("코드")     # 여는 울타리도 코드로 본다
                continue
        else:
            depth, bar = open_fence
            # 같은 인용 깊이에서, 같은 종류의 울타리가 그만큼 이상 나오면 닫힌다
            if marker is not None and marker[0] == depth and marker[1][0] == bar[0] \
                    and len(marker[1]) >= len(bar):
                open_fence = None
            out.append("코드")
            continue

        out.append(of(line))
    return out
