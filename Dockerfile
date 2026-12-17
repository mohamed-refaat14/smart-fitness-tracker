
FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev --no-install-project

COPY . .

RUN mkdir -p /app/instance

EXPOSE 5000

CMD ["uv", "run", "--no-sync", "flask", "--app", "run:app", "run", "--host=0.0.0.0", "--port=5000"]
