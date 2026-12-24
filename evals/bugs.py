"""Bugs planted in a copy of calculator/ for the eval.

Each bug replaces `find` with `replace` in `file`. `find` must appear exactly once.
"""

BUGS = [
    {
        # Obvious: one operator does the wrong math.
        "name": "subtraction_reversed",
        "file": "pkg/calculator.py",
        "find": '"-": lambda a, b: a - b,',
        "replace": '"-": lambda a, b: b - a,',
    },
    {
        # Obvious: multiplication turned into power (3 * 4 gives 81).
        "name": "multiply_is_power",
        "file": "pkg/calculator.py",
        "find": '"*": lambda a, b: a * b,',
        "replace": '"*": lambda a, b: a**b,',
    },
    {
        # Medium: wrong operator precedence (the bug from the course).
        "name": "plus_precedence",
        "file": "pkg/calculator.py",
        "find": '"+": 1,',
        "replace": '"+": 3,',
    },
    {
        # Sneaky: operators of equal precedence become right-associative,
        # so 2 * 3 - 8 / 2 + 5 is computed as 6 - (4 + 5).
        "name": "right_associative",
        "file": "pkg/calculator.py",
        "find": "self.precedence[operators[-1]] >= self.precedence[token]",
        "replace": "self.precedence[operators[-1]] > self.precedence[token]",
    },
    {
        # Sneaky: off-by-one in the operand check, so "+ 3" crashes with
        # IndexError instead of raising a clear ValueError.
        "name": "operand_check_off_by_one",
        "file": "pkg/calculator.py",
        "find": "if len(values) < 2:",
        "replace": "if len(values) < 1:",
    },
    {
        # Control case: integer division. The tests only divide numbers that
        # divide evenly, so they don't catch this one. The runner should skip it.
        "name": "integer_division",
        "file": "pkg/calculator.py",
        "find": '"/": lambda a, b: a / b,',
        "replace": '"/": lambda a, b: a // b,',
    },
]
