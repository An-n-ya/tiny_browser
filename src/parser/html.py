from parser.css import CSSParser


type Node = Text | Element
type NullableNode = Node | None


class Text:
    def __init__(self, text: str, parent: NullableNode) -> None:
        self.text = text
        self.children = []
        self.parent = parent
        self.style = {}
    def __repr__(self) -> str:
        return repr(self.text)

class Element:
    def __init__(self, tag: str, attributes: dict[str, str], parent: NullableNode) -> None:
        self.tag = tag
        self.children = []
        self.attributes = attributes
        self.parent = parent
        self.style = {}
    def __repr__(self) -> str:
        return "<" + self.tag + ">"

def serialize_tree(node: Node, indent=0) -> str:
    ret = " " * indent + repr(node) + '\n'
    for child in node.children:
        ret += serialize_tree(child, indent+2)
    return ret

def style(node: Node):
    if isinstance(node, Element): 
        if "style" in node.attributes:
            pairs = CSSParser(node.attributes["style"]).body()
            print("style ", node.tag, "  pairs:", pairs)
            for property, value in pairs.items():
                node.style[property] = value
        for child in node.children:
            style(child)

class HTMLParser:
    SELF_CLOSING_TAGS = [
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr",
    ]
    HEAD_TAGS = [
        "base", "basefont", "bgsound", "noscript",
        "link", "meta", "title", "style", "script",
    ]
    def __init__(self, body: str) -> None:
        self.body = body
        self.unfinished:list[Node] = []

    def parse(self) -> Node:
        text = ""
        in_tag = False
        for c in self.body:
            if c == "<":
                in_tag = True
                if text: self.add_text(text)
                text = ""
            elif c == ">":
                in_tag = False
                if text: self.add_tag(text)
                text = ""
            else:
                text += c
        if not in_tag and text:
            self.add_text(text)
        return self.finish()

    def get_attributes(self, text: str) -> tuple[str, dict[str, str]]:
        parts = text.split()
        tag = parts[0].casefold()
        attributes = {}
        for attrpair in parts[1:]:
            if "=" in attrpair:
                key, value = attrpair.split("=", 1)
                if len(value) > 2 and value[0] in ["'", "\""]:
                    value = value[1:-1]
                attributes[key.casefold()] = value
            else:
                attributes[attrpair.casefold()] = ""
        return tag, attributes

    def add_text(self, text: str) -> None:
        if text.isspace(): return
        self.implicit_tags(None)
        parent = self.unfinished[-1]
        node = Text(text, parent)
        parent.children.append(node)

    def add_tag(self, tag: str) -> None:
        tag, attributes = self.get_attributes(tag)
        if tag.startswith("!"): return
        self.implicit_tags(tag)
        if tag.startswith("/"):
            if len(self.unfinished) == 1: return
            node = self.unfinished.pop()
            parent = self.unfinished[-1]
            parent.children.append(node)
        elif tag in self.SELF_CLOSING_TAGS:
            parent = self.unfinished[-1]
            node = Element(tag, attributes, parent)
            parent.children.append(node)
        else:
            parent = self.unfinished[-1] if self.unfinished else None
            node = Element(tag, attributes, parent)
            self.unfinished.append(node)

    def finish(self) -> Node:
        if not self.unfinished:
            self.implicit_tags(None)
        while len(self.unfinished) > 1:
            node = self.unfinished.pop()
            parent = self.unfinished[-1]
            parent.children.append(node)
        return self.unfinished.pop()

    def implicit_tags(self, tag: str | None) -> None:
        while True:
            open_tags = [node.tag for node in self.unfinished if isinstance(node, Element)]
            if open_tags == [] and tag != "html":
                self.add_tag("html")
            elif open_tags == ["html"] and tag not in ["head", "body", "/html"]:
                if tag in self.HEAD_TAGS:
                    self.add_tag("head")
                else:
                    self.add_tag("body")
            elif open_tags == ["html", "head"] and tag not in ["/head"] + self.HEAD_TAGS:
                self.add_tag("/head")
            else:
                break


