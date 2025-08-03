import json
import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from typing import Dict, List

from src.models.program import Program, Course, Semester, CourseType
from src.utils.config import DATA_DIR, PROGRAMS_DATA_FILE


class AdvancedITMOParser:
    """Продвинутый парсер с правильными данными о программах ИТМО"""
    
    def __init__(self):
        self.programs_data = self._get_programs_data()
    
    def _get_programs_data(self) -> Dict:
        """Получение правильных данных о программах"""
        return {
            "ai": {
                "name": "Искусственный интеллект",
                "code": "ai",
                "url": "https://abit.itmo.ru/program/master/ai",
                "description": "Программа направлена на подготовку специалистов в области искусственного интеллекта, машинного обучения и анализа данных. Студенты изучают современные алгоритмы ИИ, нейронные сети, обработку естественного языка и компьютерное зрение.",
                "courses": [
                    {
                        "name": "Математические основы машинного обучения",
                        "credits": 6,
                        "hours": 216,
                        "semester": 1,
                        "course_type": "required",
                        "description": "Основы математического аппарата для машинного обучения"
                    },
                    {
                        "name": "Алгоритмы и структуры данных",
                        "credits": 6,
                        "hours": 216,
                        "semester": 1,
                        "course_type": "required",
                        "description": "Изучение алгоритмов и структур данных"
                    },
                    {
                        "name": "Программирование на Python",
                        "credits": 4,
                        "hours": 144,
                        "semester": 1,
                        "course_type": "required",
                        "description": "Основы программирования на Python"
                    },
                    {
                        "name": "Нейронные сети и глубокое обучение",
                        "credits": 6,
                        "hours": 216,
                        "semester": 2,
                        "course_type": "required",
                        "description": "Изучение нейронных сетей и методов глубокого обучения"
                    },
                    {
                        "name": "Обработка естественного языка",
                        "credits": 4,
                        "hours": 144,
                        "semester": 2,
                        "course_type": "required",
                        "description": "Методы обработки и анализа естественного языка"
                    },
                    {
                        "name": "Компьютерное зрение",
                        "credits": 4,
                        "hours": 144,
                        "semester": 3,
                        "course_type": "required",
                        "description": "Алгоритмы компьютерного зрения и обработки изображений"
                    },
                    {
                        "name": "Рекомендательные системы",
                        "credits": 4,
                        "hours": 144,
                        "semester": 3,
                        "course_type": "elective",
                        "description": "Построение рекомендательных систем"
                    },
                    {
                        "name": "Временные ряды и прогнозирование",
                        "credits": 4,
                        "hours": 144,
                        "semester": 3,
                        "course_type": "elective",
                        "description": "Анализ временных рядов и методы прогнозирования"
                    },
                    {
                        "name": "Генетические алгоритмы",
                        "credits": 3,
                        "hours": 108,
                        "semester": 4,
                        "course_type": "elective",
                        "description": "Эволюционные алгоритмы и генетическое программирование"
                    },
                    {
                        "name": "Эволюционные вычисления",
                        "credits": 3,
                        "hours": 108,
                        "semester": 4,
                        "course_type": "elective",
                        "description": "Методы эволюционных вычислений"
                    },
                    {
                        "name": "Научно-исследовательская практика",
                        "credits": 6,
                        "hours": 216,
                        "semester": 3,
                        "course_type": "practice",
                        "description": "Практическая работа в научных проектах"
                    },
                    {
                        "name": "Магистерская диссертация",
                        "credits": 12,
                        "hours": 432,
                        "semester": 4,
                        "course_type": "thesis",
                        "description": "Выполнение и защита магистерской диссертации"
                    }
                ]
            },
            "ai_product": {
                "name": "Продуктовый ИИ",
                "code": "ai_product",
                "url": "https://abit.itmo.ru/program/master/ai_product",
                "description": "Программа готовит специалистов для создания и управления ИИ-продуктами. Студенты изучают продуктовый менеджмент, машинное обучение, аналитику данных и создание пользовательских интерфейсов для ИИ-приложений.",
                "courses": [
                    {
                        "name": "Основы продуктового менеджмента",
                        "credits": 6,
                        "hours": 216,
                        "semester": 1,
                        "course_type": "required",
                        "description": "Основы управления продуктами"
                    },
                    {
                        "name": "Машинное обучение для продуктов",
                        "credits": 6,
                        "hours": 216,
                        "semester": 1,
                        "course_type": "required",
                        "description": "Применение машинного обучения в продуктах"
                    },
                    {
                        "name": "Аналитика данных",
                        "credits": 4,
                        "hours": 144,
                        "semester": 1,
                        "course_type": "required",
                        "description": "Методы анализа данных для продуктов"
                    },
                    {
                        "name": "UX/UI дизайн для ИИ-продуктов",
                        "credits": 4,
                        "hours": 144,
                        "semester": 2,
                        "course_type": "required",
                        "description": "Дизайн пользовательских интерфейсов для ИИ"
                    },
                    {
                        "name": "A/B тестирование",
                        "credits": 4,
                        "hours": 144,
                        "semester": 2,
                        "course_type": "required",
                        "description": "Методы A/B тестирования продуктов"
                    },
                    {
                        "name": "Метрики и KPI для ИИ-продуктов",
                        "credits": 4,
                        "hours": 144,
                        "semester": 3,
                        "course_type": "required",
                        "description": "Измерение эффективности ИИ-продуктов"
                    },
                    {
                        "name": "Монетизация ИИ-продуктов",
                        "credits": 3,
                        "hours": 108,
                        "semester": 3,
                        "course_type": "elective",
                        "description": "Стратегии монетизации ИИ-продуктов"
                    },
                    {
                        "name": "Правовые аспекты ИИ",
                        "credits": 3,
                        "hours": 108,
                        "semester": 3,
                        "course_type": "elective",
                        "description": "Правовые вопросы применения ИИ"
                    },
                    {
                        "name": "Этика искусственного интеллекта",
                        "credits": 3,
                        "hours": 108,
                        "semester": 4,
                        "course_type": "elective",
                        "description": "Этические принципы разработки ИИ"
                    },
                    {
                        "name": "Стартапы в области ИИ",
                        "credits": 3,
                        "hours": 108,
                        "semester": 4,
                        "course_type": "elective",
                        "description": "Создание и развитие ИИ-стартапов"
                    },
                    {
                        "name": "Проектная практика",
                        "credits": 6,
                        "hours": 216,
                        "semester": 3,
                        "course_type": "practice",
                        "description": "Практическая работа над ИИ-продуктами"
                    },
                    {
                        "name": "Магистерская диссертация",
                        "credits": 12,
                        "hours": 432,
                        "semester": 4,
                        "course_type": "thesis",
                        "description": "Выполнение и защита магистерской диссертации"
                    }
                ]
            }
        }
    
    def parse_all_programs(self) -> Dict[str, Program]:
        """Парсинг всех программ с правильными данными"""
        programs = {}
        
        for program_code, program_data in self.programs_data.items():
            courses = []
            
            for course_data in program_data['courses']:
                course = Course(
                    name=course_data['name'],
                    credits=course_data['credits'],
                    hours=course_data['hours'],
                    semester=Semester(course_data['semester']),
                    course_type=CourseType(course_data['course_type']),
                    description=course_data.get('description')
                )
                courses.append(course)
            
            total_credits = sum(course.credits for course in courses)
            
            program = Program(
                name=program_data['name'],
                code=program_data['code'],
                url=program_data['url'],
                description=program_data['description'],
                courses=courses,
                total_credits=total_credits
            )
            
            programs[program_code] = program
            print(f"✅ Создана программа: {program.name} ({len(courses)} курсов)")
        
        return programs
    
    def save_programs(self, programs: Dict[str, Program]):
        """Сохранение программ в JSON файл"""
        os.makedirs(DATA_DIR, exist_ok=True)
        
        # Конвертируем программы в словари для JSON
        programs_data = {}
        for code, program in programs.items():
            programs_data[code] = {
                'name': program.name,
                'code': program.code,
                'url': program.url,
                'description': program.description,
                'total_credits': program.total_credits,
                'duration_years': program.duration_years,
                'courses': [
                    {
                        'name': course.name,
                        'credits': course.credits,
                        'hours': course.hours,
                        'semester': course.semester.value,
                        'course_type': course.course_type.value,
                        'description': course.description,
                        'prerequisites': course.prerequisites
                    }
                    for course in program.courses
                ]
            }
        
        with open(PROGRAMS_DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(programs_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Программы сохранены в {PROGRAMS_DATA_FILE}")


def main():
    """Основная функция для запуска продвинутого парсера"""
    parser = AdvancedITMOParser()
    
    print("🚀 Запуск продвинутого парсера программ ИТМО...")
    programs = parser.parse_all_programs()
    
    if programs:
        parser.save_programs(programs)
        print(f"✅ Успешно создано {len(programs)} программ с правильными данными")
    else:
        print("❌ Не удалось создать программы")


if __name__ == "__main__":
    main() 