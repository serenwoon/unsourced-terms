import unittest
from src import zones


class TestZones(unittest.TestCase):
    def test_본문(self):
        self.assertEqual(zones.of("본 사업은 이렇게 한다"), "본문")

    def test_인용블록(self):
        self.assertEqual(zones.of("> 인용한 문장"), "인용")

    def test_들여쓴_인용블록(self):
        self.assertEqual(zones.of("   > 들여쓴 인용"), "인용")

    def test_표(self):
        self.assertEqual(zones.of("| 잔재 | 대체 |"), "표")

    def test_체크박스(self):
        self.assertEqual(zones.of("- [ ] 푸른들 전수 검색"), "체크박스")
        self.assertEqual(zones.of("- [x] 마쳤다"), "체크박스")

    def test_머리말(self):
        self.assertEqual(zones.of("## 2. 잔재 사전"), "머리말")
        self.assertEqual(zones.of("---"), "머리말")

    def test_그냥_목록은_본문이다(self):
        self.assertEqual(zones.of("- 평범한 목록 항목"), "본문")

    def test_of_는_프론트매터를_모른다(self):
        # 줄 하나만 봐서는 알 수 없다. classify 가 판정한다
        self.assertEqual(zones.of("source: 어딘가"), "본문")


class TestClassify(unittest.TestCase):
    def test_맨_앞_구분선_사이가_프론트매터다(self):
        문서 = "---\ntitle: 제목\nsource: 어딘가\n---\n본문 시작\n"
        self.assertEqual(zones.classify(문서),
                         ["머리말", "프론트매터", "프론트매터", "머리말", "본문", "본문"])

    def test_구분선으로_시작하지_않으면_프론트매터가_없다(self):
        문서 = "본문이다\ntitle: 제목\n"
        self.assertEqual(zones.classify(문서), ["본문", "본문", "본문"])

    def test_본문의_콜론_문장은_프론트매터가_아니다(self):
        문서 = "---\ntitle: 제목\n---\nSLA: 99.9% 이상 유지한다\n"
        self.assertEqual(zones.classify(문서)[3], "본문")

    def test_닫는_구분선이_없으면_문서_끝까지_프론트매터로_보지_않는다(self):
        # 열기만 하고 안 닫은 문서에서 본문을 통째로 잃으면 안 된다
        문서 = "---\ntitle: 제목\n본문이다\nMSA 를 쓴다\n"
        self.assertEqual(zones.classify(문서)[2:], ["본문", "본문", "본문"])

    def test_classify의_길이는_split의_길이와_같다(self):
        # zip(text.split("\n"), zones.classify(text))을 안전하게 쓰려면
        # 길이가 항상 일치해야 한다
        테스트_케이스 = [
            "",
            "본문이다",
            "본문이다\n",
            "본문이다\n\n",
            "---\ntitle\n---\n본문\n",
        ]
        for 문서 in 테스트_케이스:
            self.assertEqual(len(zones.classify(문서)), len(문서.split("\n")),
                           f"길이 불일치: {repr(문서)}")
