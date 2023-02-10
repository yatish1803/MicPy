import numpy as N
import pylab as P

import MicroscopyPython as M
from MicroscopyPython import Definitions, Display, GUIElements, \
	Microscopes, Positioners, Settings, wxGlade, Theory, \
	DataIO,Controllers
from MicroscopyPython.Microscopes.PhotonicForceMicroscope import PFMwithLaserScanner
from MicroscopyPython.HardwareManagers import CameraManagers, ScopeManager
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow

#***** setup a GUI *****

M.application = GUIElements.MicPyWxApplication(shellPos = (1281, 619),\
												 shellSize = (590, 374))
gui = M.application
gui.logWindow = GUIElements.LogWindow(pos = (1922, 862))

# setup ScopeManager

daq = DataIO.nidaqDLL()

scopeManager = ScopeManager.ScopeManager(daq, device = 1, \
   channels = (0, 1, 2, 3, 4, 5), \
   definitions = Definitions.NIDAQ.PCI6133, sampleRate = 2000, \
   numberOfSamples = 200)

scopeManager.setTiming(finite = False)

gui.scopeControlWindow = wxGlade.ScopeControlWindow( \
   scopeManager, pos = (1280,0))

scopeManager.addScopeWindow([0, 1, 2], (80,0), (450, 600), 'X, Y; Z')
scopeManager.addScopeWindow([3, 4, 5], (530, 0), (450, 600), 'refDiode, AOD X, AOD Y')

scopeManager.start()


# ***** setup camera *****
# window for brightfield illumination

gui.cameraWindow = VTK2dWindow(pos = (1752, 0), \
	size = (600, 500), name = 'Brightfield Display', \
	statusBar = True)

# window for fluorescence illumination
gui.cameraWindow2 = VTK2dWindow(pos = (1752, 500), \
	size = (600, 500), name = 'Fluorescence Display', \
	statusBar = True)

from MicroscopyPython.Cameras.PVCamera import PVCamera
cam = PVCamera()
cam.magnification = Settings.Cameras.PVCamera.PfmEmbl.magnification
cam.open()

#setup cameraManager
#cameraManager = CameraManagers.CameraManagerDoubleDisplay(cam, \
#	gui.cameraWindow, gui.cameraWindow2)

cameraManager = CameraManagers.CameraManagerBrightFluo(cam, \
	[gui.cameraWindow, gui.cameraWindow2])

cameraManager.start()
gui.cameraControlWindow = wxGlade.CameraControlWindow(cameraManager, \
	pos = (2195, 389))

center = Settings.Cameras.PVCamera.PfmEmbl.laserCenterPixel
size = cam.getCenterQuadrantSize()
region = N.vstack((center - (size/2), center + (size/2))).\
								transpose().ravel()

cameraManager.setRegion(region)
cameraManager.setExpTime(100e-3)
cameraManager.setBinning((1, 1))
#cameraManager.setDisplayMode('double')
#cameraManager.autoscale(cameraManager.cameraWindow)


# setup scanner

scanner = Positioners.AnalogPositioner(daq, Settings.Positioners.AnalogPositioner.PfmEmbl.AODWithPowerModulation)#, gui.outputWindow)
scanner.position = N.array((0.0, 0.0, 40e-3))
scanner.waveFormOutput.setReferenceClockSource(scopeManager.scopeInput.getMasterTimebaseSource())
scanner.waveFormOutput.setReferenceClockRate(scopeManager.scopeInput.getMasterTimebaseRate())

# ***** setup piezo *****

piezo = Positioners.JenaPiezo(Settings.Positioners.JenaPiezo)

gui.piezoControlWindow = wxGlade.PositionerControlWindow(piezo, \
	pos = (1922, 619), title = 'Piezo')

for window in [gui.logWindow, gui.cameraWindow, \
	gui.cameraControlWindow]:
	wxGlade.setPositionerKeyTable(window, gui.piezoControlWindow)

#setup pfm object

pfm = PFMwithLaserScanner(scopeManager, cameraManager, piezo, \
	scanner)

pfm.scanSettings['avg'] = scopeManager.channels
pfm.scanSettings['std'] = scopeManager.channels

#setup trajectory Controller

trajectoryController = Controllers.TrajectoryController(scopeManager)

gui.trajectoryControllerControlWindow = \
    wxGlade.TrajectoryControlWindow(trajectoryController, (80, 600))

gui.scannerControlWindow = wxGlade.PositionerControlWindow( \
   scanner, pos = (1055, 250), title = 'laserScanner')

trajectoryController.addPositioner(scanner, 'laserScanner')

gui.shellWindow.todoOnClose.extend([ \
   lambda : scopeManager.setState('stop', updateGUI = False),
   lambda : cameraManager.setState('stop'),
   lambda : piezo.close(updateGUI = False),
   cam.close,
   gui.cameraWindow.Close,
   gui.cameraWindow2.Close])

#arrange Windows


gui.piezoControlWindow.MoveXY(1055, 0)
gui.cameraControlWindow.MoveXY(1280, 240)
gui.logWindow.MoveXY(1280, 700)
gui.shellWindow.MoveXY(410	, 600)
gui.scriptWindow.MoveXY(1055,500)

#setup Multitrap object

mt = Controllers.MultiTrap(1e6, 50e3, trajectoryController = trajectoryController, \
					cameraManager = cameraManager)
#start
gui.mainLoop()