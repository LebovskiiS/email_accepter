from flask import jsonify, make_response
from sqs_service import SQSService
from app import app
from redis_client import redis_client


def email_to_sqs_view(email: str):
    sqs_service = SQSService.get_instance()

    try:
        app.logger.info(f"Sending email {email} to SQS")
        token = sqs_service.send(email)
        app.logger.info(f"Successfully sent email {email} to SQS, token: {token}")

        # Store user ID (token) and email in Redis
        app.logger.info(f"Storing user ID {token} and email {email} in Redis")
        redis_client.set(f"user:{token}", email)
        app.logger.info(f"Successfully stored user ID {token} and email {email} in Redis")

        # Create response with token in JSON
        response = make_response(jsonify({"token": token}))

        # Set token in cookie (secure, httpOnly for production)
        response.set_cookie('user_token', token, max_age=8640)  # expires in 24 hours

        return response
    except Exception as e:
        app.logger.error(f"Error processing email {email}: {str(e)}")
        return jsonify({"error": str(e)}), 500
