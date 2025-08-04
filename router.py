from app import app
from flask import request, render_template, send_file, jsonify
from views import email_to_sqs_view
import os

@app.route('/', methods=['GET'])
def index():
    app.logger.info("Index page requested")
    return render_template('index.html')


@app.route('/email', methods=['POST'])
def email():
    app.logger.info("Email endpoint called")
    data = request.get_json()
    if not data:
        app.logger.warning("No JSON data in request")
        return {'error': 'No JSON data provided'}, 400

    email = data.get('email')
    if not email:
        app.logger.warning("Email is required but not provided")
        return {'error': 'Email is required'}, 400

    app.logger.info(f"Processing email request for: {email}")
    response = email_to_sqs_view(email)
    return response


@app.route('/download', methods=['GET'])
def download():
    token = request.args.get('token')
    if not token:
        app.logger.warning("Token is required but not provided")
        return {'error': 'Token is required'}, 400

    app.logger.info(f"Download requested with token: {token}")

    # This endpoint now just forwards the request to another microservice
    # that will retrieve the config from a bucket and send it to the user
    # with the same cookies

    # The actual implementation of forwarding to another microservice would go here
    # For now, we'll just log that the request would be forwarded
    app.logger.info(f"Request for config with token {token} would be forwarded to another microservice")

    # In a real implementation, you would use requests or another library to forward the request
    # including all cookies from the original request
    # Example (not implemented):
    # import requests
    # response = requests.get(f"http://config-service/download?token={token}", 
    #                        cookies=request.cookies)
    # return response.content, response.status_code, response.headers.items()

    # For now, return a placeholder response
    return jsonify({"status": "forwarding", "message": "Request would be forwarded to config service"})
