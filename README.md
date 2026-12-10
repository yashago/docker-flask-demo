# docker-flask-demo

A small Flask REST API for QA students, packaged with Docker. It serves a read-only list of students from in-memory sample data, which makes it a simple target for practicing API testing and containerization.

## Tech stack

- Python 3.15
- Flask 3.1.2
- Docker

## API endpoints

| Method | Endpoint                 | Description                                   |
|--------|--------------------------|-----------------------------------------------|
| GET    | `/`                      | Welcome message and API version               |
| GET    | `/health`                | Health check, returns `{"status": "healthy"}` |
| GET    | `/students`              | List all students                             |
| GET    | `/students/<student_id>` | Get one student by ID (404 if not found)      |
| GET    | `/api-calls`             | Every API call logged so far                  |

Every request (except `/api-calls` itself) is appended to `data/api_calls.json`. Inside the container that is `/app/data/api_calls.json`. You can change the path with the `API_LOG_FILE` environment variable.

Example response from `GET /students/1`:

```json
{"id": 1, "name": "Alice", "course": "QA Automation"}
```

## Running with Docker

```bash
docker build -t docker-flask-demo .
docker run -p 5000:5000 docker-flask-demo
```

The API is then available at http://localhost:5000.

## Containers are ephemeral

A container's files live in its own writable layer. Stopping a container keeps that layer. **Removing** the container deletes it, so a new container from the same image starts clean. `api_calls.json` makes this visible: each entry records the `container` (its hostname, which is the container ID) that handled the request.

### Part 1: data disappears with the container

```bash
docker run -d --name demo -p 5000:5000 docker-flask-demo
curl localhost:5000/students
curl localhost:5000/students/99
curl localhost:5000/api-calls          # 2 entries

docker stop demo && docker start demo
curl localhost:5000/api-calls          # still 2 entries: stop is not remove

docker rm -f demo
docker run -d --name demo -p 5000:5000 docker-flask-demo
curl localhost:5000/api-calls          # []: new container, new writable layer
```

### Part 2: persist data with a volume

```bash
docker rm -f demo
docker run -d --name demo -p 5000:5000 -v api-data:/app/data docker-flask-demo
curl localhost:5000/students

docker rm -f demo
docker run -d --name demo -p 5000:5000 -v api-data:/app/data docker-flask-demo
curl localhost:5000/api-calls          # old entry survives, with the OLD container ID
```

The named volume `api-data` lives outside any container, so it outlives them. To see the file on your host instead, use a bind mount: `-v ${PWD}/data:/app/data`. On Linux hosts the container runs as a non-root user, so the host folder must be writable by that user's UID.

Clean up:

```bash
docker rm -f demo
docker volume rm api-data
```

## Running locally

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## Project structure

```
.
├── app.py            # Flask application and routes
├── requirements.txt  # Python dependencies
├── Dockerfile        # Container image definition
├── .dockerignore     # Files excluded from the Docker build context
└── data/             # api_calls.json is written here at runtime (git-ignored)
```
