#***** setupDummySTIRF.py *****

# This file will make the hardware and MicroscopyPython accessible
# It will not load any managers - this is just to provide the basic hardware
# implementation and windows for running scripts that need to access the SLM,
# the NIDAQ-Card and the Camera. A potential application is to run a script 
# that scans the mirror while taking a picture with the DCAM-Camera or a 
# stack of pictures aditionally using a 1D-piezo.

import numpy as N
import pylab as P

import MicroscopyPython as M
from MicroscopyPython import Display, wxGlade, Controllers,\
      GUIElements, Devices, Settings, Microscopes
from MicroscopyPython.HardwareManagers import CameraManagers
from MicroscopyPython.Cameras.DummyCamera import DummyCamera
from MicroscopyPython.Displays import Direct2dWindow
#from MicroscopyPython.Displays import wxPygletFrame
from MicroscopyPython.Microscopes.STIRFMicroscope import STIRFMicroscope

M.application = GUIElements.MicPyWxApplication(shellPos = (0,600), \
 shellSize = (700,380))
gui = M.application
gui.logWindow = GUIElements.LogWindow(pos = (700, 840))


# ***** setup dummy camera + cameraManager + cameraWindow *****
#cam = DummyCamera(imageFolder = \
# 'I:\\Programming\\MicPy - personal projects etc\\Skripte & Projekte & Tests\\DummyImages')
cam = DummyCamera()
cam.open()
gui.shellWindow.todoOnClose.append(cam.close)

gui.cameraWindow = Display.VTK2dWindow(pos = (1, 1), size = (200, 200))
gui.shellWindow.todoOnClose.append(gui.cameraWindow.Close)

cameraManager = CameraManagers.CameraManager(cam, gui.cameraWindow)
cameraManager.centerQuadrant(waitForSuccess = False)
cameraManager.start()
cm = cameraManager

gui.cameraControlWindow = wxGlade.CameraControlWindow(cameraManager, \
	title = 'dummy camera', pos = (873, 70))

gui.shellWindow.todoOnClose.extend([
	lambda : cameraManager.setState('stop'), \
	gui.cameraWindow.Close])

# ***** setup SLM-Window *****
hologramSize = (768, 1024)
#gui.slmWindow = wxPygletFrame.WxPygletFrame( \
# M.application.shellWindow, 'slmWindow', size = hologramSize[-1::-1], \
# pos = (50,50))
#gui.slmWindow.Show(True)
gui.slmWindow = Direct2dWindow.Direct2dWindow('slmWindow', (50,50), \
					size = hologramSize[-1::-1])

#gui.slmWindow = wxPygletFrame.WxPygletFrame( \
# M.getShell(), 'slmWindow', size = hologramSize[-1::-1], \
# pos = (50,50))
#gui.slmWindow.Show(True)
#gui.slmWindow = Display.Direct2dWindow('slmWindow', (50,50), \
#					size = hologramSize[-1::-1])


# ***** setup hologramController + controlWindow *****
#Settings.Controllers.HologramController.correctionHologramPath = \
#   'I:\\Programming\\to load for MicPy\\correction hologram\\'
#Settings.Controllers.HologramController.maxPeriodHolosPath = \
#   'I:\\Programming\\to load for MicPy\\maxPeriod_3directions_3phases\\'
   
hologramController = Controllers.HologramController( \
                        gui.slmWindow, cameraManager)
hc = hologramController


# ***** setup aotf dummy + controlWindow *****

#aotf = Devices.Laser(daq, Settings.Devices.Laser.STIRF_AOTF)
#gui.aotfControlWindow = GUIElements.LaserControlWindow(aotf, (200,0))

# ***** setup piezo dummy + controlWindow *****

#mipos = M.DummyPiezo(Settings.Positioners.DummyPiezo)
#gui.miposControlWindow = wxGlade.PositionerControlWindow( \
#                  mipos, (0,0), 'Mipos Objektivpiezo')

# ***** setup STIRF-Microscope *****

#STIRFMicroscope = STIRFMicroscope(cameraManager, \
#	hologramController, mipos, aotf)

# ***** run!!! *****

gui.mainLoop()
