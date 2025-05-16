#ifndef ARGUMENTSPAGE_H
#define ARGUMENTSPAGE_H

#include <QObject>
#include <string>
#include <QVariant>

class argumentsPage : public QObject
{
public:
    /**
    * 获取页面中所有Combox与Textfild内的参数
    */
    std::string valid_arguments();
private:
};

#endif
