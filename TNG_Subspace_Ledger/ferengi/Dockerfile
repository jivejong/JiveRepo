# Built from the project root, because this service also serves console/index.html.
FROM python:3.14-slim AS build
COPY ferengi/requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.14-slim
COPY --from=build /install /usr/local
COPY ferengi/*.py /app/ferengi/
COPY console/index.html /app/console/
WORKDIR /app/ferengi
USER nobody
CMD ["python", "main.py"]
