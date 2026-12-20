"""A small, deliberately transparent exercise for key-free demonstrations."""

import re

from .models import Answers, Course, Goal, Lesson, Review, Roadmap

STACK = Lesson(
    title="Stacks",
    objective="Predict which item a pop removes.",
    material="Picture clean plates piled on a counter. Push puts a plate on top. "
    "Pop takes the top one away. The last plate added is the first one you can take.",
    concept_question="Which item leaves first? Type newest or oldest.",
    application_question="Push A, B, C in order. Pop twice. Which letter is on top now? Type one letter.",
    key_ideas=["Newest first", "Insertion and removal at the same end"],
)
QUEUE = Lesson(
    title="Queues",
    objective="Predict which item a dequeue removes.",
    material="At a ticket counter you join the back of the line. The person at the front "
    "goes next. Enqueue adds at the back and dequeue removes from the front.",
    concept_question="Which item leaves first? Type newest or oldest.",
    application_question="Enqueue A, B, C in order. Dequeue once. Which letter is next? Type one letter.",
    key_ideas=["Oldest first", "Enter at the back and leave at the front"],
)
PRACTICE = Course(
    goal=Goal(topic="Stacks and queues", aim="Trace two ways to order work"),
    mode="practice",
    roadmap=Roadmap(
        brief="Compare undo history with a waiting line. The offline checker uses simple "
        "rules. In your explanation, mention the order, a physical example and where things move.",
        lessons=[STACK, QUEUE],
    ),
)


def assess(lesson: Lesson, answers: Answers) -> Review:
    stack = lesson.title == STACK.title
    expected, opposite, letter = (
        ("newest", "oldest", "a") if stack else ("oldest", "newest", "b")
    )
    concept = answers.concept.lower().strip(" .!") == expected
    trace = answers.application.lower().strip(" .!") == letter
    words = set(re.findall(r"[a-z]+", answers.explanation.lower()))
    example = words & (
        {"plate", "plates", "books", "book", "pile", "tray", "trays", "undo"}
        if stack
        else {"line", "people", "tickets", "ticket", "customers", "bus"}
    )
    mechanism = "top" in words if stack else {"front", "back"} <= words
    phrase = r"\blast\b.+\bfirst\b" if stack else r"\bfirst\b.+\bfirst\b"
    order = expected in words or bool(re.search(phrase, answers.explanation.lower()))
    errors = []
    if answers.concept.lower().strip(" .!") == opposite or re.search(
        rf"\b{opposite}\b[^.!?]{{0,24}}\bfirst\b", answers.explanation.lower()
    ):
        errors.append("The removal order looks reversed. Trace where the next item leaves.")
    gaps = []
    if not concept:
        gaps.append(f"Identify whether the {expected} item leaves first.")
    if not trace:
        gaps.append("Draw A, B and C. Cross out one item for each removal, then read the next.")
    if not order:
        gaps.append(f"Describe the order using the word '{expected}'.")
    if not mechanism:
        gaps.append(
            "Explain what happens at the top." if stack else "Describe the front and back."
        )
    if not example:
        gaps.append(
            "Use plates or books as an example."
            if stack
            else "Use a ticket line as an example."
        )
    # Partial evidence is worth credit, but all three cues are needed for a pass.
    cues = sum((order, mechanism, bool(example)))
    return Review(
        concept=10 if concept else 0,
        application=10 if trace else 0,
        explanation=10 if cues == 3 else 3 * cues,
        gaps=gaps,
        misconceptions=errors,
        feedback="Try acting out each move, then explain it again."
        if gaps or errors
        else "Your trace and explanation match the expected pattern.",
        simpler_lesson="Put a red book down, then a blue book on top. Lift the blue one first."
        if stack
        else "Mira arrives before Jo. Jo joins the back. Mira is at the front and goes first.",
    )
