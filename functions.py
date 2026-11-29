"""Funkcje do zajęć z testów jednostkowych."""
import re
from collections import Counter

VOWELS = set("aeiouyąęó")


def is_palindrome(text: str) -> bool:
    """Sprawdza, czy tekst jest palindromem (bez wielkości liter i spacji)."""
    cleaned = text.lower().replace(" ", "")
    return cleaned == cleaned[::-1]


def fibonacci(n: int) -> int:
    """Zwraca n-ty element ciągu Fibonacciego (fibonacci(0) == 0)."""
    if n < 0:
        raise ValueError("n nie może być ujemne")
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def count_vowels(text: str) -> int:
    """Zlicza samogłoski (a, e, i, o, u, y oraz polskie ą, ę, ó)."""
    return sum(1 for char in text.lower() if char in VOWELS)


def calculate_discount(price: float, discount: float) -> float:
    """Zwraca cenę po zniżce; discount musi być z zakresu 0-1."""
    if not 0 <= discount <= 1:
        raise ValueError("discount musi być z zakresu 0-1")
    return price * (1 - discount)


def flatten_list(nested_list: list) -> list:
    """Spłaszcza dowolnie zagnieżdżoną listę."""
    result = []
    for item in nested_list:
        if isinstance(item, list):
            result.extend(flatten_list(item))
        else:
            result.append(item)
    return result


def word_frequencies(text: str) -> dict:
    """Zwraca częstość słów, ignorując wielkość liter i interpunkcję."""
    words = re.findall(r"\w+", text.lower())
    return dict(Counter(words))


def is_prime(n: int) -> bool:
    """Sprawdza, czy liczba jest pierwsza."""
    if n < 2:
        return False
    divisor = 2
    while divisor * divisor <= n:
        if n % divisor == 0:
            return False
        divisor += 1
    return True
