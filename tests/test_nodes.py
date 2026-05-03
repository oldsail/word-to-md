from converter.nodes import (
    RunNode, HeadingNode, ParagraphNode, ListItemNode,
    BlockquoteNode, CodeBlockNode, TableNode, ImageNode,
)

def test_run_node():
    r = RunNode(text="hello", bold=True, italic=False, url=None)
    assert r.text == "hello"
    assert r.bold is True
    assert r.url is None

def test_heading_node():
    r = RunNode(text="Title", bold=False, italic=False, url=None)
    h = HeadingNode(level=1, runs=[r])
    assert h.level == 1
    assert h.runs == [r]

def test_paragraph_node():
    r = RunNode(text="text", bold=False, italic=False, url=None)
    p = ParagraphNode(runs=[r])
    assert p.runs == [r]

def test_list_item_node():
    r = RunNode(text="item", bold=False, italic=False, url=None)
    li = ListItemNode(ordered=True, runs=[r])
    assert li.ordered is True

def test_blockquote_node():
    r = RunNode(text="quote", bold=False, italic=False, url=None)
    bq = BlockquoteNode(runs=[r])
    assert bq.runs == [r]

def test_code_block_node():
    cb = CodeBlockNode(text="print('hello')")
    assert cb.text == "print('hello')"

def test_table_node():
    r = RunNode(text="cell", bold=False, italic=False, url=None)
    t = TableNode(rows=[[[r]]])
    assert t.rows[0][0][0].text == "cell"

def test_image_node():
    img = ImageNode(path="doc_files/image_1.png")
    assert img.path == "doc_files/image_1.png"
