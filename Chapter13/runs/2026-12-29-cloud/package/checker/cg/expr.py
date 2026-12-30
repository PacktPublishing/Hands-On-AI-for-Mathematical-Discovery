"""Arithmetic over invariants, parsed without eval: numbers, the
names in NAMES, + - * / ^, sqrt, and parentheses. Anything else is
rejected, so a string from a language model can be read safely."""

import re

import numpy as np
import sympy as sp

from .invariants import NAMES

TOKEN = re.compile(r"\s*(\d+(?:\.\d+)?|[A-Za-z_]\w*|\*\*|\S)")


class ParseError(ValueError):
    pass


def tokens(text):
    out = TOKEN.findall(text)
    if "".join(out) != re.sub(r"\s", "", text):
        raise ParseError(f"cannot read {text!r}")
    return ["^" if t == "**" else t for t in out] + ["END"]


def parse(text, names=NAMES):
    """Expression tree of nested tuples: ('+', a, b), ('neg', a),
    ('sqrt', a), a name, or a float."""
    ts, pos = tokens(text), 0

    def peek():
        return ts[pos]

    def take(expected=None):
        nonlocal pos
        t = ts[pos]
        if expected and t != expected:
            raise ParseError(f"expected {expected!r}, got {t!r}")
        pos += 1
        return t

    def expr():
        a = term()
        while peek() in "+-":
            a = (take(), a, term())
        return a

    def term():
        a = power()
        while peek() in ("*", "/"):
            a = (take(), a, power())
        return a

    def power():
        a = unary()
        if peek() == "^":
            take()
            return ("^", a, power())
        return a

    def unary():
        if peek() == "-":
            take()
            return ("neg", unary())
        return atom()

    def atom():
        t = take()
        if t == "(":
            a = expr()
            take(")")
            return a
        if t == "sqrt":
            take("(")
            a = expr()
            take(")")
            return ("sqrt", a)
        if t in names:
            return t
        if re.fullmatch(r"\d+(\.\d+)?", t):
            return float(t)
        raise ParseError(f"unknown token {t!r}")

    tree = expr()
    take("END")
    return tree


OPS = {"+": np.add, "-": np.subtract, "*": np.multiply,
       "/": np.divide, "^": np.power}


def evaluate(tree, cols):
    """Value of the tree on every row; cols maps names to columns.
    Division by zero gives inf or nan, never an exception."""
    with np.errstate(all="ignore"):
        if isinstance(tree, float):
            return np.full(len(cols["n"]), tree)
        if isinstance(tree, str):
            return cols[tree]
        if tree[0] == "neg":
            return -evaluate(tree[1], cols)
        if tree[0] == "sqrt":
            return np.sqrt(evaluate(tree[1], cols))
        return OPS[tree[0]](evaluate(tree[1], cols),
                            evaluate(tree[2], cols))


def to_sympy(tree):
    """The same tree as a SymPy expression, built node by node
    (sympify would call eval on the string)."""
    if isinstance(tree, float):
        return sp.Rational(tree).limit_denominator(1000)
    if isinstance(tree, str):
        return sp.Symbol(tree)
    args = [to_sympy(a) for a in tree[1:]]
    return {"neg": lambda a: -a, "sqrt": sp.sqrt,
            "+": sp.Add, "*": sp.Mul, "^": sp.Pow,
            "-": lambda a, b: a - b,
            "/": lambda a, b: a / b}[tree[0]](*args)


def size(tree):
    if isinstance(tree, (str, float)):
        return 1
    return 1 + sum(size(a) for a in tree[1:])
