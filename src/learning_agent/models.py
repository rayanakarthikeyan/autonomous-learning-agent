"""Validated records and the single mastery policy shared by both tutors."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

NonBlank = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Text = Annotated[NonBlank, Field(max_length=3000)]
Mark = Annotated[int, Field(ge=0, le=10, strict=True)]
TEACH_BACK = "Teach this idea to a beginner in your own words. Explain why it works with an everyday example."


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Goal(Record):
    topic: NonBlank = Field(max_length=180)
    aim: NonBlank = Field(max_length=400)


class Lesson(Record):
    title: Text
    objective: Text
    material: Text
    concept_question: Text
    application_question: Text
    key_ideas: list[Text] = Field(min_length=1, max_length=5)


class Roadmap(Record):
    brief: Text
    lessons: list[Lesson] = Field(min_length=2, max_length=5)

    @model_validator(mode="after")
    def unique_titles(self):
        if len({lesson.title.casefold() for lesson in self.lessons}) != len(self.lessons):
            raise ValueError("Repeated lesson title")
        return self


class Course(Record):
    goal: Goal
    mode: Literal["practice", "groq"]
    roadmap: Roadmap
    sources: list[Text] = Field(default_factory=list)


class Answers(Record):
    concept: Text
    application: Text
    explanation: Text


class Review(Record):
    concept: Mark
    application: Mark
    explanation: Mark
    feedback: Text
    gaps: list[Text] = Field(max_length=5)
    misconceptions: list[Text] = Field(max_length=5)
    simpler_lesson: Text

    @property
    def score(self) -> int:
        return 3 * self.concept + 3 * self.application + 4 * self.explanation

    @property
    def passed(self) -> bool:
        return (
            self.score >= 70
            and self.explanation >= 7
            and min(self.concept, self.application) >= 5
            and not self.misconceptions
        )


class Attempt(Record):
    lesson_index: int = Field(ge=0)
    answers: Answers
    review: Review
    passed: bool  # Persist the decision so later policy changes don't rewrite history.
    created_at: Text
