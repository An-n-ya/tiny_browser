from parser.html_nodes import Node
from render.layout import Layout 

def tree_to_list(node: Node | Layout, l: list):
    l.append(node)
    for child in node.children:
        tree_to_list(child, l)
    return l
