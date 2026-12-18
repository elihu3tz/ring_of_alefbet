# The "els" environment: every GRAM layer runs inside this image, through PACKFILE.els.
FROM python:3.12-slim
RUN pip install --no-cache-dir z3-solver==5.5.0.0
ENTRYPOINT ["python3", "/github/workspace/PACKFILE.els"]
