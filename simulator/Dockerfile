FROM python:3.11-slim

WORKDIR /app

# Install dependencies
RUN pip install paho-mqtt

# Copy simulator code
COPY simulator.py /app/

# Run simulator
CMD ["python", "simulator.py"]
