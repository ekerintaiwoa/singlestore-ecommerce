FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y build-essential gcc libpq-dev --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# THIS WAS ADDED: Fix the working directory so Python can find ecommerce.wsgi
WORKDIR /app/ecommerce

ENV DJANGO_SETTINGS_MODULE=ecommerce.settings

# Collect static files (if any). Don't fail the build if collection isn't necessary.
RUN python manage.py collectstatic --noinput || true

EXPOSE 8000
# THIS WAS ADDED: Use $PORT instead of hardcoding 8000
CMD gunicorn ecommerce.wsgi:application --bind 0.0.0.0:$PORT --workers 3
