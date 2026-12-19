# T79 repository code-repair format (round 2)

Each codebase is a small multi-module Python library of the kind FSI
engineering teams maintain. A task is one codebase with one to four seeded
bugs, an operations-style ticket (which may not report every defect), and the
codebase's full hidden test suite.
The repair model sees the ticket, `SPEC.md` and every source file. It returns
only the files it changed.

## Folder layout

```
labs/lab04/r2/codebases/<name>/
  repo/SPEC.md            the specification the hidden tests are written from
  repo/<pkg>/<module>.py  reference (correct) source, 4 to 6 modules
  tests.json              hidden tests, written from SPEC.md
  bugs.json               seeded bug sites and near-miss fixes
  NOTES.md                public sources for the conventions, and limitations
```

Packages have no `__init__.py`. Imports between modules are absolute:
`from payval.iban import validate_iban`. Total source 250 to 500 lines.

## Python subset (enforced by the grader's bounded interpreter)

Allowed:

- Module level: docstrings, imports, function definitions, and constant
  assignments (literals, or expressions over earlier constants).
- Imports: `from datetime import date, timedelta`; `from decimal import Decimal,
  ROUND_HALF_UP, ROUND_HALF_EVEN, ROUND_HALF_DOWN, ROUND_DOWN, ROUND_UP,
  ROUND_FLOOR, ROUND_CEILING`; `from math import floor, ceil, isclose`; and
  absolute imports of the codebase's own modules (`from pkg.mod import name`).
- Statements: assignment (including tuple unpacking and subscript targets),
  augmented assignment, if/elif/else, for, while, break, continue, return,
  pass, nested function definitions.
- Expressions: arithmetic, comparisons (including chained, `in`, `is None`),
  boolean operators, conditional expressions, subscripts and slices, list,
  dict and set literals, comprehensions, f-strings with constant format specs
  (for example `f"{x:>5}"`, `f"{n:02d}"`).
- Builtins: abs, min, max, sum, len, int, float, str, bool, round, ord, chr,
  sorted, reversed, enumerate, zip, all, any, range, list, tuple, set, dict,
  divmod, isinstance (with str, int, float, bool, list, dict, tuple, Decimal).
- str methods: strip, lstrip, rstrip, replace, upper, lower, isdigit, isalpha,
  isalnum, isupper, islower, isspace, join, startswith, endswith, split,
  splitlines, zfill, ljust, rjust, find, count, partition, format is NOT allowed.
- list methods: append, extend, insert, pop, count, index, sort (no key), copy,
  remove. dict methods: get, items, keys, values, setdefault, pop, update, copy.
  set methods: add, discard.
- date: `date(y, m, d)`, `date.fromisoformat`, `date.fromordinal`, attributes
  year, month, day, and methods weekday, isoformat, toordinal, replace;
  `timedelta(days=n)`, `.days`; date arithmetic.
- Decimal: `Decimal(str_or_int)`, quantize, scaleb, copy_abs, arithmetic,
  comparisons, `str()`, `int()`.

Not allowed: classes, lambda, try/except/raise, with, global/nonlocal, yield,
decorators, `*args`/`**kwargs`, keyword-only parameters, walrus, match,
`%` formatting, `.format()`, type annotations, print, names that start with
two underscores, sorted/min/max with `key=`, any other import.

Errors are data, not exceptions: validators return lists of reason codes
(for example ISO 20022 external codes such as `AC01`, `AM03`, `RC01`, `DT01`),
parsers return `{"ok": False, "errors": [...]}`.

Budgets per test call: 200,000 interpreter steps and 1,000,000 value-scan
units. Keep each test well under that (a few thousand steps is typical).

## tests.json

A list of objects:

```json
{"id": "iban-001", "call": "payval.iban.validate_iban",
 "args": ["GB82 WEST 1234 5698 7654 32"], "kwargs": {},
 "expected": [], "spec": "SPEC 2.1 IBAN length by country"}
```

Arguments and expected values are JSON. Dates travel as ISO strings and
amounts as decimal strings. Functions under test return JSON-compatible
values: str, int, float, bool, None, list, dict (tuples compare as lists).
Floats compare with a 1e-9 tolerance; everything else compares exactly.
Write tests from SPEC.md, not from the code. 30 to 50 tests per codebase.
Include edge cases (leap years, negative rates, partial periods, zero-decimal
currencies, empty optional elements) and tests that catch near-miss fixes.

