"""검사 대상 한 줄에서 후보 토큰을 뽑는다.

넓게 뽑고 판정에서 줄인다. 뽑는 단계에서 좁히면 왜 안 잡혔는지 되짚을 수가 없다.
"""
import re

# `부`·`처`·`국`은 뺐다. 「조건부」·「제출처」가 잡혀서.
ORG_SUFFIX = ("교육청", "협의회", "위원회", "공단", "공사", "협회", "학교",
              "대학교", "대학", "연구원", "진흥원", "정보원", "센터", "본부",
              "재단", "은행", "청")

PATTERNS = (
    # 슬래시·하이픈이 있으면 1자 시작을 허용한다 — `API G/W` 의 `G/W`
    re.compile(r"\b[A-Za-z][A-Za-z0-9]*(?:[/\-][A-Za-z0-9]+)+\b"),
    # 없으면 2자 이상 — `MSA` · `mTLS`
    re.compile(r"\b[A-Za-z][A-Za-z0-9]+\b"),
    # 한글에 영문이 붙은 것 — `재정DB`
    re.compile(r"[가-힣]{1,6}[A-Z]{2,6}(?![A-Za-z])"),
    # 영문에 한글이 붙은 것 — `A-아르코`
    re.compile(r"\b[A-Z][A-Za-z0-9]*\-[가-힣]{2,8}"),
    # 기관명
    re.compile(r"[가-힣A-Za-z0-9]{2,10}(?:" + "|".join(ORG_SUFFIX) + r")"),
)


def extract(line):
    # Collect all matches with their positions across all patterns
    matches = []
    for pattern_idx, pat in enumerate(PATTERNS):
        for match in pat.finditer(line):
            matches.append((match.start(), pattern_idx, match.group()))

    # Sort by position in text, then by pattern index for stable ordering
    matches.sort(key=lambda x: (x[0], x[1]))

    # Return just the tokens in order
    return [token for _, _, token in matches]
