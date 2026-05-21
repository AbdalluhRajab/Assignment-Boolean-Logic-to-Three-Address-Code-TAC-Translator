"""Syntax-Directed Translation: AST -> Three-Address Code.

Emission rules (post-order walk of the AST):

  - Identifier  -> return its name as the "place" (no code emitted).
  - BoolConst   -> return "true"/"false" as the place (no code emitted).
  - NOT x       -> p = gen(x); t = fresh; emit "t = NOT p"; return t.
  - l OP r      -> lp = gen(l); rp = gen(r); t = fresh; emit "t = lp OP rp".

Because each operator produces exactly one fresh temp, and the walk visits
left children before right children before emitting, the temps come out in
the order shown in the assignment's worked example (t1, t2, t3, ...).
"""

from typing import List, Tuple, Callable, Optional

from .ast_nodes import BinOp, UnaryOp, Ident, BoolConst, Node


class TACGenerator:
    """Holds the running code list and temp counter for one translation."""

    def __init__(self, hook: Optional[Callable[[Node, str, str], None]] = None):
        self.code: List[str] = []
        self.counter = 0
        # Optional callback fired each time we emit an instruction.
        # Signature: (node, temp_name, instruction_text). Useful for traces.
        self._hook = hook

    def _new_temp(self) -> str:
        self.counter += 1
        return f"t{self.counter}"

    def _emit(self, node: Node, temp: str, instr: str) -> None:
        self.code.append(instr)
        if self._hook is not None:
            self._hook(node, temp, instr)

    def gen(self, node: Node) -> str:
        """Translate `node`, append code, and return the place holding its value."""
        if isinstance(node, Ident):
            return node.name
        if isinstance(node, BoolConst):
            return "true" if node.value else "false"
        if isinstance(node, UnaryOp):
            operand_place = self.gen(node.operand)
            t = self._new_temp()
            self._emit(node, t, f"{t} = {node.op} {operand_place}")
            return t
        if isinstance(node, BinOp):
            left_place = self.gen(node.left)
            right_place = self.gen(node.right)
            t = self._new_temp()
            self._emit(node, t, f"{t} = {left_place} {node.op} {right_place}")
            return t
        raise TypeError(f"Unknown AST node type: {type(node).__name__}")


def generate_tac(ast: Node) -> Tuple[List[str], str]:
    """Translate `ast` into TAC. Returns (code_lines, final_place)."""
    gen = TACGenerator()
    final_place = gen.gen(ast)
    return gen.code, final_place
