# Email Accepter Microservice Documentation

## Overview

The Email Accepter is a microservice that provides a web interface for users to submit their email addresses. It forwards these email addresses to an AWS SQS queue, which triggers the VPN configuration generation process. The service also provides an endpoint for users to download their generated VPN configurations.

## Architecture

The service consists of the following components:

1. **Flask Web Server**: Provides API endpoints and web interface
2. **SQS Client**: Sends messages to AWS SQS
3. **Redis Client**: Stores token-to-email mappings
4. **Web Interface**: Simple HTML form for email submission

## Service Interactions

The Email Accepter interacts with other microservices in the following ways:

1. **Config Generator Service**: 
   - Sends messages to the SQS queue that the Config Generator consumes
   - Uses the same Redis instance for token-to-email mapping

2. **Send Config Service**:
   - Forwards download requests to the Send Config service (currently implemented as a placeholder)
   - Uses the same Redis instance for token-to-email mapping

## Data Flow

1. User submits their email through the web interface
2. Email Accepter generates a unique token for the user
3. Email Accepter stores the token-to-email mapping in Redis
4. Email Accepter sends a message to SQS with the email
5. Email Accepter returns the token to the user in a cookie
6. User requests their configuration using the token
7. Email Accepter forwards the request to the Send Config service

## API Endpoints

### Web Interface
```
GET /
```
Returns the HTML form for email submission.

### Submit Email
```
POST /email
```
Submits an email address to the SQS queue.

Request body:
```json
{
  "email": "user@example.com"
}
```

Response:
```json
{
  "token": "unique-user-token"
}
```

### Download Configuration
```
GET /download?token=unique-user-token
```
Forwards the download request to the Send Config service.

## Configuration

The service uses AWS Secrets Manager to retrieve configuration. The secret should contain:

- `sqs_url`: The URL of the SQS queue
- `aws_access_key_id`: AWS access key ID
- `aws_secret_access_key`: AWS secret access key

For Redis configuration, the service uses either environment variables or AWS Secrets Manager:

- Environment variables:
  - `REDIS_HOST`: Redis host address
  - `REDIS_PORT`: Redis port

- AWS Secrets Manager (secret name: `vpn/redis/host`):
  - `host`: Redis host address
  - `port`: Redis port

## Dependencies

- AWS Services:
  - SQS: For sending messages
  - Secrets Manager: For retrieving configuration
  - ElastiCache (Redis): For token-to-email mapping

- Python Libraries:
  - Flask: Web framework
  - boto3: AWS SDK for Python
  - redis: Redis client

## Deployment

### Docker Compose Deployment

The service can be deployed using Docker Compose. See the README.md file for detailed deployment instructions.

### AWS EC2 Deployment with Auto-Scaling

For production deployment on AWS EC2 with auto-scaling:

1. Create an AMI with the application installed
2. Create a Launch Configuration using the AMI
3. Create an Auto Scaling Group using the Launch Configuration
4. Configure scaling policies based on CPU utilization or custom metrics
5. Set up an Application Load Balancer to distribute traffic

### Kubernetes Deployment

For deployment on a Kubernetes cluster:

1. Create a Kubernetes Deployment:
   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: email-accepter
   spec:
     replicas: 3
     selector:
       matchLabels:
         app: email-accepter
     template:
       metadata:
         labels:
           app: email-accepter
       spec:
         containers:
         - name: email-accepter
           image: email-accepter:latest
           ports:
           - containerPort: 5000
           resources:
             limits:
               cpu: "0.5"
               memory: "512Mi"
             requests:
               cpu: "0.2"
               memory: "256Mi"
           livenessProbe:
             httpGet:
               path: /
               port: 5000
             initialDelaySeconds: 30
             periodSeconds: 10
   ```

2. Create a Kubernetes Service:
   ```yaml
   apiVersion: v1
   kind: Service
   metadata:
     name: email-accepter
   spec:
     selector:
       app: email-accepter
     ports:
     - port: 80
       targetPort: 5000
     type: LoadBalancer  # Using LoadBalancer type since this service needs to be publicly accessible
   ```

3. Create a Horizontal Pod Autoscaler:
   ```yaml
   apiVersion: autoscaling/v2
   kind: HorizontalPodAutoscaler
   metadata:
     name: email-accepter
   spec:
     scaleTargetRef:
       apiVersion: apps/v1
       kind: Deployment
       name: email-accepter
     minReplicas: 3
     maxReplicas: 10
     metrics:
     - type: Resource
       resource:
         name: cpu
         target:
           type: Utilization
           averageUtilization: 70
   ```

## Known Issues

1. The `/download` endpoint currently does not actually forward requests to the Send Config service. It only returns a placeholder response. This needs to be implemented for proper service interaction.
