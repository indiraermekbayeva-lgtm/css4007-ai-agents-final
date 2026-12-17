import pytest

from src.mistake_detection import mistake_tip


@pytest.mark.parametrize("topic, question, answer, phrase", [
    ("whole_numbers", "28 + 17 = ?", "35", "missed a carry"),
    ("whole_numbers", "23 + 14 = ?", "10", "tens as ones"),
    ("fractions", "1/2 + 1/3 = ?", "2/5", "numerators and denominators"),
    ("fractions", "1/2 + 1/3 = ?", "4/10", "numerators and denominators"),
    ("fractions", "1/2 + 1/2 = ?", "0.5", "numerators and denominators"),
    ("decimals", "0.3 + 0.4 = ?", "3.4", "decimal point"),
    ("decimals", "0.3 + 0.4 = ?", "0.34", "decimal point"),
    ("decimals", "0.021 + 0.032 = ?", "0.53", "decimal point"),
    ("decimals", "0.12 + 0.15 = ?", "0.027", "decimal point"),
    ("percentages", "25% of 400 = ?", "10000", "one hundred"),
    ("percentages", "25% of 400 = ?", "1600", "divided by the rate"),
    ("ratios_and_proportions", "2/3 = ?/9", "8", "added the same amount"),
    ("ratios_and_proportions", "2/3 = ?/9", "2/3", "reversed the scale"),
    ("rational_numbers", "-1/2 + 1 = ?", "1 1/2", "minus sign"),
    ("rational_numbers", "-1/2 + 1 = ?", "-1/2", "sign may be reversed"),
    ("rational_numbers", "-1 + 1/2 = ?", "0.5", "sign may be reversed"),
    ("linear_equations", "Solve for x: 10x + 15 = 115", "13", "added the constant"),
    ("linear_equations", "Solve for x: 10x + 15 = 115", "100", "coefficient"),
    ("linear_equations", "Solve for x: 3x + 0 = 12", "12", "coefficient"),
    ("linear_equations", "Solve for x: 22x + 26 = -832", "-858", "coefficient"),
])
def test_specific_tip_does_not_show_numbers(topic, question, answer, phrase):
    tip = mistake_tip(question, topic, answer)
    assert phrase in tip
    assert "may" in tip or "looks like" in tip
    assert not any(char.isdigit() for char in tip)


@pytest.mark.parametrize("topic, question, answer", [
    ("fractions", "1/2 + 1/3 = ?", "10/12"),
    ("fractions", "5/6 + 5/6 = ?", "1 2/3"),
    ("fractions", "1/2 + 1/3 = ?", "1/0"),
    ("fractions", "1/2 + 1/3 = ?", "1 2/0"),
    ("fractions", "1/2 + 1/3 = ?", "1e999999999"),
    ("fractions", "1/2 + 1/3 = ?", "abc"),
    ("fractions", "1/2 + 1/3 = ?", "7/8"),
    ("fractions", "1/0 + 1/3 = ?", "2/3"),
    ("whole_numbers", "25 - 12 = ?", "3"),
    ("whole_numbers", "23 + 14 = ?", "27"),
    ("decimals", "0.3 + 0.4 = ?", "0.7000000000000001"),
    ("rational_numbers", "-2/3 + 2/3 = ?", "0"),
    ("ratios_and_proportions", "3/3 = ?/9", "9"),
    ("ratios_and_proportions", "2/3 = ?/0", "8"),
    ("linear_equations", "Solve for x: 0x + 0 = 0", "0"),
    # Проверяем совпадение двух разных ошибок при десяти процентах
    ("percentages", "10% of 200 = ?", "2000"),
])
def test_skip_correct_invalid_unknown_or_ambiguous(topic, question, answer):
    assert mistake_tip(question, topic, answer) is None
