
""" Piezo has to be started after camera, but does not explicitly need it. """

""" Galvo/AOD has to be started after scopeManager, but does not explicitly need it. """
""" AOD has to be started after Galvo. Only AOD2channel works together with galvos. """

""" MultiplexedAnalogPositioner needs a trajectory controller. """


######		SETTINGS		##########

startTheoryControlWindow = True
startCamera = True
startScopeManager = False
startPiezo = True
startGalvo = True

startAOD = False
startMicroscope = True			### NEEDS CAMERA !
startPFM = False			# Starts a PFM without laser positioner.
startPFMwithAOD = False					# Needs scopeManager, camera, piezo, AOD

startPFMwithGalvos = False				## DO NOT START BOTH PFMS !!!
startTrajectoryController = False

startNIDAQmxPositioner = False
startLaserControl = False


#startMultiplexedAnalogPositioner = False






#####		M A I N  - general usage or multiple used			######

import MicroscopyPython as M
from MicroscopyPython import Definitions, Settings
from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow
from MicroscopyPython.Positioners import AnalogPositioner
from MicroscopyPython.wxGlade.PositionerControlWindow import \
	PositionerControlWindow, setPositionerKeyTable
from MicroscopyPython.Microscopes.PhotonicForceMicroscope import PFMwithLaserScanner
from MicroscopyPython.wxGlade import PFMControlWindow

import numpy as N
import pylab as P

M.application = MicPyWxApplication()
gui = M.application
gui.logWindow = LogWindow()



if startTheoryControlWindow:
	""" Loads the theory control window. """
	
	from MicroscopyPython.Controllers.TheoryController import TheoryController
	from MicroscopyPython.wxGlade import TheoryControlWindow
	
	theory = TheoryController(stats = None)
	gui.theoryControlWindow = TheoryControlWindow(theory)


if startCamera:
	""" Starts the main camera together with a camera manager. """
	
	from MicroscopyPython.Cameras.AndorClara import AndorClara
	from MicroscopyPython.HardwareManagers.CameraManagers import \
		CameraManagerBrightFluoDigitalSwitch
	from MicroscopyPython.NIDAQmx import DigitalSwitchArray
	from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
	from MicroscopyPython.wxGlade import CameraControlWindow
	from MicroscopyPython.FormBuilder.AndorClaraControl import AndorClaraControl
	
	andorSettings = Settings.Cameras.AndorClara
	doubleDisplaySettings = Settings.Managers.CameraManagerBrightFluoDigitalSwitch.LabA2
	digitalSwitchArraySettings = Settings.NIDAQmx.DigitalSwitchArray.LabA2
	
	digitalSwitchArray = DigitalSwitchArray(digitalSwitchArraySettings)
	gui.cameraWindow = VTK2dWindow(title = 'AndorCam Brightfield', statusBar = True)
	gui.cameraWindow2 = VTK2dWindow(title = 'AndorCam Fluorescence', statusBar = True)
	cam = AndorClara(andorSettings, 1e-3, [0, 1039, 0, 1391], (1, 1), \
		(True, True), True)
	cameraManager = CameraManagerBrightFluoDigitalSwitch(cam, \
		[gui.cameraWindow, gui.cameraWindow2], digitalSwitchArray, doubleDisplaySettings, 'wx')
	
	cameraManager.setBitDepthAdaptation(True)
	gui.cameraWindow.setDynamicResize(True)
	gui.cameraWindow2.setDynamicResize(True)

	cam.changeObjective('63x')
	cam.open()
	cameraManager.start()
	cameraManager.centerQuadrant()
	cameraManager.setContinuousAutoscale(True)

	gui.cameraControlWindow = CameraControlWindow(cameraManager, title = 'AndorClara control')
	gui.andorClaraControl = AndorClaraControl(cameraManager)
	gui.cameraControlWindow.streamFormatRadioBox.SetSelection(n = 3)
	cameraManager.showAxes(True)

