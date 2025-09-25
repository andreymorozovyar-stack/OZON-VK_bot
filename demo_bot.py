#!/usr/bin/env python3
"""
Демо-версия бота ВКонтакте для сотрудников ПВЗ Озон
Работает в режиме симуляции без реальных API
"""

import logging
import time
from datetime import datetime, timedelta
import pytz

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

class DemoOzonPVZBot:
    def __init__(self):
        self.timezone = pytz.timezone('Europe/Moscow')
        
        # Демо-данные сотрудников
        self.employees = [
            {'id': '001', 'name': 'Иванов Иван Иванович', 'position': 'Оператор ПВЗ', 'vk_id': '123456789'},
            {'id': '002', 'name': 'Петрова Анна Сергеевна', 'position': 'Менеджер ПВЗ', 'vk_id': '987654321'},
            {'id': '003', 'name': 'Сидоров Петр Александрович', 'position': 'Оператор ПВЗ', 'vk_id': '456789123'},
        ]
        
        # Демо-график смен
        self.schedule = [
            {
                'date': (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d'),
                'shift': 'Дневная',
                'employee_id': '001',
                'employee_name': 'Иванов Иван Иванович',
                'start_time': '09:00',
                'end_time': '18:00'
            },
            {
                'date': (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d'),
                'shift': 'Вечерняя',
                'employee_id': '002',
                'employee_name': 'Петрова Анна Сергеевна',
                'start_time': '14:00',
                'end_time': '23:00'
            }
        ]
        
        # Демо-новости
        self.news = [
            {
                'id': '001',
                'title': 'Обновление графика работы',
                'content': 'С 1 февраля график работы изменен на 8-часовой рабочий день с перерывом на обед.',
                'date': '15.01.2024'
            },
            {
                'id': '002',
                'title': 'Новые правила работы с клиентами',
                'content': 'Введены новые стандарты обслуживания клиентов. Ознакомьтесь с инструкцией.',
                'date': '10.01.2024'
            }
        ]
        
        logger.info("Демо-бот инициализирован")
    
    def get_main_keyboard(self):
        """Главное меню бота"""
        return {
            'keyboard': [
                [{'text': '📅 Мой график', 'color': 'primary'}],
                [{'text': '📰 Новости', 'color': 'primary'}],
                [{'text': '👥 Сотрудники', 'color': 'secondary'}, {'text': '⏰ Отметить смену', 'color': 'secondary'}],
                [{'text': 'ℹ️ Помощь', 'color': 'negative'}]
            ]
        }
    
    def get_admin_keyboard(self):
        """Клавиатура для администраторов"""
        return {
            'keyboard': [
                [{'text': '📊 Статистика', 'color': 'primary'}, {'text': '📝 Добавить новость', 'color': 'primary'}],
                [{'text': '👥 Управление сотрудниками', 'color': 'secondary'}, {'text': '📅 Управление графиком', 'color': 'secondary'}],
                [{'text': '🔙 Главное меню', 'color': 'negative'}]
            ]
        }
    
    def send_message(self, user_id, message, keyboard=None):
        """Отправить сообщение пользователю (симуляция)"""
        print(f"\n{'='*50}")
        print(f"📨 Сообщение для пользователя {user_id}:")
        print(f"{message}")
        if keyboard:
            print(f"⌨️ Клавиатура: {keyboard}")
        print(f"{'='*50}\n")
    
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
    
    def get_employee_by_vk_id(self, vk_id):
        """Получить информацию о сотруднике по VK ID"""
        return next((emp for emp in self.employees if emp.get('vk_id') == str(vk_id)), None)
    
    def handle_my_schedule(self, user_id):
        """Показать график сотрудника"""
        employee = self.get_employee_by_vk_id(user_id)
        if not employee:
            self.send_message(user_id, "❌ Сотрудник не найден в базе данных.")
            return
        
        today = datetime.now(self.timezone).date()
        employee_schedule = [s for s in self.schedule if s['employee_id'] == employee['id']]
        
        if not employee_schedule:
            message = "📅 У вас пока нет запланированных смен."
        else:
            message = f"📅 Ваш график на ближайшее время:\n\n"
            for shift in employee_schedule:
                shift_date = datetime.strptime(shift['date'], '%Y-%m-%d').date()
                if shift_date >= today:
                    message += f"📅 {shift['date']} ({shift['shift']})\n"
                    message += f"⏰ с {shift['start_time']} до {shift['end_time']}\n\n"
        
        self.send_message(user_id, message, self.get_main_keyboard())
    
    def handle_news(self, user_id):
        """Показать новости"""
        if not self.news:
            message = "📰 Новостей пока нет."
        else:
            message = "📰 Последние новости:\n\n"
            for item in self.news:
                message += f"📌 {item['title']}\n"
                message += f"📅 {item['date']}\n"
                message += f"{item['content']}\n\n"
        
        self.send_message(user_id, message, self.get_main_keyboard())
    
    def handle_employees(self, user_id):
        """Показать список сотрудников"""
        if not self.employees:
            message = "👥 Список сотрудников пуст."
        else:
            message = "👥 Сотрудники ПВЗ Озон:\n\n"
            for emp in self.employees:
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
        employee_shift = next((s for s in self.schedule if s['employee_id'] == employee['id'] and s['date'] == today), None)
        
        if not employee_shift:
            message = f"❌ У вас нет запланированной смены на {today}"
        else:
            message = f"✅ Вы успешно отметились на смену!\n\n"
            message += f"📅 Дата: {today}\n"
            message += f"⏰ Время выхода: {current_time}\n"
            message += f"🕐 Планируемое окончание: {employee_shift['end_time']}"
        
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
        message = "🔧 Панель администратора\n\n"
        message += "Выберите действие:"
        
        self.send_message(user_id, message, self.get_admin_keyboard())
    
    def handle_message(self, user_id, text):
        """Обработка входящих сообщений"""
        text = text.lower()
        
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
    
    def run_demo(self):
        """Запуск демо-режима"""
        logger.info("Запуск демо-бота...")
        
        print("🤖 Демо-бот ВКонтакте для сотрудников ПВЗ Озон")
        print("=" * 60)
        print("Доступные команды:")
        print("/start - начать работу с ботом")
        print("/admin - панель администратора")
        print("📅 Мой график - посмотреть график смен")
        print("📰 Новости - прочитать новости")
        print("👥 Сотрудники - список сотрудников")
        print("⏰ Отметить смену - отметить выход на работу")
        print("ℹ️ Помощь - справка по боту")
        print("=" * 60)
        
        # Симуляция работы с разными пользователями
        demo_users = [
            {'id': '123456789', 'name': 'Иванов Иван'},
            {'id': '999999999', 'name': 'Неизвестный пользователь'},
            {'id': '987654321', 'name': 'Петрова Анна (админ)'}
        ]
        
        for user in demo_users:
            print(f"\n👤 Пользователь: {user['name']} (ID: {user['id']})")
            
            # Начальное сообщение
            self.handle_message(user['id'], '/start')
            
            # Демонстрация функций
            if user['id'] == '123456789':  # Обычный сотрудник
                self.handle_message(user['id'], '📅 мой график')
                self.handle_message(user['id'], '📰 новости')
                self.handle_message(user['id'], '👥 сотрудники')
                self.handle_message(user['id'], '⏰ отметить смену')
            
            elif user['id'] == '987654321':  # Администратор
                self.handle_message(user['id'], '/admin')
            
            time.sleep(2)  # Пауза между пользователями
        
        print("\n✅ Демонстрация завершена!")
        print("Для реальной работы настройте VK API и Google Sheets API")

if __name__ == "__main__":
    demo_bot = DemoOzonPVZBot()
    demo_bot.run_demo()

































