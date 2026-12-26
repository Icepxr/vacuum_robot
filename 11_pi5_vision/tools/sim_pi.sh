#!/bin/bash
# เปิด Pi จำลองบน Mac/Linux · ครั้งแรกติดตั้งไลบรารีใน 11_pi5_vision/data/sim/venv (ต้องมีเน็ต)
set -e
cd "$(dirname "$0")/.."
V=data/sim/venv
if [ ! -f "$V/ready" ]; then
  echo "ติดตั้งครั้งแรก…"
  python3 -m venv "$V"
  "$V/bin/pip" install -q "fastapi==0.141.1" "uvicorn[standard]==0.52.4" "websockets==17.1" "pyserial==3.5"
  touch "$V/ready"
fi
PYTHONDONTWRITEBYTECODE=1 exec "$V/bin/python" tools/sim_pi.py
