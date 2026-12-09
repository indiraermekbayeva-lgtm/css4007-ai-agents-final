import json
from pathlib import Path
from typing import Annotated, Literal

from langchain_core.tools import tool
from pydantic import AfterValidator, BeforeValidator, BaseModel, ConfigDict, Field, model_validator

from src.topics import TOPIC_GRADES, Topic


_DATA = Path(__file__).resolve().parents[1] / "data"
_GRADE_FILES = {5: _DATA / "grade_5.json", 6: _DATA / "grade_6.json"}


def printable_text(text: str) -> str:
    if not text.strip() or not text.isprintable():
        raise ValueError("Invalid learning material text.")
    return text


def integer_grade(value):
    if type(value) is not int:
        raise ValueError("Grade must be an integer.")
    return value


Grade = Annotated[Literal[5, 6], BeforeValidator(integer_grade)]
MaterialText = Annotated[str, Field(min_length=1, max_length=400), AfterValidator(printable_text)]
MaterialList = Annotated[list[MaterialText], Field(min_length=1, max_length=5)]


class LearningMaterialInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    topic: Topic
    grade: Grade | None = None

    @model_validator(mode="after")
    def validate_grade(self):
        if self.grade is not None and self.grade != TOPIC_GRADES[self.topic]:
            raise ValueError("This topic is filed under another grade.")
        return self


class LessonContent(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    explanation: MaterialText
    rules: MaterialList
    worked_examples: MaterialList
    common_mistakes: MaterialList


class LearningMaterial(LessonContent):
    topic: Topic
    grade: Grade

    def display(self) -> str:
        # Показываем проверенные поля как учебный текст без запроса к модели
        title = self.topic.replace("_", " ").capitalize()
        lines = [f"{title} (Grade {self.grade})", self.explanation]
        for heading, items in (
            ("Rules", self.rules), ("Worked examples", self.worked_examples),
            ("Common mistakes", self.common_mistakes),
        ):
            lines.extend((heading, *(f"- {item}" for item in items)))
        return "\n".join(lines)


def _read_lessons(grade: Grade) -> dict:
    # Читаем только заранее заданный файл класса
    with _GRADE_FILES[grade].open(encoding="utf-8") as source:
        lessons = json.load(source)
    if not isinstance(lessons, dict):
        raise ValueError("Invalid lesson file.")
    return lessons


def available_topics() -> list[Topic]:
    # Сверяем темы реестра с содержимым локальных файлов
    lessons = {grade: _read_lessons(grade) for grade in _GRADE_FILES}
    return [topic for topic, grade in TOPIC_GRADES.items() if topic in lessons[grade]]


@tool(args_schema=LearningMaterialInput)
def get_learning_material(topic: Topic, grade: int | None = None) -> dict:
    """Get a local lesson for a supported topic. Grade is the lesson's file index, not the student's grade."""
    request = LearningMaterialInput(topic=topic, grade=grade)
    lesson_grade = TOPIC_GRADES[request.topic]
    lesson = LessonContent.model_validate(_read_lessons(lesson_grade)[request.topic])
    return {"topic": request.topic, "grade": lesson_grade, **lesson.model_dump()}
