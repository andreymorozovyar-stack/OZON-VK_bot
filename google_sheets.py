import os
import json
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from config import Config
import logging

logger = logging.getLogger(__name__)

class GoogleSheetsManager:
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
    
    def __init__(self):
        self.service = None
        self.sheet_id = Config.GOOGLE_SHEET_ID
        self._authenticate()
    
    def _authenticate(self):
        """Аутентификация в Google Sheets API"""
        creds = None
        token_file = 'token.json'
        
        if os.path.exists(token_file):
            creds = Credentials.from_authorized_user_file(token_file, self.SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(Config.GOOGLE_CREDENTIALS_FILE):
                    raise FileNotFoundError(f"Файл {Config.GOOGLE_CREDENTIALS_FILE} не найден")
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    Config.GOOGLE_CREDENTIALS_FILE, self.SCOPES)
                creds = flow.run_local_server(port=0)
            
            with open(token_file, 'w') as token:
                token.write(creds.to_json())
        
        self.service = build('sheets', 'v4', credentials=creds)
        logger.info("Успешная аутентификация в Google Sheets")
    
    def get_employees(self):
        """Получить список сотрудников"""
        try:
            range_name = f'{Config.EMPLOYEES_SHEET}!A:D'
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.sheet_id, range=range_name).execute()
            values = result.get('values', [])
            
            employees = []
            for row in values[1:]:  # Пропускаем заголовок
                if len(row) >= 4:
                    employees.append({
                        'id': row[0],
                        'name': row[1],
                        'position': row[2],
                        'vk_id': row[3] if len(row) > 3 else None
                    })
            return employees
        except HttpError as error:
            logger.error(f"Ошибка при получении сотрудников: {error}")
            return []
    
    def get_schedule(self, date=None):
        """Получить график смен"""
        try:
            range_name = f'{Config.SCHEDULE_SHEET}!A:F'
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.sheet_id, range=range_name).execute()
            values = result.get('values', [])
            
            schedule = []
            for row in values[1:]:  # Пропускаем заголовок
                if len(row) >= 6:
                    schedule.append({
                        'date': row[0],
                        'shift': row[1],
                        'employee_id': row[2],
                        'employee_name': row[3],
                        'start_time': row[4],
                        'end_time': row[5]
                    })
            
            if date:
                return [s for s in schedule if s['date'] == date]
            return schedule
        except HttpError as error:
            logger.error(f"Ошибка при получении графика: {error}")
            return []
    
    def get_news(self, limit=10):
        """Получить последние новости"""
        try:
            range_name = f'{Config.NEWS_SHEET}!A:D'
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.sheet_id, range=range_name).execute()
            values = result.get('values', [])
            
            news = []
            for row in values[1:]:  # Пропускаем заголовок
                if len(row) >= 4:
                    news.append({
                        'id': row[0],
                        'title': row[1],
                        'content': row[2],
                        'date': row[3]
                    })
            
            return news[-limit:]  # Последние N новостей
        except HttpError as error:
            logger.error(f"Ошибка при получении новостей: {error}")
            return []
    
    def add_shift_record(self, employee_id, date, shift, start_time, end_time):
        """Добавить запись о смене"""
        try:
            # Получаем имя сотрудника
            employees = self.get_employees()
            employee_name = next((emp['name'] for emp in employees if emp['id'] == employee_id), 'Неизвестно')
            
            values = [[date, shift, employee_id, employee_name, start_time, end_time]]
            range_name = f'{Config.SHIFTS_SHEET}!A:F'
            
            body = {'values': values}
            result = self.service.spreadsheets().values().append(
                spreadsheetId=self.sheet_id,
                range=range_name,
                valueInputOption='RAW',
                body=body
            ).execute()
            
            logger.info(f"Добавлена запись о смене для {employee_name}")
            return True
        except HttpError as error:
            logger.error(f"Ошибка при добавлении записи о смене: {error}")
            return False
    
    def update_employee_vk_id(self, employee_id, vk_id):
        """Обновить VK ID сотрудника"""
        try:
            # Находим строку сотрудника
            employees = self.get_employees()
            for i, emp in enumerate(employees):
                if emp['id'] == employee_id:
                    row_index = i + 2  # +2 потому что начинаем с 1 и пропускаем заголовок
                    range_name = f'{Config.EMPLOYEES_SHEET}!D{row_index}'
                    
                    body = {'values': [[str(vk_id)]]}
                    result = self.service.spreadsheets().values().update(
                        spreadsheetId=self.sheet_id,
                        range=range_name,
                        valueInputOption='RAW',
                        body=body
                    ).execute()
                    
                    logger.info(f"Обновлен VK ID для сотрудника {employee_id}")
                    return True
            return False
        except HttpError as error:
            logger.error(f"Ошибка при обновлении VK ID: {error}")
            return False

































