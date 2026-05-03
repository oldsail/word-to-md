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
