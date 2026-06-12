from PySide6.QtWidgets import QVBoxLayout, QWidget, QLabel, QSizePolicy
from PySide6.QtCore import Qt
from PySide6.QtOpenGLWidgets import QOpenGLWidget
import vtk
from vtkmodules.vtkRenderingExternal import vtkExternalOpenGLRenderWindow


class VtkGLWidget(QOpenGLWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)

        self.render_window = vtkExternalOpenGLRenderWindow()
        self.render_window.SetMultiSamples(0)

        self.renderer = vtk.vtkRenderer()
        self.renderer.SetBackground(0.95, 0.95, 0.95)
        self.render_window.AddRenderer(self.renderer)

        self._interactor = vtk.vtkRenderWindowInteractor()
        self._interactor.SetRenderWindow(self.render_window)
        self._interactor.SetInteractorStyle(
            vtk.vtkInteractorStyleTrackballCamera()
        )
        self._initialized = False

    def initializeGL(self):
        self.makeCurrent()
        self.render_window.OpenGLInitContext()
        self._initialized = True
        self._add_test_geometry()

    def _add_test_geometry(self):
        cyl = vtk.vtkCylinderSource()
        cyl.SetResolution(64)
        cyl.SetRadius(1.0)
        cyl.SetHeight(1.0)

        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputConnection(cyl.GetOutputPort())

        actor = vtk.vtkActor()
        actor.SetMapper(mapper)
        actor.GetProperty().SetColor(0.2, 0.4, 0.8)
        actor.GetProperty().SetOpacity(0.6)
        actor.SetPosition(0, 0, 0.5)

        axes = vtk.vtkAxesActor()
        axes.SetTotalLength(1.5, 1.5, 1.5)

        self.renderer.AddActor(actor)
        self.renderer.AddActor(axes)
        self.renderer.ResetCamera()

    def paintGL(self):
        if self._initialized:
            self.render_window.Render()

    def resizeGL(self, w, h):
        self.render_window.SetSize(w, h)

    def mousePressEvent(self, event):
        self._interactor.SetEventInformationFlipY(event.pos().x(), event.pos().y())
        btns = {Qt.LeftButton: self._interactor.LeftButtonPressEvent,
                Qt.RightButton: self._interactor.RightButtonPressEvent,
                Qt.MiddleButton: self._interactor.MiddleButtonPressEvent}
        fn = btns.get(event.button())
        if fn:
            fn()
        self.update()

    def mouseReleaseEvent(self, event):
        self._interactor.SetEventInformationFlipY(event.pos().x(), event.pos().y())
        btns = {Qt.LeftButton: self._interactor.LeftButtonReleaseEvent,
                Qt.RightButton: self._interactor.RightButtonReleaseEvent,
                Qt.MiddleButton: self._interactor.MiddleButtonReleaseEvent}
        fn = btns.get(event.button())
        if fn:
            fn()
        self.update()

    def mouseMoveEvent(self, event):
        self._interactor.SetEventInformationFlipY(event.pos().x(), event.pos().y())
        self._interactor.MouseMoveEvent()
        self.update()

    def wheelEvent(self, event):
        self._interactor.SetEventInformationFlipY(event.pos().x(), event.pos().y())
        if event.angleDelta().y() > 0:
            self._interactor.MouseWheelForwardEvent()
        else:
            self._interactor.MouseWheelBackwardEvent()
        self.update()


class VtkWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.placeholder = QLabel("3D 视图未激活\n点击\"开始成像\"启动")
        self.placeholder.setAlignment(Qt.AlignCenter)
        self.placeholder.setStyleSheet(
            "background: #f5f5f5; color: #888; font-size: 14px;"
        )
        layout.addWidget(self.placeholder)

        self._gl = None
        self.renderer = None
        self.render_window = None
        self._active = False

    def activate(self):
        if self._active:
            return
        self._active = True
        self.placeholder.hide()
        self._gl = VtkGLWidget(self)
        self.layout().addWidget(self._gl)
        self.renderer = self._gl.renderer
        self.render_window = self._gl.render_window
        self._gl.show()
        self._gl.update()

    def deactivate(self):
        if not self._active:
            return
        self._active = False
        if self._gl:
            self.layout().removeWidget(self._gl)
            self._gl.deleteLater()
            self._gl = None
        self.renderer = None
        self.render_window = None
        self.placeholder.show()

    def get_renderer(self):
        return self.renderer

    def get_render_window(self):
        return self.render_window
