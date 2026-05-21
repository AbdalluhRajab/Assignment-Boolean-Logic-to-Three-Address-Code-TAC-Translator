# Boolean Logic to Three-Address Code (TAC) Translator

A compiler front-end + middle-end for Boolean expressions, written in Python
as a hand-written **Recursive Descent Parser** (top-down parsing). It
tokenizes input, builds a parse tree, visualizes it with Graphviz, and emits
Three-Address Code.

No parser generators are used (no Yacc / Bison / ANTLR / Lex / Flex / PLY / Lark).

## Language

| Category        | Examples                              |
| --------------- | ------------------------------------- |
| Identifiers     | `a`, `x`, `var_1`                     |
| Boolean consts  | `true`, `false`                       |
| Operators       | `NOT`, `AND`, `OR`, `XOR`             |
| Grouping        | `( ... )`                             |

Precedence (high -> low): `NOT`  >  `AND`  >  `OR = XOR`.
`NOT` is right-associative; the rest are left-associative.
Keywords are **case-sensitive** (`NOT/AND/OR/XOR` uppercase, `true/false` lowercase).

## Install

1. Install Python 3.8 or newer.
2. Install the Graphviz system binary so the `dot` command is on your PATH.
   - Windows: `winget install Graphviz` then restart your shell.
   - macOS: `brew install graphviz`
   - Debian/Ubuntu: `sudo apt install graphviz`
3. Install Python packages:
   ```
   python -m pip install -r requirements.txt
   ```
4. If you installed Graphviz while VS Code or Jupyter was already open, restart
   VS Code and restart the notebook kernel.

## Run

Automated tests (all three required cases + trace):

```
python tests.py
```

Interactive demo with visual parse trees:

```
jupyter notebook demo.ipynb
```

The compiler and tests do not need Graphviz. Graphviz is only needed for
rendering parse-tree images in the notebook.

Quick one-off in a Python shell:

```python
from boolean_tac import tokenize, Parser, generate_tac, draw_tree

src = "NOT a OR (b AND c)"
ast = Parser(tokenize(src)).parse()
code, _ = generate_tac(ast)
print("\n".join(code))
# t1 = NOT a
# t2 = b AND c
# t3 = t1 OR t2
```

## Project layout

```
boolean_tac/
  lexer.py         Tokenizer
  ast_nodes.py     AST dataclasses
  parser.py        Hand-written Recursive Descent Parser
  tac.py           Syntax-directed translation -> TAC
  visualizer.py    Graphviz parse-tree renderer
demo.ipynb         Jupyter walkthrough
grammar.md         Formal grammar (deliverable)
test_report.md     TAC outputs for required test cases (deliverable)
tests.py           Automated assertions
```
