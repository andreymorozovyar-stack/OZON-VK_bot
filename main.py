#!/usr/bin/env python3
"""
Главный файл для запуска бота ВКонтакте для сотрудников ПВЗ Озон
"""

import logging
import signal
import sys
from bot import OzonPVZBot
from notification_manager import NotificationManager

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class BotManager:
    def __init__(self):
        self.bot = None
        self.notification_mgr = None
        self.running = False
    
    def start(self):
        """Запуск бота и всех сервисов"""
        try:
            logger.info("Запуск системы...")
            
            # Инициализация бота
            self.bot = OzonPVZBot()
            self.notification_mgr = NotificationManager(self.bot)
            
            # Запуск планировщика уведомлений
            self.notification_mgr.start_scheduler()
            
            self.running = True
            logger.info("Система запущена успешно")
            
            # Запуск основного цикла бота
            self.bot.run()
            
        except KeyboardInterrupt:
            logger.info("Получен сигнал остановки")
            self.stop()
        except Exception as e:
            logger.error(f"Критическая ошибка: {e}")
            self.stop()
            sys.exit(1)
    
    def stop(self):
        """Остановка всех сервисов"""
        if not self.running:
            return
        
        logger.info("Остановка системы...")
        
        try:
            if self.notification_mgr:
                self.notification_mgr.stop_scheduler()
            
            self.running = False
            logger.info("Система остановлена")
            
        except Exception as e:
            logger.error(f"Ошибка при остановке: {e}")

def signal_handler(signum, frame):
    """Обработчик сигналов для корректного завершения"""
    logger.info(f"Получен сигнал {signum}")
    sys.exit(0)

def main():
    """Главная функция"""
    # Регистрация обработчиков сигналов
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Создание и запуск менеджера бота
    bot_manager = BotManager()
    
    try:
        bot_manager.start()
    except Exception as e:
        logger.error(f"Ошибка в main: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

































