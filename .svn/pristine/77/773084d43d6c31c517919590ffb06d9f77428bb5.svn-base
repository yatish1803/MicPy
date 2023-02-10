# ***** setupPFMLabA2Basic.pyw *****

"""This file is a setup file for the LabA2 setup. It sets up the
very basic elemets of MicroscopyPython to control the hardware. For
more advanced uses see other setup files starting with
'setupPFMEmbl'."""

from MicroscopyPython import Settings
from MicroscopyPython.Cameras.AndorClara import AndorClara
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.Microscopes.Microscope import Microscope
from MicroscopyPython.Positioners import MCLPiezo
from MicroscopyPython.wxGlade.CameraControlWindow import CameraControlWindow
from MicroscopyPython.wxGlade.MicroscopeControlWindow import \
	MicroscopeControlWindow
from MicroscopyPython.wxGlade.PositionerControlWindow import \
	setPositionerKeyTable, PositionerControlWindow
from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow
import MicroscopyPython as M
import numpy as N #@UnusedImport
import pylab as P #@UnusedImport


# ***** setup a GUI *****

M.application = app = MicPyWxApplication()
logWindow = LogWindow()

# ***** setup camera *****

cameraWindow = VTK2dWindow(title='Bright field', statusBar=True)

cam = AndorClara(Settings.Cameras.AndorClara, \
    1e-3, [346, 692, 462, 924], (1, 1), \
    flipped = (True, True), sequentialMode = True)
cam.open()

cameraManager = CameraManager(cam, cameraWindow)
cameraManager.start()
cameraManager.showAxes()
cm = cameraManager

cameraControlWindow = CameraControlWindow(cameraManager, title='Camera control')

# ***** setup nanostage *****

nanostage = MCLPiezo(M.Settings.Positioners.MCLPiezo.LabA2)
nanostageControlWindow = PositionerControlWindow(nanostage, title='Nanostage')

for window in [logWindow, cameraWindow, cameraControlWindow]:
	setPositionerKeyTable(window, nanostageControlWindow)

if __name__ == "__main__":
	# If no other hardware is available, build up a simple
	# Microscope object:
	mic = Microscope(cameraManager, nanostage)
	
	microscopeControlWindow = MicroscopeControlWindow(mic)
	# ***** start the whole thing *****
	app.mainLoop()

