import tkinter
from parser.css import CSSParser, Rule
from parser.html_nodes import Node, Text
from parser.html import HTMLParser, serialize_tree 
from parser.html import Element
from parser.html import style
from render.draw import DrawCommand
from render.layout import DocumentLayout, Layout, paint_tree
from url import URL
from tkinter import font as tkfont
from render import HEIGHT, WIDTH, SCROLL_STEP, VSTEP

DEFAULT_STYLE_SHEET = CSSParser(open("browser.css").read()).parse()

class tkBrowser:
    def __init__(self) -> None:
        self.window = tkinter.Tk()
        self.canvas = tkinter.Canvas(
            self.window,
            bg="white",
            width=WIDTH,
            height=HEIGHT
        )
        self.url = None
        self.canvas.pack()
        families = tkfont.families()
        cjk = [f for f in families if any(k in f for k in ["WenQuanYi", "lxgw", "LXGW", "cjk", "CJK", "Hei", "Song"])]
        print(cjk)

        self.scroll = 0
        self.window.bind_all("<Button-1>", self.click_handler)
        self.window.bind_all("<Down>", self.scrolldown_handler)
        self.window.bind_all("<Up>", self.scrollup_handler)

    def scrollup_handler(self, e):
        self.scroll -= SCROLL_STEP
        if self.scroll < 0:
            self.scroll = 0
        self.draw()

    def scrolldown_handler(self, e):
        max_y = max(self.document.height + 2 * VSTEP - HEIGHT, 0)
        self.scroll = min(self.scroll + SCROLL_STEP, max_y)
        self.draw()

    def click_handler(self, e):
        x, y = e.x, e.y
        y += self.scroll
        objs: list[Layout] = [obj for obj in tree_to_list(self.document, [])
            if obj.x <= x < obj.x + obj.width
            and obj.y <= y < obj.y + obj.height]
        if not objs: return
        elt = objs[-1].node
        while elt:
            if isinstance(elt, Text):
                pass
            elif elt.tag == "a" and "href" in elt.attributes:
                assert self.url is not None
                url = self.url.resolve(elt.attributes["href"])
                return self.load(url)
            elt = elt.parent

    def load(self, url:URL):
        self.url = url
        body = url.request()
        self.nodes = HTMLParser(body).parse()
        rules: list[Rule] = DEFAULT_STYLE_SHEET.copy()
        #FIXME: user style should have higher priority
        self.resolve_style_links(url, rules)

        style(self.nodes, sorted(rules, key=lambda a: a.selector.priority))
        self.document = DocumentLayout(self.nodes)
        self.document.layout()
        layout_s = self.document.serialize()
        print(layout_s)
        self.display_list: list[DrawCommand] = []
        paint_tree(self.document, self.display_list)
        self.draw()

    def resolve_style_links(self, url: URL, rules: list[Rule]) -> None:
        links = [node.attributes["href"] 
            for node in tree_to_list(self.nodes, [])
            if isinstance(node, Element)
            and node.tag == "link"
            and node.attributes.get("rel") == "stylesheet"
            and "href" in node.attributes
        ]
        for link in links:
            style_url = url.resolve(link)
            try:
                body = style_url.request()
            except:
                continue
            rules.extend(CSSParser(body).parse())



    def draw(self):
        self.canvas.delete("all")
        for cmd in self.display_list:
            if cmd.top > self.scroll + HEIGHT: continue
            if cmd.bottom < self.scroll: continue
            cmd.execute(self.scroll, self.canvas)

def tree_to_list(node: Node | Layout, l: list):
    l.append(node)
    for child in node.children:
        tree_to_list(child, l)
    return l
