#include <KIconTheme>
#include <KLocalizedContext>
#include <KLocalizedString>
#include <QApplication>
#include <QDebug>
#include <QQmlApplicationEngine>
#include <QQuickStyle>
#include <QQuickView>
#include <QUrl>
#include "argumentspage.h"
#include "buttonslots.h"

int main(int argc, char *argv[]) {
  /*---------------初始化QML---------------*/
  KIconTheme::initTheme();
  QApplication app(argc, argv);
  KLocalizedString::setApplicationDomain("tool");
  // QApplication::setOrganizationName(QStringLiteral("KDE"));
  // QApplication::setOrganizationDomain(QStringLiteral("kde.org"));
  QApplication::setApplicationName(QStringLiteral("GUI for EIT"));
  QApplication::setDesktopFileName(QStringLiteral("org.EIT.GUI"));
  QApplication::setStyle(QStringLiteral("breeze"));
  if (qEnvironmentVariableIsEmpty("QT_QUICK_CONTROLS_STYLE")) {
    QQuickStyle::setStyle(QStringLiteral("org.kde.desktop"));
  }
  QQmlApplicationEngine engine;

  engine.rootContext()->setContextObject(new KLocalizedContext(&engine));
  engine.loadFromModule("org.EIT.GUI", "Main");

  if (engine.rootObjects().isEmpty()) {
    return -1;
  }
  /*---------------END初始化QML---------------*/
  /*---------------初始化按钮-----------------*/
  QObject *rootObject = engine.rootObjects().first();
  buttonSlots buttonsfunc;
  buttonsfunc.init(rootObject);
  //连接开始成像按钮
  QObject *button_start = rootObject->findChild<QObject *>("start");
  QObject::connect(button_start,SIGNAL(signalstart()),&buttonsfunc,SLOT(slot_start()));
  //END连接开始成像按钮


  /*--------------END初始化按钮----------------*/

  return app.exec();
}
