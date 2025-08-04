from flask import Flask
import logging
import os
from logging.handlers import RotatingFileHandler

# Initialize Flask app
app = Flask(__name__)
app.config['STATIC_FOLDER'] = 'templates'

# Configure logging
if not os.path.exists('logs'):
    os.mkdir('logs')

file_handler = RotatingFileHandler('logs/app.log', maxBytes=10240, backupCount=10)
file_handler.setFormatter(logging.Formatter(
    '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
))
file_handler.setLevel(logging.INFO)

app.logger.addHandler(file_handler)
app.logger.setLevel(logging.INFO)
app.logger.info('Application startup')

# Import routes after app is created to avoid circular imports
from router import *

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
