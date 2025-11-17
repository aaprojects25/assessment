FROM python:3.12-slim #basic debian linux image + pre-installed python

RUN apt-get update && \
    apt-get install -y --no-install-recommends iputils-ping traceroute && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /py-telemetry
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt
COPY py-telemetry.py .

CMD ["python3","/py-telemetry.py"]