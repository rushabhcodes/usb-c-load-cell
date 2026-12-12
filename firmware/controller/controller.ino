// Original application. CH55xDuino core supplies native USB CDC (LGPL-2.1).
#include <Arduino.h>
#include "command.h"
#define HX711_HIGH_BEGIN() do { enabled=EA; EA=0; P1_5=1; } while (0)
#define HX711_HIGH_END() do { P1_5=0; EA=enabled; } while (0)
#define HX711_SAMPLE() (P1_4 ? 1 : 0)
#define HX711_DELAY() delayMicroseconds(1)
#include "hx711_read.h"

extern volatile __bit UpPoint2BusyFlag;
extern __xdata uint8_t usbWritePointer;
static __xdata char tx[192];
static __xdata CommandParser parser;
static uint8_t tx_len, tx_pos;
static bool streaming = true, sleeping, host_open;
static uint32_t sequence, dropped, last_ready, settle_until;

static void text(const char *s) {
  while (*s && tx_len < sizeof(tx)-1) tx[tx_len++] = *s++;
}
static void number(uint32_t n) {
  char digits[10]; uint8_t i=0;
  do { digits[i++] = '0' + n%10; n/=10; } while (n && i<10);
  while (i) tx[tx_len++] = digits[--i];
}
static void finish(void) { text("}\n"); tx_pos=0; }
static void reply(const char *s) {
  if (tx_pos < tx_len) return;
  tx_len=0; text(s); finish();
}
static void sample(int32_t raw, const char *status, bool valid, uint32_t now) {
  uint32_t seq=sequence++;
  if (!streaming) return;
  if (!USBSerial() || tx_pos<tx_len) { dropped++; return; }
  tx_len=0;
  text("{\"v\":1,\"type\":\"sample\",\"seq\":"); number(seq);
  text(",\"uptime_ms\":"); number(now); text(",\"raw\":");
  if (!valid) text("null");
  else { if (raw<0) {text("-"); number((uint32_t)(-raw));} else number(raw); }
  text(",\"status\":\""); text(status); text("\",\"dropped\":"); number(dropped); finish();
}
static void receive(void) {
  uint8_t budget=16, command;
  while (budget-- && USBSerial_available()) {
    command=command_byte(&parser,USBSerial_read());
    switch (command) {
      case CMD_NONE: break;
      case CMD_INFO: reply("{\"v\":1,\"type\":\"info\",\"fw\":\"0.1.0\",\"hw\":\"V1\",\"rate_sps\":10,\"serial\":null"); break;
      case CMD_START: streaming=true; reply("{\"v\":1,\"type\":\"ack\",\"command\":\"start\""); break;
      case CMD_STOP: streaming=false; reply("{\"v\":1,\"type\":\"ack\",\"command\":\"stop\""); break;
      case CMD_LONG: reply("{\"v\":1,\"type\":\"error\",\"error\":\"command_too_long\""); break;
      case CMD_INVALID: reply("{\"v\":1,\"type\":\"error\",\"error\":\"invalid_command\""); break;
      default: reply("{\"v\":1,\"type\":\"error\",\"error\":\"unknown_command\""); break;
    }
    if (command!=CMD_NONE) return; // one reply at a time
  }
}
void setup(void) {
  P1_5=0; // Set latch before push-pull; R5 holds low throughout reset.
  pinMode(15,OUTPUT); pinMode(14,INPUT);
  USB_C_CTRL=0; // P1.4/P1.5 are GPIO, not USB-C CC contacts.
  last_ready=millis(); settle_until=last_ready+400;
}
void loop(void) {
  uint32_t now=millis(); int32_t raw;
  if (USB_MIS_ST & bUMS_SUSPEND) {
    P1_5=1; delayMicroseconds(70); // HX711 powers down bridge regulator.
    SAFE_MOD=0x55; SAFE_MOD=0xAA; WAKE_CTRL=bWAK_BY_USB; PCON|=PD;
    SAFE_MOD=0x55; SAFE_MOD=0xAA; WAKE_CTRL=0; SAFE_MOD=0;
    P1_5=0; sleeping=true;
    return;
  }
  if (sleeping) { sleeping=false; last_ready=now; settle_until=now+400; }
  if (!USBSerial()) {
    host_open=false; tx_len=tx_pos=0; parser.length=0; parser.overflow=parser.invalid=false;
  } else if (!host_open) {
    host_open=true; tx[0]='\n'; tx_len=1; tx_pos=0; // Reframe after a reopened port.
  }
  // Backpressure cannot block acquisition: flush at 63 bytes, avoiding the
  // core's blocking 64-byte flush and wait-for-host path.
  if (USBSerial() && !UpPoint2BusyFlag) {
    if (tx_pos<tx_len && usbWritePointer<63) USBSerial_write(tx[tx_pos++]);
    if (usbWritePointer>=63 || (tx_pos==tx_len && usbWritePointer)) USBSerial_flush();
  }
  if (tx_pos==tx_len) receive(); // Leave one bounded reply/sample slot.
  if (!P1_4) {
    delayMicroseconds(1); raw=read_adc(); last_ready=now;
    if ((int32_t)(now-settle_until)>=0)
      sample(raw,raw==8388607L || raw==(-8388607L-1) ? "saturated" : "ok",true,now);
  } else if ((uint32_t)(now-last_ready)>=1000) {
    last_ready=now; sample(0,"timeout",false,now);
  }
}
