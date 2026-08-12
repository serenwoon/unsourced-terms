"""합성 표본을 만든다. 실제 사업 문서는 이 저장소에 없다.

지어낸 설정 — 「해오름시 도서관 통합대출 시스템」 사업의 원고를 쓰는데,
앞서 했던 「푸른들미술관 아카이브」 사업 원고를 틀로 재활용했다. 그래서
미술관 사업의 기관 이름과 기능 이름이 곳곳에 딸려 왔다.

기관 이름·사업 이름·요구사항 번호는 전부 지어낸 것이다.

    python samples/make_samples.py --out samples/generated
"""
import argparse
import pathlib
import zipfile

# 근거 문서 두 개. 이 사업이 실제로 요구하는 것만 들어 있다.
근거_본문 = [
    ("LIB-001", "통합대출", "회원은 관내 전 지점에서 동일한 한도로 대출할 수 있어야 한다"),
    ("LIB-002", "예약대기", "대출 중인 자료에 예약을 걸고 순번을 조회할 수 있어야 한다"),
    ("LIB-003", "상호대차", "지점 간 자료 이송 요청과 도착 알림을 처리하여야 한다"),
    ("LIB-004", "장서점검", "정기 장서점검 기간에 대출을 일시 정지할 수 있어야 한다"),
    ("LIB-005", "연체관리", "연체료 산정과 감면 이력을 남겨야 한다"),
]
근거_과업 = [
    ("MGT-001", "일정관리", "월 단위 공정 계획과 실적을 대비하여 보고하여야 한다"),
    ("MGT-002", "품질관리", "산출물 검토 의견과 조치 결과를 추적하여야 한다"),
    ("MGT-003", "보안관리", "Service Mesh 구간의 통신 정책을 문서화하여야 한다"),
    ("MGT-004", "조달관리", "소프트웨어는 직접구매 방식으로 조달한다"),
    ("MGT-005", "저장구성", "저장 계층은 SDS 방식을 지원하여야 한다"),
]

# 원고. 앞 사업(미술관) 어휘가 섞여 들어간 상태다.
원고 = """---
title: 해오름시 도서관 통합대출 시스템 — 수행내용
status: draft
---

# Ⅱ. 사업 수행내용

## 1. 대출 서비스

LIB-001 통합대출은 관내 전 지점을 하나의 한도로 묶는다. 회원이 어느
지점에서 신청하든 같은 규칙이 적용되도록 대출 정책을 한 곳에서 관리한다.

LIB-002 예약대기는 순번과 예상 대기일을 함께 보여준다. 자료가 도착하면
안내데스크를 거치지 않고 회원에게 바로 알린다.

전국미술관협의회 표준에 맞춰 메타데이터를 정리한다.

## 2. 자료 이송

LIB-003 상호대차는 지점 간 이송 요청을 하루 두 번 묶어 처리한다.
순회전시 일정과 겹치는 구간은 별도로 뺀다.

해밀문화재단 소장품DB와의 연계는 이번 범위에 넣지 않는다.

## 3. 아키텍처

MSA 기반으로 서비스를 나누고 Saga 패턴으로 분산 트랜잭션을 처리한다.

> 앞 사업 원고에서 가져온 대목이다. 이 인용블록은 편집 메모라
> 검사에서 빠진다 — N2SF 준거와 KCMVP 적용 여부를 확인할 것.

| 항목 | 앞 사업 | 이번 사업 |
|---|---|---|
| 저장소 | 소장품DB | 도서관DB |
| 인증 | mTLS | 확인 필요 |

## 4. 안 하는 것

블록체인은 적용하지 않는다. 빅데이터 분석도 이번 범위에서 제외한다.

- [ ] 도록발간 관련 문구 전수 검색
- [ ] 관람동선 잔재 확인

## 5. 운영 준비

MGT-003 보안관리는 Service Mesh 구간 정책을 문서로 남긴다.
MGT-004 조달관리는 직접구매 절차를 따른다.
"""


def _표(행들):
    """hp:tbl 한 덩어리를 만든다. ID 칸과 명칭 칸과 내용 칸."""
    tr = []
    for 번호, 명칭, 내용 in 행들:
        tc = "".join(
            "<hp:tc><hp:subList><hp:p><hp:run><hp:t>%s</hp:t></hp:run></hp:p>"
            "</hp:subList></hp:tc>" % 값
            for 값 in (번호, 명칭, 내용)
        )
        tr.append("<hp:tr>%s</hp:tr>" % tc)
    return "<hp:tbl>%s</hp:tbl>" % "".join(tr)


def _섹션(제목, 행들):
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<hs:sec xmlns:hs="http://www.hancom.co.kr/hwpml/2011/section"'
        ' xmlns:hp="http://www.hancom.co.kr/hwpml/2011/paragraph">'
        "<hp:p><hp:run><hp:t>%s</hp:t></hp:run></hp:p>"
        "%s"
        "</hs:sec>" % (제목, _표(행들))
    )


def _hwpx(경로, 제목, 행들):
    with zipfile.ZipFile(경로, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("mimetype", "application/hwp+zip")
        z.writestr("Contents/section0.xml", _섹션(제목, 행들))


def main(argv=None):
    ap = argparse.ArgumentParser(description="합성 표본을 만든다")
    ap.add_argument("--out", default="samples/generated", help="내보낼 폴더")
    a = ap.parse_args(argv)

    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    _hwpx(out / "spec.hwpx", "해오름시 도서관 통합대출 시스템 요구사항", 근거_본문)
    _hwpx(out / "scope.hwpx", "사업관리 과업 요구사항", 근거_과업)
    (out / "manuscript.md").write_text(원고, encoding="utf-8", newline="\n")

    print("만들었다: %s" % out)
    for p in sorted(out.iterdir()):
        print("  %s  %d bytes" % (p.name, p.stat().st_size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
