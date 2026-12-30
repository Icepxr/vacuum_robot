from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from control_app.protocol import crc8, decode, encode


class ProtocolTests(unittest.TestCase):
    def test_known_crc(self) -> None:
        self.assertEqual(crc8(b"123456789"), 0xF4)

    def test_command_round_trip(self) -> None:
        packet = encode("$", ["D", 42, -25, 25])
        self.assertEqual(decode(packet, "$"), ["D", "42", "-25", "25"])

    def test_bad_crc_is_rejected(self) -> None:
        self.assertIsNone(decode(b"#T,1,0,0,0,0,0*00\n"))


if __name__ == "__main__":
    unittest.main()
