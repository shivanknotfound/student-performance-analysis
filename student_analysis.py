"""Student Performance Analysis System (2026CSAE100)."""

import csv
import sys

SUBJECTS = ("Maths", "Physics", "Chemistry", "English", "Programming")
FIELDS = ["roll", "name"] + list(SUBJECTS)
PASS_MARK = 40
WEAK_SUBJECT_LIMIT = 70


def read_mark(text, subject):
    """Convert text to a mark between 0 and 100, or raise ValueError."""
    message = "invalid marks '%s' for %s (must be 0-100)." % (text, subject)
    try:
        mark = float(text)
    except (ValueError, TypeError):
        raise ValueError(message)
    if not 0 <= mark <= 100:
        raise ValueError(message)
    return mark


def load_data(filename):
    """Read the CSV file into a list of dictionaries."""
    students = []
    with open(filename, newline="") as file:
        for row in csv.DictReader(file):
            marks = {}
            for subject in SUBJECTS:
                marks[subject] = read_mark(row.get(subject), subject)
            students.append({"roll": row["roll"], "name": row["name"],
                             "marks": marks})
    return students


def save_data(filename, students):
    """Write all students back to the CSV file."""
    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        for student in students:
            row = {"roll": student["roll"], "name": student["name"]}
            for subject in SUBJECTS:
                row[subject] = "%g" % student["marks"][subject]
            writer.writerow(row)


def student_average(student):
    return sum(student["marks"].values()) / len(SUBJECTS)


def subject_average(students, subject):
    total = 0
    for student in students:
        total += student["marks"][subject]
    return total / len(students)


def assign_grade(average):
    if average >= 90:
        return "A+"
    elif average >= 80:
        return "A"
    elif average >= 70:
        return "B"
    elif average >= 60:
        return "C"
    elif average >= 50:
        return "D"
    elif average >= 40:
        return "E"
    return "F"


def has_passed(student):
    """A student passes only with at least 40 in every subject."""
    return min(student["marks"].values()) >= PASS_MARK


def rank_students(students):
    """Highest average first. Equal averages keep their file order."""
    return sorted(students, key=student_average, reverse=True)


def find_student(students, roll):
    for student in students:
        if student["roll"] == roll:
            return student
    return None


def print_student(student):
    print("\nRoll: %s   Name: %s" % (student["roll"], student["name"]))
    for subject in SUBJECTS:
        print("  %-12s %6.1f" % (subject, student["marks"][subject]))
    average = student_average(student)
    result = "Pass" if has_passed(student) else "Fail"
    print("  Average: %.2f   Grade: %s   Result: %s"
          % (average, assign_grade(average), result))


def show_report(students):
    for student in students:
        print_student(student)


def show_ranks(students):
    ranked = rank_students(students)
    print("\n%-5s %-5s %-18s %8s %6s"
          % ("Rank", "Roll", "Name", "Average", "Grade"))
    for position, student in enumerate(ranked, start=1):
        average = student_average(student)
        print("%-5d %-5s %-18s %8.2f %6s"
              % (position, student["roll"], student["name"], average,
                 assign_grade(average)))
    for label, student in (("Topper", ranked[0]), ("Lowest", ranked[-1])):
        print("%s: %s (%.2f%%)"
              % (label, student["name"], student_average(student)))


def show_summary(students):
    averages = [student_average(s) for s in students]
    passed = [s for s in students if has_passed(s)]
    grades = {}
    for average in averages:
        grade = assign_grade(average)
        grades[grade] = grades.get(grade, 0) + 1

    print("\n----- CLASS SUMMARY -----")
    print("Students       : %d" % len(students))
    print("Class average  : %.2f%%" % (sum(averages) / len(averages)))
    print("Pass percentage: %.1f%%" % (len(passed) * 100 / len(students)))

    print("\nGrade count:")
    for grade in ("A+", "A", "B", "C", "D", "E", "F"):
        print("  %-3s %d" % (grade, grades.get(grade, 0)))

    print("\nSubject averages:")
    subject_scores = {}
    for subject in SUBJECTS:
        subject_scores[subject] = subject_average(students, subject)
        print("  %-12s %.1f" % (subject, subject_scores[subject]))
    print("Best subject: %s" % max(subject_scores, key=subject_scores.get))

    weak = [s for s in SUBJECTS if subject_scores[s] < WEAK_SUBJECT_LIMIT]
    print("Weak subjects (average below 70): %s"
          % (", ".join(weak) or "None"))

    print("\nStudents with marks below 40:")
    found = False
    for student in students:
        low = [s for s in SUBJECTS if student["marks"][s] < PASS_MARK]
        if low:
            found = True
            print("  %s: %s" % (student["name"], ", ".join(low)))
    if not found:
        print("  None")


def search_student(students):
    roll = input("Enter roll number: ").strip()
    student = find_student(students, roll)
    if student is None:
        print("Error: no student with roll number %s" % roll)
    else:
        print_student(student)


def add_student(students, filename):
    roll = input("Enter roll number: ").strip()
    if not roll.isdecimal():
        print("Error: roll number must contain digits only.")
        return
    if find_student(students, roll) is not None:
        print("Error: roll number already exists.")
        return
    name = input("Enter name: ").strip()
    if name == "":
        print("Error: name cannot be empty.")
        return
    marks = {}
    for subject in SUBJECTS:
        text = input("Marks in %s: " % subject).strip()
        try:
            marks[subject] = read_mark(text, subject)
        except ValueError as error:
            print("Error: %s" % error)
            return
    students.append({"roll": roll, "name": name, "marks": marks})
    try:
        save_data(filename, students)
    except OSError:
        students.pop()
        print("Error: could not save the file. Close it and try again.")
        return
    print("Student added and saved.")


def make_chart(students):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("Error: matplotlib is not installed (pip install matplotlib).")
        return
    averages = [subject_average(students, s) for s in SUBJECTS]
    plt.figure(figsize=(8, 5))
    bars = plt.bar(SUBJECTS, averages, color="steelblue")
    plt.bar_label(bars, fmt="%.1f", label_type="center", color="white")
    plt.axhline(WEAK_SUBJECT_LIMIT, color="red", linestyle="--",
                label="Weak subject limit (70)")
    plt.ylim(0, 100)
    plt.title("Class Average by Subject")
    plt.ylabel("Average marks")
    plt.legend()
    plt.tight_layout()
    plt.savefig("subject_chart.png")
    print("Chart saved as subject_chart.png")
    plt.show()
    plt.close()


def main():
    filename = sys.argv[1] if len(sys.argv) > 1 else "students.csv"
    try:
        students = load_data(filename)
    except FileNotFoundError:
        print("Error: file %s not found." % filename)
        return
    except ValueError as error:
        print("Error: %s" % error)
        return
    except KeyError as error:
        print("Error: column %s is missing in %s." % (error, filename))
        return
    if not students:
        print("Error: no student records in %s." % filename)
        return

    while True:
        print("\n===== STUDENT PERFORMANCE ANALYSIS =====")
        print("1. Student report\n2. Rank list\n3. Class summary")
        print("4. Search student\n5. Add student\n6. Bar chart\n7. Exit")
        choice = input("Enter your choice (1-7): ").strip()
        if choice == "1":
            show_report(students)
        elif choice == "2":
            show_ranks(students)
        elif choice == "3":
            show_summary(students)
        elif choice == "4":
            search_student(students)
        elif choice == "5":
            add_student(students, filename)
        elif choice == "6":
            make_chart(students)
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1-7.")


if __name__ == "__main__":
    main()
