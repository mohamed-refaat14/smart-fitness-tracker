
# Smart Fitness Tracker

A web application for tracking fitness activities, nutrition, and personal goals.

## Run with Docker

### Requirements
- Docker Desktop installed and running.

### Build the Docker image

```bash
docker build -t smart-fitness-tracker .
```

### Run using Docker Compose

```bash
docker compose up -d --build
```

### Open the application

Visit:

http://localhost:5000

### Stop the application

```bash
docker compose down
```

### View application logs

```bash
docker compose logs -f
```

## Run locally

Install dependencies:

```bash
uv sync
```

Start the application:

```bash
uv run flask --app run:app run --debug
```
