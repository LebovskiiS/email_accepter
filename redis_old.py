import redis
import boto3
import json
import os

def get_redis_credentials():
    # For testing environment, use environment variables
    if os.getenv("TESTING") == "True" or os.getenv("REDIS_HOST"):
        host = os.getenv("REDIS_HOST", "localhost")
        port = int(os.getenv("REDIS_PORT", "6379"))
        return host, port


    try:
        secrets = boto3.client("secretsmanager", region_name="eu-central-1")
        secret_value = secrets.get_secret_value(SecretId="vpn/redis/host")
        data = json.loads(secret_value["SecretString"])
        return data["host"], data["port"]
    except Exception as e:
        # Fallback to localhost if secret not found
        print(f"Error getting Redis credentials from AWS Secrets Manager: {str(e)}")
        return "localhost", 6379

host, port = get_redis_credentials()

r = redis.Redis(
    host=host,
    port=port,
    db=0,
    decode_responses=True
)
