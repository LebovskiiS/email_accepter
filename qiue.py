import boto3
import json
import uuid
from app import secrets  # здесь нормально импортировать, т.к. secret создан в app.py
from logger import get_logger


class SQSService:
    """
    Класс для работы с Amazon SQS (Simple Queue Service).
    Реализует паттерн Singleton для обеспечения единственного экземпляра.
    """
    _instance = None

    def __init__(self):
        """
        Инициализация сервиса SQS.
        Настраивает соединение с AWS SQS используя учетные данные из secrets.
        """
        self.logger = get_logger()
        self.sqs_url = secrets.get_sqs_url()
        self.sqs_client = boto3.client(
            'sqs',
            region_name='eu-central-1',
            aws_access_key_id=secrets.get_aws_access_key(),
            aws_secret_access_key=secrets.get_aws_secret_key()
        )
        self.logger.info("Сервис SQS инициализирован")

    @classmethod
    def get_instance(cls):
        """
        Метод для получения единственного экземпляра класса (паттерн Singleton).

        Returns:
            SQSService: Экземпляр класса SQSService
        """
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def payload(self, email: str) -> dict:
        """
        Формирует полезную нагрузку сообщения для отправки в очередь.

        Args:
            email (str): Email пользователя

        Returns:
            dict: Словарь с данными для отправки в SQS
        """
        return {
            "email": email,
            "token": str(uuid.uuid4())
        }

    def send(self, email: str) -> str:
        """
        Отправляет сообщение в очередь SQS.

        Args:
            email (str): Email пользователя

        Returns:
            str: Токен, сгенерированный для пользователя
        """
        message = self.payload(email)
        response = self.sqs_client.send_message(
            QueueUrl=self.sqs_url,
            MessageBody=json.dumps(message)
        )
        self.logger.info(f"✅ Сообщение отправлено в SQS! ID: {response['MessageId']}")
        return message['token']
