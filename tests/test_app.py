import json
from pathlib import Path
from unittest.mock import Mock

import pytest
from langchain_core.messages import AIMessage
from streamlit.testing.v1 import AppTest

from src import agent, tool_agent
from src.math_tools import question_answer
from src.problem_store import ProblemStore
from src.student_progress import ProgressStore, StudentProgress


APP = Path(__file__).resolve().parents[1] / "app.py"


def select_tool(name, **arguments):
    return AIMessage(content="", tool_calls=[{"name": name, "args": arguments, "id": "offline"}])


@pytest.fixture
def web(monkeypatch, tmp_path):
    path = tmp_path / "progress.json"
    monkeypatch.setattr(tool_agent, "PROGRESS_PATH", path)
    monkeypatch.setattr(agent, "_problem_store", ProblemStore())
    model = Mock()
    tool_model = model.bind_tools.return_value

    def choose(messages):
        context = json.loads(messages[-1].content)
        if "learning_topic" in context:
            return select_tool("get_learning_material", topic=context["learning_topic"])
        if context["goal"] == "submit_answer":
            return select_tool(
                "verify_math_answer", problem_id=context["active_problem"]["problem_id"],
                student_answer=context["student_input"],
            )
        return select_tool("create_math_problem", topic=context["practice_topic"])

    tool_model.invoke.side_effect = choose
    explanation = {"kind": "math_explanation", "explanation": "A prime has two positive factors."}
    model.invoke.return_value = AIMessage(content=json.dumps(explanation))
    factory = Mock(side_effect=lambda: tool_agent.MathTutor(model, progress_path=path))
    monkeypatch.setattr(tool_agent, "create_local_tutor", factory)
    return AppTest.from_file(str(APP)).run(), path, factory, model


def go_to(app, section):
    app.sidebar.button(key=f"nav_{section}").click().run()
    assert not app.exception


def test_theory_and_saved_progress_work_without_creating_an_agent(web):
    app, path, factory, _ = web
    assert not app.exception
    assert app.title[0].value == "Welcome to AI Math Tutor"
    assert [button.label for button in app.sidebar.button] == [
        "Home", "Learn Theory", "Practice", "Ask AI", "My Progress",
    ]
    app.button(key="home_theory").click().run()
    assert [heading.value for heading in app.main.subheader][1:] == [
        "Rules", "Worked examples", "Common mistakes",
    ]
    assert all(text.value for text in app.text)
    app.radio(key="theory_grade").set_value(6).run()
    selector = app.selectbox(key="theory_topic")
    assert selector.options[0].endswith("Grade 6")
    selector.set_value("fractions").run()
    assert app.subheader[0].value == "Fractions"
    assert "The denominator cannot be zero." in app.text[0].value
    assert any(r"\frac{12}{18}" in item.value for item in app.markdown)
    app.button(key="lesson_practice").click().run()
    assert app.selectbox(key="practice_topic").value == "fractions"
    assert not app.latex
    factory.assert_not_called()

    go_to(app, "My Progress")
    assert not app.get("progress")
    ProgressStore(path).save(StudentProgress(
        correct_answers=7, incorrect_answers=2, completed_problems=7, current_difficulty="hard",
    ))
    go_to(app, "My Progress")
    assert {metric.label: metric.value for metric in app.metric} == {
        "Correct answers": "7", "Incorrect answers": "2",
        "Completed problems": "7", "Saved difficulty": "Hard",
    }
    assert "78%" in app.get("progress")[0].proto.text
    factory.assert_not_called()


@pytest.mark.parametrize("topic, formula", [
    ("fractions", r"\frac"),
    ("linear_equations", "x + "),
])
def test_practice_displays_math_with_latex(web, topic, formula):
    app, _, _, _ = web
    go_to(app, "Practice")
    app.selectbox(key="practice_topic").set_value(topic).run()
    app.button(key="generate_problem").click().run()
    assert not app.exception
    assert formula in app.latex[0].value


