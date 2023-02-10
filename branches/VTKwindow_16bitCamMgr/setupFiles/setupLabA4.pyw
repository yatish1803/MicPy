# ***** setupMiSerB *****

"""This file is a setup file for the Miserb setup."""


import numpy as N
import ctypes as C
import matplotlib.pyplot as P
import time as T
import os

import MicroscopyPython as M
from MicroscopyPython import 	NIDAQmx,\
							 	Positioners, \
							 	Settings, \
							 	wxGlade, \
								Holograms, \
								Controllers

from MicroscopyPython.Devices import 	LaserUnit, \
										AOTFncCtrl

from MicroscopyPython.Microscopes.Miserb import 	MiserbMicroscope,\
													MiserbMicroscopeFast,\
													AllignBeam

from MicroscopyPython.Displays import 	Direct2dWindow, \
										VTKWindows 
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow

from MicroscopyPython.wxGlade import 	WxCore, \
										PositionerControlWindow, \
										CameraControlWindow	

from MicroscopyPython.Cameras.AxioCam import AxioCam
from MicroscopyPython.Cameras.OrcaFlash import OrcaFlash 
	
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager

from MicroscopyPython.FormBuilder.rotatorControlWindow import RotatorControlWindow
from MicroscopyPython.FormBuilder.MiserbLaserControl	import MiserbLaserControl
from MicroscopyPython.FormBuilder.MiserbScanMirrorWindow import MiserbScanMirrorWindow


#==================================
# **** setup general GUI and log Window *****
#==================================
gui = M.application = WxCore.MicPyWxApplication(shellPos = (1680, 720), shellSize = (674, 334))
	
gui.logWindow = WxCore.LogWindow()
gui.logWindow.SetDimensions(2770,0,584,212)

#==================================
# **** setup camera *****
#==================================

cam = OrcaFlash(Settings.Cameras.OrcaFlash ,expTime=10e-3,region = (0, 2047, 0, 2047),binning=(1,1), flipped = (False, False))
cam.open()

gui.cameraWindow = VTK2dWindow(title='OrcaFlash', statusBar=True, pos = (1680, 0), size=cam.getFrameSize()/3)
gui.cameraWindow.setDynamicResize(True)	
	
cameraManager = CameraManager(cam, gui.cameraWindow)
cameraManager.setBitDepthAdaptation(True)	
cameraManager.setContinuousAutoscale(True)

if cam.opened:
	cameraManager.start()

gui.cameraControlWindow = CameraControlWindow(cameraManager, pos=(2355,0), title="CameraControl - OrcaFlash")

#==================================
# ***** setup piezo positioner ****
#==================================

#piezoPositioner = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA4.PJnanoSX400cap)
piezoPositioner = Positioners.DigitalStepAnalogPositioner(Settings.Positioners.AnalogPositioner.LabA4.PJnanoSX400capDigitalControl)
	
gui.piezoPositionerControl = wxGlade.PositionerControlWindow(piezoPositioner, (2360,366), 'Sample Mount Piezo Positioner')

piezoPositioner.lateralCenterPosition=[0.0]

#==================================
# ***** setup galvo positioner *****
#==================================

galvoPositioner = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA4.GalvoMirror)
	
gui.galvoPositionerControl = wxGlade.PositionerControlWindow(galvoPositioner, (2360,621), 'Scan Mirror Positioner')

#======================================
# ***** setup piezo rotation controller *****
#======================================

rotator = Positioners.MotionController(0, M.Settings.Positioners.MotionController.LabA4, scopeWindow=None)
gui.rotWin = RotatorControlWindow(rotator,(2360,875),title = 'Rotator Control')
gui.rotWin.Show()

#==================================
# ***** setup laser unit *****
#==================================

laserUnit = LaserUnit.LaserUnit(Settings.Devices.Laser.LabA4)

gui.miserbLaserControl = MiserbLaserControl(laserUnit,(2770 ,212), "Laser Control")

#==================================
# SLM-hologram ----------
#==================================

gui.slmWindow = Direct2dWindow.Direct2dWindow('slmScreen', (3360-4,0-23), (Settings.Devices.SLM.PLUTO.labA4.screenSize))


H = Holograms.MiserbHologram(\
		Settings.Devices.SLM.PLUTO.dimensions, \
		None,\
		list(Settings.Devices.SLM.PLUTO.labA4.angleRad), \
		Settings.Devices.SLM.PLUTO.maxLUT["488"], \
		Settings.Devices.SLM.PLUTO.correctionPolynom["488"])

#==================================
# generate new path for the day's data *****
#==================================

path="G:\Tobias\measurementData/"+T.strftime("%Y-%m.%d",T.gmtime())
if not os.path.isdir(path):
	os.mkdir(path)

os.chdir(path)

#==================================
# start Microscope *****
#==================================

mic=MiserbMicroscope(gui, piezoPositioner, cameraManager, galvoPositioner, laserUnit, cam)
micFast=MiserbMicroscopeFast(gui, piezoPositioner, cameraManager, galvoPositioner, laserUnit, cam, Settings.Microscopes.MiserbFast)

#==================================
# start AllignBeam *****
#==================================

beam=AllignBeam(cam,H,cameraManager,gui)

#==================================
# **** start everything *****
#==================================
gui.mainLoop(False)
