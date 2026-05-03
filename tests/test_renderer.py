from converter.nodes import (
    RunNode, HeadingNode, ParagraphNode, ListItemNode,
    BlockquoteNode, CodeBlockNode, TableNode, ImageNode,
)
from converter.renderer import render, render_runs


def r(text, bold=False, italic=False, url=None):
    return RunNode(text=text, bold=bold, italic=italic, url=url)


def test_plain_run():
    assert render_runs([r("hello")]) == "hello"

def test_bold_run():
    assert render_runs([r("hi", bold=True)]) == "**hi**"

def test_italic_run():
    assert render_runs([r("hi", italic=True)]) == "*hi*"

def test_bold_italic_run():
    assert render_runs([r("hi", bold=True, italic=True)]) == "***hi***"

def test_hyperlink_run():
    assert render_runs([r("link", url="https://example.com")]) == "[link](https://example.com)"

def test_render_heading_1():
    assert render([HeadingNode(level=1, runs=[r("Title")])]) == "# Title"

def test_render_heading_3():
    assert render([HeadingNode(level=3, runs=[r("Sub")])]) == "### Sub"

def test_render_paragraph():
    assert render([ParagraphNode(runs=[r("Body text")])]) == "Body text"

def test_render_unordered_list():
    nodes = [
        ListItemNode(ordered=False, runs=[r("Item A")]),
        ListItemNode(ordered=False, runs=[r("Item B")]),
    ]
    assert render(nodes) == "- Item A\n\n- Item B"

def test_render_ordered_list():
    nodes = [
        ListItemNode(ordered=True, runs=[r("First")]),
        ListItemNode(ordered=True, runs=[r("Second")]),
    ]
    assert render(nodes) == "1. First\n\n1. Second"

def test_render_blockquote():
    assert render([BlockquoteNode(runs=[r("A quote")])]) == "> A quote"

def test_render_code_block():
    assert render([CodeBlockNode(text="x = 1")]) == "```\nx = 1\n```"

def test_render_table():
    node = TableNode(rows=[
        [[r("Name")], [r("Age")]],
        [[r("Alice")], [r("30")]],
    ])
    assert render([node]) == (
        "| Name | Age |\n"
        "| --- | --- |\n"
        "| Alice | 30 |"
    )

def test_render_image():
    assert render([ImageNode(path="doc_files/image_1.png")]) == "![](doc_files/image_1.png)"

def test_nodes_separated_by_blank_line():
    nodes = [
        HeadingNode(level=1, runs=[r("Title")]),
        ParagraphNode(runs=[r("Body")]),
    ]
    assert render(nodes) == "# Title\n\nBody"
