from converter.doc_types import DOC_TYPES
from converter.types.project_documentation import STYLE_MAP

def test_has_project_documentation():
    assert "Project Documentation" in DOC_TYPES

def test_maps_to_correct_style_map():
    assert DOC_TYPES["Project Documentation"] is STYLE_MAP
