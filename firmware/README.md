# CH552E firmware prototype

Actually compiled with Arduino CLI 1.6.0, CH55xDuino 0.0.26 and its pinned SDCC build. No physical board has been flashed or tested.

```sh
arduino-cli core update-index --additional-urls https://raw.githubusercontent.com/DeqingSun/ch55xduino/ch55xduino/package_ch55xduino_mcs51_index.json
arduino-cli core install CH55xDuino:mcs51@0.0.26 --additional-urls https://raw.githubusercontent.com/DeqingSun/ch55xduino/ch55xduino/package_ch55xduino_mcs51_index.json
./firmware/build.sh
# After bench approval, bridge TP7 to TP1 during USB insertion, remove bridge,
# then use the board's actual enumerated port:
arduino-cli upload --fqbn CH55xDuino:mcs51:ch552:clock=24internal,usb_settings=usbcdc,upload_method=usb,bootloader_pin=p36 --port PORT --input-dir output/firmware firmware/controller
```

The Cloud run used a private temporary Arduino CLI configuration selecting the inherited network proxy. No proxy credentials are committed. Configure your CLI network.proxy if its downloader cannot use your environment's proxy.

P1.4 is DOUT (physical 1); P1.5 is PD_SCK (physical 2). The 25-pulse read disables interrupts only while SCK is high; USB interrupts can extend LOW. The high pulse includes a 1 us delay and direct pin operations. Scope the compiled target before claiming <50 us high at all operating conditions. Native C tests validate two's complement, not electrical timing. The first 400 ms of data are discarded. Acquisition proceeds when DOUT is ready, independent of host reads; one 192-byte TX slot bounds RAM, and skipped frames increment `dropped`. The native CDC TX path is used one character at a time and flushed at 63 bytes to avoid its blocking full-packet path. The default hardware strap is 10 SPS; 80 SPS is not enabled in this build.

On USB suspend the firmware raises SCK for 70 us, powers down the bridge/ADC and requests MCU sleep with USB wake. Resume restores SCK low and waits 400 ms for settling. Measure USB suspend/resume, actual current and inrush: these have not been verified electrically. CH55xDuino's default configuration descriptor requests 200 mA after enumeration; initial unconfigured load must remain <100 mA. No self-powered source is supported.

This development build retains CH55xDuino's allocated development VID/PID 1209:c550 and upstream descriptors. It does not assert an exclusive commercial USB identity. Obtain an appropriate identity and review descriptor licensing/allocation before shipping. Device info explicitly reports serial=null; the default serial descriptor must not be treated as unique. Bootloader factory presence, recovery pin configuration and initial flashing are unverified hardware gates. Core source/license: [CH55xDuino](https://github.com/DeqingSun/ch55xduino), LGPL-2.1; linked dependency is installed, not copied into this repository. Firmware remains a development artifact, with no release or registry publication.

Final local build: **8,083 bytes flash / 14,336 available; 386 bytes global RAM / 876 available**, leaving 490 bytes of that RAM region for locals. Inspect stack/iRAM usage and dynamic behavior on the target before release. The generated HEX is committed in output/firmware only because this exact source was compiled successfully. `firmware/validation.json` records source/HEX hashes and tool versions.

`tests/run-firmware-tests.sh` runs the actual shared sign-extension function, the actual 25-pulse read loop with simulated GPIO/interrupt assertions, and the actual bounded line parser (fragmented, CRLF, unknown, overlong, NUL and non-ASCII input). These tests do not measure MCU instruction timing. The host reports malformed/partial nonempty frames; blank lines are ignored for connection resynchronization within one overall read deadline.

The accompanying `LICENSE-CH55xDuino.txt` is the unmodified LGPL 2.1 text from the pinned upstream tag. The HEX links Deqing Sun's CH55xDuino core (including its Arduino-derived routines); the exact corresponding core source is [tag 0.0.26](https://github.com/DeqingSun/ch55xduino/tree/0.0.26/ch55xduino/ch55x). The build commands above install that source and allow rebuilding/relinking the application against a modified core. Retain this notice, upstream copyright notices and license when redistributing the development HEX.
