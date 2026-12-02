# result_analyzer.py
# Student Mark Calculator and Result Analyzer (2026CSAE100)

import sys
import marks

# Make the ✔ ✘ ➜ █ symbols print correctly on Windows (Code Runner uses cp1252)
sys.stdout.reconfigure(encoding="utf-8")

GRADE_BOUNDARIES = ((90, "A+"), (80, "A"), (70, "B+"), (60, "B"), (50, "C"), (40, "D"), (0, "F"))
percent_formula = lambda total, num_subjects: (total / (num_subjects * 100)) * 100

THICK_LINE = "═" * 62
THIN_LINE = "─" * 62
MAX_NAME_LENGTH = 25
ARROW, TICK, CROSS = "➜", "✔", "✘"


# --- Part 1: Loading, saving and searching the data ---

def find_student(students, name):
    for student in students:
        if student.lower() == name.lower():
            return student
    return None


def load_data():
    subjects = marks.subjects
    students = {}

    for row in marks.student_marks:
        if len(row) != len(subjects) + 1:
            print(f"{CROSS} Skipping incomplete row: {row}")
            continue

        name = " ".join(str(row[0]).split())
        if name == "" or find_student(students, name) is not None:
            print(f"{CROSS} Skipping row with empty or duplicate name: {row}")
            continue

        subject_marks = {}
        for i in range(len(subjects)):
            mark = row[i + 1]
            if type(mark) != int or mark < 0 or mark > 100:
                print(f"{CROSS} Invalid mark {mark} for {name} - skipping row.")
                break
            subject_marks[subjects[i]] = mark

        if len(subject_marks) == len(subjects):
            students[name] = subject_marks

    return subjects, students


def save_data(subjects, students):
    with open(marks.__file__, "w", encoding="utf-8") as file:
        file.write("# marks.py\n# Updated automatically by result_analyzer.py\n\n")
        file.write("subjects = " + str(list(subjects)) + "\n\n")
        file.write("student_marks = [\n")
        for name in students:
            row = [name]
            for subject in subjects:
                row.append(students[name][subject])
            file.write("    " + str(row) + ",\n")
        file.write("]\n")


# --- Part 2: Taking input from the user ---

def get_name(students):
    while True:
        text = " ".join(input(f"\n{ARROW} Enter student name (or 'back' for menu): ").split())
        if text.lower() == "back":
            return ""
        if find_student(students, text) is None:
            print(f"{CROSS} I could not find that student. (Option 4 shows all names.)")
        else:
            return find_student(students, text)


def ask_mark(subject):
    while True:
        text = input(f"  {ARROW} {subject} marks (0-100, or 'back' to cancel): ").strip()
        if text.lower() == "back":
            return -1
        if not text.isdecimal() or len(text) > 3 or int(text) > 100:
            print(f"  {CROSS} Please type a whole number from 0 to 100.")
        else:
            return int(text)


def ask_new_name(students):
    while True:
        name = " ".join(input(f"\n{ARROW} Enter the new student's full name (or 'back'): ").split())
        if name.lower() == "back":
            return ""
        if name == "" or len(name) > MAX_NAME_LENGTH:
            print(f"{CROSS} Name must be 1 to {MAX_NAME_LENGTH} characters long.")
        elif find_student(students, name) is not None:
            print(f"{CROSS} {name} is already in the class! Use option 2 to change their marks.")
        else:
            return name.title()


# --- Part 3: Calculations ---

def calculate_percentage(marks_dict):
    total = sum(marks_dict.values())
    return total, round(percent_formula(total, len(marks_dict)), 2)


def find_grade(percentage):
    for minimum, grade in GRADE_BOUNDARIES:
        if percentage >= minimum:
            return grade


def find_highest_lowest(marks_dict):
    highest = max(marks_dict.items(), key=lambda item: item[1])
    lowest = min(marks_dict.items(), key=lambda item: item[1])
    return highest, lowest


def class_statistics(students, subjects):
    stats = {}
    for subject in subjects:
        all_marks = [students[name][subject] for name in students]
        stats[subject] = (max(all_marks), round(sum(all_marks) / len(all_marks), 2))
    return stats


# --- Part 4: Showing things on the screen ---

def show_menu():
    print("\n" + THICK_LINE)
    print("STUDENT MARK CALCULATOR & RESULT ANALYZER".center(62))
    print(THICK_LINE)
    print("  1  View a student's result")
    print("  2  Edit marks of a student")
    print("  3  Add a new student")
    print("  4  See the whole class list")
    print("  5  Delete a student")
    print("  6  Exit")
    print(THIN_LINE)


