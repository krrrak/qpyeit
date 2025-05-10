add_executable(EIT
    plot_dynamic.py)

ecm_add_qml_module(EIT
    URI
    org.kde.tutorial
)

target_sources(EIT
    PRIVATE
    main.cpp
)

ecm_target_qml_sources(EIT
    SOURCES
    Main.qml
)

target_link_libraries(EIT
    PRIVATE
    Qt6::Quick
    Qt6::Qml
    Qt6::Gui
    Qt6::QuickControls2
    Qt6::Widgets
    #Qt6::OpenGLWidgets
    KF6::I18n
    KF6::CoreAddons
    KF6::IconThemes
    #VTK::CommonCore
)

install(TARGETS EIT ${KDE_INSTALL_TARGETS_DEFAULT_ARGS})
add_subdirectory(components)
