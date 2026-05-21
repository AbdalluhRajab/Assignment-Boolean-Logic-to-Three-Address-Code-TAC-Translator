# Test Report — Boolean -> TAC Translator

All outputs below are the actual output of `python tests.py`.

## Required test cases

### 1. `a AND b OR NOT c`

```
t1 = a AND b
t2 = NOT c
t3 = t1 OR t2
```

Parse shape: `(a AND b) OR (NOT c)`  —  `AND` binds tighter than `OR`.

### 2. `NOT (a OR b) AND (c OR d)`

```
t1 = a OR b
t2 = NOT t1
t3 = c OR d
t4 = t2 AND t3
```

Parse shape: `(NOT (a OR b)) AND (c OR d)`.

### 3. `x XOR y AND z`   (custom operator)

```
t1 = y AND z
t2 = x XOR t1
```

Parse shape: `x XOR (y AND z)`  —  `XOR` sits at the same (lowest)
precedence as `OR`, so `AND` binds tighter.

## Trace — `(x AND y) OR NOT z`

Step-by-step generation of temporary variables:

| Step | Sub-expression seen | Action                                        | TAC emitted        |
| :--: | :------------------ | :-------------------------------------------- | :----------------- |
| 1    | `x AND y`           | pop operands `x`, `y`; allocate `t1`          | `t1 = x AND y`     |
| 2    | `NOT z`             | pop operand `z`; allocate `t2`                | `t2 = NOT z`       |
| 3    | `t1 OR t2`          | combine places `t1` and `t2`; allocate `t3`   | `t3 = t1 OR t2`    |

Final place: `t3`.

Full program output:

```
t1 = x AND y
t2 = NOT z
t3 = t1 OR t2
```

## Spec worked example — `NOT a OR (b AND c)`

```
t1 = NOT a
t2 = b AND c
t3 = t1 OR t2
```

Matches the expected output in the assignment brief.

## Additional sanity checks

| Input            | Output                        | Purpose                       |
| :--------------- | :---------------------------- | :---------------------------- |
| `NOT NOT a`      | `t1 = NOT a`, `t2 = NOT t1`   | right-associativity of `NOT`  |
| `true AND false` | `t1 = true AND false`         | boolean constants as operands |
| `a OR b AND c`   | `t1 = b AND c`, `t2 = a OR t1`| `AND` > `OR` precedence       |
| `a XOR b OR c`   | `t1 = a XOR b`, `t2 = t1 OR c`| `XOR`, `OR` left-associative  |

## Rejected inputs (error handling)

| Input        | Error                                                          |
| :----------- | :------------------------------------------------------------- |
| `a AND`      | `ParseError`: expected operand after AND                       |
| `(a OR b`    | `ParseError`: expected `)` before end of input                 |
| `a $$ b`     | `LexError`: unexpected character `$`                           |
| `a AND b c`  | `ParseError`: unexpected IDENT after a complete expression     |
| `a and b`    | `ParseError`: `and` is not a keyword (case-sensitive lexer)    |
