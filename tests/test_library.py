from src.library import Book, Library


def test_add_book():
    library = Library()

    book = Book(
        1,
        "Harry Potter",
        "J.K. Rowling",
        "123456"
    )

    library.add_book(book)

    assert len(library.books) == 1


def test_borrow_book():
    library = Library()

    book = Book(
        1,
        "Harry Potter",
        "J.K. Rowling",
        "123456"
    )

    library.add_book(book)

    result = library.borrow_book(1)

    assert result == "Book borrowed successfully"
    assert book.status == "Borrowed"


def test_return_book():
    library = Library()

    book = Book(
        1,
        "Harry Potter",
        "J.K. Rowling",
        "123456"
    )

    library.add_book(book)

    library.borrow_book(1)

    result = library.return_book(1)

    assert result == "Book returned successfully"
    assert book.status == "Available"