from MicroscopyPython import Definitions, Settings
from MicroscopyPython.Cameras.AndorClara import AndorClara
from MicroscopyPython.Controllers import TheoryController, TrajectoryController
from MicroscopyPython.DataIO import DigitalSwitchArray
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.FormBuilder.ManipulatorControl import ManipulatorControl
from MicroscopyPython.GUIElements import MicPyWxApplication, LogWindow, \
	MicroscopeControlWindow
from MicroscopyPython.HardwareManagers.CameraManagers import \
	CameraManagerDoubleDisplay
from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
from MicroscopyPython.Microscopes.Manipulator import ManipulatorWithMultiplexer
from MicroscopyPython.MultiPositioners import MultiplexedAnalogPositioner, \
	SpatialLightModulator
from MicroscopyPython.Positioners import AnalogPositioner, MCLPiezo
from MicroscopyPython.wxGlade import CameraControlWindow, ScopeControlWindow, \
	TheoryControlWindow, TrajectoryControlWindow
from MicroscopyPython.wxGlade.PositionerControlWindow import \
	PositionerControlWindow, setPositionerKeyTable
import MicroscopyPython as M
import numpy as N
import pylab as P



""" GUI """

M.application = MicPyWxApplication(shellPos = (119, 643),  \
	shellSize = (705, 407))
gui = M.application
gui.logWindow = LogWindow(pos = (1681, 832))


""" Data Acquisition """

digitalSwitchArray = DigitalSwitchArray( \
	Settings.DataIO.DigitalSwitchArray.LabA2)

scopeManager = sm = ScopeManager(Settings.DataIO.dllpath, device = 1, \
   channels = (0, 1, 2, 3, 4, 5), \
   definitions = Definitions.NIDAQ.PCI6133, sampleRate = 2000, \
   numberOfSamples = 200)

gui.scopeControlWindow = ScopeControlWindow(scopeManager, pos = (1681, 601))

scopeManager.start()

gui.shellWindow.todoOnClose.extend([ \
   lambda : scopeManager.setState('stop', updateGUI = False)])

scopeManager.addScopeWindow([0, 1, 2], (1681, 0), (400, 600), \
    'x y z')

scopeManager.addScopeWindow([3, 4, 5], (2081, 0), (400, 600), \
    'x2, y2, z2')

scopeManager.scopeWindows[0]['window'].setFontFactor(0.92)
scopeManager.scopeWindows[1]['window'].setFontFactor(0.92)
#scopeManager.scopeWindows[1]['window'].setFontFactor(1.8)

#from MicroscopyPython.HardwareManagers.StatisticsManager import StatisticsManager
#pfmStats = Managers.StatisticsManager(scopeManager, \
#	longTerm = 1.0)

#gui.histWindow = Display.Wave2dWindow((2482, 764), (336, 281), \
#	'histogram')

#pfmStats.setHistogram2d('h01', channels = [3, 0], bins = 50, \
#	ranges = [[-10, 10],[-10, 10]], averaging = 0.8, \
#	window = gui.histWindow)
#
#pfmStats.switchOnTodoItems(['generateHistograms2d', \
#	'displayHistograms2d'])

#gui.psdWindow0 = Display.Wave1dPlotWindow((2482, 510), (337, 254), \
#	'Power Spectral Density')
#gui.psdWindow0.setSelection(3)
#gui.psdWindow0.setScale(logX = True, logY = True)
#gui.psdWindow0.setYRange(1e-15, 1e-5)
#
#pfmStats.addPsdWindow(gui.psdWindow0)

#pfmStats.start()

#gui.shellWindow.todoOnClose.append( \
#	lambda: pfmStats.setState('stop', updateGUI = False))
#
#gui.statisticsControlWindow = \
#	GUIElements.StatisticsControlWindow(pfmStats, (2060, 601))


""" Camera """

gui.cameraWindow = VTK2dWindow(pos = (1681,0), size = (600, 500), \
	name = 'AxioCam Brightfield', statusBar = True)
gui.cameraWindow2 = VTK2dWindow(pos = (2000,20), size = (600, 500), \
	name = 'AxioCam Fluorescence', statusBar = True)

cam = AndorClara(Settings.Cameras.AndorClara, \
	1e-3, [0, 1039, 0, 1391], (1, 1), (False, False), True)
cam.open()

