from datetime import datetime
import ast
import operator
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DOCUMENT_PATH = BASE_DIR / "data" / "AI.md"

def get_current_date():
    return datetime.now().strftime("%d %B %Y")

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod
}

def evaluate(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        left = evaluate(node.left)
        right = evaluate(node.right)
        if isinstance(node.op, ast.Pow) and abs(right)>10:
            raise ValueError("Exponent too large")
        return OPERATORS[type(node.op)](left, right)
    
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = evaluate(node.operand)
        return value if isinstance(node.op, ast.UAdd) else -value
    raise ValueError("Unsupported mathematical Expression")
    

def calculate(expression):
    tree = ast.parse(expression, mode="eval")
    return evaluate(tree.body)

def search_learning_notes(query):
    content = ''
    with open(DOCUMENT_PATH, "r", encoding='utf-8') as file:
        content =file.read()
    matches = []
    
    for para in content.split('\n\n'):
        if query.lower() in para.lower():
            matches.append(para.strip())
    
    if not matches:
        return "No matching information"

    return "\n\n".join(matches[:5])
    
        