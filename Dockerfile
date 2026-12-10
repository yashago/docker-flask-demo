# 1. Downloads/uses the Python base image
# FROM python:3.15-slim

USER root

RUN apt-get update && \
    apt-get install -y iputils-ping && \
    rm -rf /var/lib/apt/lists/*

# 2. Creates and selects /app as a working directory inside the container
WORKDIR /app

# Declare the build argument (optional default value)
ARG APP_VERSION=1.0.1

# Persist it as a runtime environment variable so os.getenv() can read it
ENV APP_VERSION=${APP_VERSION}

# 3. Copy dependency file
COPY requirements.txt .

# 4. Install dependencies (Flask) during the build
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copies our Python application
COPY app.py .

# 6. Create the data dir (for api_calls.json) and a dedicated non-root user.
#    /app/data must exist in the image so a named volume mounted there
#    inherits appuser's ownership.
RUN mkdir -p /app/data \
    && useradd --create-home appuser \
    && chown -R appuser:appuser /app

# 7. Switch to non-oot user
USER appuser

# 8. Document the application port
EXPOSE 6000

# 9. Default startup command, starts Flask when the container runs
CMD ["python", "app.py"]


##Dockerfile for running tests with Volumes

# FROM python:3.15-slim
# WORKDIR /app
# COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt
# RUN mkdir -p /app/results
# COPY tests/ ./tests/
# CMD ["pytest", "tests", "-v"]
