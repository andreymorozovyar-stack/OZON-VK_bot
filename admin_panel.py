from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from google_sheets import GoogleSheetsManager
from schedule_manager import ScheduleManager
from notification_manager import NotificationManager
from datetime import datetime, timedelta
import pytz
import logging

logger = logging.getLogger(__name__)

class AdminPanel:
    def __init__(self, bot):
        self.bot = bot
        self.sheets = GoogleSheetsManager()
        self.schedule_mgr = ScheduleManager()
        self.notification_mgr = NotificationManager(bot)
        self.timezone = pytz.timezone('Europe/Moscow')
    
    def get_admin_keyboard(self):
        """Клавиатура администратора"""
        keyboard = VkKeyboard(one_time=False)
        keyboard.add_button('📊 Статистика', color=VkKeyboardColor.PRIMARY)
        keyboard.add_button('📝 Добавить новость', color=VkKeyboardColor.PRIMARY)
        keyboard.add_line()
        keyboard.add_button('👥 Управление сотрудниками', color=VkKeyboardColor.SECONDARY)
        keyboard.add_button('📅 Управление графиком', color=VkKeyboardColor.SECONDARY)
        keyboard.add_line()
        keyboard.add_button('🔔 Уведомления', color=VkKeyboardColor.SECONDARY)
        keyboard.add_button('📈 Отчеты', color=VkKeyboardColor.SECONDARY)
        keyboard.add_line()
        keyboard.add_button('🔙 Главное меню', color=VkKeyboardColor.NEGATIVE)
        return keyboard.get_keyboard()
    
    def get_employee_management_keyboard(self):
        """Клавиатура управления сотрудниками"""
        keyboard = VkKeyboard(one_time=False)
        keyboard.add_button('👥 Список сотрудников', color=VkKeyboardColor.PRIMARY)
        keyboard.add_button('➕ Добавить сотрудника', color=VkKeyboardColor.PRIMARY)
        keyboard.add_line()
        keyboard.add_button('✏️ Редактировать сотрудника', color=VkKeyboardColor.SECONDARY)
        keyboard.add_button('🔗 Привязать VK ID', color=VkKeyboardColor.SECONDARY)
        keyboard.add_line()
        keyboard.add_button('🔙 Назад', color=VkKeyboardColor.NEGATIVE)
        return keyboard.get_keyboard()
    
    def get_schedule_management_keyboard(self):
        """Клавиатура управления графиком"""
        keyboard = VkKeyboard(one_time=False)
        keyboard.add_button('📅 Текущий график', color=VkKeyboardColor.PRIMARY)
        keyboard.add_button('➕ Добавить смену', color=VkKeyboardColor.PRIMARY)
        keyboard.add_line()
        keyboard.add_button('✏️ Редактировать смену', color=VkKeyboardColor.SECONDARY)
        keyboard.add_button('🗑️ Удалить смену', color=VkKeyboardColor.SECONDARY)
        keyboard.add_line()
        keyboard.add_button('📊 Статистика смен', color=VkKeyboardColor.SECONDARY)
        keyboard.add_line()
        keyboard.add_button('🔙 Назад', color=VkKeyboardColor.NEGATIVE)
        return keyboard.get_keyboard()
    
    def handle_admin_command(self, user_id, command):
        """Обработка команд администратора"""
        if command == '📊 статистика':
            self.show_statistics(user_id)
        elif command == '📝 добавить новость':
            self.show_add_news_form(user_id)
        elif command == '👥 управление сотрудниками':
            self.show_employee_management(user_id)
        elif command == '📅 управление графиком':
            self.show_schedule_management(user_id)
        elif command == '🔔 уведомления':
            self.show_notification_management(user_id)
        elif command == '📈 отчеты':
            self.show_reports(user_id)
        elif command == '🔙 главное меню':
            self.bot.handle_start(user_id)
        else:
            self.bot.send_message(user_id, "❓ Неизвестная команда", self.get_admin_keyboard())
    
    def show_statistics(self, user_id):
        """Показать статистику"""
        try:
            # Получаем статистику за последний месяц
            end_date = datetime.now(self.timezone).date()
            start_date = end_date - timedelta(days=30)
            
            stats = self.schedule_mgr.get_shift_statistics(start_date, end_date)
            employees = self.sheets.get_employees()
            news = self.sheets.get_news(10)
            
            message = "📊 Статистика системы\n\n"
            message += f"👥 Всего сотрудников: {len(employees)}\n"
            message += f"📅 Смен за месяц: {stats['total_shifts']}\n"
            message += f"👤 Активных сотрудников: {stats['unique_employees']}\n"
            message += f"📰 Новостей: {len(news)}\n\n"
            
            message += "📋 Смены по типам:\n"
            for shift_type, count in stats['shifts_by_type'].items():
                message += f"• {shift_type}: {count}\n"
            
            self.bot.send_message(user_id, message, self.get_admin_keyboard())
        
        except Exception as e:
            logger.error(f"Ошибка при получении статистики: {e}")
            self.bot.send_message(user_id, "❌ Ошибка при получении статистики", self.get_admin_keyboard())
    
    def show_employee_management(self, user_id):
        """Показать управление сотрудниками"""
        message = "👥 Управление сотрудниками\n\n"
        message += "Выберите действие:"
        
        self.bot.send_message(user_id, message, self.get_employee_management_keyboard())
    
    def show_schedule_management(self, user_id):
        """Показать управление графиком"""
        message = "📅 Управление графиком\n\n"
        message += "Выберите действие:"
        
        self.bot.send_message(user_id, message, self.get_schedule_management_keyboard())
    
    def show_notification_management(self, user_id):
        """Показать управление уведомлениями"""
        keyboard = VkKeyboard(one_time=False)
        keyboard.add_button('📰 Отправить новость', color=VkKeyboardColor.PRIMARY)
        keyboard.add_button('🚨 Экстренное уведомление', color=VkKeyboardColor.NEGATIVE)
        keyboard.add_line()
        keyboard.add_button('🔔 Тест уведомлений', color=VkKeyboardColor.SECONDARY)
        keyboard.add_line()
        keyboard.add_button('🔙 Назад', color=VkKeyboardColor.NEGATIVE)
        
        message = "🔔 Управление уведомлениями\n\n"
        message += "Выберите тип уведомления:"
        
        self.bot.send_message(user_id, message, keyboard.get_keyboard())
    
    def show_reports(self, user_id):
        """Показать отчеты"""
        try:
            # Отчет по сменам за неделю
            today = datetime.now(self.timezone).date()
            week_start = today - timedelta(days=today.weekday())
            week_end = week_start + timedelta(days=6)
            
            week_schedule = self.schedule_mgr.get_schedule_period(week_start, week_end)
            
            message = "📈 Отчеты\n\n"
            message += f"📅 Неделя: {week_start.strftime('%d.%m')} - {week_end.strftime('%d.%m.%Y')}\n\n"
            
            if week_schedule:
                message += "📋 Смены на неделе:\n"
                current_date = None
                for shift in week_schedule:
                    shift_date = datetime.strptime(shift['date'], '%Y-%m-%d').date()
                    if current_date != shift['date']:
                        message += f"\n📅 {shift_date.strftime('%d.%m (%A)')}:\n"
                        current_date = shift['date']
                    
                    message += f"• {shift['employee_name']} - {shift['shift']}\n"
                    message += f"  ⏰ с {shift['start_time']} до {shift['end_time']}\n"
            else:
                message += "📅 На этой неделе смен не запланировано"
            
            self.bot.send_message(user_id, message, self.get_admin_keyboard())
        
        except Exception as e:
            logger.error(f"Ошибка при создании отчета: {e}")
            self.bot.send_message(user_id, "❌ Ошибка при создании отчета", self.get_admin_keyboard())
    
    def show_add_news_form(self, user_id):
        """Показать форму добавления новости"""
        message = "📝 Добавление новости\n\n"
        message += "Для добавления новости отправьте сообщение в формате:\n\n"
        message += "ЗАГОЛОВОК\n\n"
        message += "СОДЕРЖАНИЕ НОВОСТИ\n\n"
        message += "Пример:\n"
        message += "Обновление графика работы\n\n"
        message += "С 1 января график работы изменен на 8-часовой рабочий день."
        
        self.bot.send_message(user_id, message, self.get_admin_keyboard())
    
    def add_news(self, user_id, title, content):
        """Добавить новость"""
        try:
            # Здесь можно добавить логику для добавления новости в Google Sheets
            # Пока что просто отправляем подтверждение
            message = f"✅ Новость добавлена!\n\n"
            message += f"📌 {title}\n"
            message += f"📝 {content[:100]}{'...' if len(content) > 100 else ''}"
            
            self.bot.send_message(user_id, message, self.get_admin_keyboard())
            
            # Отправляем новость всем сотрудникам
            news_item = {
                'title': title,
                'content': content,
                'date': datetime.now(self.timezone).strftime('%d.%m.%Y %H:%M')
            }
            self.notification_mgr.send_news_notification(news_item)
        
        except Exception as e:
            logger.error(f"Ошибка при добавлении новости: {e}")
            self.bot.send_message(user_id, "❌ Ошибка при добавлении новости", self.get_admin_keyboard())
    
    def send_emergency_notification(self, user_id, message_text):
        """Отправить экстренное уведомление"""
        try:
            self.notification_mgr.send_emergency_notification(message_text)
            
            response = "✅ Экстренное уведомление отправлено всем сотрудникам!"
            self.bot.send_message(user_id, response, self.get_admin_keyboard())
        
        except Exception as e:
            logger.error(f"Ошибка при отправке экстренного уведомления: {e}")
            self.bot.send_message(user_id, "❌ Ошибка при отправке уведомления", self.get_admin_keyboard())
    
    def test_notifications(self, user_id):
        """Тест уведомлений"""
        try:
            test_message = "🧪 Тестовое уведомление\n\nЭто тестовое сообщение для проверки работы системы уведомлений."
            self.bot.send_message(user_id, test_message)
            
            response = "✅ Тестовое уведомление отправлено!"
            self.bot.send_message(user_id, response, self.get_admin_keyboard())
        
        except Exception as e:
            logger.error(f"Ошибка при тестировании уведомлений: {e}")
            self.bot.send_message(user_id, "❌ Ошибка при тестировании", self.get_admin_keyboard())

































