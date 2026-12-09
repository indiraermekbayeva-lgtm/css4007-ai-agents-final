from fractions import Fraction

import random
import re

from src.student_progress import DIFFICULTIES
from src.topics import Topic


_EXPONENT = re.compile(r"[eE]([+-]?[\d_]+)\s*$")

_MIXED_NUMBER = re.compile(r"([+-]?)([0-9]+)(?: +([0-9]+/[0-9]+)| ?\(([0-9]+/[0-9]+)\))")


def _answer_value(value):
    # Применяем знак ко всему смешанному числу
    match = _MIXED_NUMBER.fullmatch(value.strip()) if isinstance(value, str) else None
    if match is None:
        return Fraction(value)
    sign, whole, spaced, bracketed = match.groups()
    part = Fraction(spaced or bracketed)
    if not 0 < part < 1:
        raise ValueError("A mixed number needs a proper fraction.")
    magnitude = int(whole) + part
    return -magnitude if sign == "-" else magnitude


# Создаём математическую задачу
def generate_problem(difficulty="easy"):
    if difficulty == "easy":
        a = random.randint(1, 10)
        b = random.randint(1, 10)

    elif difficulty == "medium":
        a = random.randint(10, 50)
        b = random.randint(10, 50)

    elif difficulty == "hard":
        a = random.randint(50, 100)
        b = random.randint(50, 100)

    else:
        raise ValueError("Invalid difficulty level.")

    return {
        "question": f"{a} + {b} = ?",
        "correct_answer": str(a + b),
        "difficulty": difficulty
    }


# Проверяем ответ ученика
def check_answer(student_answer, correct_answer):
    try:
        # Ограничиваем показатель степени перед преобразованием в Fraction
        exponent = _EXPONENT.search(student_answer) if isinstance(student_answer, str) else None
        if exponent and abs(int(exponent[1])) > 1000:
            return {"is_correct": False, "message": "Invalid answer format."}

        # Преобразуем ответы в числа или дроби
        student_value = _answer_value(student_answer)
        correct_value = Fraction(correct_answer)

        # Сравниваем значения
        if student_value == correct_value:
            return {
                "is_correct": True,
                "message": "Correct answer!"
            }
        return {
            "is_correct": False,
            "message": "Incorrect answer. Try again!"
        }

    except (ValueError, ZeroDivisionError):
        # Обрабатываем некорректный ввод
        return {
            "is_correct": False,
            "message": "Invalid answer format."
        }


# Создаём задачу на сложение дробей
def generate_fraction_problem(difficulty="easy"):
    level = _difficulty_index(difficulty)
    low, high = ((2, 8), (7, 15), (16, 30))[level]
    denominator1 = random.randint(low, high)
    denominator2 = random.randint(low, high)
    left = Fraction(random.randint(1, denominator1 - 1), denominator1)
    right = Fraction(random.randint(1, denominator2 - 1), denominator2)
    return _problem(f"{left} + {right} = ?", left + right, "fractions", difficulty)


def _difficulty_index(difficulty):
    if difficulty not in DIFFICULTIES:
        raise ValueError("Invalid difficulty level.")
    return DIFFICULTIES.index(difficulty)


def _problem(question, answer, topic, difficulty):
    return {
        "question": question, "correct_answer": str(answer),
        "topic": topic, "difficulty": difficulty,
    }


def generate_topic_problem(topic: Topic, difficulty: str) -> dict:
    # Увеличиваем размер чисел или число знаков с ростом сложности
    level = _difficulty_index(difficulty)
    low, high = ((2, 8), (9, 20), (21, 50))[level]
    a, b = random.randint(low, high), random.randint(low, high)
    if topic == "decimals":
        scale = 10 ** (level + 1)
        left, right = (f"{n // scale}.{n % scale:0{level + 1}d}" for n in (a, b))
        question, answer = f"{left} + {right} = ?", Fraction(a + b, scale)
    elif topic == "percentages":
        percent = (random.choice((10, 25, 50)), random.randint(11, 40), random.randint(41, 99))[level]
        base = 100 * a if level == 0 else a * b
        question, answer = f"{percent}% of {base} = ?", Fraction(percent * base, 100)
    elif topic == "ratios_and_proportions":
        factor = random.randint(2, 4 + 3 * level)
        question, answer = f"{a}/{b} = ?/{b * factor}", a * factor
    elif topic == "rational_numbers":
        left, right = Fraction(-a, b + 1), Fraction(b, a + 1)
        question, answer = f"{left} + {right} = ?", left + right
    elif topic == "linear_equations":
        x = -b if level == 2 else b
        offset = random.randint(low, high) if level else 0
        question, answer = f"Solve for x: {a}x + {offset} = {a * x + offset}", x
    else:
        raise ValueError("Invalid math topic.")
    return _problem(question, answer, topic, difficulty)


