import boto3
import json
from botocore.exceptions import ClientError


class Secret:
    _instance = None

    def __init__(self, secret_name: str = "simple_vpn_service", region_name: str = "eu-central-1"):
        self.secret_name = secret_name
        self.region_name = region_name
        self._secrets = self._load_secret()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _load_secret(self) -> dict:
        session = boto3.session.Session()
        client = session.client(
            service_name='secretsmanager',
            region_name=self.region_name
        )

        try:
            response = client.get_secret_value(SecretId=self.secret_name)
        except ClientError as e:
            raise RuntimeError(f"❌ Failed to load secret: {e}")

        if 'SecretString' in response:
            return json.loads(response['SecretString'])
        else:
            raise RuntimeError("❌ SecretString not found in response")

    def get_sqs_url(self) -> str:
        return self._secrets.get("sqs_url")

    def get_aws_access_key(self) -> str:
        return self._secrets.get("aws_access_key_id")

    def get_aws_secret_key(self) -> str:
        return self._secrets.get("aws_secret_access_key")

    def get_any(self, key: str) -> str:
        return self._secrets.get(key)
