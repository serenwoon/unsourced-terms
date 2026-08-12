import unittest, tempfile, pathlib
from src import cli, verdict


class TestReport(unittest.TestCase):
    def test_발화가_없으면_그렇게_적는다(self):
        got = cli.report([], ["a.md"])
        self.assertIn("발화 0건", got)

    def test_파일과_줄번호와_갈래를_적는다(self):
        f = verdict.Finding("a.md", 12, "MSA", "자동")
        got = cli.report([f], ["a.md"])
        self.assertIn("a.md", got)
        self.assertIn("12", got)
        self.assertIn("MSA", got)
        self.assertIn("자동", got)

    def test_갈래별로_센다(self):
        fs = [verdict.Finding("a.md", 1, "MSA", "자동"),
              verdict.Finding("a.md", 2, "안내데스크", "목록")]
        got = cli.report(fs, ["a.md"])
        self.assertIn("자동 1", got)
        self.assertIn("목록 1", got)


class TestMain(unittest.TestCase):
    def 판(self, 근거, 대상):
        d = pathlib.Path(self.tmp)
        s = d / "src.md"; s.write_text(근거, encoding="utf-8")
        t = d / "t.md";   t.write_text(대상, encoding="utf-8")
        o = d / "out.md"
        return ["--source", str(s), "--out", str(o), str(t)], o

    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.tmp = self._td.name

    def tearDown(self):
        self._td.cleanup()

    def test_발화가_있으면_1을_돌려준다(self):
        argv, out = self.판("쿠버네티스를 쓴다", "MSA 로 구성한다")
        self.assertEqual(cli.main(argv), 1)
        self.assertIn("MSA", out.read_text(encoding="utf-8"))

    def test_발화가_없으면_0을_돌려준다(self):
        argv, out = self.판("MSA 로 구성한다", "MSA 로 구성한다")
        self.assertEqual(cli.main(argv), 0)

    def test_terms_가_없어도_돈다(self):
        argv, _ = self.판("쿠버네티스를 쓴다", "평범한 문장이다")
        self.assertEqual(cli.main(argv), 0)
