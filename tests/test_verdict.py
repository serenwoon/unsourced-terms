import unittest, pathlib
from src import verdict, source, terms

FIX = str(pathlib.Path(__file__).parent / "fixtures" / "residue_terms.txt")


class TestScan(unittest.TestCase):
    def setUp(self):
        self.idx = source.Index("본 사업은 쿠버네티스와 해오름을 쓴다. Git 저장소를 둔다.")
        self.words = terms.load(FIX)

    def 잡힌말(self, text):
        return [f.term for f in verdict.scan(text, self.idx, self.words)]

    def test_색인에_없는_약어를_잡는다(self):
        self.assertIn("MSA", self.잡힌말("MSA 기반으로 구성한다"))

    def test_색인에_있으면_안_잡는다(self):
        self.assertEqual(self.잡힌말("GIT 저장소를 둔다"), [])

    def test_인용블록은_건너뛴다(self):
        self.assertEqual(self.잡힌말("> MSA 재검토 예정"), [])

    def test_표는_건너뛴다(self):
        self.assertEqual(self.잡힌말("| MSA 적용 여부 | 미정 |"), [])

    def test_부정_서술은_건너뛴다(self):
        self.assertEqual(self.잡힌말("MSA 미적용으로 정리됐다"), [])

    def test_메타_낱말은_안_잡는다(self):
        self.assertEqual(self.잡힌말("RFP 와 PPT 를 정리한다"), [])

    def test_순한글은_목록으로_잡는다(self):
        found = verdict.scan("안내데스크를 운영한다", self.idx, self.words)
        self.assertEqual([(f.term, f.kind) for f in found], [("안내데스크", "목록")])

    def test_줄번호와_파일이름을_단다(self):
        found = verdict.scan("첫 줄\nMSA 를 쓴다", self.idx, self.words, file="a.md")
        self.assertEqual(found[0].line_no, 2)
        self.assertEqual(found[0].file, "a.md")

    def test_같은_줄의_같은_말은_한_번만_보고한다(self):
        got = self.잡힌말("MSA 와 MSA 를 쓴다")
        self.assertEqual(got.count("MSA"), 1)

    def test_다른_줄의_같은_말은_각각_보고한다(self):
        found = verdict.scan("MSA 를 쓴다\n본문 줄\nMSA 를 또 쓴다", self.idx, self.words)
        self.assertEqual([(f.term, f.line_no) for f in found], [("MSA", 1), ("MSA", 3)])

    def test_자동_추출은_kind가_자동이다(self):
        found = verdict.scan("MSA 기반으로 구성한다", self.idx, self.words)
        self.assertEqual([(f.term, f.kind) for f in found], [("MSA", "자동")])

    def test_체크박스_머리말_프론트매터는_모두_건너뛴다(self):
        문서 = "\n".join([
            "---",
            "MSA 를 쓴다",
            "---",
            "## 안내데스크 안내",
            "- [ ] N2SF 점검",
        ])
        self.assertEqual(verdict.scan(문서, self.idx, self.words), [])