# Сверяем результат по формату задачи без выполнения входного текста
_POSITIVE = r"[1-9][0-9]{0,8}"
_WHOLE = r"(?:0|[1-9][0-9]{0,8})"
_FRACTION = rf"{_POSITIVE}/{_POSITIVE}"
_DECIMAL = rf"{_WHOLE}\.[0-9]{{1,3}}"
_FORMS = {
    "whole_numbers": rf"({_POSITIVE}) \+ ({_POSITIVE}) = \?",
    "fractions": rf"({_FRACTION}) \+ ({_FRACTION}) = \?",
    "decimals": rf"({_DECIMAL}) \+ ({_DECIMAL}) = \?",
    "rational_numbers": rf"(-?{_POSITIVE}(?:/{_POSITIVE})?) \+ (-?{_POSITIVE}(?:/{_POSITIVE})?) = \?",
    "percentages": rf"({_POSITIVE})% of ({_POSITIVE}) = \?",
    "ratios_and_proportions": rf"({_POSITIVE})/({_POSITIVE}) = \?/({_POSITIVE})",
    "linear_equations": rf"Solve for x: ({_POSITIVE})x \+ ({_WHOLE}) = (-?{_WHOLE})",
}


def _question_parts(question: str, topic: Topic) -> tuple[str, ...]:
    match = re.fullmatch(_FORMS[topic], question)
    if match is None:
        raise ValueError("Invalid math question.")
    return match.groups()


def question_answer(question: str, topic: Topic) -> str:
    a, b, *rest = map(Fraction, _question_parts(question, topic))
    if topic == "percentages":
        return str(a * b / 100)
    if topic == "ratios_and_proportions":
        return str(a * rest[0] / b)
    if topic == "linear_equations":
        return str((rest[0] - b) / a)
    return str(a + b)


def problem_hints(question: str, topic: Topic) -> tuple[str, str]:
    # Строим подсказки из условия, не вычисляя и не читая эталонный ответ
    a, b, *rest = _question_parts(question, topic)
    if topic == "whole_numbers":
        return (
            f"Write {a} above {b}. Line up the ones digits.",
            "Add from right to left, starting with the ones. Carry to the next column when needed.",
        )
    if topic == "fractions":
        return (
            f"Find a common multiple of {a.split('/')[1]} and {b.split('/')[1]} for the denominator.",
            f"Rewrite {a} and {b} with that denominator. Add only the numerators.",
        )
    if topic == "decimals":
        digits = max(len(a.split(".")[1]), len(b.split(".")[1]))
        return (
            f"Line up the decimal points in {a} and {b}.",
            f"Write both numbers with {digits} digits after the point. Add from right to left.",
        )
    if topic == "percentages":
        return (
            f"Write {a}% as the fraction {a}/100.",
            f"Multiply {b} by {a}/100. Simplify the result.",
        )
    if topic == "ratios_and_proportions":
        denominator, = rest
        return (
            f"Look at how the denominator changes from {b} to {denominator}.",
            f"Use the same scale on {a}, or start with ? × {b} = {a} × {denominator}.",
        )
    if topic == "rational_numbers":
        return (
            f"Keep the signs in {a} and {b}. Rewrite both terms with a common denominator.",
            "Add the signed numerators and keep the common denominator. For different signs, compare their absolute values.",
        )
    # Используем только коэффициент и свободный член из уравнения
    return (
        f"Subtract {b} from both sides to leave the x term on the left."
        if b != "0" else f"Find the number multiplying x. Here it is {a}.",
        f"Divide both sides by {a} to leave x on its own.",
    )


# Проверяем инструмент на разных ответах ученика
if __name__ == "__main__":
    print(check_answer("2/6", "3/4"))
    print(check_answer("3/4", "3/4"))
    print(check_answer("6/8", "3/4"))
    print(check_answer("abc", "3/4"))
    print(generate_problem("easy"))
    print(generate_fraction_problem())
