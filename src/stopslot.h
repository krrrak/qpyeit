#ifndef STOPSLOT_H
#define STOPSLOT_H

#include <QObject>
#include <string>
#include <QtQuick>
#include <Qprocess>
#include "startslot.h"

class stopSlot : public QObject
{
    Q_OBJECT
public:
    void init(startSlot*);
public Q_SLOTS:
    void slot_stop();
private:
    startSlot * startfunc = Q_NULLPTR;
};

#endif
