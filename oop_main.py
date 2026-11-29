"""Plik uruchomieniowy - importuje klasy z pakietu oop (importy absolutne).

Przykłady:
    python oop_main.py
    python oop_main.py --breweries --city Berlin
"""
import argparse

from oop.book import Book
from oop.brewery import get_breweries
from oop.employee import Employee
from oop.flat import Flat
from oop.house import House
from oop.library import Library
from oop.order import Order
from oop.student import Student


def show_students() -> None:
    student1 = Student("John", [60, 70, 80])
    student2 = Student("Alice", [40, 50, 60])
    print(student1, "- zdał:", student1.is_passed())
    print(student2, "- zdał:", student2.is_passed())


def show_order() -> None:
    library = Library("Kraków", "Rajska 1", "31-124",
                      "8:00-20:00", "123456789")
    employee = Employee("Anna", "Nowak", "2020-03-01", "1990-05-12",
                        "Kraków", "Długa 5", "31-147", "987654321")
    student = Student("Tomek", [90, 85, 70])
    books = [
        Book(library, "1997-06-26", "J.K.", "Rowling", 320),
        Book(library, "1954-07-29", "J.R.R.", "Tolkien", 423),
    ]
    print(Order(employee, student, books, "2026-10-20"))


def show_properties() -> None:
    print(House(150, 5, 950000, "Kraków, Lipowa 7", 600))
    print(Flat(52, 2, 610000, "Kraków, Karmelicka 15/4", 3))


def show_breweries(city: str | None) -> None:
    for brewery in get_breweries(city):
        print(brewery)
        print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--breweries", action="store_true",
                        help="pobierz też browary z API (wymaga internetu)")
    parser.add_argument("--city", help="browary tylko z tego miasta")
    args = parser.parse_args()

    show_students()
    print()
    show_order()
    print()
    show_properties()
    if args.breweries:
        print()
        show_breweries(args.city)
