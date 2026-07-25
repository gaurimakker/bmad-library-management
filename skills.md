# Skills - Library Management System

## Existing Skills

### Python Development

Purpose:
Develop application logic and business functionality using Python.

Used By:

* Developer Agent

---

### Database Management

Purpose:
Store, retrieve, update, and delete data from the database.

Used By:

* Developer Agent

---

### Unit Testing

Purpose:
Validate functionality through automated tests.

Used By:

* QA Agent
* Developer Agent

---

### Debugging

Purpose:
Identify and resolve defects in the system.

Used By:

* Debug Agent

---

### Documentation

Purpose:
Create and maintain project documentation.

Used By:

* Business Analyst Agent
* Architect Agent

---

## Custom Skills

### Book Availability Check

Purpose:
Verify whether a book is available for borrowing.

Input:

* Book ID

Output:

* Available
* Borrowed

Used By:

* Developer Agent

---

### Loan Validation

Purpose:
Ensure borrowing rules are satisfied before issuing a book.

Input:

* User ID
* Book ID

Output:

* Valid
* Invalid

Used By:

* Developer Agent

---

### Inventory Lookup

Purpose:
Search the library inventory.

Input:

* Book Title
* Author

Output:

* Matching Books

Used By:

* Developer Agent

---

### Borrowing Status Update

Purpose:
Update book status when books are borrowed or returned.

Input:

* Book ID

Output:

* Updated Status

Used By:

* Developer Agent
