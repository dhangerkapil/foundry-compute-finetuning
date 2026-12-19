"""Repository-level hidden tests in a bounded interpreter, never Python exec/eval.

Revision 2.0.0 (T79). A candidate returns only the files it changed; the
grader overlays them on the task's buggy repository, loads modules through a
small allowlisted Python subset and runs every hidden test. This is not a
general Python sandbox. Unsupported syntax is reported separately and counts
as an unsuccessful repair.
"""
import ast
import copy
import datetime
import decimal
import difflib
import math
import operator

GRADER_REVISION = "2.0.0"
STEPS_PER_TEST = 200000
VALUE_UNITS_PER_TEST = 1000000
MAX_FILE_CHARS = 30000
MAX_REPO_CHARS = 90000
MAX_REPO_NODES = 30000

ROUNDING = {
    "ROUND_HALF_UP": decimal.ROUND_HALF_UP, "ROUND_HALF_EVEN": decimal.ROUND_HALF_EVEN,
    "ROUND_HALF_DOWN": decimal.ROUND_HALF_DOWN, "ROUND_DOWN": decimal.ROUND_DOWN,
    "ROUND_UP": decimal.ROUND_UP, "ROUND_FLOOR": decimal.ROUND_FLOOR,
    "ROUND_CEILING": decimal.ROUND_CEILING,
}
STDLIB = {
    "datetime": {"date": datetime.date, "timedelta": datetime.timedelta},
    "decimal": dict(ROUNDING, Decimal=decimal.Decimal),
    "math": {"floor": math.floor, "ceil": math.ceil, "isclose": math.isclose},
}
ALLOWED_NODES = (
    ast.Module, ast.Expr, ast.Import, ast.ImportFrom, ast.alias, ast.FunctionDef,
    ast.arguments, ast.arg, ast.Return, ast.Assign, ast.AugAssign, ast.If, ast.For,
    ast.While, ast.Break, ast.Continue, ast.Pass, ast.Name, ast.Load, ast.Store,
    ast.Constant, ast.List, ast.Tuple, ast.Set, ast.Dict, ast.BinOp, ast.UnaryOp,
    ast.BoolOp, ast.Compare, ast.IfExp, ast.Subscript, ast.Slice, ast.Attribute,
    ast.Call, ast.keyword, ast.ListComp, ast.SetComp, ast.DictComp,
    ast.GeneratorExp, ast.comprehension, ast.JoinedStr, ast.FormattedValue,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow,
    ast.USub, ast.UAdd, ast.Not, ast.And, ast.Or, ast.Eq, ast.NotEq, ast.Lt,
    ast.LtE, ast.Gt, ast.GtE, ast.In, ast.NotIn, ast.Is, ast.IsNot,
)
RUNTIME_ERRORS = (ArithmeticError, TypeError, ValueError, KeyError, IndexError, AttributeError)


class UnsupportedSyntax(Exception):
    pass


class BudgetExceeded(Exception):
    pass


class Returned(Exception):
    def __init__(self, value):
        self.value = value


class LoopBreak(Exception):
    pass


class LoopContinue(Exception):
    pass


class SafeCall:
    def __init__(self, function):
        self.function = function


class Function:
    def __init__(self, node, scope):
        self.node, self.scope = node, scope


class RepoModule:
    def __init__(self, name, scope):
        self.name, self.scope = name, scope


