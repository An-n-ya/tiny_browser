import tkinter

from parser.html_nodes import Element, NullableNode, Text, Node
from render import HEIGHT, WIDTH
from render.draw import DrawCommand, DrawRect, DrawText
from url import URL
from tkinter import font as tkfont
FONTS = {}
def get_font(size, weight, style) -> tkfont.Font:
    key = (size, weight, style)
    if key not in FONTS:
        font = tkfont.Font(
            size=size,
            weight=weight,
            slant=style
        )
        label = tkinter.Label(font=font)
        FONTS[key] = (font, label)
    return FONTS[key][0]

type Layout = BlockLayout | DocumentLayout | LineLayout | TextLayout
type NullableLayout = None | Layout

BLOCK_ELEMENTS = [
"", "body", "article", "section", "nav", "aside",
"h1", "h2", "h3", "h4", "h5", "h6", "hgroup", "header",
"footer", "address", "p", "hr", "pre", "blockquote",
"ol", "ul", "menu", "li", "dl", "dt", "dd", "figure",
"figcaption", "main", "div", "table", "form", "fieldset",
"legend", "details", "summary"
]
NON_DISPLAY_TAG = {"head", "script", "style", "title", "link"}
Text_LIKE_TAG = {"i", "b", "big", "small"}

def paint_tree(layout_object:Layout, draw_cmds:list[DrawCommand]):
    draw_cmds.extend(layout_object.paint())
    for child in layout_object.children:
        paint_tree(child, draw_cmds)


class DocumentLayout:
    def __init__(self, node: Node) -> None:
        self.node = node
        self.parent = None
        self.children: list[Layout] = []

    def __repr__(self) -> str:
        return "Document"

    def paint(self) -> list:
        return []

    def serialize(self, indent=0) -> str:
        ret = " " * indent + repr(self) + '\n'
        for child in self.children:
            ret += child.serialize(indent+2)
        return ret

    def layout(self):
        self.x, self.y = 0, 0 
        self.width = WIDTH
        child = BlockLayout(self.node, self, None)
        self.children.append(child)
        child.layout()
        self.height = HEIGHT
        self.display_list = child.display_list

class LineLayout:
    def __init__(self, node: NullableNode, parent: Layout, previous: NullableLayout) -> None:
        self.children: list[TextLayout] = []
        self.node = node
        self.parent = parent
        self.previous = previous
    def paint(self) -> list:
        return []
    def layout(self):
        self.width = self.parent.width
        self.x = self.parent.x
        if self.previous:
            # assert isinstance(self.previous, LineLayout)
            self.y = self.previous.y + self.previous.height
        else:
            # assert not isinstance(self.parent, TextLayout)
            self.y = self.parent.y

        for word in self.children:
            word.layout()
        max_ascent = max([word.font.metrics("ascent") for word in self.children])
        baseline = self.y + 1.25 * max_ascent
        for word in self.children:
            word.y = baseline - word.font.metrics("ascent")
        max_descent = max([word.font.metrics("descent") for word in self.children])
        self.height = 1.25 * (max_ascent + max_descent)

    def serialize(self, indent=0) -> str:
        ret = " " * indent + repr(self) + '\n'
        for child in self.children:
            ret += child.serialize(indent+2)
        return ret

    def __repr__(self) -> str:
        node_tag = ""
        if isinstance(self.node, Text):
            node_tag = "Text"
        elif isinstance(self.node, Element):
            node_tag = self.node.tag
        else:
            node_tag = "Anonymous"
        return "LineLayout" + "[" + node_tag + "|" + self.size_str() + "]"
    def size_str(self) -> str:
        # assert self.x >= 0
        # assert self.y >= 0
        # assert self.width >= 0
        return str(self.x) + "," + str(self.y) + "," + str(self.width) + "," + str(self.height)




class TextLayout:
    def __init__(self, node: Node, word: str, parent: Layout, previous: NullableLayout) -> None:
        self.children = []
        self.node = node
        self.parent = parent
        self.previous = previous
        self.word = word
        weight = self.node.style["font-weight"]
        style = self.node.style["font-style"]
        if style == "normal": style = "roman"
        size = int(float(self.node.style["font-size"][:-2]) * 0.75)
        self.font = get_font(size, weight, style)
        self.width = self.font.measure(self.word)
    def paint(self) -> list:
        color = self.node.style["color"]
        return [DrawText(self.x, self.y, self.word, self.font, color)]
    def layout(self):
        if self.previous:
            space = self.font.measure(" ")
            self.x = self.previous.x + space + self.previous.width
        else:
            self.x = self.parent.x
        self.y = .0 
        self.height = self.font.metrics("linespace")

    def serialize(self, indent=0) -> str:
        ret = " " * indent + repr(self) + '\n'
        for child in self.children:
            ret += child.serialize(indent+2)
        return ret

    def size_str(self) -> str:
        # assert self.x >= 0
        # assert self.y >= 0
        # assert self.width >= 0
        return str(self.x) + "," + str(self.y) + "," + str(self.width) + "," + str(self.height)

    def __repr__(self) -> str:
        return "TextLayout" + "[" + self.word + "|" + self.size_str() + "]"

