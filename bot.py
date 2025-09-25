import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
import logging
from datetime import datetime, timedelta
import pytz
from config import Config
from google_sheets import GoogleSheetsManager
import json
import re

logger = logging.getLogger(__name__)

class OzonPVZBot:
    def __init__(self):
        self.vk_session = vk_api.VkApi(token=Config.VK_ACCESS_TOKEN)
        self.vk = self.vk_session.get_api()
        self.longpoll = VkBotLongPoll(self.vk_session, Config.VK_GROUP_ID)
        self.sheets = GoogleSheetsManager()
        self.timezone = pytz.timezone(Config.TIMEZONE)
        
        # Кэш данных
        self.employees_cache = {}
        self.schedule_cache = {}
        self.last_cache_update = None
        
        logger.info("Бот инициализирован")
    
    def get_main_keyboard(self):
        """Главное меню бота"""
        keyboard = VkKeyboard(one_time=False)
        keyboard.add_button('📅 Мой график', color=VkKeyboardColor.PRIMARY)
        keyboard.add_button('📰 Новости', color=VkKeyboardColor.PRIMARY)
        keyboard.add_line()
        keyboard.add_button('👥 Сотрудники', color=VkKeyboardColor.SECONDARY)
        keyboard.add_button('⏰ Отметить смену', color=VkKeyboardColor.SECONDARY)
        keyboard.add_line()
        keyboard.add_button('ℹ️ Помощь', color=VkKeyboardColor.NEGATIVE)
        return keyboard.get_keyboard()
    
    def get_admin_keyboard(self):
        """Клавиатура для администраторов"""
        keyboard = VkKeyboard(one_time=False)
        keyboard.add_button('📊 Статистика', color=VkKeyboardColor.PRIMARY)
        keyboard.add_button('📝 Добавить новость', color=VkKeyboardColor.PRIMARY)
        keyboard.add_line()
        keyboard.add_button('👥 Управление сотрудниками', color=VkKeyboardColor.SECONDARY)
        keyboard.add_button('📅 Управление графиком', color=VkKeyboardColor.SECONDARY)
        keyboard.add_line()
        keyboard.add_button('🔙 Главное меню', color=VkKeyboardColor.NEGATIVE)
        return keyboard.get_keyboard()
    
    def is_admin(self, user_id):
        """Проверка, является ли пользователь администратором"""
        return user_id in Config.BOT_ADMIN_IDS
    
    def get_employee_by_vk_id(self, vk_id):
        """Получить информацию о сотруднике по VK ID"""
        employees = self.get_employees()
        return next((emp for emp in employees if emp.get('vk_id') == str(vk_id)), None)
    
    def get_employees(self):
        """Получить список сотрудников (с кэшированием)"""
        now = datetime.now()
        if (self.last_cache_update is None or 
            now - self.last_cache_update > timedelta(minutes=5)):
            self.employees_cache = {emp['id']: emp for emp in self.sheets.get_employees()}
            self.last_cache_update = now
        return list(self.employees_cache.values())
    
    def send_message(self, user_id, message, keyboard=None):
        """Отправить сообщение пользователю"""
        try:
            self.vk.messages.send(
                user_id=user_id,
                message=message,
                keyboard=keyboard,
                random_id=0
            )
        except Exception as e:
            logger.error(f"Ошибка отправки сообщения: {e}")
    
    def handle_start(self, user_id):
        """Обработка команды /start"""
        employee = self.get_employee_by_vk_id(user_id)
        
        if employee:
            message = f"👋 Привет, {employee['name']}!\n\n"
            message += "Добро пожаловать в бот для сотрудников ПВЗ Озон!\n\n"
            message += "Здесь вы можете:\n"
            message += "• 📅 Посмотреть свой график смен\n"
            message += "• 📰 Читать новости компании\n"
            message += "• 👥 Найти коллег\n"
            message += "• ⏰ Отметить выход на смену\n\n"
            message += "Выберите нужное действие:"
            
            keyboard = self.get_main_keyboard()
        else:
            message = "👋 Привет!\n\n"
            message += "Для использования бота необходимо быть зарегистрированным сотрудником ПВЗ Озон.\n\n"
            message += "Обратитесь к администратору для регистрации."
            keyboard = None
        
        self.send_message(user_id, message, keyboard)
    
    def handle_my_schedule(self, user_id):
        """Показать график сотрудника"""
        employee = self.get_employee_by_vk_id(user_id)
        if not employee:
            self.send_message(user_id, "❌ Сотрудник не найден в базе данных.")
            return
        
        today = datetime.now(self.timezone).date()
        week_start = today - timedelta(days=today.weekday())
        
        schedule = self.sheets.get_schedule()
        employee_schedule = [s for s in schedule if s['employee_id'] == employee['id']]
        
        if not employee_schedule:
            message = "📅 У вас пока нет запланированных смен."
        else:
            message = f"📅 Ваш график на ближайшее время:\n\n"
            for shift in employee_schedule[:7]:  # Показываем ближайшие 7 смен
                shift_date = datetime.strptime(shift['date'], '%Y-%m-%d').date()
                if shift_date >= today:
                    message += f"📅 {shift['date']} ({shift['shift']})\n"
                    message += f"⏰ с {shift['start_time']} до {shift['end_time']}\n\n"
        
        self.send_message(user_id, message, self.get_main_keyboard())
    
    def handle_news(self, user_id):
        """Показать новости"""
        news = self.sheets.get_news(5)
        
        if not news:
            message = "📰 Новостей пока нет."
        else:
            message = "📰 Последние новости:\n\n"
            for item in news:
                message += f"📌 {item['title']}\n"
                message += f"📅 {item['date']}\n"
                message += f"{item['content']}\n\n"
        
        self.send_message(user_id, message, self.get_main_keyboard())
    
    def handle_employees(self, user_id):
        """Показать список сотрудников"""
        employees = self.get_employees()
        
        if not employees:
            message = "👥 Список сотрудников пуст."
        else:
            message = "👥 Сотрудники ПВЗ Озон:\n\n"
            for emp in employees:
                message += f"👤 {emp['name']}\n"
                message += f"💼 {emp['position']}\n\n"
        
        self.send_message(user_id, message, self.get_main_keyboard())
    
    def handle_shift_checkin(self, user_id):
        """Обработка отметки о выходе на смену"""
        employee = self.get_employee_by_vk_id(user_id)
        if not employee:
            self.send_message(user_id, "❌ Сотрудник не найден в базе данных.")
            return
        
        now = datetime.now(self.timezone)
        today = now.date().strftime('%Y-%m-%d')
        current_time = now.strftime('%H:%M')
        
        # Проверяем, есть ли смена на сегодня
        schedule = self.sheets.get_schedule(today)
        employee_shift = next((s for s in schedule if s['employee_id'] == employee['id']), None)
        
        if not employee_shift:
            message = f"❌ У вас нет запланированной смены на {today}"
        else:
            # Добавляем запись о фактическом выходе
            success = self.sheets.add_shift_record(
                employee['id'], 
                today, 
                employee_shift['shift'],
                current_time,
                employee_shift['end_time']
            )
            
            if success:
                message = f"✅ Вы успешно отметились на смену!\n\n"
                message += f"📅 Дата: {today}\n"
                message += f"⏰ Время выхода: {current_time}\n"
                message += f"🕐 Планируемое окончание: {employee_shift['end_time']}"
            else:
                message = "❌ Ошибка при отметке смены. Попробуйте позже."
        
        self.send_message(user_id, message, self.get_main_keyboard())
    
    def handle_help(self, user_id):
        """Показать справку"""
        message = "ℹ️ Справка по боту:\n\n"
        message += "📅 Мой график - посмотреть ваши смены\n"
        message += "📰 Новости - последние новости компании\n"
        message += "👥 Сотрудники - список коллег\n"
        message += "⏰ Отметить смену - зафиксировать выход на работу\n\n"
        message += "Для связи с администратором используйте команду /admin"
        
        self.send_message(user_id, message, self.get_main_keyboard())
    
    def handle_admin_panel(self, user_id):
        """Админ-панель"""
        if not self.is_admin(user_id):
            self.send_message(user_id, "❌ У вас нет прав администратора.")
            return
        
        message = "🔧 Панель администратора\n\n"
        message += "Выберите действие:"
        
        self.send_message(user_id, message, self.get_admin_keyboard())
    
    def handle_message(self, event):
        """Обработка входящих сообщений"""
        user_id = event.obj.message['from_id']
        text = event.obj.message['text'].lower()
        
        logger.info(f"Получено сообщение от {user_id}: {text}")
        
        if text in ['/start', 'начать', 'старт']:
            self.handle_start(user_id)
        elif text in ['/admin', 'админ']:
            self.handle_admin_panel(user_id)
        elif text == '📅 мой график':
            self.handle_my_schedule(user_id)
        elif text == '📰 новости':
            self.handle_news(user_id)
        elif text == '👥 сотрудники':
            self.handle_employees(user_id)
        elif text == '⏰ отметить смену':
            self.handle_shift_checkin(user_id)
        elif text == 'ℹ️ помощь':
            self.handle_help(user_id)
        elif text == '🔙 главное меню':
            self.handle_start(user_id)
        else:
            # Если пользователь не зарегистрирован, предлагаем регистрацию
            employee = self.get_employee_by_vk_id(user_id)
            if not employee:
                self.handle_start(user_id)
            else:
                self.send_message(user_id, "❓ Не понимаю команду. Используйте кнопки меню или /help", 
                                self.get_main_keyboard())
    
    def run(self):
        """Запуск бота"""
        logger.info("Запуск бота...")
        
        try:
            for event in self.longpoll.listen():
                if event.type == VkBotEventType.MESSAGE_NEW:
                    self.handle_message(event)
        except Exception as e:
            logger.error(f"Ошибка в работе бота: {e}")
            raise

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    bot = OzonPVZBot()
    bot.run()

































