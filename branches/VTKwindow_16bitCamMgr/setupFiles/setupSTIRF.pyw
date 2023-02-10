#***** setupSTIRF.pyw *****

# This file will make the hardware and MicroscopyPython accessible

import numpy as N
import pylab as P

import MicroscopyPython as M
from MicroscopyPython.Utilities import load, store
from MicroscopyPython import Settings 


# ***** setup a GUI *****

from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow

M.application = MicPyWxApplication()
gui = M.application
gui.logWindow = LogWindow()


# ***** setup Camera + cameraManager + cameraWindow *****

from MicroscopyPython.Cameras.DCAMCamera import DCAMCamera
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.wxGlade import CameraControlWindow

cam = DCAMCamera(expTime = 8.5e-3, region = (0, 1023, 0, 1343))
cam.magnification = N.array((63.6e-9, 63.6e-9)) 
cam.open()

gui.cameraWindow = VTK2dWindow(pos = (0, -25), \
 	size = (200, 200), title = 'Hamamatsu Cam', statusBar = True)

cameraManager = CameraManager(cam, gui.cameraWindow, displayManager = None)
cameraManager.start()
cm = cameraManager
# cm.autoscale(gui.cameraWindow)

gui.cameraControlWindow = CameraControlWindow(cameraManager, \
	pos = (2145, 112), title = 'Hamamatsu-Cam control')
# gui.shellWindow.todoOnClose.extend([
# 	lambda : cameraManager.setState('stop'), cam.close, gui.cameraWindow.Close])

# loading standard measurement regions
cm.getImagePipeline(0).setContinuousAutoscale(True)
for name in ['measurement region 1', 'measurement region 2', \
			 'measurement region 3']:
	path = 'D:\\Philipp\\to load for MicPy\\regions\\' + name
	region = load(path)
	cm.addRegion(region, name)


# ***** setup SLM-Window *****

from MicroscopyPython.Displays.Direct2dWindow import Direct2dWindow
#from MicroscopyPython.Displays.WxGlFrame import MinimalWxGlFrame

hologramSize = (768, 1024)
pos = (2560,0)
#gui.slmWindow = MinimalWxGlFrame(gui.shellWindow, \
#					frameSize = hologramSize, pos = pos, title = 'slmWindow')
#gui.slmWindow.SetWindowStyle(wx.BORDER_NONE)
#gui.slmWindow.SetWindowStyle(wx.STAY_ON_TOP)
gui.slmWindow = Direct2dWindow('slmWindow', \
				pos, size = hologramSize[-1::-1])
gui.slmWindow.ShowFullScreen(True)


# ***** setup hologramController + controlWindow *****
from MicroscopyPython.Controllers.HologramController import HologramController

hologramController = HologramController(gui.slmWindow, cameraManager)
hc = hologramController
#hc._addCheckWindow(hologramSize)
#hc.checkWindow.SetPosition((150,0))


# ***** setup laser device (AOTF) *****

from MicroscopyPython.Devices.Laser import Laser
from MicroscopyPython.wxGlade.LaserControlWindow import LaserControlWindow

laser = Laser(Settings.Devices.Laser.STIRF_AOTF)
gui.laserControlWindow = LaserControlWindow(laser)


# ***** setup MIPOS 100 z-piezo for objective *****

from MicroscopyPython.Positioners import AnalogPositioner
from MicroscopyPython.wxGlade import PositionerControlWindow

mipos = AnalogPositioner(Settings.Positioners.AnalogPositioner.STIRF.Mipos100)
gui.miposControlWindow = PositionerControlWindow(mipos, (1350,0),\
												 'Mipos Objektivpiezo')
# gui.shellWindow.todoOnClose.append(lambda: mipos.close(updateGUI = False))
mipos.open(updateGUI = True)


# ***** setup polarisation rotator *****

from MicroscopyPython.Positioners import SMCI33Controller

polRotator = SMCI33Controller(Settings.Positioners.SMCI33Controller)
polRotator.open()
pr = polRotator
# gui.shellWindow.todoOnClose.append(lambda: pr.close(updateGUI = False))


# ***** setup STIRF-Microscope *****

from MicroscopyPython.Microscopes.STIRFMicroscope import STIRFMicroscope
from MicroscopyPython.FormBuilder.STIRFControlWindow import STIRFControlWindow
from MicroscopyPython.FormBuilder.STIRFfocusParamsControlWindow import \
    STIRFfocusParamsControlWindow

STIRFMicroscope = STIRFMicroscope(cameraManager, \
	hologramController, mipos, polRotator, laser, \
	'D:\\Philipp\\to load for MicPy\\psf_avg28_65,67nmPS')
stm = STIRFMicroscope
hc.displayHologram('singleSpot0deg')
gui.microscopeControlWindow = STIRFControlWindow(gui.shellWindow, stm, \
												 pos = (1840, 92))
gui.microscopeFocusParamsControlWindow = STIRFfocusParamsControlWindow( \
										gui.shellWindow, stm, pos = (1500, 210))
gui.microscopeFocusParamsControlWindow.Iconize()


# ***** Prosilica camera *****
# stm.startProsilicaCamera()
# stm.cmP.setState('off')
# stm.cameraControlWindowProsilica.Iconize()
# stm.cameraWindowProsilica.Iconize()


# ***** run!!! *****

gui.setTimeToZero()
gui.mainLoop()
