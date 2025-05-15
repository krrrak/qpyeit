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
#include <QDebug>

int main(int argc, char *argv[]) {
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
//###################################
  QObject* rootObject = engine.rootObjects().first();


  if (!rootObject) {
      qDebug() << "Root object is null";
      return -1;
  }
  else     qDebug() << "Root object type:" << rootObject->metaObject()->className();
    QObject* swipeView = rootObject->findChild<QObject*>("pageview");
  qDebug() << "Root object type:" << swipeView->metaObject()->className();
    qDebug()<< rootObject->property("baselineFile").toString();
    qDebug()<< swipeView->property("currentIndex").toString();

    //QList<QObject *> children_of_swipview = swipeView->findChildren<QObject*>(QString(), Qt::FindDirectChildrenOnly);
    QObject* currentpage = swipeView->property("currentItem").value<QObject*>();
    QList<QObject *> children_of_page = currentpage->findChildren<QObject*>();
    for(int i =0;i < children_of_page.size();++i)
    {
        if (children_of_page[i] && !children_of_page[i]->objectName().isEmpty() && children_of_page[i]->property("visible").toBool() && strstr(children_of_page[i]->metaObject()->className(),"FormComboBoxDelegate")) {
            qDebug() << "Index:" << i
                     << "ObjectName:" << children_of_page[i]->objectName()
                     << "ClassName:" << children_of_page[i]->metaObject()->className();
        }
    }




  return app.exec();
}
