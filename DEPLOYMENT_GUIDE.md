# Atlantic Wizard - AWS EC2 Ubuntu Deployment Guide

Complete step-by-step guide to deploy Atlantic Wizard on AWS EC2 Ubuntu with Gunicorn and Nginx.

**Domain**: https://atlanticweizard.dpdns.org/

---

## Prerequisites

- AWS Account
- Domain configured (atlanticweizard.dpdns.org pointing to your EC2 IP)
- SSH key pair (.pem file)

---

## Step 1: Launch EC2 Instance

### 1.1 Create Instance in AWS Console

1. Go to AWS Console → EC2 → Launch Instance
2. **Name**: `atlantic-wizard-server`
3. **AMI**: Ubuntu Server 24.04 LTS (or 22.04 LTS)
4. **Instance Type**: `t2.micro` (free tier) or `t3.small` for better performance
5. **Key Pair**: Create new or select existing (.pem file)
6. **Network Settings** - Create Security Group with these rules:

| Type  | Port | Source    | Description |
|-------|------|-----------|-------------|
| SSH   | 22   | Your IP   | SSH Access  |
| HTTP  | 80   | 0.0.0.0/0 | Web Traffic |
| HTTPS | 443  | 0.0.0.0/0 | SSL Traffic |

7. **Storage**: 20 GB gp3
8. Click **Launch Instance**

### 1.2 Connect to Your Instance

```bash
# Set permissions on your key file
chmod 400 your-key.pem

# Connect via SSH (replace with your EC2 public IP)
ssh -i your-key.pem ubuntu@YOUR_EC2_PUBLIC_IP
```

---

## Step 2: Update System & Install Dependencies

Run these commands on your EC2 instance:

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python, pip, venv, nginx, and git
sudo apt install python3 python3-pip python3-venv nginx git -y

# Verify installations
python3 --version
nginx -v
```

---

## Step 3: Upload Project Files

### Option A: Using Git (Recommended)

```bash
# Navigate to home directory
cd /home/ubuntu

# Clone your repository
git clone https://github.com/YOUR_USERNAME/atlantic-wizard.git

# Navigate to project
cd atlantic-wizard
```

### Option B: Using SCP/RSYNC (From Your Local Machine)

```bash
# From your local machine, upload the project folder
rsync -Pav -e "ssh -i your-key.pem" ./atlantic-wizard ubuntu@YOUR_EC2_PUBLIC_IP:/home/ubuntu/

# Or using SCP
scp -i your-key.pem -r ./atlantic-wizard ubuntu@YOUR_EC2_PUBLIC_IP:/home/ubuntu/
```

### Option C: Download from Replit

```bash
# On EC2, download your Replit project as ZIP and extract
cd /home/ubuntu
wget YOUR_REPLIT_DOWNLOAD_LINK -O atlantic-wizard.zip
unzip atlantic-wizard.zip
mv YOUR_EXTRACTED_FOLDER atlantic-wizard
```

---

## Step 4: Setup Python Virtual Environment

```bash
# Navigate to project directory
cd /home/ubuntu/atlantic-wizard

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install project dependencies
pip install -r requirements.txt

# Install Gunicorn (production WSGI server)
pip install gunicorn
```

---

## Step 5: Configure Environment Variables

```bash
# Create environment file
nano /home/ubuntu/atlantic-wizard/.env
```

Add these variables:

```env
SESSION_SECRET=your-strong-secret-key-here
PAYU_MERCHANT_KEY=your-payu-merchant-key
PAYU_MERCHANT_SALT=your-payu-merchant-salt
PAYU_MODE=LIVE
BASE_URL=https://atlanticweizard.dpdns.org
```

Save and exit (Ctrl+X, Y, Enter).

```bash
# Set proper permissions
chmod 600 /home/ubuntu/atlantic-wizard/.env
```

---

## Step 6: Create WSGI Entry Point

```bash
# Create wsgi.py file
nano /home/ubuntu/atlantic-wizard/wsgi.py
```

Add this content:

```python
from app import app

if __name__ == "__main__":
    app.run()
```

Save and exit.

### Test Gunicorn

```bash
# Activate venv if not already
source /home/ubuntu/atlantic-wizard/venv/bin/activate

