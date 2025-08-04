# Flask Microservice for AWS SQS

This is a Flask microservice that accepts user requests and forwards them to AWS SQS. It provides a simple web interface for users to submit their email address, which is then sent to an AWS SQS queue.

## Features

- Web interface for submitting email addresses
- Integration with AWS SQS
- Logging of all operations
- Download endpoint for retrieving generated certificates
- Docker support for easy deployment

## Prerequisites

- Docker and Docker Compose
- AWS account with SQS queue set up
- AWS credentials with permissions to access SQS

## Configuration

The application uses AWS Secrets Manager to retrieve configuration. You need to set up a secret with the following keys:

- `sqs_url`: The URL of your SQS queue
- `aws_access_key_id`: Your AWS access key ID
- `aws_secret_access_key`: Your AWS secret access key

## Running the Application

### Using Docker Compose

1. Clone the repository
2. Build and start the containers:

```bash
docker-compose up -d
```

3. Access the application at http://localhost:5000

### Running Tests

```bash
python -m unittest discover tests
```

## Project Structure

- `app.py`: Main application entry point
- `router.py`: Route definitions
- `views.py`: View functions
- `sqs_service.py`: SQS service for sending messages to AWS SQS
- `secrets.py`: Secret management for AWS credentials
- `templates/index.html`: HTML template for the web interface
- `tests/`: Unit tests
- `Dockerfile`: Docker configuration
- `docker-compose.yml`: Docker Compose configuration

## Logging

Logs are stored in the `logs` directory. The application logs all operations, including:

- Application startup
- Requests to endpoints
- SQS operations
- Errors

## License

This project is licensed under the MIT License - see the LICENSE file for details.