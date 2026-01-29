FROM python:3.11-slim

# Install system deps for scraping and compression
RUN apt-get update && apt-get install -y \
    git \
    wget \
    zlib1g-dev \
    libxml2-dev \
    libxslt1-dev \
    && rm -rf /var/lib/apt/lists/*

# Install wikiteam3 and dependencies
RUN pip install --no-cache-dir wikiteam3

WORKDIR /app
COPY . /app

# Default to bash so we can run dumps interactively
CMD ["bash"]
