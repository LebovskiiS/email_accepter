import boto3
import json
import uuid
import logging
from secrets import Secret

class SQSService:
    _instance = None

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.secrets = Secret.get_instance()
        self.sqs_url = self.secrets.get_sqs_url()
        self.sqs_client = boto3.client(
            'sqs',
            region_name='eu-central-1',
            aws_access_key_id=self.secrets.get_aws_access_key(),
            aws_secret_access_key=self.secrets.get_aws_secret_key()
        )
        self.logger.info("SQS Service initialized")

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def payload(self, email: str) -> dict:
        return {
            "email": email
        }

    def send(self, email: str) -> str:
        try:
            message = self.payload(email)
            response = self.sqs_client.send_message(
                QueueUrl=self.sqs_url,
                MessageBody=json.dumps(message)
            )
            token = str(uuid.uuid4())
            self.logger.info(f"Message sent to SQS. ID: {response['MessageId']}")
            return token
        except Exception as e:
            self.logger.error(f"Failed to send message to SQS: {str(e)}")
            raise
