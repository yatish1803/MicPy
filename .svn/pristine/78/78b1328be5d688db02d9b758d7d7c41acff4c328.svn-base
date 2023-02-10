# ***** setupPFMLabA2Basic.pyw *****

"""This file is a setup file for the LabA2 setup. It sets up the
very basic elemets of MicroscopyPython to control the hardware. For
more advanced uses see other setup files starting with
'setupPFMEmbl'."""

from MicroscopyPython import Settings, wxGlade
from MicroscopyPython.Cameras.AndorClara import AndorClara
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.GUIElements import MicPyWxApplication, LogWindow, \
	MicroscopeControlWindow
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.Microscopes.Microscope import Microscope
from MicroscopyPython.Positioners import MCLPiezo
from MicroscopyPython.wxGlade.CameraControlWindow import CameraControlWindow
from MicroscopyPython.wxGlade.PositionerControlWindow import \
	setPositionerKeyTable
import MicroscopyPython as M
import numpy as N
import pylab as P


# ***** setup a GUI *****

M.application = MicPyWxApplication( \
	shellPos = (119, 643), shellSize = (705, 407))
gui = M.application
gui.logWindow = LogWindow(pos = (1681, 832))

# ***** setup camera *****

gui.cameraWindow = VTK2dWindow(pos = (119, 0), \
	size = (600, 500), name = 'AndorClara', statusBar = True)

cam = AndorClara(Settings.Cameras.AndorClara, \
    1e-3, [346, 692, 462, 924], (1, 1), \
    flipped = (True, True), sequentialMode = True)
cam.open()

cameraManager = CameraManager(cam, gui.cameraWindow)
cameraManager.start()
cameraManager.showAxes()
cm = cameraManager

gui.cameraControlWindow = CameraControlWindow(cameraManager, \
	pos = (825, 643), title = 'AxioCam control')

gui.shellWindow.todoOnClose.extend([\
	lambda : cameraManager.setState('stop'),
	cam.close,
	gui.cameraWindow.Close])

# ***** setup nanostage *****

nanostage = MCLPiezo(M.Settings.Positioners.MCLPiezo.LabA2)
gui.nanostageControlWindow = wxGlade.PositionerControlWindow( \
	nanostage, pos = (1454, 400), title = 'Nanostage')

for window in [gui.logWindow, gui.cameraWindow, \
	gui.cameraControlWindow]:
	setPositionerKeyTable(window, \
		gui.nanostageControlWindow)

gui.shellWindow.todoOnClose.append( \
	lambda : nanostage.close(updateGUI = False))

if __name__ == "__main__":
	# If no other hardware is available, build up a simple
	# Microscope object:
	mic = Microscope(cameraManager, nanostage)
	
	gui.microscopeControlWindow = \
		MicroscopeControlWindow(mic, pos = (1215, 643))
	# ***** start the whole thing *****
	gui.mainLoop()

