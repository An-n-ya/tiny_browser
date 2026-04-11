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

    def is_visable(self, top: float, bottom: float) -> bool:
        return self.top <= bottom and self.bottom >= top

    def execute(self, scroll: float, canvas: Canvas):
        canvas.create_text(
            self.left, self.top - scroll,
            text=self.text,
            font=self.font,
            fill=self.color,
            anchor="nw"
        )

class DrawRect:
    def __init__(self, rect: Rect, color: str) -> None:
        self.rect = rect
        self.color = color
    def is_visable(self, top: float, bottom: float) -> bool:
        return self.rect.top <= bottom and self.rect.bottom >= top
    def execute(self, scroll: float, canvas: Canvas):
        canvas.create_rectangle(
            self.rect.left, self.rect.top - scroll,
            self.rect.right, self.rect.bottom - scroll,
            width=0,
            fill=self.color
        )

class Rect:
    def __init__(self, left: float, top: float, right: float, bottom: float) -> None:
        self.left = left
        self.top = top
        self.right = right
        self.bottom = bottom
    def containsPoint(self, x: float, y: float) -> bool:
        return x >= self.left and x < self.right and y >= self.top and y < self.bottom

class DrawOutline:
    def __init__(self, rect: Rect, color: str, thickness: int) -> None:
        self.rect = rect
        self.color = color
        self.thickness = thickness
    def is_visable(self, top: float, bottom: float) -> bool:
        return self.rect.top <= bottom and self.rect.bottom >= top
    def execute(self, scroll: float, canvas: Canvas):
        canvas.create_rectangle(
            self.rect.left, self.rect.top - scroll,
            self.rect.right, self.rect.bottom - scroll,
            width=self.thickness,
            outline=self.color
        )
class DrawLine:
    def __init__(self, x1: float, y1: float, x2: float, y2: float, color: str, thickness: int) -> None:
        self.rect = Rect(x1, y1, x2, y2)
        self.color = color
        self.thickness = thickness
    def is_visable(self, top: float, bottom: float) -> bool:
        return self.rect.top <= bottom and self.rect.bottom >= top
    def execute(self, scroll: float, canvas: Canvas):
        canvas.create_line(
            self.rect.left, self.rect.top - scroll,
            self.rect.right, self.rect.bottom - scroll,
            width=self.thickness,
            fill=self.color
        )
