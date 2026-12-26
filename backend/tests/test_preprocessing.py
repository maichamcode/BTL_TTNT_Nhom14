"""Test 3 — Preprocessing deterministic (AGENTS.md #6, #22)."""
from __future__ import annotations

from app.ml.preprocessing import preprocess_text


def test_lowercase() -> None:
    assert preprocess_text("Hello World") == "hello world"


def test_remove_html() -> None:
    raw = "<html><body> Click <b>here</b> now </body></html>"
    assert "<" not in preprocess_text(raw)
    assert "click here now" in preprocess_text(raw)


def test_normalize_url_keeps_signal() -> None:
    result = preprocess_text("Visit http://example.com/win and www.spamsite.net now")
    assert "<url>" in result
    assert "http://" not in result


def test_normalize_email_keeps_signal() -> None:
    result = preprocess_text("Contact winner@example.com today")
    assert "<email>" in result
    assert "winner@" not in result


def test_keeps_numbers_and_currency() -> None:
    result = preprocess_text("WIN $1000000 FREE 12345")
    assert "$1000000" in result
    assert "12345" in result


def test_collapses_whitespace() -> None:
    result = preprocess_text("a    b\n\t  c")
    assert result.count(" ") == 2
    assert result == "a b c"


def test_none_becomes_empty() -> None:
    assert preprocess_text(None) == ""


def test_deterministic() -> None:
    raw = "  <div>GET FREE {email} NOW!!!  </div>  "
    assert preprocess_text(raw) == preprocess_text(raw)