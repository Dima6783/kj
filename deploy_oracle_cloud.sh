#!/usr/bin/env bash
# One-click deploy script for a fresh Oracle Cloud (or any Ubuntu/RHEL) VM.
# Installs Docker if missing, builds the image, and runs it with docker-compose.
#
# Usage on the server:
#   scp -r academic_system user@server_ip:~/
#   ssh user@server_ip
#   cd academic_system && chmod +x deploy_oracle_cloud.sh && ./deploy_oracle_cloud.sh
set -e

cd "$(dirname "$0")"

if ! command -v docker &> /dev/null; then
    echo "==> Docker not found. Installing Docker..."
    if [ -f /etc/debian_version ]; then
        sudo apt-get update
        sudo apt-get install -y ca-certificates curl gnupg
        sudo install -m 0755 -d /etc/apt/keyrings
        curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
        echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
        sudo apt-get update
        sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
    elif [ -f /etc/redhat-release ]; then
        sudo dnf -y install dnf-plugins-core
        sudo dnf config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
        sudo dnf install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
        sudo systemctl enable --now docker
    else
        echo "Unsupported OS for auto-install. Please install Docker manually."
        exit 1
    fi
fi

if [ ! -f ".env" ]; then
    echo "==> Generating a random JWT secret into .env"
    echo "JWT_SECRET=$(openssl rand -hex 32)" > .env
fi

echo "==> Opening firewall port 8000 (if ufw is active)..."
if command -v ufw &> /dev/null; then
    sudo ufw allow 8000/tcp || true
fi

echo "==> Building and starting the container..."
sudo docker compose up -d --build

echo ""
echo "==> Done. The system should be reachable at http://<server-ip>:8000"
echo "==> Remember to also open port 8000 in the Oracle Cloud Security List / NSG for the VCN."
echo "==> Create your first admin account with:"
echo "    sudo docker compose exec app python seed.py admin@example.com yourpassword \"Admin Name\""
