FROM kalilinux/kali-last-release

# Avoiding interactive prompts and fixing potential keyring issues
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update --fix-missing && \
    apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    nmap \
    curl \
    iputils-ping \
    net-tools \
    dnsutils \
    iproute2 \
    nikto \
    hydra \
    john \
    dirb \
    gobuster \
    wget \
    git \
    nano \
    && rm -rf /var/lib/apt/lists/*

# Set up a workspace
WORKDIR /workspace

# Install the ollama python library (to communicate with host's Ollama)
RUN python3 -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install ollama requests

# Copy the agent script into the container
COPY auto_agent_docker.py /workspace/auto_agent.py

# Default command to keep container alive
CMD ["tail", "-f", "/dev/null"]
