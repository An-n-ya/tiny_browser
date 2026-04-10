from tkinter import Canvas
from tkinter.font import Font

type DrawCommand = DrawText | DrawRect

class DrawText:
    def __init__(self, x1: float, y1: float, text: str, font: Font, color: str) -> None:
        self.top = y1
        self.left = x1
        self.text = text
        self.font = font
        self.color = color
        self.bottom = y1 + font.metrics("linespace")

    def execute(self, scroll: int, canvas: Canvas):
        canvas.create_text(
            self.left, self.top - scroll,
            text=self.text,
            font=self.font,
            fill=self.color,
            anchor="nw"
        )

class DrawRect:
    def __init__(self, x1: float, y1: float, x2: float, y2: float, color: str) -> None:
        self.top = y1
        self.left = x1
        self.right = x2
        self.bottom = y2
        self.color = color
    def execute(self, scroll: int, canvas: Canvas):
        canvas.create_rectangle(
            self.left, self.top - scroll,
            self.right, self.bottom - scroll,
            width=0,
            fill=self.color
        )
