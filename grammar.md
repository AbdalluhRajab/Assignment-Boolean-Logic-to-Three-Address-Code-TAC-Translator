# Formal Grammar — Boolean Expression Language

## 1. Tokens (Lexical Level)

```
IDENT   ::= [A-Za-z_][A-Za-z0-9_]*     ; any word that is not a keyword
TRUE    ::= "true"                      ; case-sensitive, lowercase
FALSE   ::= "false"                     ; case-sensitive, lowercase
NOT     ::= "NOT"                       ; case-sensitive, uppercase
AND     ::= "AND"                       ; case-sensitive, uppercase
OR      ::= "OR"                        ; case-sensitive, uppercase
XOR     ::= "XOR"                       ; case-sensitive, uppercase
LPAREN  ::= "("
RPAREN  ::= ")"
```

Whitespace is discarded by the scanner.

## 2. Raw (ambiguous) grammar

```
E -> E OR E | E XOR E | E AND E | NOT E | ( E ) | IDENT | true | false
```

This is ambiguous (no precedence, no associativity) and left-recursive, so
it cannot be parsed by a Recursive Descent (top-down) parser directly.

## 3. Precedence and Associativity

| Precedence | Operator | Associativity |
| :--------: | :------: | :-----------: |
| Highest    | NOT      | Right         |
| Middle     | AND      | Left          |
| Lowest     | OR, XOR  | Left          |

`OR` and `XOR` share the lowest precedence level.

## 4. Disambiguated CFG for Top-Down Parsing

Left recursion has been eliminated and the grammar is stratified so every
precedence level has its own nonterminal.

```
Expr     -> OrExpr

OrExpr   -> AndExpr OrTail
OrTail   -> OR  AndExpr OrTail
          | XOR AndExpr OrTail
          | epsilon

AndExpr  -> NotExpr AndTail
AndTail  -> AND NotExpr AndTail
          | epsilon

NotExpr  -> NOT NotExpr
          | Primary

Primary  -> ( Expr )
          | IDENT
          | TRUE
          | FALSE
```

### Why this is LL(1)

FIRST sets of the alternatives for each nonterminal are disjoint:

```
FIRST(Primary)  = { '(', IDENT, TRUE, FALSE }
FIRST(NotExpr)  = { NOT } U FIRST(Primary)
FIRST(AndExpr)  = FIRST(NotExpr)
FIRST(OrExpr)   = FIRST(AndExpr)
FIRST(OrTail)   = { OR, XOR, epsilon }
FIRST(AndTail)  = { AND, epsilon }
```

Whenever a `*Tail` nonterminal must decide between a non-epsilon production
and epsilon, the current token determines which branch to take with exactly
one token of lookahead.

### How associativity is enforced

- `OrTail` and `AndTail` are implemented in the parser as `while` loops
  (equivalent to left-folding): each new operand becomes the **right**
  child of a new binary node whose **left** child is the running
  accumulator. This makes AND, OR, and XOR left-associative.
- `NotExpr` recurses into `NotExpr` on the right-hand side, so chains like
  `NOT NOT a` parse as `NOT (NOT a)` — right-associative, as required.

### How precedence is enforced

The call chain `Expr -> OrExpr -> AndExpr -> NotExpr -> Primary` means
that by the time `OrExpr` combines two operands with an `OR`/`XOR`, each
operand has already been fully reduced over all AND and NOT operators. The
deeper the method in the call chain, the higher the precedence of the
operator it handles.

## 5. Syntax-Directed Translation (TAC generation)

Attributes used:

- `n.place` — the "place" (temp or operand name) holding the value of
  node `n` at runtime.
- `n.code` — the list of TAC instructions produced by translating the
  subtree rooted at `n`.

Semantic rules (S-attributed):

```
Primary -> IDENT           { Primary.place := IDENT.lexeme;
                             Primary.code  := []              }

Primary -> TRUE            { Primary.place := "true";
                             Primary.code  := []              }

Primary -> FALSE           { Primary.place := "false";
                             Primary.code  := []              }

Primary -> ( Expr )        { Primary.place := Expr.place;
                             Primary.code  := Expr.code       }

NotExpr1 -> NOT NotExpr2   { t := newTemp();
                             NotExpr1.place := t;
                             NotExpr1.code  := NotExpr2.code
                                            ++ [ t " = NOT " NotExpr2.place ] }

AndExpr1 -> AndExpr2 AND NotExpr
                           { t := newTemp();
                             AndExpr1.place := t;
                             AndExpr1.code  := AndExpr2.code ++ NotExpr.code
                                            ++ [ t " = " AndExpr2.place
                                                   " AND " NotExpr.place ] }

OrExpr1 -> OrExpr2 op AndExpr    ; op in { OR, XOR }
                           { t := newTemp();
                             OrExpr1.place := t;
                             OrExpr1.code  := OrExpr2.code ++ AndExpr.code
                                            ++ [ t " = " OrExpr2.place
                                                   " " op " " AndExpr.place ] }
```

Fresh temporaries are produced by `newTemp()` as `t1, t2, t3, ...`.

The code above is written against the left-recursive forms (for the
standard SDT style). The implementation uses the equivalent LL(1) form
with `*Tail` loops, which produces identical TAC.
