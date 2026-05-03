from docx import Document
from converter.parser import parse_runs

def test_plain_run():
    doc = Document()
    para = doc.add_paragraph("Hello World")
    runs = parse_runs(para, {})
    assert len(runs) == 1
    assert runs[0].text == "Hello World"
    assert runs[0].bold is False
    assert runs[0].italic is False
    assert runs[0].url is None

def test_bold_run():
    doc = Document()
    para = doc.add_paragraph()
    run = para.add_run("Bold Text")
    run.bold = True
    runs = parse_runs(para, {})
    assert runs[0].bold is True
    assert runs[0].italic is False

def test_italic_run():
    doc = Document()
    para = doc.add_paragraph()
    run = para.add_run("Italic Text")
    run.italic = True
    runs = parse_runs(para, {})
    assert runs[0].italic is True
    assert runs[0].bold is False

def test_multiple_runs():
    doc = Document()
    para = doc.add_paragraph()
    para.add_run("Normal ")
    r2 = para.add_run("Bold")
    r2.bold = True
    runs = parse_runs(para, {})
    assert len(runs) == 2
    assert runs[0].text == "Normal "
    assert runs[1].bold is True

def test_empty_paragraph_returns_no_runs():
    doc = Document()
    para = doc.add_paragraph("")
    runs = parse_runs(para, {})
    assert runs == []

from converter.parser import parse_paragraph
from converter.nodes import HeadingNode, ParagraphNode, ListItemNode, BlockquoteNode, CodeBlockNode
from converter.types.project_documentation import STYLE_MAP

def test_heading_paragraph():
    doc = Document()
    para = doc.add_paragraph("My Title", style="Heading 1")
    nodes = parse_paragraph(para, STYLE_MAP, {})
    assert len(nodes) == 1
    assert isinstance(nodes[0], HeadingNode)
    assert nodes[0].level == 1
    assert nodes[0].runs[0].text == "My Title"

def test_heading_2():
    doc = Document()
    para = doc.add_paragraph("Subsection", style="Heading 2")
    nodes = parse_paragraph(para, STYLE_MAP, {})
    assert isinstance(nodes[0], HeadingNode)
    assert nodes[0].level == 2

def test_normal_paragraph():
    doc = Document()
    para = doc.add_paragraph("Some text", style="Normal")
    nodes = parse_paragraph(para, STYLE_MAP, {})
    assert len(nodes) == 1
    assert isinstance(nodes[0], ParagraphNode)
    assert nodes[0].runs[0].text == "Some text"

def test_list_bullet():
    doc = Document()
    para = doc.add_paragraph("Item one", style="List Bullet")
    nodes = parse_paragraph(para, STYLE_MAP, {})
    assert isinstance(nodes[0], ListItemNode)
    assert nodes[0].ordered is False

def test_list_number():
    doc = Document()
    para = doc.add_paragraph("First", style="List Number")
    nodes = parse_paragraph(para, STYLE_MAP, {})
    assert isinstance(nodes[0], ListItemNode)
    assert nodes[0].ordered is True

def test_unknown_style_falls_back_to_paragraph():
    doc = Document()
    para = doc.add_paragraph("text")
    nodes = parse_paragraph(para, {}, {})
    assert isinstance(nodes[0], ParagraphNode)

def test_empty_paragraph_returns_empty_list():
    doc = Document()
    para = doc.add_paragraph("")
    nodes = parse_paragraph(para, STYLE_MAP, {})
    assert nodes == []

from converter.parser import parse_table
from converter.nodes import TableNode

def test_table_2x2():
    doc = Document()
    table = doc.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "Header A"
    table.cell(0, 1).text = "Header B"
    table.cell(1, 0).text = "Row 1A"
    table.cell(1, 1).text = "Row 1B"
    node = parse_table(table)
    assert isinstance(node, TableNode)
    assert len(node.rows) == 2
    assert node.rows[0][0][0].text == "Header A"
    assert node.rows[1][1][0].text == "Row 1B"

def test_table_empty_cell():
    doc = Document()
    table = doc.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Only A"
    node = parse_table(table)
    assert node.rows[0][0][0].text == "Only A"
    assert node.rows[0][1] == []

from converter.parser import parse_document

def test_parse_document_preserves_order():
    doc = Document()
    doc.add_paragraph("Introduction", style="Heading 1")
    doc.add_paragraph("Some text", style="Normal")
    table = doc.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "A"
    table.cell(0, 1).text = "B"
    doc.add_paragraph("After table", style="Normal")

    nodes = parse_document(doc, STYLE_MAP, {})

    assert isinstance(nodes[0], HeadingNode)
    assert isinstance(nodes[1], ParagraphNode)
    assert isinstance(nodes[2], TableNode)
    assert isinstance(nodes[3], ParagraphNode)
    assert nodes[3].runs[0].text == "After table"

import io, tempfile
from converter.nodes import ImageNode
from converter.media import extract_images

MINIMAL_PNG = (
    b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
    b'\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0'
    b'\x00\x00\x03\x01\x01\x00\xc9\xfe\x92\xef\x00\x00\x00\x00IEND\xaeB`\x82'
)

def test_paragraph_with_image_returns_image_node(tmp_path):
    doc = Document()
    doc.add_picture(io.BytesIO(MINIMAL_PNG))
    para = doc.paragraphs[-1]

    rid_to_path = extract_images(doc, tmp_path)
    rid_to_str = {rid: str(path) for rid, path in rid_to_path.items()}

    nodes = parse_paragraph(para, STYLE_MAP, rid_to_str)
    assert len(nodes) == 1
    assert isinstance(nodes[0], ImageNode)
    assert nodes[0].path.endswith(".png")
