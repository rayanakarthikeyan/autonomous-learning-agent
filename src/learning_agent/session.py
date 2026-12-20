"""One learner turn at a time. Persist accepted evidence before moving on."""

import logging
from datetime import UTC, datetime

from . import practice, tutor
from .models import Answers, Attempt, Lesson, Review
from .store import SessionError, Store

log = logging.getLogger(__name__)


class RepeatedLesson(SessionError):
    """The learner needs to rephrase before grading."""


def normalize(text: str) -> str:
    return " ".join(text.casefold().split())


class Session:
    def __init__(self, store: Store, course_id: int):
        self.store = store
        self.id = course_id
        self.course, self.history = store.load(course_id)
        self.lessons = self.course.roadmap.lessons
        self.index = sum(item.passed for item in self.history)

    @property
    def current(self) -> Lesson | None:
        return self.lessons[self.index] if self.index < len(self.lessons) else None

    @property
    def revision(self) -> Review | None:
        if self.history and not self.history[-1].passed:
            return self.history[-1].review
        return None

    def submit(self, answers: Answers) -> Review:
        lesson = self.current
        if lesson is None:
            raise SessionError("This course is already complete.")
        evaluate = practice.assess if self.course.mode == "practice" else tutor.assess
        explanations = [lesson.material]
        if self.revision:
            explanations.append(self.revision.simpler_lesson)
        if any(normalize(answers.explanation) == normalize(text) for text in explanations):
            raise RepeatedLesson("That repeats the lesson. Rephrase it with your own example.")
        review = evaluate(lesson, answers)
        attempt = Attempt(
            lesson_index=self.index,
            answers=answers,
            review=review,
            passed=review.passed,
            created_at=datetime.now(UTC).isoformat(timespec="seconds"),
        )
        self.store.append(self.id, len(self.history) + 1, attempt)
        self.history.append(attempt)
        if attempt.passed:
            self.index += 1
        log.info("Saved session %d attempt %d", self.id, len(self.history))
        return review

    def status(self) -> str:
        return (
            f"#{self.id} | {self.course.goal.topic} | {self.course.mode} | "
            f"{self.index}/{len(self.lessons)} passed | {len(self.history)} attempts"
        )

    def summary(self) -> str:
        lines = [self.status(), self.course.roadmap.brief]
        lines.extend(f"Source input: {source}" for source in self.course.sources)
        for i, lesson in enumerate(self.lessons):
            records = [a for a in self.history if a.lesson_index == i]
            scores = " -> ".join(str(a.review.score) for a in records)
            state = "passed" if i < self.index else "next" if i == self.index else "locked"
            lines.append(f"{i + 1}. {lesson.title} [{state}] {scores}".rstrip())
            lines.append(f"   {lesson.objective}")
            if any(not a.passed for a in records):
                lines.append(
                    "   Revision needed" if i == self.index else "   Passed after revision"
                )
        if self.revision:
            lines.append(self.revision.feedback)
            lines.extend(
                f"Review: {gap}" for gap in self.revision.gaps + self.revision.misconceptions
            )
        if not self.current:
            lines.append("Course complete. Try applying each idea to a fresh example tomorrow.")
        return "\n".join(lines)
