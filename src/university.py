"""Консольный интерфейс университетской информационной системы."""

from datetime import date

from domain import AdministrativeEmployee, Course, Department, Faculty, Lecturer
from domain import Project, Researcher, University


def demo_university() -> University:
    systems = Department("Информационные системы", "Учебная ул., 10")
    software = Department("Программная инженерия", "Учебная ул., 12")
    modelling = Department("Математическое моделирование", "Учебная ул., 14")
    dean = AdministrativeEmployee("A01", "Ирина Орлова", "orlova@example.org")
    second_dean = AdministrativeEmployee("A02", "Денис Волков", "volkov@example.org")
    researcher = Researcher("R01", "Алексей Миронов", "mironov@example.org",
                            "Моделирование", [modelling])
    databases = Course("C01", "Базы данных", 4)
    lecturer = Lecturer("L01", "Анна Соколова", "sokolova@example.org",
                        "Информационные системы", [systems], [databases])
    faculties = [
        Faculty("Компьютерные науки", [systems, software], dean),
        Faculty("Прикладная математика", [modelling], second_dean),
    ]
    project = Project("Цифровой архив", date(2026, 9, 1), date(2027, 5, 31), [])
    courses = [databases, Course("C02", "Проектирование ИС", 2)]
    return University(faculties, [dean, second_dean, researcher, lecturer], [project], courses)


def select(items, prompt: str):
    for number, item in enumerate(items, start=1):
        print(f"{number}. {item.name}")
    index = int(input(prompt))
    if not 1 <= index <= len(items):
        raise ValueError("Выберите номер из списка.")
    return items[index - 1]


def show_registry(university: University) -> None:
    print(f"Сотрудников: {university.employee_count()}")
    for faculty in university.faculties:
        print(f"{faculty.name} | декан: {faculty.dean.name}")
        for department in faculty.departments:
            print(f"  {department.name} | {department.address}")
    for employee in university.employees:
        print(f"{employee.social_code} | {employee.name} | {employee.email}")
        if isinstance(employee, Researcher):
            names = ", ".join(item.name for item in employee.departments)
            print(f"  Исследования: {employee.field}. Кафедры: {names}")
        if isinstance(employee, Lecturer):
            hours = sum(course.weekly_hours for course in employee.courses)
            courses = ", ".join(f"{course.id} {course.name}" for course in employee.courses)
            print(f"  Курсы: {courses}. Нагрузка: {hours} ч/нед.")
    for project in university.projects:
        print(f"{project.name} | {project.start_date} — {project.end_date}")
        for entry in project.participations:
            print(f"  {entry.researcher.name}: {entry.hours} ч")


def main() -> None:
    university = demo_university()
    researchers = [person for person in university.employees if isinstance(person, Researcher)]
    lecturers = [person for person in researchers if isinstance(person, Lecturer)]
    departments = [item for faculty in university.faculties for item in faculty.departments]
    print("Университетская информационная система")
    print("1 — Просмотреть сведения | 2 — Назначить декана | 3 — Прикрепить к кафедре")
    print("4 — Учесть участие в проекте | 5 — Назначить курс | 0 — Выход")
    while True:
        try:
            command = input("Команда: ").strip()
            if command == "0":
                return
            if command == "1":
                show_registry(university)
            elif command == "2":
                faculty = select(university.faculties, "Факультет: ")
                employee = select(university.employees, "Сотрудник: ")
                university.appoint_dean(faculty, employee)
                print(f"Декан факультета «{faculty.name}»: {employee.name}")
            elif command == "3":
                researcher = select(researchers, "Сотрудник: ")
                department = select(departments, "Кафедра: ")
                university.attach_researcher(researcher, department)
                print(f"Прикрепление сохранено: {researcher.name} — {department.name}")
            elif command == "4":
                researcher = select(researchers, "Сотрудник: ")
                project = select(university.projects, "Проект: ")
                hours = int(input("Часы: "))
                participation = university.record_participation(researcher, project, hours)
                print(f"Участие учтено: {participation.researcher.name}, {participation.hours} ч")
            elif command == "5":
                lecturer = select(lecturers, "Преподаватель: ")
                course = select(university.courses, "Курс: ")
                university.assign_course(lecturer, course)
                print(f"Курс назначен: {lecturer.name} — {course.name}")
            else:
                print("Выберите команду от 0 до 5.")
        except ValueError as error:
            print(f"Ошибка: {error}")
        except EOFError:
            return


if __name__ == "__main__":
    main()
