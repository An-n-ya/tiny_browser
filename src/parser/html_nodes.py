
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
    def name(self) -> str:
        return "text"

class Element:
    def __init__(self, tag: str, attributes: dict[str, str], parent: NullableNode) -> None:
        self.tag = tag
        self.children = []
        self.attributes = attributes
        self.parent = parent
        self.style = {}
    def __repr__(self) -> str:
        return "<" + self.tag + ">"
    def name(self) -> str:
        return self.__repr__()
