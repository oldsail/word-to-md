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


def get_image_rids(para) -> list:
    blips = para._element.findall('.//' + qn('a:blip'))
    return [b.get(_R_EMBED) for b in blips if b.get(_R_EMBED)]


def parse_paragraph(para, style_map: dict, rid_to_path: dict, part_rels: dict = None) -> list:
    image_rids = get_image_rids(para)
    if image_rids:
        return [
            ImageNode(path=rid_to_path[rid])
            for rid in image_rids
            if rid in rid_to_path
        ]

    style_name = para.style.name if para.style else "Normal"
    info = style_map.get(style_name, {"type": "paragraph"})
    node_type = info["type"]

    if node_type == "code":
        return [CodeBlockNode(text=para.text)] if para.text else []

    rels = part_rels if part_rels is not None else {}
    runs = parse_runs(para, rels)

    if not runs:
        return []

    if node_type == "heading":
        return [HeadingNode(level=info["level"], runs=runs)]
    if node_type == "list_item":
        return [ListItemNode(ordered=info["ordered"], runs=runs)]
    if node_type == "blockquote":
        return [BlockquoteNode(runs=runs)]
    return [ParagraphNode(runs=runs)]


def parse_table(table) -> TableNode:
    rows = []
    for row in table.rows:
        cells = []
        for cell in row.cells:
            cell_runs = []
            for para in cell.paragraphs:
                cell_runs.extend(parse_runs(para, {}))
            cells.append(cell_runs)
        rows.append(cells)
    return TableNode(rows=rows)


def parse_document(doc, style_map: dict, rid_to_path: dict) -> list:
    nodes = []
    para_index = 0
    table_index = 0

    for child in doc.element.body:
        local = child.tag.split('}')[-1] if '}' in child.tag else child.tag
        if local == 'p':
            para = doc.paragraphs[para_index]
            nodes.extend(
                parse_paragraph(para, style_map, rid_to_path, doc.part.rels)
            )
            para_index += 1
        elif local == 'tbl':
            nodes.append(parse_table(doc.tables[table_index]))
            table_index += 1
    return nodes
