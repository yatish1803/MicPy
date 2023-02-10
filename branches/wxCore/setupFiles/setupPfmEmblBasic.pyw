# ***** setupPFMEmblBasic.pyw *****

"""This file is a setup file for the EMBL PFM setup. It sets up the
very basic elemets of MicroscopyPython to control the hardware. For
more advanced uses see other setup files starting with
'setupPFMEmbl'."""

import numpy as N
import pylab as P

import MicroscopyPython as M
from MicroscopyPython import Display, GUIElements, \
	Microscopes, Positioners, Settings, wxGlade
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.Microscopes.Microscope import Microscope

# ***** setup a GUI *****

M.application = GUIElements.MicPyWxApplication( \
		shellPos = (1281, 619), shellSize = (640, 374))
gui = M.application

gui.logWindow = GUIElements.LogWindow(pos = (1922, 862))

# ***** setup camera *****

gui.cameraWindow = Display.VTK2dWindow(pos = (2090, 0), \
	size = (600, 500), name = 'Camera', statusBar = True)

from MicroscopyPython.Cameras.PVCamera import PVCamera
cam = PVCamera()
cam.magnification = \
   Settings.Cameras.PVCamera.PfmEmbl.magnification
cam.open()

cameraManager = CameraManager(cam, gui.cameraWindow)

gui.cameraControlWindow = wxGlade.CameraControlWindow(cameraManager, \
	pos = (2195, 389))

center = Settings.Cameras.PVCamera.PfmEmbl.laserCenterPixel
size = cam.getCenterQuadrantSize()
region = N.vstack((center - (size/2), center + (size/2)))
region = region.transpose().ravel()
cameraManager.setRegion(region, waitForSuccess = False)

cameraManager.start()

gui.shellWindow.todoOnClose.extend([\
	lambda : cameraManager.setState('stop'),
	cam.close,
	gui.cameraWindow.Close])

# ***** setup piezo *****

piezo = Positioners.JenaPiezo(Settings.Positioners.JenaPiezo)

gui.piezoControlWindow = wxGlade.PositionerControlWindow(piezo, \
	pos = (1922, 619), title = 'Piezo')

for window in [gui.logWindow, gui.cameraWindow, \
	gui.cameraControlWindow]:
	wxGlade.setPositionerKeyTable(window, gui.piezoControlWindow)

gui.shellWindow.todoOnClose.append( \
	lambda : piezo.close(updateGUI = False))

if __name__ == "__main__":
	# If no other hardware is available, build up a simple
	# Microscope object:
	mic = Microscope(cameraManager, piezo)
	
	gui.microscopeControlWindow = \
		GUIElements.MicroscopeControlWindow(mic, pos = (2347, 681))
	# ***** start the whole thing *****
	gui.mainLoop()