if startScopeManager:
	from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
	from MicroscopyPython.wxGlade import ScopeControlWindow
	
	niDAQdll = Settings.NIDAQmx.dllpath
	niDAQdefinitions = Definitions.NIDAQ.PCI6133
	
	scopeManager = ScopeManager(device = 1, \
		channels = (0, 1, 2, 3, 4, 5, 6), definitions = niDAQdefinitions, \
		sampleRate = 100000, numberOfSamples = 10000)
	#scopeManager = ScopeManager(device = 3, \
	#	channels = (0,), definitions = niDAQdefinitions, \
	#	sampleRate = 10000, numberOfSamples = 1000)
	gui.scopeControlWindow = ScopeControlWindow(scopeManager, pos = (514, 363))

	scopeManager.scopeInput.setStartTriggerDelayUnits('ticks')
	# 34 = 2(scanner delay) + 32(time delay for output = 1.6e-6 s)
	scopeManager.scopeInput.setStartTriggerDelay(34)

	scopeManager.start()

	scopeManager.addScopeWindow([0, 1, 2], (0, 0), (800, 1200), 'QPD 1x, QPD 1y, QPD 2z')
	#scopeManager.addScopeWindow([0], (0, 0), (800, 1200), 'x, y, z')
	scopeManager.addScopeWindow([3, 4, 5, 6], (0, 0), (800, 1200), 'QPD 2x, QPD 2y, QPD 1z, reference diode')
	scopeManager.scopeWindows[0]['window'].setFontFactor(0.8)
	scopeManager.scopeWindows[1]['window'].setFontFactor(0.8)
	scopeManager.setTiming(finite = False)


if startPiezo:
	from MicroscopyPython.Positioners import MCLPiezo
	piezoSettings = Settings.Positioners.MCLPiezo.LabA2
	
	piezo = MCLPiezo(piezoSettings)
	gui.piezoControlWindow = PositionerControlWindow(piezo, \
		title = 'Nanostage piezo')

	if startCamera:
		for window in [gui.logWindow, gui.cameraWindow, gui.cameraWindow2,\
			gui.cameraControlWindow]: #,gui.cameraWindow2]:
			setPositionerKeyTable(window, gui.piezoControlWindow)
	
	
if startGalvo:
	
	#galvoSettings = Settings.Positioners.AnalogPositioner.LabA2.GalvosMarkus
	galvoSettings = Settings.Positioners.AnalogPositioner.LabA2.GalvosMarkus
	
	galvos = AnalogPositioner(galvoSettings)
	gui.galvoControlWindow = PositionerControlWindow( \
   		galvos, title = 'Galvos')
	
	if startScopeManager:
		galvos.waveFormOutput.setReferenceClockSource( \
			scopeManager.scopeInput.getMasterTimebaseSource())
		galvos.waveFormOutput.setReferenceClockRate( \
			scopeManager.scopeInput.getMasterTimebaseRate())

	galvos.open()
	galvos.moveAbs([-20e-6, -20e-6])


if startAOD:
	
	AODsettings = Settings.Positioners.AnalogPositioner.LabA2.AOD2channels
		
	AOD = AnalogPositioner(AODsettings)
	gui.AODControlWindow = PositionerControlWindow( \
		AOD, title = 'AOD')
	
#	if startScopeManager:
#		AOD.waveFormOutput.setReferenceClockSource( \
#			scopeManager.scopeInput.getMasterTimebaseSource())
#		AOD.waveFormOutput.setReferenceClockRate( \
#			scopeManager.scopeInput.getMasterTimebaseRate())

#	AOD.open()


if startPFM:
	from MicroscopyPython.Microscopes.PhotonicForceMicroscope import PFM
	
	pfm = PFM(scopeManager, cameraManager, piezo)
	gui.pfmControlWindow = PFMControlWindow(pfm)


if startPFMwithGalvos:

	pfm = PFMwithLaserScanner(scopeManager, cameraManager, piezo, galvos)
	gui.pfmControlWindow = PFMControlWindow(pfm)
	pfm.moveTrapAccordingToDrag()


if startPFMwithAOD:

	pfm = PFMwithLaserScanner(scopeManager, cameraManager, piezo, AOD)
	gui.pfmControlWindow = PFMControlWindow(pfm)
	pfm.moveTrapAccordingToDrag()
	
