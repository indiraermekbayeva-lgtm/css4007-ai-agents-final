import json
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from src import learning_materials
from src.learning_materials import get_learning_material
from src.topics import TOPIC_GRADES


@pytest.mark.parametrize("topic, grade", TOPIC_GRADES.items())
def test_each_topic_has_a_complete_lesson(topic, grade):
    material = get_learning_material.invoke({"topic": topic})
    assert material == get_learning_material.invoke({"topic": topic, "grade": grade})
    assert material["topic"] == topic
    assert material["grade"] == grade
    assert material["explanation"]
    assert all(material[field] for field in ("rules", "worked_examples", "common_mistakes"))


@pytest.mark.parametrize("arguments", [
    {"topic": "../.env"}, {"topic": "geometry"}, {"topic": "decimals", "grade": 8},
    {"topic": "decimals", "grade": 5.0}, {"topic": "decimals", "grade": "5"},
    {"topic": "decimals", "grade": 6}, {"topic": "decimals", "path": ".env"},
])
def test_invalid_material_arguments_never_open_a_file(monkeypatch, arguments):
    file = Mock()
    monkeypatch.setattr(learning_materials, "_GRADE_FILES", {5: file, 6: file})
    with pytest.raises(ValidationError):
        get_learning_material.invoke(arguments)
    file.open.assert_not_called()


def test_material_rejects_terminal_control_characters(tmp_path, monkeypatch):
    file = tmp_path / "grade_5.json"
    lesson = get_learning_material.invoke({"topic": "decimals"})
    content = {key: value for key, value in lesson.items() if key not in ("topic", "grade")}
    content["explanation"] = "Hidden terminal command\x1b[2J"
    file.write_text(json.dumps({"decimals": content}))
    monkeypatch.setitem(learning_materials._GRADE_FILES, 5, file)
    with pytest.raises(ValidationError):
        get_learning_material.invoke({"topic": "decimals"})
