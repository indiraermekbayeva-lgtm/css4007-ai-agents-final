from fractions import Fraction

from src.math_tools import answer_value, question_answer, question_parts
from src.topics import Topic


def mistake_tip(question: str, topic: Topic, answer: str) -> str | None:
    # Сравниваем точные значения и пропускаем неверный формат
    try:
        value = answer_value(answer)
        if value == Fraction(question_answer(question, topic)):
            return None
        parts = question_parts(question, topic)
        a, b, *rest = map(Fraction, parts)
    except (KeyError, ValueError, ZeroDivisionError):
        return None

    matches = set()

    def consider(candidate: Fraction | int, tip: str) -> None:
        if candidate == value:
            matches.add(tip)

    if topic == "whole_numbers":
        if a % 10 + b % 10 >= 10 and a + b > 10:
            consider(a + b - 10, "You may have missed a carry. Check the ones and carry to the tens.")
        if 10 <= a < 100 and 10 <= b < 100:
            consider(a // 10 + a % 10 + b // 10 + b % 10,
                     "You may have counted tens as ones. Add each column separately.")
    elif topic == "fractions":
        # Используем числители и знаменатели именно в записи на экране
        n, d = map(int, parts[0].split("/"))
        m, e = map(int, parts[1].split("/"))
        consider(Fraction(n + m, d + e),
                 "It looks like you added the numerators and denominators separately. "
                 "Use a common denominator and add only the numerators.")
    elif topic == "decimals":
        for scale in (Fraction(10), Fraction(1, 10)):
            tip = "You may have shifted a decimal point. Line up the points and check the sum."
            consider(a * scale + b, tip)
            consider(a + b * scale, tip)
            consider((a + b) * scale, tip)
    elif topic == "percentages":
        consider(a * b, "You may have missed a step. Divide the percent by one hundred before multiplying.")
        consider(b * 100 / a, "You may have divided by the rate. Multiply by the rate instead.")
    elif topic == "ratios_and_proportions":
        target, = rest
        consider(a + target - b,
                 "You may have added the same amount. Multiply both parts by the same factor.")
        consider(a * b / target,
                 "You may have reversed the scale factor. Scale both parts in the same direction.")
    elif topic == "rational_numbers" and a < 0 < b:
        consider(-a + b, "You may have missed the minus sign. Keep the sign of each number.")
        consider(-(a + b), "The sign may be reversed. Check which number is farther from zero.")
    elif topic == "linear_equations":
        right, = rest
        if b:
            consider((right + b) / a,
                     "You may have added the constant. Subtract it from both sides first.")
        consider(right - b,
                 "You may have stopped at the x term. Divide both sides by the coefficient of x.")

    # Оставляем общую подсказку при разных объяснениях одного ответа
    return matches.pop() if len(matches) == 1 else None
