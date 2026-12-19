# Deployment & Scheduling (macOS & Oracle Cloud Ubuntu)

> **Security:** Never commit `.env`, `.ig_session.json`, `.eleven_session*.json`, `.eleven_chrome_profile*/`, or SSH private keys (`~/.ssh/*_oracle*`, `*.pem`, `*.key`) to the repository.

## 1. Oracle Cloud Ubuntu Server (`/opt/ww-reel-machine`)

The systemd unit [ww-reel-listener.service](ww-reel-listener.service) is preconfigured for an Ubuntu server (`User=ubuntu`, `WorkingDirectory=/opt/ww-reel-machine`) to keep the Telegram approval button listener (`reel.py listen`) running 24/7.

### Initial Server Setup
```bash
# On the Oracle Ubuntu server (connected via your local SSH key, never stored in git)
sudo mkdir -p /opt/ww-reel-machine && sudo chown ubuntu:ubuntu /opt/ww-reel-machine
git clone https://github.com/Sarveshmehta1504/ww-reel-machine.git /opt/ww-reel-machine
cd /opt/ww-reel-machine

# Python + system dependencies
sudo apt-get update && sudo apt-get install -y ffmpeg python3-pip
pip3 install -r requirements.txt

# Secrets (copy locally or fill on server; never commit)
cp .env.example .env
chmod 600 .env
nano .env
```

### Enable Telegram Listener & Daily Cron
```bash
sudo cp deploy/ww-reel-listener.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now ww-reel-listener
sudo systemctl status ww-reel-listener

# Add daily 04:00 job (Linux path)
(crontab -l 2>/dev/null; echo '0 4 * * * cd /opt/ww-reel-machine && /usr/bin/python3 reel.py daily --all >> logs/cron.log 2>&1') | crontab -
```

## 2. macOS Local Setup
```bash
./deploy/install_macos.sh
```
This installs the LaunchAgent `com.webwizard.reel-listener` and loads `crontab.txt`.
