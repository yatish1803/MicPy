from MicroscopyPython import Controllers, Display, GUIElements, Positioners, \
	MultiPositioners, Settings
from MicroscopyPython.Cameras.DummyCamera import DummyCamera
from MicroscopyPython.FormBuilder.ManipulatorControl import ManipulatorControl
from MicroscopyPython.HardwareManagers.CameraManagers import \
	CameraManagerDoubleDisplay
from MicroscopyPython.Microscopes.Manipulator import Manipulator
from MicroscopyPython.wxGlade.CameraControlWindow import CameraControlWindow
from MicroscopyPython.wxGlade.PositionerControlWindow import \
	PositionerControlWindow, setPositionerKeyTable
from MicroscopyPython.wxGlade.TrajectoryControlWindow import \
	TrajectoryControlWindow
import MicroscopyPython as M
import numpy as N
import pylab as P



# ***** setup a GUI *****

M.application = GUIElements.MicPyWxApplication(shellPos = (96, 643), shellSize = (640, 382))
gui = M.application

gui.logWindow = GUIElements.LogWindow(pos = (324, 512))

# ***** setup image processing *****

# window for brightfield illumination
gui.cameraWindow = Display.VTK2dWindow(pos = (96, 0), \
	size = (600, 500), name = 'Brightflield Display', \
	statusBar = True)
# window for fluorescence illumination
gui.cameraWindow2 = Display.VTK2dWindow(pos = (210, 0), \
	size = (600, 500), name = 'Fluorescence Display', \
	statusBar = True)

cam = DummyCamera(imageFolder = './01 cell-tifs/')
cam.magnification = Settings.Cameras.AxioCamLabA2.magnification
cam.open()

cameraManager = CameraManagerDoubleDisplay(cam, \
	gui.cameraWindow, gui.cameraWindow2, 'wx', \
	Settings.Managers.CameraManagerDoubleDisplay.LabA2)
cm = cameraManager

cameraManager.start()

gui.cameraControlWindow = CameraControlWindow(cameraManager, \
	pos = (722, 434))

gui.shellWindow.todoOnClose.extend([\
	lambda : cameraManager.setState('stop'),
	cam.close,
	gui.cameraWindow.Close,
	gui.cameraWindow2.Close])

# ***** setup piezo *****

piezo = Positioners.DummyPiezo(Settings.Positioners.DummyPiezo)

gui.piezoControlWindow = PositionerControlWindow(piezo, \
	pos = (1443, 0), title = 'Piezo')

setPositionerKeyTable(gui.logWindow, gui.piezoControlWindow)
setPositionerKeyTable(gui.cameraWindow, gui.piezoControlWindow)
setPositionerKeyTable(gui.cameraControlWindow, gui.piezoControlWindow)

gui.shellWindow.todoOnClose.append( \
	lambda : piezo.close(updateGUI = False))

# ***** setup laser scanner *****

scanner = Positioners.DummyGalvos(None, Settings.Positioners.DummyGalvos)

gui.scannerControlWindow = PositionerControlWindow( \
	scanner, pos = (1443, 241), title = 'LaserScanner')

trajectoryController = Controllers.TrajectoryController()
gui.trajectoryControlWindow = \
	TrajectoryControlWindow( \
	trajectoryController, (1112, 0))
trajectoryController.addPositioner(scanner, 'LaserScanner')

# ***** SLM *****

slm = MultiPositioners.SpatialLightModulator( \
	Settings.MultiPositioners.SpatialLightModulator.LabA2)
gui.shellWindow.todoOnClose.extend([ \
	slm.close])

# ***** create a manipulator object *****

mani = manipulator = Manipulator(None, cm, piezo, scanner, slm)

gui.microscopeControlWindow = GUIElements.MicroscopeControlWindow( \
	manipulator, pos = (1443, 483))

gui.manipulatorControlWindow = ManipulatorControl(gui.shellWindow, \
	manipulator, pos = (1112, 412))

trajectoryController.addPositioner(manipulator, 'manipulator')

# ***** start the whole thing *****

gui.mainLoop()

