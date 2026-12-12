# Host tools

```sh
python3 -m pip install -e ./host
loadcell list
loadcell info --port /dev/ttyACM0
loadcell stream --port /dev/ttyACM0 --csv > counts.csv
# Unload and settle the sensor, then capture tare (5 discarded + 20 averaged):
loadcell tare --port /dev/ttyACM0 --device-id fixture-01 --calibration fixture-01.json
# Place a known positive 100 g reference, let it settle, then calibrate:
loadcell calibrate --port /dev/ttyACM0 --device-id fixture-01 --calibration fixture-01.json --reference 100 --unit g
loadcell stream --port /dev/ttyACM0 --device-id fixture-01 --calibration fixture-01.json
```

Always select the port explicitly. Firmware V1 has no reliable unique serial; use a distinct host device label and keep its calibration file with that physical device. Never infer identity from the common development VID/PID. Tare replaces any previous factor; recalibrate after tare. Calibration accepts a signed scale factor for reversed sensor orientation, positive finite references only, and explicit g/kg/lb/N units. N means calibration against a known force, not automatic conversion from mass. No automatic unit or gravitational conversion occurs.

Mass/force = (raw - tare_offset) / counts_per_unit. Averaging reports count standard deviation and rejects saturation, ADC timeouts, resets and sequence gaps. Discard/average counts are configurable; the defaults consume approximately 2.5 s at nominal 10 SPS, following mechanical settling. Stability and measurement accuracy still need bench characterization. A disconnected bridge cannot always be identified from raw counts.

The library raises distinct ProtocolError, DeviceTimeout and Disconnected errors. Frames are bounded to 256 bytes and strict signed 24-bit integers. Streaming reports sequence gaps and reset detection (including valid 32-bit wrap). On unplug/replug, explicitly reconnect using the newly listed port and verify device identity; `Device.reconnect()` reopens the selected port and resets tracking. Automatic silent reconnection/calibration reassignment is intentionally absent. A malformed/partial frame is reported, not interpreted as zero. No device or serial hardware was connected during these tests.
