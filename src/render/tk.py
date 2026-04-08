from os import WEXITED
import tkinter
from parser.css import CSSParser, Rule
from parser.html_nodes import Node
from parser.html import HTMLParser, Text
from parser.html import Element
from parser.html import style
from render.draw import DrawCommand
from render.layout import BlockLayout, DocumentLayout, paint_tree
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
        self.canvas.pack()
        families = tkfont.families()
        cjk = [f for f in families if any(k in f for k in ["WenQuanYi", "lxgw", "LXGW", "cjk", "CJK", "Hei", "Song"])]
        print(cjk)

        self.scroll = 0
        self.window.bind_all("<Down>", self.scrolldown)
        self.window.bind_all("<Up>", self.scrollup)

    def scrollup(self, e):
        self.scroll -= SCROLL_STEP
        if self.scroll < 0:
            self.scroll = 0
        self.draw()

    def scrolldown(self, e):
        max_y = max(self.document.height + 2 * VSTEP - HEIGHT, 0)
        self.scroll = min(self.scroll + SCROLL_STEP, max_y)
        self.draw()

    def load(self, url:str):
        url_handle = URL(url)
        body = url_handle.request()
        self.nodes = HTMLParser(body).parse()
        rules: list[Rule] = DEFAULT_STYLE_SHEET.copy()
        #FIXME: user style should have higher priority
        self.resolve_style_links(url_handle, rules)

        style(self.nodes, sorted(rules, key=lambda a: a.selector.priority))
        self.document = DocumentLayout(self.nodes)
        self.document.layout()
        layout_s = self.document.serialize()
        print(layout_s)
        self.display_list: list[DrawCommand] = []
        paint_tree(self.document, self.display_list)
        self.draw()
        self.window.mainloop()

    def resolve_style_links(self, url: URL, rules: list[Rule]) -> None:
        def tree_to_list(node: Node, l: list):
            l.append(node)
            for child in node.children:
                tree_to_list(child, l)
            return l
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

