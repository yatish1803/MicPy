#***** setupZombie.py *****

from MicroscopyPython import Controllers, Display, GUIElements, wxGlade
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
import MicroscopyPython as M

import numpy as N
import pylab as P

M.application = GUIElements.MicPyWxApplication(shellPos = (648, 362), \
	shellSize = (444, 238))
gui = M.application

theory = Controllers.TheoryController()
gui.theoryControlWindow = wxGlade.TheoryControlWindow(theory, \
	pos = (0, 23))
gui.theoryControlWindow.Iconize()

gui.cameraWindow = Display.VTK2dWindow(pos = (0, 0), \
	size = (600, 500), name = 'UEye Cam', statusBar = True)

from MicroscopyPython.Cameras.UEyeCamera import UEyeCamera
cam = UEyeCamera(M.Settings.Cameras.UEyeCamera, \
	10e-3, [0, 1023, 0, 1279], (1, 1), (False, False), True)
cam.open()

cameraManager = CameraManager(cam, gui.cameraWindow)
cameraManager.start()

gui.cameraControlWindow = wxGlade.CameraControlWindow(cameraManager, \
	pos = (648, 0))
gui.cameraControlWindow.cameraModeRadioBox.Disable()
cameraManager.setBinning([2,2], waitForSuccess = False)
gui.cameraControlWindow.binningRadioBox.SetSelection(1)
gui.cameraControlWindow.binningTextCtrl.SetValue('4')
cameraManager.setContinuousAutoscale(True)

gui.shellWindow.todoOnClose.extend([\
	lambda : cameraManager.setState('stop'),
	cam.close,
	gui.cameraWindow.Close])

gui.mainLoop()
