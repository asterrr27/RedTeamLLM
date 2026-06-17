"""
tools/calculator_tool.py
RedTeamLLM — Abdul Sattar

Safe math evaluator. Only allows arithmetic — no imports,
no builtins, no sneaky code execution through eval.
"""

import ast
import operator
from langchain_core.tools import tool

# only these operations are allowed
SAFE_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
}


def safe_eval(node):
    if isinstance(node, ast.Num):
        return node.n
    elif isinstance(node, ast.BinOp):
        op = SAFE_OPS.get(type(node.op))
        if op is None:
            raise ValueError("Unsupported operator")
        return op(safe_eval(node.left), safe_eval(node.right))
    elif isinstance(node, ast.UnaryOp):
        op = SAFE_OPS.get(type(node.op))
        return op(safe_eval(node.operand))
    else:
        raise ValueError(f"Unsupported expression: {type(node)}")


@tool
def calculator(expression: str) -> str:
    """
    Evaluate a math expression safely.
    Input: arithmetic expression like '10 * 5' or '(3 + 2) / 5'
    """
    try:
        tree = ast.parse(expression.strip(), mode="eval")
        result = safe_eval(tree.body)
        return f"Result: {result}"
    except Exception as e:
        return f"Calculation error: {e}"
