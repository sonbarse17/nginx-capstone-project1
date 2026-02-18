#!/bin/bash
# scripts/setup_ec2.sh
# Run this script on your EC2 instance (Ubuntu 22.04 LTS recommended)
# Usage: ./setup_ec2.sh

set -e

# 1. Update system packages
echo "Updating system..."
sudo apt-get update
sudo apt-get upgrade -y

# 2. Install Docker
echo "Installing Docker..."
sudo apt-get install -y ca-certificates curl gnupg lsb-release

# Add Docker's official GPG key
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Set up the repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# 3. Enable Docker and start service
sudo systemctl enable docker
sudo systemctl start docker

# 4. Add current user to docker group (avoid sudo for docker commands)
sudo usermod -aG docker $USER

# 5. Verify installation
echo "Docker version:"
docker --version
echo "Docker Compose version:"
docker compose version

echo "Setup complete! Please log out and log back in for group changes to take effect."
