FROM python:3.12-slim

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:0.9.11 /uv /bin/uv

# Copy project files
COPY pyproject.toml uv.lock .python-version config.json ./
COPY src ./src

# Install dependencies
RUN uv sync --frozen --no-dev

# Set environment variables
ENV PATH="/app/.venv/bin:$PATH"

# Expose port
EXPOSE 8025

# Run application
CMD ["fastapi", "run", "src/srvmntbackend/main.py"]