def make_bar(mark):
    return "█" * (mark // 10) + "░" * (10 - mark // 10)


def show_result(name, subjects, students):
    marks_dict = students[name]
    stats = class_statistics(students, subjects)
    total, percentage = calculate_percentage(marks_dict)
    highest, lowest = find_highest_lowest(marks_dict)

    print(f"\n{THICK_LINE}\n  RESULT CARD {ARROW} {name}\n{THICK_LINE}")
    print(f"  {'Subject':<15}{'Marks':<7}{'Class High':<12}{'Class Avg':<11}{'Graph':<12}Remark")
    print(THIN_LINE)
    for subject in subjects:
        score = marks_dict[subject]
        class_avg = stats[subject][1]
        if score > class_avg:
            remark = "Above class avg"
        elif score < class_avg:
            remark = "Below class avg"
        else:
            remark = "Equal to class avg"
        print(f"  {subject:<15}{score:<7}{stats[subject][0]:<12}{class_avg:<11}{make_bar(score):<12}{remark}")
    print(THIN_LINE)
    print(f"  {ARROW} Total Marks  : {total} / {len(subjects) * 100}")
    print(f"  {ARROW} Percentage   : {percentage} %")
    print(f"  {ARROW} Grade        : {find_grade(percentage)}")
    print(f"  {ARROW} Highest Mark : {highest[1]} in {highest[0]}")
    print(f"  {ARROW} Lowest Mark  : {lowest[1]} in {lowest[0]}")
    print(THICK_LINE)


def show_class_list(subjects, students):
    if len(students) == 0:
        print("\nThere are no students yet. Please add one using option 3.")
        return

    print(f"\n{THICK_LINE}\n  CLASS LIST ({len(students)} students)\n{THICK_LINE}")
    print(f"  {'No.':<5}{'Name':<28}{'Total':<10}{'Percent':<10}Grade")
    print(THIN_LINE)
    number = 1
    for name in students:
        total, percentage = calculate_percentage(students[name])
        total_text = f"{total}/{len(subjects) * 100}"
        print(f"  {number:<5}{name:<28}{total_text:<10}{percentage:<10}{find_grade(percentage)}")
        number = number + 1
    print(THICK_LINE)


# --- Part 5: The menu options ---

def view_student(subjects, students):
    if len(students) == 0:
        print("\nThere are no students yet. Please add one using option 3.")
        return

    while True:
        name = get_name(students)
        if name == "":
            break
        show_result(name, subjects, students)


def edit_student(subjects, students):
    if len(students) == 0:
        print("\nThere are no students yet. Please add one using option 3.")
        return

    name = get_name(students)
    if name == "":
        return

    for i in range(len(subjects)):
        print(f"  {i + 1}. {subjects[i]:<15}{students[name][subjects[i]]}")
    choice = input(f"\n{ARROW} Which subject to change? (1-{len(subjects)}): ").strip()
    if not choice.isdecimal() or int(choice) < 1 or int(choice) > len(subjects):
        print(f"{CROSS} Invalid choice. Nothing was changed.")
        return

    subject = subjects[int(choice) - 1]
    new_mark = ask_mark("New " + subject)
    if new_mark == -1:
        print("No problem, nothing was changed.")
        return

    students[name][subject] = new_mark
    save_data(subjects, students)
    print(f"{TICK} {subject} updated to {new_mark} and saved.")
    show_result(name, subjects, students)


def add_student(subjects, students):
    name = ask_new_name(students)
    if name == "":
        print("Okay, no student was added.")
        return

    print(f"\n{ARROW} Now enter the marks of {name}")
    new_marks = {}
    for subject in subjects:
        mark = ask_mark(subject)
        if mark == -1:
            print("Okay, cancelled. No student was added.")
            return
        new_marks[subject] = mark

    students[name] = new_marks
    save_data(subjects, students)
    print(f"\n{TICK} {name} was added and saved successfully!")
    show_result(name, subjects, students)


def delete_student(subjects, students):
    if len(students) == 0:
        print("\nThere are no students to delete.")
        return

    show_class_list(subjects, students)
    name = get_name(students)
    if name == "":
        print("Okay, nobody was deleted.")
        return

    answer = input(f"\n{ARROW} Delete {name}? This cannot be undone (y/n): ").strip().lower()
    if answer == "y" or answer == "yes":
        del students[name]
        save_data(subjects, students)
        print(f"{TICK} {name} was deleted and the file was saved.")
    else:
        print("Okay, nobody was deleted.")


# --- Part 6: main() ---

def main():
    subjects, students = load_data()
    if len(subjects) == 0:
        print(f"{CROSS} marks.py has no subjects. Exiting program.")
        return

    print(f"{TICK} Loaded {len(students)} student records successfully.")

    while True:
        show_menu()
        choice = input(f"{ARROW} Choose an option (1-6): ").strip()

        if choice == "1":
            view_student(subjects, students)
        elif choice == "2":
            edit_student(subjects, students)
        elif choice == "3":
            add_student(subjects, students)
        elif choice == "4":
            show_class_list(subjects, students)
        elif choice == "5":
            delete_student(subjects, students)
        elif choice == "6":
            print("\nThank you for using the program. Goodbye!")
            break
        else:
            print(f"\n{CROSS} Invalid option. Please type a number from 1 to 6.")


main()
