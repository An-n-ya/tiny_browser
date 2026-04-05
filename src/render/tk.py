import tkinter
from url import URL
from tkinter import font as tkfont
WIDTH, HEIGHT = 800, 600
HSTEP, VSTEP = 13, 18
SCROLL_STEP = 100

def lex(body: str) -> str:
    text = ""
    in_tag = False
    for c in body:
        if c == "<":
            in_tag = True
        elif c == ">":
            in_tag = False
        elif not in_tag:
            text += c
    return text

def layout(text: str) -> list:
    display_list = []
    cursor_x, cursor_y = HSTEP, VSTEP
    for c in text:
        display_list.append((cursor_x, cursor_y, c))
        if cursor_x >= WIDTH - HSTEP:
            cursor_y += VSTEP
            cursor_x = HSTEP
        else:
            cursor_x += HSTEP
    return display_list


class tkBrowser:
    def __init__(self) -> None:
        self.window = tkinter.Tk()
        self.canvas = tkinter.Canvas(
            self.window,
            width=WIDTH,
            height=HEIGHT
        )
        self.canvas.pack()
        self.window.update()
        print(tkinter.TkVersion)
        print(self.window.tk.call("info", "patchlevel"))
        families = tkfont.families()
        cjk = [f for f in families if any(k in f for k in ["WenQuanYi", "Noto", "CJK", "Hei", "Song"])]
        print(cjk)
        self.font = tkfont.Font(family="WenQuanYi Micro Hei", size=16)
        self.scroll = 0
        self.window.bind_all("<Down>", self.scrolldown)
        self.window.bind_all("<KeyPress-Down>", self.scrolldown)
        self.window.bind_all("<Key-Down>", self.scrolldown)
        print(self.font.actual())

    def scrolldown(self, e):
        self.scroll += SCROLL_STEP
        print(self.scroll)
        self.draw()

    def load(self, url:str):
        body = URL(url).request()
        # self.canvas.create_rectangle(10,20, 400,300)
        # self.canvas.create_text(200,150,text="Hi!!")
        text = lex(body)
        self.display_list = layout(text)
        self.draw()

    def draw(self):
        self.canvas.delete("all")
        for x, y, c in self.display_list:
            if y > self.scroll + HEIGHT: continue
            if y + VSTEP < self.scroll: continue
            self.canvas.create_text(x, y - self.scroll, text=c)

