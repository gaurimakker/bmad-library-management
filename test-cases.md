# Test Cases - Library Management System

## Test Case 1 - Add Book

Test ID:
TC-001

Objective:
Verify that a new book can be added successfully.

Input:

* Title: Harry Potter
* Author: J.K. Rowling
* ISBN: 123456

Expected Result:
Book is added to inventory.

Status:
Pass / Fail

---

## Test Case 2 - View Books

Test ID:
TC-002

Objective:
Verify that all books are displayed.

Input:
Request book list.

Expected Result:
Inventory list is returned.

Status:
Pass / Fail

---

## Test Case 3 - Borrow Book

Test ID:
TC-003

Objective:
Verify that an available book can be borrowed.

Input:
Book ID = 1

Expected Result:
Book status changes to Borrowed.

Status:
Pass / Fail

---

## Test Case 4 - Return Book

Test ID:
TC-004

Objective:
Verify that a borrowed book can be returned.

Input:
Book ID = 1

Expected Result:
Book status changes to Available.

Status:
Pass / Fail

---

## Test Case 5 - Remove Book

Test ID:
TC-005

Objective:
Verify that a book can be removed from inventory.

Input:
Book ID = 1

Expected Result:
Book is removed successfully.

Status:
Pass / Fail

---

## Test Case 6 - Borrow Unavailable Book

Test ID:
TC-006

Objective:
Verify that unavailable books cannot be borrowed.

Input:
Borrow already borrowed book.

Expected Result:
System returns an error message.

Status:
Pass / Fail

---

## Test Case 7 - Return Non-Borrowed Book

Test ID:
TC-007

Objective:
Verify that invalid return operations are prevented.

Input:
Return a book that is already available.

Expected Result:
System returns an error message.

Status:
Pass / Fail
