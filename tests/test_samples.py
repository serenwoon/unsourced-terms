"""합성 표본이 실제로 도는지 본다.

README 가 적어둔 숫자를 여기서 못 박는다. 표본 생성기가 망가지거나
필터가 헐거워지면 이 시험이 먼저 빨개진다.
"""
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import source, terms, verdict  # noqa: E402

FIX = str(ROOT / "tests" / "fixtures" / "residue_terms.txt")

# 표본 원고가 본문에 심어둔 잔재. 앞 사업(미술관) 어휘다.
심은것 = ["전국미술관협의회", "해밀문화재단", "소장품DB", "MSA", "Saga",
          "안내데스크", "순회전시"]

# 본문이 아닌 곳에 있거나 안 쓴다고 쓴 것. 조용해야 한다.
조용해야 = ["N2SF", "KCMVP", "mTLS", "블록체인", "빅데이터", "도록발간", "관람동선"]


class TestSamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        out = pathlib.Path(cls._tmp.name)
        r = subprocess.run(
            [sys.executable, str(ROOT / "samples" / "make_samples.py"), "--out", str(out)],
            capture_output=True, text=True, encoding="utf-8",
        )
        assert r.returncode == 0, r.stderr
        cls.out = out

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        self.idx = source.load([str(self.out / "spec.hwpx"), str(self.out / "scope.hwpx")])
        self.words = terms.load(FIX)
        self.text = (self.out / "manuscript.md").read_text(encoding="utf-8")
        self.found = verdict.scan(self.text, self.idx, self.words, file="manuscript.md")

    def test_표본_세_개가_만들어진다(self):
        for 이름 in ["spec.hwpx", "scope.hwpx", "manuscript.md"]:
            self.assertTrue((self.out / 이름).exists(), 이름)

    def test_hwpx_에서_근거를_읽는다(self):
        # 표 칸의 글자가 색인에 들어와야 한다
        self.assertTrue(self.idx.has("상호대차"))
        self.assertTrue(self.idx.has("LIB-003"))
        self.assertTrue(self.idx.has("직접구매"))

    def test_심은_잔재를_전부_잡는다(self):
        잡힌 = {f.term for f in self.found}
        놓침 = [t for t in 심은것 if t not in 잡힌]
        self.assertEqual(놓침, [], "표본에 심었는데 못 잡았다: %s" % 놓침)

    def test_본문_밖과_부정_서술은_조용하다(self):
        잡힌 = {f.term for f in self.found}
        샌것 = [t for t in 조용해야 if t in 잡힌]
        self.assertEqual(샌것, [], "조용해야 하는데 잡았다: %s" % 샌것)

    def test_발화가_일곱_건이다(self):
        # README 가 적어둔 숫자다. 바뀌면 README 도 같이 고친다.
        self.assertEqual(len(self.found), 7,
                         [(f.line_no, f.term, f.kind) for f in self.found])

    def test_갈래가_자동_다섯_목록_둘이다(self):
        자동 = sum(1 for f in self.found if f.kind == "자동")
        목록 = sum(1 for f in self.found if f.kind == "목록")
        self.assertEqual((자동, 목록), (5, 2))
