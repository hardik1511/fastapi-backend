# 1. Start from a lightweight Python image
FROM python:3.10-slim

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Copy the requirements file first (for caching)
COPY requirements.txt .

# 4. Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the rest of your application code
COPY . .

# 6. Command to run the app
# Note: We use "0.0.0.0" to allow external access
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]