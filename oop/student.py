class Student:
    def __init__(self, name, marks):
        self.name = name
        self.marks = marks

    def __str__(self):
        return f"Student {self.name}, oceny: {self.marks}"

    def is_passed(self):
        total_marks = sum(self.marks)
        average_marks = total_marks / len(self.marks)
        return average_marks > 50