def validate_tree(tree):
    """Allowlist AST check, without compiling candidate code."""
    def visit(node, loop_depth):
        if not isinstance(node, ALLOWED_NODES):
            raise UnsupportedSyntax("syntax unsupported: " + type(node).__name__)
        if isinstance(node, ast.FunctionDef):
            args = node.args
            if node.decorator_list or args.vararg or args.kwarg or args.kwonlyargs or args.posonlyargs:
                raise UnsupportedSyntax("decorators, variadic and keyword-only parameters unsupported")
            if node.returns is not None or any(a.annotation is not None for a in args.args):
                raise UnsupportedSyntax("annotations unsupported")
            names = [a.arg for a in args.args]
            if len(names) != len(set(names)):
                raise UnsupportedSyntax("duplicate parameter name")
            loop_depth = 0
        if isinstance(node, (ast.Break, ast.Continue)) and not loop_depth:
            raise UnsupportedSyntax("loop control outside a loop")
        if isinstance(node, ast.Name) and node.id.startswith("__"):
            raise UnsupportedSyntax("dunder names unsupported")
        if isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            raise UnsupportedSyntax("private attributes unsupported")
        if isinstance(node, ast.Call):
            names = [k.arg for k in node.keywords]
            if None in names or len(names) != len(set(names)):
                raise UnsupportedSyntax("keyword unpacking or duplicate keyword")
        if isinstance(node, ast.FormattedValue) and node.conversion not in (-1, 115):
            raise UnsupportedSyntax("f-string conversion unsupported")
        for child in ast.iter_child_nodes(node):
            inner = loop_depth + 1 if isinstance(node, (ast.For, ast.While)) and child in node.body else loop_depth
            visit(child, inner)
    visit(tree, 0)


class Repository:
    """Parsed, validated source files. Modules load afresh for every test."""
    def __init__(self, files):
        if not isinstance(files, dict) or not files:
            raise UnsupportedSyntax("repository must be a non-empty mapping")
        self.trees = {}
        total, nodes = 0, 0
        for path, source in files.items():
            if not path.endswith(".py"):
                continue
            if not isinstance(source, str) or len(source) > MAX_FILE_CHARS:
                raise UnsupportedSyntax("file too large: " + path)
            total += len(source)
            tree = ast.parse(source)
            nodes += len(list(ast.walk(tree)))
            validate_tree(tree)
            self.trees[path[:-3].replace("/", ".")] = tree
        if total > MAX_REPO_CHARS or nodes > MAX_REPO_NODES:
            raise UnsupportedSyntax("repository too large")


