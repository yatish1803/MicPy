from MicroscopyPython import Settings
from MicroscopyPython.Cameras.DummyCamera import DummyCamera
from MicroscopyPython.Cameras.ProsilicaGigEv2 import ProsilicaGigE
from MicroscopyPython.Controllers.TrajectoryController import \
	TrajectoryController
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.HardwareManagers.CameraManagers import \
	CameraManagerBrightFluoDigitalSwitch
from MicroscopyPython.Microscopes.ParticleSorter import ParticleSorter
from MicroscopyPython.NIDAQmx import DigitalSwitchArray
from MicroscopyPython.Positioners import MCLPiezo, AnalogPositioner
from MicroscopyPython.wxGlade.CameraControlWindow import CameraControlWindow
from MicroscopyPython.wxGlade.MicroscopeControlWindow import \
	MicroscopeControlWindow
from MicroscopyPython.wxGlade.PFMControlWindow import PFMControlWindow
from MicroscopyPython.wxGlade.ParticleSorterControlWindow import \
	ParticleSorterControlWindow
from MicroscopyPython.wxGlade.PositionerControlWindow import \
	PositionerControlWindow
from MicroscopyPython.wxGlade.TrajectoryControlWindow import \
	TrajectoryControlWindow
from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow
import MicroscopyPython as M
import numpy as N #@UnusedImport
import pylab as P #@UnusedImport


""" GUI """

app = MicPyWxApplication()
logWindow = LogWindow()
logger = M.getLogAssistant()


""" Illumination """

digitalSwitchArray = DigitalSwitchArray( \
	Settings.NIDAQmx.DigitalSwitchArray.LabA2)


""" Camera """

cameraWindowBf = VTK2dWindow(title='Brightfield Display', statusBar = True)
cameraWindowFl = VTK2dWindow(title='Fluorescence Display', statusBar = True)

if 1:
	cam = ProsilicaGigE(M.Settings.Cameras.ProsilicaGigE.LabA2Frontport, \
		region = [341, 682, 453, 906], expTime = 1e-3, sequentialMode = True)
else:
	cam = DummyCamera(magnification= \
		M.Settings.Cameras.ProsilicaGigE.LabA2Frontport.magnification)
cam.open()

cameraManager = cm = CameraManagerBrightFluoDigitalSwitch(cam, \
	[cameraWindowBf, cameraWindowFl], digitalSwitchArray, \
	Settings.Managers.CameraManagerBrightFluoDigitalSwitch.LabA2, None)
cameraManager.start()

cameraControlWindow = CameraControlWindow(cameraManager, title='Camera control')


""" Nanostage """

nanostage = MCLPiezo(Settings.Positioners.MCLPiezo.LabA2)
nanostageControlWindow = PositionerControlWindow(nanostage, title='Nanostage')
for window in [logWindow, cameraWindowBf, cameraWindowFl, cameraControlWindow]:
	nanostageControlWindow.setPositionerKeyTable(window)


""" Galvanometric mirrors """

scanner = AnalogPositioner( \
	Settings.Positioners.AnalogPositioner.LabA2.GalvosFrontport)
scanner.open()

scannerControlWindow = PositionerControlWindow(scanner, title='LaserScanner')

trajectoryController = TrajectoryController(cameraManager=cameraManager)

trajectoryControlWindow = TrajectoryControlWindow(trajectoryController)
trajectoryControlWindow.Iconize()
trajectoryController.addPositioner(scanner, 'LaserScanner')


""" Sorter """

sorter = s = ParticleSorter( \
	Settings.Microscopes.ParticleSorter, \
	cameraManager, nanostage, scanner, digitalSwitchArray)

microscopeControlWindow = MicroscopeControlWindow(sorter)
pfmControlWindow = PFMControlWindow(sorter)
sorterControlWindow = ParticleSorterControlWindow(sorter)

""" start the whole thing """

app.mainLoop()

