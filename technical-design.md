# Technical Design - Library Management System

## Architecture Overview

The Library Management System will be a Python-based application that allows librarians and users to manage books and borrowing operations.

---

## Technology Stack

Backend:
- Python

Database:
- SQLite

Testing:
- Pytest

---

## Core Entities

### Book

Attributes:
- Book ID
- Title
- Author
- ISBN
- Status

Status Values:
- Available
- Borrowed

---

### User

Attributes:
- User ID
- Name

---

### Loan

Attributes:
- Loan ID
- User ID
- Book ID
- Borrow Date
- Return Date

---

## System Functions

### add_book()

Purpose:
Add a new book to inventory.

---

### remove_book()

Purpose:
Remove a book from inventory.

---

### borrow_book()

Purpose:
Mark a book as borrowed.

---

### return_book()

Purpose:
Mark a book as returned.

---

### view_books()

Purpose:
Display all books.

---

## Database Design

Book Table

Fields:
- book_id
- title
- author
- isbn
- status

User Table

Fields:
- user_id
- name

Loan Table

Fields:
- loan_id
- user_id
- book_id
- borrow_date
- return_date