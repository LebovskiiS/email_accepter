import redis
import boto3
import json
import os
from logger import get_logger

# Получаем логгер
logger = get_logger()

def get_redis_credentials():
    """
    Получает учетные данные для подключения к Redis.

    В тестовом окружении использует переменные окружения.
    В продакшн окружении использует AWS Secrets Manager.

    Returns:
        tuple: Хост и порт для подключения к Redis
    """
    # Для тестового окружения используем переменные окружения
    if os.getenv("TESTING") == "True" or os.getenv("REDIS_HOST"):
        host = os.getenv("REDIS_HOST", "localhost")
        port = int(os.getenv("REDIS_PORT", "6379"))
        logger.info(f"Используются тестовые учетные данные Redis: {host}:{port}")
        return host, port

    # Для продакшн окружения используем AWS Secrets Manager
    try:
        logger.info("Получение учетных данных Redis из AWS Secrets Manager")
        secrets = boto3.client("secretsmanager", region_name="eu-central-1")
        secret_value = secrets.get_secret_value(SecretId="vpn/redis/host")
        data = json.loads(secret_value["SecretString"])
        logger.info(f"Успешно получены учетные данные Redis из AWS Secrets Manager")
        return data["host"], data["port"]
    except Exception as e:
        # Если секрет не найден, используем localhost
        logger.error(f"Ошибка получения учетных данных Redis из AWS Secrets Manager: {str(e)}")
        return "localhost", 6379

# Получаем учетные данные Redis
host, port = get_redis_credentials()

# Инициализируем клиент Redis
redis_client = redis.Redis(
    host=host,
    port=port,
    db=0,
    decode_responses=True
)

logger.info(f"Клиент Redis инициализирован с подключением к {host}:{port}")
