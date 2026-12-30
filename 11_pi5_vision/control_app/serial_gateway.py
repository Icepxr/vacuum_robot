"""Threaded UART gateway. Safe to run when the ESP32 is temporarily absent."""

from __future__ import annotations

import logging
import threading
import time
from dataclasses import asdict
from typing import Any

import serial

from .network_info import NetworkInfo, current_network
from .protocol import decode, encode

LOGGER = logging.getLogger(__name__)


class SerialGateway:
    def __init__(self, port: str, baud: int, web_port: int, interface: str) -> None:
        self.port = port
        self.baud = baud
        self.web_port = web_port
        self.interface = interface
        self._serial: serial.Serial | None = None
        self._write_lock = threading.Lock()
        self._state_lock = threading.Lock()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._sequence = 0
        self._last_rx = 0.0
        self._network = NetworkInfo("CONNECTING", "-", interface, "Campus WiFi", 0)
        self._telemetry: dict[str, Any] = {
            "drive": False,
            "left": 0,
            "right": 0,
            "suction": False,
            "brush": 0,
        }

    def start(self) -> None:
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="esp32-uart", daemon=True)
        self._thread.start()

    def close(self) -> None:
        self.stop_all()
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2)
        if self._serial:
            self._serial.close()

    def _next_sequence(self) -> int:
        with self._state_lock:
            self._sequence = (self._sequence + 1) % 2_000_000_000
            return self._sequence

    def _send(self, kind: str, *fields: object) -> bool:
        connection = self._serial
        if connection is None or not connection.is_open:
            return False
        packet = encode("$", [kind, self._next_sequence(), *fields])
        try:
            with self._write_lock:
                connection.write(packet)
            return True
        except serial.SerialException:
            return False

    def drive(self, left: int, right: int) -> bool:
        left = max(-100, min(100, int(left)))
        right = max(-100, min(100, int(right)))
        return self._send("D", left, right)

    def cleaning(self, suction: bool, brush: int) -> bool:
        return self._send("C", int(bool(suction)), max(0, min(100, int(brush))))

    def stop_all(self) -> bool:
        return self._send("X")

    def snapshot(self) -> dict[str, Any]:
        with self._state_lock:
            telemetry = dict(self._telemetry)
            network = asdict(self._network)
            last_rx = self._last_rx
        return {
            "serialConnected": self._serial is not None and self._serial.is_open,
            "espLink": bool(last_rx and time.monotonic() - last_rx < 1.5),
            "network": network,
            "telemetry": telemetry,
        }

    def _open(self) -> None:
        self._serial = serial.Serial(self.port, self.baud, timeout=0.05, write_timeout=0.2)
        LOGGER.info("ESP32 UART open: %s at %d", self.port, self.baud)

    def _read_packet(self) -> None:
        connection = self._serial
        if connection is None:
            return
        line = connection.readline()
        if not line:
            return
        fields = decode(line)
        if not fields:
            return  # Also discards ESP ROM boot text safely.
        with self._state_lock:
            self._last_rx = time.monotonic()
            if len(fields) == 7 and fields[0] == "T":
                self._telemetry = {
                    "drive": fields[2] == "1",
                    "left": int(fields[3]),
                    "right": int(fields[4]),
                    "suction": fields[5] == "1",
                    "brush": int(fields[6]),
                }

    def _announce_network(self) -> None:
        network = current_network(self.interface)
        with self._state_lock:
            self._network = network
        self._send(
            "N",
            network.status,
            network.address,
            self.web_port,
            network.rssi,
            network.label,
        )

    def _run(self) -> None:
        next_open = 0.0
        next_heartbeat = 0.0
        next_network = 0.0
        while not self._stop.is_set():
            now = time.monotonic()
            if self._serial is None or not self._serial.is_open:
                if now >= next_open:
                    try:
                        self._open()
                    except serial.SerialException as error:
                        LOGGER.warning("ESP32 UART unavailable: %s", error)
                        self._serial = None
                        next_open = now + 2.0
                time.sleep(0.05)
                continue
            try:
                self._read_packet()
                now = time.monotonic()
                if now >= next_heartbeat:
                    self._send("H")
                    next_heartbeat = now + 0.25
                if now >= next_network:
                    self._announce_network()
                    next_network = now + 2.0
            except (serial.SerialException, OSError, ValueError) as error:
                LOGGER.warning("ESP32 UART lost: %s", error)
                try:
                    self._serial.close()
                except serial.SerialException:
                    pass
                self._serial = None
                next_open = time.monotonic() + 1.0
