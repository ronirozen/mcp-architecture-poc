# Use a lightweight Python image
FROM python:3.11-slim

WORKDIR /app

# 1. Copy dependencies first (Caching layer)
COPY requirements.txt .

# 2. Install dependencies
# --no-cache-dir keeps the image small
RUN pip install --no-cache-dir -r requirements.txt

# 3. Copy source code
COPY . .

# 4. Run the app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]