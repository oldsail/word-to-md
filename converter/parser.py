from docx.oxml.ns import qn
from converter.nodes import (
    RunNode, HeadingNode, ParagraphNode, ListItemNode,
    BlockquoteNode, CodeBlockNode, TableNode, ImageNode,
)

_R_EMBED = (
    '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed'
)
_R_ID = (
    '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
)


def parse_runs(para, part_rels: dict) -> list:
    runs = []
    for child in para._p:
        local = child.tag.split('}')[-1] if '}' in child.tag else child.tag
        if local == 'r':
            _append_run(child, url=None, runs=runs)
        elif local == 'hyperlink':
            rid = child.get(_R_ID)
            url = part_rels[rid].target_ref if rid and rid in part_rels else None
            for r_elem in child.findall(qn('w:r')):
                _append_run(r_elem, url=url, runs=runs)
    return runs


def _append_run(r_elem, url, runs: list):
    texts = r_elem.findall(qn('w:t'))
    text = ''.join(t.text or '' for t in texts)
    if not text:
        return
    rpr = r_elem.find(qn('w:rPr'))
    bold = rpr is not None and rpr.find(qn('w:b')) is not None
    italic = rpr is not None and rpr.find(qn('w:i')) is not None
    runs.append(RunNode(text=text, bold=bold, italic=italic, url=url))