class BlockLayout:
    def __init__(self, node: NullableNode, parent: Layout, previous: NullableLayout) -> None:
        self.node = node
        self.parent = parent
        self.previous = previous
        self.is_anonymous = True if node is None else False
        self.children: list[Layout] = []
        self.display_list = []
        self.x, self.y = -1, -1
        self.width, self.height = -1, -1

    def __repr__(self) -> str:
        node_tag = ""
        if isinstance(self.node, Text):
            node_tag = "Text"
        elif isinstance(self.node, Element):
            node_tag = self.node.tag
        else:
            node_tag = "Anonymous"
        return self.layout_mode() + "[" + node_tag + "|" + self.size_str() + "]"

    def size_str(self) -> str:
        # assert self.x >= 0
        # assert self.y >= 0
        # assert self.width >= 0
        return str(self.x) + "," + str(self.y) + "," + str(self.width) + "," + str(self.height)


    def serialize(self, indent=0) -> str:
        ret = " " * indent + repr(self) + '\n'
        for child in self.children:
            ret += child.serialize(indent+2)
        return ret

    def paint(self) -> list[DrawCommand]:
        cmds: list[DrawCommand] = []

        if self.layout_mode() == "inline" or self.is_anonymous:
            for x, y, word, font, color in self.display_list:
                cmds.append(DrawText(x, y, word, font, color))

        if isinstance(self.node, Element) and self.node.tag == "pre":
            x2, y2 = self.x + self.width, self.y + self.height
            cmds.append(DrawRect(self.x, self.y, x2, y2, "gray"))

        if self.node is not None:
            bgcolor = self.node.style.get("background-color", "transparent")
            if bgcolor != "transparent":
                x2, y2 = self.x + self.width, self.y + self.height
                rect = DrawRect(self.x, self.y, x2, y2, bgcolor)
                cmds.append(rect)

        return cmds

    def layout(self):
        self.x = self.parent.x
        self.width = self.parent.width
        if self.previous:
            self.y = self.previous.y + self.previous.height
        else:
            self.y = self.parent.y
        # assert self.x >= 0
        # assert self.y >= 0
        # assert self.width >= 0

        if isinstance(self.node, Element) and self.node.tag == "br":
            print("[br]", self.previous)

        mode = self.layout_mode()
        if mode == "block" and not self.is_anonymous:
            self.layout_intermediate()
        else:
            self.cursor_x = 0
            self.line = []
            if self.is_anonymous:
                for child in self.children:
                    # assert child.node is not None
                    if child.node is None: continue
                    # child.x, child.y = self.cursor_x, self.cursor_y
                    self.recurse(child.node)
                    # child.width = self.width
                    # child.height = self.cursor_y
            else:
                assert self.node is not None
                self.new_line()
                self.recurse(self.node)

        for child in self.children:
            child.layout()
        self.height = sum([child.height for child in self.children])


    def layout_intermediate(self):
        previous = None
        if self.node is None: return;

        for child in self.node.children:
            #NOTE: child here is html node
            if isinstance(child, Element) and child.tag in NON_DISPLAY_TAG:
                continue
            next = BlockLayout(child, self, previous)
            self.children.append(next)
            previous = next


    def layout_mode(self) -> str:
        if isinstance(self.node, Text):
            return "inline"
        if self.node is None:
            # Anonymous
            return "block"
        elif self.node.tag in BLOCK_ELEMENTS:
            return "block"
        elif any([child.tag in BLOCK_ELEMENTS\
                for child in self.node.children if isinstance(child, Element)]):
            return "block"
        elif self.node.children:            
            return "inline"
        else:
            return "block"


    def recurse(self, node: Node):
        if isinstance(node, Text):
            for word in node.text.split():
                self.word(node, word)
        else:
            if node.tag == "br":
                self.new_line()
            for child in node.children:
                self.recurse(child)

    def word(self, node: Node, word: str):
        line = self.children[-1]
        previous_word = line.children[-1] if line.children else None
        if not isinstance(line, LineLayout): return
        text = TextLayout(node, word, line, previous_word)
        space = text.font.measure(" ")
        if self.cursor_x + space + text.width > self.width:
            self.new_line()
        else: self.cursor_x += text.width + space
        line = self.children[-1]
        previous_word = line.children[-1] if line.children else None
        text.parent = line
        text.previous = previous_word
        line.children.append(text)

    def new_line(self):
        self.cursor_x = 0
        last_line = self.children[-1] if self.children else None
        new_line = LineLayout(self.node, self, last_line)
        self.children.append(new_line)



