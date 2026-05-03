# Word to Markdown Converter — Design Spec

**Date:** 2026-05-03
**Status:** Approved

## Overview

A local Python CLI tool that converts Word (`.docx`) files to well-structured Markdown. On launch it presents a numbered menu of supported document types; the user selects a type, provides a file path, and receives a `.md` file plus a media folder next to the input file.

Only **project documentation** is implemented in the initial version. The architecture is designed so adding new doc types requires only a new file under `converter/types/` and a registration entry.

## Project Structure

```
word_to_md/
├── convert.py                          # entry point, interactive prompt
├── converter/
│   ├── __init__.py
│   ├── doc_types.py                    # registry: name → handler class
│   ├── parser.py                       # walks python-docx document, builds intermediate node list
│   ├── media.py                        # extracts images, saves to <name>_files/
│   ├── renderer.py                     # renders node list → Markdown string
│   └── types/
│       ├── __init__.py
│       └── project_documentation.py   # style map + type-specific rules
└── requirements.txt
```

## Runtime Flow

1. `convert.py` displays numbered doc-type menu → user selects
2. Prompts for `.docx` file path (re-prompts on invalid input)
3. Delegates to the selected handler: `parser.py` → `media.py` → `renderer.py`
4. Writes `<doc_name>.md` and (if images present) `<doc_name>_files/` next to the input file

## Parsing & Style Mapping

The parser walks the `python-docx` document body in order and produces a flat list of typed dataclass nodes. The renderer consumes this list to produce the final Markdown string.

### Paragraph styles (project documentation)

| Word style           | Markdown         |
|----------------------|------------------|
| Heading 1–6          | `#` – `######`   |
| Normal / Body Text   | plain paragraph  |
| List Bullet          | `- item`         |
| List Number          | `1. item`        |
| Quote / Block Text   | `> blockquote`   |
| Code / Preformatted  | fenced code block|

Unrecognised styles fall back to plain paragraph — no crash, no data loss.

### Inline run formatting

| Word property  | Markdown      |
|----------------|---------------|
| Bold           | `**text**`    |
| Italic         | `*text*`      |
| Bold + italic  | `***text***`  |
| Underline      | ignored       |
| Hyperlink      | `[text](url)` |

### Tables

Rendered as GFM pipe tables. The first row is used as the header row (treated as header if it carries a Word header row style, otherwise promoted by default).

### Images

Extracted via the part relationship API and saved as `image_1.png`, `image_2.png`, … into `<doc_name>_files/`. Referenced in Markdown as `![](doc_name_files/image_N.png)`. The media folder is only created when the document contains at least one image.

## Error Handling

| Condition | Behaviour |
|---|---|
| File not found | Clear message, re-prompt |
| Not a `.docx` file | Message, re-prompt |
| Corrupted/unreadable file | Catch `BadZipFile`, print error, exit |
| Output file already exists | Prompt: overwrite / auto-rename (`_1`, `_2`, …) / cancel |

## Dependencies

```
python-docx
```

No other third-party dependencies.

## Extension Points

- **New doc type:** create `converter/types/<type_name>.py` with a style map, register in `converter/doc_types.py`. No changes to the core pipeline.
- **New inline formatting:** add a handler in `parser.py`'s run-processing logic.
- **New block element:** add a node dataclass in `parser.py` and a render case in `renderer.py`.
