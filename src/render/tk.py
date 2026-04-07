from os import WEXITED
import tkinter
from parser.html import HTMLParser, Text
from parser.html import Element
from render.layout import Layout
from url import URL
from tkinter import font as tkfont
from render import HEIGHT, WIDTH, SCROLL_STEP, VSTEP


class tkBrowser:
    def __init__(self) -> None:
        self.window = tkinter.Tk()
        self.canvas = tkinter.Canvas(
            self.window,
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
        self.scroll += SCROLL_STEP
        self.draw()

    def load(self, url:str):
        body = URL(url).request()
        self.nodes = HTMLParser(body).parse()
        self.display_list = Layout(self.nodes).display_list
        self.draw()
        self.window.mainloop()


    def draw(self):
        self.canvas.delete("all")
        for x, y, c, font in self.display_list:
            if y > self.scroll + HEIGHT: continue
            vertical_step = font.metrics("linespace") * 1.25
            if y + vertical_step < self.scroll: continue
            self.canvas.create_text(x, y - self.scroll, text=c, font=font, anchor="nw")

