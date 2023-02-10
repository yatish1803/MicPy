# -*- coding:utf-8 -*-
"""
Created on Nov 25, 2010

@author: psim
"""
import numpy as N
import pylab as P
from scipy.constants import *
from math import *

import MicroscopyPython as M


from MicroscopyPython.Cameras.SoliosMil import SoliosMil
from MicroscopyPython.Cameras.PF_DS1_80 import PF_DS1_80
from MicroscopyPython.Settings import Cameras
from MicroscopyPython.HardwareManagers import CameraManagers
from MicroscopyPython import GUIElements, Display, HardwareManagers, wxGlade



M.application = GUIElements.MicPyWxApplication( \
	shellPos = (0,614), \
	shellSize = (700,380))


cam = PF_DS1_80(Cameras.SoliosMil.SetupLabA4,\
	expTime = 100e-3, region = [0, 1023, 0, 1023], \
	binning = (1, 1), flipped = (False, False), maxValue = 4095, \
	sequentialMode = True)

cam.open()

# ***** setup camera manager *****
gui = M.application

gui.logWindow = GUIElements.LogWindow(pos = (1280,200))

gui.cameraWindow = Display.VTK2dWindow(pos = (100, 0), \
	size = (100, 100), name = 'Camera', statusBar = True)
gui.shellWindow.todoOnClose.append(gui.cameraWindow.Close)
#~ cam.setTimeout()
## cam.magnification = N.array([250.0e-09, 250.0e-09])
## #cam.triggerChannel = 3
## #cam.trigger = M.NIDAQmxImmediateSingleOutputTask(daq, \
## #	'Camera Trigger', 1, [3], N.array([[-10,10]]))

cameraManager = CameraManagers.CameraManager(cam, gui.cameraWindow)
gui.CameraManager = cameraManager
#cameraManager._switchOnTodoItem('waitForAcquisition', False)

gui.cameraControlWindow = wxGlade.CameraControlWindow(cameraManager, \
	pos = (1280,200))
gui.cameraControlWindow.cameraModeRadioBox.Disable()

gui.shellWindow.todoOnClose.extend([\
	lambda : cameraManager.setState('stop', updateGUI = False),
	cam.close,
	gui.cameraWindow.Close])

    
cameraManager.start()





M.application.mainLoop()