class Interpreter:
    """No access to Python globals, files, networking, object introspection or exec."""
    def __init__(self, repository):
        self.repo = repository
        self.steps = STEPS_PER_TEST
        self.value_units = VALUE_UNITS_PER_TEST
        self.depth = 0
        self.modules = {}
        self.loading = set()
        self.builtins = {k: SafeCall(v) for k, v in {
            "abs": abs, "min": min, "max": max, "sum": sum, "len": len,
            "int": int, "float": float, "str": str, "bool": bool,
            "round": round, "ord": ord, "chr": chr, "divmod": divmod,
            "sorted": sorted, "reversed": lambda x: list(reversed(x)),
            "enumerate": lambda x, start=0: list(enumerate(x, start)),
            "zip": lambda *xs: list(zip(*xs)), "all": all, "any": any,
            "range": self.safe_range, "list": list, "tuple": tuple,
            "set": set, "dict": dict, "isinstance": isinstance,
        }.items()}

    # Module loading -----------------------------------------------------
    def module(self, name):
        if name in self.modules:
            return self.modules[name]
        if name not in self.repo.trees:
            raise UnsupportedSyntax("module not found: " + name)
        if name in self.loading:
            raise UnsupportedSyntax("circular import: " + name)
        self.loading.add(name)
        scope = dict(self.builtins)
        for node in self.repo.trees[name].body:
            self.tick()
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                self.import_node(node, scope)
            elif isinstance(node, ast.FunctionDef):
                scope[node.name] = Function(node, scope)
            elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                continue
            elif isinstance(node, ast.Assign):
                value = self.expr(node.value, scope)
                for target in node.targets:
                    self.assign(target, value, scope)
            else:
                raise UnsupportedSyntax("module may contain imports, constants and functions only")
        self.loading.discard(name)
        self.modules[name] = scope
        return scope

    def import_node(self, node, scope):
        if isinstance(node, ast.ImportFrom):
            if node.level:
                raise UnsupportedSyntax("relative imports unsupported")
            if node.module in STDLIB:
                for alias in node.names:
                    if alias.name not in STDLIB[node.module]:
                        raise UnsupportedSyntax("imported name not allowed")
                    value = STDLIB[node.module][alias.name]
                    scope[alias.asname or alias.name] = SafeCall(value) if callable(value) else value
                return
            source = self.module(node.module)
            for alias in node.names:
                if alias.name == "*" or alias.name not in source or alias.name in self.builtins and source[alias.name] is self.builtins[alias.name]:
                    raise UnsupportedSyntax("imported name unavailable: " + alias.name)
                scope[alias.asname or alias.name] = source[alias.name]
            return
        for alias in node.names:
            if alias.name in STDLIB:
                scope[alias.asname or alias.name] = ("module", alias.name)
            elif alias.asname:
                scope[alias.asname] = RepoModule(alias.name, self.module(alias.name))
            else:
                raise UnsupportedSyntax("use 'import package.module as name' or 'from ... import'")

    # Budgets ------------------------------------------------------------
    def tick(self):
        self.steps -= 1
        if self.steps < 0:
            raise BudgetExceeded("execution step budget exceeded")

    def safe_range(self, *args):
        value = range(*args)
        if len(value) > 20000:
            raise BudgetExceeded("range too large")
        return value

    def bound(self, value):
        pending = [(value, 0)]
        units = 0
        while pending:
            part, depth = pending.pop()
            if depth > 24:
                raise BudgetExceeded("value nesting too deep")
            cost = max(1, len(part)) if isinstance(part, (str, bytes, range)) else 1
            units += cost
            self.value_units -= cost
            if self.value_units < 0:
                raise BudgetExceeded("value traversal budget exceeded")
            if units > 50000:
                raise BudgetExceeded("expanded value too large")
            if isinstance(part, (list, tuple, set)):
                if len(part) > 10000:
                    raise BudgetExceeded("container too large")
                pending.extend((x, depth + 1) for x in part)
            elif isinstance(part, dict):
                if len(part) > 5000:
                    raise BudgetExceeded("mapping too large")
                pending.extend((x, depth + 1) for pair in part.items() for x in pair)
        if isinstance(value, (str, bytes, list, tuple, dict, set, range)) and len(value) > 20000:
            raise BudgetExceeded("value too large")
        if isinstance(value, int) and value.bit_length() > 2048:
            raise BudgetExceeded("integer too large")
        if isinstance(value, float) and not math.isfinite(value):
            raise BudgetExceeded("nonfinite number")
        if isinstance(value, decimal.Decimal) and (not value.is_finite() or abs(value.adjusted()) > 300):
            raise BudgetExceeded("decimal outside bounds")
        return value

    # Calls --------------------------------------------------------------
    def call(self, function, args, kwargs):
        self.tick()
        for value in list(args) + list(kwargs.values()):
            self.bound(value)
        if isinstance(function, SafeCall):
            if function.function is isinstance:
                return self.isinstance_check(args, kwargs)
            if any(isinstance(v, (SafeCall, Function, RepoModule)) for v in list(args) + list(kwargs.values())):
                raise UnsupportedSyntax("callable arguments to builtins are unsupported")
            if function.function in (str, int, float, decimal.Decimal) and any(isinstance(v, str) and len(v) > 4000 for v in args):
                raise BudgetExceeded("numeric/text conversion too large")
            return self.bound(function.function(*args, **kwargs))
        if not isinstance(function, Function):
            raise UnsupportedSyntax("call target not supported")
        self.depth += 1
        if self.depth > 60:
            raise BudgetExceeded("call depth exceeded")
        try:
            node = function.node
            names = [a.arg for a in node.args.args]
            if len(args) > len(names) or set(kwargs) - set(names):
                raise TypeError("arguments do not match function")
            scope = function.scope.copy()
            defaults = node.args.defaults
            for name, expression in zip(names[len(names) - len(defaults):], defaults):
                scope[name] = self.expr(expression, function.scope)
            for name, value in zip(names, args):
                if name in kwargs:
                    raise TypeError("duplicate argument")
                scope[name] = value
            scope.update(kwargs)
            if any(name not in scope for name in names):
                raise TypeError("missing argument")
            try:
                self.block(node.body, scope)
            except Returned as result:
                return self.bound(result.value)
            return None
        finally:
            self.depth -= 1

    def isinstance_check(self, args, kwargs):
        types = {str: str, int: int, float: float, bool: bool, list: list, dict: dict,
                 tuple: tuple, decimal.Decimal: decimal.Decimal}
        if kwargs or len(args) != 2:
            raise TypeError("isinstance takes two arguments")
        wanted = args[1] if isinstance(args[1], tuple) else (args[1],)
        resolved = []
        for item in wanted:
            if not isinstance(item, SafeCall) or item.function not in types:
                raise UnsupportedSyntax("isinstance type unsupported")
            resolved.append(types[item.function])
        return isinstance(args[0], tuple(resolved))

    def attribute(self, value, name):
        if name.startswith("_"):
            raise UnsupportedSyntax("private attribute")
        if isinstance(value, RepoModule):
            if name not in value.scope:
                raise UnsupportedSyntax("module member unavailable: " + name)
            return value.scope[name]
        if isinstance(value, SafeCall) and value.function is datetime.date and name in ("fromisoformat", "fromordinal"):
            return SafeCall(datetime.date.fromisoformat if name == "fromisoformat" else datetime.date.fromordinal)
        if isinstance(value, tuple) and len(value) == 2 and value[0] == "module":
            exports = STDLIB[value[1]]
            if name not in exports:
                raise UnsupportedSyntax("module member not supported")
            result = exports[name]
            return SafeCall(result) if callable(result) else result
        kind = type(value)
        # Explicit dispatch: the managed Python grader rejects getattr.
        if kind is str:
            exports = {"strip": value.strip, "lstrip": value.lstrip, "rstrip": value.rstrip,
                       "replace": value.replace, "upper": value.upper, "lower": value.lower,
                       "isdigit": value.isdigit, "isalpha": value.isalpha, "isalnum": value.isalnum,
                       "isupper": value.isupper, "islower": value.islower, "isspace": value.isspace,
                       "join": value.join, "startswith": value.startswith, "endswith": value.endswith,
                       "split": value.split, "splitlines": value.splitlines, "zfill": value.zfill,
                       "ljust": value.ljust, "rjust": value.rjust, "find": value.find,
                       "count": value.count, "partition": value.partition}
        elif kind is list:
            exports = {"append": value.append, "extend": value.extend, "insert": value.insert,
                       "pop": value.pop, "count": value.count, "index": value.index,
                       "sort": value.sort, "copy": value.copy, "remove": value.remove}
        elif kind is dict:
            exports = {"get": value.get, "items": value.items, "keys": value.keys,
                       "values": value.values, "setdefault": value.setdefault, "pop": value.pop,
                       "update": value.update, "copy": value.copy}
        elif kind is set:
            exports = {"add": value.add, "discard": value.discard}
        elif kind is datetime.date:
            exports = {"year": value.year, "month": value.month, "day": value.day,
                       "weekday": value.weekday, "isoformat": value.isoformat,
                       "toordinal": value.toordinal, "replace": value.replace}
        elif kind is datetime.timedelta:
            exports = {"days": value.days}
        elif kind is decimal.Decimal:
            exports = {"quantize": value.quantize, "scaleb": value.scaleb, "copy_abs": value.copy_abs}
        else:
            raise UnsupportedSyntax("attribute not supported: " + name)
        if name not in exports:
            raise UnsupportedSyntax("attribute not supported: " + name)
        result = exports[name]
        if not callable(result):
            return result

        def guarded(*args, **kwargs):
            if name == "scaleb" and args and abs(args[0]) > 100:
                raise BudgetExceeded("scale too large")
            if name in ("zfill", "ljust", "rjust") and args and isinstance(args[0], int) and args[0] > 10000:
                raise BudgetExceeded("padding too large")
            if name == "replace" and len(args) > 1 and len(value) * max(1, len(args[1])) > 20000:
                raise BudgetExceeded("replacement too large")
            if name == "join" and args and sum(len(str(x)) for x in args[0]) + len(value) * len(args[0]) > 20000:
                raise BudgetExceeded("joined string too large")
            answer = result(*args, **kwargs)
            self.bound(value)
            if name in ("items", "keys", "values"):
                answer = list(answer)
            return self.bound(answer)
        return SafeCall(guarded)

    # Statements and expressions -----------------------------------------
    def assign(self, target, value, scope):
        self.tick()
        if isinstance(target, ast.Name):
            scope[target.id] = self.bound(value)
        elif isinstance(target, (ast.Tuple, ast.List)):
            value = list(value)
            if len(target.elts) != len(value):
                raise ValueError("unpack length mismatch")
            for item, part in zip(target.elts, value):
                self.assign(item, part, scope)
        elif isinstance(target, ast.Subscript):
            container = self.expr(target.value, scope)
            if not isinstance(container, (list, dict)):
                raise UnsupportedSyntax("assignment target unsupported")
            container[self.expr(target.slice, scope)] = value
            self.bound(container)
        else:
            raise UnsupportedSyntax("assignment target unsupported")

    def binary(self, op, left, right):
        if isinstance(op, ast.Mult):
            for seq, count in ((left, right), (right, left)):
                if isinstance(seq, (str, list, tuple)) and isinstance(count, int) and len(seq) * max(0, count) > 20000:
                    raise BudgetExceeded("repetition too large")
        if isinstance(op, ast.Pow) and (not isinstance(right, (int, float, decimal.Decimal)) or abs(right) > 400 or abs(left) > 1e12):
            raise BudgetExceeded("power too large")
        operators = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
                     ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
                     ast.Mod: operator.mod, ast.Pow: operator.pow}
        if isinstance(left, str) and isinstance(op, ast.Mod):
            raise UnsupportedSyntax("string formatting unsupported")
        return self.bound(operators[type(op)](left, right))

    def formatted(self, node, scope):
        value = self.expr(node.value, scope)
        spec = ""
        if node.format_spec is not None:
            for part in node.format_spec.values:
                if not isinstance(part, ast.Constant):
                    raise UnsupportedSyntax("dynamic format spec unsupported")
                spec += part.value
        digits = ""
        for char in spec + " ":
            if char.isdigit():
                digits += char
            else:
                if digits and int(digits) > 1000:
                    raise BudgetExceeded("format width too large")
                digits = ""
        if isinstance(value, (SafeCall, Function, RepoModule)):
            raise UnsupportedSyntax("formatting callables unsupported")
        return format(value, spec)

    def expr(self, node, scope):
        self.tick()
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (str, int, float, bool)) or node.value is None:
                return self.bound(node.value)
            raise UnsupportedSyntax("constant unsupported")
        if isinstance(node, ast.Name):
            if node.id not in scope:
                raise UnsupportedSyntax("name unavailable: " + node.id)
            return scope[node.id]
        if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            values = [self.expr(x, scope) for x in node.elts]
            return self.bound({ast.List: list, ast.Tuple: tuple, ast.Set: set}[type(node)](values))
        if isinstance(node, ast.Dict):
            if any(k is None for k in node.keys):
                raise UnsupportedSyntax("mapping unpack unsupported")
            return self.bound({self.expr(k, scope): self.expr(v, scope) for k, v in zip(node.keys, node.values)})
        if isinstance(node, ast.BinOp):
            return self.binary(node.op, self.expr(node.left, scope), self.expr(node.right, scope))
        if isinstance(node, ast.UnaryOp):
            operators = {ast.USub: operator.neg, ast.UAdd: operator.pos, ast.Not: operator.not_}
            return self.bound(operators[type(node.op)](self.expr(node.operand, scope)))
        if isinstance(node, ast.BoolOp):
            value = None
            for part in node.values:
                value = self.expr(part, scope)
                if isinstance(node.op, ast.And) and not value or isinstance(node.op, ast.Or) and value:
                    break
            return value
        if isinstance(node, ast.Compare):
            operators = {ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt,
                         ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge,
                         ast.In: lambda a, b: a in b, ast.NotIn: lambda a, b: a not in b,
                         ast.Is: operator.is_, ast.IsNot: operator.is_not}
            left = self.expr(node.left, scope)
            for op, other in zip(node.ops, node.comparators):
                right = self.expr(other, scope)
                if not operators[type(op)](left, right):
                    return False
                left = right
            return True
        if isinstance(node, ast.IfExp):
            return self.expr(node.body if self.expr(node.test, scope) else node.orelse, scope)
        if isinstance(node, ast.Subscript):
            return self.bound(self.expr(node.value, scope)[self.expr(node.slice, scope)])
        if isinstance(node, ast.Slice):
            return slice(*(self.expr(x, scope) if x else None for x in (node.lower, node.upper, node.step)))
        if isinstance(node, ast.Attribute):
            return self.attribute(self.expr(node.value, scope), node.attr)
        if isinstance(node, ast.Call):
            if any(isinstance(x, ast.Starred) for x in node.args):
                raise UnsupportedSyntax("star arguments unsupported")
            return self.call(self.expr(node.func, scope), [self.expr(x, scope) for x in node.args],
                             {x.arg: self.expr(x.value, scope) for x in node.keywords})
        if isinstance(node, ast.JoinedStr):
            parts = []
            for part in node.values:
                parts.append(part.value if isinstance(part, ast.Constant) else self.formatted(part, scope))
            return self.bound("".join(parts))
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
            output = []

            def walk(index, local):
                if index == len(node.generators):
                    output.append((self.expr(node.key, local), self.expr(node.value, local)) if isinstance(node, ast.DictComp) else self.expr(node.elt, local))
                    self.bound(output)
                    return
                gen = node.generators[index]
                if gen.is_async:
                    raise UnsupportedSyntax("async unsupported")
                for value in self.expr(gen.iter, local):
                    self.tick()
                    inner = local.copy()
                    self.assign(gen.target, value, inner)
                    if all(self.expr(cond, inner) for cond in gen.ifs):
                        walk(index + 1, inner)
            walk(0, scope.copy())
            return dict(output) if isinstance(node, ast.DictComp) else set(output) if isinstance(node, ast.SetComp) else output
        raise UnsupportedSyntax("expression unsupported: " + type(node).__name__)

    def block(self, nodes, scope):
        for node in nodes:
            self.tick()
            if isinstance(node, ast.Return):
                raise Returned(self.expr(node.value, scope) if node.value else None)
            elif isinstance(node, ast.Assign):
                value = self.expr(node.value, scope)
                for target in node.targets:
                    self.assign(target, value, scope)
            elif isinstance(node, ast.AugAssign):
                self.assign(node.target, self.binary(node.op, self.expr(node.target, scope), self.expr(node.value, scope)), scope)
            elif isinstance(node, ast.Expr):
                self.expr(node.value, scope)
            elif isinstance(node, ast.If):
                self.block(node.body if self.expr(node.test, scope) else node.orelse, scope)
            elif isinstance(node, (ast.For, ast.While)):
                exhausted = True
                iterator = iter(self.expr(node.iter, scope)) if isinstance(node, ast.For) else None
                while True:
                    self.tick()
                    if iterator is None:
                        if not self.expr(node.test, scope):
                            break
                    else:
                        try:
                            item = next(iterator)
                        except StopIteration:
                            break
                        self.assign(node.target, item, scope)
                    try:
                        self.block(node.body, scope)
                    except LoopContinue:
                        continue
                    except LoopBreak:
                        exhausted = False
                        break
                if exhausted:
                    self.block(node.orelse, scope)
            elif isinstance(node, ast.Break):
                raise LoopBreak()
            elif isinstance(node, ast.Continue):
                raise LoopContinue()
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                self.import_node(node, scope)
            elif isinstance(node, ast.FunctionDef):
                scope[node.name] = Function(node, scope)
            elif isinstance(node, ast.Pass):
                continue
            else:
                raise UnsupportedSyntax("statement unsupported: " + type(node).__name__)

    def run(self, call, args, kwargs):
        module_name, _, function_name = call.rpartition(".")
        scope = self.module(module_name)
        function = scope.get(function_name)
        if not isinstance(function, Function):
            raise UnsupportedSyntax("function under test missing: " + call)
        return self.call(function, copy.deepcopy(args), copy.deepcopy(kwargs or {}))


