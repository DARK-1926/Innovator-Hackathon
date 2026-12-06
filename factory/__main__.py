import sys

from . import render

if __name__ == "__main__":
    cmd, *args = sys.argv[1:]
    {"render": lambda: render.render(args[0])}[cmd]()
