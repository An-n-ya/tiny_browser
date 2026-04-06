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
        # print(tkinter.TkVersion)
        # print(self.window.tk.call("info", "patchlevel"))
        # self.window.tk.call("lappend", "fontpath", "/usr/share/fonts/wenquanyi/wqy-microhei")
        families = tkfont.families()
        cjk = [f for f in families if any(k in f for k in ["WenQuanYi", "lxgw", "LXGW", "cjk", "CJK", "Hei", "Song"])]
        print(cjk)

        bi_times = tkfont.Font(
            family="Adobe Times",
            size=16,
            weight="bold",
            slant="italic"
        )
        self.font = tkfont.Font(family="WenQuanYi Micro Hei", size=16)
        self.font = bi_times
        self.scroll = 0
        self.window.bind_all("<Down>", self.scrolldown)
        self.window.bind_all("<Up>", self.scrollup)
        print(self.font.actual())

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
        # self.canvas.create_rectangle(10,20, 400,300)
        # self.canvas.create_text(200,150,text="Hi!!")
        text = lex(body)
        self.display_list = layout(text)
        self.draw()
        self.window.mainloop()


    def draw(self):
        self.canvas.delete("all")
        for x, y, c in self.display_list:
            if y > self.scroll + HEIGHT: continue
            if y + VSTEP < self.scroll: continue
            self.canvas.create_text(x, y - self.scroll, text=c, font=self.font)

