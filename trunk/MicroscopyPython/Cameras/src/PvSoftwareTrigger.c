#include <stdlib.h>
#include <PvApi.h>
#include <PvRegIo.h>

tPvErr __cdecl PvSoftwareTrigger(tPvHandle Camera)
{
  unsigned long Address = 0x13160;  // SoftwareTrigger register @
  unsigned long Value = 0x01;       // bit[0]: Software FrameStart trigger status
  tPvErr Err;

  // wait for Software FrameStart trigger ready
  while(Value)
  {
    Err = PvRegisterRead(Camera, 1, &Address, &Value, NULL);
    if(Err)
      return Err;
    Value &= 0x01;
  }

  return PvCommandRun(Camera, "FrameStartTriggerSoftware");
}
