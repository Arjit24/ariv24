#!/usr/bin/env bash
set -euo pipefail

log() { echo "[harden] $*"; }

# --- Argument & Root Checks ---
USERNAME="${1:?Usage: sudo bash $0 <username> \"<ssh public key>\"}"
SSH_PUB_KEY="${2:?Usage: sudo bash $0 <username> \"<ssh public key>\"}"

if [[ $EUID -ne 0 ]]; then
    echo "Error: This script must be run as root." >&2
    exit 1
fi

# --- System Update & Package Installation ---
log "Updating and upgrading system packages..."
export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get upgrade -y

PACKAGES=(ca-certificates curl gnupg ufw fail2ban unattended-upgrades git)
log "Installing required packages..."
apt-get install -y "${PACKAGES[@]}"

# --- User Creation & SSH Key Setup ---
log "Setting up user '$USERNAME'..."
if ! id "$USERNAME" &>/dev/null; then
    useradd -m -s /bin/bash "$USERNAME"
fi
usermod -aG sudo "$USERNAME"

SSH_DIR="/home/$USERNAME/.ssh"
AUTH_KEYS="$SSH_DIR/authorized_keys"
mkdir -p "$SSH_DIR"
chmod 700 "$SSH_DIR"
chown "$USERNAME:$USERNAME" "$SSH_DIR"

# Idempotent key addition
if [[ ! -f "$AUTH_KEYS" ]] || ! grep -qF "$SSH_PUB_KEY" "$AUTH_KEYS"; then
    echo "$SSH_PUB_KEY" >> "$AUTH_KEYS"
fi
chmod 600 "$AUTH_KEYS"
chown "$USERNAME:$USERNAME" "$AUTH_KEYS"

# --- Safety Check for SSH Hardening ---
log "Checking safety conditions for SSH hardening..."
if [[ ! -s "$AUTH_KEYS" ]]; then
    echo "Error: Refusing to disable password/root login. authorized_keys is empty or missing." >&2
    exit 1
fi

# --- SSH Hardening ---
log "Applying SSH hardening..."
mkdir -p /etc/ssh/sshd_config.d
cat > /etc/ssh/sshd_config.d/99-hardening.conf <<EOF
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
PubkeyAuthentication yes
EOF

log "Validating SSH configuration..."
if ! sshd -t; then
    rm -f /etc/ssh/sshd_config.d/99-hardening.conf
    echo "Error: SSH configuration validation failed; hardening file removed. Aborting." >&2
    exit 1
fi

# Handle service name (ssh vs sshd)
if systemctl list-unit-files ssh.service | grep -q '^ssh.service'; then
    SSH_SVC="ssh"
else
    SSH_SVC="sshd"
fi
systemctl restart "$SSH_SVC"

# --- UFW Configuration ---
log "Configuring UFW..."
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw allow 443/udp
ufw --force enable

# --- Fail2ban Configuration ---
log "Configuring Fail2ban..."
mkdir -p /etc/fail2ban/jail.d
cat > /etc/fail2ban/jail.d/sshd.local <<EOF
[sshd]
enabled = true
EOF
systemctl enable --now fail2ban

# --- Unattended Upgrades Configuration ---
log "Configuring Unattended Upgrades..."
cat > /etc/apt/apt.conf.d/20auto-upgrades <<EOF
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
EOF
systemctl enable --now unattended-upgrades

# --- Docker Engine & Compose Setup ---
log "Setting up Docker Engine..."
if docker compose version &>/dev/null; then
    log "Docker Compose already installed. Skipping."
else
    source /etc/os-release
    OS_ID="$ID"
    CODENAME="$VERSION_CODENAME"

    apt-get install -y ca-certificates curl gnupg
    install -m 0755 -d /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/$OS_ID/gpg | gpg --dearmor --yes -o /etc/apt/keyrings/docker.gpg
    chmod a+r /etc/apt/keyrings/docker.gpg

    echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/$OS_ID $CODENAME stable" > /etc/apt/sources.list.d/docker.list
    apt-get update -y
    apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
fi
usermod -aG docker "$USERNAME"

# --- Application Directory Setup ---
log "Creating /srv/ariv24..."
mkdir -p /srv/ariv24
chown "$USERNAME:$USERNAME" /srv/ariv24

# --- Summary ---
echo ""
echo "=========================================="
echo "  HARDENING COMPLETE"
echo "=========================================="
echo "Next steps:"
echo "1. Open a NEW terminal and log in as '$USERNAME' using your SSH key."
echo "2. Add a deploy key and clone: git clone git@github.com:Arjit24/ariv24.git /srv/ariv24 (see docs/DEPLOY.md)"
echo "3. Create .env from .env.prod.example: cp .env.prod.example .env"
echo "=========================================="
