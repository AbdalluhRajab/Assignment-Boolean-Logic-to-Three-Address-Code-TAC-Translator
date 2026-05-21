"""Automated tests for the Boolean -> TAC translator.

Covers every case required by the assignment:

  - Worked example from the spec:     NOT a OR (b AND c)
  - Required test cases:              a AND b OR NOT c
                                      NOT (a OR b) AND (c OR d)
                                      x XOR y AND z
  - Trace case:                       (x AND y) OR NOT z
  - A few error cases to prove we reject malformed input.
"""

from boolean_tac import tokenize, Parser, generate_tac
from boolean_tac.lexer import LexError
from boolean_tac.parser import ParseError


def tac(src: str) -> list:
    ast = Parser(tokenize(src)).parse()
    code, _ = generate_tac(ast)
    return code


def check(src: str, expected: list) -> None:
    got = tac(src)
    assert got == expected, (
        f"\nInput   : {src}\n"
        f"Expected: {expected}\n"
        f"Got     : {got}"
    )
    print(f"OK  {src!s:<35}  ->  {got}")


def expect_error(src: str, exc_type) -> None:
    try:
        tac(src)
    except exc_type as e:
        print(f"OK  {src!s:<35}  rejected: {e}")
        return
    raise AssertionError(f"Expected {exc_type.__name__} for {src!r} but got no error")


def main() -> None:
    print("=" * 72)
    print("Spec worked example")
    print("=" * 72)
    check(
        "NOT a OR (b AND c)",
        ["t1 = NOT a", "t2 = b AND c", "t3 = t1 OR t2"],
    )

    print()
    print("=" * 72)
    print("Required test cases")
    print("=" * 72)
    check(
        "a AND b OR NOT c",
        ["t1 = a AND b", "t2 = NOT c", "t3 = t1 OR t2"],
    )
    check(
        "NOT (a OR b) AND (c OR d)",
        ["t1 = a OR b", "t2 = NOT t1", "t3 = c OR d", "t4 = t2 AND t3"],
    )
    check(
        "x XOR y AND z",
        ["t1 = y AND z", "t2 = x XOR t1"],
    )

    print()
    print("=" * 72)
    print("Trace case")
    print("=" * 72)
    check(
        "(x AND y) OR NOT z",
        ["t1 = x AND y", "t2 = NOT z", "t3 = t1 OR t2"],
    )

    print()
    print("=" * 72)
    print("Extra sanity checks")
    print("=" * 72)
    # NOT is right-associative:
    check("NOT NOT a", ["t1 = NOT a", "t2 = NOT t1"])
    # Boolean literals:
    check("true AND false", ["t1 = true AND false"])
    # Precedence of AND over OR:
    check("a OR b AND c", ["t1 = b AND c", "t2 = a OR t1"])
    # XOR at same precedence as OR, left-associative:
    check("a XOR b OR c", ["t1 = a XOR b", "t2 = t1 OR c"])

    print()
    print("=" * 72)
    print("Error cases")
    print("=" * 72)
    expect_error("a AND", ParseError)
    expect_error("(a OR b", ParseError)
    expect_error("a $$ b", LexError)
    expect_error("a AND b c", ParseError)
    # Case-sensitive: 'and' is not a keyword, so 'a and b' is two IDENTs back-to-back.
    expect_error("a and b", ParseError)

    print()
    print("All tests passed.")


if __name__ == "__main__":
    main()
