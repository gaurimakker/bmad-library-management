"""
Simulation executor.

Returns realistic placeholder output for each agent step so the full
pipeline can be exercised — file I/O, sequencing, and isolation — before
a real execution engine is connected.

To swap in real execution, replace this module's `execute` function with
one that calls `claude -p` (or any other LLM backend) and return its
stdout.  workflow_runner.py imports only `execute`; nothing else changes.
"""

from pathlib import Path


# ---------------------------------------------------------------------------
# Placeholder outputs — one per agent, realistic enough to serve as valid
# input for the next step in the pipeline.
# ---------------------------------------------------------------------------

_BA_OUTPUT = """\
# Functional Specification - Library Management System

## Project Overview

The Library Management System allows librarians to manage books and users
to borrow and return books.

---

## Features

### 1. Add Book

Description:
The librarian can add a new book to the system.

Inputs:
- Book Title
- Author
- ISBN

Expected Result:
Book is added to inventory.

---

### 2. View Books

Description:
Users can view all books in the inventory.

Expected Result:
List of all books with their current status is displayed.

---

### 3. Borrow Book

Description:
A user can borrow an available book.

Expected Result:
Book status changes to Borrowed.

---

### 4. Return Book

Description:
A user can return a borrowed book.

Expected Result:
Book status changes to Available.

---

### 5. Remove Book

Description:
The librarian can remove a book from the inventory.

Expected Result:
Book is deleted from the system.
"""

_ARCHITECT_OUTPUT = """\
# Technical Design - Library Management System

## Architecture Overview

Python-based in-memory application. No external services required.

---

## Technology Stack

- Backend: Python 3
- Storage: In-memory (list)
- Testing: Pytest

---

## Core Entities

### Book

Attributes:
- book_id (int)
- title (str)
- author (str)
- isbn (str)
- status (str): "Available" | "Borrowed"

---

## System Functions

### add_book(book) -> None
Add a Book instance to the inventory.

### view_books() -> None
Print all books with id, title, author, status.

### borrow_book(book_id) -> str
Set status to Borrowed if Available. Return result string.

### return_book(book_id) -> str
Set status to Available if Borrowed. Return result string.

### remove_book(book_id) -> str
Delete book from inventory. Return result string.
"""

_DEVELOPER_OUTPUT = """\
class Book:
    def __init__(self, book_id, title, author, isbn):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.isbn = isbn
        self.status = "Available"


class Library:
    def __init__(self):
        self.books = []

    def add_book(self, book):
        self.books.append(book)

    def view_books(self):
        for book in self.books:
            print(
                f"{book.book_id} | {book.title} | "
                f"{book.author} | {book.status}"
            )

    def borrow_book(self, book_id):
        for book in self.books:
            if book.book_id == book_id:
                if book.status == "Available":
                    book.status = "Borrowed"
                    return "Book borrowed successfully"
                return "Book already borrowed"
        return "Book not found"

    def return_book(self, book_id):
        for book in self.books:
            if book.book_id == book_id:
                if book.status == "Borrowed":
                    book.status = "Available"
                    return "Book returned successfully"
                return "Book was not borrowed"
        return "Book not found"

    def remove_book(self, book_id):
        for book in self.books:
            if book.book_id == book_id:
                self.books.remove(book)
                return "Book removed successfully"
        return "Book not found"


if __name__ == "__main__":
    library = Library()
    book1 = Book(1, "Harry Potter", "J.K. Rowling", "123456")
    library.add_book(book1)
    library.view_books()
    print(library.borrow_book(1))
    library.view_books()
"""

_QA_OUTPUT = """\
from src.library import Book, Library


def test_add_book():
    library = Library()
    book = Book(1, "Harry Potter", "J.K. Rowling", "123456")
    library.add_book(book)
    assert len(library.books) == 1


def test_borrow_book():
    library = Library()
    book = Book(1, "Harry Potter", "J.K. Rowling", "123456")
    library.add_book(book)
    result = library.borrow_book(1)
    assert result == "Book borrowed successfully"
    assert book.status == "Borrowed"


def test_return_book():
    library = Library()
    book = Book(1, "Harry Potter", "J.K. Rowling", "123456")
    library.add_book(book)
    library.borrow_book(1)
    result = library.return_book(1)
    assert result == "Book returned successfully"
    assert book.status == "Available"


def test_remove_book():
    library = Library()
    book = Book(1, "Harry Potter", "J.K. Rowling", "123456")
    library.add_book(book)
    result = library.remove_book(1)
    assert result == "Book removed successfully"
    assert len(library.books) == 0


def test_borrow_unavailable_book():
    library = Library()
    book = Book(1, "Harry Potter", "J.K. Rowling", "123456")
    library.add_book(book)
    library.borrow_book(1)
    result = library.borrow_book(1)
    assert result == "Book already borrowed"


def test_return_non_borrowed_book():
    library = Library()
    book = Book(1, "Harry Potter", "J.K. Rowling", "123456")
    library.add_book(book)
    result = library.return_book(1)
    assert result == "Book was not borrowed"
"""

# ---------------------------------------------------------------------------
# Map from output filename to placeholder content.
# workflow_runner.py passes the output_file path; we key on its name.
# ---------------------------------------------------------------------------

_OUTPUTS = {
    "functional-spec.md": _BA_OUTPUT,
    "technical-design.md": _ARCHITECT_OUTPUT,
    "library.py": _DEVELOPER_OUTPUT,
    "test_library.py": _QA_OUTPUT,
}


def execute(system_prompt: str, user_message: str, output_file: Path) -> str:
    """
    Simulation executor.

    Ignores system_prompt and user_message — returns a static placeholder
    matched to the output file being written.

    Args:
        system_prompt: The agent role definition (unused in simulation).
        user_message:  The upstream artifact passed to this agent (unused).
        output_file:   Path where the result will be written; used to select
                       the correct placeholder.

    Returns:
        Placeholder string appropriate for this pipeline step.
    """
    key = output_file.name
    if key not in _OUTPUTS:
        raise ValueError(f"No simulation output defined for: {key}")
    return _OUTPUTS[key]
