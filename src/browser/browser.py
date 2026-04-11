import tkinter
from render import HEIGHT, WIDTH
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
        self.window.bind_all("<Key>", self.key_handler)
        from browser.chrome import Chrome
        self.chrome = Chrome(self)

    def key_handler(self, e):
        if len(e.char) == 0: return
        self.chrome.keypress(e)
        self.draw()

    def click_handler(self, e):
        assert self.active_tab is not None
        if e.y < self.chrome.bottom:
            self.chrome.click(e.x, e.y)
        else:
            tab_y = e.y - self.chrome.bottom
            self.active_tab.click_handler(e.x, tab_y)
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
        self.active_tab.draw(self.canvas, self.chrome.bottom)
        for cmd in self.chrome.paint():
            cmd.execute(0, self.canvas)

    def new_tab(self, url: str):
        new_tab = Tab(HEIGHT - self.chrome.bottom)
        new_tab.load(URL(url))
        self.active_tab = new_tab
        self.tabs.append(new_tab)
        self.draw()

