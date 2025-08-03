#!/usr/bin/env python3
"""
Демонстрация работы чат-бота для абитуриентов магистратур ИТМО
"""

from rec4abititmo.src.data.sample_data import create_sample_data
from rec4abititmo.src.data.loader import ProgramsDataLoader
from rec4abititmo.src.utils.recommendations import CourseRecommender, UserBackground


def demo_parser():
    """Демонстрация парсера"""
    print("🔍 Демонстрация парсера данных...")
    print("=" * 50)
    
    # Создаем тестовые данные
    create_sample_data()
    
    # Загружаем данные
    loader = ProgramsDataLoader()
    programs = loader.get_all_programs()
    
    print(f"✅ Загружено {len(programs)} программ:")
    for code, program in programs.items():
        print(f"  • {program.name} ({len(program.courses)} курсов)")
    
    print()


def demo_recommendations():
    """Демонстрация системы рекомендаций"""
    print("🎯 Демонстрация системы рекомендаций...")
    print("=" * 50)
    
    loader = ProgramsDataLoader()
    recommender = CourseRecommender()
    programs = loader.get_all_programs()
    
    # Примеры бэкграундов
    backgrounds = [
        UserBackground(
            education_level="бакалавр",
            field_of_study="компьютерные науки",
            programming_languages=["Python", "Java", "JavaScript"],
            interests=["машинное обучение", "разработка", "алгоритмы"],
            career_goals="исследование"
        ),
        UserBackground(
            education_level="бакалавр",
            field_of_study="экономика",
            programming_languages=["Python", "R"],
            interests=["аналитика данных", "бизнес", "продукты"],
            career_goals="менеджмент"
        )
    ]
    
    for i, background in enumerate(backgrounds, 1):
        print(f"👤 Пример {i}: {background.field_of_study} студент")
        print(f"   Образование: {background.education_level}")
        print(f"   Языки: {', '.join(background.programming_languages)}")
        print(f"   Интересы: {', '.join(background.interests)}")
        print(f"   Цели: {background.career_goals}")
        
        # Анализируем бэкграунд
        scores = recommender.analyze_user_background(background)
        print(f"   Анализ профиля:")
        for category, score in scores.items():
            print(f"     • {category}: {score:.2f}")
        
        # Рекомендуем программу
        recommended_program_code = recommender.recommend_program(programs, background)
        recommended_program = programs[recommended_program_code]
        print(f"   🎯 Рекомендуемая программа: {recommended_program.name}")
        
        # Рекомендуем курсы
        course_recommendations = recommender.recommend_courses(recommended_program, background)
        print(f"   📚 Рекомендуемые курсы:")
        for priority, courses in course_recommendations.items():
            if courses:
                print(f"     {priority}:")
                for course in courses[:2]:  # Показываем топ-2
                    print(f"       • {course.name}")
        print()


def demo_comparison():
    """Демонстрация сравнения программ"""
    print("📊 Демонстрация сравнения программ...")
    print("=" * 50)
    
    loader = ProgramsDataLoader()
    comparison = loader.compare_programs("ai", "ai_product")
    
    if comparison:
        print("Сравнение программ AI vs AI Product:")
        print()
        
        for program_key, program_data in comparison.items():
            if program_key == "program1":
                program_name = "🤖 AI (Искусственный интеллект)"
            else:
                program_name = "🎯 AI Product (Продуктовый ИИ)"
            
            print(f"{program_name}")
            print(f"  📚 Всего курсов: {program_data['total_courses']}")
            print(f"  📈 Кредитов: {program_data['total_credits']}")
            print()
        
        print("💡 Ключевые различия:")
        print("  • AI - больше фокуса на исследованиях и алгоритмах")
        print("  • AI Product - больше фокуса на продуктах и применении ИИ")
    print()


def demo_search():
    """Демонстрация поиска курсов"""
    print("🔍 Демонстрация поиска курсов...")
    print("=" * 50)
    
    loader = ProgramsDataLoader()
    
    search_queries = ["машинное обучение", "продукт", "практика"]
    
    for query in search_queries:
        print(f"Поиск: '{query}'")
        results = loader.search_courses(query)
        
        if results:
            for program_code, courses in results.items():
                program_name = "AI" if program_code == "ai" else "AI Product"
                print(f"  📚 {program_name}:")
                for course in courses:
                    print(f"    • {course.name}")
        else:
            print("  ❌ Курсы не найдены")
        print()


def main():
    """Основная функция демонстрации"""
    print("🎓 Демонстрация чат-бота для абитуриентов магистратур ИТМО")
    print("=" * 60)
    print()
    # Демонстрация парсера
    demo_parser()
    
    # Демонстрация сравнения
    demo_comparison()
    
    # Демонстрация поиска
    demo_search()
    
    # Демонстрация рекомендаций
    demo_recommendations()
    
    print("✅ Демонстрация завершена успешно!")
    print()
    print("🚀 Для запуска Telegram-бота:")
    print("   1. Создайте файл .env с TELEGRAM_BOT_TOKEN")
    print("   2. Запустите: poetry run python rec4abititmo/src/bot/main.py")
    print()
    print("📝 Для парсинга реальных данных:")
    print("   poetry run python rec4abititmo/src/parser/parse_programs.py")
    
    return 0


if __name__ == "__main__":
    exit(main()) 