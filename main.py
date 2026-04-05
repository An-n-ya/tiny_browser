from render.tk import tkBrowser
import tkinter
def main():
    print("Hello from tiny-browser!")



if __name__ == "__main__":
    import sys
    browser = tkBrowser()
    browser.load(sys.argv[1])
    tkinter.mainloop()

