# syntax=docker/dockerfile:1

ARG PYTHON_VERSION=3.14
ARG NODE_VERSION=26

# Build wheels for all Python dependencies. python-ldap has no binary wheel,
# so the compiler and LDAP headers live only in this stage.
FROM python:${PYTHON_VERSION}-slim AS wheels
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        libldap-dev \
        libsasl2-dev \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt requirements-plugins.txt requirements-dev.txt /tmp/
RUN pip wheel --no-cache-dir --wheel-dir /wheels \
        -r /tmp/requirements.txt \
        -r /tmp/requirements-plugins.txt \
        -r /tmp/requirements-dev.txt

# django-compressor runs the CoffeeScript and LESS compilers for the inline
# scripts and the stylesheet used by the templates.
FROM node:${NODE_VERSION}-trixie-slim AS node-tools
RUN npm install --global --prefix /opt/node-tools \
        coffeescript@2.7.1 \
        less@4.9.1

FROM python:${PYTHON_VERSION}-slim AS base
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PATH=/opt/node-tools/bin:$PATH
# libldap and libsasl2 are needed at run time by python-ldap, libatomic and
# libstdc++ by node, ping by the ICMP check.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        iputils-ping \
        libatomic1 \
        libldap2 \
        libsasl2-2 \
        libstdc++6 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 1000 cabot \
    && install -d -o cabot -g cabot /code
COPY --from=node-tools /usr/local/bin/node /usr/local/bin/node
COPY --from=node-tools /opt/node-tools /opt/node-tools
WORKDIR /code
COPY requirements.txt requirements-plugins.txt ./
RUN --mount=type=bind,from=wheels,source=/wheels,target=/wheels \
    pip install --no-index --find-links=/wheels \
        -r requirements.txt -r requirements-plugins.txt
ENTRYPOINT ["./docker-entrypoint.sh"]

# Image for local development and for running the test suite.
FROM base AS dev
COPY requirements-dev.txt ./
RUN --mount=type=bind,from=wheels,source=/wheels,target=/wheels \
    pip install --no-index --find-links=/wheels -r requirements-dev.txt
COPY --chown=cabot:cabot . /code/
USER cabot

# Default target: the production image.
FROM base AS production
COPY --chown=cabot:cabot . /code/
USER cabot
# With DEBUG off, django-compressor only serves files compressed ahead of
# time (COMPRESS_OFFLINE), so build them here, as the PyPI releases did.
RUN DEBUG=false python manage.py collectstatic --noinput --verbosity 0 \
    && DEBUG=false python manage.py compress --verbosity 0
ENV PORT=5001
EXPOSE 5001
CMD ["sh", "-c", "exec gunicorn cabot.wsgi:application --config gunicorn.conf --bind 0.0.0.0:$PORT"]
