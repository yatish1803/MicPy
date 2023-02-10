# ***** setupMiSerBBasic.pyw *****

"""This file is a setup file for the Miserb setup."""

import numpy as N
import ctypes as C
import pylab as P
import time as T
import os

import MicroscopyPython as M

# ***** general definitions *****
from MicroscopyPython import DataIO, Definitions, Devices, \
	Display, GUIElements, \
	Positioners, Settings, Theory, Utilities, wxGlade
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.Displays.Direct2dWindow import Direct2dWindow
from MicroscopyPython.FormBuilder.rotatorControlWindow import RotatorControlWindow
from MicroscopyPython.FormBuilder.MiserbLaserControl	import MiserbLaserControl
from MicroscopyPython.FormBuilder.MiserbScanMirrorWindow import MiserbScanMirrorWindow
daq = DataIO.nidaqDLL()

#scriptPath = "E:/fahrbach/MicPy/MicroscopyPython/tests/"
scriptPath = "E:/MiserbPy-Scripts/"

# ***** setup a GUI *****
M.application = GUIElements.MicPyWxApplication( \
	shellPos = (1681, 629), shellSize = (640, 420))
gui = M.application

gui.logWindow = GUIElements.LogWindow(pos = (1680,0))

# ***** setup camera *****

gui.cameraWindow = Display.VTK2dWindow(pos = (100, 0), \
	size = (100, 100), name = 'Camera', statusBar = True)

from MicroscopyPython.Cameras.AxioCam import AxioCam 
cam = AxioCam(M.Settings.Cameras.AxioCam, 1e-3, (0,1000,0,1300), \
	(1,1), (False, True), True)

cam.open()
cam.magnification = N.array([159.0e-09, 159.0e-09]) # 63x Objective
#cam.magnification = N.array([250.0e-09, 250.0e-09]) # 40x Objective
#cam.magnification = N.array([500.0e-09, 500.0e-09]) # 20x Objective
gui.log("Vergroesserung: " + str(cam.magnification[0]*1e06) + "x" \
		+ str(cam.magnification[1]*1e06) + "um/Pixel")
cam.triggerChannel = 3
cam.trigger = DataIO.NIDAQmxImmediateSingleOutputTask(daq, \
	'Camera Trigger', 1, [3], N.array([[-10,10]]))

cameraManager = CameraManager(cam, gui.cameraWindow)
#cameraManager._switchOnTodoItem('waitForAcquisition', False)

gui.cameraControlWindow = wxGlade.CameraControlWindow(cameraManager, \
	pos = (2320, 600))
gui.cameraControlWindow.cameraModeRadioBox.Disable()

gui.shellWindow.todoOnClose.extend([\
	lambda : cameraManager.setState('stop'),
	cam.close,
	gui.cameraWindow.Close])

# ***** setup piezo postioner *****
piezoPos = Positioners.AnalogPositioner(daq, \
	Settings.Positioners.AnalogPositioner.LabA4.PJnanoSX400cap)
gui.piezoPosControl = wxGlade.PositionerControlWindow(piezoPos, \
	(1681,380), 'Sample Mount Piezo Positioner')

# ***** setup galvo positioner *****
galvoPos = Positioners.AnalogPositioner(daq, \
	Settings.Positioners.AnalogPositioner.LabA4.GalvoMirror)
galvoPos.calibrationVoltages = \
	N.array([[-0.15,-0.1,-0.05,0,0.05,0.1,0.15]])
gui.galvoPosControl = wxGlade.PositionerControlWindow(galvoPos, \
	(1910,380), 'Scan Mirror Positioner')

#############new scan mirror scanning controller!
gui.miserbScanMirrorWindow = MiserbScanMirrorWindow(galvoPos, (1681,230), \
	mirrorGui = gui.galvoPosControl, title = 'Mirror Control')
gui.shellWindow.todoOnClose.extend([gui.miserbScanMirrorWindow.Close])
# ***** setup motion controller *****

#execfile(scriptPath+"MotionController.pys")
rotator = Positioners.MotionController(0, M.Settings.Positioners.\
			MotionController.LabA4, scopeWindow=None)
gui.rotWin = RotatorControlWindow(rotator,(2200,380),title = 'Rotator Control')
gui.rotWin.Show()
gui.shellWindow.todoOnClose.extend([gui.rotWin.Close])

# ***** setup laser unit *****
laserUnit = Devices.LaserUnit(daq, Settings.Devices.Laser.LabA4)
gui.miserbLaserControl = MiserbLaserControl(laserUnit,(2200,230), "Laser Control")
gui.shellWindow.todoOnClose.extend([gui.miserbLaserControl.Close])
# ***** setup slm-hologram-window ******

gui.slmWindow = Direct2dWindow('slmWindow', \
	(3360-4,0-23), (1024+8,768+27))
hologram = Theory.MiSerBHologram(gui.slmWindow, \
	Settings.Devices.SLM.LCR2500.dimensions, \
	(0,0))

# ***** Miserb Image Stack ***** 
execfile(scriptPath+"tiffExport_autonom.pys")

#MiserB=M.MiSeRB(hologram, galvoPos, laserUnit, piezoPos, cameraManager)
execfile(scriptPath+"miserbControl.pys")
Miserb = OperateMiSeRB(hologram, galvoPos, laserUnit, piezoPos, \
	cameraManager)

# ***** LineScans ***** 

execfile(scriptPath+"lineScanScript.pys")

# **** Miscellaneous functions not yet implemented in MicPy *****
 
def camUnTrigger():
	cam.setTrigger(False)
	cam.trigger.setData(N.array([[5]]))
	cam.trigger.setData(N.array([[0]]))

# ***** GalvoScanner Sinusoidal Motion ***** 
execfile(scriptPath+"scanPositioner.pys")

# ***** Start Settings ***** 
#laserUnit.zeroIntVoltage=-2.5 #das ist boese, sehr boese
#bei negativer Spannung an dem Multiplexer werden alle Kanaele durchgeschaltet!!!
laserUnit.zeroIntVoltage=0


laserUnit.setAOTFModulation(-2.1)
laserUnit.setSingleColor('blue')

piezoPos.lateralCenterPosition=piezoPos.coordinateRanges[1]/2.0

#execfile(scriptPath+"test/hologram-addition.pys")
execfile(scriptPath+"florian/2010-06-16 - holos.pys")
#execfile(scriptPath+"generateStandardHolograms.pys")
P.plot.func_doc = 'turned off - too much space needed...'
P.imshow.func_doc = 'turned off - too much space needed...'

# generate new path for the day's data *****

path="F:/"+T.strftime("%Y-%m-%d",T.gmtime())
if not os.path.isdir(path):
    os.mkdir(path)

os.chdir(path)

# ***** start the whole thing *****

cameraManager.start()
#cameraManager.setState('off')
#cameraManager.centerQuadrant(False)

gui.mainLoop()

