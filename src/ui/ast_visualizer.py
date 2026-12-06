"""Dibuja el AST de FI-Lang como imagen PNG con Graphviz."""
import time
from pathlib import Path

import graphviz

# src/ui/ast_visualizer.py -> raiz del proyecto -> output/ast_images
OUTPUT_DIR = Path(__file__).resolve().parents[2] / "output" / "ast_images"

# Atributos que se escriben dentro de la caja del nodo
INFO_ATTRS = ("var_type", "type_name", "dtype", "op", "var_name", "name", "value")


def _is_node(obj):
    return hasattr(obj, "__dict__")


def _add_node(dot, node, counter):
    node_id = f"n{counter[0]}"
    counter[0] += 1

    label = type(node).__name__
    children = []
    for attr, val in vars(node).items():
        if attr == "lineno" or val is None:
            continue
        if _is_node(val):
            children.append((attr, val))
        elif isinstance(val, (list, tuple)):
            children.extend((f"{attr}[{i}]", v) for i, v in enumerate(val) if _is_node(v))
        elif attr in INFO_ATTRS or isinstance(val, (str, int, float, bool)):
            text = str(val).replace("\\", "\\\\")
            label += f"\n{attr}: {text}"

    dot.node(node_id, label)
    for edge_label, child in children:
        child_id = _add_node(dot, child, counter)
        dot.edge(node_id, child_id, label=edge_label)
    return node_id


def build_graph(root):
    dot = graphviz.Digraph(format="png")
    dot.attr("node", shape="box", style="rounded,filled",
             fillcolor="#EEF2FF", color="#002B7A")
    _add_node(dot, root, [0])
    return dot


def render_ast_image(root, name=None):
    """Genera el PNG del AST y devuelve su ruta.

    Con `name` guarda output/ast_images/ast_<name>.png (se sobrescribe al
    recompilar el mismo programa). Sin `name` usa un nombre único.
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    filename = OUTPUT_DIR / f"ast_{name or time.time_ns()}"
    return build_graph(root).render(filename=str(filename), cleanup=True)


if __name__ == "__main__":
    # AST de prueba (mock): x = 1 + 2;
    class Node:
        def __init__(self, **attrs):
            self.__dict__.update(attrs)

    class ProgramNode(Node): pass
    class AssignNode(Node): pass
    class BinOpNode(Node): pass
    class LiteralNode(Node): pass

    mock = ProgramNode(statements=[
        AssignNode(var_name="x", expr=BinOpNode(
            op="+", left=LiteralNode(value=1), right=LiteralNode(value=2)))
    ])
    print(render_ast_image(mock))
