#***** setupBioMiserb.pyw *****

# setup File for the BioMiserb
# starts CameraManager and ImageAcquisition

#camreadout is set to 10MHz
import numpy as N
import pylab as P
#from scipy.constants import *
#from math import *

#import MicroscopyPython as M
#from MicroscopyPython import GUIElements

from MicroscopyPython import GUIElements, \
    Display, wxGlade
from MicroscopyPython.HardwareManagers import CameraManagers
from MicroscopyPython.Cameras.QImagExiAqua import QImagExiAqua
import MicroscopyPython as M
from MicroscopyPython.DataIO import NIDAQmxOutputTask, nidaqDLL
from MicroscopyPython import Settings, Positioners

daq = nidaqDLL()

M.application = GUIElements.MicPyWxApplication( \
    shellPos = (0,614), \
    shellSize = (700,380))

gui = M.application


# ***** setup camera *****


def openCM(cam, gui):
	if cam:
		logWindow = GUIElements.LogWindow(pos = (0,200))
		cameraWindow = Display.VTK2dWindow(pos = (0, 0), \
		size = (100, 100), name = 'Camera', statusBar = True)

		gui.shellWindow.todoOnClose.append(cameraWindow.Close)
		gui.shellWindow.todoOnClose.append(logWindow.Close)

		
		cam.open()
		#~ cam.setTimeout()
		#readout to 10MHz
		try:
			cam._setParam32(cam.defs.Param32.qprmReadoutSpeed, 0)
		except:
			pass
		cam.magnification = N.array([1,1])
		#cam.triggerChannel = 3
		#cam.trigger = M.NIDAQmxImmediateSingleOutputTask(daq, \
		#	'Camera Trigger', 1, [3], N.array([[-10,10]]))

		cameraManager = CameraManagers.CameraManager(cam, cameraWindow)

		#cameraManager._switchOnTodoItem('waitForAcquisition', False)

		cameraControlWindow = wxGlade.CameraControlWindow(cameraManager, \
				pos = (0,200))
		cameraControlWindow.cameraModeRadioBox.Disable()
		cameraControlWindow.upperRangeSlider.SetRange(0,16384)
		cameraControlWindow.lowerRangeSlider.SetRange(0,16384)
		cameraControlWindow.upperRangeTextCtrl.SetValue(str(16384))
		cameraWindow.setColorScale(0,16384)

		gui.shellWindow.todoOnClose.extend([\
				lambda : cameraManager.setState('stop'),
				cam.close,
				cameraWindow.Close,
				logWindow.Close])

			
		cameraManager.start()
		return cameraManager
	else:
		return 0

Qim = QImagExiAqua()
cam0 = Qim.initCam(cameraSerialNumber = 27161,expTime=0.01, region=[0, 1040, 0, 1392], binning=(1, 1), flipped=(False, False), sequentialMode=True)
cm0 = openCM(cam0,gui)

cam1 = Qim.initCam(cameraSerialNumber = 27162,expTime=0.01, region=[0, 1040, 0, 1392], binning=(1, 1), flipped=(False, False), sequentialMode=True)
cm1 = openCM(cam1,gui)

 
galvoPos = Positioners.AnalogPositioner(daq, \
	Settings.Positioners.AnalogPositioner.BioMiserb.Newport_FSM300, scopeWindow = None)
galvoPos.calibrationVoltages = \
	calibrationVoltages = N.array( \
					[[1.0, -1.0],[1.0, -1.0]])
gui.galvoPosControl = wxGlade.PositionerControlWindow(galvoPos, \
	(1910,380), 'Scan Mirror Positioner')


M.getApp().mainLoop()