def equivalent(actual, expected):
    if isinstance(expected, bool) or expected is None:
        return actual is expected
    if isinstance(expected, (int, float)):
        return isinstance(actual, (int, float)) and not isinstance(actual, bool) and math.isclose(float(actual), float(expected), rel_tol=1e-9, abs_tol=1e-9)
    if isinstance(expected, list):
        return isinstance(actual, (list, tuple)) and len(actual) == len(expected) and all(equivalent(a, b) for a, b in zip(actual, expected))
    if isinstance(expected, dict):
        return isinstance(actual, dict) and set(actual.keys()) == set(expected.keys()) and all(equivalent(actual[k], v) for k, v in expected.items())
    return type(actual) is type(expected) and actual == expected


def run_suite(files, tests):
    """Run every hidden test against one repository. Returns per-test outcomes."""
    repository = Repository(files)
    outcomes = []
    for test in tests:
        try:
            actual = Interpreter(repository).run(test["call"], test.get("args", []), test.get("kwargs"))
            outcomes.append("pass" if equivalent(actual, test["expected"]) else "fail")
        except RUNTIME_ERRORS as exc:
            outcomes.append("error:" + type(exc).__name__)
    return outcomes


def parse_files(text, allowed_paths):
    """Read '### FILE: path' headers, each followed by one fenced Python block."""
    lines = (text or "").splitlines()
    files, index = {}, 0
    while index < len(lines):
        line = lines[index].strip()
        if line.startswith("### FILE:"):
            path = line[len("### FILE:"):].strip().strip("`")
            index += 1
            while index < len(lines) and not lines[index].strip():
                index += 1
            if index >= len(lines) or lines[index].strip() not in ("```", "```python", "```py"):
                raise UnsupportedSyntax("expected a fenced code block after " + path)
            index += 1
            body = []
            while index < len(lines) and lines[index].strip() != "```":
                body.append(lines[index])
                index += 1
            if index >= len(lines):
                raise UnsupportedSyntax("unterminated code block for " + path)
            if path not in allowed_paths:
                raise UnsupportedSyntax("file not in repository: " + path)
            if path in files:
                raise UnsupportedSyntax("file returned twice: " + path)
            files[path] = "\n".join(body) + "\n"
        index += 1
    return files


