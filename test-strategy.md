# Test Strategy - Library Management System

## Objective

The purpose of testing is to ensure that all Library Management System features function correctly, reliably, and according to the requirements defined in the Functional Specification.

---

## Testing Approach

The system will be tested using the following methods:

### Functional Testing

Verify that each feature behaves as expected.

Features to validate:

* Add Book
* Remove Book
* Borrow Book
* Return Book
* View Books

---

### Unit Testing

Validate individual functions independently.

Functions to test:

* add_book()
* remove_book()
* borrow_book()
* return_book()
* view_books()

---

### Integration Testing

Verify that different components work together correctly.

Examples:

* Book + Loan interaction
* User + Loan interaction

---

### Negative Testing

Verify that invalid operations are handled correctly.

Examples:

* Borrow unavailable book
* Return non-borrowed book
* Remove non-existent book

---

## Success Criteria

The system will be considered successful when:

* All functional requirements are implemented.
* All unit tests pass.
* No critical defects remain.
* Core workflows operate correctly.

---

## Test Environment

Technology:

* Python
* SQLite
* Pytest

Environment:

* Local machine
