# 1. Start from an image that already has Python installed
FROM python:3.13-slim

# 2. Work inside a folder called /app in the container
WORKDIR /app

# 3. Copy the list of libraries and install them
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy our code in
COPY app ./app

# 5. Say which port the app uses
EXPOSE 8000

# 6. The command to run when the container starts
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]