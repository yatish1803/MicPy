from MicroscopyPython import GUIElements, Positioners, Settings, \
	wxGlade
from MicroscopyPython.Cameras.DummyCamera import DummyCamera
from MicroscopyPython.DataIO import DummyDigitalSwitchArray
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.HardwareManagers.CameraManagers import \
	CameraManagerBrightFluoDigitalSwitch
from MicroscopyPython.Microscopes.ParticleSorter import ParticleSorter
import MicroscopyPython as M
import numpy as N
import pylab as P


# ***** setup a GUI *****

M.application = GUIElements.MicPyWxApplication(shellPos = (96, 643), shellSize = (640, 382))
gui = M.application

gui.logWindow = GUIElements.LogWindow(pos = (641, 853))

digitalSwitchArray = DummyDigitalSwitchArray( \
	Settings.DataIO.DigitalSwitchArray.LabA2)

# ***** setup image processing *****

# window for brightfield illumination
gui.cameraWindow = VTK2dWindow(pos = (96, 0), \
	size = (600, 500), name = 'Brightfield Display', \
	statusBar = True)
# window for fluorescence illumination
gui.cameraWindow2 = VTK2dWindow(pos = (210, 0), \
	size = (600, 500), name = 'Fluorescence Display', \
	statusBar = True)

cam = DummyCamera()
#cam.displayTiffs('movie01')
cam.magnification = Settings.Cameras.AxioCamLabA2.magnification * 2.5
cam.open()

cameraManager = CameraManagerBrightFluoDigitalSwitch(cam, \
	[gui.cameraWindow, gui.cameraWindow2], \
	digitalSwitchArray, \
	Settings.Managers.CameraManagerBrightFluoDigitalSwitch.LabA2, 'wx')
cameraManager.start()
cameraManager.setContinuousAutoscale(True)

gui.cameraControlWindow = wxGlade.CameraControlWindow(cameraManager, \
	pos = (705, 494))

gui.shellWindow.todoOnClose.extend([\
	lambda : cameraManager.setState('stop'),
	cam.close,
	gui.cameraWindow.Close,
	gui.cameraWindow2.Close])

# ***** setup piezo *****

nanostage = Positioners.DummyPiezo(Settings.Positioners.DummyPiezo)
nanostage.open()

gui.piezoControlWindow = wxGlade.PositionerControlWindow(nanostage, \
	pos = (478, 0))

wxGlade.setPositionerKeyTable(gui.logWindow, gui.piezoControlWindow)
wxGlade.setPositionerKeyTable(gui.cameraWindow, gui.piezoControlWindow)
wxGlade.setPositionerKeyTable(gui.cameraControlWindow, gui.piezoControlWindow)

gui.shellWindow.todoOnClose.append( \
	lambda : nanostage.close(updateGUI = False))

# ***** setup laser scanner *****

scanner = Positioners.DummyGalvos(None, Settings.Positioners.DummyGalvos)
scanner.open()

gui.galvoControlWindow = wxGlade.PositionerControlWindow( \
	scanner, pos = (478, 243), title = 'LaserScanner')

# ***** create a sorter object *****

sorter = s = ParticleSorter( \
	Settings.Microscopes.PFM.PFMWithLaserScanner.ParticleSorter, \
	cameraManager, nanostage, scanner)

gui.microscopeControlWindow = GUIElements.MicroscopeControlWindow( \
	sorter, pos = (705, 0))

gui.pfmControlWindow = wxGlade.PFMControlWindow(sorter, pos = (921, 0))

gui.sorterControlWindow = wxGlade.ParticleSorterControlWindow( \
	sorter, pos = (705, 244))

# ***** start the whole thing *****

gui.mainLoop()

