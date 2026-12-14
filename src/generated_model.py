"""Автоматически сгенерированный модуль доменных классов."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass
class University:
    faculties: list[Faculty]
    employees: list[Employee]
    projects: list[Project]
    courses: list[Course]

    def employee_count(self) -> int:
        raise NotImplementedError

    def appoint_dean(self, faculty: Faculty, employee: Employee) -> None:
        raise NotImplementedError

    def attach_researcher(self, researcher: Researcher, department: Department) -> None:
        raise NotImplementedError

    def record_participation(self, researcher: Researcher, project: Project, hours: int) -> Participation:
        raise NotImplementedError

    def assign_course(self, lecturer: Lecturer, course: Course) -> None:
        raise NotImplementedError


@dataclass
class Faculty:
    name: str
    departments: list[Department]
    dean: Employee


@dataclass
class Department:
    name: str
    address: str


@dataclass
class Employee:
    social_code: str
    name: str
    email: str


@dataclass
class AdministrativeEmployee(Employee):
    pass


@dataclass
class Researcher(Employee):
    field: str
    departments: list[Department]


@dataclass
class Lecturer(Researcher):
    courses: list[Course]


@dataclass
class Project:
    name: str
    start_date: date
    end_date: date
    participations: list[Participation]


@dataclass
class Participation:
    researcher: Researcher
    hours: int


@dataclass
class Course:
    id: str
    name: str
    weekly_hours: int
