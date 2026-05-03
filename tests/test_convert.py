import sys
from pathlib import Path
import pytest
from convert import prompt_doc_type, resolve_output_path

def test_prompt_doc_type_valid(monkeypatch):
    monkeypatch.setattr('builtins.input', lambda _: '1')
    assert prompt_doc_type() == "Project Documentation"

def test_prompt_doc_type_retries_on_invalid(monkeypatch):
    responses = iter(['0', 'abc', '1'])
    monkeypatch.setattr('builtins.input', lambda _: next(responses))
    assert prompt_doc_type() == "Project Documentation"

def test_resolve_output_no_conflict(tmp_path):
    out = tmp_path / "output.md"
    assert resolve_output_path(out) == out

def test_resolve_output_overwrite(tmp_path, monkeypatch):
    out = tmp_path / "output.md"
    out.write_text("existing")
    monkeypatch.setattr('builtins.input', lambda _: '1')
    assert resolve_output_path(out) == out

def test_resolve_output_autonaming(tmp_path, monkeypatch):
    out = tmp_path / "output.md"
    out.write_text("existing")
    monkeypatch.setattr('builtins.input', lambda _: '2')
    assert resolve_output_path(out) == tmp_path / "output_1.md"

def test_resolve_output_cancel(tmp_path, monkeypatch):
    out = tmp_path / "output.md"
    out.write_text("existing")
    monkeypatch.setattr('builtins.input', lambda _: '3')
    with pytest.raises(SystemExit):
        resolve_output_path(out)
