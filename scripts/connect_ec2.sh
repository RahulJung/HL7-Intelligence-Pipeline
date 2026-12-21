#!/bin/sh
# Run from your Mac after a tunnel closes. Keep this terminal open.
set -eu
host=${1:?Pass the current EC2 public IPv4 address}
key=${2:?Pass the SSH private key file as the second argument}
exec ssh -N -i "$key" -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 \
  -L 127.0.0.1:18000:127.0.0.1:8000 \
  -L 127.0.0.1:18501:127.0.0.1:8501 \
  -L 127.0.0.1:13000:127.0.0.1:3000 \
  -L 127.0.0.1:18502:127.0.0.1:8502 "ec2-user@$host"
