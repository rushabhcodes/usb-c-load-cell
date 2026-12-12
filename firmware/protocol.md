# Protocol V1

USB CDC, 115200 setting (USB transport itself is not UART-rate limited), LF terminated UTF-8/ASCII. Host commands are literal `info\n`, `start\n`, `stop\n`, not JSON. CR before LF is accepted. Commands are <=15 bytes excluding terminator; overlong lines are drained to LF and get command_too_long. Unknown/empty commands get unknown_command; NUL and non-ASCII/control input get invalid_command. A blank output line on port open resynchronizes framing and is ignored by the host. One response/frame slot is bounded; command bytes remain in the bounded CDC RX buffer while a prior TX frame drains. A host that stops reading will see dropped samples, and may exceed RX capacity if it floods commands. Send one command and await its response before sending another.

All device records are JSON objects with v=1 and type. Sample fields are seq (uint32), uptime_ms (uint32), raw (signed 24-bit or null), status (ok/saturated/timeout), dropped (cumulative uint32 omitted samples). Saturation retains the rail count; timeout uses null and never means zero load. A nominal 1 s ready timeout is reported; sample cadence follows the HX711 conversion-ready signal. Startup settling data are read and discarded for >=400 ms. Example:

```json
{"v":1,"type":"sample","seq":42,"uptime_ms":4200,"raw":-123,"status":"ok","dropped":0}
{"v":1,"type":"info","fw":"0.1.0","hw":"V1","rate_sps":10,"serial":null}
{"v":1,"type":"ack","command":"stop"}
{"v":1,"type":"error","error":"unknown_command"}
```

Streams start enabled. `stop` disables transmission but ADC acquisition continues. `start` resumes transmission; sequence numbers count acquisition events, so intentional stops create gaps. No calibration is persisted in MCU flash. No guarantee of disconnected-sensor detection, nominal ADC accuracy, wall-clock timestamps or physical timing is implied.
