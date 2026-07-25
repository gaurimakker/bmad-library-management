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


if __name__ == "__main__":
    library = Library()

    book1 = Book(
        1,
        "Harry Potter",
        "J.K. Rowling",
        "123456"
    )

    library.add_book(book1)

    library.view_books()

    print(library.borrow_book(1))

    library.view_books()