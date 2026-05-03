from pathlib import Path


def extract_images(doc, output_dir: Path) -> dict:
    result = {}
    counter = 1
    for rid, rel in doc.part.rels.items():
        if "image" not in rel.reltype:
            continue
        ext = Path(rel.target_ref).suffix or '.png'
        dest = output_dir / f"image_{counter}{ext}"
        dest.write_bytes(rel.target_part.blob)
        result[rid] = dest
        counter += 1
    return result
