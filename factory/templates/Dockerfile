FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git patch less \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
RUN git clone -q __REPO_URL__ . \
    && git checkout -q __BASE_COMMIT__ \
    && test "$(git rev-parse HEAD)" = "__BASE_COMMIT__" \
    && pip install -q -e . pytest==9.2.0
