"""AST node types for Boolean expressions.

Each node's `label` is what the Graphviz visualizer prints for the node.
The parser produces trees built from these four node types.
"""

from dataclasses import dataclass
from typing import Union


Node = Union["BinOp", "UnaryOp", "Ident", "BoolConst"]


@dataclass
class BinOp:
    """Binary operator node: AND, OR, or XOR."""
    op: str
    left: Node
    right: Node

    @property
    def label(self) -> str:
        return self.op


@dataclass
class UnaryOp:
    """Unary operator node: NOT."""
    op: str
    operand: Node

    @property
    def label(self) -> str:
        return self.op


@dataclass
class Ident:
    """Identifier leaf, e.g. `a`, `var_1`."""
    name: str

    @property
    def label(self) -> str:
        return self.name


@dataclass
class BoolConst:
    """Boolean literal leaf: `true` or `false`."""
    value: bool

    @property
    def label(self) -> str:
        return "true" if self.value else "false"
