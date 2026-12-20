import pytest
from pydantic import ValidationError

from learning_agent.models import Goal, Review, Roadmap
from learning_agent.practice import STACK


def make_review(**changes):
    fields = dict(
        concept=7,
        application=7,
        explanation=7,
        gaps=[],
        misconceptions=[],
        feedback="You showed why the order matters.",
        simpler_lesson="Trace one step.",
    )
    return Review(**(fields | changes))


@pytest.mark.parametrize(
    ("changes", "score", "passed"),
    [
        ({}, 70, True),
        ({"concept": 5, "application": 6, "explanation": 9}, 69, False),
        ({"concept": 10, "application": 10, "explanation": 6}, 84, False),
        ({"concept": 10, "application": 4, "explanation": 10}, 82, False),
        ({"misconceptions": ["Order reversed"]}, 70, False),
    ],
)
def test_mastery_boundaries(changes, score, passed):
    review = make_review(**changes)
    assert review.score == score
    assert review.passed is passed


@pytest.mark.parametrize(
    "changes",
    [
        {"concept": True},
        {"application": "7"},
        {"explanation": 11},
        {"concept": -1},
        {"passed": True},
        {"feedback": " "},
    ],
)
def test_invalid_review(changes):
    with pytest.raises(ValidationError):
        make_review(**changes)


@pytest.mark.parametrize("topic", ["  ", "x" * 181])
def test_invalid_topic(topic):
    with pytest.raises(ValidationError):
        Goal(topic=topic, aim="Study")


def test_goal_sizes():
    assert len(Goal(topic="x" * 180, aim="y" * 400).aim) == 400
    with pytest.raises(ValidationError):
        Goal(topic="valid", aim="y" * 401)


@pytest.mark.parametrize("lessons", [[], [STACK], [STACK, STACK]])
def test_incomplete_or_duplicate_roadmap(lessons):
    with pytest.raises(ValidationError):
        Roadmap(brief="test", lessons=lessons)
