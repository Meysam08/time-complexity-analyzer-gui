# ast_graph.py
import ast
from graphviz import Digraph

def draw_ast(code, filename="ast"):
    tree = ast.parse(code)
    dot = Digraph()
    _build_graph(dot, tree)
    dot.render(filename, format='png', cleanup=True)
    return filename + ".png"

def _build_graph(dot, node, parent=None):
    nid = str(id(node))
    label = type(node).__name__
    dot.node(nid, label)

    if parent:
        dot.edge(str(id(parent)), nid)

    for child in ast.iter_child_nodes(node):
        _build_graph(dot, child, node)
