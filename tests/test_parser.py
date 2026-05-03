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
