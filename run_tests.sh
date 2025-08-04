#!/bin/bash

# Set testing environment variables
export TESTING=True
export REDIS_HOST=localhost
export REDIS_PORT=6379

# Run the tests
python -m unittest discover tests

# Check if the tests passed
if [ $? -eq 0 ]; then
    echo "All tests passed!"
    exit 0
else
    echo "Tests failed!"
    exit 1
fi
