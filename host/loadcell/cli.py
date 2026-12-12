import argparse
import csv
import json
import math
import sys
from . import Calibration, Device

def main():
    parser = argparse.ArgumentParser(description="USB-C load cell development tools")
    parser.add_argument("action", choices=["list", "info", "stream", "tare", "calibrate"])
    parser.add_argument("--port")
    parser.add_argument("--device-id", help="Unique host label; required for calibration when firmware serial is unavailable")
    parser.add_argument("--calibration", help="Host calibration JSON file")
    parser.add_argument("--reference", type=float)
    parser.add_argument("--unit", choices=["g", "kg", "lb", "N"], default="g")
    parser.add_argument("--count", type=int, default=20)
    parser.add_argument("--discard", type=int, default=5)
    parser.add_argument("--csv", action="store_true", help="Export stream to CSV on stdout")
    args = parser.parse_args()
    if args.action == "list":
        from serial.tools.list_ports import comports
        for port in sorted(comports(), key=lambda p: p.device):
            print(json.dumps({"port": port.device, "description": port.description,
                              "serial": port.serial_number, "vid": port.vid, "pid": port.pid}))
        return
    if not args.port:
        parser.error("--port is required; list devices first")
    if args.action in {"tare", "calibrate"} and not (args.device_id and args.calibration):
        parser.error("--device-id and --calibration are required to prevent cross-device calibration")
    if args.calibration and not args.device_id:
        parser.error("--device-id is required to load calibration")
    if args.action == "calibrate" and (args.reference is None or not math.isfinite(args.reference) or args.reference <= 0):
        parser.error("--reference must be positive and finite")
    device = None
    try:
        device = Device(args.port)
        if args.action == "info":
            device.send("info")
            for _ in range(30):
                frame = device.read()
                if frame["type"] == "info":
                    print(json.dumps(frame)); return
            raise TimeoutError("No info reply after 30 frames")
        device.send("start")
        if args.action in {"tare", "calibrate"}:
            mean, noise = device.average(args.count, args.discard)
            if args.action == "tare":
                cal = Calibration(args.device_id, mean, unit=args.unit)
            else:
                cal = Calibration.load(args.calibration, args.device_id).calibrate(mean, args.reference, args.unit)
            cal.save(args.calibration)
            print(json.dumps({"calibration": cal.__dict__, "samples": args.count, "raw_stddev": noise})); return
        cal = Calibration.load(args.calibration, args.device_id) if args.calibration else None
        writer = csv.writer(sys.stdout)
        if args.csv:
            writer.writerow(["seq", "uptime_ms", "raw", "status", "dropped", "reset", "sequence_gap", "weight", "unit"])
        for frame in device.samples():
            weight = cal.weight(frame["raw"]) if cal and frame["status"] == "ok" else None
            if args.csv:
                writer.writerow([frame[k] for k in ["seq", "uptime_ms", "raw", "status", "dropped", "reset", "sequence_gap"]] + [weight, cal.unit if cal else "counts"])
            else:
                if cal:
                    frame.update(weight=weight, unit=cal.unit)
                print(json.dumps(frame), flush=True)
    except KeyboardInterrupt:
        pass
    except (ValueError, OSError, ConnectionError, TimeoutError) as exc:
        parser.exit(1, f"loadcell: {exc}\n")
    finally:
        if device:
            device.close()

if __name__ == "__main__":
    main()
