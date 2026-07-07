#!/usr/bin/env bash
# One-click deploy script for a fresh Oracle Cloud (or any Ubuntu/RHEL) VM.
# Installs Docker if missing, sets up HTTPS via Caddy (automatic Let's
# Encrypt cert for a real domain, or a self-signed cert for LAN/intranet-only
# access), and starts everything with docker-compose.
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

# --- HTTPS setup -------------------------------------------------------
echo ""
echo "==> HTTPS setup"
echo "Do you have a real domain name pointing at this server's public IP?"
echo "  1) Yes - use it (Caddy will get a free Let's Encrypt certificate automatically)"
echo "  2) No  - this is a private/intranet server, use a self-signed certificate"
read -p "Choose [1/2]: " HTTPS_CHOICE

if [ "$HTTPS_CHOICE" = "1" ]; then
    read -p "Domain name (e.g. school.example.com): " DOMAIN_INPUT
    read -p "Email for Let's Encrypt renewal notices: " EMAIL_INPUT
    cp caddy/Caddyfile.domain caddy/Caddyfile
    echo "==> Using Let's Encrypt for $DOMAIN_INPUT"
else
    DOMAIN_INPUT=""
    EMAIL_INPUT=""
    cp caddy/Caddyfile.selfsigned caddy/Caddyfile
    echo "==> Using a self-signed certificate (fine for LAN/intranet access)."
    echo "    Each device will show a one-time browser trust warning."
fi

if [ ! -f ".env" ]; then
    echo "==> Generating .env"
    {
        echo "JWT_SECRET=$(openssl rand -hex 32)"
        echo "DOMAIN=$DOMAIN_INPUT"
        echo "ACME_EMAIL=$EMAIL_INPUT"
    } > .env
fi

echo "==> Opening firewall ports 80/443 (if ufw is active)..."
if command -v ufw &> /dev/null; then
    sudo ufw allow 80/tcp || true
    sudo ufw allow 443/tcp || true
fi

echo "==> Building and starting the containers (app + Caddy)..."
sudo docker compose up -d --build

echo ""
echo "==> Done."
if [ "$HTTPS_CHOICE" = "1" ]; then
    echo "==> The system should be reachable at https://$DOMAIN_INPUT"
    echo "    (Caddy needs port 80 briefly to complete the Let's Encrypt challenge.)"
else
    echo "==> The system should be reachable at https://<server-ip> (self-signed)"
    echo "    or http://<server-ip> if you'd rather skip the browser warning."
fi
echo "==> Remember to also open ports 80 and 443 in the Oracle Cloud Security"
echo "    List / Network Security Group for the VCN - the OS firewall alone"
echo "    is not enough on Oracle Cloud."
echo "==> Create your first admin account with:"
echo "    sudo docker compose exec app python seed.py admin@example.com yourpassword \"Admin Name\""