def changed_lines(before, after):
    a, b = before.strip().splitlines(), after.strip().splitlines()
    return sum(max(j - i, l - k) for tag, i, j, k, l in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes() if tag != "equal")


def evaluate(text, item):
    result = {"passed": 0, "total": 0, "pass_at_1": False, "reward": 0.0, "error": None,
              "outcome": "incorrect", "files_changed": 0, "grader_revision": GRADER_REVISION}
    try:
        buggy = item["repo_files"]
        tests = item["hidden_tests"]
        result["total"] = len(tests)
        changes = parse_files(text, [p for p in buggy if p.endswith(".py")])
        if not changes:
            result.update(outcome="no_files", error="no '### FILE:' blocks found")
            return result
        merged = dict(buggy)
        merged.update(changes)
        result["files_changed"] = sum(1 for p in changes if changes[p].strip() != buggy[p].strip())
        outcomes = run_suite(merged, tests)
        result["passed"] = outcomes.count("pass")
        errors = [o for o in outcomes if o.startswith("error:")]
        result["error"] = errors[0][6:] if errors else None
        result["pass_at_1"] = bool(tests) and result["passed"] == len(tests)
        result["outcome"] = "passed" if result["pass_at_1"] else "runtime_error" if errors else "incorrect"
        total_lines = sum(len(buggy[p].strip().splitlines()) for p in buggy if p.endswith(".py"))
        edited = sum(changed_lines(buggy[p], changes[p]) for p in changes)
        allowance = int(item.get("reference_changed_lines", 1))
        penalty = 0.05 * min(1.0, max(0, edited - allowance) / max(1, total_lines))
        result["edit_penalty"] = round(penalty, 8)
        # Partial test success is diagnostic only; reward needs every hidden test.
        result["reward"] = round(1.0 - penalty, 8) if result["pass_at_1"] else 0.0
    except (UnsupportedSyntax, SyntaxError, LoopBreak, LoopContinue, BudgetExceeded, RecursionError) as exc:
        result.update(outcome="unsupported_syntax" if isinstance(exc, (UnsupportedSyntax, SyntaxError, LoopBreak, LoopContinue)) else "execution_limit",
                      error=str(exc)[:180] or type(exc).__name__, reward=0.0, pass_at_1=False)
    except Exception as exc:
        result.update(outcome="grader_error", error=type(exc).__name__ + ": " + str(exc)[:150], reward=0.0, pass_at_1=False)
    return result


