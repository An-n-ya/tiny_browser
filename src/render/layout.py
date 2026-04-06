from render import Text
from render import WIDTH, HSTEP, VSTEP
from url import URL
from tkinter import font as tkfont
class Layout:
    def __init__(self, tokens: list) -> None:
        self.display_list = []
        self.cursor_x, self.cursor_y = HSTEP, VSTEP
        self.weight = "normal"
        self.style = "roman"
        for tok in tokens:
            self.token(tok)

    def token(self, tok):
        if isinstance(tok, Text):
            for word in tok.text.split():
                self.word(word)
        elif tok.tag == "i":
            self.style = "italic"
        elif tok.tag == "/i":
            self.style = "roman"
        elif tok.tag == "b":
            self.weight = "bold"
        elif tok.tag == "/b":
            self.weight = "normal"

    def word(self, word: str):
        font = tkfont.Font(
            family="Adobe Helvetica",
            size=16,
            weight=self.weight,
            slant=self.style
        )
        w = font.measure(word)
        if self.cursor_x + w >= WIDTH:
            self.cursor_y += font.metrics("linespace") * 1.25
            self.cursor_x = HSTEP
        self.display_list.append((self.cursor_x, self.cursor_y, word, font))
        self.cursor_x += w + font.measure(" ")


