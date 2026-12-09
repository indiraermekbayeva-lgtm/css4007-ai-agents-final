import logging
import re

import streamlit as st

from src import tool_agent
from src.learning_materials import LearningMaterial, available_topics, get_learning_material
from src.student_progress import DIFFICULTIES, ProgressStore
from src.topics import TOPIC_GRADES


HOME_CARDS = (
    ("Learn Theory", "Read simple rules and follow worked examples.", "Open lessons", "theory"),
    ("Practice", "Try a problem at your level and build a streak.", "Go to practice", "practice"),
    ("Ask AI", "Ask for help with a math question.", "Open chat", "ask"),
    ("My Progress", "See your saved answers and accuracy.", "View progress", "progress"),
)
SECTIONS = ("Home", *(title for title, *_ in HOME_CARDS))

_FRACTION_TERM = r"(?:\d+|\?)/(?:\d+|\?)"
_FRACTION = re.compile(r"(?<![\w/.])(\d+|\?)/(\d+|\?)(?![\w/]|\.\d)")
_TERM = rf"-?(?:{_FRACTION_TERM}|\d+(?:\.\d+)?[x%]?|x|\?)"
_LESSON_MATH = re.compile(
    rf"(?<![\w/.])({_TERM}(?:(?: [-/] | *[+×÷*=<>≤≥] *| (?:of|от) ){_TERM})+"
    rf"|{_FRACTION_TERM})(?![\w/]|\.\d)"
)
_MARKDOWN_SPECIAL = re.compile(r"([\\`*_{}\[\]<>()#+.!|$~-])")
_CHAT_PART = re.compile(
    r"(?P<display>\$\$(?!\s*\$\$)[\s\S]+?\$\$|\\\[[\s\S]+?\\\])"
    # Не закрываем формулу знаком доллара перед другой суммой или словом после пробела.
    r"|(?P<inline>\\\([^\n]+?\\\)|\$(?!\$)[^$\n]+?\$(?![$0-9])(?:(?!\w)|(?<=\S\$)))"
    r"|(?P<currency>\$[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)"
    r"|(?P<prefix>^ *(?:#{1,6} +|[-+*] +|\d+\. +))"
    r"|(?P<lesson_heading>^(?:Rules|Worked examples|Common mistakes|[A-Za-z ]+ \(Grade [56]\))$)"
    r"|(?P<literal>^```[^\n]*\n[\s\S]*?(?:^```[^\n]*|\Z)|`[^`\n]*`|(?:\$\$|\\\[)[\s\S]*\Z|[\\$`][^\n]*)",
    re.MULTILINE,
)
_LATEX_COMMAND = re.compile(r"\\([a-zA-Z]+|[% ,;!{}])")
_LATEX_ALLOWED = frozenset(
    r"frac dfrac tfrac sqrt times div cdot pm mp le leq ge geq ne neq approx pi text "
    r"left right overline alpha beta theta quad qquad % , ; ! { }".split()
)
_LATEX_ARGUMENTS = {"frac": 2, "dfrac": 2, "tfrac": 2, "sqrt": 1, "text": 1, "overline": 1}


def open_section(section, topic=None):
    st.session_state.section = section
    if topic is not None:
        # Передаём тему урока без создания новой задачи
        st.session_state.selected_practice_topic = topic


def latex_math(expression):
    expression = _FRACTION.sub(lambda m: rf"\frac{{{m[1]}}}{{{m[2]}}}", expression)
    return (
        expression.replace("×", r"\times ").replace("÷", r"\div ")
        .replace(" * ", r" \times ").replace(" / ", r" \div ")
        .replace(" of ", r"\text{ of } ").replace(" от ", r"\text{ от } ")
        .replace("%", r"\%").replace("≤", r"\le ").replace("≥", r"\ge ")
    )


def lesson_example(text):
    # Экранируем обычный текст и форматируем только распознанные формулы
    parts = _LESSON_MATH.split(text)
    return "".join(
        f"${latex_math(part)}$" if index % 2 else _MARKDOWN_SPECIAL.sub(r"\\\1", part)
        for index, part in enumerate(parts)
    )


