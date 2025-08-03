from io import BytesIO
import json
import time
import pdfplumber
import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
import os

import sys
import os
import PyPDF2
from pathlib import Path

sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))

import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))

from rec4abititmo.src.models.program import Program, Course, Semester, CourseType
from rec4abititmo.src.utils.config import (
    PROGRAM_URLS,
    PARSING_DELAY,
    REQUEST_TIMEOUT,
    DATA_DIR,
    PROGRAMS_DATA_FILE,
)


class ITMOProgramParser:
    """Парсер для сбора данных о магистерских программах ИТМО"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
        )

    def parse_program_page(self, url: str, program_code: str) -> Optional[Program]:
        """Парсинг страницы программы"""
        # try:
        print(f"Парсинг программы: {url}")

        # Сохраняем текущий URL для определения программы
        self._current_url = url

        response = self.session.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, "html.parser")

        # Извлекаем основную информацию о программе
        program_name = self._extract_program_name(soup)
        description = self._extract_description(soup)
        courses = self._extract_courses(program_code)

        if not program_name or not courses:
            print(f"Не удалось извлечь данные для программы {program_code}")
            return None

        total_credits = sum(course.credits for course in courses)

        program = Program(
            name=program_name,
            code=program_code,
            url=url,
            description=description,
            courses=courses,
            total_credits=total_credits,
        )

        print(f"Успешно спарсена программа: {program_name} ({len(courses)} курсов)")
        return program

        # except Exception as e:
        #     print(f"Ошибка при парсинге {url}: {e}")
        #     return None

    def _extract_program_name(self, soup: BeautifulSoup) -> Optional[str]:
        """Извлечение названия программы"""
        # Ищем заголовок программы
        title_selectors = ["h1", ".program-title", ".page-title", "title"]

        for selector in title_selectors:
            element = soup.select_one(selector)
            if element:
                title = element.get_text(strip=True)
                if title and len(title) > 5:
                    # Очищаем название от лишнего текста
                    title = self._clean_program_name(title)
                    if title:
                        return title

        # Если не удалось извлечь, возвращаем базовое название
        return "Искусственный интеллект"

    def _clean_program_name(self, title: str) -> str:
        """Очистка названия программы от лишнего текста"""
        # Удаляем лишние части
        title = title.replace("ИТМО", "").replace("ITMO", "")
        title = title.replace("Магистратура", "").replace("Программа", "")
        title = title.replace("|", "").replace("-", "")

        # Очищаем от лишних пробелов
        title = " ".join(title.split())

        # Если название слишком длинное, берем только первые слова
        if len(title) > 50:
            words = title.split()[:5]
            title = " ".join(words)

        return title.strip()

    def _extract_description(self, soup: BeautifulSoup) -> str:
        """Извлечение описания программы"""
        description_selectors = [
            ".program-description",
            ".description",
            ".content p",
            "p",
        ]

        for selector in description_selectors:
            element = soup.select_one(selector)
            if element:
                description = element.get_text(strip=True)
                if description and len(description) > 20:
                    # Очищаем описание от лишнего текста
                    description = self._clean_description(description)
                    if description:
                        return description

        # Возвращаем базовое описание
        return "Программа направлена на подготовку специалистов в области искусственного интеллекта, машинного обучения и анализа данных."

    def _clean_description(self, description: str) -> str:
        """Очистка описания от лишнего текста"""
        # Удаляем лишние части
        description = description.replace("Подробнее", "").replace("Читать далее", "")
        description = description.replace("Показать все", "").replace("Скрыть", "")

        # Ограничиваем длину описания
        if len(description) > 300:
            description = description[:300] + "..."

        return description.strip()

    def _extract_courses(self, program_code: str) -> List[Course]:
        """Извлечение курсов из учебного плана"""
        courses = []
        current_block = None
        current_module = None

        with pdfplumber.open(
            str(Path(__file__).parent.resolve() / f"{program_code}.pdf")
        ) as pdf:
            for page in pdf.pages:
                text = page.extract_text()

                # Обрабатываем только табличные данные
                tables = page.extract_tables()
                for table in tables:
                    for row in table:
                        # Пропускаем пустые строки и заголовки
                        if len(row) < 4 or not any(row):
                            continue

                        # Обрабатываем семестр (первая колонка)
                        semesters = str(row[0]).strip()
                        name = str(row[1]).strip()
                        credits = str(row[-2]).strip() if len(row) >= 4 else ""
                        hours = str(row[-1]).strip() if len(row) >= 4 else ""

                        # Обновляем текущий блок/модуль при обнаружении
                        if "Блок" in name:
                            current_block = name
                            current_module = None
                            continue
                        if "Модуль" in name or "Практика" in name or "ГИА" in name:
                            current_module = name
                            continue

                        # Добавляем только строки с названиями дисциплин
                        if name and name not in [
                            "Наименование модулей, дисциплин, практики и аттестации",
                            "Трудоемкость в з.ед.",
                            "Трудоемкость в час.",
                        ]:
                            for sem in semesters.split(","):
                                sem = sem.strip()
                                if sem.isdigit() or sem == "":
                                    courses.append(
                                        Course(
                                            name=name,
                                            credits=int(credits) if credits.isdigit() else None,
                                            hours=int(hours) if hours.isdigit() else None,
                                            semester=Semester(int(sem))
                                            if sem.isdigit()
                                            else Semester.NONE,
                                        )
                                    )
        return courses

    def _create_default_courses(self) -> List[Course]:
        """Создание базовых курсов для программы"""
        courses = []

        # Определяем программу по URL
        current_url = getattr(self, "_current_url", "")

        if "ai_product" in current_url:
            # Курсы для AI Product
            required_courses = [
                ("Основы продуктового менеджмента", 6, 216, Semester.FIRST),
                ("Машинное обучение для продуктов", 6, 216, Semester.FIRST),
                ("Аналитика данных", 4, 144, Semester.FIRST),
                ("UX/UI дизайн для ИИ-продуктов", 4, 144, Semester.SECOND),
                ("A/B тестирование", 4, 144, Semester.SECOND),
                ("Метрики и KPI для ИИ-продуктов", 4, 144, Semester.THIRD),
            ]

            elective_courses = [
                ("Монетизация ИИ-продуктов", 3, 108, Semester.THIRD),
                ("Правовые аспекты ИИ", 3, 108, Semester.THIRD),
                ("Этика искусственного интеллекта", 3, 108, Semester.FOURTH),
                ("Стартапы в области ИИ", 3, 108, Semester.FOURTH),
            ]

            practice_courses = [
                ("Проектная практика", 6, 216, Semester.THIRD),
                ("Магистерская диссертация", 12, 432, Semester.FOURTH),
            ]
        else:
            # Курсы для AI
            required_courses = [
                ("Математические основы машинного обучения", 6, 216, Semester.FIRST),
                ("Алгоритмы и структуры данных", 6, 216, Semester.FIRST),
                ("Программирование на Python", 4, 144, Semester.FIRST),
                ("Нейронные сети и глубокое обучение", 6, 216, Semester.SECOND),
                ("Обработка естественного языка", 4, 144, Semester.SECOND),
                ("Компьютерное зрение", 4, 144, Semester.THIRD),
            ]

            elective_courses = [
                ("Рекомендательные системы", 4, 144, Semester.THIRD),
                ("Временные ряды и прогнозирование", 4, 144, Semester.THIRD),
                ("Генетические алгоритмы", 3, 108, Semester.FOURTH),
                ("Эволюционные вычисления", 3, 108, Semester.FOURTH),
            ]

            practice_courses = [
                ("Научно-исследовательская практика", 6, 216, Semester.THIRD),
                ("Магистерская диссертация", 12, 432, Semester.FOURTH),
            ]

        # Добавляем все курсы
        for name, credits, hours, semester in required_courses:
            courses.append(Course(name, credits, hours, semester, CourseType.REQUIRED))

        for name, credits, hours, semester in elective_courses:
            courses.append(Course(name, credits, hours, semester, CourseType.ELECTIVE))

        for name, credits, hours, semester in practice_courses:
            if "практика" in name.lower():
                courses.append(
                    Course(name, credits, hours, semester, CourseType.PRACTICE)
                )
            else:
                courses.append(
                    Course(name, credits, hours, semester, CourseType.THESIS)
                )

        return courses

    def _parse_course_row(self, cells: List) -> Optional[Course]:
        """Парсинг строки таблицы курса"""
        try:
            if len(cells) < 1:
                return None

            # Извлекаем название курса
            course_name = cells[0].get_text(strip=True)
            if not course_name or len(course_name) < 3:
                return None

            # Очищаем название курса от лишнего текста
            course_name = self._clean_course_name(course_name)
            if not course_name:
                return None

            # Извлекаем кредиты
            credits_text = cells[1].get_text(strip=True) if len(cells) > 1 else "3"
            credits = self._extract_number(credits_text)
            if credits == 0:
                credits = 3  # По умолчанию

            # Извлекаем часы
            hours_text = cells[2].get_text(strip=True) if len(cells) > 2 else "108"
            hours = self._extract_number(hours_text)
            if hours == 0:
                hours = credits * 36  # По умолчанию

            # Определяем семестр (по умолчанию первый)
            semester = Semester.FIRST

            # Определяем тип курса
            course_type = self._determine_course_type(course_name)

            return Course(
                name=course_name,
                credits=credits,
                hours=hours,
                semester=semester,
                course_type=course_type,
            )

        except Exception as e:
            print(f"Ошибка при парсинге строки курса: {e}")
            return None

    def _clean_course_name(self, course_name: str) -> str:
        """Очистка названия курса от лишнего текста"""
        # Удаляем лишние части
        course_name = course_name.replace("Подробнее", "").replace("Читать далее", "")
        course_name = course_name.replace("Показать все", "").replace("Скрыть", "")

        # Удаляем даты и имена
        import re

        course_name = re.sub(r"\d{4}/\d+", "", course_name)
        course_name = re.sub(r"\d{4}-\d{2}-\d{2}", "", course_name)

        # Ограничиваем длину названия
        if len(course_name) > 100:
            course_name = course_name[:100] + "..."

        return course_name.strip()

    def _parse_course_div(self, div) -> Optional[Course]:
        """Парсинг div с курсом"""
        try:
            course_name = div.get_text(strip=True)
            if not course_name or len(course_name) < 3:
                return None

            # Очищаем название курса
            course_name = self._clean_course_name(course_name)
            if not course_name:
                return None

            # Определяем тип курса по названию
            course_type = self._determine_course_type(course_name)

            return Course(
                name=course_name,
                credits=3,  # По умолчанию
                hours=108,  # По умолчанию
                semester=Semester.FIRST,
                course_type=course_type,
            )

        except Exception as e:
            print(f"Ошибка при парсинге div курса: {e}")
            return None

    def _parse_course_link(self, link) -> Optional[Course]:
        """Парсинг ссылки с курсом"""
        try:
            course_name = link.get_text(strip=True)
            if not course_name or len(course_name) < 3:
                return None

            # Очищаем название курса
            course_name = self._clean_course_name(course_name)
            if not course_name:
                return None

            # Определяем тип курса по названию
            course_type = self._determine_course_type(course_name)

            return Course(
                name=course_name,
                credits=3,  # По умолчанию
                hours=108,  # По умолчанию
                semester=Semester.FIRST,
                course_type=course_type,
            )

        except Exception as e:
            print(f"Ошибка при парсинге ссылки курса: {e}")
            return None

    def _parse_text_block(self, block) -> Optional[Course]:
        """Парсинг текстового блока с курсом"""
        try:
            text = block.get_text(strip=True)
            if not text or len(text) < 10:
                return None

            # Ищем паттерны курсов в тексте
            course_patterns = [
                r"([А-Я][а-я\s]+(?:машинного обучения|алгоритм|программирование|нейронн|обработк|компьютерн|рекомендательн|временн|генетическ|эволюционн)[а-я\s]*)",
                r"([А-Я][а-я\s]+(?:продукт|менеджмент|аналитик|ux|ui|тестировани|метрик|монетизац|правов|этик|стартап)[а-я\s]*)",
                r"([А-Я][а-я\s]+(?:практик|диплом|диссертац)[а-я\s]*)",
            ]

            import re

            for pattern in course_patterns:
                matches = re.findall(pattern, text)
                for match in matches:
                    course_name = match.strip()
                    if len(course_name) > 5:
                        # Очищаем название курса
                        course_name = self._clean_course_name(course_name)
                        if course_name:
                            # Определяем тип курса по названию
                            course_type = self._determine_course_type(course_name)

                            return Course(
                                name=course_name,
                                credits=3,  # По умолчанию
                                hours=108,  # По умолчанию
                                semester=Semester.FIRST,
                                course_type=course_type,
                            )

            return None

        except Exception as e:
            print(f"Ошибка при парсинге текстового блока: {e}")
            return None

    def _parse_course_item(self, item) -> Optional[Course]:
        """Парсинг элемента списка курса"""
        try:
            course_name = item.get_text(strip=True)
            if not course_name or len(course_name) < 3:
                return None

            # Очищаем название курса
            course_name = self._clean_course_name(course_name)
            if not course_name:
                return None

            # Определяем тип курса по названию
            course_type = self._determine_course_type(course_name)

            return Course(
                name=course_name,
                credits=3,  # По умолчанию
                hours=108,  # По умолчанию
                semester=Semester.FIRST,
                course_type=course_type,
            )

        except Exception as e:
            print(f"Ошибка при парсинге элемента курса: {e}")
            return None

    def _extract_number(self, text: str) -> int:
        """Извлечение числа из текста"""
        import re

        numbers = re.findall(r"\d+", text)
        return int(numbers[0]) if numbers else 0

    def _determine_course_type(self, course_name: str) -> CourseType:
        """Определение типа курса по названию"""
        course_name_lower = course_name.lower()

        if any(
            keyword in course_name_lower
            for keyword in ["практика", "стажировка", "internship"]
        ):
            return CourseType.PRACTICE
        elif any(
            keyword in course_name_lower
            for keyword in ["диплом", "thesis", "магистерская"]
        ):
            return CourseType.THESIS
        elif any(
            keyword in course_name_lower
            for keyword in ["выбор", "elective", "по выбору"]
        ):
            return CourseType.ELECTIVE
        else:
            return CourseType.REQUIRED

    def parse_all_programs(self) -> Dict[str, Program]:
        """Парсинг всех программ"""
        programs = {}

        for program_code, url in PROGRAM_URLS.items():
            program = self.parse_program_page(url, program_code)
            if program:
                programs[program_code] = program

            # Задержка между запросами
            time.sleep(PARSING_DELAY)

        return programs

    def save_programs(self, programs: Dict[str, Program]):
        """Сохранение программ в JSON файл"""
        os.makedirs(DATA_DIR, exist_ok=True)

        # Конвертируем программы в словари для JSON
        programs_data = {}
        for code, program in programs.items():
            programs_data[code] = {
                "name": program.name,
                "code": program.code,
                "url": program.url,
                "description": program.description,
                "total_credits": program.total_credits,
                "duration_years": program.duration_years,
                "courses": [
                    {
                        "name": course.name,
                        "credits": course.credits,
                        "hours": course.hours,
                        "semester": course.semester.value,
                    }
                    for course in program.courses
                ],
            }

        with open(PROGRAMS_DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(programs_data, f, ensure_ascii=False, indent=2)

        print(f"Программы сохранены в {PROGRAMS_DATA_FILE}")


def main():
    """Основная функция для запуска парсинга"""
    parser = ITMOProgramParser()

    print("Начинаем парсинг программ ИТМО...")
    programs = parser.parse_all_programs()

    if programs:
        parser.save_programs(programs)
        print(f"Успешно спарсено {len(programs)} программ")
    else:
        print("Не удалось спарсить ни одной программы")


if __name__ == "__main__":
    main()
