from render.tk import tkBrowser
import tkinter

from url import URL
def main():
    print("Hello from tiny-browser!")



if __name__ == "__main__":
    import sys
    browser = tkBrowser()
    browser.load(URL(sys.argv[1]))
    browser.window.mainloop()

