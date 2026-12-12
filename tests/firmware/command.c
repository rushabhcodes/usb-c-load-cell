#include <assert.h>
#include "../../firmware/controller/command.h"
static CommandParser parser;
static unsigned line(const char *s) {
  unsigned result=CMD_NONE;
  while(*s) result=command_byte(&parser,*s++);
  return result;
}
int main(void) {
  unsigned i;
  assert(line("info\n")==CMD_INFO);
  assert(line("start\r\n")==CMD_START);
  assert(line("stop\n")==CMD_STOP);
  assert(line("\n")==CMD_UNKNOWN);
  assert(line("json\n")==CMD_UNKNOWN);
  assert(line("in")==CMD_NONE);
  assert(line("fo\n")==CMD_INFO);
  for(i=0;i<1000;i++) assert(command_byte(&parser,'x')==CMD_NONE);
  assert(parser.length==15);
  assert(command_byte(&parser,'\n')==CMD_LONG);
  assert(line("info\n")==CMD_INFO);
  command_byte(&parser,0); assert(line("info\n")==CMD_INVALID);
  command_byte(&parser,255); assert(line("\n")==CMD_INVALID);
}
