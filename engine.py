import ast
import math
import operator
import re


class CalcError(Exception):
    pass


_BINARIOS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}
_UNARIOS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _evaluar(nodo):
    if isinstance(nodo, ast.Expression):
        return _evaluar(nodo.body)

    if isinstance(nodo, ast.Constant):
        if isinstance(nodo.value, (int, float)) and not isinstance(nodo.value, bool):
            return nodo.value
        raise CalcError("Expresión inválida")

    if isinstance(nodo, ast.BinOp) and type(nodo.op) in _BINARIOS:
        izq = _evaluar(nodo.left)
        der = _evaluar(nodo.right)
        if isinstance(nodo.op, ast.Pow) and abs(der) > 1000:
            raise CalcError("Exponente demasiado grande")
        return _BINARIOS[type(nodo.op)](izq, der)

    if isinstance(nodo, ast.UnaryOp) and type(nodo.op) in _UNARIOS:
        return _UNARIOS[type(nodo.op)](_evaluar(nodo.operand))

    if (
        isinstance(nodo, ast.Call)
        and isinstance(nodo.func, ast.Name)
        and nodo.func.id == "sqrt"
        and len(nodo.args) == 1
        and not nodo.keywords
    ):
        valor = _evaluar(nodo.args[0])
        if valor < 0:
            raise CalcError("Raíz de número negativo")
        return math.sqrt(valor)

    raise CalcError("Expresión inválida")


def _preparar(expr: str) -> str:
    s = expr
    s = s.replace("×", "*").replace("÷", "/").replace("−", "-").replace("^", "**")
    s = s.replace("π", "(" + repr(math.pi) + ")")

    s = re.sub(r"(\d+(?:\.\d+)?|\.\d+)%", r"(\1/100)", s)
    s = s.replace("√", "sqrt")

    s = re.sub(r"(\d|\))\s*(\(|sqrt)", r"\1*\2", s)
    s = re.sub(r"\)\s*(\d)", r")*\1", s)

    faltan = s.count("(") - s.count(")")
    if faltan > 0:
        s += ")" * faltan
    return s


def formatear(valor) -> str:
    if isinstance(valor, complex):
        raise CalcError("Resultado no real")
    try:
        if isinstance(valor, int) and abs(valor) < 10**15:
            texto = str(valor)
        else:
            valor = float(valor)
            if math.isnan(valor) or math.isinf(valor):
                raise CalcError("Resultado fuera de rango")
            if valor.is_integer() and abs(valor) < 1e15:
                texto = str(int(valor))
            else:
                texto = f"{valor:.10g}"
                if "e" in texto:
                    texto = texto.replace("e+", "E").replace("e", "E")
    except OverflowError:
        raise CalcError("Resultado fuera de rango")
    if texto == "-0":
        texto = "0"
    return texto.replace("-", "−")


def evaluar(expr: str) -> str:
    if not expr.strip():
        raise CalcError("Nada que calcular")
    try:
        arbol = ast.parse(_preparar(expr), mode="eval")
        return formatear(_evaluar(arbol))
    except CalcError:
        raise
    except ZeroDivisionError:
        raise CalcError("No se puede dividir entre 0")
    except OverflowError:
        raise CalcError("Resultado fuera de rango")
    except (SyntaxError, ValueError, TypeError, RecursionError, MemoryError):
        raise CalcError("Expresión inválida")
