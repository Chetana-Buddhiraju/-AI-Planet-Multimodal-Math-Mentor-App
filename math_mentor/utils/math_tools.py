import ast
import math


_ALLOWED_NAMES = {
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log,
    "exp": math.exp,
    "pi": math.pi,
    "e": math.e,
}


class UnsafeExpressionError(ValueError):
    pass


def safe_eval(expr: str) -> float:
    tree = ast.parse(expr, mode="eval")

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom, ast.Lambda, ast.Attribute, ast.Subscript)):
            raise UnsafeExpressionError("Unsupported expression.")
        if isinstance(node, ast.Call) and not isinstance(node.func, ast.Name):
            raise UnsafeExpressionError("Unsupported function call.")
        if isinstance(node, ast.Name) and node.id not in _ALLOWED_NAMES:
            raise UnsafeExpressionError(f"Unknown name: {node.id}")

    return eval(compile(tree, "<expr>", "eval"), {"__builtins__": {}}, _ALLOWED_NAMES)
