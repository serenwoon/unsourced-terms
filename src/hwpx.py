"""`.hwpx` 는 zip 안에 XML 이 든 형식이라 표준 라이브러리로 열린다."""
import re
import zipfile
import xml.etree.ElementTree as ET

SECTION = re.compile(r"Contents/section\d+\.xml$")


def _local(tag):
    """이름공간 접두사를 떼고 태그 이름만 돌려준다."""
    return tag.rsplit("}", 1)[-1]


def text(path):
    lines = []
    with zipfile.ZipFile(path) as z:
        names = sorted(n for n in z.namelist() if SECTION.search(n))
        for n in names:
            root = ET.fromstring(z.read(n))
            for el in root.iter():
                if _local(el.tag) != "p":
                    continue
                buf = [t.text or "" for t in el.iter() if _local(t.tag) == "t"]
                joined = "".join(buf).strip()
                if joined:
                    lines.append(joined)
    return "\n".join(lines)
