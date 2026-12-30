"""Read the current Raspberry Pi network identity without external packages."""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass


@dataclass(frozen=True)
class NetworkInfo:
    status: str
    address: str
    interface: str
    label: str
    rssi: int


def _run(*command: str) -> str:
    try:
        return subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=2,
        ).stdout.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ""


def _wireless_label(interface: str) -> str:
    value = _run("iwgetid", interface, "--raw") or "Campus WiFi"
    # UART protocol is ASCII CSV. Keep the display label harmless and bounded.
    value = re.sub(r"[^A-Za-z0-9_. -]", "_", value).replace(",", " ").strip()
    return (value or "Campus WiFi")[:24]


def _wireless_rssi(interface: str) -> int:
    output = _run("iw", "dev", interface, "link")
    match = re.search(r"signal:\s*(-?\d+)\s*dBm", output)
    if match:
        return max(-127, min(0, int(match.group(1))))
    return 0


def current_network(preferred_interface: str = "wlan0") -> NetworkInfo:
    output = _run("ip", "-j", "-4", "address", "show", "up")
    try:
        interfaces = json.loads(output) if output else []
    except json.JSONDecodeError:
        interfaces = []

    candidates: list[tuple[int, str, str]] = []
    for interface in interfaces:
        name = str(interface.get("ifname", ""))
        if name == "lo" or name.startswith(("docker", "veth", "br-")):
            continue
        for address in interface.get("addr_info", []):
            local = str(address.get("local", ""))
            if address.get("family") == "inet" and not local.startswith("169.254."):
                priority = 0 if name == preferred_interface else 1
                candidates.append((priority, name, local))

    if not candidates:
        return NetworkInfo("CONNECTING", "-", preferred_interface, "Campus WiFi", 0)
    _, interface, address = sorted(candidates)[0]
    return NetworkInfo(
        "CONNECTED",
        address,
        interface,
        _wireless_label(interface) if interface.startswith("wl") else interface[:24],
        _wireless_rssi(interface) if interface.startswith("wl") else 0,
    )
