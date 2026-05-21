"""Boolean Logic to Three-Address Code translator.

Public API:
    tokenize(src)                 -> list[Token]
    Parser(tokens).parse()        -> AST
    generate_tac(ast)             -> (list[str], final_place)
    draw_tree(ast)                -> graphviz.Digraph (renders inline in Jupyter)
"""

from .lexer import tokenize, Token, LexError
from .parser import Parser, ParseError
from .ast_nodes import BinOp, UnaryOp, Ident, BoolConst
from .tac import generate_tac, TACGenerator
from .visualizer import draw_tree, tree_source

__all__ = [
    "tokenize",
    "Token",
    "LexError",
    "Parser",
    "ParseError",
    "BinOp",
    "UnaryOp",
    "Ident",
    "BoolConst",
    "generate_tac",
    "TACGenerator",
    "draw_tree",
    "tree_source",
]
