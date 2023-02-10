from MicroscopyPython import Settings
from MicroscopyPython.Cameras.DummyCamera import DummyCamera
from MicroscopyPython.NIDAQmx import DummyDigitalSwitchArray
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.HardwareManagers.CameraManagers import \
	CameraManagerBrightFluoDigitalSwitch
from MicroscopyPython.Microscopes.ParticleSorter import ParticleSorter
from MicroscopyPython.Positioners import DummyPiezo, DummyGalvos
from MicroscopyPython.wxGlade.CameraControlWindow import CameraControlWindow
from MicroscopyPython.wxGlade.MicroscopeControlWindow import \
	MicroscopeControlWindow
from MicroscopyPython.wxGlade.PFMControlWindow import PFMControlWindow
from MicroscopyPython.wxGlade.ParticleSorterControlWindow import \
	ParticleSorterControlWindow
from MicroscopyPython.wxGlade.PositionerControlWindow import \
	PositionerControlWindow, setPositionerKeyTable
from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow
import MicroscopyPython as M
import numpy as N #@UnusedImport
import pylab as P #@UnusedImport


# ***** setup a GUI *****

M.application = app = MicPyWxApplication()

logWindow = LogWindow()

digitalSwitchArray = DummyDigitalSwitchArray( \
	Settings.NIDAQmx.DigitalSwitchArray.LabA2)

cameraWindowBf = VTK2dWindow(title='Bright Field Display', statusBar=True)
cameraWindowFl = VTK2dWindow(title='Fluorescence Display', statusBar=True)

cam = DummyCamera()
cam.magnification = Settings.Cameras.AxioCamLabA2.magnification * 2.5
cam.open()

cameraManager = cm = CameraManagerBrightFluoDigitalSwitch(cam, \
	[cameraWindowBf, cameraWindowFl], digitalSwitchArray, \
	Settings.Managers.CameraManagerBrightFluoDigitalSwitch.LabA2, None)
cameraManager.start()

cameraControlWindow = CameraControlWindow(cameraManager)

nanostage = DummyPiezo(Settings.Positioners.DummyPiezo)
nanostage.open()

nanostageControlWindow = PositionerControlWindow(nanostage, title='Nanostage')

setPositionerKeyTable(logWindow, nanostageControlWindow)
setPositionerKeyTable(cameraWindowBf, nanostageControlWindow)
setPositionerKeyTable(cameraWindowFl, nanostageControlWindow)
setPositionerKeyTable(cameraControlWindow, nanostageControlWindow)

scanner = DummyGalvos(None, Settings.Positioners.DummyGalvos)
scanner.open()

galvoControlWindow = PositionerControlWindow(scanner, title='LaserScanner')

sorter = s = ParticleSorter(Settings.Microscopes.ParticleSorter, \
	cameraManager, nanostage, scanner)

microscopeControlWindow = MicroscopeControlWindow(sorter)

pfmControlWindow = PFMControlWindow(sorter)

sorterControlWindow = ParticleSorterControlWindow(sorter)

app.mainLoop()

