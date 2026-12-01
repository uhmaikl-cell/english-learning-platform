"""
Утилиты нормализации английской речи, раскрытия сокращений и адаптивного
алгоритма Левенштейна (процент схожести и подсветка опечаток).
"""
import re
from typing import Dict, Any, List, Tuple

CONTRACTIONS = {
    "don't": "do not",
    "doesn't": "does not",
    "didn't": "did not",
    "i'm": "i am",
    "you're": "you are",
    "we're": "we are",
    "they're": "they are",
    "it's": "it is",
    "that's": "that is",
    "there's": "there is",
    "what's": "what is",
    "who's": "who is",
    "here's": "here is",
    "he's": "he is",
    "she's": "she is",
    "won't": "will not",
    "can't": "cannot",
    "can not": "cannot",
    "couldn't": "could not",
    "wouldn't": "would not",
    "shouldn't": "should not",
    "mustn't": "must not",
    "haven't": "have not",
    "hasn't": "has not",
    "hadn't": "had not",
    "isn't": "is not",
    "aren't": "are not",
    "wasn't": "was not",
    "weren't": "were not",
    "i'll": "i will",
    "you'll": "you will",
    "we'll": "we will",
    "they'll": "they will",
    "he'll": "he will",
    "she'll": "she will",
    "it'll": "it will",
    "i've": "i have",
    "you've": "you have",
    "we've": "we have",
    "they've": "they have",
    "i'd": "i would",
    "you'd": "you would",
    "we'd": "we would",
    "they'd": "they would",
    "he'd": "he would",
    "she'd": "she would",
    "let's": "let us",
}


def normalize_english_text(text: str) -> str:
    """
    Нормализация текста:
    1) Приведение к нижнему регистру и унификация апострофов.
    2) Раскрытие английских сокращений (don't -> do not, i'm -> i am и т.д.).
    3) Удаление знаков препинания и лишних пробелов.
    """
    if not text:
        return ""
    s = text.strip().lower()
    s = s.replace("’", "'").replace("‘", "'").replace("`", "'")

    # Раскрываем сокращения по границам слов
    for short, full in CONTRACTIONS.items():
        pattern = r"\b" + re.escape(short) + r"\b"
        s = re.sub(pattern, full, s)

    # Убираем пунктуацию (оставляем буквы, цифры и пробелы)
    s = re.sub(r"[^\w\s]", " ", s)
    s = " ".join(s.split())
    return s


def calculate_levenshtein_distance(str1: str, str2: str) -> int:
    """
    Классический матричный алгоритм Вагнера — Фишера для вычисления
    редакционного расстояния Левенштейна (O(M * N)).
    """
    s1 = str1.strip().lower()
    s2 = str2.strip().lower()
    m, n = len(s1), len(s2)
    if m == 0:
        return n
    if n == 0:
        return m

    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost = 0 if s1[i - 1] == s2[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
                dp[i - 1][j - 1] + cost,
            )
    return dp[m][n]


def build_typo_highlights(user_clean: str, target_clean: str) -> List[Dict[str, str]]:
    """
    Сравнивает слова ответа пользователя и эталона, возвращая список расхождений
    для подсветки конкретных опечаток на фронтенде.
    """
    u_words = user_clean.split()
    t_words = target_clean.split()
    diffs: List[Dict[str, str]] = []
    max_words = max(len(u_words), len(t_words))

    for i in range(max_words):
        uw = u_words[i] if i < len(u_words) else ""
        tw = t_words[i] if i < len(t_words) else ""
        if uw != tw:
            if not uw:
                diffs.append({"type": "missing", "expected": tw, "actual": ""})
            elif not tw:
                diffs.append({"type": "extra", "expected": "", "actual": uw})
            else:
                diffs.append({"type": "typo", "expected": tw, "actual": uw})
    return diffs


def adaptive_levenshtein_evaluate(user_answer: str, correct_answer: str) -> Dict[str, Any]:
    """
    Адаптивная оценка по проценту схожести:
    - 100%: абсолютно верно (полный XP)
    - 85%–99.9%: «Почти верно» (жизнь не снимается, возвращаются typo_details)
    - < 85%: неверно (минус 1 жизнь)
    """
    clean_user = normalize_english_text(user_answer)
    clean_target = normalize_english_text(correct_answer)

    dist = calculate_levenshtein_distance(clean_user, clean_target)
    max_len = max(len(clean_user), len(clean_target), 1)
    similarity = max(0.0, round((1.0 - dist / max_len) * 100.0, 2))
    typo_details = build_typo_highlights(clean_user, clean_target) if dist > 0 else []

    if dist == 0 or similarity >= 100.0:
        verdict = "exact"
        is_correct = True
        is_almost = False
    elif similarity >= 85.0:
        verdict = "almost"
        is_correct = True
        is_almost = True
    else:
        verdict = "wrong"
        is_correct = False
        is_almost = False

    return {
        "verdict": verdict,
        "is_correct": is_correct,
        "is_almost_correct": is_almost,
        "levenshtein_distance": dist,
        "similarity_percent": similarity,
        "typo_details": typo_details,
        "clean_user": clean_user,
        "clean_target": clean_target,
    }
