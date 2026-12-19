"""Deterministic hidden tests in a bounded interpreter, never Python exec/eval.

This is an intentionally small Python subset, not a general Python sandbox.
Unsupported syntax is reported separately and counts as an unsuccessful repair.
"""
import ast
import copy
import datetime
import decimal
import difflib
import math
import operator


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
        # Resolve module names when called, including imports after the def.
        # call() makes the separate local scope used for this invocation.
        self.node, self.scope = node, scope


def validate_syntax(tree):
    """Check lexical errors ast.parse accepts, without compiling candidate code."""
    def visit(node, loop_depth=0):
        if isinstance(node, ast.ClassDef):
            raise UnsupportedSyntax("classes are unsupported")
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            args = node.args
            parameters = args.posonlyargs + args.args + args.kwonlyargs
            parameters += [arg for arg in (args.vararg, args.kwarg) if arg is not None]
            names = [arg.arg for arg in parameters]
            if len(names) != len(set(names)):
                raise UnsupportedSyntax("duplicate parameter name")
            loop_depth = 0
        if isinstance(node, (ast.Break, ast.Continue)) and not loop_depth:
            raise UnsupportedSyntax("loop control outside a loop")
        if isinstance(node, ast.Call):
            names = [keyword.arg for keyword in node.keywords if keyword.arg is not None]
            if len(names) != len(set(names)):
                raise UnsupportedSyntax("duplicate keyword argument")
        if isinstance(node, (ast.For, ast.While, ast.AsyncFor)):
            for child in ast.iter_child_nodes(node):
                # A loop's else suite is outside that loop's control context.
                visit(child, loop_depth + 1 if child in node.body else loop_depth)
        else:
            for child in ast.iter_child_nodes(node):
                visit(child, loop_depth)
    visit(tree)


