"""Terminal entry point. Completed attempts are saved before the next prompt."""

import argparse
import logging
import os
import re
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from dotenv import load_dotenv
from pydantic import ValidationError

from . import practice, tutor
from .models import TEACH_BACK, Answers, Goal
from .providers import ProviderError
from .session import RepeatedLesson, Session
from .store import SessionError, Store


def parse(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Learn by explaining one checkpoint at a time."
    )
    parser.add_argument("--verbose", action="store_true", help="log saved attempts")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo", help="start offline practice with stacks and queues")
    start = commands.add_parser("start", help="build a course using Groq")
    start.add_argument("topic", help="specific topic, up to 180 characters")
    start.add_argument("--aim", default="Understand the basics and apply them to a new example")
    source = start.add_mutually_exclusive_group()
    source.add_argument("--report", type=Path, help="send a UTF-8 text report to Groq")
    source.add_argument(
        "--search", action="store_true", help="send the topic to Tavily for context"
    )
    commands.add_parser("list", help="list saved courses")
    for command, help_text in [
        ("resume", "continue learning"),
        ("summary", "show progress and areas for review"),
        ("history", "inspect answers and feedback"),
    ]:
        commands.add_parser(command, help=help_text).add_argument("id", type=int)
    return parser.parse_args(argv)


def show(message: str):
    # Strip terminal control characters from user, source and provider text.
    print(re.sub(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]", "", message))


def ask(question: str) -> str:
    show(question)
    while True:
        answer = input("> ").strip()
        if answer == "/quit":
            raise EOFError
        if 0 < len(answer) <= 3000:
            return answer
        print("Enter 1 to 3,000 characters or /quit.")


def study(session: Session):
    show(session.summary())
    if not session.current:
        return
    print(f"Type /quit at any prompt. Continue later with 'learn resume {session.id}'.")
    while lesson := session.current:
        show(f"\nCheckpoint {session.index + 1} | {lesson.title}\n{lesson.material}")
        if review := session.revision:
            show(f"Try this simpler explanation\n{review.simpler_lesson}")
            print("Try again in your own words.")
        concept = ask(lesson.concept_question)
        application = ask(lesson.application_question)
        while True:
            answers = Answers(
                concept=concept, application=application, explanation=ask(TEACH_BACK)
            )
            try:
                result = session.submit(answers)
                break
            except RepeatedLesson as exc:
                show(str(exc))
        verdict = "Passed" if result.passed else "Revise"
        show(
            f"{verdict} | {result.score}/100 | concept {result.concept}/10, "
            f"application {result.application}/10, teach-back {result.explanation}/10"
        )
        show(result.feedback)
        for gap in result.gaps:
            show(f"Practice: {gap}")
        for error in result.misconceptions:
            show(f"Misconception: {error}")
    show(session.summary())


def run(args: argparse.Namespace, store: Store):
    if args.command == "list":
        ids = store.ids()
        if not ids:
            print("No saved courses. Try 'learn demo'.")
        for course_id in ids:
            show(Session(store, course_id).status())
        return

    if args.command == "demo":
        course_id = store.create(practice.PRACTICE)
    elif args.command == "start":
        goal = Goal(topic=args.topic, aim=args.aim)
        print("Building a roadmap with Groq. Live answers will also be sent to Groq.")
        course_id = store.create(tutor.plan(goal, args.report, args.search))
    else:
        course_id = args.id

    session = Session(store, course_id)
    if args.command == "summary":
        show(session.summary())
    elif args.command == "history":
        show(session.status())
        for item in session.history:
            lesson = session.lessons[item.lesson_index]
            show(
                f"\n{item.created_at} | {lesson.title} | {item.review.score}/100 | "
                f"{'passed' if item.passed else 'revise'}"
            )
            show(f"{lesson.concept_question}\n{item.answers.concept}")
            show(f"{lesson.application_question}\n{item.answers.application}")
            show(f"Teach-back: {item.answers.explanation}\n{item.review.feedback}")
            for issue in item.review.gaps + item.review.misconceptions:
                show(f"Review: {issue}")
    else:
        study(session)


def main(argv: list[str] | None = None) -> int:
    args = parse(argv)
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING)
    try:
        load_dotenv(Path.cwd() / ".env", interpolate=False)
        default = Path.home() / ".learning-agent" / "progress.sqlite3"
        path = Path(os.getenv("LEARNING_DB") or default).expanduser()
        with closing(Store(path)) as store:
            run(args, store)
    except (EOFError, KeyboardInterrupt):
        print("\nStopped. Completed attempts are saved. Use 'learn list' to find your session.")
    except (ProviderError, SessionError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except ValidationError as exc:
        if exc.title == "Goal":
            print(
                "Enter a topic (1-180 characters) and aim (1-400 characters).", file=sys.stderr
            )
        else:
            print(
                "Invalid course data. Check your progress database or source.", file=sys.stderr
            )
        return 1
    except (OSError, sqlite3.Error, UnicodeError) as exc:
        print(
            f"Could not access local data ({type(exc).__name__}). Check the path, encoding and permissions.",
            file=sys.stderr,
        )
        return 1
    return 0
