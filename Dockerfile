FROM python:3.10-slim

# Install system dependencies for Playwright + Chromium
RUN apt-get update && apt-get install -y \
    wget \
    libx11-6 libxcb1 libxcomposite1 libxdamage1 \
    libxext6 libxfixes3 libxrandr2 libnss3 \
    libglib2.0-0 libatk1.0-0 libatk-bridge2.0-0 \
    libgtk-3-0 libdrm2 libgbm1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright (Python)
RUN pip install playwright

# Install Chromium ONLY (safe for HuggingFace)
RUN playwright install chromium

COPY . .

EXPOSE 7860
ENV PORT=7860

CMD ["python", "app.py"]