def safe_latex(body):
    # Проверяем команды и группы перед передачей формулы в Markdown
    commands = list(_LATEX_COMMAND.finditer(body))
    if (
        not body.strip() or re.search(r"[$`&#]|(?<!\\)%|</?[A-Za-z][^>]*>", body)
        or "\\" in _LATEX_COMMAND.sub("", body)
        or any(command[1] not in _LATEX_ALLOWED for command in commands)
        or sum(command[1] == "left" for command in commands)
        != sum(command[1] == "right" for command in commands)
    ):
        return False

    stack = []
    groups = {}
    for brace in re.finditer(r"\\[{}]|[{}]", body):
        if brace[0] == "{":
            stack.append(brace.start())
        elif brace[0] == "}":
            if not stack:
                return False
            groups[stack.pop()] = brace.end()
    if stack:
        return False

    for command in commands:
        position = command.end()
        for _ in range(_LATEX_ARGUMENTS.get(command[1], 0)):
            while position < len(body) and body[position].isspace():
                position += 1
            if position not in groups:
                return False
            position = groups[position]
    if re.search(r"[_^](?:\s*$|\s*[}_^])", body):
        return False
    # Проверяем, что за показателем нет второй степени без новой основы.
    for power in re.finditer(r"\^\s*", body):
        position = power.end()
        command = _LATEX_COMMAND.match(body, position)
        end = groups.get(position, command.end() if command else position + 1)
        if body[end:].lstrip().startswith("^"):
            return False
    return True


def format_chat_reply(reply, *, is_lesson=False):
    # Сохраняем структуру сообщения, а ссылки и HTML показываем как текст
    parts = []
    start = 0
    for match in _CHAT_PART.finditer(reply):
        parts.append(lesson_example(reply[start:match.start()]))
        segment = match[0]
        if match.lastgroup == "prefix":
            parts.append(segment)
        elif match.lastgroup == "lesson_heading" and is_lesson:
            parts.append(f"\n\n### {segment}\n\n")
        elif match.lastgroup in ("literal", "lesson_heading", "currency"):
            parts.append(_MARKDOWN_SPECIAL.sub(r"\\\1", segment))
        else:
            block = match.lastgroup == "display"
            delimiter = 2 if block or segment.startswith("\\") else 1
            body = segment[delimiter:-delimiter]
            if safe_latex(body):
                parts.append(f"\n\n$$\n{body.strip()}\n$$\n\n" if block else f"${body.strip()}$")
            else:
                parts.append(_MARKDOWN_SPECIAL.sub(r"\\\1", segment))
        start = match.end()
    parts.append(lesson_example(reply[start:]))
    return "".join(parts)


def show_home():
    with st.container(key="welcome"):
        st.caption("GRADES 5–6")
        st.title("Welcome to AI Math Tutor")
        st.write("Choose a lesson, try a practice problem, or ask a math question.")
    with st.container(key="home_cards"):
        for start in (0, 2):
            for column, (title, description, label, card) in zip(st.columns(2), HOME_CARDS[start:start + 2]):
                with column, st.container(border=True, key=f"card_{card}"):
                    st.subheader(title)
                    st.write(description)
                    st.button(label, key=f"home_{card}", width="stretch",
                              on_click=open_section, args=(title,))


def topic_name(topic):
    return topic.replace("_", " ").capitalize()


def select_topic(section):
    try:
        topics = available_topics()
    except (OSError, ValueError):
        st.error("The lesson list could not be loaded.")
        return None
    if not topics:
        st.info("There are no lessons to show yet.")
        return None

    grade = st.radio("Show this grade first", (5, 6), horizontal=True, key=f"{section}_grade")
    # Показываем темы обоих классов и ставим выбранный класс первым
    ordered = sorted(topics, key=lambda topic: TOPIC_GRADES[topic] != grade)
    previous = st.session_state.get("selected_practice_topic") if section == "practice" else None
    topic = st.selectbox(
        "Topic", ordered, index=ordered.index(previous) if previous in ordered else 0,
        key=f"{section}_topic",
        format_func=lambda topic: f"{topic_name(topic)} · Grade {TOPIC_GRADES[topic]}",
    )
    if section == "practice":
        st.session_state.selected_practice_topic = topic
    return topic


