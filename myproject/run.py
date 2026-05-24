from flask import Flask, render_template, request, jsonify
import random
import sys
import ast
import operator as op

sys.stdout.reconfigure(encoding='utf-8')

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False

response_map = {
    "sveiki": "Labdien, kā varu palīdzēt?",
    "čau": "Čau, kā varu palīdzēt?",
    "cau": "Čau, kā varu palīdzēt?",
    "labrīt": "Labrīt, kā varu palīdzēt?",
    "labvakar": "Labvakar, kā varu palīdzēt?",
    "labasdienas": "Labdien, kā varu palīdzēt?",
    "kā tev iet": "Man iet labi.",
    "ko tu dari": "Atbildu uz jautājumiem.",
    "kas tu esi": "Es esmu čatbots, izveidots ar Python.",
    "kas tevi izveidoja": "Neviens nekad man nepateica. Es vienkārīgi parādījos.",
    "kas ir kvadrātsakne": "Kvadrātsakne ir skaitlis, kurš reizināts pats ar sevi dod sākotnējo skaitli. Piemēram, √9 = 3.",
    "kas ir pi": "Pi (π) ir konstante ≈ 3.14159, ko izmanto riņķa aprēķinos.",
    "kas ir pitagora teorēma": "Pitagora teorēma: a² + b² = c², kur c ir hipotenūza.",
    "ko nozīmē integrālis": "Integrālis ir summa bezgalīgi mazu gabaliņu — izmanto laukumu aprēķinos.",
    "kas ir divplakņu kaktu ļeņķis": "Divplakņu kakta lineārais leņķis ir leņķis starp divām taisnēm, kas novilktas katrā no divām plaknēm caur vienu un to pašu divplakņu kakta šķautnes punktu un ir perpendikulāras šai šķautnei.",
    "man nav motivācijas": "Atrodi vieglu uzdevumu.",
    "es esmu noguris": "Tad ej atpūsties.",
    "pastāsti joku": "Kāpēc vista šķērsoja ceļu? Lai nokļūtu otrā pusē!",
    "atā": "Tiksimies atkal!",
    "uz redzēšanos": "Lai veicas!",
}

fallback_answers = [
    "Es nesapratu jautājumu.",
    "Varat paskaidrot precīzāk?",
    "Es vēl mācos atbildēt uz šo jautājumu.",
    "Mēģiniet uzrakstīt citādi."
]

ALLOWED_OPERATORS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.Mod: op.mod,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
}


def normalize_text(text):
    text = text.lower().strip()
    for char in '.,!?':
        text = text.replace(char, '')
    return text


def eval_node(node):
    if isinstance(node, ast.Expression):
        return eval_node(node.body)
    if isinstance(node, ast.BinOp):
        left = eval_node(node.left)
        right = eval_node(node.right)
        op_type = type(node.op)
        if op_type in ALLOWED_OPERATORS:
            return ALLOWED_OPERATORS[op_type](left, right)
        raise ValueError("Unsupported operator")
    if isinstance(node, ast.UnaryOp):
        operand = eval_node(node.operand)
        op_type = type(node.op)
        if op_type in ALLOWED_OPERATORS:
            return ALLOWED_OPERATORS[op_type](operand)
        raise ValueError("Unsupported unary operator")
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
    if isinstance(node, ast.Num):
        return node.n
    raise ValueError("Unsupported expression")


def try_eval_math(text):
    expr = text.replace('^', '**')
    expr = expr.replace('÷', '/')
    expr = expr.replace('×', '*')
    import re
    if not re.search(r'[0-9]', expr):
        return None
    expr = re.sub(r'[^0-9+\-*/%.() ]', '', expr)
    expr = expr.strip()
    if expr == '':
        return None
    try:
        parsed = ast.parse(expr, mode='eval')
        return eval_node(parsed)
    except Exception:
        return None


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/get-response", methods=["POST"])
def get_response():
    user_text = request.json.get("message", "")
    normalized = normalize_text(user_text)

    if normalized in response_map:
        return jsonify({"reply": response_map[normalized], "confidence": 1.0})

    math_result = try_eval_math(user_text)
    if math_result is not None:
        return jsonify({"reply": str(math_result), "confidence": 1.0})

    return jsonify({"reply": random.choice(fallback_answers), "confidence": 0.0})


if __name__ == "__main__":
    app.run(debug=True)
