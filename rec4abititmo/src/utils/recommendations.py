from typing import List, Dict, Optional
from dataclasses import dataclass
import re

from rec4abititmo.src.models.program import Program, Course, CourseType, Semester


@dataclass
class UserBackground:
    """Бэкграунд пользователя"""
    education_level: str = ""  # бакалавр, специалист, магистр
    field_of_study: str = ""   # компьютерные науки, математика, физика и т.д.
    programming_languages: List[str] = None
    interests: List[str] = None
    experience_years: int = 0
    career_goals: str = ""     # исследование, разработка, менеджмент и т.д.
    
    def __post_init__(self):
        if self.programming_languages is None:
            self.programming_languages = []
        if self.interests is None:
            self.interests = []


class CourseRecommender:
    """Система рекомендаций курсов"""
    
    def __init__(self):
        # Ключевые слова для разных направлений
        self.field_keywords = {
            'computer_science': ['программирование', 'алгоритм', 'структура данных', 'база данных', 'сеть'],
            'mathematics': ['математика', 'статистика', 'анализ', 'линейная алгебра', 'математический'],
            'physics': ['физика', 'механика', 'электродинамика', 'квантовая'],
            'engineering': ['инженерия', 'проектирование', 'технология', 'система'],
            'business': ['бизнес', 'менеджмент', 'экономика', 'маркетинг', 'управление']
        }
        
        # Ключевые слова для карьерных целей
        self.career_keywords = {
            'research': ['исследование', 'наука', 'академия', 'публикация', 'теория'],
            'development': ['разработка', 'программирование', 'код', 'продукт', 'технология'],
            'management': ['менеджмент', 'управление', 'лидерство', 'проект', 'команда'],
            'data_science': ['данные', 'аналитика', 'машинное обучение', 'статистика', 'визуализация'],
            'ai_research': ['искусственный интеллект', 'нейронная сеть', 'машинное обучение', 'алгоритм']
        }
        
        # Ключевые слова для языков программирования
        self.language_keywords = {
            'python': ['python', 'питон'],
            'java': ['java', 'джава'],
            'cpp': ['c++', 'cpp', 'си++'],
            'javascript': ['javascript', 'js', 'node'],
            'r': ['r', 'статистика'],
            'matlab': ['matlab', 'матричная лаборатория']
        }
    
    def analyze_user_background(self, background: UserBackground) -> Dict[str, float]:
        """Анализ бэкграунда пользователя"""
        scores = {
            'technical': 0.0,
            'research': 0.0,
            'practical': 0.0,
            'mathematical': 0.0,
            'business': 0.0
        }
        
        # Анализ образования
        if 'компьютер' in background.field_of_study.lower():
            scores['technical'] += 0.3
            scores['practical'] += 0.2
        elif 'математик' in background.field_of_study.lower():
            scores['mathematical'] += 0.4
            scores['research'] += 0.2
        elif 'физик' in background.field_of_study.lower():
            scores['mathematical'] += 0.3
            scores['research'] += 0.3
        elif 'экономик' in background.field_of_study.lower() or 'бизнес' in background.field_of_study.lower():
            scores['business'] += 0.4
        
        # Анализ языков программирования
        for lang in background.programming_languages:
            lang_lower = lang.lower()
            if any(keyword in lang_lower for keyword in ['python', 'r', 'matlab']):
                scores['research'] += 0.1
                scores['mathematical'] += 0.1
            if any(keyword in lang_lower for keyword in ['java', 'cpp', 'c#']):
                scores['technical'] += 0.1
                scores['practical'] += 0.1
            if any(keyword in lang_lower for keyword in ['javascript', 'html', 'css']):
                scores['practical'] += 0.1
        
        # Анализ интересов
        for interest in background.interests:
            interest_lower = interest.lower()
            if any(keyword in interest_lower for keyword in ['исследование', 'наука', 'теория']):
                scores['research'] += 0.2
            if any(keyword in interest_lower for keyword in ['разработка', 'программирование', 'код']):
                scores['technical'] += 0.2
                scores['practical'] += 0.1
            if any(keyword in interest_lower for keyword in ['бизнес', 'стартап', 'предпринимательство']):
                scores['business'] += 0.2
            if any(keyword in interest_lower for keyword in ['математика', 'статистика', 'анализ']):
                scores['mathematical'] += 0.2
        
        # Анализ карьерных целей
        goals_lower = background.career_goals.lower()
        if any(keyword in goals_lower for keyword in ['исследование', 'наука', 'академия']):
            scores['research'] += 0.3
        if any(keyword in goals_lower for keyword in ['разработка', 'программирование', 'продукт']):
            scores['technical'] += 0.3
            scores['practical'] += 0.2
        if any(keyword in goals_lower for keyword in ['менеджмент', 'управление', 'лидерство']):
            scores['business'] += 0.3
        
        # Нормализация scores
        total = sum(scores.values())
        if total > 0:
            scores = {k: v / total for k, v in scores.items()}
        
        return scores
    
    def recommend_courses(self, program: Program, background: UserBackground) -> Dict[str, List[Course]]:
        """Рекомендация курсов на основе бэкграунда"""
        scores = self.analyze_user_background(background)
        
        recommendations = {
            'high_priority': [],
            'medium_priority': [],
            'low_priority': []
        }
        
        elective_courses = program.courses
        
        for course in elective_courses:
            course_score = self._calculate_course_score(course, scores)
            
            if course_score >= 0.7:
                recommendations['high_priority'].append(course)
            elif course_score >= 0.4:
                recommendations['medium_priority'].append(course)
            else:
                recommendations['low_priority'].append(course)
        
        # Сортируем по релевантности
        for priority in recommendations:
            recommendations[priority].sort(
                key=lambda c: self._calculate_course_score(c, scores),
                reverse=True
            )
        
        return recommendations
    
    def _calculate_course_score(self, course: Course, background_scores: Dict[str, float]) -> float:
        """Вычисление релевантности курса для пользователя"""
        course_name_lower = course.name.lower()
        score = 0.0
        
        # Технические курсы
        if any(keyword in course_name_lower for keyword in ['программирование', 'разработка', 'алгоритм', 'система']):
            score += background_scores['technical'] * 0.8
            score += background_scores['practical'] * 0.6
        
        # Исследовательские курсы
        if any(keyword in course_name_lower for keyword in ['исследование', 'наука', 'теория', 'анализ']):
            score += background_scores['research'] * 0.8
            score += background_scores['mathematical'] * 0.4
        
        # Математические курсы
        if any(keyword in course_name_lower for keyword in ['математика', 'статистика', 'анализ', 'модель']):
            score += background_scores['mathematical'] * 0.8
            score += background_scores['research'] * 0.4
        
        # Бизнес курсы
        if any(keyword in course_name_lower for keyword in ['бизнес', 'менеджмент', 'управление', 'проект']):
            score += background_scores['business'] * 0.8
        
        # Практические курсы
        if any(keyword in course_name_lower for keyword in ['практика', 'проект', 'лабораторная', 'семинар']):
            score += background_scores['practical'] * 0.6
            score += background_scores['technical'] * 0.4
        
        return min(score, 1.0)
    
    def recommend_program(self, programs: Dict[str, Program], background: UserBackground) -> str:
        """Рекомендация программы на основе бэкграунда"""
        program_scores = {}
        
        for code, program in programs.items():
            score = 0.0
            
            # Анализируем курсы программы
            courses_list = program.courses
            for course in courses_list:
                course_score = self._calculate_course_score(course, self.analyze_user_background(background))
                score += course_score
            
            # Нормализуем по количеству курсов
            if courses_list:
                score /= len(courses_list)
            
            program_scores[code] = score
        
        # Возвращаем программу с наивысшим score
        if program_scores:
            return max(program_scores, key=program_scores.get)
        
        return list(programs.keys())[0] if programs else ""
    
    def generate_study_plan(self, program: Program, background: UserBackground) -> Dict:
        """Генерация учебного плана"""
        recommendations = self.recommend_courses(program, background)
        
        # Создаем план по семестрам
        study_plan = {
            'semester_1': [],
            'semester_2': [],
            'semester_3': [],
            'semester_4': []
        }
        
        # Распределяем обязательные курсы
        required_courses = program.get_required_courses()
        for course in required_courses:
            semester_key = f'semester_{course.semester.value}'
            if semester_key in study_plan:
                study_plan[semester_key].append({
                    'course': course,
                    'type': 'required',
                    'priority': 'high'
                })
        
        # Распределяем выборные курсы по приоритету
        elective_credits_per_semester = 15  # Примерное количество кредитов на выборные курсы
        
        for priority, courses in recommendations.items():
            if priority == 'high_priority':
                for course in courses[:3]:  # Берем топ-3 курса
                    # Распределяем по семестрам равномерно
                    for semester_num in range(1, 5):
                        semester_key = f'semester_{semester_num}'
                        if len([c for c in study_plan[semester_key] if c['type'] == 'elective']) < 2:
                            study_plan[semester_key].append({
                                'course': course,
                                'type': 'elective',
                                'priority': priority
                            })
                            break
        
        return study_plan 