import unittest
from src import candidates


class TestExtract(unittest.TestCase):
    def test_대문자_약어(self):
        self.assertIn("MSA", candidates.extract("MSA 기반으로 구성한다"))

    def test_소문자로_시작하는_약어(self):
        self.assertIn("mTLS", candidates.extract("mTLS 로 암호화한다"))

    def test_슬래시가_든_토막은_한_덩어리로(self):
        got = candidates.extract("API G/W 를 둔다")
        self.assertIn("G/W", got)

    def test_한글과_영문이_붙은_것(self):
        self.assertIn("재정DB", candidates.extract("재정DB 를 이관한다"))

    def test_영문_하이픈_한글(self):
        self.assertIn("A-아르코", candidates.extract("A-아르코 연계"))

    def test_기관접미사(self):
        self.assertIn("푸른들문화진흥원", candidates.extract("17개 푸른들문화진흥원과 협의"))

    def test_부와_처는_기관으로_안_본다(self):
        got = candidates.extract("조건부 승인과 제출처 확인")
        self.assertNotIn("조건부", got)
        self.assertNotIn("제출처", got)

    def test_한_글자_영문은_안_뽑는다(self):
        self.assertNotIn("A", candidates.extract("A 안으로 간다"))

    def test_후보는_문서_순서대로(self):
        got = candidates.extract("푸른들문화진흥원 MSA 기반")
        self.assertEqual(got, ["푸른들문화진흥원", "MSA"])
