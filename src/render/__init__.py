WIDTH, HEIGHT = 800, 600
SCROLL_STEP = 100.0
HSTEP, VSTEP = 16, 16
def show(body: str):
    in_tag = False
    for c in body:
        if c == "<":
            in_tag = True
        elif c == ">":
            in_tag = False
        elif not in_tag:
            print(c, end="")
