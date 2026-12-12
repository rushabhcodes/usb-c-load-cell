#ifndef LOADCELL_HX711_READ_H
#define LOADCELL_HX711_READ_H
#include <stdbool.h>
#include "adc_math.h"
// Compile-time GPIO adapters avoid function-pointer overhead on the 8051.
static int32_t read_adc(void) {
  uint32_t value=0; uint8_t i; bool enabled;
  for (i=0; i<25; i++) {
    HX711_HIGH_BEGIN();
    HX711_DELAY();
    if (i<24) value=(value<<1) | HX711_SAMPLE();
    HX711_HIGH_END();
    HX711_DELAY();
  }
  return hx711_signed(value);
}
#endif
