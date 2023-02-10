"""This file is a setup file for the EMBL PFM setup. It sets up the
basic things by importing setupPFMEmblBasic and then configures
more features for surface scanning experiments."""

from setupPfmEmblBasic import *
from MicroscopyPython import Controllers, DataIO, Definitions

from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
from MicroscopyPython.HardwareManagers.StatisticsManager import StatisticsManager
from MicroscopyPython.Microscopes.PhotonicForceMicroscope import PFMwithLaserScanner

# configure region acquisition as default
gui.cameraControlWindow.acquisitionAreaRadioBox.SetSelection(1)

# ***** setup data acquisition *****

daq = DataIO.nidaqDLL()

scopeManager = ScopeManager(daq, device = 1, \
	channels = (0, 1, 2, 4, 5, 6), \
	definitions = Definitions.NIDAQ.PCI6133, sampleRate = 2000, \
	numberOfSamples = 200)

gui.scopeControlWindow = wxGlade.ScopeControlWindow( \
   scopeManager, pos = (2216, 704))

gui.shellWindow.todoOnClose.extend([ \
   lambda : scopeManager.setState('stop', updateGUI = False)])

scopeManager.addScopeWindow([0, 1, 6], (1281, 0), (400, 600), \
    'x y z')
scopeManager.addScopeWindow([4, 5, 2], (1681, 0), (400, 600), \
    'x2, y2, z2')

scopeManager.start()

scopeManager.scopeWindows[0]['window'].setFontFactor(0.92)
scopeManager.scopeWindows[1]['window'].setFontFactor(0.92)

# ***** setup live statistics *****

pfmStats = StatisticsManager(scopeManager, longTerm = 1.0)

gui.histWindow = Display.Wave2dWindow( \
	(611, 509), (336, 281), 'histogram')

pfmStats.setHistogram2d('h01', channels = [3, 0], bins = 50, \
	ranges = [[-10, 10],[-10, 10]], averaging = 0.8, \
	window = gui.histWindow)

pfmStats.switchOnTodoItems(['generateHistograms2d', \
	'displayHistograms2d'])

gui.psdWindow0 = Display.Wave1dPlotWindow((611, 255), (337, 254), \
	'Power Spectral Density')
gui.psdWindow0.setSelection(3)
gui.psdWindow0.setScale(logX = True, logY = True)
gui.psdWindow0.setYRange(1e-15, 1e-5)

pfmStats.addPsdWindow(gui.psdWindow0)

pfmStats.start()

gui.shellWindow.todoOnClose.append( \
	lambda: pfmStats.setState('stop', updateGUI = False))

gui.statisticsControlWindow = \
	GUIElements.StatisticsControlWindow(pfmStats, (611, 0))
pfmStats.setState('off')

# ***** create mirror interface *****

positionerSettings = Settings.Positioners.AnalogPositioner.PfmEmbl
scanner = Positioners.AnalogPositioner(daq, \
	positionerSettings.GalvosWithPowerModulation)
scanner.position = N.array((0.0, 0.0, 40e-3))

waveOutput = scanner.waveFormOutput
timebaseSource = scopeManager.scopeInput.getMasterTimebaseSource()
waveOutput.setReferenceClockSource(timebaseSource)
timebaseRate = scopeManager.scopeInput.getMasterTimebaseRate()
waveOutput.setReferenceClockRate(timebaseRate)
scopeManager.scopeInput.setStartTriggerDelayUnits('ticks')

# 34 = 2(scanner delay) + 32(time delay for output = 1.6e-6 s)
scopeManager.scopeInput.setStartTriggerDelay(34)

gui.scannerControlWindow = wxGlade.PositionerControlWindow( \
   scanner, pos = (383, 510), title = 'laserScanner')

# ***** build trajectoryController *****

trajectoryController = Controllers.TrajectoryController(scopeManager)
gui.trajectoryControllerControlWindow = \
	wxGlade.TrajectoryControlWindow( \
	trajectoryController, (948, 0))
trajectoryController.addPositioner(scanner, 'laserScanner')

## ***** create a PFM object *****
#
pfm = PFMwithLaserScanner(scopeManager, cameraManager, \
	piezo, scanner)
pfm.scanSettings['avg'] = scopeManager.channels
pfm.scanSettings['std'] = scopeManager.channels

gui.microscopeControlWindow = \
	GUIElements.MicroscopeControlWindow(pfm, pos = (948, 782))

gui.pfmControlWindow = wxGlade.PFMControlWindow(pfm, pos = (948, 400))

trajectoryController.addPositioner(pfm, 'pfm')

# ***** Theory controller *****

theory = Controllers.TheoryController(pfm = pfm, stats = None)
gui.theoryControlWindow = \
	wxGlade.TheoryControlWindow(theory, (230, 0))

# ***** start the whole thing *****

gui.mainLoop()

