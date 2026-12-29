"""Guard: a model may accept 'cafe' for 'café'. Overrule its 'correct' when an accent is missing."""
import unicodedata

def fold(word):
    word = word.replace("ł", "l").replace("Ł", "L")
    return "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c))

def _pairs(attempt, expected):
    a, b = attempt.split(), expected.split()
    return list(zip(a, b)) if len(a) == len(b) else []

def missing_accent_before(attempt, expected):
    # Bug: the first comparison sees capital letters, the second ignores them.
    # 'Café' for 'café' therefore counts as a missing accent.
    return any(a != b and fold(a).lower() == fold(b).lower() for a, b in _pairs(attempt, expected))

def missing_accent_after(attempt, expected):
    return any(a.lower() != b.lower() and fold(a).lower() == fold(b).lower() for a, b in _pairs(attempt, expected))

def final_verdict(model_says_correct, attempt, expected, guard):
    return model_says_correct and not guard(attempt, expected)
