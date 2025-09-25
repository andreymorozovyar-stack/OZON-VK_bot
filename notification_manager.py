import schedule
import time
import threading
from datetime import datetime, timedelta
import pytz
from google_sheets import GoogleSheetsManager
from config import Config
import logging

logger = logging.getLogger(__name__)

class NotificationManager:
    def __init__(self, bot):
        self.bot = bot
        self.sheets = GoogleSheetsManager()
        self.timezone = pytz.timezone(Config.TIMEZONE)
        self.running = False
        self.scheduler_thread = None
    
    def start_scheduler(self):
        """Запустить планировщик уведомлений"""
        if self.running:
            return
        
        self.running = True
        self.scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.scheduler_thread.start()
        
        # Настройка расписания
        self._setup_schedule()
        logger.info("Планировщик уведомлений запущен")
    
    def stop_scheduler(self):
        """Остановить планировщик уведомлений"""
        self.running = False
        if self.scheduler_thread:
            self.scheduler_thread.join()
        logger.info("Планировщик уведомлений остановлен")
    
    def _run_scheduler(self):
        """Основной цикл планировщика"""
        while self.running:
            try:
                schedule.run_pending()
                time.sleep(60)  # Проверяем каждую минуту
            except Exception as e:
                logger.error(f"Ошибка в планировщике: {e}")
                time.sleep(60)
    
    def _setup_schedule(self):
        """Настройка расписания уведомлений"""
        # Ежедневные напоминания о сменах в 20:00
        schedule.every().day.at("20:00").do(self._send_daily_reminders)
        
        # Еженедельные сводки по понедельникам в 09:00
        schedule.every().monday.at("09:00").do(self._send_weekly_summary)
        
        # Уведомления о новостях (если есть новые)
        schedule.every().hour.do(self._check_new_news)
    
    def _send_daily_reminders(self):
        """Отправить ежедневные напоминания о сменах"""
        try:
            tomorrow = datetime.now(self.timezone).date() + timedelta(days=1)
            tomorrow_str = tomorrow.strftime('%Y-%m-%d')
            
            shifts = self.sheets.get_schedule(tomorrow_str)
            
            for shift in shifts:
                if shift.get('vk_id'):
                    message = self._format_shift_reminder(shift, tomorrow)
                    self.bot.send_message(int(shift['vk_id']), message)
                    logger.info(f"Отправлено напоминание о смене сотруднику {shift['employee_name']}")
        
        except Exception as e:
            logger.error(f"Ошибка при отправке ежедневных напоминаний: {e}")
    
    def _send_weekly_summary(self):
        """Отправить еженедельную сводку"""
        try:
            # Получаем всех сотрудников
            employees = self.sheets.get_employees()
            
            # Получаем график на текущую неделю
            today = datetime.now(self.timezone).date()
            week_start = today - timedelta(days=today.weekday())
            week_end = week_start + timedelta(days=6)
            
            for employee in employees:
                if employee.get('vk_id'):
                    message = self._format_weekly_summary(employee, week_start, week_end)
                    self.bot.send_message(int(employee['vk_id']), message)
                    logger.info(f"Отправлена еженедельная сводка сотруднику {employee['name']}")
        
        except Exception as e:
            logger.error(f"Ошибка при отправке еженедельной сводки: {e}")
    
    def _check_new_news(self):
        """Проверить новые новости и отправить уведомления"""
        try:
            # Здесь можно добавить логику для отслеживания новых новостей
            # Например, сравнивать с последним известным ID новости
            pass
        except Exception as e:
            logger.error(f"Ошибка при проверке новых новостей: {e}")
    
    def _format_shift_reminder(self, shift, date):
        """Форматировать напоминание о смене"""
        date_str = date.strftime('%d.%m.%Y (%A)')
        
        message = f"🔔 Напоминание о смене!\n\n"
        message += f"📅 {date_str}\n"
        message += f"⏰ {shift['shift']} смена\n"
        message += f"🕐 с {shift['start_time']} до {shift['end_time']}\n\n"
        message += "Не забудьте отметить выход на смену завтра!"
        
        return message
    
    def _format_weekly_summary(self, employee, week_start, week_end):
        """Форматировать еженедельную сводку"""
        # Получаем график сотрудника на неделю
        from schedule_manager import ScheduleManager
        schedule_mgr = ScheduleManager()
        
        employee_schedule = schedule_mgr.get_employee_schedule(
            employee['id'], week_start, week_end
        )
        
        message = f"📊 Ваша недельная сводка\n\n"
        message += f"📅 Период: {week_start.strftime('%d.%m')} - {week_end.strftime('%d.%m.%Y')}\n\n"
        
        if employee_schedule:
            message += "📋 Запланированные смены:\n"
            for shift in employee_schedule:
                shift_date = datetime.strptime(shift['date'], '%Y-%m-%d').date()
                date_str = shift_date.strftime('%d.%m (%A)')
                message += f"• {date_str} - {shift['shift']} смена\n"
                message += f"  ⏰ с {shift['start_time']} до {shift['end_time']}\n"
        else:
            message += "📅 На этой неделе смен не запланировано\n"
        
        message += f"\nВсего смен: {len(employee_schedule)}"
        
        return message
    
    def send_news_notification(self, news_item, target_employees=None):
        """Отправить уведомление о новости"""
        try:
            if not target_employees:
                employees = self.sheets.get_employees()
                target_employees = [emp for emp in employees if emp.get('vk_id')]
            
            message = f"📰 Новая новость!\n\n"
            message += f"📌 {news_item['title']}\n"
            message += f"📅 {news_item['date']}\n\n"
            message += f"{news_item['content']}"
            
            for employee in target_employees:
                self.bot.send_message(int(employee['vk_id']), message)
                logger.info(f"Отправлена новость сотруднику {employee['name']}")
        
        except Exception as e:
            logger.error(f"Ошибка при отправке новости: {e}")
    
    def send_emergency_notification(self, message, target_employees=None):
        """Отправить экстренное уведомление"""
        try:
            if not target_employees:
                employees = self.sheets.get_employees()
                target_employees = [emp for emp in employees if emp.get('vk_id')]
            
            emergency_message = f"🚨 ЭКСТРЕННОЕ УВЕДОМЛЕНИЕ\n\n{message}"
            
            for employee in target_employees:
                self.bot.send_message(int(employee['vk_id']), emergency_message)
                logger.info(f"Отправлено экстренное уведомление сотруднику {employee['name']}")
        
        except Exception as e:
            logger.error(f"Ошибка при отправке экстренного уведомления: {e}")
    
    def send_shift_change_notification(self, employee_id, old_shift, new_shift):
        """Отправить уведомление об изменении смены"""
        try:
            employees = self.sheets.get_employees()
            employee = next((emp for emp in employees if emp['id'] == employee_id), None)
            
            if not employee or not employee.get('vk_id'):
                return
            
            message = f"📝 Изменение в графике!\n\n"
            message += f"Ваша смена была изменена:\n\n"
            message += f"❌ Было: {old_shift}\n"
            message += f"✅ Стало: {new_shift}\n\n"
            message += "Проверьте актуальный график в боте."
            
            self.bot.send_message(int(employee['vk_id']), message)
            logger.info(f"Отправлено уведомление об изменении смены сотруднику {employee['name']}")
        
        except Exception as e:
            logger.error(f"Ошибка при отправке уведомления об изменении смены: {e}")

































