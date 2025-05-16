#include "stopslot.h"

void stopSlot::init(startSlot * ouside){
    startfunc = ouside;
}
void stopSlot::slot_stop(){
    startfunc->backend.terminate();

}
