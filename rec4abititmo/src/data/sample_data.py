import json
import os
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))

from rec4abititmo.src.models.program import Program, Course, Semester, CourseType
from rec4abititmo.src.utils.config import DATA_DIR, PROGRAMS_DATA_FILE


def create_sample_data():
    """Создание правильных тестовых данных о программах"""

    # Программа AI
    ai_courses = [
        Course(
            "Математические основы машинного обучения",
            6,
            216,
            Semester.FIRST,
        ),
        Course(
            "Алгоритмы и структуры данных",
            6,
            216,
            Semester.FIRST,
        ),
        Course(
            "Программирование на Python",
            4,
            144,
            Semester.FIRST,
        ),
        Course(
            "Нейронные сети и глубокое обучение",
            6,
            216,
            Semester.SECOND,
        ),
        Course(
            "Обработка естественного языка",
            4,
            144,
            Semester.SECOND,
        ),
        Course(
            "Компьютерное зрение",
            4,
            144,
            Semester.THIRD,
        ),
        Course(
            "Рекомендательные системы",
            4,
            144,
            Semester.THIRD,
        ),
        Course(
            "Временные ряды и прогнозирование",
            4,
            144,
            Semester.THIRD,
        ),
        Course(
            "Генетические алгоритмы",
            3,
            108,
            Semester.FOURTH,
        ),
        Course(
            "Эволюционные вычисления",
            3,
            108,
            Semester.FOURTH,
        ),
        Course(
            "Магистерская диссертация",
            12,
            432,
            Semester.FOURTH,
        ),
        Course(
            "Научно-исследовательская практика",
            6,
            216,
            Semester.THIRD,
        ),
    ]

    ai_program = Program(
        name="Искусственный интеллект",
        code="ai",
        url="https://abit.itmo.ru/program/master/ai",
        description="Программа направлена на подготовку специалистов в области искусственного интеллекта, машинного обучения и анализа данных. Студенты изучают современные алгоритмы ИИ, нейронные сети, обработку естественного языка и компьютерное зрение.",
        courses=ai_courses,
        total_credits=sum(course.credits for course in ai_courses),
    )

    # Программа AI Product
    ai_product_courses = [
        Course(
            "Основы продуктового менеджмента",
            6,
            216,
            Semester.FIRST,
        ),
        Course(
            "Машинное обучение для продуктов",
            6,
            216,
            Semester.FIRST,
        ),
        Course("Аналитика данных", 4, 144, Semester.FIRST,),
        Course(
            "UX/UI дизайн для ИИ-продуктов",
            4,
            144,
            Semester.SECOND,
        ),
        Course("A/B тестирование", 4, 144, Semester.SECOND, ),
        Course(
            "Метрики и KPI для ИИ-продуктов",
            4,
            144,
            Semester.THIRD,
        ),
        Course("Монетизация ИИ-продуктов", 3, 108, Semester.THIRD,),
        Course("Правовые аспекты ИИ", 3, 108, Semester.THIRD,),
        Course(
            "Этика искусственного интеллекта",
            3,
            108,
            Semester.FOURTH,
        ),
        Course("Стартапы в области ИИ", 3, 108, Semester.FOURTH, ),
        Course("Магистерская диссертация", 12, 432, Semester.FOURTH,),
        Course("Проектная практика", 6, 216, Semester.THIRD,),
    ]

    ai_product_program = Program(
        name="Продуктовый ИИ",
        code="ai_product",
        url="https://abit.itmo.ru/program/master/ai_product",
        description="Программа готовит специалистов для создания и управления ИИ-продуктами. Студенты изучают продуктовый менеджмент, машинное обучение, аналитику данных и создание пользовательских интерфейсов для ИИ-приложений.",
        courses=ai_product_courses,
        total_credits=sum(course.credits for course in ai_product_courses),
    )

    # Сохраняем данные
    programs_data = {
        "ai": {
            "name": ai_program.name,
            "code": ai_program.code,
            "url": ai_program.url,
            "description": ai_program.description,
            "total_credits": ai_program.total_credits,
            "duration_years": ai_program.duration_years,
            "courses": [
                {
                    "name": course.name,
                    "credits": course.credits,
                    "hours": course.hours,
                    "semester": course.semester.value,
                }
                for course in ai_program.courses
            ],
        },
        "ai_product": {
            "name": ai_product_program.name,
            "code": ai_product_program.code,
            "url": ai_product_program.url,
            "description": ai_product_program.description,
            "total_credits": ai_product_program.total_credits,
            "duration_years": ai_product_program.duration_years,
            "courses": [
                {
                    "name": course.name,
                    "credits": course.credits,
                    "hours": course.hours,
                    "semester": course.semester.value,
                }
                for course in ai_product_program.courses
            ],
        },
    }

    # Создаем директорию если не существует
    os.makedirs(DATA_DIR, exist_ok=True)

    # Сохраняем в JSON
    with open(PROGRAMS_DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(programs_data, f, ensure_ascii=False, indent=2)

    print(f"✅ Правильные тестовые данные созданы в {PROGRAMS_DATA_FILE}")
    print(f"📚 Создано {len(ai_courses)} курсов для AI")
    print(f"📚 Создано {len(ai_product_courses)} курсов для AI Product")


if __name__ == "__main__":
    create_sample_data()
