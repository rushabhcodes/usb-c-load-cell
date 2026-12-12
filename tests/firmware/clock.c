#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
static unsigned rises, falls, bits_read, delays;
static bool interrupts, high;
static uint32_t input_bits;
static void start_high(void) { assert(!high); interrupts=false; high=true; rises++; }
static void end_high(void) { assert(high && !interrupts); high=false; falls++; }
static unsigned sample_bit(void) { assert(high && !interrupts); return (input_bits>>(23-bits_read++))&1; }
static void delay_tick(void) { if(high) assert(!interrupts); delays++; }
#define HX711_HIGH_BEGIN() do { enabled=interrupts; start_high(); } while(0)
#define HX711_HIGH_END() do { end_high(); interrupts=enabled; } while(0)
#define HX711_SAMPLE() sample_bit()
#define HX711_DELAY() delay_tick()
#include "../../firmware/controller/hx711_read.h"
int main(void) {
  uint32_t inputs[]={0,0x7FFFFF,0xFFFFFF,0x800000};
  int32_t expected[]={0,8388607,-1,(-8388607-1)};
  unsigned i,j;
  for(i=0;i<4;i++) for(j=0;j<2;j++) {
    rises=falls=bits_read=delays=0; high=false; interrupts=j; input_bits=inputs[i];
    assert(read_adc()==expected[i]);
    assert(rises==25 && falls==25 && bits_read==24 && delays==50);
    assert(!high && interrupts==(bool)j);
  }
}
