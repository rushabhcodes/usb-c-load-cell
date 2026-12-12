import json
import math
import tempfile
import unittest
from pathlib import Path
from loadcell import Calibration, Device, DeviceTimeout, Disconnected, ProtocolError, decode


def record(raw=10, seq=0, uptime=100, status="ok"):
    return (json.dumps(dict(v=1, type="sample", seq=seq, uptime_ms=uptime,
                            raw=raw, status=status, dropped=0)) + "\n").encode()

class Transport:
    def __init__(self, lines=()):
        self.lines = iter(lines)
        self.commands = []
        self.closed = False
    def read_until(self, *_):
        line = next(self.lines, b"")
        if isinstance(line, Exception):
            raise line
        return line
    def write(self, value):
        self.commands.append(value)
    def close(self):
        self.closed = True

class HostTests(unittest.TestCase):
    def test_open_resynchronization(self):
        device = Device("test", transport=Transport([b"\n", b"\r\n", record(-1)]))
        self.assertEqual(device.read()["raw"], -1)

    def test_signed_samples(self):
        for raw in [0, 8388607, -1, -8388608]:
            self.assertEqual(decode(record(raw))["raw"], raw)
    def test_invalid_frames(self):
        for line in [b"x\n", b"{}\n", b"\xff\n", b"x"*257+b"\n", record(True), record(8388608),
                     record(None), record(0, status="missing"), b'{"v":1,"v":1}\n', record()[:-1],
                     record().replace(b'"raw": 10', b'"raw": NaN')]:
            with self.subTest(line=line), self.assertRaises(ProtocolError):
                decode(line)
    def test_adc_timeout_is_not_zero(self):
        frame = decode(record(None, status="timeout"))
        self.assertIsNone(frame["raw"])
        device = Device("test", transport=Transport([record(None, status="timeout")]))
        with self.assertRaises(ProtocolError):
            device.average(2, 0)
    def test_calibration_reversed_orientation_and_negative_weight(self):
        cal = Calibration("fixture-a", 100).calibrate(-900, 10, "g")
        self.assertEqual(cal.counts_per_unit, -100)
        self.assertEqual(cal.weight(-400), 5)
        self.assertEqual(cal.weight(200), -1)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"cal.json"
            cal.save(path)
            self.assertEqual(Calibration.load(path, "fixture-a"), cal)
            with self.assertRaises(ValueError):
                Calibration.load(path, "fixture-b")
    def test_reject_bad_calibration(self):
        for reference in [0, -1, math.inf, math.nan, None, True]:
            with self.subTest(reference=reference), self.assertRaises(ValueError):
                Calibration("a", 0).calibrate(100, reference, "g")
        for factor in [0, math.nan, math.inf]:
            with self.assertRaises(ValueError):
                Calibration("a", 0, factor)
        with self.assertRaises(ValueError):
            Calibration("a", 100).calibrate(100, 1, "g")
        with self.assertRaises(ValueError):
            Calibration("a", 0).calibrate(10, 1, "stone")
    def test_settling_average(self):
        device = Device("test", transport=Transport([record(999), record(-10, 1, 200), record(10, 2, 300)]))
        mean, std = device.average(2, 1)
        self.assertEqual(mean, 0)
        self.assertAlmostEqual(std, math.sqrt(200))
    def test_reset_gap_and_wrap(self):
        frames = [record(seq=0xFFFFFFFF, uptime=0xFFFFFFF0), record(seq=0, uptime=10),
                  record(seq=2, uptime=110), record(seq=0, uptime=5)]
        stream = Device("test", transport=Transport(frames)).samples()
        a, b, c, d = [next(stream) for _ in frames]
        self.assertFalse(b["reset"])
        self.assertEqual(b["sequence_gap"], 0)
        self.assertEqual(c["sequence_gap"], 1)
        self.assertTrue(d["reset"])
    def test_timeout_disconnect_and_explicit_reconnect(self):
        transport = Transport([b"", OSError("unplugged")])
        device = Device("test", transport=transport)
        with self.assertRaises(DeviceTimeout): device.read()
        with self.assertRaises(Disconnected): device.read()
        device.reconnect(Transport([record(-1)]))
        self.assertTrue(transport.closed)
        self.assertEqual(device.read()["raw"], -1)
        device.send("info")
        self.assertEqual(device.serial.commands, [b"info\n"])
        with self.assertRaises(ValueError): device.send("unsafe")
    def test_gap_invalidates_averaging(self):
        device = Device("test", transport=Transport([record(seq=1), record(seq=3, uptime=300)]))
        with self.assertRaises(ProtocolError): device.average(2, 0)

if __name__ == "__main__":
    unittest.main()
