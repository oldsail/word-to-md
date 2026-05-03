from __future__ import annotations
from dataclasses import dataclass


@dataclass
class RunNode:
    text: str
    bold: bool
    italic: bool
    url: str | None


@dataclass
class HeadingNode:
    level: int
    runs: list


@dataclass
class ParagraphNode:
    runs: list


@dataclass
class ListItemNode:
    ordered: bool
    runs: list


@dataclass
class BlockquoteNode:
    runs: list


@dataclass
class CodeBlockNode:
    text: str


@dataclass
class TableNode:
    rows: list  # list[list[list[RunNode]]] — rows → cells → runs


@dataclass
class ImageNode:
    path: str
