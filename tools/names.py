"""Name and category for a video that has no entry of its own in data/songs.json."""
import re

NOISE = re.compile(r"chilum\S*|ಚಿಲುಮೆ\S*|ಚಂದ್[ರಲ]ಕಲಾ|ಜೆ(?=[\s.]|$)|ಐಲಿ|ಗಂಗಾವತಿ|#\S+")
RULES = [  # first match wins
    ("LL", "ಕಲಿಕಾ|ಕಲಿಕೆ|Learning"), ("SB", "ಸೀಮಂತ|ಬಯಕೆ|ಜೋಗುಳ|ತೊಟ್ಟಿಲು|ಲಾಲಿ|ಮದುವೆ|ಉಡಿ ತುಂಬ"),
    ("ST", "ಸ್ತೋತ್ರ|ಅಷ್ಟಕ|ಸಹಸ್ರನಾಮ|ಸ್ತುತಿ|Stotra|Ashtak"), ("CH", "ಮಕ್ಕಳ|Kids"),
    ("GN", "ಗಣೇಶ|ಗಣಪ|ವಿಘ್ನೇಶ|Ganesh"), ("LS", "ಲಕ್ಷ್ಮ|ಶಾರದ|ಸರಸ್ವತ|ತುಳಸಿ|Lakshmi|Laxmi"),
    ("SH", "ಶಿವ|ಶಂಕರ|ಮಹಾದೇವ|ವಿಶ್ವನಾಥ|Shiva"), ("DV", "ದೇವಿ|ದುರ್ಗ|ಎಲ್ಲಮ್ಮ|ಗೌರಿ|ಪಾರ್ವತಿ|ಅಂಬಾ|Devi"),
    ("VR", "ರಾಮ|ಕೃಷ್ಣ|ವಿಠ|ವಿಷ್ಣು|ಪಾಂಡುರಂಗ|ನಾರಾಯಣ|Krishna|Rama"),
    ("TV", "ತತ್ವಪದ|ವಚನ|ದಾಸರ|ಗುರು|ಶರೀಫ"), ("FK", "ಜಾನಪದ|ಜನಪದ|ಕೋಲಾಟ|Folk|Janapada"),
    ("BH", "ಭಾವಗೀತೆ|ದೇಶಭಕ್ತಿ|ಕನ್ನಡನಾಡ"), ("BK", "ಭಕ್ತಿ|ಆರತಿ|Devotional"),
]


def tidy(text):
    text = text.replace("\u2019", "'")
    text = re.sub(r"[^\u0C80-\u0CFF\u200c\u200dA-Za-z0-9 ,.'()/-]", " ", NOISE.sub(" ", text))
    return re.sub(r"\s+", " ", text).strip(" .,-/'")


def kannada_name(title):
    parts = [tidy(p) for p in re.split(r"[|।]|\.(?!\d)", title)]
    for p in parts:
        k = re.sub(r"\s+", " ", re.sub(r"[A-Za-z]+", " ", p)).strip(" .,-/'()")
        if len(re.findall(r"[\u0C80-\u0CFF]", k)) >= 4:
            return k
    return next((p for p in parts if len(p) > 2), "")


def category(title):
    return next((c for c, words in RULES if re.search(words, title, re.I)), "SP")


def short_name(title):
    name = kannada_name(title)
    plain = re.fullmatch(r"(shorts?|chilume|[A-Z][a-z]+ \d+, \d{4}|\d+ [A-Z][a-z]+ \d{4})?", name, re.I)
    return "ಚಿಲುಮೆ ಶಾರ್ಟ್ಸ್" if plain else name
