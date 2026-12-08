import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


Difficulty = Literal["easy", "medium", "hard"]
DIFFICULTIES = ("easy", "medium", "hard")
STREAK_LENGTH = 2


class StudentProgress(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)

    correct_answers: int = Field(default=0, ge=0)
    incorrect_answers: int = Field(default=0, ge=0)
    completed_problems: int = Field(default=0, ge=0)
    current_difficulty: Difficulty = "easy"
    streak: int = Field(default=0, gt=-STREAK_LENGTH, lt=STREAK_LENGTH)

    def record(self, is_correct: bool) -> "StudentProgress":
        # Считаем подряд идущие ответы одного типа
        direction = 1 if is_correct else -1
        streak = self.streak + direction if self.streak * direction > 0 else direction
        difficulty = self.current_difficulty
        if abs(streak) == STREAK_LENGTH:
            index = DIFFICULTIES.index(difficulty) + direction
            difficulty = DIFFICULTIES[max(0, min(index, len(DIFFICULTIES) - 1))]
            streak = 0

        return StudentProgress(
            correct_answers=self.correct_answers + int(is_correct),
            incorrect_answers=self.incorrect_answers + int(not is_correct),
            completed_problems=self.completed_problems + int(is_correct),
            current_difficulty=difficulty,
            streak=streak,
        )


class ProgressStore:
    def __init__(self, path: Path | None = None):
        self._path = path
        self._progress = StudentProgress()

    def load(self) -> StudentProgress:
        # Загружаем прогресс или начинаем с начального уровня
        if self._path is None:
            return self._progress
        try:
            return StudentProgress.model_validate_json(self._path.read_bytes())
        except FileNotFoundError:
            return StudentProgress()

    def save(self, progress: StudentProgress) -> None:
        if self._path is None:
            self._progress = progress
            return

        # Заменяем файл только после полной записи JSON
        self._path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self._path.parent, delete=False
            ) as temporary:
                temporary_path = Path(temporary.name)
                json.dump(progress.model_dump(), temporary, indent=2)
                temporary.write("\n")
            os.replace(temporary_path, self._path)
            temporary_path = None
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
