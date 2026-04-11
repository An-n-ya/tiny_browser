from tkinter import font as tkfont
import tkinter

def tree_to_list(node, l: list):
    l.append(node)
    for child in node.children:
        tree_to_list(child, l)
    return l

FONTS = {}
def get_font(size, weight, style) -> tkfont.Font:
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