def get_tutor():
    # Создаём агента только после нажатия кнопки и сохраняем его для повторных запусков
    if "tutor" not in st.session_state:
        tutor = tool_agent.create_local_tutor()
        if tutor is not None:
            st.session_state.tutor = tutor
    return st.session_state.get("tutor")


def run_action(action, text):
    try:
        tutor = get_tutor()
        if tutor is None:
            return "Set OPENAI_API_KEY on the server to use this section.", "failed"
        with st.spinner("Working on it…"):
            reply = action(tutor, text)
        return reply, tutor.last_outcome
    except Exception:
        # Показываем только безопасное сообщение об ошибке
        return "The tutor is unavailable. Please try again.", "failed"


def show_reply(reply, outcome):
    if not reply:
        return
    if outcome == "failed":
        st.error(reply)
    elif outcome == "partially_completed":
        st.warning(reply)
    else:
        if outcome == "unverified":
            st.caption("Unverified")
        st.text(reply)


def show_theory():
    st.header("Learn Theory")
    topic = select_topic("theory")
    if topic is None:
        return
    try:
        lesson = LearningMaterial.model_validate(get_learning_material.invoke({"topic": topic}))
    except (OSError, ValueError, KeyError):
        st.error("This lesson could not be loaded.")
        return

    with st.container(border=True):
        st.subheader(topic_name(lesson.topic))
        st.text(lesson.explanation)
    st.button("Start Practice", key="lesson_practice", type="primary",
              on_click=open_section, args=("Practice", topic))
    for title, items in (
        ("Rules", lesson.rules),
        ("Worked examples", lesson.worked_examples),
        ("Common mistakes", lesson.common_mistakes),
    ):
        st.subheader(title)
        for item in items:
            with st.container(border=True):
                if title == "Worked examples":
                    st.markdown(lesson_example(item))
                else:
                    st.text(item)


def show_practice():
    st.header("Practice")
    topic = select_topic("practice")
    if topic is None:
        return
    difficulty = st.radio("Starting difficulty", DIFFICULTIES, format_func=str.title, horizontal=True, key="starting_level")
    st.session_state.setdefault("answer_turn", 0)

    if st.button("Generate problem", key="generate_problem", type="primary"):
        request = f"{difficulty} {topic_name(topic)}"
        st.session_state.practice_reply = run_action(tool_agent.MathTutor.request_problem, request)
        st.session_state.answer_turn += 1

    tutor = st.session_state.get("tutor")
    question = tutor.active_question if tutor else None
    reply, outcome = st.session_state.get("practice_reply", ("", None))
    # Выводим задачу отдельно от сообщения агента
    lines = [line for line in reply.splitlines() if line != question]
    if lines and lines[0] == "Correct answer!":
        st.success(lines.pop(0))
    elif lines and lines[0] == "Incorrect answer. Try again!":
        lines.pop(0)
        st.warning("Not quite. Take another look and try again.")
    show_reply("\n".join(lines), outcome)

    if question is None:
        return
    with st.container(border=True):
        st.caption(f"Current difficulty · {tutor.active_difficulty.title()}")
        if question.startswith("Solve for x: "):
            st.write("Solve for x")
        st.latex(latex_math(question.removeprefix("Solve for x: ")))

    st.button(
        "Get a hint", key="practice_hint", on_click=tutor.reveal_hint,
        disabled=len(tutor.revealed_hints) >= 2,
    )
    for index, hint in enumerate(tutor.revealed_hints, start=1):
        st.markdown(f"**Hint {index}.** {lesson_example(hint)}")

    # Меняем ключ после отправки, чтобы старое событие не ответило на новую задачу
    with st.form(f"answer_{st.session_state.answer_turn}", clear_on_submit=True):
        answer = st.text_input("Your answer", placeholder="For example, 12, 3/4, or 1 2/3", max_chars=200)
        submitted = st.form_submit_button("Check answer", type="primary")
    st.caption("Submitting a valid answer records it in your local progress.")
    if submitted and answer.strip():
        st.session_state.answer_turn += 1
        st.session_state.practice_reply = run_action(
            lambda tutor, text: tutor.submit_answer(text, continue_practice=True), answer,
        )
        st.rerun()


