# Airflow et le projet ont chacun leur environnement Python : leurs bibliothèques ne se gênent pas.
FROM apache/airflow:3.4.1-python3.12
USER root
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/* \
    && mkdir /opt/risque && chown airflow /opt/risque
USER airflow
COPY requirements-systeme.txt /tmp/
RUN python -m venv /opt/risque && /opt/risque/bin/pip install --no-cache-dir -r /tmp/requirements-systeme.txt
