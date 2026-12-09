from typing import Literal

from langchain_core.tools import tool
from pydantic import BaseModel, ConfigDict, Field

from src.math_tools import generate_problem, generate_fraction_problem, generate_topic_problem
from src.topics import Topic
from src.problem_store import ProblemStore


_problem_store = ProblemStore()


class ToolInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class CreateMathProblemInput(ToolInput):
    difficulty: Literal["easy", "medium", "hard"] = "easy"


class CreateTopicProblemInput(CreateMathProblemInput):
    topic: Topic = "whole_numbers"


class VerifyMathAnswerInput(ToolInput):
    problem_id: str = Field(min_length=1, max_length=36)
    student_answer: str = Field(min_length=1, max_length=200)


# Создаём задачу на сложение целых чисел и сохраняем ответ
@tool(args_schema=CreateTopicProblemInput)
def create_math_problem(difficulty: str = "easy", topic: Topic = "whole_numbers") -> dict:
    """Generate a graded exercise on a supported math topic.

    Args:
        difficulty: Problem difficulty: easy, medium, or hard.
        topic: The supported math topic.
    """
    if topic == "whole_numbers":
        return _problem_store.add(topic=topic, **generate_problem(difficulty))
    if topic == "fractions":
        return _problem_store.add(**generate_fraction_problem(difficulty))
    return _problem_store.add(**generate_topic_problem(topic, difficulty))


# Проверяем ответ ученика по сохранённому ответу
@tool(args_schema=VerifyMathAnswerInput)
def verify_math_answer(problem_id: str, student_answer: str) -> dict:
    """Check whether a student's math answer is correct.

    Args:
        problem_id: The ID returned when the problem was generated.
        student_answer: The answer provided by the student.
    """
    return _problem_store.verify(problem_id, student_answer)


# Создаём задачу на сложение дробей и сохраняем ответ
@tool(args_schema=CreateMathProblemInput)
def create_fraction_problem(difficulty: str = "easy") -> dict:
    """Generate a fraction addition problem for a student."""
    return _problem_store.add(**generate_fraction_problem(difficulty))


# Проверяем работу инструментов локально
if __name__ == "__main__":
    result = create_math_problem.invoke({"difficulty": "easy"})
    print(result)
    print(verify_math_answer.invoke({
        "student_answer": "2/4",
        "problem_id": result["problem_id"]
    }))
    print(create_fraction_problem.invoke({}))
