"""This file is a setup file for the EMBL PFM setup. It sets up the
basic things by importing setupPFMEmblBasic and then configures
more features for surface scanning experiments."""

from MicroscopyPython import Controllers, DataIO, Theory, Definitions, \
	GUIElements, Positioners, Settings, wxGlade
from MicroscopyPython.Cameras.AndorClara import AndorClara
from MicroscopyPython.Cameras.ProsilicaGigEv2 import ProsilicaGigE
from MicroscopyPython.DataIO import DigitalSwitchArray
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.HardwareManagers.CameraManagers import \
	CameraManagerDoubleDisplay, CameraManager
from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
from MicroscopyPython.Microscopes.PhotonicForceMicroscope import \
	PFMwithLaserScanner
from MicroscopyPython.MultiPositioners import MultiplexedAnalogPositioner
from MicroscopyPython.wxGlade.PositionerControlWindow import \
	PositionerControlWindow
import MicroscopyPython as M
import numpy as N
import pylab as P


""" GUI """

M.application = GUIElements.MicPyWxApplication( \
	shellPos = (149, 612), shellSize = (705, 407))
gui = M.application
gui.logWindow = GUIElements.LogWindow(pos = (1681, 832))
gui.logWindow.SetSize((640,138))


""" Data Acquisition """

digitalSwitchArray = DataIO.DigitalSwitchArray( \
	Settings.DataIO.DigitalSwitchArray.LabA2)

scopeManager = sm = ScopeManager(Settings.DataIO.dllpath, device = 1, \
   channels = (0, 1, 2, 3, 4, 5, 6, 7), \
   definitions = Definitions.NIDAQ.PCI6133, sampleRate = 2000, \
   numberOfSamples = 200)

gui.scopeControlWindow = wxGlade.ScopeControlWindow( \
   scopeManager, pos = (1681, 601))

scopeManager.start()
scopeManager.setState('off')

gui.shellWindow.todoOnClose.extend([ \
   lambda : scopeManager.setState('stop', updateGUI = False)])

scopeManager.addScopeWindow([0, 1, 2], (1681, 0), (400, 600), \
    'x y z')

#scopeManager.addScopeWindow([3, 4, 5], (2081, 0), (400, 600), \
#    'x2, y2, z2')
#
#scopeManager.addScopeWindow([6, 7], (2481, 0), (400, 400), \
#    'x3, y3')

scopeManager.scopeWindows[0]['window'].setFontFactor(0.92)
#scopeManager.scopeWindows[1]['window'].setFontFactor(0.92)
#scopeManager.scopeWindows[2]['window'].setFontFactor(0.92)

#pfmStats = StatisticsManager(scopeManager, \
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
#gui.psdWindow0.setSelection(0) #channel 0
#gui.psdWindow0.setScale(logX = True, logY = True)
#gui.psdWindow0.setYRange(1e-15, 1e-5)
#
#pfmStats.addPsdWindow(gui.psdWindow0)
#
#pfmStats.start()
#
#gui.shellWindow.todoOnClose.append( \
#	lambda: pfmStats.setState('stop', updateGUI = False))
#
#gui.statisticsControlWindow = \
#	GUIElements.StatisticsControlWindow(pfmStats, (2060, 601))


""" Camera """

# window for brightfield illumination
gui.cameraWindow = gui.cameraWindowBF = VTK2dWindow(pos = (746, 0), \
	size = (600, 500), name = 'AndorClara brightfield ', \
	statusBar = True)
# window for fluorescence illumination
gui.cameraWindowFL = VTK2dWindow(pos = (210, 0), \
	size = (600, 500), name = 'AndorClara fluorescence', \
	statusBar = True)

cam = AndorClara(M.Settings.Cameras.AndorClara, sequentialMode = True)
cam.changeObjective('63x')
cam.open()

cameraManager = CameraManagerDoubleDisplay(cam, \
	gui.cameraWindowBF, gui.cameraWindowFL, 'wx', \
	Settings.Managers.CameraManagerDoubleDisplay.LabA2, \
	digitalSwitchArray)

cameraManager.start()
cm = cameraManager

gui.cameraControlWindow = wxGlade.CameraControlWindow(cameraManager, \
	pos = (855, 658))
# window for BFP display
gui.cameraWindowBFP = VTK2dWindow(pos = (1218, 0), \
	size = (600, 500), name = 'Prosilica - BFP', \
	statusBar = True)

