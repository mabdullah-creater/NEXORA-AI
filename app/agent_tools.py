
import ast
import operator
from datetime import datetime
from ddgs import DDGS


# SAFE CALCULATOR

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def calculate(expression: str):

    def evaluate(node):

        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:

            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise ValueError("Exponent too large")

            return OPERATORS[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](evaluate(node.operand))

        raise ValueError("Unsupported expression")

    try:
        tree = ast.parse(expression, mode="eval")
        return str(evaluate(tree.body))

    except Exception as error:
        return f"Calculation error: {error}"


# WEB SEARCH

def web_search(query: str):

    try:

        results = DDGS().text(query, max_results=5)

        if not results:
            return "No search results found."

        output = []

        for item in results:

            output.append(
                f"Title: {item.get('title', '')}\n"
                f"Summary: {item.get('body', '')}\n"
                f"URL: {item.get('href', '')}"
            )

        return "\n\n".join(output)

    except Exception as error:
        return f"Web search error: {error}"


# DATE AND TIME

def get_current_datetime():

    return datetime.now().astimezone().strftime(
        "%A, %d %B %Y | %I:%M:%S %p %Z"
    )


# AVAILABLE AGENT TOOLS

AVAILABLE_TOOLS = {
    "calculate": calculate,
    "web_search": web_search,
    "get_current_datetime": get_current_datetime,
}
