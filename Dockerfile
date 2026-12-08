FROM python:3.12-slim
RUN pip install --no-cache-dir opencv-python-headless==4.12.0.88 numpy==2.2.6 matplotlib==3.9.2
WORKDIR /work
ENV PYTHONDONTWRITEBYTECODE=1