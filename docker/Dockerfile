FROM pytorch/pytorch:2.4.0-cuda12.1-cudnn9-runtime

WORKDIR /workspace

RUN pip install --no-cache-dir \
    typer \
    pyyaml \
    black \
    pytest

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml requirements.txt /workspace/

RUN pip install --no-cache-dir -e /workspace[dev]

WORKDIR /workspace

CMD ["torchcraft", "--help"]
