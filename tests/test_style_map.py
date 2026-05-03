from converter.types.project_documentation import STYLE_MAP

def test_headings_present():
    for level in range(1, 7):
        key = f"Heading {level}"
        assert key in STYLE_MAP, f"Missing: {key}"
        assert STYLE_MAP[key]["type"] == "heading"
        assert STYLE_MAP[key]["level"] == level

def test_list_bullet():
    assert STYLE_MAP["List Bullet"]["type"] == "list_item"
    assert STYLE_MAP["List Bullet"]["ordered"] is False

def test_list_number():
    assert STYLE_MAP["List Number"]["type"] == "list_item"
    assert STYLE_MAP["List Number"]["ordered"] is True

def test_paragraph_styles():
    assert STYLE_MAP["Normal"]["type"] == "paragraph"
    assert STYLE_MAP["Body Text"]["type"] == "paragraph"

def test_blockquote_style():
    assert STYLE_MAP["Quote"]["type"] == "blockquote"

def test_code_style():
    assert STYLE_MAP["Code"]["type"] == "code"
