"""인자 파싱과 리포트."""
import argparse
import pathlib
import sys

from src import source, terms, verdict


def report(findings, files):
    lines = ["# 잔재 검사 결과", ""]
    lines.append("검사 대상 %d개 · 발화 %d건" % (len(files), len(findings)))
    자동 = sum(1 for f in findings if f.kind == "자동")
    목록 = sum(1 for f in findings if f.kind == "목록")
    lines.append("자동 %d · 목록 %d" % (자동, 목록))
    lines.append("")
    if not findings:
        lines.append("걸린 것이 없다. 근거 문서에 없는 말을 못 찾았다는 뜻이지,")
        lines.append("문서가 깨끗하다는 뜻은 아니다.")
        return "\n".join(lines)
    lines.append("| 파일 | 줄 | 말 | 갈래 |")
    lines.append("|---|---|---|---|")
    for f in findings:
        lines.append("| %s | %d | %s | %s |" % (f.file, f.line_no, f.term, f.kind))
    lines.append("")
    lines.append("여기 나온 것은 **읽어볼 자리**지 판정이 아니다.")
    lines.append("근거 문서에 안 나오는 말이라도 정당한 서술일 수 있다.")
    return "\n".join(lines)


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ap = argparse.ArgumentParser(description="근거 문서에 없는 말을 원고에서 찾는다")
    ap.add_argument("--source", action="append", required=True,
                    help="근거 문서. .md 또는 .hwpx. 여러 번 줄 수 있다")
    ap.add_argument("--terms", help="순한글 목록 파일. 없으면 목록 대조를 건너뛴다")
    ap.add_argument("--out", help="리포트를 쓸 파일. 없으면 표준 출력")
    ap.add_argument("targets", nargs="+", help="검사 대상 파일")
    a = ap.parse_args(argv)

    idx = source.load(a.source)
    words = terms.load(a.terms) if a.terms else []

    findings = []
    for t in a.targets:
        text = pathlib.Path(t).read_text(encoding="utf-8", errors="replace")
        findings.extend(verdict.scan(text, idx, words, file=t))

    text = report(findings, a.targets)
    if a.out:
        pathlib.Path(a.out).write_text(text, encoding="utf-8")
    else:
        print(text)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
