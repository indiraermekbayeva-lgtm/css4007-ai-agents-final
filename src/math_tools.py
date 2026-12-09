from fractions import Fraction

import random
import re

from src.student_progress import DIFFICULTIES
from src.topics import Topic


_EXPONENT = re.compile(r"[eE]([+-]?[\d_]+)\s*$")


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
        student_value = Fraction(student_answer)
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


def question_answer(question: str, topic: Topic) -> str:
    match = re.fullmatch(_FORMS[topic], question)
    if match is None:
        raise ValueError("Invalid math question.")
    a, b, *rest = map(Fraction, match.groups())
    if topic == "percentages":
        return str(a * b / 100)
    if topic == "ratios_and_proportions":
        return str(a * rest[0] / b)
    if topic == "linear_equations":
        return str((rest[0] - b) / a)
    return str(a + b)


# Проверяем инструмент на разных ответах ученика
if __name__ == "__main__":
    print(check_answer("2/6", "3/4"))
    print(check_answer("3/4", "3/4"))
    print(check_answer("6/8", "3/4"))
    print(check_answer("abc", "3/4"))
    print(generate_problem("easy"))
    print(generate_fraction_problem())
