
""" Piezo has to be started after camera, but does not explicitly need it. """

""" Galvo/AOD has to be started after scopeManager, but does not explicitly need it. """
""" AOD has to be started after Galvo. Only AOD2channel works together with galvos. """

""" MultiplexedAnalogPositioner needs a trajectory controller. """


startTheoryControlWindow = True
startCamera = True
startScopeManager = False
startPiezo = True
startGalvo = True
startAOD = False
startPFMwithAOD = False					# Needs scopeManager, camera, piezo, AOD
startTrajectoryController = False
startMultiplexedAnalogPositioner = False




from MicroscopyPython import Definitions, Settings
from MicroscopyPython.Cameras.AndorClara import AndorClara
from MicroscopyPython.Controllers import TheoryController, TrajectoryController
from MicroscopyPython.DataIO import DigitalSwitchArray
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.GUIElements import MicPyWxApplication, LogWindow
from MicroscopyPython.Microscopes.PhotonicForceMicroscope import PFMwithLaserScanner
from MicroscopyPython.HardwareManagers.CameraManagers import \
	CameraManagerBrightFluoDigitalSwitch
from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
from MicroscopyPython.MultiPositioners import MultiplexedAnalogPositioner
from MicroscopyPython.Positioners import AnalogPositioner, MCLPiezo
from MicroscopyPython.wxGlade import CameraControlWindow, ScopeControlWindow, \
	TheoryControlWindow, TrajectoryControlWindow, PFMControlWindow
from MicroscopyPython.wxGlade.PositionerControlWindow import \
	PositionerControlWindow, setPositionerKeyTable

import MicroscopyPython as M
import numpy as N
import pylab as P

niDAQdll = Settings.DataIO.dllpath
niDAQdefinitions = Definitions.NIDAQ.PCI6133
andorSettings = Settings.Cameras.AndorClara
doubleDisplaySettings = Settings.Managers.CameraManagerBrightFluoDigitalSwitch.LabA2
digitalSwitchArraySettings = Settings.DataIO.DigitalSwitchArray.LabA2
piezoSettings = Settings.Positioners.MCLPiezo.LabA2
galvoSettings = Settings.Positioners.AnalogPositioner.LabA2.GalvosMarkus
AODsettings = Settings.Positioners.AnalogPositioner.LabA2.AOD2channels
multiplexerSettings = Settings.MultiPositioners.MultiplexedAnalogPositioner.LabA2




M.application = MicPyWxApplication(shellPos = (931, 601), shellSize = (749, 414))
gui = M.application
gui.logWindow = LogWindow(pos = (533,601))


if startTheoryControlWindow:
	""" Loads the theory control window. """
	
	theory = TheoryController(stats = None)
	gui.theoryControlWindow = TheoryControlWindow(theory, (1679, 421))


if startCamera:
	""" Starts the main camera together with a camera manager. """

	digitalSwitchArray = DigitalSwitchArray(digitalSwitchArraySettings)
	gui.cameraWindow = VTK2dWindow(pos = (6, 1), size = (600, 500), \
		name = 'AndorCam Brightfield', statusBar = True)
	gui.cameraWindow2 = VTK2dWindow(pos = (6, 405), size = (600, 500), \
		name = 'AndorCam Fluorescence', statusBar = True)
	cam = AndorClara(andorSettings, 1e-3, [0, 1039, 0, 1391], (1, 1), \
		(False, False), True)
	cameraManager = CameraManagerBrightFluoDigitalSwitch(cam, \
		[gui.cameraWindow, gui.cameraWindow2], digitalSwitchArray, doubleDisplaySettings, None)
#	cameraManager = CameraManager(cam, [gui.cameraWindow])

	cam.changeObjective('63x')
	cam.open()
	cameraManager.start()
	cameraManager.centerQuadrant()
	cameraManager.setContinuousAutoscale(True)

	gui.cameraControlWindow = CameraControlWindow(cameraManager, \
		pos = (477, 1), title = 'AndorClara control')
	gui.shellWindow.todoOnClose.extend([\
		lambda : cameraManager.setState('stop'), \
		cam.close, gui.cameraWindow.Destroy, gui.cameraWindow2.Destroy])


