"""Graphviz-based parse-tree rendering.

Requires:
    - Python package: `pip install graphviz`
    - System binary : the `dot` executable on your PATH
      (Windows: `winget install Graphviz`; macOS: `brew install graphviz`;
      Debian/Ubuntu: `sudo apt install graphviz`).

In a Jupyter notebook, returning the graphviz.Digraph from a cell renders
the tree inline automatically.
"""

from itertools import count
import os
from pathlib import Path
import shutil
from typing import Optional

from .ast_nodes import BinOp, UnaryOp, Ident, BoolConst, Node


# Visual styling per node category.
_BIN_STYLE = {"shape": "ellipse", "style": "filled", "fillcolor": "#ffd59e"}
_UNARY_STYLE = {"shape": "ellipse", "style": "filled", "fillcolor": "#b5d8ff"}
_LEAF_STYLE = {"shape": "box", "style": "filled", "fillcolor": "#c8f5c8"}

_GRAPHVIZ_INSTALL_HELP = """Graphviz executable 'dot' was not found.

Install Graphviz, then restart your terminal/VS Code/Jupyter kernel:
  Windows:       winget install Graphviz
  macOS:         brew install graphviz
  Debian/Ubuntu: sudo apt install graphviz
"""


def _ensure_graphviz_on_path() -> None:
    """Find Graphviz when it is installed in a common OS-specific location."""
    if shutil.which("dot") is not None:
        return

    executable = "dot.exe" if os.name == "nt" else "dot"
    candidates = (
        Path(r"C:\Program Files\Graphviz\bin"),
        Path(r"C:\Program Files (x86)\Graphviz\bin"),
        Path("/opt/homebrew/bin"),
        Path("/usr/local/bin"),
        Path("/usr/bin"),
    )

    for path in candidates:
        if (path / executable).exists():
            os.environ["PATH"] = f"{path}{os.pathsep}{os.environ.get('PATH', '')}"
            return


def _check_graphviz_available(graphviz_module) -> None:
    """Raise a short actionable error before Jupyter shows a long traceback."""
    try:
        graphviz_module.version()
    except graphviz_module.ExecutableNotFound as exc:
        raise RuntimeError(_GRAPHVIZ_INSTALL_HELP) from exc


def _add(graph, node: Node, ids) -> str:
    """Recursively add `node` and its children to `graph`. Return the node's id."""
    nid = f"n{next(ids)}"

    if isinstance(node, BinOp):
        graph.node(nid, label=node.op, **_BIN_STYLE)
        left_id = _add(graph, node.left, ids)
        right_id = _add(graph, node.right, ids)
        graph.edge(nid, left_id)
        graph.edge(nid, right_id)
    elif isinstance(node, UnaryOp):
        graph.node(nid, label=node.op, **_UNARY_STYLE)
        child_id = _add(graph, node.operand, ids)
        graph.edge(nid, child_id)
    elif isinstance(node, Ident):
        graph.node(nid, label=node.name, **_LEAF_STYLE)
    elif isinstance(node, BoolConst):
        graph.node(nid, label="true" if node.value else "false", **_LEAF_STYLE)
    else:
        raise TypeError(f"Unknown AST node type: {type(node).__name__}")

    return nid


def draw_tree(ast: Node, title: Optional[str] = None, validate: bool = True):
    """Build and return a `graphviz.Digraph` representing the parse tree.

    In Jupyter, evaluating the returned object renders the SVG inline.
    To save to disk: `draw_tree(ast).render('tree', format='png', cleanup=True)`.
    """
    _ensure_graphviz_on_path()
    import graphviz  # Imported lazily so the rest of the package works headless.
    if validate:
        _check_graphviz_available(graphviz)

    g = graphviz.Digraph("ParseTree", format="svg")
    g.attr("graph", rankdir="TB", nodesep="0.3", ranksep="0.4")
    g.attr("node", fontname="Helvetica", fontsize="12")
    g.attr("edge", arrowsize="0.7")
    if title is not None:
        g.attr(label=title, labelloc="t", fontsize="14")

    _add(g, ast, count())
    return g


def tree_source(ast: Node, title: Optional[str] = None) -> str:
    """Return the raw DOT source for the parse tree (useful for reports)."""
    return draw_tree(ast, title=title, validate=False).source
