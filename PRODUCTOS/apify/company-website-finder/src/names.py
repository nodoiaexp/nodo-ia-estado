"""Limpieza y comparación de nombres de empresa."""
import re
import unicodedata
from difflib import SequenceMatcher

# Formas legales que se ignoran al comparar, solo al final del nombre
LEGAL = {
    "inc", "incorporated", "corp", "corporation", "co", "company", "llc", "ltd", "limited", "plc", "lp", "llp",
    "as", "asa", "ab", "oy", "oyj", "aps", "gmbh", "ag", "kg", "kgaa", "se", "sa", "sas", "sarl", "srl", "spa",
    "bv", "nv", "sl", "cv", "sapi", "ltda", "pty", "holding", "holdings", "group",
}
# Letras que la normalización Unicode no separa
SPECIAL = str.maketrans({"ø": "o", "æ": "ae", "å": "a", "ß": "ss", "ł": "l", "đ": "d", "œ": "oe"})


def tokens(name: str) -> list[str]:
    """Nombre en minúsculas, sin acentos ni signos, en palabras."""
    text = name.lower().translate(SPECIAL).replace("&", " and ")
    text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    text = re.sub(r"\b(?:[a-z]\.){2,}", lambda m: m.group().replace(".", "") + " ", text)  # S.A. -> sa
    text = re.sub(r"['’]", "", text)
    return re.findall(r"[^\W_]+", text)


def core(name: str) -> list[str]:
    """Palabras sin la forma legal final; nunca queda vacío."""
    words = tokens(name)
    while len(words) > 1 and words[-1] in LEGAL:
        words.pop()
    while len(words) > 1 and words[-1] == "and":  # "Tiffany & Co" -> "tiffany"
        words.pop()
    return words


def similarity(a: str, b: str) -> float:
    """1.0 si coinciden sin forma legal; si no, parecido de texto."""
    x, y = " ".join(core(a)), " ".join(core(b))
    if not x or not y:
        return 0.0
    if x == y or x.replace(" ", "") == y.replace(" ", ""):
        return 1.0
    return SequenceMatcher(None, x, y).ratio()


def in_text(name: str, text: str) -> bool:
    """True si el nombre sin forma legal aparece completo, como frase, en el texto."""
    words = core(name)
    if not words:
        return False
    haystack = " ".join(tokens(text))
    return f" {' '.join(words)} " in f" {haystack} "


def parse_line(line: str, default_country: str | None) -> tuple[str, str | None]:
    """'Marimekko | FI' -> ('Marimekko', 'FI')."""
    name, sep, tail = line.rpartition("|")
    if sep and re.fullmatch(r"\s*[A-Za-z]{2}\s*", tail) and name.strip():
        return name.strip(), tail.strip().upper()
    return line.strip(), (default_country or "").strip().upper() or None
