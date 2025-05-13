cmake_minimum_required(VERSION 3.20)
project(EIT)

find_package(ECM 6.0.0 REQUIRED NO_MODULE)
set(CMAKE_MODULE_PATH ${ECM_MODULE_PATH})

include(KDEInstallDirs)
include(KDECMakeSettings)
include(KDECompilerSettings NO_POLICY_SCOPE)
include(ECMFindQmlModule)
include(ECMQmlModule)

#find_package(VTK COMPONENTS
#  CommonColor
#  CommonCore
#  FiltersSources
#  InteractionStyle
#  RenderingContextOpenGL2
#  RenderingCore
#  RenderingFreeType
#  RenderingGL2PSOpenGL2
#  RenderingOpenGL2
#)

#find_package(Python COMPONENTS )

find_package(Qt6 REQUIRED COMPONENTS
    Core
    Quick
    Test
    Gui
    QuickControls2
    Widgets
    #OpenGLWidgets
)

find_package(KF6 REQUIRED COMPONENTS
    Kirigami
    I18n
    CoreAddons
    QQC2DesktopStyle
    IconThemes
)

ecm_find_qmlmodule(org.kde.kirigami REQUIRED)

add_subdirectory(src)

#install(PROGRAMS org.kde.tutorial.desktop DESTINATION ${KDE_INSTALL_APPDIR})
install(PROGRAMS DESTINATION ${KDE_INSTALL_APPDIR})

feature_summary(WHAT ALL INCLUDE_QUIET_PACKAGES FATAL_ON_MISSING_REQUIRED_PACKAGES)

#vtk_module_autoinit(
#  TARGETS EIT
#  MODULES ${VTK_LIBRARIES}
#)
