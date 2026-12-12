#!/usr/bin/env bash
set -euo pipefail
repo_dir="$(cd "$(dirname "$0")/.." && pwd)"
arduino-cli compile \
  --fqbn CH55xDuino:mcs51:ch552:clock=24internal,usb_settings=usbcdc,upload_method=usb,bootloader_pin=p36 \
  --output-dir "$repo_dir/output/firmware" "$repo_dir/firmware/controller"
