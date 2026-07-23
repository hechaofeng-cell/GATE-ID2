FROM python:3.8-slim-bullseye

ARG BASE_COMMIT

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update \
    && apt-get install \
        --yes \
        --no-install-recommends \
        git \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/requests

RUN git clone https://github.com/psf/requests.git . \
    && git checkout --detach "${BASE_COMMIT}"

RUN python -m pip install --upgrade \
        pip \
        setuptools \
        wheel \
    && python -m pip install \
        pytest==7.4.4 \
        "urllib3<2" \
    && python -m pip install -e .

CMD ["python", "-m", "pytest", "--version"]