if startScopeManager:
	
	scopeManager = ScopeManager(niDAQdll, device = 1, \
		channels = (0, 1, 2, 3, 4, 5), definitions = niDAQdefinitions, \
		sampleRate = 100000, numberOfSamples = 10000)
	gui.scopeControlWindow = ScopeControlWindow(scopeManager, pos = (514, 363))

	scopeManager.scopeInput.setStartTriggerDelayUnits('ticks')
	# 34 = 2(scanner delay) + 32(time delay for output = 1.6e-6 s)
	scopeManager.scopeInput.setStartTriggerDelay(34)

	scopeManager.start()

	gui.shellWindow.todoOnClose.extend([ \
		lambda : scopeManager.setState('stop', updateGUI = False)])

	scopeManager.addScopeWindow([0, 1, 2], (885, 1), (400, 600), 'x, y, z')
	scopeManager.addScopeWindow([3, 4, 5], (1280, 1), (400, 600), 'x2, y2, z2')
	scopeManager.scopeWindows[0]['window'].setFontFactor(0.8)
	scopeManager.scopeWindows[1]['window'].setFontFactor(0.8)


if startPiezo:

	piezo = MCLPiezo(piezoSettings)
	gui.piezoControlWindow = PositionerControlWindow(piezo, \
		pos = (234, 765), title = 'Nanostage piezo')

	if startCamera:
		for window in [gui.logWindow, gui.cameraWindow, gui.cameraWindow2,\
			gui.cameraControlWindow]: #,gui.cameraWindow2]:
			setPositionerKeyTable(window, gui.piezoControlWindow)

	gui.shellWindow.todoOnClose.append( \
		lambda : piezo.close(updateGUI = False))
	
	
if startGalvo:
	
	galvos = AnalogPositioner(niDAQdll, galvoSettings)
	gui.galvoControlWindow = PositionerControlWindow( \
   		galvos, pos = (7, 765), title = 'Galvos')
	
	if startScopeManager:
		galvos.waveFormOutput.setReferenceClockSource( \
			scopeManager.scopeInput.getMasterTimebaseSource())
		galvos.waveFormOutput.setReferenceClockRate( \
			scopeManager.scopeInput.getMasterTimebaseRate())

	galvos.open()


if startAOD:
	
	AOD = AnalogPositioner(niDAQdll, AODsettings)
	gui.AODControlWindow = PositionerControlWindow( \
		AOD, pos = (461, 765), title = 'AOD')
	
	if startScopeManager:
		AOD.waveFormOutput.setReferenceClockSource( \
			scopeManager.scopeInput.getMasterTimebaseSource())
		AOD.waveFormOutput.setReferenceClockRate( \
			scopeManager.scopeInput.getMasterTimebaseRate())

#	AOD.open()


if startPFMwithAOD:

	pfm = PFMwithLaserScanner(scopeManager, cameraManager, piezo, AOD)
	gui.pfmControlWindow = PFMControlWindow(pfm, pos = (2011, 0))


if startTrajectoryController:
	
	trajectoryController = TrajectoryController()
	gui.trajectoryControlWindow = \
		TrajectoryControlWindow(trajectoryController, (1679, 0))
	
	if 'galvos' in dir():
		trajectoryController.addPositioner(galvos, 'Galvos')
	if 'AOD' in dir():
		trajectoryController.addPositioner(AOD, 'AOD')


if startMultiplexedAnalogPositioner:
	if 'trajectoryController' in dir():
		multiplexer = MultiplexedAnalogPositioner(multiplexerSettings, trajectoryController)



gui.mainLoop()





""" old shit """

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


## ***** Laser power control *****
#
#laser = Devices.Laser(Settings.DataIO.dllpath, Settings.Devices.Laser.PfmEmbl)
#gui.laserControlWindow = GUIElements.LaserControlWindow(laser, (0,0))


#""" MultiTrap """
#
#multi = Controllers.MultiTrap(sampleRate=10000, power2=1, trajectoryName = 'MultiTrap', \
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



