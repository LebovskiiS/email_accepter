import logging
import os
from logging.handlers import RotatingFileHandler

# Создаем директорию для логов, если она не существует
os.makedirs('logs', exist_ok=True)

# Настраиваем логгер
logger = logging.getLogger('smart_vpn')
logger.setLevel(logging.INFO)

# Форматирование логов
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Обработчик для вывода в файл с ротацией (максимальный размер файла 10MB, до 5 файлов бэкапа)
file_handler = RotatingFileHandler('logs/app.log', maxBytes=10*1024*1024, backupCount=5)
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

# Обработчик для вывода в консоль
console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

def get_logger():
    """
    Возвращает настроенный логгер для использования в приложении.
    
    Returns:
        logging.Logger: Настроенный логгер
    """
    return logger