camBFP = ProsilicaGigE(M.Settings.Cameras.ProsilicaGigE.LabA2, \
	expTime = 1e-3, sequentialMode = True)
camBFP.open()

cameraManagerBFP = CameraManager(camBFP, gui.cameraWindowBFP, 'wx')

cameraManagerBFP.start()
cm2 = cameraManagerBFP
cm2.centerQuadrant()

gui.cameraControlWindowBFP = wxGlade.CameraControlWindow(cameraManagerBFP, \
	pos = (1269, 658))
gui.cameraControlWindowBFP.SetTitle('Prosilica control')

gui.shellWindow.todoOnClose.extend([\
	lambda : cameraManager.setState('stop'),
	lambda : cameraManagerBFP.setState('stop'),
	cam.close,
	camBFP.close,
	gui.cameraWindowBF.Close,
	gui.cameraWindowFL.Close,
	gui.cameraWindowBFP.Close,
	gui.cameraControlWindowBFP,
	gui.cameraControlWindow])


""" Nanostage """

nanostage = Positioners.MCLPiezo(Settings.Positioners.MCLPiezo.LabA2)
gui.nanostageControlWindow = PositionerControlWindow( \
	nanostage, pos = (1454, 400), title = 'Nanostage')

gui.shellWindow.todoOnClose.append( \
	lambda : nanostage.close(updateGUI = False))


""" Scan mirrors """

scanner = Positioners.AnalogPositioner(Settings.DataIO.dllpath, \
	Settings.Positioners.AnalogPositioner.LabA2.GalvosMarkus)

scanner.waveFormOutput.setReferenceClockSource( \
	scopeManager.scopeInput.getMasterTimebaseSource())
scanner.waveFormOutput.setReferenceClockRate( \
	scopeManager.scopeInput.getMasterTimebaseRate())

gui.scannerControlWindow = PositionerControlWindow( \
   scanner, pos = (1227, 400), title = 'LaserScanner')

scopeManager.scopeInput.setStartTriggerDelayUnits('ticks')
# 34 = 2(scanner delay) + 32(time delay for output = 1.6e-6 s)
scopeManager.scopeInput.setStartTriggerDelay(34)

trajectoryController = Controllers.TrajectoryController()
gui.trajectoryControlWindow = \
	wxGlade.TrajectoryControlWindow( \
	trajectoryController, (2080, 0))
trajectoryController.addPositioner(scanner, 'LaserScanner')

multiplexer = MultiplexedAnalogPositioner( \
	Settings.MultiPositioners.MultiplexedAnalogPositioner.LabA2, \
	trajectoryController)


""" PFM """

pfm = PFMwithLaserScanner(scopeManager, cameraManager, \
	nanostage, scanner)
pfm.scanSettings['avg'] = scopeManager.channels
pfm.scanSettings['std'] = scopeManager.channels

gui.microscopeControlWindow = \
	GUIElements.MicroscopeControlWindow(pfm, pos = (1013, 400))

gui.pfmControlWindow = wxGlade.PFMControlWindow(pfm, pos = (2414, 0))

trajectoryController.addPositioner(pfm, 'pfm')


""" Theory Control """

theory = Controllers.TheoryController(pfm = pfm, stats = None)
gui.theoryControlWindow = wxGlade.TheoryControlWindow(theory, (2881, 0))

## ***** Laser power control *****
#
#laser = Devices.Laser(Settings.DataIO.dllpath, Settings.Devices.Laser.PfmEmbl)
#gui.laserControlWindow = GUIElements.LaserControlWindow(laser, (0,0))


""" MultiTrap """

multi = Controllers.MultiTrap(sampleRate=10000, power2=1, trajectoryName = 'MultiTrap', \
	trajectoryController = trajectoryController, \
	cameraManager = cameraManager)


#""" Temperature Sensor """
#
#tempSensor = ts = Devices.HygrosensTemperatureSensor( \
#	Settings.Devices.TemperatureSensor.LabA2.portNumber)
#tempSensor.open()
#tempManager = tm = TemperatureManager(tempSensor)
#gui.shellWindow.todoOnClose.extend([ \
#	lambda : tempManager.setState('stop', updateGUI = False),
#	tempSensor.close])


#LED off
#digitalSwitchArray.switchOn([0],False)
""" start the whole thing """

gui.mainLoop()

