# tests/test_golden.py
"""발화 숫자를 못 박는다. 「안 걸리는 가드」를 막는 유일한 시험이다.

여기 나오는 기관 이름과 사업 이름은 전부 지어낸 것이다. 앞 사업이
「푸른들미술관 아카이브」였고 지금 사업이 도서관 대출 시스템이라는
설정으로, 앞 사업 어휘가 딸려 온 상황을 흉내낸다.
"""
import unittest, pathlib
from src import verdict, source, terms

FIX = str(pathlib.Path(__file__).parent / "fixtures" / "residue_terms.txt")

# 자동 추출이 잡아야 하는 것 — 형태로 구분되는 21종
자동 = ["푸른들문화진흥원", "전국미술관협의회", "해밀문화재단", "A-아르코",
        "전시운영위원회", "소장품DB", "관람객DB", "요구사항 변경제어위원회",
        "MSA", "Saga", "N2SF", "Zero Trust", "API G/W", "KCMVP", "mTLS",
        "SDDC", "SDN", "DevSecOps", "CMP", "ESM", "BCP"]

# 목록이 잡아야 하는 것 — 순한글 12종
목록 = ["순회전시", "소장품등록", "도록발간", "안내데스크", "관람동선",
        "청소용역 선정", "마이크로서비스", "제로트러스트",
        "전자방명록", "개방형 문서표준", "블록체인", "빅데이터"]

# 근거 문서에 실재하는 것 — 잡으면 안 된다
예외 = ["문화체육부", "Service Mesh", "직접구매", "분리발주", "SDS"]

근거 = ("이 사업은 문화체육부 산하 기관을 발주처로 한다. "
        "내부망 통신에는 Service Mesh 구조를 채택한다. "
        "소프트웨어 라이선스는 직접구매로 조달한다. "
        "별도 공고로 분리발주된 하위 사업이 있다. "
        "저장소는 SDS 방식으로 구성한다.")


def 심은문장(t):
    return "본 사업은 %s 기반의 관리체계를 적용하여 품질을 확보한다." % t


class TestGolden(unittest.TestCase):
    def setUp(self):
        self.idx = source.Index(근거)
        self.words = terms.load(FIX)

    def 잡히나(self, term):
        found = verdict.scan(심은문장(term), self.idx, self.words)
        return len(found) > 0

    def test_자동_추출이_21종을_전부_잡는다(self):
        놓침 = [t for t in 자동 if not self.잡히나(t)]
        self.assertEqual(놓침, [], "자동 추출이 놓쳤다: %s" % 놓침)

    def test_목록이_12종을_전부_잡는다(self):
        놓침 = [t for t in 목록 if not self.잡히나(t)]
        self.assertEqual(놓침, [], "목록이 놓쳤다: %s" % 놓침)

    def test_근거에_있는_5종은_안_잡는다(self):
        잘못 = [t for t in 예외 if self.잡히나(t)]
        self.assertEqual(잘못, [], "근거에 있는데 잡았다: %s" % 잘못)

    def test_문서를_통째로_훑어도_모든_줄이_발화한다(self):
        # 한 줄씩 볼 때와 통째로 볼 때가 달라지는 자리를 지킨다.
        # scan 은 구역 판정을 문서 단위로 하고 중복 제거를 줄 단위로 한다.
        # 그 둘이 어긋나면 한 줄이 다른 줄의 잔재를 덮는다.
        심은것 = 자동 + 목록
        문서 = "\n".join(심은문장(t) for t in 심은것)
        발화한줄 = {f.line_no for f in verdict.scan(문서, self.idx, self.words)}
        빈줄 = [심은것[i - 1] for i in range(1, len(심은것) + 1) if i not in 발화한줄]
        self.assertEqual(빈줄, [], "통째로 훑으니 침묵한 줄이 있다: %s" % 빈줄)

    def test_괄호_병기는_예외를_안_준다(self):
        # 「한글(약어)」로 감싸는 것만으로 검사를 빠져나가면 안 된다.
        # 앞말이 근거에 있으면 뒷말도 살려주는 규칙이 한때 있었는데,
        # 색인 대조가 부분문자열이라 흔한 말을 앞에 붙이면 뚫렸다. 그래서 뺐다.
        idx = source.Index("이 사업은 보안과 관리 체계를 함께 다룬다.")
        for 문서, 기대 in [("보안(KCMVP) 인증을 받는다", "KCMVP"),
                          ("관리(Saga) 패턴을 적용한다", "Saga")]:
            잡힘 = [f.term for f in verdict.scan(문서, idx, self.words)]
            self.assertIn(기대, 잡힘, "괄호로 감싸니 사라졌다: %s" % 문서)

    def test_편집_메모_구역은_전부_침묵한다(self):
        문서 = "\n".join([
            "> MSA 형태 적용 여부를 검토한다",
            "| 푸른들문화진흥원 | 발주처 |",
            "- [ ] 안내데스크 전수 검색",
            "## N2SF 검토",
        ])
        self.assertEqual(verdict.scan(문서, self.idx, self.words), [])
