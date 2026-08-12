import unittest
from src import source


class TestIndex(unittest.TestCase):
    def test_소문자로_맞춰_찾는다(self):
        idx = source.Index("본 사업은 Git 저장소를 사용한다.")
        self.assertTrue(idx.has("GIT"))
        self.assertTrue(idx.has("git"))

    def test_없는_말은_없다고_한다(self):
        idx = source.Index("본 사업은 Git 저장소를 사용한다.")
        self.assertFalse(idx.has("Jenkins"))

    def test_횟수를_센다(self):
        idx = source.Index("MSA 는 MSA 다")
        self.assertEqual(idx.count("msa"), 2)

    def test_조사가_붙어도_어간으로_찾는다(self):
        idx = source.Index("과업심의위원회를 개최한다")
        self.assertTrue(idx.has("과업심의위원회"))


class TestLoad(unittest.TestCase):
    def test_hwpx_와_md_를_같이_읽는다(self):
        import zipfile, tempfile, pathlib as pl
        from tests.test_hwpx import XML
        with tempfile.TemporaryDirectory() as tmp:
            h = pl.Path(tmp) / "a.hwpx"
            with zipfile.ZipFile(h, "w") as z:
                z.writestr("Contents/section0.xml", XML)
            m = pl.Path(tmp) / "b.md"
            m.write_text("마크다운 쪽 문장", encoding="utf-8")
            idx = source.load([str(h), str(m)])
        self.assertTrue(idx.has("첫째 줄이다"))
        self.assertTrue(idx.has("마크다운 쪽 문장"))
