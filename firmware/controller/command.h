#ifndef LOADCELL_COMMAND_H
#define LOADCELL_COMMAND_H
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
enum { CMD_NONE, CMD_INFO, CMD_START, CMD_STOP, CMD_UNKNOWN, CMD_LONG, CMD_INVALID };
typedef struct { char text[16]; uint8_t length; bool overflow, invalid; } CommandParser;
static uint8_t command_byte(CommandParser *p, uint8_t c) {
  uint8_t result;
  if (c=='\r') return CMD_NONE;
  if (c!='\n') {
    if (c<32 || c>126) p->invalid=true;
    else if (p->length<15 && !p->overflow) p->text[p->length++]=c;
    else p->overflow=true;
    return CMD_NONE;
  }
  p->text[p->length]=0;
  if (p->invalid) result=CMD_INVALID;
  else if (p->overflow) result=CMD_LONG;
  else if (!strcmp(p->text,"info")) result=CMD_INFO;
  else if (!strcmp(p->text,"start")) result=CMD_START;
  else if (!strcmp(p->text,"stop")) result=CMD_STOP;
  else result=CMD_UNKNOWN;
  p->length=0; p->overflow=false; p->invalid=false;
  return result;
}
#endif
