import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as Controls
import org.kde.kirigami as Kirigami
import org.kde.kirigamiaddons.formcard as FormCard
import Qt.labs.platform as Lab

Kirigami.ApplicationWindow {
    //全局变量
    property string baselinePath : ""


    id: root
    width: 300
    height: 600

    title: i18nc("@title:window", "Gui for pyEIT")

    globalDrawer: Kirigami.GlobalDrawer {
        isMenu: false
        actions: [
            Kirigami.Action {
                text: i18n("退出")
                icon.name: "application-exit-symbolic"
                shortcut: StandardKey.Quit
                onTriggered: Qt.quit()
            }
        ]
    }
    pageStack.initialPage: FormCard.FormCardPage {

        FormCard.FormHeader {
            title: i18n("基本设置")
        }
        FormCard.FormCard {
            FormCard.FormComboBoxDelegate {
                id: algorithm
                text: i18n("算法")
                //description: i18n("选择")
                displayMode: FormCard.FormComboBoxDelegate.ComboBox
                currentIndex: 0
                editable: false
                model: ["bp", "jac", "svd", "greit"]
            }
            FormCard.FormComboBoxDelegate {
                id: n_el
                text: i18n("电极数")
                displayMode: FormCard.FormComboBoxDelegate.ComboBox
                currentIndex: 0
                editable: false
                model: [8, 16, 32, 64]
            }
            FormCard.FormComboBoxDelegate {
                id: method
                text: i18n("方法")
                displayMode: FormCard.FormComboBoxDelegate.ComboBox
                currentIndex: 0
                editable: false
                model: ["绝对成像","差分成像"]}
            FormCard.FormButtonDelegate{
                id:baseline
                visible: method.currentIndex === 1
                text:"基线数据："
                onClicked:{
                    fileDialog.open()
                }
            }



            FormCard.FormTextFieldDelegate {
                id: data_source
                label: i18n("数据源")
                text:"127.0.0.1:8100"

                //...
            }

        }
        FormCard.FormHeader {
            title: i18n("高级设置")
        }
        FormCard.FormCard {
            FormCard.FormTextFieldDelegate {
                id: dist_exc
                label: i18n("激励间距")
                validator: IntValidator {
                    bottom: 1
                    top: n_el.currentText / 2
                }
                text: "1"
                onTextChanged: {
                    if (text === "")
                        return
                    var v = parseInt(dist_exc.text)
                    if (v > (n_el.currentText) / 2)
                        v = n_el.currentText / 2
                    dist_exc.text = v.toString()
                }
            }

            FormCard.FormTextFieldDelegate {
                id: step_meas
                label: i18n("测量步长")
                validator: IntValidator {
                    bottom: 1
                    top: n_el.currentText / 2
                }
                text: "1"
                onTextChanged: {
                    if (text === "")
                        return
                    var v = parseInt(step_meas.text)
                    if (v > (n_el.currentText) / 2)
                        v = n_el.currentText / 2
                    step_meas.text = v.toString()
                }
            }

            FormCard.FormComboBoxDelegate {
                id: parser
                text: i18n("电压测量编号起始位置")
                displayMode: FormCard.FormComboBoxDelegate.ComboBox
                //description: i18n("std:电压测量从第一个电极开始编号|fmmu:电压测量从电流源电极A开始编号")
                currentIndex: 0
                editable: false
                model: ["第一个电极", "电流源流入电极"]
            }

        }
        FormCard.FormHeader {
            title: i18n("算法设置")
        }
    }
    Lab.FileDialog {
        id: fileDialog
        title: i18n("选择基线数据文件")
        folder: shortcuts.home     // 默认打开到用户主目录
        nameFilters: [ i18n("所有文件 (*)") ]
        onAccepted: {
            baselinePath = fileDialog.file
            baseline.text = "基线数据：" + baselinePath
        }
        onRejected: {
            //console.log("文件选择已取消")
        }
    }
}
