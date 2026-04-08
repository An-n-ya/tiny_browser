from parser.css import CSSParser

from pathlib import Path


STYLE_SCRIPT="""
    body article div {
        display: block;
        background-color: cyan;
    }
"""
MALFORMED_STYLE_SCRIPT="""
    display: block,,,;
    background-color: cyan;
"""

def test_css_parser():
    parser = CSSParser(STYLE_SCRIPT)
    rules = parser.parse()
    assert len(rules) == 1
    sel, pairs = rules[0].selector, rules[0].body
    assert f"{sel}" == "body article div"
    assert "display" in pairs.keys()
    assert "background-color" in pairs.keys()
    assert pairs["display"] == "block"
    assert pairs["background-color"] == "cyan"

def test_css_parser_with_malformed_style():
    parser = CSSParser(MALFORMED_STYLE_SCRIPT)
    pairs = parser.body()
    assert "display" in pairs.keys()
    assert "background-color" in pairs.keys()
    assert pairs["display"] == "block"
    assert pairs["background-color"] == "cyan"