cameraManager = CameraManagerDoubleDisplay(cam, \
	gui.cameraWindow, gui.cameraWindow2, 'wx', \
	Settings.Managers.CameraManagerDoubleDisplay.LabA2, digitalSwitchArray)
cameraManager.start()
cameraManager.showAxes()
cameraManager.setContinuousAutoscale(True)
cm = cameraManager

gui.cameraControlWindow = CameraControlWindow(cameraManager, \
	pos = (825, 643), title = 'AxioCam control')

gui.shellWindow.todoOnClose.extend([\
	lambda : cameraManager.setState('stop'),
	cam.close,
	gui.cameraWindow.Destroy,
	gui.cameraWindow2.Destroy])


""" Nanostage """

nanostage = MCLPiezo(Settings.Positioners.MCLPiezo.LabA2)
gui.nanostageControlWindow = PositionerControlWindow(nanostage, \
	pos = (1454, 400), title = 'Nanostage')

for window in [gui.logWindow, gui.cameraWindow, gui.cameraWindow2, \
	gui.cameraControlWindow]:
	setPositionerKeyTable(window, gui.nanostageControlWindow)

gui.shellWindow.todoOnClose.append( \
	lambda : nanostage.close(updateGUI = False))


""" Galvanometric mirrors """

scanner = AnalogPositioner(Settings.DataIO.dllpath, \
	Settings.Positioners.AnalogPositioner.LabA2.Galvos)

scanner.waveFormOutput.setReferenceClockSource( \
	scopeManager.scopeInput.getMasterTimebaseSource())
scanner.waveFormOutput.setReferenceClockRate( \
	scopeManager.scopeInput.getMasterTimebaseRate())

gui.scannerControlWindow = PositionerControlWindow( \
   scanner, pos = (1227, 400), title = 'LaserScanner')

scanner.open()

scopeManager.scopeInput.setStartTriggerDelayUnits('ticks')
# 34 = 2(scanner delay) + 32(time delay for output = 1.6e-6 s)
scopeManager.scopeInput.setStartTriggerDelay(34)

trajectoryController = TrajectoryController()
gui.trajectoryControlWindow = \
	TrajectoryControlWindow(trajectoryController, (1348, 1))
trajectoryController.addPositioner(scanner, 'LaserScanner')

multiplexer = MultiplexedAnalogPositioner( \
	Settings.MultiPositioners.MultiplexedAnalogPositioner.LabA2, \
	trajectoryController)


""" SLM """

slm = SpatialLightModulator(Settings.MultiPositioners.SpatialLightModulator.LabA2)
gui.shellWindow.todoOnClose.extend([slm.close])


""" Manipulator """

mani = manipulator = ManipulatorWithMultiplexer(scopeManager, cm, nanostage, \
	scanner, slm, multiplexer)
mani.moveTrapAccordingToDrag(True)
manipulator.scanSettings['avg'] = scopeManager.channels
manipulator.scanSettings['std'] = scopeManager.channels

gui.microscopeControlWindow = \
	MicroscopeControlWindow(manipulator, pos = (1012, 397))
gui.manipulatorControlWindow = ManipulatorControl(gui.shellWindow, \
	manipulator, pos = (1216, 643))


""" Theory Controller """

theory = TheoryController(stats = None)
gui.theoryControlWindow = TheoryControlWindow(theory, (2980, 0))

## ***** Laser power control *****
#
#laser = Devices.Laser(Settings.DataIO.dllpath, Settings.Devices.Laser.PfmEmbl)
#gui.laserControlWindow = GUIElements.LaserControlWindow(laser, (0,0))


#""" MultiTrap """
#
#multi = MultiTrap(sampleRate=10000, power2=1, trajectoryName = 'MultiTrap', \
#	trajectoryController = trajectoryController, \
#	cameraManager = cameraManager)


""" Temperature Sensor """

#from MicroscopyPython.HardwareManagers.TemperatureManager import TemperatureManager
#tempSensor = ts = Devices.HygrosensTemperatureSensor( \
#	Settings.Devices.TemperatureSensor.LabA2.portNumber)
#tempSensor.open()
#tempManager = tm = TemperatureManager(tempSensor)
#gui.shellWindow.todoOnClose.extend([ \
#	lambda : tempManager.setState('stop', updateGUI = False),
#	tempSensor.close])


""" start the whole thing """

gui.mainLoop()

