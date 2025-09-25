#!/usr/bin/env python3
"""
Простой HTTP-сервер для запуска веб-демо бота
"""

import http.server
import socketserver
import webbrowser
import os
import sys
from pathlib import Path

def run_demo_server(port=8000):
    """Запуск демо-сервера"""
    
    # Переходим в директорию с демо
    demo_dir = Path(__file__).parent
    os.chdir(demo_dir)
    
    # Настройка HTTP-сервера
    Handler = http.server.SimpleHTTPRequestHandler
    
    try:
        with socketserver.TCPServer(("", port), Handler) as httpd:
            print("🚀 Демо-сервер запущен!")
            print(f"📱 Откройте в браузере: http://localhost:{port}/web_demo.html")
            print("🛑 Для остановки нажмите Ctrl+C")
            print("=" * 50)
            
            # Автоматически открываем браузер
            webbrowser.open(f'http://localhost:{port}/web_demo.html')
            
            # Запуск сервера
            httpd.serve_forever()
            
    except KeyboardInterrupt:
        print("\n🛑 Сервер остановлен")
        sys.exit(0)
    except OSError as e:
        if e.errno == 48:  # Address already in use
            print(f"❌ Порт {port} уже используется. Попробуйте другой порт:")
            print(f"python run_demo.py {port + 1}")
        else:
            print(f"❌ Ошибка запуска сервера: {e}")
        sys.exit(1)

if __name__ == "__main__":
    port = 8000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("❌ Неверный номер порта. Используйте: python run_demo.py [порт]")
            sys.exit(1)
    
    run_demo_server(port)

































