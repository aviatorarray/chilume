"""Kannada words in English letters, in the simple spelling the channel uses (no marks for long vowels)."""
import re

CONSONANTS = dict(zip("ಕಖಗಘಙಚಛಜಝಞಟಠಡಢಣತಥದಧನಪಫಬಭಮಯರಲವಶಷಸಹಳಱೞ",
    "k kh g gh n ch chh j jh n t th d dh n t th d dh n p ph b bh m y r l v sh sh s h l r l".split()))
VOWELS = dict(zip("ಅಆಇಈಉಊಋಎಏಐಒಓಔ", "a a i i u u ri e e ai o o au".split()))
SIGNS = dict(zip("ಾಿೀುೂೃೄೆೇೈೊೋೌ", "a i i u u ri ri e e ai o o au".split()))


def roman(text):
    text, out = re.sub("[\u200b-\u200d]", "", text), []
    for n, ch in enumerate(text):
        after = text[n + 1] if n + 1 < len(text) else ""
        if ch in CONSONANTS:
            out.append(CONSONANTS[ch] + ("" if after in SIGNS or after == "್" else "a"))
        elif ch in VOWELS or ch in SIGNS:
            out.append(VOWELS.get(ch) or SIGNS[ch])
        elif ch == "ಂ":
            out.append("n" if after in CONSONANTS and after not in "ಪಫಬಭಮಯರಲವಶಷಸಹ" else "m")
        elif ch == "ಃ":
            out.append("h")
        elif "೦" <= ch <= "೯":
            out.append(str(ord(ch) - ord("೦")))
        elif ch != "್":
            out.append("'" if ch == "ಽ" else ch)
    return "".join(out)


def roman_name(text):
    text = re.sub(r"(^|[\s(“-])([a-z])", lambda m: m[1] + m[2].upper(), roman(text))
    return re.sub(r"\bShri\b", "Sri", text)


def roman_line(text):
    text = roman(text)
    return text[:1].upper() + text[1:]
