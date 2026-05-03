import io
from pathlib import Path
from docx import Document
from converter.doc_types import DOC_TYPES
from converter.media import extract_images
from converter.parser import parse_document
from converter.renderer import render

MINIMAL_PNG = (
    b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
    b'\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0'
    b'\x00\x00\x03\x01\x01\x00\xc9\xfe\x92\xef\x00\x00\x00\x00IEND\xaeB`\x82'
)


def test_full_pipeline(tmp_path):
    doc = Document()
    doc.add_paragraph("Project Alpha", style="Heading 1")
    doc.add_paragraph("This is an overview.", style="Normal")
    doc.add_paragraph("Feature A", style="List Bullet")
    doc.add_paragraph("Feature B", style="List Bullet")
    table = doc.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Phase"
    table.cell(0, 1).text = "Duration"
    table.cell(1, 0).text = "Discovery"
    table.cell(1, 1).text = "2 weeks"
    doc.add_picture(io.BytesIO(MINIMAL_PNG))

    style_map = DOC_TYPES["Project Documentation"]
    media_dir = tmp_path / "doc_files"
    media_dir.mkdir()

    rid_to_path = extract_images(doc, media_dir)
    rid_to_str = {
        rid: str(path.relative_to(tmp_path))
        for rid, path in rid_to_path.items()
    }

    nodes = parse_document(doc, style_map, rid_to_str)
    md = render(nodes)

    assert "# Project Alpha" in md
    assert "This is an overview." in md
    assert "- Feature A" in md
    assert "- Feature B" in md
    assert "| Phase | Duration |" in md
    assert "| Discovery | 2 weeks |" in md
    assert "![](doc_files/image_1" in md

    out = tmp_path / "output.md"
    out.write_text(md, encoding="utf-8")
    assert out.read_text(encoding="utf-8") == md
