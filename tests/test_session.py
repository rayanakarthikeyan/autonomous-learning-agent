import pytest

from learning_agent.cli import main
from learning_agent.models import Answers
from learning_agent.practice import PRACTICE, QUEUE, STACK
from learning_agent.session import RepeatedLesson, Session
from learning_agent.store import SessionError

GOOD = Answers(
    concept="Newest",
    application="A",
    explanation="The newest book sits on top of the pile so I lift it first.",
)
BAD = Answers(concept="oldest", application="C", explanation="The oldest comes first.")
NEXT = Answers(
    concept="oldest",
    application="B",
    explanation="People join the back of a line. The oldest arrival at the front goes first.",
)


def test_fail_reopen_retry_and_finish(store):
    course_id = store.create(PRACTICE)
    session = Session(store, course_id)
    assert session.current == STACK and session.revision is None
    failure = session.submit(BAD)
    assert failure.misconceptions and failure.gaps
    resumed = Session(store, course_id)
    assert resumed.current == STACK and resumed.revision == failure
    assert resumed.submit(GOOD).passed
    assert resumed.current == QUEUE and resumed.revision is None
    assert resumed.submit(NEXT).passed
    finished = Session(store, course_id)
    assert finished.current is None
    assert "Passed after revision" in finished.summary()
    assert [a.answers for a in finished.history] == [BAD, GOOD, NEXT]
    with pytest.raises(SessionError, match="complete"):
        finished.submit(NEXT)


def test_same_topic_sessions_are_isolated(store):
    first = Session(store, store.create(PRACTICE))
    second = Session(store, store.create(PRACTICE))
    first.submit(GOOD)
    assert Session(store, second.id).history == []


def test_stale_writer_cannot_skip_lesson(store):
    first = Session(store, store.create(PRACTICE))
    stale = Session(store, first.id)
    first.submit(GOOD)
    with pytest.raises(SessionError, match="another window"):
        stale.submit(GOOD)
    assert stale.index == 0
    assert Session(store, first.id).current == QUEUE


def test_repeat_simpler_lesson(store):
    session = Session(store, store.create(PRACTICE))
    review = session.submit(BAD)
    with pytest.raises(RepeatedLesson):
        session.submit(GOOD.model_copy(update={"explanation": review.simpler_lesson.upper()}))
    assert len(session.history) == 1


def test_terminal_round_trip(monkeypatch, capsys):
    inputs = iter(["", "newest", "a", STACK.material, GOOD.explanation, "/quit"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    assert main(["demo"]) == 0
    output = capsys.readouterr().out
    assert "repeats the lesson" in output and "Checkpoint 2" in output
    assert main(["list"]) == 0
    assert "1/2 passed" in capsys.readouterr().out
    inputs = iter(["oldest", "b", NEXT.explanation])
    assert main(["resume", "1"]) == 0
    assert main(["summary", "1"]) == 0
    assert main(["history", "1"]) == 0
    output = capsys.readouterr().out
    assert "Course complete" in output and GOOD.explanation in output
    assert main(["resume", "999"]) == 1


def test_missing_key_creates_no_course(store, capsys):
    assert main(["start", "data structures"]) == 1
    assert "GROQ_API_KEY" in capsys.readouterr().err
    assert store.ids() == []
