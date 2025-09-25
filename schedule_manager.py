from datetime import datetime, timedelta
import pytz
from google_sheets import GoogleSheetsManager
from config import Config
import logging

logger = logging.getLogger(__name__)

class ScheduleManager:
    def __init__(self):
        self.sheets = GoogleSheetsManager()
        self.timezone = pytz.timezone(Config.TIMEZONE)
    
    def get_employee_schedule(self, employee_id, start_date=None, end_date=None):
        """Получить график сотрудника за период"""
        if not start_date:
            start_date = datetime.now(self.timezone).date()
        if not end_date:
            end_date = start_date + timedelta(days=30)
        
        schedule = self.sheets.get_schedule()
        employee_schedule = []
        
        for shift in schedule:
            shift_date = datetime.strptime(shift['date'], '%Y-%m-%d').date()
            if (shift['employee_id'] == employee_id and 
                start_date <= shift_date <= end_date):
                employee_schedule.append(shift)
        
        return sorted(employee_schedule, key=lambda x: x['date'])
    
    def get_week_schedule(self, week_start_date=None):
        """Получить график на неделю"""
        if not week_start_date:
            today = datetime.now(self.timezone).date()
            week_start_date = today - timedelta(days=today.weekday())
        
        week_end_date = week_start_date + timedelta(days=6)
        return self.get_schedule_period(week_start_date, week_end_date)
    
    def get_schedule_period(self, start_date, end_date):
        """Получить график за период"""
        schedule = self.sheets.get_schedule()
        period_schedule = []
        
        for shift in schedule:
            shift_date = datetime.strptime(shift['date'], '%Y-%m-%d').date()
            if start_date <= shift_date <= end_date:
                period_schedule.append(shift)
        
        return sorted(period_schedule, key=lambda x: (x['date'], x['start_time']))
    
    def get_today_shifts(self):
        """Получить смены на сегодня"""
        today = datetime.now(self.timezone).date().strftime('%Y-%m-%d')
        return self.sheets.get_schedule(today)
    
    def get_employees_on_duty(self, date=None):
        """Получить список сотрудников на смене в указанную дату"""
        if not date:
            date = datetime.now(self.timezone).date().strftime('%Y-%m-%d')
        
        shifts = self.sheets.get_schedule(date)
        return [shift for shift in shifts]
    
    def check_shift_conflicts(self, employee_id, date, shift_type):
        """Проверить конфликты смен"""
        employee_schedule = self.get_employee_schedule(employee_id, date, date)
        
        for shift in employee_schedule:
            if shift['shift'] == shift_type:
                return True, f"У сотрудника уже есть смена {shift_type} на {date}"
        
        return False, None
    
    def format_schedule_message(self, schedule, title="График смен"):
        """Форматировать график для отправки в чат"""
        if not schedule:
            return f"{title}\n\n📅 Смен не запланировано"
        
        message = f"{title}\n\n"
        
        current_date = None
        for shift in schedule:
            shift_date = datetime.strptime(shift['date'], '%Y-%m-%d').date()
            date_str = shift_date.strftime('%d.%m.%Y (%A)')
            
            if current_date != shift['date']:
                message += f"\n📅 {date_str}\n"
                current_date = shift['date']
            
            message += f"• {shift['employee_name']} - {shift['shift']}\n"
            message += f"  ⏰ с {shift['start_time']} до {shift['end_time']}\n"
        
        return message
    
    def get_shift_statistics(self, start_date, end_date):
        """Получить статистику смен за период"""
        schedule = self.get_schedule_period(start_date, end_date)
        
        stats = {
            'total_shifts': len(schedule),
            'employees': set(),
            'shifts_by_type': {},
            'shifts_by_date': {}
        }
        
        for shift in schedule:
            stats['employees'].add(shift['employee_id'])
            
            shift_type = shift['shift']
            if shift_type not in stats['shifts_by_type']:
                stats['shifts_by_type'][shift_type] = 0
            stats['shifts_by_type'][shift_type] += 1
            
            date = shift['date']
            if date not in stats['shifts_by_date']:
                stats['shifts_by_date'][date] = 0
            stats['shifts_by_date'][date] += 1
        
        stats['unique_employees'] = len(stats['employees'])
        return stats
    
    def send_shift_reminders(self, bot):
        """Отправить напоминания о сменах (для использования в планировщике)"""
        today = datetime.now(self.timezone).date()
        tomorrow = today + timedelta(days=1)
        
        # Напоминания о завтрашних сменах
        tomorrow_shifts = self.sheets.get_schedule(tomorrow.strftime('%Y-%m-%d'))
        
        for shift in tomorrow_shifts:
            if shift.get('vk_id'):
                message = f"🔔 Напоминание о смене!\n\n"
                message += f"📅 Завтра ({tomorrow.strftime('%d.%m.%Y')})\n"
                message += f"⏰ {shift['shift']} смена\n"
                message += f"🕐 с {shift['start_time']} до {shift['end_time']}\n\n"
                message += "Не забудьте отметить выход на смену!"
                
                bot.send_message(int(shift['vk_id']), message)
                logger.info(f"Отправлено напоминание сотруднику {shift['employee_name']}")
    
    def validate_shift_data(self, employee_id, date, shift_type, start_time, end_time):
        """Валидация данных смены"""
        errors = []
        
        # Проверка формата даты
        try:
            datetime.strptime(date, '%Y-%m-%d')
        except ValueError:
            errors.append("Неверный формат даты. Используйте YYYY-MM-DD")
        
        # Проверка формата времени
        try:
            datetime.strptime(start_time, '%H:%M')
            datetime.strptime(end_time, '%H:%M')
        except ValueError:
            errors.append("Неверный формат времени. Используйте HH:MM")
        
        # Проверка, что время окончания больше времени начала
        if start_time >= end_time:
            errors.append("Время окончания должно быть больше времени начала")
        
        # Проверка конфликтов
        has_conflict, conflict_message = self.check_shift_conflicts(employee_id, date, shift_type)
        if has_conflict:
            errors.append(conflict_message)
        
        return len(errors) == 0, errors

































