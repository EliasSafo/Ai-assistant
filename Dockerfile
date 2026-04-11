FROM python:3.12

WORKDIR /app

ENV POETRY_VERSION=1.8.2 \
    PYTHONPATH=/app/src


RUN apt-get update && apt-get install -y curl\
&& curl -sSL https://install.python-poetry.org | python3 - \
&& ln -s /root/.local/bin/poetry /usr/local/bin/poetry \
&& apt-get purge -y curl && apt-get clean


COPY pyproject.toml poetry.lock ./
RUN poetry config virtualenvs.create false \
&& poetry install --no-interaction --no-ansi --no-root

COPY src .
RUN poetry install --only-root
ENV PYTHONPATH=/app/src

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port","8000","--reload"]