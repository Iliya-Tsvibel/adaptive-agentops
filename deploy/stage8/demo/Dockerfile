FROM python:3.12.16-bookworm@sha256:4209fae09a3e20afd863e528bfddc235da5fd5977983e1996cd54cc9a72e6267
COPY .github/ci-requirements.txt /requirements.txt
RUN python -m pip --isolated install --index-url https://pypi.org/simple --disable-pip-version-check --no-compile --require-hashes --only-binary=:all: --target /opt/aao/deps -r /requirements.txt
COPY adaptive_agentops /opt/aao/adaptive_agentops
ENV PYTHONPATH=/opt/aao:/opt/aao/deps PYTHONDONTWRITEBYTECODE=1
USER 60101:60101
ENTRYPOINT ["python", "-m", "adaptive_agentops.compose_demo"]
