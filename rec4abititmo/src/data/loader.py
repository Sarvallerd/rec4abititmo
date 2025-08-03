import json
import os
from typing import Dict, Optional

from rec4abititmo.src.models.program import Program, Course, Semester, CourseType
from rec4abititmo.src.utils.config import PROGRAMS_DATA_FILE


class ProgramsDataLoader:
    """Загрузчик данных о программах"""
    
    def __init__(self):
        self.programs: Dict[str, Program] = {}
        self._load_programs()
    
    def _load_programs(self):
        """Загрузка программ из JSON файла"""
        if not os.path.exists(PROGRAMS_DATA_FILE):
            print(f"Файл с данными не найден: {PROGRAMS_DATA_FILE}")
            print("Запустите парсинг данных: python src/parser/parse_programs.py")
            return
        
        try:
            with open(PROGRAMS_DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            for code, program_data in data.items():
                courses = []
                for course_data in program_data['courses']:
                    course = Course(
                        name=course_data['name'],
                        credits=course_data['credits'],
                        hours=course_data['hours'],
                        semester=Semester(course_data['semester']),
                    )
                    courses.append(course)
                
                program = Program(
                    name=program_data['name'],
                    code=program_data['code'],
                    url=program_data['url'],
                    description=program_data['description'],
                    courses=courses,
                    total_credits=program_data['total_credits'],
                    duration_years=program_data.get('duration_years', 2.0)
                )
                
                self.programs[code] = program
            
            print(f"Загружено {len(self.programs)} программ")
            
        except Exception as e:
            print(f"Ошибка при загрузке данных: {e}")
    
    def get_program(self, code: str) -> Optional[Program]:
        """Получить программу по коду"""
        return self.programs.get(code)
    
    def get_all_programs(self) -> Dict[str, Program]:
        """Получить все программы"""
        return self.programs
    
    def get_program_names(self) -> Dict[str, str]:
        """Получить названия всех программ"""
        return {code: program.name for code, program in self.programs.items()}
    
    def search_courses(self, query: str) -> Dict[str, list]:
        """Поиск курсов по запросу"""
        results = {}
        query_lower = query.lower()
        
        for code, program in self.programs.items():
            matching_courses = []
            for course in program.courses:
                if query_lower in course.name.lower():
                    matching_courses.append(course)
            
            if matching_courses:
                results[code] = matching_courses
        
        return results
    
    def get_elective_courses_by_program(self) -> Dict[str, list]:
        """Получить выборные курсы по программам"""
        results = {}
        for code, program in self.programs.items():
            elective_courses = program.get_elective_courses()
            if elective_courses:
                results[code] = elective_courses
        
        return results
    
    def get_required_courses_by_program(self) -> Dict[str, list]:
        """Получить обязательные курсы по программам"""
        results = {}
        for code, program in self.programs.items():
            required_courses = program.get_required_courses()
            if required_courses:
                results[code] = required_courses
        
        return results
    
    def compare_programs(self, program1_code: str, program2_code: str) -> Dict:
        """Сравнение двух программ"""
        program1 = self.get_program(program1_code)
        program2 = self.get_program(program2_code)
        
        if not program1 or not program2:
            return {}
        
        comparison = {
            'program1': {
                'name': program1.name,
                'total_credits': program1.total_credits,
                'total_courses': len(program1.courses),
            },
            'program2': {
                'name': program2.name,
                'total_credits': program2.total_credits,
                'total_courses': len(program2.courses),
            }
        }
        
        return comparison 