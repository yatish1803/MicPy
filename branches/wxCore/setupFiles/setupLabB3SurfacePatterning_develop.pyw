'''
Created on May 12, 2011

@author: marc
'''
from setupPfmEmblBasic import *

from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
from MicroscopyPython import Controllers, DataIO, Definitions
from MicroscopyPython.Microscopes.PhotonicForceMicroscope import PFMwithLaserScanner


daq = DataIO.nidaqDLL()




# ***** setup scope manager *****

scopeManager = ScopeManager(daq, device = 1, \
	channels = (0, 1, 2,3,4), \
	definitions = Definitions.NIDAQ.PCI6133, sampleRate = 2000, \
	numberOfSamples = 200)

gui.scopeControlWindow = wxGlade.ScopeControlWindow( \
   scopeManager, pos = (1683, 0))

gui.shellWindow.todoOnClose.extend([ \
   lambda : scopeManager.setState('stop', updateGUI = False)])



scopeManager.addScopeWindow([0, 1, 2], (1281, 0), (400, 600), \
    'x y z')
scopeManager.addScopeWindow([3, 4], (1281, 0), (400, 600), \
    'XY QPD2')

scopeManager.start()
scopeManager.scopeWindows[0]['window'].setFontFactor(0.92)

# ***** create mirror interface *****

positionerSettings = Settings.Positioners.AnalogPositioner.PfmEmbl

scanner = Positioners.AnalogPositioner( \
	positionerSettings.GalvosWithPowerModulation)
scanner.position = N.array((0.0, 0.0, 40e-3))

gui.scannerControlWindow = wxGlade.PositionerControlWindow( \
   scanner, pos = (383, 510), title = 'laserScanner')

## ***** create a PFM object *****

pfm = PFMwithLaserScanner(scopeManager = scopeManager, 
	cameraManager = cameraManager, \
	positioner = piezo, laserScanner = scanner)

gui.microscopeControlWindow = \
	GUIElements.MicroscopeControlWindow(pfm, pos = (791, 2))

gui.pfmControlWindow = wxGlade.PFMControlWindow(pfm, pos = (1010, 1))

## ***** create a trajectoryController object *****

trajectoryController = Controllers.TrajectoryController(scopeManager)
gui.trajectoryControllerControlWindow = \
	wxGlade.TrajectoryControlWindow( \
	trajectoryController, (948, 0))
trajectoryController.addPositioner(scanner, 'laserScanner')

# ***** create theory controller *****

theory = Controllers.TheoryController()
gui.theoryControlWindow = wxGlade.TheoryControlWindow(theory, \
	pos = (899, 396))

# ***** set position piezo, laser scanner, script window and camera windows*****

gui.scannerControlWindow.SetPosition((2095, 411))
gui.piezoControlWindow.SetPosition((2326, 410))
gui.scriptWindow.SetPosition((1927, 619))
gui.cameraControlWindow.SetPosition((1684, 242))
gui.cameraWindow.SetPosition((2090, 0))


# ***** start the whole thing *****



gui.mainLoop()