if startMicroscope:
	from MicroscopyPython.Microscopes.Microscope import Microscope
	from MicroscopyPython.wxGlade.MicroscopeControlWindow import MicroscopeControlWindow
	
	if not startPFM and not startPFMwithGalvos and not startPFMwithAOD:
		mic = Microscope(cameraManager, piezo)
	else:
		mic = pfm
	gui.microscopeControlWindow = MicroscopeControlWindow(mic)

if startNIDAQmxPositioner:
	from MicroscopyPython.MultiPositioners.NIDAQmxPositioner import NIDAQmxPositioner
	from MicroscopyPython.FormBuilder.NIDAQmxPositioner import TrapControl
	
	s = Settings.Positioners.NIDAQmxPositioner.LabA2.AODXYDeflectionAODXYIntensity
	if not pfm:
		pfm = None
	
	nidaqPos = NIDAQmxPositioner(s, scopeManager = scopeManager, cameraManager = cameraManager, \
		pfm = pfm, dummyMode = False, scopeWindows = True)
	gui.NIDAQmxControlWindow = TrapControl(nidaqPos)
	nidaqPos.activateSelectTrapByCtrlLeftDown()

if startTrajectoryController:
	from MicroscopyPython.Controllers.TrajectoryController import TrajectoryController
	from MicroscopyPython.wxGlade import TrajectoryControlWindow
	
	trajectoryController = TrajectoryController(scopeManager = scopeManager)
	gui.trajectoryControlWindow = \
		TrajectoryControlWindow(trajectoryController)
	
	if 'galvos' in dir():
		trajectoryController.addPositioner(galvos, 'Galvos')
	if 'AOD' in dir():
		trajectoryController.addPositioner(AOD, 'AOD')


if startLaserControl:
	from MicroscopyPython.Devices.Laser import Laser
	from MicroscopyPython.wxGlade.LaserControlWindow import LaserControlWindow
	
	laser = Laser(M.Settings.Devices.Laser.LabA2, controlWindow=LaserControlWindow)


#if startMultiplexedAnalogPositioner:
	#from MicroscopyPython.MultiPositioners import MultiplexedAnalogPositioner
	#multiplexerSettings = Settings.MultiPositioners.MultiplexedAnalogPositioner.LabA2

#	if 'trajectoryController' in dir():
#		multiplexer = MultiplexedAnalogPositioner(multiplexerSettings, trajectoryController)


# TEST

#laserPowerSettings = Settings.Positioners.AnalogPositioner.LabA2.LaserPower

#laser = AnalogPositioner(laserPowerSettings)
#gui.laserControlWindow = PositionerControlWindow( \
#	laser, title = 'Laser')
	
#if startScopeManager:
#	laser.waveFormOutput.setReferenceClockSource( \
#		scopeManager.scopeInput.getMasterTimebaseSource())
#	laser.waveFormOutput.setReferenceClockRate( \
#		scopeManager.scopeInput.getMasterTimebaseRate())

#laser.open()
#trajectoryController.addPositioner(laser, 'Laser')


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
#laser = Devices.Laser(Settings.NIDAQmx.dllpath, Settings.Devices.Laser.PfmEmbl)
#gui.laserControlWindow = GUIElements.LaserControlWindow(laser, (0,0))


#""" MultiTrap """
#
#multi = Controllers.MultiTrap(sampleRate=10000, power2=1, trajectoryName = 'MultiTrap', \
#	trajectoryController = trajectoryController, \
#	cameraManager = cameraManager)


""" Temperature Sensor """

#from MicroscopyPython.HardwareManagers.TemperatureManager import TemperatureManager
#from MicroscopyPython.Devices.HygrosensTemperatureSensor import HygrosensTemperatureSensor
#tempSensor = ts = HygrosensTemperatureSensor('COM7')
#tempSensor.open()
#tempManager = tm = TemperatureManager(tempSensor)
#gui.shellWindow.todoOnClose.extend([ \
#	lambda : tempManager.setState('stop', updateGUI = False),
#	tempSensor.close])


""" start the whole thing """



############# TEST ########################


	

