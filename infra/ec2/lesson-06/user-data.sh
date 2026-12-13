#!/bin/bash
# Runs once, as root, on the instance's first boot (EC2 "user data").
# Installs nginx and serves a tiny page that shows which server and AZ answered.
set -euxo pipefail
dnf install -y nginx
set +x   # don't write the metadata token into /var/log/cloud-init-output.log
TOKEN=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 300")
meta() { curl -s -H "X-aws-ec2-metadata-token: $TOKEN" "http://169.254.169.254/latest/meta-data/$1"; }
cat > /usr/share/nginx/html/index.html <<HTML
<!doctype html><meta charset="utf-8"><title>FILTHY CASUAL lab server</title>
<h1>FILTHY CASUAL lab server</h1>
<p>Instance: $(meta instance-id) · AZ: $(meta placement/availability-zone) · Private IP: $(meta local-ipv4)</p>
HTML
set -x
systemctl enable --now nginx
