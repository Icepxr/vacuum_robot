"""CRC-protected line protocol shared by Raspberry Pi and ESP32."""

from __future__ import annotations


def crc8(payload: bytes) -> int:
    """CRC-8, polynomial 0x07, initial value 0x00."""
    crc = 0
    for value in payload:
        crc ^= value
        for _ in range(8):
            crc = ((crc << 1) ^ 0x07) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF
    return crc


def encode(prefix: str, fields: list[object]) -> bytes:
    if prefix not in {"$", "#"}:
        raise ValueError("protocol prefix must be $ or #")
    text = ",".join(str(field) for field in fields)
    return f"{prefix}{text}*{crc8(text.encode('ascii')):02X}\n".encode("ascii")


def decode(line: bytes, expected_prefix: str = "#") -> list[str] | None:
    try:
        text = line.decode("ascii").strip()
        if not text.startswith(expected_prefix) or "*" not in text:
            return None
        payload, supplied = text[1:].rsplit("*", 1)
        if len(supplied) != 2 or int(supplied, 16) != crc8(payload.encode("ascii")):
            return None
        return payload.split(",")
    except (UnicodeDecodeError, ValueError):
        return None
