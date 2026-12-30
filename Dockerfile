# Образ для размещения на сервере
FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY flaskapp .
# программа работает от обычного пользователя, а не от root
USER nobody
# папка для служебных файлов, остальные папки закрыты для записи
ENV HOME=/tmp
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "wsgi:app"]
