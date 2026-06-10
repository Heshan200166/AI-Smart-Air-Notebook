from sympy import symbols, Eq, solve, sympify


class EquationSolver:
    def __init__(self):
        pass

    def solve_equation(self, expr: str):
        try:
            # Basic attempt: split on '='
            if '=' in expr:
                left, right = expr.split('=')
                eq = Eq(sympify(left), sympify(right))
                vars = list(eq.free_symbols)
                sol = solve(eq, vars)
            else:
                sym = sympify(expr)
                sol = solve(sym)
            return sol
        except Exception as e:
            return {"error": str(e)}
