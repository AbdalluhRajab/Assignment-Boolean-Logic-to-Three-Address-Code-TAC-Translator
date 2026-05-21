"""Hand-written Recursive Descent Parser for Boolean expressions.

The grammar (already disambiguated, left-recursion eliminated, LL(1)):

    Expr     -> OrExpr
    OrExpr   -> AndExpr OrTail
    OrTail   -> OR  AndExpr OrTail
              | XOR AndExpr OrTail
              | epsilon
    AndExpr  -> NotExpr AndTail
    AndTail  -> AND NotExpr AndTail
              | epsilon
    NotExpr  -> NOT NotExpr                  (right-recursive -> right-assoc)
              | Primary
    Primary  -> ( Expr )
              | IDENT
              | true
              | false

In the code below each grammar level is its own method, so the call stack
mirrors precedence: high-precedence operators (NOT) are parsed by deeper
methods, and their results are combined by the shallower methods that
handle lower-precedence operators. The OrTail/AndTail recursions are
flattened into `while` loops, which gives left-associativity for AND, OR,
and XOR.
"""

from typing import List

from .lexer import Token
from .ast_nodes import BinOp, UnaryOp, Ident, BoolConst, Node


class ParseError(Exception):
    """Raised when the token stream does not match the grammar."""


class Parser:
    """Top-down parser. Construct with a token list, then call .parse()."""

    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0

    # ------------------------------------------------------------------ helpers

    def _peek(self) -> Token:
        return self.tokens[self.pos]

    def _advance(self) -> Token:
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def _match(self, *types: str) -> bool:
        return self._peek().type in types

    def _expect(self, ttype: str) -> Token:
        tok = self._peek()
        if tok.type != ttype:
            raise ParseError(
                f"Expected {ttype} but found {tok.type} ({tok.value!r}) "
                f"at position {tok.pos}"
            )
        return self._advance()

    # -------------------------------------------------------------- entry point

    def parse(self) -> Node:
        """Parse the whole token stream and return the root AST node."""
        ast = self.parse_expr()
        if not self._match("EOF"):
            tok = self._peek()
            raise ParseError(
                f"Unexpected {tok.type} ({tok.value!r}) at position {tok.pos} "
                f"after end of expression"
            )
        return ast

    # -------------------------------------------------------- grammar functions
    # Each method below corresponds to one nonterminal.

    def parse_expr(self) -> Node:
        # Expr -> OrExpr
        return self.parse_or_expr()

    def parse_or_expr(self) -> Node:
        # OrExpr -> AndExpr ( (OR | XOR) AndExpr )*
        # Left-associative: fold left-to-right in a loop.
        left = self.parse_and_expr()
        while self._match("OR", "XOR"):
            op_tok = self._advance()
            right = self.parse_and_expr()
            left = BinOp(op_tok.type, left, right)
        return left

    def parse_and_expr(self) -> Node:
        # AndExpr -> NotExpr ( AND NotExpr )*
        # Left-associative.
        left = self.parse_not_expr()
        while self._match("AND"):
            self._advance()
            right = self.parse_not_expr()
            left = BinOp("AND", left, right)
        return left

    def parse_not_expr(self) -> Node:
        # NotExpr -> NOT NotExpr | Primary
        # Right-associative because the recursive call happens on the
        # right-hand side: NOT NOT a parses as NOT (NOT a).
        if self._match("NOT"):
            self._advance()
            operand = self.parse_not_expr()
            return UnaryOp("NOT", operand)
        return self.parse_primary()

    def parse_primary(self) -> Node:
        # Primary -> ( Expr ) | IDENT | true | false
        tok = self._peek()
        if tok.type == "LPAREN":
            self._advance()
            inner = self.parse_expr()
            self._expect("RPAREN")
            return inner
        if tok.type == "IDENT":
            self._advance()
            return Ident(tok.value)
        if tok.type == "TRUE":
            self._advance()
            return BoolConst(True)
        if tok.type == "FALSE":
            self._advance()
            return BoolConst(False)
        raise ParseError(
            f"Expected identifier, true, false, or '(' but found "
            f"{tok.type} ({tok.value!r}) at position {tok.pos}"
        )
