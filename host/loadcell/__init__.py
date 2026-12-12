"""Bounded V1 decoding and host-side calibration."""
import json
import math
import time
from dataclasses import asdict, dataclass
from pathlib import Path

MAX_FRAME = 256
UNITS = {"g", "kg", "lb", "N"}

class ProtocolError(ValueError):
    pass

class DeviceTimeout(TimeoutError):
    pass

class Disconnected(ConnectionError):
    pass

def decode(line: bytes) -> dict:
    if len(line) > MAX_FRAME or not line.endswith(b"\n"):
        raise ProtocolError("Overlong or incomplete frame")
    try:
        def unique(pairs):
            obj = {}
            for key, value in pairs:
                if key in obj:
                    raise ValueError("duplicate field")
                obj[key] = value
            return obj
        frame = json.loads(line.decode("utf-8"), object_pairs_hook=unique,
                           parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite JSON")))
    except (ValueError, UnicodeError) as exc:
        raise ProtocolError("Invalid UTF-8/JSON frame") from exc
    if not isinstance(frame, dict) or type(frame.get("v")) is not int or frame["v"] != 1:
        raise ProtocolError("Unsupported protocol version")
    if frame.get("type") == "sample":
        for key in ("seq", "uptime_ms", "dropped"):
            if type(frame.get(key)) is not int or not 0 <= frame[key] <= 0xFFFFFFFF:
                raise ProtocolError(f"Invalid {key}")
        status, raw = frame.get("status"), frame.get("raw")
        if status not in {"ok", "saturated", "timeout"}:
            raise ProtocolError("Invalid sample status")
        if status == "timeout":
            if raw is not None:
                raise ProtocolError("Timeout raw must be null")
        elif type(raw) is not int or not -8388608 <= raw <= 8388607:
            raise ProtocolError("Raw count outside signed 24-bit range")
    elif frame.get("type") == "info":
        if not all(isinstance(frame.get(k), str) for k in ("fw", "hw")) or frame.get("rate_sps") not in (10, 80):
            raise ProtocolError("Invalid info record")
        if frame.get("serial") is not None and not isinstance(frame["serial"], str):
            raise ProtocolError("Invalid serial identity")
    elif frame.get("type") == "ack":
        if frame.get("command") not in {"start", "stop"}:
            raise ProtocolError("Invalid acknowledgement")
    elif frame.get("type") == "error":
        if not isinstance(frame.get("error"), str) or not 1 <= len(frame["error"]) <= 32:
            raise ProtocolError("Invalid error record")
    else:
        raise ProtocolError("Unknown record type")
    return frame

def finite(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return float(value)

@dataclass(frozen=True)
class Calibration:
    device_id: str
    tare_offset: float
    counts_per_unit: float | None = None
    unit: str = "g"

    def __post_init__(self):
        if not isinstance(self.device_id, str) or not self.device_id.strip() or not isinstance(self.unit, str) or self.unit not in UNITS:
            raise ValueError("Device identity and supported unit required")
        finite(self.tare_offset, "tare")
        if self.counts_per_unit is not None and finite(self.counts_per_unit, "scale") == 0:
            raise ValueError("Zero calibration span")

    def calibrate(self, loaded_raw, reference, unit):
        reference = finite(reference, "reference")
        if reference <= 0 or unit not in UNITS:
            raise ValueError("Positive reference and explicit supported unit required")
        span = finite(loaded_raw, "loaded raw") - self.tare_offset
        if span == 0:
            raise ValueError("Zero calibration span")
        return Calibration(self.device_id, self.tare_offset, span / reference, unit)

    def weight(self, raw):
        if self.counts_per_unit is None:
            raise ValueError("Calibrate before converting counts")
        return finite((finite(raw, "raw") - self.tare_offset) / self.counts_per_unit, "weight")

    def save(self, path):
        path = Path(path)
        temporary = path.with_name(path.name + ".tmp")
        temporary.write_text(json.dumps(asdict(self), allow_nan=False, indent=2) + "\n")
        temporary.replace(path)

    @classmethod
    def load(cls, path, device_id):
        data = json.loads(Path(path).read_text())
        if not isinstance(data, dict) or set(data) != {"device_id", "tare_offset", "counts_per_unit", "unit"}:
            raise ValueError("Invalid calibration file")
        calibration = cls(**data)
        if calibration.device_id != device_id:
            raise ValueError("Calibration belongs to another device")
        return calibration

class Device:
    def __init__(self, port, timeout=2.0, transport=None):
        if not port or timeout <= 0:
            raise ValueError("Explicit port and positive timeout required")
        import serial
        self.port, self.timeout = port, timeout
        self.serial = transport or serial.Serial(port, 115200, timeout=timeout, write_timeout=timeout)
        self.last_sequence = None
        self.last_uptime = None

    def close(self):
        self.serial.close()

    def reconnect(self, transport=None):
        """Explicitly reopen the selected port; caller must verify device identity."""
        self.close()
        self.__init__(self.port, self.timeout, transport)

    def send(self, command):
        if command not in {"info", "start", "stop"}:
            raise ValueError("Unsupported command")
        try:
            self.serial.write((command + "\n").encode())
        except OSError as exc:
            raise Disconnected(f"Write failed on {self.port}") from exc

    def read(self):
        deadline = time.monotonic() + self.timeout
        try:
            while True:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise DeviceTimeout(f"No frame from {self.port} within {self.timeout}s")
                self.serial.timeout = remaining
                line = self.serial.read_until(b"\n", MAX_FRAME + 1)
                if not line:
                    raise DeviceTimeout(f"No frame from {self.port} within {self.timeout}s")
                if line in (b"\n", b"\r\n"):
                    continue  # Firmware uses a blank line to resynchronize on open.
                return decode(line)
        except DeviceTimeout:
            raise
        except OSError as exc:
            raise Disconnected(f"Read failed on {self.port}") from exc
        finally:
            self.serial.timeout = self.timeout

    def samples(self):
        while True:
            frame = self.read()
            if frame["type"] == "error":
                raise ProtocolError(str(frame.get("error")))
            if frame["type"] != "sample":
                continue
            # A wrap of uint32 seq/uptime is normal; other backward jumps report reset.
            frame["reset"] = self.last_uptime is not None and ((frame["uptime_ms"] - self.last_uptime) & 0xFFFFFFFF) > 0x7FFFFFFF
            frame["sequence_gap"] = 0 if self.last_sequence is None or frame["reset"] else ((frame["seq"] - self.last_sequence - 1) & 0xFFFFFFFF)
            self.last_sequence, self.last_uptime = frame["seq"], frame["uptime_ms"]
            yield frame

    def average(self, count=20, discard=5):
        if not 2 <= count <= 10000 or not 0 <= discard <= 10000:
            raise ValueError("Invalid averaging count")
        values = []
        for frame in self.samples():
            if frame["reset"] or frame["sequence_gap"] or frame["status"] != "ok":
                raise ProtocolError("Unstable acquisition: reset, gap, timeout or saturation")
            if discard:
                discard -= 1
                continue
            values.append(frame["raw"])
            if len(values) == count:
                mean = sum(values) / count
                return mean, math.sqrt(sum((v - mean)**2 for v in values) / (count - 1))
