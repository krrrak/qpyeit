#ifndef STARTSLOT_H
#define STARTSLOT_H

#include <QObject>
#include <string>
#include "argumentspage.h"
#include <QtQuick>
#include <Qprocess>

class startSlot : public QObject
{
    Q_OBJECT
public:
    QProcess backend;
    QStringList qarguments;
    void init(QObject *);
public Q_SLOTS:
    void slot_start();

private:
    argumentsPage *currentpage;
    std::string arguments = "";
    QObject *swipeView = Q_NULLPTR;
    QObject *rootObject = Q_NULLPTR;
};

#endif
