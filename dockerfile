FROM apache/airflow:latest

USER root
RUN apt-get update && \
    apt-get -y install git && \
    apt-get clean

USER airflow

# Install Python dependencies
RUN pip install --no-cache-dir \
    matplotlib==3.8.0 \
    pandas==2.1.1 \
    numpy==1.26.0

ENTRYPOINT ["/usr/bin/dumb-init", "--"]
CMD ["airflow", "standalone"]