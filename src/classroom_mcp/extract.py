"""Turn downloaded course files into plain text."""
import io
import re
import zipfile
from xml.etree import ElementTree

from pypdf import PdfReader

_OFFICE = {
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": r"word/document\.xml",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": r"ppt/slides/slide\d+\.xml",
}
_CODE = (".py", ".java", ".c", ".cpp", ".h", ".js", ".ts", ".sql", ".sh", ".asm", ".s",
         ".md", ".txt", ".csv", ".json", ".xml", ".html", ".css")


def _natural(name: str):
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", name)]


def _office_text(data: bytes, pattern: str) -> str:
    out = []
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for name in sorted((n for n in z.namelist() if re.fullmatch(pattern, n)), key=_natural):
            if z.getinfo(name).file_size > 20_000_000:
                raise ValueError("document too large to extract")
            for para in ElementTree.fromstring(z.read(name)).iter():
                if para.tag.endswith("}p"):
                    line = "".join(t.text or "" for t in para.iter() if t.tag.endswith("}t"))
                    if line:
                        out.append(line)
    return "\n".join(out)


def to_text(data: bytes, mime: str, name: str):
    """Return the text of a file, or None if the format is not supported."""
    if mime == "application/pdf":
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
    if mime in _OFFICE:
        return _office_text(data, _OFFICE[mime])
    if mime.startswith("text/") or name.lower().endswith(_CODE):
        return data.decode("utf-8", "replace")
    return None
