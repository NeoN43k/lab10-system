"""Реализация операций, объявленных в проектной модели."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from domain import Course, Department, Employee, Faculty, Lecturer, Participation
    from domain import Project, Researcher, University


def require_member(item, records, error: str) -> None:
    if not any(record is item for record in records):
        raise ValueError(error)


def employee_count(university: University) -> int:
    return len(university.employees)


def appoint_dean(university: University, faculty: Faculty, employee: Employee) -> None:
    require_member(faculty, university.faculties, "Факультет не найден.")
    require_member(employee, university.employees, "Сотрудник не найден.")
    faculty.dean = employee


def attach_researcher(university: University, researcher: Researcher, department: Department) -> None:
    from domain import Researcher

    require_member(researcher, university.employees, "Сотрудник не найден.")
    if not isinstance(researcher, Researcher):
        raise ValueError("К кафедре прикрепляется научный сотрудник.")
    departments = (item for faculty in university.faculties for item in faculty.departments)
    require_member(department, departments, "Кафедра не найдена.")
    if any(item is department for item in researcher.departments):
        raise ValueError("Сотрудник уже прикреплён к этой кафедре.")
    researcher.departments.append(department)


def record_participation(
    university: University, researcher: Researcher, project: Project, hours: int
) -> Participation:
    from domain import Participation, Researcher

    require_member(researcher, university.employees, "Сотрудник не найден.")
    if not isinstance(researcher, Researcher):
        raise ValueError("Участником проекта должен быть научный сотрудник.")
    require_member(project, university.projects, "Проект не найден.")
    if hours <= 0:
        raise ValueError("Укажите положительное количество часов.")
    if any(entry.researcher is researcher for entry in project.participations):
        raise ValueError("Участие этого сотрудника уже учтено.")
    participation = Participation(researcher, hours)
    project.participations.append(participation)
    return participation


def assign_course(university: University, lecturer: Lecturer, course: Course) -> None:
    from domain import Lecturer

    require_member(lecturer, university.employees, "Сотрудник не найден.")
    if not isinstance(lecturer, Lecturer):
        raise ValueError("Курс назначается преподавателю.")
    require_member(course, university.courses, "Курс не найден.")
    if any(item is course for item in lecturer.courses):
        raise ValueError("Курс уже назначен.")
    lecturer.courses.append(course)
