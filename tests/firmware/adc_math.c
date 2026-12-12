#include <assert.h>
#include "../../firmware/controller/adc_math.h"
int main(void) {
  assert(hx711_signed(0)==0);
  assert(hx711_signed(0x7FFFFF)==8388607);
  assert(hx711_signed(0xFFFFFF)==-1);
  assert(hx711_signed(0x800000)==(-8388607-1));
  assert(hx711_signed(0xFF800001)==-8388607);
}
