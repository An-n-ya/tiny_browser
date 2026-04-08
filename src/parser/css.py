from parser.html_nodes import Element, Node

type Selector = TagSelector | DescendantSelector

INHERITED_PROPERTIES = {
    "font-size": "20px",
    "font-style": "normal",
    "font-weight": "normal",
    "color": "black"
}

class Rule:
    def __init__(self, selector: Selector, body: dict[str, str]) -> None:
        self.selector = selector
        self.body = body

class CSSParser:
    def __init__(self, s: str) -> None:
        self.s:str = s
        self.i:int = 0

    def whitespace(self) -> None:
        while self.i < len(self.s) and self.s[self.i].isspace():
            self.i += 1

    def word(self) -> str:
        start = self.i
        while self.i < len(self.s):
            if self.s[self.i].isalnum() or self.s[self.i] in "#-.%":
                self.i += 1
            else:
                break
        if not (self.i > start):
            raise Exception("Parsing word error")
        return self.s[start:self.i]

    def literal(self, literal: str) -> None:
        if not (self.i < len(self.s) and self.s[self.i] == literal):
            raise Exception("Parsing literal error")
        self.i += 1

    def pair(self) -> tuple[str, str]:
        prop = self.word()
        self.whitespace()
        self.literal(":")
        self.whitespace()
        val = self.word()
        return prop.casefold(), val

    def body(self) -> dict[str, str]:
        pairs = {}
        self.whitespace()
        while self.i < len(self.s) and self.s[self.i] != "}":
            try:
                prop, val = self.pair()
                pairs[prop] = val
                self.whitespace()
                self.literal(";")
                self.whitespace()
            except Exception:
                why = self.ignore_until([";", "}"])
                if why == ";":
                    self.literal(";")
                    self.whitespace()
                else:
                    break
        return pairs

    def ignore_until(self, chars: list[str]) -> None | str:
        while self.i < len(self.s):
            if self.s[self.i] in chars:
                return self.s[self.i]
            else:
                self.i += 1
        return None

    def selector(self) -> Selector:
        out = TagSelector(self.word().casefold())
        self.whitespace()
        while self.i < len(self.s) and self.s[self.i] != "{":
            tag = self.word().casefold()
            descendant = TagSelector(tag)
            out = DescendantSelector(out, descendant)
            self.whitespace()
        return out

    def parse(self) -> list[Rule]:
        rules:list[Rule] = []
        while self.i < len(self.s):
            try:
                self.whitespace()
                selector = self.selector()
                self.literal("{")
                self.whitespace()
                body = self.body()
                self.literal("}")
                rules.append(Rule(selector, body))
            except Exception:
                why = self.ignore_until(["}"])
                if why == "}":
                    self.literal("}")
                    self.whitespace()
                else:
                    break
        return rules



class TagSelector:
    def __init__(self, tag: str) -> None:
        self.tag = tag
        self.priority = 1

    def __repr__(self) -> str:
        return self.tag

    def matches(self, node: Node) -> bool:
        return isinstance(node, Element) and self.tag == node.tag

class DescendantSelector:
    def __init__(self, ancestor: Selector, descendant: TagSelector) -> None:
        self.ancestor = ancestor
        self.descendant = descendant
        self.priority = ancestor.priority + descendant.priority

    def __repr__(self) -> str:
        return f"{self.ancestor} {self.descendant}"

    def matches(self, node: Node) -> bool:
        if not self.descendant.matches(node): return False
        while node.parent:
            if self.ancestor.matches(node.parent): return True
            node = node.parent
        return False


