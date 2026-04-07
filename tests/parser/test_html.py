from parser.html import HTMLParser, serialize_tree

import pytest
from pathlib import Path

# 定位基础目录
CURRENT_DIR = Path(__file__).parent
TESTCASE_DIR = CURRENT_DIR / "testcase"
EXPECT_DIR = CURRENT_DIR / "expect"

html_files = list(TESTCASE_DIR.glob("*.html"))

@pytest.mark.parametrize("html_path", html_files, ids=lambda p: p.name)
def test_html_parser(html_path: Path):
    expect_path = EXPECT_DIR / f"{html_path.stem}.txt"
    assert expect_path.exists(), f"cannot find expect file: {expect_path}"
    body = html_path.read_text(encoding="utf-8")
    expect = expect_path.read_text(encoding="utf-8")
    nodes = HTMLParser(body).parse()
    s = serialize_tree(nodes)
    assert s == expect, f"expect:\n{expect}, got:\n{s}"
