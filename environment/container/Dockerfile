# Jupyter environment to run the notebooks of this repository.
# Build from the repository root (see environment/how-prepare-python-env-in-anywhere.md):
#   docker build -t understanding-the-python-ecosystem -f environment/container/Dockerfile .
FROM python:3.11-slim

ENV LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# System tools. Installed first, so this layer stays cached when the code changes.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       git \
       vim \
       tree \
       wget \
    && rm -rf /var/lib/apt/lists/*

# Jupyter (needed by the CMD below) and the libraries the notebooks use
RUN pip install --no-cache-dir notebook numpy pytest

# Jupyter Server configuration
COPY environment/jupyter_server_config.py /root/.jupyter/jupyter_server_config.py

WORKDIR /usr/src/app

# Project files last: changing a notebook does not rebuild the layers above
COPY . .

EXPOSE 8888

CMD ["jupyter", "notebook", "--ip=0.0.0.0", "--no-browser", "--allow-root"]
