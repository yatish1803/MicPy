#***** setupLabB4_Luis.pyw *****

"""This file is a setup file for the LabB4 setup. It sets up the
very basic elemets of MicroscopyPython to control the hardware. 
All methods needed for controlling the measurement are stored in
the corresponding MicroscopeFile.
"""

from MicroscopyPython import Settings
from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow
from MicroscopyPython.Devices.LaserCobolt import CoboltRS232
from MicroscopyPython.Devices.LaserMPB import MPBRS232
from MicroscopyPython.Positioners import PI_C863_GCS2_Controller, MotionController, AnalogPositioner
from MicroscopyPython.Cameras.AndorNeo import AndorNeo
from MicroscopyPython.Cameras.PF_DS1_80 import PF_DS1_80_MIL9

from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.Controllers.HologramController import HologramController

from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.wxGlade import PositionerControlWindow, CameraControlWindow
from MicroscopyPython.FormBuilder.rotatorControlWindow import RotatorControlWindow
from MicroscopyPython.FormBuilder.MiserbScanMirrorWindow import MiserbScanMirrorWindow
from MicroscopyPython.FormBuilder.StedMiserbControlWindow import StedMiserbControlWindow

from MicroscopyPython.Microscopes import STED_MISERB 

import MicroscopyPython as M
import numpy as N #@UnusedImport
import pylab as P #@UnusedImport
from MicroscopyPython.DataStructures import Wave #@UnusedImport
from MicroscopyPython.Displays.Autoplot import autoPlot #@UnusedImport


# ***** setup a GUI *****
app = M.application = MicPyWxApplication(shellPos=(2340,675), shellSize=(750,525))
logWindow = LogWindow(pos=(2340,445))

#app = M.application = MicPyWxApplication(shellPos=(100,675), shellSize=(750,525))
#logWindow = LogWindow(pos=(100,445))

logWindow.SetSize((475, 225))


# ***** setup the Andor Neo *****

neo = AndorNeo(Settings.Cameras.AndorNeo, flipped = (True, True))
neo.open()

cwNeo = VTK2dWindow(title='AndorNeo', statusBar=True, \
							pos = (57, 1), size=neo.getFrameSize()*0.45)
cwNeo.setDynamicResize(True)			#enable rescaling of camera frame to window size

cmNeo = CameraManager(neo, cwNeo, 'wx')
cmNeo.setBitDepthAdaptation(True)	#enable automatic adaption of frame datatype to camera bitDepth
											#needed for proper handling of 16bit data
cmNeo.setContinuousAutoscale(True)
cmNeo.timeOutAtExit = 5
cmNeo.showAxes()
cmNeo.showCenterCross(show=True, color=(0, 1, 1, 0.2))
if neo.opened:
	cmNeo.start()

ccwNeo = CameraControlWindow(cmNeo, pos=(1920,838), \
							title="CameraControl - AndorNeo")


# ***** setup the PhotonFocus *****
pfcam = PF_DS1_80_MIL9(Settings.Cameras.SoliosMil.LabB4, expTime=1E-3)
pfcam.open()


cwPF = VTK2dWindow(title='PhotonFocus DS1', statusBar=True, \
			pos = (1200, 442), size=pfcam.getFrameSize()*0.7)	
cwPF.setDynamicResize(True)	

cmPF = CameraManager(pfcam, cwPF, 'wx')
cmPF.setContinuousAutoscale(True)
cmPF.showCenterCross(show=True, color=(0, 1, 1, 0.2))
if pfcam.opened:
	cmPF.start()
	
ccwPF = CameraControlWindow(cmPF, pos=(1920,445), \
							title="CameraControl - PhotonFocus DS1")


# ***** setup the PI motors *****
stage = PI_C863_GCS2_Controller(Settings.Positioners.PI_C863_Controller.LabB4)
stageCtrlWindow = PositionerControlWindow(stage, (2162,175), 'PI Stage Control')

# ***** setup the rotator *****
rotator = MotionController(0, Settings.Positioners.MotionController.LabB4, scopeWindow=None)
rotCtrlWindow = RotatorControlWindow(rotator,(2400, 257),title = 'Rotator Control')

# ***** setup the galvo *****
galvoPos = AnalogPositioner( \
	Settings.Positioners.AnalogPositioner.LabB4.GalvoMirror)
galvoPos.open()
galvoPosCtrlWindow = PositionerControlWindow(galvoPos, \
	(1920,175), 'Mirror Control (static)')
galvoPosScanCtrlWindow = MiserbScanMirrorWindow(galvoPos, (1920 ,0), \
	mirrorGui = galvoPosCtrlWindow, title = 'Mirror Control (scan)')
app.shellWindow.todoOnClose.extend([galvoPosScanCtrlWindow.Close])

# ***** setup the lasers *****
cob = CoboltRS232(Settings.Devices.Laser.LabB2_Cobolt, logWindow)
mpb = MPBRS232(Settings.Devices.Laser.LabB2_MPB, logWindow)

#close lasers at shutdown
app.atExit(cob.close)
app.atExit(mpb.close)

# ***** setup the SLM *****
sms = STED_MISERB.STED_MISERB_SLM_D2D(Settings.Devices.SLM.Hamamatsu_X10468_04.labB4)

holoCtrl = HologramController(sms.slmWindow)
holoCtrl.checkWindow = sms.checkWindow
holoCtrl.checkWinUpdateByEvent = False

# ***** Get our microscope *****
sm = STED_MISERB.STED_MISERB(Settings.Microscopes.STED_MISERB, cmNeo, cmPF, stage,\
				rotator, galvoPos, cob, mpb, sms, holoCtrl)

smCtrlWin = StedMiserbControlWindow(app.shellWindow, sm, pos=(3100, 675))
#smCtrlWin = StedMiserbControlWindow(app.shellWindow, sm, pos=(100, 675))

#set Control window for laser to STED MISERB Control Window
cob.controlWindow = smCtrlWin
mpb.controlWindow = smCtrlWin

# ***** Some configuration stuff before starting the program *****
M.Utilities.generateWorkingDirectoryByDate('D://Luis//Data//')


# ***** start the GUI *****
app.mainLoop(False)
