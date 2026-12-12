#ifndef LOADCELL_ADC_MATH_H
#define LOADCELL_ADC_MATH_H
#include <stdint.h>
static int32_t hx711_signed(uint32_t bits) {
  bits &= 0xFFFFFFUL;
  return (bits & 0x800000UL) ? -(int32_t)(0x1000000UL - bits) : (int32_t)bits;
}
#endif