class Interpreter:
    """No access to Python globals, files, networking, object introspection or exec."""
    def __init__(self, source, function_name, steps=20000):
        if not isinstance(source, str) or len(source) > 16000:
            raise UnsupportedSyntax("source must be text of at most 16000 characters")
        self.steps = steps
        self.value_units = 100000
        self.depth = 0
        tree = ast.parse(source)
        if len(list(ast.walk(tree))) > 2500:
            raise UnsupportedSyntax("AST too large")
        validate_syntax(tree)
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and node.id.startswith("_"):
                raise UnsupportedSyntax("private names are not supported")
            if isinstance(node, ast.Attribute) and node.attr.startswith("_"):
                raise UnsupportedSyntax("private attributes are not supported")
        self.scope = {k: SafeCall(v) for k, v in {
            "abs": abs, "min": min, "max": max, "sum": sum, "len": len,
            "int": int, "float": float, "str": str, "bool": bool,
            "round": round, "ord": ord, "chr": chr,
            "sorted": sorted, "reversed": lambda x: list(reversed(x)),
            "enumerate": lambda x, start=0: list(enumerate(x, start)),
            "zip": lambda *xs: list(zip(*xs)), "all": all, "any": any,
            "range": self.safe_range, "list": list, "tuple": tuple,
            "set": set, "dict": dict,
        }.items()}
        for node in tree.body:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                self.import_node(node, self.scope)
            elif isinstance(node, ast.FunctionDef):
                self.define(node, self.scope)
            elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                continue
            else:
                raise UnsupportedSyntax("module may contain imports and function definitions only")
        if function_name not in self.scope or not isinstance(self.scope[function_name], Function):
            raise UnsupportedSyntax("required function missing")
        self.entry = self.scope[function_name]

    def tick(self):
        self.steps -= 1
        if self.steps < 0:
            raise BudgetExceeded("20000-node execution budget exceeded")

    def safe_range(self, *args):
        value = range(*args)
        if len(value) > 10000:
            raise BudgetExceeded("range too large")
        return value

    def bound(self, value):
        # Bound the expanded value tree, including repeated references. This stops
        # cheap nested containers from becoming huge inside str(), join or copy.
        pending=[(value,0)]
        units=0
        while pending:
            part,depth=pending.pop()
            if depth>24:
                raise BudgetExceeded("value nesting too deep")
            cost=max(1,len(part)) if isinstance(part,(str,bytes,range)) else 1
            units+=cost
            # Bound total scanning work as well as each individual value. A
            # candidate cannot repeatedly reassign a large, already-built list
            # for only the few AST ticks needed to name it. Range lengths also
            # charge work hidden inside native builtins such as sum(range(...)).
            self.value_units-=cost
            if self.value_units<0:
                raise BudgetExceeded("100000-unit value traversal budget exceeded")
            if units>10000:
                raise BudgetExceeded("expanded value too large")
            if isinstance(part,(list,tuple,set)):
                if len(part)>10000:
                    raise BudgetExceeded("container too large")
                pending.extend((x,depth+1) for x in part)
            elif isinstance(part,dict):
                if len(part)>5000:
                    raise BudgetExceeded("mapping too large")
                pending.extend((x,depth+1) for pair in part.items() for x in pair)
        if isinstance(value, (str, bytes, list, tuple, dict, set, range)) and len(value) > 10000:
            raise BudgetExceeded("value too large")
        if isinstance(value, int) and value.bit_length() > 2048:
            raise BudgetExceeded("integer too large")
        if isinstance(value, float) and not math.isfinite(value):
            raise BudgetExceeded("nonfinite number")
        if isinstance(value, decimal.Decimal) and (not value.is_finite() or abs(value.adjusted()) > 300):
            raise BudgetExceeded("decimal outside bounds")
        return value

    def import_node(self, node, scope):
        allowed = {
            "datetime": {"date": datetime.date, "timedelta": datetime.timedelta},
            "decimal": {"Decimal": decimal.Decimal, "ROUND_HALF_UP": decimal.ROUND_HALF_UP,
                        "ROUND_HALF_EVEN": decimal.ROUND_HALF_EVEN, "ROUND_DOWN": decimal.ROUND_DOWN},
            "math": {"floor": math.floor, "ceil": math.ceil, "isclose": math.isclose},
        }
        if isinstance(node, ast.ImportFrom):
            if node.level or node.module not in allowed:
                raise UnsupportedSyntax("import not allowed")
            for alias in node.names:
                if alias.name not in allowed[node.module]:
                    raise UnsupportedSyntax("imported name not allowed")
                value = allowed[node.module][alias.name]
                scope[alias.asname or alias.name] = SafeCall(value) if callable(value) else value
        else:
            for alias in node.names:
                if alias.name not in allowed:
                    raise UnsupportedSyntax("import not allowed")
                scope[alias.asname or alias.name] = ("module", alias.name)

    def define(self, node, scope):
        if node.decorator_list or node.args.vararg or node.args.kwarg or node.args.kwonlyargs:
            raise UnsupportedSyntax("decorators and variadic functions not supported")
        scope[node.name] = Function(node, scope)

    def call(self, function, args, kwargs):
        self.tick()
        for value in list(args) + list(kwargs.values()):
            self.bound(value)
        if isinstance(function, SafeCall):
            if any(isinstance(value, (SafeCall, Function)) for value in list(args) + list(kwargs.values())):
                raise UnsupportedSyntax("callable arguments to builtins are unsupported")
            if function.function in (str, int, float, decimal.Decimal) and any(isinstance(v, str) and len(v) > 4000 for v in args):
                raise BudgetExceeded("numeric/text conversion too large")
            return self.bound(function.function(*args, **kwargs))
        if not isinstance(function, Function):
            raise UnsupportedSyntax("call target not supported")
        self.depth += 1
        if self.depth > 30:
            raise BudgetExceeded("call depth exceeded")
        node = function.node
        names = [a.arg for a in node.args.posonlyargs + node.args.args]
        if len(args) > len(names) or set(kwargs) - set(names):
            raise TypeError("arguments do not match function")
        scope = function.scope.copy()
        defaults = node.args.defaults
        for name, expression in zip(names[len(names)-len(defaults):], defaults):
            scope[name] = self.expr(expression, scope)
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
        finally:
            self.depth -= 1
        return None

    def attribute(self, value, name):
        if name.startswith("_"):
            raise UnsupportedSyntax("private attribute")
        if isinstance(value, SafeCall) and value.function is datetime.date and name == "fromisoformat":
            return SafeCall(datetime.date.fromisoformat)
        if isinstance(value, tuple) and len(value) == 2 and value[0] == "module":
            exports = {
                "datetime": {"date": datetime.date, "timedelta": datetime.timedelta},
                "decimal": {"Decimal": decimal.Decimal, "ROUND_HALF_UP": decimal.ROUND_HALF_UP,
                            "ROUND_HALF_EVEN": decimal.ROUND_HALF_EVEN, "ROUND_DOWN": decimal.ROUND_DOWN},
                "math": {"floor": math.floor, "ceil": math.ceil, "isclose": math.isclose},
            }
            if name not in exports[value[1]]:
                raise UnsupportedSyntax("module member not supported")
            result = exports[value[1]][name]
            return SafeCall(result) if callable(result) else result
        members = {str: {"strip", "replace", "upper", "lower", "isdigit", "isalpha", "isalnum", "join", "startswith", "endswith", "split", "zfill"},
                   list: {"append", "count", "index"}, dict: {"get", "items", "keys", "values"},
                   datetime.date: {"year", "month", "day", "weekday", "isoformat", "toordinal"},
                   datetime.timedelta: {"days"}, decimal.Decimal: {"quantize", "scaleb"}}
        if type(value) not in members or name not in members[type(value)]:
            raise UnsupportedSyntax("attribute not supported: " + name)
        # Explicit dispatch is compatible with the managed Python grader, whose
        # validator rejects getattr even after an allowlist check.
        if type(value) is str:
            exports={"strip":value.strip,"replace":value.replace,"upper":value.upper,
                     "lower":value.lower,"isdigit":value.isdigit,"isalpha":value.isalpha,
                     "isalnum":value.isalnum,"join":value.join,"startswith":value.startswith,
                     "endswith":value.endswith,"split":value.split,"zfill":value.zfill}
        elif type(value) is list:
            exports={"append":value.append,"count":value.count,"index":value.index}
        elif type(value) is dict:
            exports={"get":value.get,"items":value.items,"keys":value.keys,"values":value.values}
        elif type(value) is datetime.date:
            exports={"year":value.year,"month":value.month,"day":value.day,
                     "weekday":value.weekday,"isoformat":value.isoformat,"toordinal":value.toordinal}
        elif type(value) is datetime.timedelta:
            exports={"days":value.days}
        else:
            exports={"quantize":value.quantize,"scaleb":value.scaleb}
        result = exports[name]
        if callable(result):
            def guarded(*args, **kwargs):
                if name in {"scaleb"} and args and abs(args[0]) > 100:
                    raise BudgetExceeded("scale too large")
                if name == "zfill" and args and args[0]>10000:
                    raise BudgetExceeded("padding too large")
                if name == "replace" and len(args) > 1 and len(value) * max(1, len(args[1])) > 10000:
                    raise BudgetExceeded("replacement too large")
                if name == "join" and args and sum(len(str(x)) for x in args[0]) + len(value) * len(args[0]) > 10000:
                    raise BudgetExceeded("joined string too large")
                answer = result(*args, **kwargs)
                self.bound(value)
                if name in {"items", "keys", "values"}:
                    answer = list(answer)
                return self.bound(answer)
            return SafeCall(guarded)
        return result

    def assign(self, target, value, scope):
        self.tick()
        if isinstance(target, ast.Name):
            scope[target.id] = self.bound(value)
        elif isinstance(target, (ast.Tuple, ast.List)):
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
        if isinstance(op, ast.Mult) and isinstance(left, (str, list, tuple)) and isinstance(right, int) and len(left)*max(0,right)>10000:
            raise BudgetExceeded("repetition too large")
        if isinstance(op, ast.Mult) and isinstance(right, (str, list, tuple)) and isinstance(left, int) and len(right)*max(0,left)>10000:
            raise BudgetExceeded("repetition too large")
        if isinstance(op, ast.Pow) and (not isinstance(right, (int,float)) or abs(right)>100 or abs(left)>1e12):
            raise BudgetExceeded("power too large")
        operators = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
                     ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
                     ast.Mod: operator.mod, ast.Pow: operator.pow}
        if type(op) not in operators:
            raise UnsupportedSyntax("binary operator unsupported")
        if isinstance(left, str) and isinstance(op, ast.Mod):
            raise UnsupportedSyntax("string formatting unsupported")
        return self.bound(operators[type(op)](left, right))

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
            return self.bound({self.expr(k, scope): self.expr(v, scope) for k,v in zip(node.keys,node.values)})
        if isinstance(node, ast.BinOp):
            return self.binary(node.op, self.expr(node.left, scope), self.expr(node.right, scope))
        if isinstance(node, ast.UnaryOp):
            operators = {ast.USub: operator.neg, ast.UAdd: operator.pos, ast.Not: operator.not_}
            if type(node.op) not in operators:
                raise UnsupportedSyntax("unary operator unsupported")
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
                         ast.In: lambda a,b:a in b, ast.NotIn:lambda a,b:a not in b,
                         ast.Is: operator.is_, ast.IsNot: operator.is_not}
            left = self.expr(node.left, scope)
            for op, other in zip(node.ops,node.comparators):
                right = self.expr(other, scope)
                if type(op) not in operators:
                    raise UnsupportedSyntax("comparison unsupported")
                if not operators[type(op)](left,right):
                    return False
                left = right
            return True
        if isinstance(node, ast.IfExp):
            return self.expr(node.body if self.expr(node.test,scope) else node.orelse, scope)
        if isinstance(node, ast.Subscript):
            return self.bound(self.expr(node.value,scope)[self.expr(node.slice,scope)])
        if isinstance(node, ast.Slice):
            return slice(*(self.expr(x,scope) if x else None for x in (node.lower,node.upper,node.step)))
        if isinstance(node, ast.Attribute):
            return self.attribute(self.expr(node.value,scope),node.attr)
        if isinstance(node, ast.Call):
            if any(x.arg is None for x in node.keywords) or any(isinstance(x,ast.Starred) for x in node.args):
                raise UnsupportedSyntax("star arguments unsupported")
            return self.call(self.expr(node.func,scope),[self.expr(x,scope) for x in node.args],
                             {x.arg:self.expr(x.value,scope) for x in node.keywords})
        if isinstance(node,(ast.ListComp,ast.SetComp,ast.GeneratorExp,ast.DictComp)):
            output=[]
            def walk(index, local):
                if index == len(node.generators):
                    output.append((self.expr(node.key,local),self.expr(node.value,local)) if isinstance(node,ast.DictComp) else self.expr(node.elt,local))
                    self.bound(output)
                    return
                gen=node.generators[index]
                if gen.is_async:
                    raise UnsupportedSyntax("async unsupported")
                for value in self.expr(gen.iter,local):
                    self.tick()
                    inner=local.copy()
                    self.assign(gen.target,value,inner)
                    if all(self.expr(cond,inner) for cond in gen.ifs):
                        walk(index+1,inner)
            walk(0,scope.copy())
            return dict(output) if isinstance(node,ast.DictComp) else set(output) if isinstance(node,ast.SetComp) else output
        raise UnsupportedSyntax("expression unsupported: " + type(node).__name__)

    def block(self, nodes, scope):
        for node in nodes:
            self.tick()
            if isinstance(node, ast.Return):
                raise Returned(self.expr(node.value,scope) if node.value else None)
            elif isinstance(node, ast.Assign):
                value=self.expr(node.value,scope)
                for target in node.targets:
                    self.assign(target,value,scope)
            elif isinstance(node, ast.AnnAssign):
                self.assign(node.target,self.expr(node.value,scope),scope)
            elif isinstance(node, ast.AugAssign):
                self.assign(node.target,self.binary(node.op,self.expr(node.target,scope),self.expr(node.value,scope)),scope)
            elif isinstance(node, ast.Expr):
                self.expr(node.value,scope)
            elif isinstance(node, ast.If):
                self.block(node.body if self.expr(node.test,scope) else node.orelse,scope)
            elif isinstance(node,(ast.For,ast.While)):
                exhausted=True
                sequence=self.expr(node.iter,scope) if isinstance(node,ast.For) else None
                iterator=iter(sequence) if sequence is not None else None
                while True:
                    self.tick()
                    if isinstance(node,ast.While):
                        if not self.expr(node.test,scope):
                            break
                    else:
                        try:
                            self.assign(node.target,next(iterator),scope)
                        except StopIteration:
                            break
                    try:
                        self.block(node.body,scope)
                    except LoopContinue:
                        continue
                    except LoopBreak:
                        exhausted=False
                        break
                if exhausted:
                    self.block(node.orelse,scope)
            elif isinstance(node, ast.Break):
                raise LoopBreak()
            elif isinstance(node, ast.Continue):
                raise LoopContinue()
            elif isinstance(node,(ast.Import,ast.ImportFrom)):
                self.import_node(node,scope)
            elif isinstance(node, ast.FunctionDef):
                self.define(node,scope)
            elif isinstance(node, ast.Pass):
                continue
            else:
                raise UnsupportedSyntax("statement unsupported: " + type(node).__name__)

    def run(self, args, kwargs=None):
        return self.call(self.entry,copy.deepcopy(args),copy.deepcopy(kwargs or {}))