def show_ask():
    st.header("Ask AI")
    history = st.session_state.setdefault("chat_history", [])
    if not history:
        st.caption("Try asking, “Why do we need a common denominator?”")

    # Восстанавливаем сообщения без повторных вызовов агента
    for question, reply, outcome in history:
        with st.chat_message("user"):
            st.text(question)
        with st.chat_message("assistant"):
            if reply and outcome in ("completed", "unverified"):
                if outcome == "unverified":
                    st.caption("Unverified")
                st.markdown(format_chat_reply(reply, is_lesson=outcome == "completed"))
            else:
                show_reply(reply, outcome)

    question = st.chat_input("Ask a math question", max_chars=1000, key=f"chat_{len(history)}")
    if question and question.strip():
        reply, outcome = run_action(tool_agent.MathTutor.ask_math, question)
        history.append((question, reply, outcome))
        st.rerun()


def show_progress():
    st.header("My Progress")
    try:
        progress = ProgressStore(tool_agent.PROGRESS_PATH).load()
    except (OSError, ValueError):
        st.error("Your saved progress could not be loaded.")
        return
    counts = (
        ("Correct answers", progress.correct_answers),
        ("Incorrect answers", progress.incorrect_answers),
        ("Completed problems", progress.completed_problems),
        ("Saved difficulty", progress.current_difficulty.title()),
    )
    with st.container(key="progress_metrics"):
        for start in (0, 2):
            for column, (label, value) in zip(st.columns(2), counts[start:start + 2]):
                column.metric(label, value, border=True)

    with st.container(border=True):
        st.subheader("Answer accuracy")
        attempts = progress.correct_answers + progress.incorrect_answers
        if attempts:
            accuracy = progress.correct_answers / attempts
            st.progress(
                accuracy,
                text=f"{accuracy:.0%} · {progress.correct_answers} correct out of {attempts} saved answers",
            )
        else:
            st.caption("Accuracy will appear after your first saved answer.")


def main():
    st.set_page_config(page_title="AI Math Tutor", page_icon="✏️")
    logging.getLogger("src.tool_agent").setLevel(logging.INFO)
    st.html("""
        <style>
        .st-key-welcome {
            background: radial-gradient(ellipse at 100% 0%, #e7ddff, transparent 65%), #e9f3ff;
            border: 1px solid #d9e5ff;
            border-radius: 1.25rem;
            padding: clamp(1rem, 4vw, 2.5rem);
            margin-bottom: 1rem;
        }
        .st-key-welcome h1 { color: #262352; text-wrap: balance; }
        .st-key-home_cards [class*="st-key-card_"] {
            background: #fff;
            border-radius: 1rem;
        }
        .st-key-card_theory, .st-key-card_ask { box-shadow: inset 0 3px #a6caff; }
        .st-key-card_practice, .st-key-card_progress { box-shadow: inset 0 3px #c2adff; }
        @media (max-width: 560px) {
            :is(.st-key-home_cards, .st-key-progress_metrics) [data-testid="stHorizontalBlock"] {
                flex-wrap: wrap;
            }
            :is(.st-key-home_cards, .st-key-progress_metrics) [data-testid="stColumn"] {
                min-width: 100%;
            }
        }
        </style>
    """)
    section = st.session_state.setdefault("section", "Home")
    with st.sidebar:
        st.subheader("AI Math Tutor")
        for name in SECTIONS:
            st.button(
                name, key=f"nav_{name}", width="stretch",
                type="primary" if name == section else "secondary",
                on_click=open_section, args=(name,),
            )
    {
        "Home": show_home,
        "Learn Theory": show_theory,
        "Practice": show_practice,
        "Ask AI": show_ask,
        "My Progress": show_progress,
    }[section]()


if __name__ == "__main__":
    main()
