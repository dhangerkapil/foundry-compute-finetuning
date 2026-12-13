"""SWIFT X character set handling for text going from MX to MT."""

X_EXTRA = "/-?:().,'+ "
TRANSLIT = {
    "Ä": "AE", "Ö": "OE", "Ü": "UE", "ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss",
    "É": "E", "È": "E", "Ê": "E", "é": "e", "è": "e", "ê": "e",
    "À": "A", "Á": "A", "Â": "A", "à": "a", "á": "a", "â": "a",
    "Ç": "C", "ç": "c", "Ñ": "N", "ñ": "n", "Ó": "O", "ó": "o", "ô": "o",
    "Ø": "O", "ø": "o", "Å": "A", "å": "a",
    "&": "+", "_": "-", "\"": "'",
}


def is_x_char(char):
    if "a" <= char <= "z" or "A" <= char <= "Z" or "0" <= char <= "9":
        return True
    return char in X_EXTRA


def to_x(text):
    """Transliterate, replace other non-X characters with '.', collapse spaces."""
    out = []
    for char in text:
        if char in TRANSLIT:
            out.append(TRANSLIT[char])
        elif is_x_char(char):
            out.append(char)
        else:
            out.append(".")
    return collapse("".join(out))


def collapse(text):
    parts = [p for p in text.split(" ") if p]
    return " ".join(parts)
