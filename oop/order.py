from .book import Book
from .employee import Employee
from .student import Student


class Order:
    def __init__(self, employee: Employee, student: Student,
                 books: list[Book], order_date):
        self.employee = employee
        self.student = student
        self.books = books
        self.order_date = order_date

    def __str__(self):
        text = (f"Zamówienie z dnia {self.order_date}\n"
                f"  {self.employee}\n  {self.student}\n  Książki:")
        for book in self.books:
            text += f"\n  - {book}"
        return text
