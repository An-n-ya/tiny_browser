from url import URL
from render import show
def main():
    print("Hello from tiny-browser!")

def load(url: URL):
    body = url.request()
    show(body)


if __name__ == "__main__":
    import sys
    load(URL(sys.argv[1]))

