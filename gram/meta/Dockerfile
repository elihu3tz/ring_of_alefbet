# SPDX-License-Identifier: Apache-2.0
# els environment for the meta-repo: runs only on the checked-out repository (/github/workspace).
FROM python:3.12-slim
RUN pip install --no-cache-dir z3-solver==5.5.0.0 h5py==3.16.0 pyyaml==6.0.3 numpy==2.5.3 sympy==1.14.0
WORKDIR /github/workspace
ENTRYPOINT ["python3", "/github/workspace/meta/logstep.py"]
