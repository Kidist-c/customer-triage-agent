import re

KEYWORDS = {
    "billing": [r"charg(ed|e)", r"refunds?", r"invoice", r"payments?", r"pay", r"bill(ed|ing)?"],
    "technical": [r"crash(es|ed|ing)?", r"errors?", r"bugs?", r"log ?in", r"password", r"freez(es|ing)"],
    "shipping": [r"shipping", r"deliver(y|ed)", r"parcel", r"package", r"tracking"],
    "complaint": [r"unacceptable", r"worst", r"terrible", r"angry", r"complain(t)?", r"disappointed"],
    "general": [r"opening hours", r"hours", r"contact", r"where are you", r"price list"],
}
URGENT = [r"urgent(ly)?", r"immediately", r"asap", r"fraud", r"hacked", r"legal action"]


def _first_hit(text: str, patterns: list[str]) -> int | None:
    hits = [m.start() for p in patterns if (m := re.search(rf"\b(?:{p})\b", text))]
    return min(hits) if hits else None


def classify(message: str) -> dict:
    text = message.lower().replace("\u2019", "'")
    # "I don't want a refund" must not count as a billing request.
    text = re.sub(r"\b(don't|do not) (want|need) (a |an )?\w+", " ", text)
    found = {c: pos for c, p in KEYWORDS.items() if (pos := _first_hit(text, p)) is not None}
    # Order: a blocking technical fault first, then by position in the message.
    ordered = sorted(found, key=lambda c: found[c])
    if "technical" in ordered and re.search(r"\b(can't|cannot|unable to) log ?in\b", text):
        ordered.remove("technical")
        ordered.insert(0, "technical")
    urgent = _first_hit(text, URGENT) is not None
    return {
        "categories": ordered or ["unclear"],
        "category": ordered[0] if ordered else "unclear",
        "urgency": "high" if urgent else "normal",
    }