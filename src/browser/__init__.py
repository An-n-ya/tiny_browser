import tkinter
from types import new_class
from render import HEIGHT, WIDTH, SCROLL_STEP
from url import URL
from browser.tab import Tab

class Browser:
    def __init__(self) -> None:
        self.tabs = []
        self.active_tab: None | Tab = None
        self.window = tkinter.Tk()
        self.canvas = tkinter.Canvas(
            self.window,
            bg="white",
            width=WIDTH,
            height=HEIGHT
        )
        self.canvas.pack()
        self.window.bind_all("<Button-1>", self.click_handler)
        self.window.bind_all("<Down>", self.scrolldown_handler)
        self.window.bind_all("<Up>", self.scrollup_handler)

    def click_handler(self, e):
        assert self.active_tab is not None
        self.active_tab.click_handler(e.x, e.y)
        self.draw()

    def scrolldown_handler(self, _):
        assert self.active_tab is not None
        self.active_tab.scrolldown_handler()
        self.draw()

    def scrollup_handler(self, _):
        assert self.active_tab is not None
        self.active_tab.scrollup_handler()
        self.draw()

    def draw(self):
        self.canvas.delete("all")
        assert self.active_tab is not None
        self.active_tab.draw(self.canvas)

    def new_tab(self, url: str):
        new_tab = Tab()
        new_tab.load(URL(url))
        self.active_tab = new_tab
        self.tabs.append(new_tab)
        self.draw()
