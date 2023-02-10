'''
Created on May 12, 2011

@author: marc
'''
from setupPfmEmblBasic import *

from MicroscopyPython import NIDAQmx
from MicroscopyPython.Microscopes.PhotonicForceMicroscope import PFMwithLaserScanner

daq = NIDAQmx.nidaqDLL()

# ***** create mirror interface *****
positionerSettings = Settings.Positioners.AnalogPositioner.PfmEmbl

scanner = Positioners.AnalogPositioner( \
	positionerSettings.GalvosWithPowerModulation)
scanner.position = N.array((0.0, 0.0, 40e-3))

gui.scannerControlWindow = wxGlade.PositionerControlWindow( \
   scanner, pos = (383, 510), title = 'laserScanner')

## ***** create a PFM object *****
pfm = PFMwithLaserScanner(scopeManager = None, cameraManager = cameraManager, \
	positioner = piezo, laserScanner = scanner)

gui.microscopeControlWindow = \
	GUIElements.MicroscopeControlWindow(pfm, pos = (948, 782))

gui.pfmControlWindow = wxGlade.PFMControlWindow(pfm, pos = (948, 400))
# ***** start the whole thing *****

gui.mainLoop()
