# syntax=docker/dockerfile:1
FROM python:3.12-slim

# Run as a non-root user inside the container.
RUN useradd --create-home appuser
WORKDIR /app

COPY app.py .

USER appuser
EXPOSE 8000

# The app has no third-party dependencies, so the image stays small and
# there is no pip install step to cache or break.
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"

CMD ["python", "app.py"]
