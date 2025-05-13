#include <KIconTheme>
#include <KLocalizedContext>
#include <KLocalizedString>
#include <QApplication>
#include <QProcess>
#include <QQmlApplicationEngine>
#include <QQuickStyle>
#include <QQuickView>
#include <QUrl>
#include <QVariantMap>
#include <QtQml>
#include <zmq.h>

int main(int argc, char *argv[]) {
  // ################################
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
  // ################################
  QQmlApplicationEngine engine;

  engine.rootContext()->setContextObject(new KLocalizedContext(&engine));
  engine.loadFromModule("org.EIT.GUI", "Main");

  if (engine.rootObjects().isEmpty()) {
    return -1;
  }

  return app.exec();
}
