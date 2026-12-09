import re
from typing import Literal

Topic = Literal[
    "whole_numbers", "fractions", "decimals", "percentages",
    "ratios_and_proportions", "rational_numbers", "linear_equations",
]
TOPIC_GRADES = {
    "whole_numbers": 5, "fractions": 5, "decimals": 5, "percentages": 5,
    "ratios_and_proportions": 6, "rational_numbers": 6, "linear_equations": 6,
}
_TOPIC_ALIASES = {
    "whole_numbers": ("whole numbers", "whole number", "addition"),
    "fractions": ("fractions", "fraction"),
    "decimals": ("decimals", "decimal"),
    "percentages": ("percentages", "percentage", "percent"),
    "ratios_and_proportions": ("ratios and proportions", "ratios", "ratio", "proportions", "proportion"),
    "rational_numbers": ("rational numbers", "rational number"),
    "linear_equations": ("linear equations", "linear equation"),
}
_ALIAS_TOPICS = {alias: topic for topic, aliases in _TOPIC_ALIASES.items() for alias in aliases}
_TOPIC_NAMES = "|".join(map(re.escape, _ALIAS_TOPICS))
_PRACTICE = re.compile(
    r"(?:please )?(?:give me |generate |create |i want |i would like |can i have )?"
    r"(?:a |an |some )?(?:(?P<level>easy|medium|hard) )?"
    r"(?:(?:practice|problems?|exercises?)(?: (?:on|with|in))? )?"
    rf"(?P<topic>{_TOPIC_NAMES})"
    r"(?: (?:practice|problems?|exercises?))?(?: (?:at )?(?P<tail_level>easy|medium|hard)(?: difficulty)?)?"
    r"(?: please)?[.!?]?"
)


def practice_request(text: str) -> tuple[Topic | None, str | None]:
    # Разрешаем проверяемые задачи только для явно указанной темы
    match = _PRACTICE.fullmatch(" ".join(text.lower().split()))
    if match is None or (match["level"] and match["tail_level"]):
        return None, None
    return _ALIAS_TOPICS[match["topic"]], (match["level"] or match["tail_level"])


_LESSON = re.compile(
    r"(?:please )?(?:(?:can|could|would) you )?"
    r"(?:explain |tell me about |teach me about |help me understand |"
    r"give me an explanation of |what (?:is|are) |show (?:me )?learning material for )"
    rf"(?:a |an |the )?(?P<topic>{_TOPIC_NAMES})(?: to me| in simple words)?(?: please)?[.!?]?"
)


def learning_request(text: str) -> Topic | None:
    # Распознаём запрос урока по целой фразе, без совпадений внутри другой темы
    match = _LESSON.fullmatch(" ".join(text.lower().split()))
    return _ALIAS_TOPICS[match["topic"]] if match else None
