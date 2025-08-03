from dataclasses import dataclass
from typing import List, Optional
from enum import Enum


class Semester(Enum):
    FIRST = 1
    SECOND = 2
    THIRD = 3
    FOURTH = 4
    NONE = 5


class CourseType(Enum):
    REQUIRED = "required"
    ELECTIVE = "elective"
    PRACTICE = "practice"
    THESIS = "thesis"


@dataclass
class Course:
    name: str
    credits: int
    hours: int
    semester: Semester | None


@dataclass
class Program:
    name: str
    code: str
    url: str
    description: str
    courses: List[Course]
    total_credits: int
    duration_years: float = 2.0

    def get_courses_by_semester(self, semester: Semester) -> List[Course]:
        """Получить дисциплины по семестру"""
        return [course for course in self.courses if course.semester == semester]
