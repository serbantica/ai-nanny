import re
import unicodedata


def norm(s):
    """Lower case, no accents, apostrophes kept, other punctuation as spaces."""
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = s.lower().replace("\u2019", "'")
    s = re.sub(r"[^a-z0-9' ]+", " ", s)
    return " " + re.sub(r"\s+", " ", s).strip() + " "


def contains(text, phrase):
    return norm(phrase).strip() in text if phrase else False