def test_practice_and_ask_keep_state_and_record_one_answer(web):
    app, path, factory, model = web
    store = ProgressStore(path)
    store.save(StudentProgress(current_difficulty="hard", streak=1))
    go_to(app, "Practice")
    app.selectbox(key="practice_topic").set_value("decimals").run()
    app.radio(key="starting_level").set_value("easy").run()
    factory.assert_not_called()
    model.bind_tools.return_value.invoke.assert_not_called()

    app.button(key="generate_problem").click().run()
    tutor = app.session_state["tutor"]
    question = tutor.active_question
    assert any(question in item.value for item in app.latex)
    assert tutor.active_difficulty == "easy"
    assert store.load().correct_answers == 0

    go_to(app, "Ask AI")
    app.chat_input[0].set_value("What is a prime number?").run()
    assert [message.name for message in app.chat_message] == ["user", "assistant"]
    assert any("A prime has two positive factors" in item.value for item in app.markdown)
    assert app.caption[-1].value == "Unverified"
    assert tutor.active_question == question

    app.chat_input[0].set_value("What is a factor?").run()
    assert len(app.chat_message) == 4
    chat_calls = model.invoke.call_count
    go_to(app, "Home")
    go_to(app, "Ask AI")
    assert len(app.chat_message) == 4
    assert model.invoke.call_count == chat_calls

    go_to(app, "Practice")
    assert app.session_state["tutor"] is tutor
    app.text_input[0].set_value("0")
    next(button for button in app.button if button.label == "Check answer").click().run()
    assert app.warning[0].value == "Not quite. Take another look and try again."
    assert tutor.active_question == question
    assert store.load().incorrect_answers == 1
    app.text_input[0].set_value(question_answer(question, "decimals"))
    next(button for button in app.button if button.label == "Check answer").click().run()
    assert not app.exception
    assert app.success[0].value == "Correct answer!"
    assert tutor.active_question is not None
    assert tutor.active_difficulty == "easy"
    assert store.load().correct_answers == 1

    call_count = model.bind_tools.return_value.invoke.call_count
    app.run()
    go_to(app, "My Progress")
    go_to(app, "Practice")
    assert app.session_state["tutor"] is tutor
    assert app.text_input[0].value == ""
    assert model.bind_tools.return_value.invoke.call_count == call_count
    assert store.load().correct_answers == 1
    factory.assert_called_once()


@pytest.mark.parametrize("fault", [None, RuntimeError("private provider details")])
def test_service_configuration_and_errors_are_safe(web, fault):
    app, path, factory, _ = web
    factory.side_effect = None if fault is None else fault
    factory.return_value = None
    go_to(app, "Practice")
    app.button(key="generate_problem").click().run()
    assert not app.exception
    assert app.error[0].value == (
        "Set OPENAI_API_KEY on the server to use this section."
        if fault is None else "The tutor is unavailable. Please try again."
    )
    assert not path.exists()


def test_chat_formats_local_lesson_headings_and_fractions(web):
    app, _, _, model = web
    go_to(app, "Ask AI")
    app.chat_input[0].set_value("Explain fractions.").run()
    assert not app.exception
    reply = app.chat_message[1].markdown[0].value
    assert "### Fractions (Grade 5)" in reply
    assert "### Worked examples" in reply
    assert r"$\frac{12}{18}$" in reply
    assert not any(caption.value == "Unverified" for caption in app.caption)
    model.invoke.assert_not_called()


@pytest.mark.parametrize("explanation, expected", [
    (
        "# Try this\n\n- Find 2/5 + 3/4 = ?.\n- Next, use 3/8 = ?/20.",
        (r"# Try this", r"- Find $\frac{2}{5} + \frac{3}{4} = ?$",
         r"- Next, use $\frac{3}{8} = \frac{?}{20}$"),
    ),
    (
        "## Решение\n\n1. Сложим 2/5 + 3/4.\n2. Найдём 25% от 60 = 15.",
        ("## Решение", r"1. Сложим $\frac{2}{5} + \frac{3}{4}$",
         r"2. Найдём $25\%\text{ от } 60 = 15$"),
    ),
    (
        r"Keep $\frac{2}{5}$, \(x=4\), and \[\sqrt{9}=3\].",
        (r"$\frac{2}{5}$", "$x=4$", "$$\n" + r"\sqrt{9}=3" + "\n$$"),
    ),
    (
        r"Broken $\frac{1}$, $\frac{1}{2$, and $\href{https://example.org}{x}$.",
        (r"\$\\frac\{1\}\$", r"\$\\frac\{1\}\{2\$", r"\$\\href"),
    ),
])
def test_chat_formats_explanations_offline(web, explanation, expected):
    app, _, _, model = web
    model.invoke.return_value = AIMessage(content=json.dumps({
        "kind": "math_explanation", "explanation": explanation,
    }))
    go_to(app, "Ask AI")
    app.chat_input[0].set_value("Explain this example.").run()
    assert not app.exception
    reply = app.chat_message[1].markdown[0].value
    assert all(part in reply for part in expected)
    if "\n\n" in explanation:
        assert "\n\n" in reply
    assert app.chat_message[1].caption[0].value == "Unverified"
    model.invoke.assert_called_once()


def test_chat_leaves_code_dates_and_markup_as_text():
    from app import format_chat_reply, latex_math

    assert latex_math("?/20") == r"\frac{?}{20}"
    assert latex_math("3/?") == r"\frac{3}{?}"
    output = format_chat_reply("A date: 2026/12/09. Code: `2/5`. <b>Text</b>.")
    assert "2026/12/09" in output
    assert r"\`2/5\`" in output
    assert r"\<b\>Text\</b\>" in output
    assert r"\frac" not in output
    assert r"\frac" not in format_chat_reply("Unsupported fraction: 3.5/6.")
    assert r"\frac{2}{5} + \frac{3}{4}" not in format_chat_reply("Broken block: $$\n2/5 + 3/4")
    assert format_chat_reply("$2 < 5$") == "$2 < 5$"