def extract_code(text):
    text=(text or "").strip()
    if text.startswith("```"):
        lines=text.splitlines()
        if len(lines)<3 or lines[-1].strip()!="```" or lines[0].strip() not in {"```", "```python", "```py"}:
            raise UnsupportedSyntax("expected one complete Python code block")
        text="\n".join(lines[1:-1])
    return text


def equivalent(actual, expected):
    if isinstance(expected,bool) or expected is None:
        return actual is expected
    if isinstance(expected,(int,float)) and not isinstance(actual,bool):
        return isinstance(actual,(int,float,decimal.Decimal)) and math.isclose(float(actual),float(expected),rel_tol=1e-9,abs_tol=1e-9)
    if isinstance(expected,list):
        return isinstance(actual,(list,tuple)) and len(actual)==len(expected) and all(equivalent(a,b) for a,b in zip(actual,expected))
    if isinstance(expected,dict):
        return isinstance(actual,dict) and actual.keys()==expected.keys() and all(equivalent(actual[k],v) for k,v in expected.items())
    return type(actual) is type(expected) and actual==expected


def evaluate(code, item):
    result={"passed":0,"total":0,"pass_at_1":False,"reward":0.0,"error":None,"outcome":"incorrect"}
    try:
        tests=item["hidden_tests"]
        result["total"]=len(tests)
        source=extract_code(code)
        for test in tests:
            try:
                actual=Interpreter(source,item["function_name"]).run(test["args"],test.get("kwargs"))
                result["passed"]+=int(equivalent(actual,test["expected"]))
            except (UnsupportedSyntax,SyntaxError,BudgetExceeded):
                raise
            except (ArithmeticError,TypeError,ValueError,KeyError,IndexError) as exc:
                result["error"]=type(exc).__name__
        result["pass_at_1"]=bool(tests) and result["passed"]==len(tests)
        result["outcome"]="passed" if result["pass_at_1"] else "runtime_error" if result["error"] else "incorrect"
        before=item["buggy_code"].strip().splitlines()
        after=source.strip().splitlines()
        changed=sum(max(b-a,d-c) for tag,a,b,c,d in difflib.SequenceMatcher(a=before,b=after,autojunk=False).get_opcodes() if tag!="equal")
        penalty=0.05*min(1.0,max(0,changed-1)/max(1,len(before)))
        result["edit_penalty"]=penalty
        # Partial test success remains diagnostic only. Incorrect code, including
        # unchanged buggy input, never earns training reward. This intentionally
        # sparse signal trades partial credit for an unambiguous success target.
        result["reward"]=round(1.0-penalty,8) if result["pass_at_1"] else 0.0
    except (UnsupportedSyntax,SyntaxError,LoopBreak,LoopContinue,BudgetExceeded,RecursionError) as exc:
        result.update(outcome="unsupported_syntax" if isinstance(exc,(UnsupportedSyntax,SyntaxError,LoopBreak,LoopContinue)) else "execution_limit",error=str(exc)[:180] or type(exc).__name__,reward=0.0,pass_at_1=False)
    except Exception as exc:
        # A malformed candidate or unexpected interpreter edge must not crash
        # an evaluation batch. Keep infrastructure errors distinct from wrong
        # financial results so the evidence pack can expose grader limitations.
        result.update(outcome="grader_error",error=type(exc).__name__+": "+str(exc)[:150],reward=0.0,pass_at_1=False)
    return result


def grade(sample,item):
    return evaluate(sample.get("output_text", ""),item)["reward"]


def python_grader():
    # Source ends before this local packaging helper; no repository import at runtime.
    from pathlib import Path
    source=Path(__file__).read_text(encoding="utf-8").split("\ndef python_grader():",1)[0]
    return {"type":"python","name":"finance_hidden_tests","source":source}
