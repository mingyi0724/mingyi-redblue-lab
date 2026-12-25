#!/bin/sh
# Mingyi red/blue toolbox installer (Ubuntu official repos only).
# Usage: sudo sh install-tools.sh
set -eu
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends \
  nmap nikto sqlmap gobuster hydra john whatweb netcat-openbsd \
  dnsutils whois traceroute tcpdump \
  radare2 gdb binutils file xxd jq tshark mitmproxy binwalk \
  libimage-exiftool-perl strace ltrace checksec yara foremost \
  p7zip-full unzip basez apktool
echo "redblue tools installed"