def test_hints_do_not_call_models_or_save_progress_and_reset_for_new_problem(web, monkeypatch):
    app, path, _, model = web
    store = ProgressStore(path)
    saved = StudentProgress(current_difficulty="medium", streak=1, correct_answers=7)
    store.save(saved)
    monkeypatch.setattr(agent, "generate_fraction_problem", lambda difficulty: {
        "question": "5/6 + 5/6 = ?", "correct_answer": "5/3",
        "topic": "fractions", "difficulty": difficulty,
    })
    go_to(app, "Practice")
    app.selectbox(key="practice_topic").set_value("fractions").run()
    app.button(key="generate_problem").click().run()
    tutor = app.session_state["tutor"]
    question = tutor.active_question
    selection_model = model.bind_tools.return_value
    calls = model.invoke.call_count, selection_model.invoke.call_count

    app.button(key="practice_hint").click().run()
    assert len(tutor.revealed_hints) == 1
    app.button(key="practice_hint").click().run()
    assert len(tutor.revealed_hints) == 2
    assert app.button(key="practice_hint").disabled
    tutor.reveal_hint()
    assert len(tutor.revealed_hints) == 2
    visible = [item.value for item in app.markdown if item.value.startswith("**Hint")]
    assert len(visible) == 2
    assert r"\frac{5}{6}" in visible[1]
    assert all("5/3" not in hint and r"\frac{5}{3}" not in hint for hint in visible)
    assert (model.invoke.call_count, selection_model.invoke.call_count) == calls
    assert store.load() == saved
    assert tutor.active_difficulty == "easy"

    go_to(app, "Learn Theory")
    go_to(app, "Practice")
    assert len(tutor.revealed_hints) == 2
    assert tutor.active_question == question
    assert "1 2/3" in app.text_input[0].placeholder
    app.text_input[0].set_value("-1(2/3)")
    next(button for button in app.button if button.label == "Check answer").click().run()
    assert app.warning[0].value == "Not quite. Take another look and try again."
    assert len(tutor.revealed_hints) == 2
    assert store.load().incorrect_answers == 1

    app.text_input[0].set_value("1 2/3")
    next(button for button in app.button if button.label == "Check answer").click().run()
    assert not app.exception
    assert app.success[0].value == "Correct answer!"
    assert store.load().correct_answers == 8
    assert tutor.active_question == question
    assert not tutor.revealed_hints
    assert not app.button(key="practice_hint").disabled

    app.button(key="practice_hint").click().run()
    assert len(tutor.revealed_hints) == 1
    app.button(key="generate_problem").click().run()
    assert tutor.active_question == question
    assert not tutor.revealed_hints


def test_chat_keeps_dollar_amounts_as_text():
    from app import format_chat_reply

    assert format_chat_reply("Prices are $5 and $10.") == r"Prices are \$5 and \$10\."
    assert format_chat_reply("Price: $1,200.50. Formula: $x^2$.") == (
        r"Price: \$1,200\.50\. Formula: $x^2$\."
    )
    assert format_chat_reply("Math: $5 + 10$.") == r"Math: $5 + 10$\."


@pytest.mark.parametrize("formula", ["x^2^3", "x^{2^{3}}^4", r"x^\alpha ^3"])
def test_chat_shows_repeated_superscripts_as_text(formula):
    from app import format_chat_reply

    reply = format_chat_reply(f"Broken: ${formula}$.")
    assert reply.startswith(r"Broken: \$")
    assert reply.endswith(r"\$\.")


def test_chat_preserves_valid_superscripts():
    from app import format_chat_reply

    assert format_chat_reply("$x^{2^3} + y^2$") == "$x^{2^3} + y^2$"
    assert format_chat_reply(r"\[\frac{x^2}{y^3}\]") == (
        "\n\n$$\n" + r"\frac{x^2}{y^3}" + "\n$$\n\n"
    )


def test_practice_shows_local_mistake_and_clears_it_on_new_problem(web, monkeypatch):
    app, path, _, model = web
    questions = iter([("1/2 + 1/3 = ?", "5/6"), ("1/4 + 1/2 = ?", "3/4")])

    def generate(difficulty):
        question, answer = next(questions)
        return dict(question=question, correct_answer=answer, difficulty=difficulty, topic="fractions")

    monkeypatch.setattr(agent, "generate_fraction_problem", generate)
    go_to(app, "Practice")
    app.selectbox(key="practice_topic").set_value("fractions").run()
    app.button(key="generate_problem").click().run()
    app.text_input[0].set_value("2/5")
    next(button for button in app.button if button.label == "Check answer").click().run()
    assert not app.exception
    assert app.warning[0].value == "Not quite. Take another look and try again."
    assert app.text[0].value == (
        "It looks like you added the numerators and denominators separately. "
        "Use a common denominator and add only the numerators."
    )
    assert model.invoke.call_count == 1
    assert model.bind_tools.return_value.invoke.call_count == 2
    assert ProgressStore(path).load().incorrect_answers == 1
    app.button(key="generate_problem").click().run()
    assert not app.exception and not app.warning
    assert app.session_state["tutor"].active_question == "1/4 + 1/2 = ?"
    assert all("numerators" not in item.value for item in app.text)
