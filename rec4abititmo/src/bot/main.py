import logging
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ConversationHandler, filters, ContextTypes
)
import json
import os

from rec4abititmo.src.data.loader import ProgramsDataLoader
from rec4abititmo.src.utils.recommendations import CourseRecommender, UserBackground
from rec4abititmo.src.utils.config import TELEGRAM_BOT_TOKEN, MAX_MESSAGE_LENGTH

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Состояния диалога
CHOOSING_ACTION, COLLECTING_BACKGROUND, ANALYZING_PROGRAMS = range(3)

# Хранилище данных пользователей
user_data = {}


class ITMOAdmissionBot:
    """Чат-бот для абитуриентов магистратур ИТМО"""
    
    def __init__(self):
        self.data_loader = ProgramsDataLoader()
        self.recommender = CourseRecommender()
        self.programs = self.data_loader.get_all_programs()
        
        if not self.programs:
            logger.error("Не удалось загрузить данные о программах")
            raise ValueError("Данные о программах не найдены")
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Начало диалога"""
        user_id = update.effective_user.id
        
        welcome_message = """
🎓 Добро пожаловать в чат-бот для абитуриентов магистратур ИТМО!

Я помогу вам:
• Выбрать подходящую магистерскую программу
• Понять различия между программами
• Получить рекомендации по выборным дисциплинам
• Спланировать обучение