## bugs.json

A list of bug sites. Each is a realistic incident class, seeded into the
reference source by exact find/replace edits:

```json
{"id": "payval-cutoff-tz",
 "bug_class": "cut-off time-zone slip",
 "edits": [{"file": "payval/cutoff.py", "find": "...", "replace": "..."}],
 "ticket": "Operations-style symptom: what was observed, one concrete example, what SPEC says should happen. Never name the file, line or fix.",
 "near_miss": [{"edits": [{"file": "payval/cutoff.py", "find": "<text in the BUGGY file>", "replace": "..."}],
                "why": "plausible but wrong fix, for example fixes the 31st rule but not February end of month"}]}
```

Rules:

- Each `find` occurs exactly once in its file (reference file for `edits`,
  buggy file for `near_miss`).
- The buggy codebase must still run (no syntax errors, no missing names).
- Each bug alone fails at least one hidden test; the reference passes all.
- Each near-miss fix still fails at least one hidden test. At least one
  near miss for most bugs.
- 14 to 16 bug sites per codebase; at least 4 touch two files (for example a
  table in one module and its use in another).
- Bugs are independent: any two bug sites in the same codebase must be
  applicable together (no overlapping find text).

## Generator versions and calibration

The builder (`build_pack.py`) turns bug sites into tasks. Its settings may
change only on the calibration split, and only with a new generator version
that rebuilds every split before any model scores the test split.

| Version | Tasks | Ticket text | Why it changed |
|---|---|---|---|
| 1.0.0 | 1 to 3 defects; 3 calibration sites per codebase | the author's ticket as written, including SPEC section pointers in 49 of 78 tickets | first build |
| 1.1.0 | 2 to 4 defects (train also keeps every site once as a single); 4 calibration sites per codebase | SPEC section pointers removed by `ops_text` | probe RFT 1: MAI base Step 0 reward 0.874 (14 of 16 calibration tasks), above the 0.3 to 0.6 target |
| 1.2.0 | as 1.1.0 | in every task with two or more defects, one defect (chosen by hash order) is left out of the ticket, and the ticket says the nightly regression run also fails elsewhere; the system prompt says a release can hold unreported defects | probe RFT 2: MAI base Step 0 reward 0.749 (15 of 20 calibration tasks), still above the target |
| 1.3.0 | as 1.1.0 | in every task with two or more defects, operations report one defect (chosen by hash order) and the regression run holds the rest; the "because <rule>" reasoning clause is dropped from 3 of 78 ticket texts, keeping the observed and expected figures | probe RFT 3: MAI base Step 0 reward 0.749 again (15 of 20); every miss in the MT-to-MX translator or the reconciliation matcher, and the left-out defect was found in the other three codebases |

Both 1.1.0 changes follow how incidents really arrive. Operations staff
report a symptom, an example and the figure they expected; they do not know
the specification's section numbers, so a SPEC pointer told the model where
to look. A release that went wrong usually breaks several things at once
(for example a bad merge or a refactor), so most tasks bundle two to four
defects from one codebase. The defects, the hidden tests and the grader are
unchanged.

The 1.2.0 change also follows how incidents arrive. Operations report the
symptoms that reach them; the rest of a bad release shows up as failures in
the nightly regression run that nobody has triaged yet. The engineer then has
to check the code against SPEC.md, not only chase the reported symptoms. The
unreported defect is chosen by hash order, never by a model's result, and
each row records it in `unreported_bug_ids`. The defects, hidden tests and
grader are again unchanged.

The 1.3.0 change goes one step further along the same line. The first
report of a bad release usually names the one symptom that reached
operations first; the regression run holds everything else. So a release
with four defects now has one reported and three for the engineer to find
from the failing run and SPEC.md. Operations also report the figure they
expected, not the convention behind it, so the few tickets that explained
the rule ("..., because D2 stays 31 when D1 is below 30") lose that clause.
The defects, hidden tests, grader, mix and site assignment are unchanged.

Probe RFT 4 measured 1.3.0 at a MAI base Step 0 reward of 0.549 (11 of 20
calibration tasks), inside the 0.3 to 0.6 target
([T79 evidence](../../../evidence/lab04/t79/README.md#calibration-results-calibration-split-only)).
The 1.3.0 build was then frozen (commit 2731c3f), and `build_pack.py`
refuses any later rebuild.
