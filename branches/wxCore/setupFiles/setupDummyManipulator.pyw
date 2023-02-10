from MicroscopyPython import Settings
from MicroscopyPython.Cameras.DummyCamera import DummyCamera
from MicroscopyPython.Controllers.TrajectoryController import TrajectoryController
from MicroscopyPython.NIDAQmx import DummyDigitalSwitchArray
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.FormBuilder.ManipulatorControl import ManipulatorControl
from MicroscopyPython.HardwareManagers.CameraManagers import \
	CameraManagerBrightFluoDigitalSwitch
from MicroscopyPython.Microscopes.Manipulator import Manipulator
from MicroscopyPython.MultiPositioners.SpatialLightModulator import \
	SpatialLightModulatorOpenGL
from MicroscopyPython.Positioners import DummyPiezo, DummyGalvos
from MicroscopyPython.wxGlade.CameraControlWindow import CameraControlWindow
from MicroscopyPython.wxGlade.MicroscopeControlWindow import \
	MicroscopeControlWindow
from MicroscopyPython.wxGlade.PositionerControlWindow import \
	PositionerControlWindow, setPositionerKeyTable
from MicroscopyPython.wxGlade.TrajectoryControlWindow import \
	TrajectoryControlWindow
from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow
import MicroscopyPython as M
import numpy as N #@UnusedImport
import pylab as P #@UnusedImport


M.application = app = MicPyWxApplication()
logger = M.getLogAssistant()

logWindow = LogWindow()

digitalSwitchArray = DummyDigitalSwitchArray( \
	Settings.NIDAQmx.DigitalSwitchArray.LabA2)

cameraWindowBf = VTK2dWindow(title = 'Bright Field', statusBar = True)
cameraWindowFl = VTK2dWindow(title = 'Fluorescence', statusBar = True)

cam = DummyCamera(magnification=Settings.Cameras.AxioCamLabA2.magnification)
cam.open()

cameraManager = cm = CameraManagerBrightFluoDigitalSwitch(cam, \
	[cameraWindowBf, cameraWindowFl], digitalSwitchArray, \
	Settings.Managers.CameraManagerBrightFluoDigitalSwitch.LabA2, None)
cameraManager.start()

cameraControlWindow = CameraControlWindow(cameraManager)

piezo = DummyPiezo(Settings.Positioners.DummyPiezo)

piezoControlWindow = PositionerControlWindow(piezo, title = 'Piezo')

setPositionerKeyTable(logWindow, piezoControlWindow)
setPositionerKeyTable(cameraWindowBf, piezoControlWindow)
setPositionerKeyTable(cameraWindowFl, piezoControlWindow)
setPositionerKeyTable(cameraControlWindow, piezoControlWindow)

scanner = DummyGalvos(None, Settings.Positioners.DummyGalvos)

scannerControlWindow = PositionerControlWindow(scanner, title = 'LaserScanner')

slm = SpatialLightModulatorOpenGL( \
	Settings.MultiPositioners.SpatialLightModulatorOpenGL.LabA2)

mani = manipulator = Manipulator(None, cm, piezo, scanner, slm)
microscopeControlWindow = MicroscopeControlWindow(manipulator)
manipulatorControlWindow = ManipulatorControl(manipulator)

trajectoryController = TrajectoryController()
trajectoryControlWindow = TrajectoryControlWindow(trajectoryController)
trajectoryController.addPositioner(scanner, 'LaserScanner')
trajectoryController.addPositioner(manipulator, 'Manipulator')

app.mainLoop()

