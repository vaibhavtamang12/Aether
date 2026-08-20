FROM python:3.12-slim
WORKDIR /app
COPY requirements/base.txt /tmp/base.txt
RUN pip install --no-cache-dir -r /tmp/base.txt streamlit
COPY dashboards /app/dashboards
COPY data /app/data
CMD ["streamlit", "run", "dashboards/app.py", "--server.address=0.0.0.0"]