def grade(sample, item):
    return evaluate(sample.get("output_text", ""), item)["reward"]


def python_grader():
    # Source ends before this local packaging helper; no repository import at runtime.
    from pathlib import Path
    source = Path(__file__).read_text(encoding="utf-8").split("\ndef python_grader():", 1)[0]
    return {"type": "python", "name": "fsi_repo_hidden_tests", "source": source}


def check_codebase(folder):
    """Maintainer check for one codebase folder (FORMAT.md). Not part of the grader."""
    import json
    from pathlib import Path
    root = Path(folder)
    files = {p.relative_to(root / "repo").as_posix(): p.read_text(encoding="utf-8")
             for p in sorted((root / "repo").rglob("*")) if p.is_file() and p.suffix in (".py", ".md")}
    tests = json.loads((root / "tests.json").read_text(encoding="utf-8"))
    bugs = json.loads((root / "bugs.json").read_text(encoding="utf-8"))
    report = {"codebase": root.name, "tests": len(tests), "bugs": len(bugs), "problems": []}
    ids = [t["id"] for t in tests]
    if len(ids) != len(set(ids)):
        report["problems"].append("duplicate test ids")

    def apply(base, edits, label):
        out = dict(base)
        for edit in edits:
            text = out.get(edit["file"])
            if text is None or text.count(edit["find"]) != 1:
                report["problems"].append(label + ": find text not unique in " + edit["file"])
                return None
            out[edit["file"]] = text.replace(edit["find"], edit["replace"])
        return out

    def suite(repo, label):
        try:
            return run_suite(repo, tests)
        except (UnsupportedSyntax, SyntaxError, BudgetExceeded) as exc:
            report["problems"].append(label + ": " + type(exc).__name__ + ": " + str(exc)[:160])
            return None

    reference = suite(files, "reference")
    if reference is not None:
        bad = [t["id"] for t, o in zip(tests, reference) if o != "pass"]
        report["reference_failures"] = bad
        if bad:
            report["problems"].append("reference fails " + ", ".join(bad[:8]))
    report["bug_results"] = {}
    for bug in bugs:
        buggy = apply(files, bug["edits"], bug["id"])
        if buggy is None:
            continue
        outcome = suite(buggy, bug["id"])
        if outcome is None:
            continue
        failing = [t["id"] for t, o in zip(tests, outcome) if o != "pass"]
        entry = {"failing_tests": len(failing), "files": sorted({e["file"] for e in bug["edits"]}), "near_miss": []}
        if not failing:
            report["problems"].append(bug["id"] + ": bug passes every test")
        for n, near in enumerate(bug.get("near_miss", [])):
            patched = apply(buggy, near["edits"], bug["id"] + " near-miss " + str(n))
            if patched is None:
                continue
            near_out = suite(patched, bug["id"] + " near-miss " + str(n))
            if near_out is None:
                continue
            near_failing = sum(1 for o in near_out if o != "pass")
            entry["near_miss"].append(near_failing)
            if not near_failing:
                report["problems"].append(bug["id"] + ": near miss " + str(n) + " passes every test")
        report["bug_results"][bug["id"]] = entry
    combined = dict(files)
    for bug in bugs:
        nxt = apply(combined, bug["edits"], "combined " + bug["id"])
        combined = nxt if nxt is not None else combined
    if suite(combined, "all bugs together") is None:
        report["problems"].append("all bugs together do not load")
    report["multi_file_bugs"] = sum(1 for b in bugs if len({e["file"] for e in b["edits"]}) > 1)
    report["ok"] = not report["problems"]
    return report


if __name__ == "__main__":
    import json
    import sys
    if len(sys.argv) == 3 and sys.argv[1] == "--check-codebase":
        print(json.dumps(check_codebase(sys.argv[2]), indent=2))
    else:
        print("usage: repo_grader.py --check-codebase <folder>")
