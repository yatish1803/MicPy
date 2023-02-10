#***** setupSTIRF.pyw *****

# This file will make the hardware and MicroscopyPython accessible

import numpy as N
import pylab as P

import MicroscopyPython as M
from MicroscopyPython import Display,  wxGlade, Controllers,\
	GUIElements, Devices, Settings, Positioners, \
	DataIO
from MicroscopyPython.Cameras.DCAMCamera import DCAMCamera
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.Displays.Direct2dWindow import Direct2dWindow
#from MicroscopyPython.Displays.WxGlFrame import MinimalWxGlFrame
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.Microscopes.STIRFMicroscope import STIRFMicroscope
#import wx
from MicroscopyPython.Utilities import load, store


M.application = GUIElements.MicPyWxApplication(shellPos = (1280, 644), \
							shellSize = (700,380))
gui = M.application
gui.logWindow = GUIElements.LogWindow(pos = (2160, 887))


# ***** setup Camera + cameraManager + cameraWindow *****

cam = DCAMCamera(expTime = 8.5e-3, region = (0, 1023, 0, 1343))
cam.magnification = N.array((65.67e-9, 65.67e-9)) 
cam.open()

gui.cameraWindow = VTK2dWindow(pos = (0, -25), \
	size = (200, 200), name = 'Hamamatsu Cam', statusBar = True)

cameraManager = CameraManager(cam, [gui.cameraWindow], displayManager = None)
cameraManager.start()
cm = cameraManager

gui.cameraControlWindow = wxGlade.CameraControlWindow(cameraManager, \
	pos = (2145, 112), title = 'Hamamatsu-Cam control')
gui.shellWindow.todoOnClose.extend([
	lambda : cameraManager.setState('stop'), cam.close, gui.cameraWindow.Close])

# loading standard measurement regions
for name in ['measurement region 1', 'measurement region 2', \
			 'measurement region 3']:
	path = 'D:\\Philipp\\to load for MicPy\\regions\\' + name
	region = load(path)
	cm.addRegion(region, name)

# ***** setup SLM-Window *****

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

hologramController = Controllers.HologramController(gui.slmWindow, \
													cameraManager)
hc = hologramController
#hc._addCheckWindow(hologramSize)
#hc.checkWindow.SetPosition((150,0))


# ***** setup laser device (AOTF) *****

daq = DataIO.nidaqDLL()
laser = Devices.Laser(daq, Settings.Devices.Laser.STIRF_AOTF)
gui.laserControlWindow = GUIElements.LaserControlWindow(laser, (1765,0))


# ***** setup MIPOS 100 z-piezo for objective *****

mipos = Positioners.AnalogPositioner(daq, \
		Settings.Positioners.AnalogPositioner.STIRF.Mipos100)
gui.miposControlWindow = wxGlade.PositionerControlWindow(mipos, \
						   (1350,0), 'Mipos Objektivpiezo')
gui.shellWindow.todoOnClose.append(lambda: mipos.close(updateGUI = False))
mipos.open(updateGUI = True)


# ***** setup polarisation rotator *****

polRotator = Positioners.SMCI33Controller( \
						Settings.Positioners.SMCI33Controller)
polRotator.open()
pr = polRotator
gui.shellWindow.todoOnClose.append(lambda: pr.close(updateGUI = False))


# ***** setup STIRF-Microscope *****

STIRFMicroscope = STIRFMicroscope(cameraManager, \
	hologramController, mipos, polRotator, laser, daq, \
	'D:\\Philipp\\to load for MicPy\\psf_avg28_65,67nmPS')
stm = STIRFMicroscope
hc.displayHologram('singleSpot_6pp_0deg')
from MicroscopyPython.FormBuilder.STIRFControlWindow import STIRFControlWindow
gui.microscopeControlWindow = STIRFControlWindow(gui.shellWindow, stm, \
												 pos = (1840, 92))
from MicroscopyPython.FormBuilder.STIRFfocusParamsControlWindow import \
    STIRFfocusParamsControlWindow
gui.microscopeFocusParamsControlWindow = STIRFfocusParamsControlWindow( \
										gui.shellWindow, stm, pos = (1500, 210))
gui.microscopeFocusParamsControlWindow.Iconize()


# ***** Prosilica camera *****
stm.startProsilicaCamera()
stm.cmP.setState('off')
stm.cameraControlWindowProsilica.Iconize()
stm.cameraWindowProsilica.Iconize()


# ***** run!!! *****

gui.setTimeToZero()
gui.mainLoop()
