#ifndef PARAMCOLLECTOR_H
#define PARAMCOLLECTOR_H

#include <QObject>

class ParamCollector : public QObject {
  Q_OBJECT
public:
  int y;

public Q_SLOTS:
  void nulldef();
};

#endif // PARAMCOLLECTOR_H
