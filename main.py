import tkinter
from browser.browser import Browser

if __name__ == "__main__":
    import sys
    browser = Browser()
    browser.new_tab(sys.argv[1])
    tkinter.mainloop()

