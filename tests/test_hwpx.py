import unittest, zipfile, tempfile, pathlib
from src import hwpx

XML = """<?xml version="1.0" encoding="UTF-8"?>
<hs:sec xmlns:hs="http://www.hancom.co.kr/hwpml/2011/section"
        xmlns:hp="http://www.hancom.co.kr/hwpml/2011/paragraph">
  <hp:p><hp:run><hp:t>첫째 줄이다</hp:t></hp:run></hp:p>
  <hp:p><hp:run><hp:t>둘째 </hp:t><hp:t>줄이다</hp:t></hp:run></hp:p>
</hs:sec>"""


def 만들기(tmp):
    p = pathlib.Path(tmp) / "a.hwpx"
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("Contents/section0.xml", XML)
        z.writestr("mimetype", "application/hwp+zip")
    return str(p)


class TestHwpx(unittest.TestCase):
    def test_본문_글자를_뽑는다(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = hwpx.text(만들기(tmp))
        self.assertIn("첫째 줄이다", t)

    def test_한_문단_안의_조각을_붙인다(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = hwpx.text(만들기(tmp))
        self.assertIn("둘째 줄이다", t)

    def test_문단은_줄로_갈린다(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = hwpx.text(만들기(tmp))
        self.assertEqual(len([l for l in t.split("\n") if l.strip()]), 2)
