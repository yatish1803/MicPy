from MicroscopyPython import Settings
from MicroscopyPython.Cameras.AndorClara import AndorClara
from MicroscopyPython.Cameras.DummyCamera import DummyCamera
from MicroscopyPython.Cameras.ProsilicaGigEv2 import ProsilicaGigE
from MicroscopyPython.Controllers import TrajectoryController
from MicroscopyPython.DataIO import DigitalSwitchArray
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.FormBuilder.ManipulatorControl import ManipulatorControl
from MicroscopyPython.GUIElements import MicroscopeControlWindow, \
	MicPyWxApplication, LogWindow
from MicroscopyPython.HardwareManagers.CameraManagers import \
	CameraManagerBrightFluoDigitalSwitch
from MicroscopyPython.Microscopes.Manipulator import Manipulator
from MicroscopyPython.Microscopes.ParticleSorter import ParticleSorter
from MicroscopyPython.MultiPositioners import SpatialLightModulator
from MicroscopyPython.Positioners import MCLPiezo, AnalogPositioner
from MicroscopyPython.wxGlade.CameraControlWindow import CameraControlWindow
from MicroscopyPython.wxGlade.ParticleSorterControlWindow import \
	ParticleSorterControlWindow
from MicroscopyPython.wxGlade.PositionerControlWindow import \
	PositionerControlWindow, setPositionerKeyTable
from MicroscopyPython.wxGlade.TrajectoryControlWindow import \
	TrajectoryControlWindow
import MicroscopyPython as M
import numpy as N
import pylab as P


""" GUI """

M.application = MicPyWxApplication( \
	shellPos = (119, 643), shellSize = (685, 407))
gui = M.application
gui.logWindow = LogWindow(pos = (1282, 874))
logger = M.getLogAssistant()

""" Illumination """

digitalSwitchArray = DigitalSwitchArray( \
	Settings.DataIO.DigitalSwitchArray.LabA2)


#""" Prosilica """
#
#prosilica = ProsilicaGigE(M.Settings.Cameras.ProsilicaGigE.LabA2, \
#	expTime = 1e-3, sequentialMode = True)
#prosilica.open()
#gui.prosilicaWin = VTK2dWindow(pos = (1681,0), \
#	size = (1360, 1024), name = 'Prosilica', statusBar = True)
#pm = prosilicaManager = CameraManager(prosilica, gui.prosilicaWin, None)
#prosilicaManager.start()
#prosilicaManager.centerQuadrant(True)
#gui.prosilicaControlWindow = CameraControlWindow(prosilicaManager, \
#	pos = (1215, 642), title = 'Prosilica control')
#gui.shellWindow.todoOnClose.extend([\
#	lambda : prosilicaManager.setState('stop'),
#	prosilica.close,
#	gui.prosilicaWin.Destroy])


""" Andor Clara """

gui.cameraWindow = VTK2dWindow(pos = (119, 0), \
	size = (600, 500), name = 'Brightfield Display', \
	statusBar = True)
gui.cameraWindow2 = VTK2dWindow(pos = (590, 0), \
	size = (600, 500), name = 'Fluorescence Display', \
	statusBar = True)
#cam = AndorClara(Settings.Cameras.AndorClara, \
#	5e-3, [0, 1039, 0, 1391], (2, 2), (False, False), False)
cam = ProsilicaGigE(M.Settings.Cameras.ProsilicaGigE.LabA2Frontport, \
	region = [341, 682, 453, 906], expTime = 1e-3, sequentialMode = True)
cam.open()
cameraManager = CameraManagerBrightFluoDigitalSwitch(cam, \
	[gui.cameraWindow, gui.cameraWindow2], digitalSwitchArray, \
	Settings.Managers.CameraManagerBrightFluoDigitalSwitch.LabA2, None)
cameraManager.start()
cameraManager.showAxes()
cameraManager.setContinuousAutoscale(True)
cm = cameraManager
gui.cameraControlWindow = CameraControlWindow(cameraManager, \
	pos = (805, 643), title = 'Camera control')
gui.shellWindow.todoOnClose.extend([\
	lambda : cameraManager.setState('stop'),
	cam.close,
	gui.cameraWindow.Destroy,
	gui.cameraWindow2.Destroy])


""" Nanostage """

nanostage = MCLPiezo(Settings.Positioners.MCLPiezo.LabA2)
gui.nanostageControlWindow = PositionerControlWindow(nanostage, \
	pos = (951, 435), title = 'Nanostage')
for window in [gui.logWindow, gui.cameraWindow, gui.cameraWindow2, \
	gui.cameraControlWindow]:
	setPositionerKeyTable(window, gui.nanostageControlWindow)
gui.shellWindow.todoOnClose.append( \
	lambda : nanostage.close(updateGUI = False))


""" Galvanometric mirrors """

scanner = AnalogPositioner(None, \
	Settings.Positioners.AnalogPositioner.LabA2.GalvosFrontport)
scanner.open()

gui.scannerControlWindow = PositionerControlWindow( \
   scanner, pos = (1177, 435), title = 'LaserScanner')

trajectoryController = TrajectoryController( \
	cameraManager = cameraManager)
gui.trajectoryControlWindow = TrajectoryControlWindow( \
	trajectoryController, (1113, 230))
gui.trajectoryControlWindow.Iconize()
trajectoryController.addPositioner(scanner, 'LaserScanner')


""" Sorter """

sorter = ParticleSorter( \
	Settings.Microscopes.PFM.PFMWithLaserScanner.ParticleSorter, \
	cameraManager, nanostage, scanner, digitalSwitchArray)
s = sorter
gui.microscopeControlWindow = MicroscopeControlWindow( \
	sorter, pos = (1445, 69))
#gui.pfmControlWindow = PFMControlWindow(sorter, \
#	pos = (1195, 643))
gui.sorterControlWindow = ParticleSorterControlWindow( \
	sorter, pos = (1333, 0))


""" SLM """

slm = SpatialLightModulator(Settings.MultiPositioners.SpatialLightModulator.LabA2)
gui.shellWindow.todoOnClose.extend([slm.close])
slm.checkWindow.Hide()

""" Manipulator """

mani = manipulator = Manipulator(None, cameraManager, nanostage, \
	scanner, slm)
mani.moveTrapAccordingToDrag(True)

gui.manipulatorControlWindow = ManipulatorControl(gui.shellWindow, \
	manipulator, pos = (1338, 573))
mani.controlWindow.Hide()

""" start the whole thing """

gui.mainLoop()

