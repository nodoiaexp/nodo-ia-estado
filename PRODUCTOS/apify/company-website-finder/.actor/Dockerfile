FROM apify/actor-python:3.13
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
COPY data/index.sqlite ./data/index.sqlite
CMD ["python", "-m", "src"]
