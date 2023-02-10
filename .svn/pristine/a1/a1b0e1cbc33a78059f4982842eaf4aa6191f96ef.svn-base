#***** setupLabB4_Luis.pyw *****

"""This file is a setup file for the LabB4 setup. It sets up the
very basic elements of MicroscopyPython to control the hardware. 
All methods needed for controlling the measurement are stored in
the corresponding MicroscopeFile.
"""

from MicroscopyPython import Settings
from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow
from MicroscopyPython.Devices.LaserCobolt import CoboltRS232
from MicroscopyPython.Devices.LaserMPB import MPBRS232
from MicroscopyPython.Positioners import PI_C863_GCS2_Controller, MotionController, AnalogPositioner
from MicroscopyPython.Cameras.OrcaFlash import OrcaFlash
from MicroscopyPython.Cameras.UEyeCamera import UEyeUI3881

# import dummy devices if needed 
#from MicroscopyPython.Cameras.DummyCamera import DummyCamera # just here for avoid PF until MIL10 is available
#from MicroscopyPython.Devices.LaserCobolt import CoboltRS232Dummy # just here until new RS232 adapters are here
#from MicroscopyPython.Devices.LaserMPB import MPBRS232Dummy # just here until new RS232 adapters are here
#from MicroscopyPython.Positioners import DummyLaserScanner # until NIDAQ works properly

from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.Controllers.HologramController import HologramController

from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.wxGlade import PositionerControlWindow, CameraControlWindow
from MicroscopyPython.FormBuilder.rotatorControlWindow import RotatorControlWindow
from MicroscopyPython.FormBuilder.MiserbScanMirrorWindow import MiserbScanMirrorWindow
from MicroscopyPython.FormBuilder.StedMiserbControlWindow import StedMiserbControlWindow

from MicroscopyPython.Microscopes import STED_MISERB_LineConfocal

import MicroscopyPython as M
import numpy as N #@UnusedImport
import pylab as P #@UnusedImport
from MicroscopyPython.DataStructures import Wave #@UnusedImport
from MicroscopyPython.Displays.Autoplot import autoPlot #@UnusedImport


# ***** setup a GUI *****
app = M.application = MicPyWxApplication(shellPos=(2340,675), shellSize=(750,525))
logWindow = LogWindow(pos=(2340,445))

logWindow.SetSize((475, 225))


# **** setup the Orca Flash*****
orca = OrcaFlash(Settings.Cameras.OrcaFlashLabB4, flipped = (True, False), objective='40x')
#orca = OrcaFlash(Settings.Cameras.OrcaFlashLabB4 ,expTime=10e-3,region = (0, 2047, 0, 2047),binning=(1,1), flipped = (False, False),objective='63x')
orca.open()

# if orca is water cooled make sure that water is flowing before turn on orca cooling 
orca.turnSensorCoolerOn()

cwOrca = VTK2dWindow(title='OrcaFlash', statusBar=True, pos = (1, 1), size=orca.getFrameSize()*0.55)
cwOrca.setDynamicResize(True)	

cmOrca = CameraManager(orca, cwOrca, 'wx')
cmOrca.setBitDepthAdaptation(True)	
cmOrca.setContinuousAutoscale(True)

# Set output trigger mode in orca and start camera manager
if orca.opened:
	orca.setOutputTrigger('READOUTEND', kind='LOW', portNum=1) # set output trigger port 1 (ARM) to constant low
	orca.setOutputTrigger('READOUTEND', kind='LOW', portNum=2) # set output trigger port 2 (FIRE) to constant low
	orca.setOutputTrigger('READOUTEND', kind='LOW', portNum=3) # set output trigger port 3 (-) to constant low
	cmOrca.start()

ccwOrca = CameraControlWindow(cmOrca, pos=(1920,838), title="CameraControl - OrcaFlash")


# ***** setup scatter cam *****
uEye = UEyeUI3881(Settings.Cameras.UEyeLabB4, 0.5e-3, region = [3088/2-1024, 3088/2+1024, 2076/2-1024, 2076/2+1024])
#uEye = DummyCamera()
uEye.open()

cwuEye = VTK2dWindow(title='uEye UI3881', statusBar=True, pos = (1120, 345), size=uEye.getFrameSize()*0.38)	
cwuEye.setDynamicResize(True)	

cmuEye = CameraManager(uEye, cwuEye, 'wx')
cmuEye.setContinuousAutoscale(True)
cmuEye.showCenterCross(show=True, color=(0, 1, 1, 0.2))
if uEye.opened:
	cmuEye.start()
	
ccwuEye = CameraControlWindow(cmuEye, pos=(1920,445), \
							title="CameraControl - uEye UI3881")

# ***** setup the PI motors *****
stage = PI_C863_GCS2_Controller(Settings.Positioners.PI_C863_Controller.LabB4)         
stageCtrlWindow = PositionerControlWindow(stage, (2162,175), 'PI Stage Control')	

# ***** setup the rotator *****
rotator = MotionController(0, Settings.Positioners.MotionController.LabB4, scopeWindow=None)
rotCtrlWindow = RotatorControlWindow(rotator,(2400, 257),title = 'Rotator Control')


# ***** setup the galvo *****
galvoPos = AnalogPositioner(Settings.Positioners.AnalogPositioner.LabB4.GalvoMirror)
#galvoPos = DummyLaserScanner(None, Settings.Positioners.AnalogPositioner.LabB4.GalvoMirror)
galvoPos.open()
galvoPosCtrlWindow = PositionerControlWindow(galvoPos, \
	(1920,175), 'Mirror Control (static)')
galvoPosScanCtrlWindow = MiserbScanMirrorWindow(galvoPos, (1920 ,0), \
	mirrorGui = galvoPosCtrlWindow, title = 'Mirror Control (scan)')
app.shellWindow.todoOnClose.extend([galvoPosScanCtrlWindow.Close])


# ***** setup the lasers *****
cob = CoboltRS232(Settings.Devices.Laser.LabB4_Cobolt, logWindow)
#cob = CoboltRS232Dummy(Settings.Devices.Laser.LabB4_Cobolt, logWindow)
mpb = MPBRS232(Settings.Devices.Laser.LabB4_MPB, logWindow)
#mpb = MPBRS232Dummy(Settings.Devices.Laser.LabB4_MPB, logWindow)

#close lasers at shutdown
app.atExit(cob.close)
app.atExit(mpb.close)


# ***** setup the SLM *****
sms = STED_MISERB_LineConfocal.STED_MISERB_SLM_D2D(Settings.Devices.SLM.Hamamatsu_X10468_04.labB4)

holoCtrl = HologramController(sms.slmWindow)
holoCtrl.checkWindow = sms.checkWindow
holoCtrl.checkWinUpdateByEvent = False


# ***** Get the microscope *****
sm = STED_MISERB_LineConfocal.STED_MISERB_LineConfocal(Settings.Microscopes.STED_MISERB, cmOrca, cmuEye, stage,\
				rotator, galvoPos, cob, mpb, sms, holoCtrl) 

smCtrlWin = StedMiserbControlWindow(app.shellWindow, sm, pos=(3100, 675))

#set Control window for laser to STED MISERB Control Window
cob.controlWindow = smCtrlWin
mpb.controlWindow = smCtrlWin


# ***** Some configuration stuff before starting the program *****
M.Utilities.generateWorkingDirectoryByDate('C://Programming//MicPy_Data//')


# ***** start the GUI *****
app.mainLoop(False)