from MicroscopyPython import Definitions, Settings
from MicroscopyPython.Cameras.AndorClara import AndorClara
from MicroscopyPython.Cameras.ProsilicaGigEv2 import ProsilicaGigE
from MicroscopyPython.Controllers.TheoryController import TheoryController
from MicroscopyPython.Controllers.TrajectoryController import \
	TrajectoryController
from MicroscopyPython.Devices.Laser import Laser
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.FormBuilder.ManipulatorControl import ManipulatorControl
from MicroscopyPython.HardwareManagers.CameraManagers import \
	CameraManagerBrightFluoDigitalSwitch
from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
from MicroscopyPython.Microscopes.Manipulator import ManipulatorWithMultiplexer
from MicroscopyPython.MultiPositioners.AnalogMultiPositioner import \
	MultiplexedAnalogPositioner
from MicroscopyPython.MultiPositioners.SpatialLightModulator import \
	SpatialLightModulatorOpenGL, SpatialLightModulator
from MicroscopyPython.NIDAQmx import DigitalSwitchArray
from MicroscopyPython.Positioners import AnalogPositioner, MCLPiezo
from MicroscopyPython.wxGlade import CameraControlWindow, ScopeControlWindow, \
	TheoryControlWindow, TrajectoryControlWindow
from MicroscopyPython.wxGlade.LaserControlWindow import LaserControlWindow
from MicroscopyPython.wxGlade.MicroscopeControlWindow import \
	MicroscopeControlWindow
from MicroscopyPython.wxGlade.PositionerControlWindow import \
	PositionerControlWindow, setPositionerKeyTable
from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow
import MicroscopyPython as M
import numpy as N #@UnusedImport
import pylab as P #@UnusedImport



""" Application """

M.application = app = MicPyWxApplication()
logWindow = LogWindow()
logger = M.getLogAssistant()


""" Data Acquisition """

digitalSwitchArray = DigitalSwitchArray( \
	Settings.NIDAQmx.DigitalSwitchArray.LabA2)

scopeManager = sm = ScopeManager(device = 1, \
   channels = (0, 1, 2, 3, 4, 5), \
   definitions = Definitions.NIDAQ.PCI6133, sampleRate = 2000, \
   numberOfSamples = 200)

scopeControlWindow = ScopeControlWindow(scopeManager)
scopeManager.start()
scopeManager.addScopeWindow([0, 1, 2], (1681, 0), (400, 600), 'x y z')
scopeManager.addScopeWindow([3, 4, 5], (2081, 0), (400, 600), 'x2, y2, z2')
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

cameraWindowBf = VTK2dWindow(title='Bright field', statusBar=True)
cameraWindowFl = VTK2dWindow(title='Fluorescence', statusBar=True)

if 1:
	cam = AndorClara(Settings.Cameras.AndorClara, \
		5e-3, [0, 1039, 0, 1391], (2, 2), (False, False), False)
else:
	cam = ProsilicaGigE(M.Settings.Cameras.ProsilicaGigE.LabA2Frontport, \
		1e-3, [0, 1023, 0, 1359], (2, 2), (True, True), False)
cam.open()

cameraManager = cm = CameraManagerBrightFluoDigitalSwitch(cam, \
	[cameraWindowBf, cameraWindowFl], digitalSwitchArray, \
	Settings.Managers.CameraManagerBrightFluoDigitalSwitch.LabA2, None)
cameraManager.start()
cameraManager.showAxes()
cameraManager.setContinuousAutoscale(True)
#cameraManager.setAutoExpTime(True)

cameraControlWindow = CameraControlWindow(cameraManager)


""" Nanostage """

nanostage = MCLPiezo(Settings.Positioners.MCLPiezo.LabA2)
nanostageControlWindow = PositionerControlWindow(nanostage, title='Nanostage')

for window in [logWindow, cameraWindowBf, cameraWindowFl, cameraControlWindow]:
	setPositionerKeyTable(window, nanostageControlWindow)


""" Laser """

laser = Laser(M.Settings.Devices.Laser.LabA2, controlWindow=LaserControlWindow)


""" Galvanometric mirrors """

scanner = AnalogPositioner( \
	Settings.Positioners.AnalogPositioner.LabA2.Galvos)

scanner.waveFormOutput.setReferenceClockSource( \
	scopeManager.scopeInput.getMasterTimebaseSource())
scanner.waveFormOutput.setReferenceClockRate( \
	scopeManager.scopeInput.getMasterTimebaseRate())

scannerControlWindow = PositionerControlWindow(scanner, title='LaserScanner')

scanner.open()

scopeManager.scopeInput.setStartTriggerDelayUnits('ticks')
# 34 = 2(scanner delay) + 32(time delay for output = 1.6e-6 s)
scopeManager.scopeInput.setStartTriggerDelay(34)

trajectoryController = TrajectoryController()
trajectoryControlWindow = \
	TrajectoryControlWindow(trajectoryController)
trajectoryController.addPositioner(scanner, 'LaserScanner')

multiplexer = MultiplexedAnalogPositioner( \
	Settings.MultiPositioners.MultiplexedAnalogPositioner.LabA2, \
	trajectoryController)


""" SLM """

if 1:
	slm = SpatialLightModulatorOpenGL( \
		Settings.MultiPositioners.SpatialLightModulatorOpenGL.LabA2)
else:
	slm = SpatialLightModulator( \
		Settings.MultiPositioners.SpatialLightModulator.LabA2)


""" Theory Controller """

theory = TheoryController()
theoryControlWindow = TheoryControlWindow(theory)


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

if __name__ == "__main__":
	
	""" Manipulator """
	
	mani = manipulator = ManipulatorWithMultiplexer(scopeManager, cm, nanostage, \
		scanner, slm, multiplexer)
	mani.moveTrapAccordingToDrag(True)
	
	microscopeControlWindow = MicroscopeControlWindow(manipulator)
	manipulatorControlWindow = ManipulatorControl(manipulator)
	
	app.mainLoop()

