FROM python:3.11-slim

WORKDIR /app

# Copy everything
COPY . .

# Install deps
RUN pip install --no-cache-dir -r requirements.txt

# Expose port
EXPOSE 8000

# Run using gunicorn (better than flask dev server)
CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:8000", "webapp.app:app"]