# Test run (Ctrl+C to stop)
cd /home/ubuntu/atlantic-wizard
gunicorn --bind 0.0.0.0:8000 wsgi:app
```

Visit `http://YOUR_EC2_PUBLIC_IP:8000` to verify it works.

---

## Step 7: Create Systemd Service

This ensures your app starts automatically on server reboot.

```bash
# Create service file
sudo nano /etc/systemd/system/atlanticwizard.service
```

Add this content:

```ini
[Unit]
Description=Gunicorn instance to serve Atlantic Wizard
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/home/ubuntu/atlantic-wizard
Environment="PATH=/home/ubuntu/atlantic-wizard/venv/bin"
EnvironmentFile=/home/ubuntu/atlantic-wizard/.env
ExecStart=/home/ubuntu/atlantic-wizard/venv/bin/gunicorn --workers 3 --bind unix:atlanticwizard.sock -m 007 wsgi:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Save and exit.

### Start and Enable Service

```bash
# Reload systemd
sudo systemctl daemon-reload

# Start the service
sudo systemctl start atlanticwizard

# Enable auto-start on boot
sudo systemctl enable atlanticwizard

# Check status
sudo systemctl status atlanticwizard
```

You should see "active (running)" in green.

---

## Step 8: Configure Nginx Reverse Proxy

```bash
# Create Nginx config
sudo nano /etc/nginx/sites-available/atlanticwizard
```

Add this configuration:

```nginx
server {
    listen 80;
    server_name atlanticweizard.dpdns.org www.atlanticweizard.dpdns.org;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Main location
    location / {
        proxy_pass http://unix:/home/ubuntu/atlantic-wizard/atlanticwizard.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 300s;
        proxy_read_timeout 300s;
    }

    # Static files (for better performance)
    location /static/ {
        alias /home/ubuntu/atlantic-wizard/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # Favicon
    location /favicon.ico {
        alias /home/ubuntu/atlantic-wizard/static/favicon.ico;
        expires 30d;
    }
}
```

Save and exit.

### Enable Site and Restart Nginx

```bash
# Create symbolic link to enable site
sudo ln -s /etc/nginx/sites-available/atlanticwizard /etc/nginx/sites-enabled/

# Remove default Nginx site
sudo rm /etc/nginx/sites-enabled/default

# Test Nginx configuration
sudo nginx -t

# If test passes, restart Nginx
sudo systemctl restart nginx

# Fix permissions for socket access
sudo chmod 755 /home/ubuntu
```

---

## Step 9: Configure DNS

Point your domain to your EC2 instance:

1. Go to your DNS provider (where atlanticweizard.dpdns.org is registered)
2. Create/Update **A Record**:
   - **Host**: `@` or leave blank
   - **Value**: Your EC2 Public IP (e.g., `52.xx.xx.xx`)
   - **TTL**: 300 (or Auto)

3. Create **CNAME Record** for www:
   - **Host**: `www`
   - **Value**: `atlanticweizard.dpdns.org`
   - **TTL**: 300

Wait 5-10 minutes for DNS propagation.

---

## Step 10: Install SSL Certificate (HTTPS)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Obtain and install SSL certificate
sudo certbot --nginx -d atlanticweizard.dpdns.org -d www.atlanticweizard.dpdns.org

# Follow the prompts:
# - Enter your email
# - Agree to terms
# - Choose whether to redirect HTTP to HTTPS (recommended: Yes)

# Test auto-renewal
sudo certbot renew --dry-run
```

Your site is now accessible via HTTPS!

---

## Step 11: Verify Deployment

1. Visit https://atlanticweizard.dpdns.org/
2. Test all pages:
   - Home page
   - Products page
   - Product detail pages
   - Checkout flow
   - Admin panel (/admin)

---

## Useful Commands Reference

### Service Management

```bash
# Check app status
sudo systemctl status atlanticwizard

# Restart app (after code changes)
sudo systemctl restart atlanticwizard

# Stop app
sudo systemctl stop atlanticwizard

# View app logs
sudo journalctl -u atlanticwizard -f

# View last 100 lines of logs
sudo journalctl -u atlanticwizard -n 100
```

### Nginx Management

```bash
# Check Nginx status
sudo systemctl status nginx

# Restart Nginx
sudo systemctl restart nginx

# Reload Nginx (for config changes)
sudo systemctl reload nginx

# Test Nginx config
sudo nginx -t

# View Nginx error logs
sudo tail -f /var/log/nginx/error.log

# View Nginx access logs
sudo tail -f /var/log/nginx/access.log
```

### Updating Your Application

```bash
# SSH into server
ssh -i your-key.pem ubuntu@YOUR_EC2_PUBLIC_IP

# Navigate to project
cd /home/ubuntu/atlantic-wizard

# Pull latest changes (if using Git)
git pull origin main

# Activate virtual environment
source venv/bin/activate

# Install any new dependencies
pip install -r requirements.txt

# Restart the application
sudo systemctl restart atlanticwizard
```

---

## Troubleshooting

### 502 Bad Gateway Error

```bash
# Check if Gunicorn is running
sudo systemctl status atlanticwizard

# Check for socket file
ls -la /home/ubuntu/atlantic-wizard/atlanticwizard.sock

# Fix permissions
sudo chmod 755 /home/ubuntu
sudo systemctl restart atlanticwizard
sudo systemctl restart nginx
```

### Application Not Starting

```bash
# Check detailed logs
sudo journalctl -u atlanticwizard -n 50 --no-pager

# Test manually
cd /home/ubuntu/atlantic-wizard
source venv/bin/activate
gunicorn --bind 0.0.0.0:8000 wsgi:app
```

### Database Issues

```bash
# Check if database exists
ls -la /home/ubuntu/atlantic-wizard/instance/

# If missing, the app will create it on first run
# Make sure the instance folder is writable
chmod 755 /home/ubuntu/atlantic-wizard/instance/
```

### SSL Certificate Issues

```bash
# Renew certificate manually
sudo certbot renew

# Check certificate status
sudo certbot certificates
```

---

## Security Recommendations

1. **Keep system updated**:
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

2. **Configure firewall**:
   ```bash
   sudo ufw allow 22
   sudo ufw allow 80
   sudo ufw allow 443
   sudo ufw enable
   ```

3. **Change admin password** in production

4. **Set strong SESSION_SECRET** in .env file

5. **Enable automatic security updates**:
   ```bash
   sudo apt install unattended-upgrades
   sudo dpkg-reconfigure unattended-upgrades
   ```

---

## Architecture Overview

```
                    Internet
                       │
                       ▼
              ┌────────────────┐
              │   DNS Server   │
              │ (dpdns.org)    │
              └───────┬────────┘
                      │
                      ▼
              ┌────────────────┐
              │   AWS EC2      │
              │   Ubuntu       │
              └───────┬────────┘
                      │
              ┌───────▼────────┐
              │     Nginx      │
              │  (Port 80/443) │
              │  Reverse Proxy │
              └───────┬────────┘
                      │
              ┌───────▼────────┐
              │   Unix Socket  │
              │ atlanticwizard │
              │     .sock      │
              └───────┬────────┘
                      │
              ┌───────▼────────┐
              │   Gunicorn     │
              │  (3 workers)   │
              │  WSGI Server   │
              └───────┬────────┘
                      │
              ┌───────▼────────┐
              │   Flask App    │
              │  (Atlantic     │
              │   Wizard)      │
              └───────┬────────┘
                      │
              ┌───────▼────────┐
              │    SQLite      │
              │   Database     │
              └────────────────┘
```

---

## Quick Deployment Checklist

- [ ] EC2 instance launched with Ubuntu
- [ ] Security group configured (ports 22, 80, 443)
- [ ] SSH connection working
- [ ] System updated and dependencies installed
- [ ] Project files uploaded
- [ ] Virtual environment created and dependencies installed
- [ ] wsgi.py created
- [ ] Systemd service created and running
- [ ] Nginx configured and running
- [ ] DNS pointing to EC2 IP
- [ ] SSL certificate installed
- [ ] Site accessible via HTTPS
- [ ] All features tested

---

**Congratulations!** Your Atlantic Wizard e-commerce site is now live at https://atlanticweizard.dpdns.org/
