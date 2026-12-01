FROM python:3.11.6-slim-bookworm
ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
RUN pip install --no-cache-dir numpy==2.4.2 scipy==1.17.0
WORKDIR /app
COPY . /tests/
RUN chmod 700 /tests
