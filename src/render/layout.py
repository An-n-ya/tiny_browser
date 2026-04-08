import tkinter
from parser.html_nodes import Element, NullableNode, Text, Node
from render import HEIGHT, WIDTH, HSTEP, VSTEP
from render.draw import DrawCommand, DrawRect, DrawText
from url import URL
from tkinter import font as tkfont
FONTS = {}
def get_font(size, weight, style):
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

type Layout = BlockLayout | DocumentLayout
type NullableLayout = None | Layout

BLOCK_ELEMENTS = [
"html", "body", "article", "section", "nav", "aside",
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
        self.children: list[BlockLayout] = []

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
        self.x, self.y = HSTEP, VSTEP 
        self.width = WIDTH - 2 * HSTEP
        child = BlockLayout(self.node, self, None)
        self.children.append(child)
        child.layout()
        self.height = child.height
        self.display_list = child.display_list

class BlockLayout:
    def __init__(self, node: NullableNode, parent: Layout, previous: NullableLayout) -> None:
        self.node = node
        self.parent = parent
        self.previous = previous
        self.is_anonymous = True if node is None else False
        self.children: list[BlockLayout] = []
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
        # assert self.x > 0
        # assert self.y > 0
        # assert self.width > 0
        return str(self.x) + "," + str(self.y) + "," + str(self.width) + "," + str(self.height)


    def serialize(self, indent=0) -> str:
        ret = " " * indent + repr(self) + '\n'
        for child in self.children:
            ret += child.serialize(indent+2)
        return ret

    def paint(self) -> list[DrawCommand]:
        cmds: list[DrawCommand] = []

        if self.layout_mode() == "inline" or self.is_anonymous:
            for x, y, word, font in self.display_list:
                cmds.append(DrawText(x, y, word, font))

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
        assert self.x > 0
        assert self.y > 0
        assert self.width > 0

        mode = self.layout_mode()
        if mode == "block" and not self.is_anonymous:
            self.layout_intermediate()
            for child in self.children:
                child.layout()
        else:
            self.cursor_x, self.cursor_y = 0, 0
            self.weight = "normal"
            self.style = "roman"
            self.size = 16
            self.line = []
            if self.is_anonymous:
                for child in self.children:
                    assert child.node is not None
                    child.x, child.y = self.cursor_x, self.cursor_y
                    self.recurse(child.node)
                    child.width = self.width
                    child.height = self.cursor_y
            else:
                assert self.node is not None
                self.recurse(self.node)
            self.flush()
            self.height = self.cursor_y

        if mode == "block" and not self.is_anonymous:
            self.height = sum([child.height for child in self.children])


    def layout_intermediate(self):
        previous = None
        text_like_node: list[BlockLayout] = []
        if self.node is None: return;
        def handle_text_node():
            nonlocal text_like_node, previous
            if len(text_like_node) == 1:
                self.children.append(text_like_node[0])
                text_like_node = []
            elif len(text_like_node) > 1:
                # create anonymous block box
                anonymous = BlockLayout(None, self, previous)
                anonymous.children.extend(text_like_node)

                text_like_node = []
                self.children.append(anonymous)
                previous = anonymous

        for child in self.node.children:
            #NOTE: child here is html node
            if isinstance(child, Element) and child.tag in NON_DISPLAY_TAG:
                continue
            if isinstance(child, Text)\
                or isinstance(child, Element) and child.tag in Text_LIKE_TAG:
                next = BlockLayout(child, self, previous)
                text_like_node.append(next)
            else:
                handle_text_node()
                next = BlockLayout(child, self, previous)
                self.children.append(next)
                previous = next
        if len(text_like_node) > 0:
            handle_text_node()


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

    def open_tag(self, tag):
        if tag == 'i':
            self.style = "italic"
        elif tag == "b":
            self.weight = "bold"
        elif tag == "small":
            self.size -= 2
        elif tag == "big":
            self.size += 4
        elif tag == "br":
            self.flush()
        elif tag == "/p":
            self.flush()
            self.cursor_y += VSTEP

    def close_tag(self, tag):
        if tag == 'i':
            self.style = "roman"
        elif tag == "b":
            self.weight = "normal"
        elif tag == "small":
            self.size += 2
        elif tag == "big":
            self.size -= 4

    def recurse(self, tree: Node):
        if isinstance(tree, Text):
            for word in tree.text.split():
                self.word(word)
        else:
            self.open_tag(tree.tag)
            for child in tree.children:
                self.recurse(child)
            self.close_tag(tree.tag)

    def word(self, word: str):
        font = get_font(self.size, self.weight, self.style)
        w = font.measure(word)
        if self.cursor_x + w > self.width:
            self.flush()
        self.line.append((self.cursor_x, word, font))
        self.cursor_x += w + font.measure(" ")


    def flush(self):
        if not self.line: return
        max_ascent = max([font.metrics("ascent") for _, _, font in self.line])
        baseline = self.cursor_y + 1.25 * max_ascent
        for rel_x, word, font in self.line:
            x = self.x + rel_x
            y = self.y + baseline - font.metrics("ascent")
            self.display_list.append((x, y, word, font))
        max_descent = max([font.metrics("descent") for _, _, font in self.line])
        self.cursor_y = baseline + 1.25 * max_descent
        self.cursor_x = 0
        self.line = []

