from parser.css import CSSParser, Rule
from parser.html_nodes import Node, Text
from parser.html import HTMLParser, serialize_tree 
from parser.html import Element
from parser.html import style
from render.draw import DrawCommand
from render.layout import DocumentLayout, Layout, paint_tree
from url import URL
from tkinter import Canvas, font as tkfont
from render import SCROLL_STEP, VSTEP
from utils import tree_to_list

DEFAULT_STYLE_SHEET = CSSParser(open("browser.css").read()).parse()

class Tab:
    def __init__(self, tab_height: float) -> None:
        self.tab_height = tab_height
        self.url = None
        self.history = []
        families = tkfont.families()
        cjk = [f for f in families if any(k in f for k in ["WenQuanYi", "lxgw", "LXGW", "cjk", "CJK", "Hei", "Song"])]
        print(cjk)

        self.scroll = .0

    def scrollup_handler(self):
        self.scroll -= SCROLL_STEP
        if self.scroll < 0:
            self.scroll = .0

    def scrolldown_handler(self):
        max_y = max(self.document.height + 2 * VSTEP - self.tab_height, 0)
        self.scroll = min(self.scroll + SCROLL_STEP, max_y)

    def click_handler(self, x, y):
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
        self.history.append(url)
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
        self.draw_cmds: list[DrawCommand] = []
        paint_tree(self.document, self.draw_cmds)

    def go_back(self):
        if len(self.history) > 1:
            self.history.pop()
            back = self.history.pop()
            self.load(back)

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



    def draw(self, canvas: Canvas, offset: float):
        for cmd in self.draw_cmds:
            if not cmd.is_visable(self.scroll, self.scroll + self.tab_height): continue
            cmd.execute(self.scroll - offset, canvas)