Выберите действие:
        """
        
        keyboard = [
            [InlineKeyboardButton("📚 Сравнить программы", callback_data="compare_programs")],
            [InlineKeyboardButton("🎯 Получить рекомендации", callback_data="get_recommendations")],
            [InlineKeyboardButton("📋 Информация о программах", callback_data="program_info")],
            [InlineKeyboardButton("❓ Задать вопрос", callback_data="ask_question")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_message, reply_markup=reply_markup)
        return CHOOSING_ACTION
    
    async def handle_action(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Обработка выбора действия"""
        query = update.callback_query
        await query.answer()
        
        user_id = update.effective_user.id
        
        if query.data == "compare_programs":
            return await self.show_program_comparison(update, context)
        elif query.data == "get_recommendations":
            return await self.start_background_collection(update, context)
        elif query.data == "program_info":
            return await self.show_program_info(update, context)
        elif query.data == "ask_question":
            return await self.handle_question(update, context)
        elif query.data == "study_plan":
            return await self.show_study_plan(update, context)
        
        return CHOOSING_ACTION
    
    async def show_program_comparison(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Показать сравнение программ"""
        query = update.callback_query
        
        comparison = self.data_loader.compare_programs("ai", "ai_product")
        
        if not comparison:
            await query.edit_message_text("❌ Не удалось получить данные для сравнения")
            return CHOOSING_ACTION
        
        message = "📊 Сравнение программ:\n\n"
        
        for program_key, program_data in comparison.items():
            if program_key == "program1":
                program_name = "🤖 AI (Искусственный интеллект)"
            else:
                program_name = "🎯 AI Product (Продуктовый ИИ)"
            
            message += f"{program_name}\n"
            message += f"📚 Всего курсов: {program_data['total_courses']}\n"
            message += f"📈 Кредитов: {program_data['total_credits']}\n\n"
        
        message += "💡 AI - больше фокуса на исследованиях и алгоритмах\n"
        message += "💡 AI Product - больше фокуса на продуктах и применении ИИ"
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        return CHOOSING_ACTION
    
    async def start_background_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Начать сбор информации о бэкграунде"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        # Инициализируем данные пользователя
        user_data[user_id] = UserBackground()
        
        message = """
🎯 Для получения персональных рекомендаций мне нужно узнать о вашем бэкграунде.

Пожалуйста, ответьте на несколько вопросов:

1️⃣ Какое у вас образование?
(бакалавр/специалист/магистр)
        """
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        return COLLECTING_BACKGROUND
    
    async def collect_background(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Сбор информации о бэкграунде"""
        user_id = update.effective_user.id
        message_text = update.message.text.lower()
        
        if user_id not in user_data:
            await update.message.reply_text("❌ Ошибка. Начните заново с /start")
            return ConversationHandler.END
        
        background = user_data[user_id]
        
        # Определяем этап сбора информации
        if not hasattr(background, '_collection_step'):
            background._collection_step = 0
        
        if background._collection_step == 0:
            # Образование
            if any(word in message_text for word in ['бакалавр', 'специалист', 'магистр']):
                background.education_level = message_text
                background._collection_step = 1
                
                keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await update.message.reply_text(
                    "2️⃣ Какая у вас специальность/направление подготовки?\n"
                    "(например: компьютерные науки, математика, физика, экономика)",
                    reply_markup=reply_markup
                )
            else:
                keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await update.message.reply_text(
                    "Пожалуйста, укажите уровень образования: бакалавр, специалист или магистр",
                    reply_markup=reply_markup
                )
        
        elif background._collection_step == 1:
            # Специальность
            background.field_of_study = message_text
            background._collection_step = 2
            
            keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                "3️⃣ Какие языки программирования вы знаете?\n"
                "(например: Python, Java, C++, JavaScript)",
                reply_markup=reply_markup
            )
        
        elif background._collection_step == 2:
            # Языки программирования
            languages = [lang.strip() for lang in message_text.split(',')]
            background.programming_languages = languages
            background._collection_step = 3
            
            keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                "4️⃣ Какие у вас интересы в области ИИ/технологий?\n"
                "(например: машинное обучение, разработка продуктов, исследования)",
                reply_markup=reply_markup
            )
        
        elif background._collection_step == 3:
            # Интересы
            interests = [interest.strip() for interest in message_text.split(',')]
            background.interests = interests
            background._collection_step = 4
            
            keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                "5️⃣ Какие у вас карьерные цели?\n"
                "(например: исследование, разработка, менеджмент)",
                reply_markup=reply_markup
            )
        
        elif background._collection_step == 4:
            # Карьерные цели
            background.career_goals = message_text
            
            # Генерируем рекомендации
            return await self.generate_recommendations(update, context)
        
        return COLLECTING_BACKGROUND
    
    async def generate_recommendations(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Генерация рекомендаций"""
        user_id = update.effective_user.id
        background = user_data[user_id]
        
        # Рекомендуем программу
        recommended_program_code = self.recommender.recommend_program(self.programs, background)
        recommended_program = self.programs[recommended_program_code]
        
        # Получаем рекомендации по курсам
        course_recommendations = self.recommender.recommend_courses(recommended_program, background)
        
        # Формируем сообщение
        message = f"🎯 Рекомендуемая программа: {recommended_program.name}\n\n"
        
        if recommended_program_code == "ai":
            message += "🤖 Эта программа подходит для тех, кто хочет:\n"
            message += "• Углубленно изучать алгоритмы ИИ\n"
            message += "• Заниматься исследованиями\n"
            message += "• Работать с нейронными сетями\n\n"
        else:
            message += "🎯 Эта программа подходит для тех, кто хочет:\n"
            message += "• Создавать ИИ-продукты\n"
            message += "• Применять ИИ в бизнесе\n"
            message += "• Управлять ИИ-проектами\n\n"
        
        # Рекомендуемые курсы
        if course_recommendations['high_priority']:
            message += "⭐ Рекомендуемые выборные курсы:\n"
            for course in course_recommendations['high_priority'][:3]:
                message += f"• {course.name} ({course.credits} кредитов)\n"
        
        keyboard = [
            [InlineKeyboardButton("📋 Подробный план обучения", callback_data="study_plan")],
            [InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(message, reply_markup=reply_markup)
        return CHOOSING_ACTION
    
    async def show_study_plan(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Показать подробный план обучения"""
        query = update.callback_query
        user_id = update.effective_user.id
        
        if user_id not in user_data:
            await query.edit_message_text("❌ Ошибка. Начните заново с /start")
            return ConversationHandler.END
        
        background = user_data[user_id]
        
        # Получаем рекомендуемую программу
        recommended_program_code = self.recommender.recommend_program(self.programs, background)
        recommended_program = self.programs[recommended_program_code]
        
        # Генерируем план обучения
        study_plan = self.recommender.generate_study_plan(recommended_program, background)
        
        # Формируем сообщение
        message = f"📋 Подробный план обучения: {recommended_program.name}\n\n"
        
        # Показываем план по семестрам
        for semester_key, courses in study_plan.items():
            semester_num = semester_key.split('_')[1]
            message += f"📚 {semester_num} семестр:\n"
            
            if courses:
                for course_info in courses:
                    course = course_info['course']
                    course_type = course_info['type']
                    priority = course_info.get('priority', '')
                    
                    if course_type == 'required':
                        message += f"  🎓 {course.name} ({course.credits} кредитов)\n"
                    else:
                        message += f"  🔍 {course.name} ({course.credits} кредитов) - выборный\n"
            else:
                message += "  (Курсы не назначены)\n"
            
            message += "\n"
        
        # Добавляем рекомендации
        message += "💡 Рекомендации:\n"
        message += "• Обязательные курсы нужно проходить в указанном порядке\n"
        message += "• Выборные курсы можно выбирать в зависимости от интересов\n"
        message += "• Обратите внимание на предварительные требования курсов\n"
        
        keyboard = [
            [InlineKeyboardButton("📚 Сравнить программы", callback_data="compare_programs")],
            [InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        return CHOOSING_ACTION
    
    async def show_program_info(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Показать информацию о программах"""
        query = update.callback_query
        
        keyboard = [
            [InlineKeyboardButton("🤖 AI", callback_data="info_ai")],
            [InlineKeyboardButton("🎯 AI Product", callback_data="info_ai_product")],
            [InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "📚 Выберите программу для получения подробной информации:",
            reply_markup=reply_markup
        )
        return CHOOSING_ACTION
    
    async def show_specific_program_info(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Показать информацию о конкретной программе"""
        query = update.callback_query
        
        if query.data == "info_ai":
            program = self.programs.get("ai")
            program_name = "🤖 AI (Искусственный интеллект)"
        else:
            program = self.programs.get("ai_product")
            program_name = "🎯 AI Product (Продуктовый ИИ)"
        
        if not program:
            await query.edit_message_text("❌ Информация о программе недоступна")
            return CHOOSING_ACTION
        
        message = f"{program_name}\n\n"
        message += f"📖 Описание: {program.description[:200]}...\n\n"
        message += f"📊 Статистика:\n"
        message += f"• Всего курсов: {len(program.courses)}\n"
        message += f"• Общее количество кредитов: {program.total_credits}\n\n"
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
        return CHOOSING_ACTION
    
    async def handle_question(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Обработка вопросов пользователя"""
        query = update.callback_query
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "❓ Задайте ваш вопрос о программах магистратуры ИТМО.\n"
            "Я отвечу на основе доступной информации о программах.",
            reply_markup=reply_markup
        )
        return ANALYZING_PROGRAMS
    
    async def answer_question(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Ответ на вопрос пользователя"""
        question = update.message.text.lower()
        
        # Простой анализ вопроса и поиск ответа
        answer = self._find_answer(question)
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(answer, reply_markup=reply_markup)
        return CHOOSING_ACTION
    
    def _find_answer(self, question: str) -> str:
        """Поиск ответа на вопрос"""
        question_lower = question.lower()
        
        # Вопросы о различиях программ
        if any(word in question_lower for word in ['разница', 'различие', 'отличие']):
            return (
                "🤖 AI vs 🎯 AI Product:\n\n"
                "AI (Искусственный интеллект):\n"
                "• Фокус на алгоритмах и исследованиях\n"
                "• Больше математических дисциплин\n"
                "• Подготовка к научной работе\n\n"
                "AI Product (Продуктовый ИИ):\n"
                "• Фокус на применении ИИ в продуктах\n"
                "• Больше практических проектов\n"
                "• Подготовка к работе в индустрии"
            )
        
        # Вопросы о поступлении
        elif any(word in question_lower for word in ['поступление', 'экзамен', 'вступительный']):
            return (
                "📝 Поступление в магистратуру ИТМО:\n\n"
                "• Вступительные экзамены по профилю\n"
                "• Портфолио с проектами\n"
                "• Возможно собеседование\n"
                "• Подробности на сайте: abit.itmo.ru"
            )
        
        # Вопросы о курсах
        elif any(word in question_lower for word in ['курс', 'дисциплина', 'предмет']):
            return (
                "📚 Курсы в программах:\n\n"
                "Обязательные курсы:\n"
                "• Основы машинного обучения\n"
                "• Алгоритмы и структуры данных\n"
                "• Математические методы\n\n"
                "Выборные курсы:\n"
                "• Специализированные дисциплины\n"
                "• Практические проекты\n"
                "• Исследовательские семинары"
            )
        
        # Общие вопросы
        else:
            return (
                "❓ Для получения точной информации о программах:\n\n"
                "• Посетите сайт: abit.itmo.ru\n"
                "• Свяжитесь с приемной комиссией\n"
                "• Используйте функцию сравнения программ в боте"
            )
    
    async def back_to_main(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Возврат в главное меню"""
        query = update.callback_query
        
        welcome_message = """
🎓 Главное меню

Выберите действие:
        """
        
        keyboard = [
            [InlineKeyboardButton("📚 Сравнить программы", callback_data="compare_programs")],
            [InlineKeyboardButton("🎯 Получить рекомендации", callback_data="get_recommendations")],
            [InlineKeyboardButton("📋 Информация о программах", callback_data="program_info")],
            [InlineKeyboardButton("❓ Задать вопрос", callback_data="ask_question")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(welcome_message, reply_markup=reply_markup)
        return CHOOSING_ACTION
    
    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Отмена диалога"""
        await update.message.reply_text(
            "👋 До свидания! Если у вас появятся вопросы, используйте /start"
        )
        return ConversationHandler.END
    
    def run(self):
        """Запуск бота"""
        if not TELEGRAM_BOT_TOKEN:
            logger.error("TELEGRAM_BOT_TOKEN не установлен")
            return
        
        application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
        
        # Создаем ConversationHandler
        conv_handler = ConversationHandler(
            entry_points=[CommandHandler("start", self.start)],
            states={
                CHOOSING_ACTION: [
                    CallbackQueryHandler(self.back_to_main, pattern="^back_to_main$"),
                    CallbackQueryHandler(self.show_specific_program_info, pattern="^info_"),
                    CallbackQueryHandler(self.handle_action)
                ],
                COLLECTING_BACKGROUND: [
                    CallbackQueryHandler(self.back_to_main, pattern="^back_to_main$"),
                    MessageHandler(filters.TEXT & ~filters.COMMAND, self.collect_background)
                ],
                ANALYZING_PROGRAMS: [
                    CallbackQueryHandler(self.back_to_main, pattern="^back_to_main$"),
                    MessageHandler(filters.TEXT & ~filters.COMMAND, self.answer_question)
                ]
            },
            fallbacks=[CommandHandler("cancel", self.cancel)]
        )
        
        application.add_handler(conv_handler)
        
        # Запускаем бота
        logger.info("Бот запущен")
        application.run_polling()


def main():
    """Основная функция"""
    bot = ITMOAdmissionBot()
    bot.run()


if __name__ == "__main__":
    main() 