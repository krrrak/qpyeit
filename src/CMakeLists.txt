add_executable(EIT
    argumentspage.h argumentspage.cpp
    startslot.h startslot.cpp
    stopslot.h stopslot.cpp
    saveslot.h saveslot.cpp
)

ecm_add_qml_module(EIT URI org.EIT.GUI)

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
    KF6::I18n
    KF6::CoreAddons
    KF6::IconThemes

)

install(TARGETS EIT ${KDE_INSTALL_TARGETS_DEFAULT_ARGS})
#add_subdirectory(components)
