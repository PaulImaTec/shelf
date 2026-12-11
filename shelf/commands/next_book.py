"""shelf next"""

from __future__ import annotations

import argparse

from shelf.models import Book
from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("next", help="suggest what to read next")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    print(recommendation(store.load()))
    return 0


def recommendation(books: list[Book]) -> str:
    current = next((book for book in books if book.status == "reading"), None)
    if current is not None:
        return f"Continue reading {current.title}."

    # Shelf timestamps are UTC ISO 8601 strings with second precision.
    # min keeps the first match on ties, so start at the bottom of the list.
    waiting = min(
        (book for book in reversed(books) if book.status == "to-read"),
        key=lambda book: book.added_at,
        default=None,
    )
    if waiting is None:
        return "No books are waiting to be read."
    return f"Next up is {waiting.title}."
