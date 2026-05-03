import io
from pathlib import Path
from docx import Document
from converter.media import extract_images

MINIMAL_PNG = (
    b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
    b'\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0'
    b'\x00\x00\x03\x01\x01\x00\xc9\xfe\x92\xef\x00\x00\x00\x00IEND\xaeB`\x82'
)
MINIMAL_PNG_2 = (
    b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
    b'\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc``\xf8\x0f'
    b'\x00\x01\x03\x01\x00\x08\x89\xc2\xec\x00\x00\x00\x00IEND\xaeB`\x82'
)

def test_extract_single_image(tmp_path):
    doc = Document()
    doc.add_picture(io.BytesIO(MINIMAL_PNG))
    rid_to_path = extract_images(doc, tmp_path)
    assert len(rid_to_path) == 1
    saved = list(rid_to_path.values())[0]
    assert saved.exists()
    assert saved.stat().st_size > 0

def test_extract_image_extension(tmp_path):
    doc = Document()
    doc.add_picture(io.BytesIO(MINIMAL_PNG))
    rid_to_path = extract_images(doc, tmp_path)
    saved = list(rid_to_path.values())[0]
    assert saved.suffix in ('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.wmf', '.emf')

def test_no_images_returns_empty(tmp_path):
    doc = Document()
    doc.add_paragraph("No images here")
    rid_to_path = extract_images(doc, tmp_path)
    assert rid_to_path == {}

def test_extract_multiple_images(tmp_path):
    doc = Document()
    doc.add_picture(io.BytesIO(MINIMAL_PNG))
    doc.add_picture(io.BytesIO(MINIMAL_PNG_2))
    rid_to_path = extract_images(doc, tmp_path)
    assert len(rid_to_path) == 2
    paths = list(rid_to_path.values())
    assert paths[0] != paths[1]
