WIDTH, HEIGHT = 800, 600
SCROLL_STEP = 100
HSTEP, VSTEP = 16, 16
class Text:
    def __init__(self, text: str) -> None:
        self.text = text

class Tag:
    def __init__(self, tag: str) -> None:
        self.tag = tag
def show(body: str):
    in_tag = False
    for c in body:
        if c == "<":
            in_tag = True
        elif c == ">":
            in_tag = False
        elif not in_tag:
            print(c, end="")
