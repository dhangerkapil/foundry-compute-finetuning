"""MT line rules: 35-character wrapping, truncation indicator and line joining."""
from mtmx.charset import to_x

LINE = 35
MAX_LINES = 4


def wrap(text):
    lines = []
    rest = text
    while len(rest) > LINE:
        window = rest[:LINE + 1]
        cut = -1
        for index in range(len(window)):
            if window[index] == " ":
                cut = index
        if cut <= 0:
            lines.append(rest[:LINE])
            rest = rest[LINE:]
        else:
            lines.append(rest[:cut])
            rest = rest[cut + 1:]
    if rest:
        lines.append(rest)
    return lines


def safe_start(line):
    if line.startswith(":") or line.startswith("-"):
        return "." + line[1:]
    return line


def fit(lines):
    if len(lines) <= MAX_LINES:
        return lines
    kept = lines[:MAX_LINES]
    last = kept[-1]
    kept[-1] = last[:LINE - 1] + "+" if len(last) >= LINE else last + "+"
    return kept


def party_lines(name, address):
    lines = wrap(to_x(name))
    for line in address:
        lines.extend(wrap(to_x(line)))
    return fit([safe_start(line) for line in lines])


def remittance_lines(text):
    return fit([safe_start(line) for line in wrap(to_x(text))])


def join_lines(lines):
    """MT to MX: a full 35-character line continues on the next without a space."""
    out = ""
    for index, line in enumerate(lines):
        out += line
        if index < len(lines) - 1 and len(line) < LINE:
            out += " "
    return out


def truncate(text, limit):
    if len(text) <= limit:
        return text
    return text[:limit - 1] + "+"
