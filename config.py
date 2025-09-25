import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # VK Bot Configuration
    VK_ACCESS_TOKEN = os.getenv('VK_ACCESS_TOKEN')
    VK_GROUP_ID = int(os.getenv('VK_GROUP_ID', 0))
    
    # Google Sheets Configuration
    GOOGLE_CREDENTIALS_FILE = os.getenv('GOOGLE_CREDENTIALS_FILE', 'credentials.json')
    GOOGLE_SHEET_ID = os.getenv('GOOGLE_SHEET_ID')
    
    # Bot Settings
    BOT_ADMIN_IDS = [int(x) for x in os.getenv('BOT_ADMIN_IDS', '').split(',') if x]
    TIMEZONE = os.getenv('TIMEZONE', 'Europe/Moscow')
    
    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///bot.db')
    
    # Google Sheets sheet names
    EMPLOYEES_SHEET = 'Сотрудники'
    SCHEDULE_SHEET = 'График'
    NEWS_SHEET = 'Новости'
    SHIFTS_SHEET = 'Смены'

































