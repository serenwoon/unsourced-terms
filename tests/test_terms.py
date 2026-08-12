import unittest, pathlib
from src import terms, source

FIX = str(pathlib.Path(__file__).parent / "fixtures" / "residue_terms.txt")


class TestLoad(unittest.TestCase):
    def test_주석과_빈줄을_뺀다(self):
        got = terms.load(FIX)
        self.assertEqual(len(got), 12)
        self.assertNotIn("", got)
        self.assertFalse(any(w.startswith("#") for w in got))

    def test_공백이_든_말도_한_항목이다(self):
        self.assertIn("청소용역 선정", terms.load(FIX))


class TestFind(unittest.TestCase):
    def setUp(self):
        self.words = terms.load(FIX)

    def test_목록에_있고_색인에_없으면_잡는다(self):
        idx = source.Index("본 사업은 쿠버네티스로 간다")
        got = terms.find("안내데스크를 운영한다", self.words, idx)
        self.assertEqual(got, ["안내데스크"])

    def test_색인에_있으면_안_잡는다(self):
        idx = source.Index("안내데스크를 24시간 운영하여야 한다")
        self.assertEqual(terms.find("안내데스크를 운영한다", self.words, idx), [])

    def test_목록에_없으면_안_잡는다(self):
        idx = source.Index("무관한 내용")
        self.assertEqual(terms.find("보존처리실을 운영한다", self.words, idx), [])
