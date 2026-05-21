"""Lexical analyzer for the Boolean expression language.

Produces a flat list of Token objects. Keywords are case-sensitive:
operators are uppercase (NOT, AND, OR, XOR) and boolean literals are
lowercase (true, false). Anything else matching [A-Za-z_][A-Za-z0-9_]*
is an identifier.
"""

from dataclasses import dataclass
from typing import List


@dataclass
class Token:
    type: str          # e.g. "AND", "IDENT", "LPAREN", "EOF"
    value: str         # source text of the token
    pos: int           # 0-based index into the source where the token starts

    def __repr__(self) -> str:
        return f"Token({self.type}, {self.value!r}, pos={self.pos})"


class LexError(Exception):
    """Raised when the scanner hits a character it cannot classify."""


_KEYWORDS = {
    "NOT": "NOT",
    "AND": "AND",
    "OR": "OR",
    "XOR": "XOR",
    "true": "TRUE",
    "false": "FALSE",
}


def tokenize(src: str) -> List[Token]:
    """Scan `src` and return its token stream, ending with an EOF token."""
    tokens: List[Token] = []
    i, n = 0, len(src)

    while i < n:
        c = src[i]

        if c.isspace():
            i += 1
            continue

        if c == "(":
            tokens.append(Token("LPAREN", "(", i))
            i += 1
            continue
        if c == ")":
            tokens.append(Token("RPAREN", ")", i))
            i += 1
            continue

        if c.isalpha() or c == "_":
            start = i
            i += 1
            while i < n and (src[i].isalnum() or src[i] == "_"):
                i += 1
            word = src[start:i]
            ttype = _KEYWORDS.get(word, "IDENT")
            tokens.append(Token(ttype, word, start))
            continue

        raise LexError(
            f"Unexpected character {c!r} at position {i}"
        )

    tokens.append(Token("EOF", "", n))
    return tokens
