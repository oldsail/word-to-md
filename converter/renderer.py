from converter.nodes import (
    HeadingNode, ParagraphNode, ListItemNode,
    BlockquoteNode, CodeBlockNode, TableNode, ImageNode,
)


def render_runs(runs) -> str:
    result = ""
    for run in runs:
        text = run.text
        if run.bold and run.italic:
            text = f"***{text}***"
        elif run.bold:
            text = f"**{text}**"
        elif run.italic:
            text = f"*{text}*"
        if run.url:
            text = f"[{text}]({run.url})"
        result += text
    return result


def _render_table(node: TableNode) -> str:
    if not node.rows:
        return ""
    rows = [[render_runs(cell) for cell in row] for row in node.rows]
    col_count = max(len(row) for row in rows)

    def pad(row):
        return row + [""] * (col_count - len(row))

    def fmt(cells):
        return "| " + " | ".join(cells) + " |"

    lines = [fmt(pad(rows[0])), fmt(["---"] * col_count)]
    lines += [fmt(pad(row)) for row in rows[1:]]
    return "\n".join(lines)


def render(nodes) -> str:
    parts = []
    for node in nodes:
        if isinstance(node, HeadingNode):
            parts.append(f"{'#' * node.level} {render_runs(node.runs)}")
        elif isinstance(node, ParagraphNode):
            text = render_runs(node.runs)
            if text:
                parts.append(text)
        elif isinstance(node, ListItemNode):
            prefix = "1." if node.ordered else "-"
            parts.append(f"{prefix} {render_runs(node.runs)}")
        elif isinstance(node, BlockquoteNode):
            parts.append(f"> {render_runs(node.runs)}")
        elif isinstance(node, CodeBlockNode):
            parts.append(f"```\n{node.text}\n```")
        elif isinstance(node, TableNode):
            parts.append(_render_table(node))
        elif isinstance(node, ImageNode):
            parts.append(f"![]({node.path})")
    return "\n\n".join(parts)
