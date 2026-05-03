import sys
from pathlib import Path
from zipfile import BadZipFile

from converter.doc_types import DOC_TYPES
from converter.media import extract_images
from converter.parser import parse_document
from converter.renderer import render


def prompt_doc_type() -> str:
    types = list(DOC_TYPES.keys())
    print("\nSelect document type:")
    for i, name in enumerate(types, 1):
        print(f"  {i}. {name}")
    while True:
        choice = input("\nEnter number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(types):
            return types[int(choice) - 1]
        print(f"Please enter a number between 1 and {len(types)}.")


def prompt_file_path() -> Path:
    while True:
        path_str = input("\nEnter path to .docx file: ").strip()
        path = Path(path_str).expanduser().resolve()
        if not path.exists():
            print(f"File not found: {path}")
            continue
        if path.suffix.lower() != ".docx":
            print(f"Not a .docx file: {path}")
            continue
        return path


def resolve_output_path(base: Path) -> Path:
    if not base.exists():
        return base
    print(f"\n{base} already exists.")
    print("  1. Overwrite")
    print("  2. Auto-rename")
    print("  3. Cancel")
    while True:
        choice = input("Choice: ").strip()
        if choice == "1":
            return base
        if choice == "2":
            counter = 1
            while True:
                candidate = base.with_stem(f"{base.stem}_{counter}")
                if not candidate.exists():
                    return candidate
                counter += 1
        if choice == "3":
            sys.exit(0)
        print("Enter 1, 2, or 3.")


def main():
    from docx import Document
    from docx.opc.exceptions import PackageNotFoundError

    doc_type_name = prompt_doc_type()
    style_map = DOC_TYPES[doc_type_name]

    docx_path = prompt_file_path()

    try:
        doc = Document(str(docx_path))
    except (BadZipFile, PackageNotFoundError):
        print(f"Could not read {docx_path}. The file may be corrupted.")
        sys.exit(1)

    output_md = resolve_output_path(docx_path.with_suffix(".md"))
    media_dir = docx_path.parent / f"{docx_path.stem}_files"

    rid_to_path: dict = {}
    has_images = any("image" in rel.reltype for rel in doc.part.rels.values())
    if has_images:
        media_dir.mkdir(exist_ok=True)
        raw = extract_images(doc, media_dir)
        rid_to_path = {
            rid: str(path.relative_to(docx_path.parent))
            for rid, path in raw.items()
        }

    nodes = parse_document(doc, style_map, rid_to_path)
    markdown = render(nodes)
    output_md.write_text(markdown, encoding="utf-8")

    print(f"\nConverted: {output_md}")
    if rid_to_path:
        print(f"Media saved to: {media_dir}")


if __name__ == "__main__":
    main()
