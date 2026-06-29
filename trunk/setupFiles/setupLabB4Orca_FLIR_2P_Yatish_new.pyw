"""This file is a setup file for the LabB4 setup. It sets up the
very basic elements of MicroscopyPython to control the hardware. 
All methods needed for controlling the measurement are stored in
the corresponding MicroscopeFile.
"""

from MicroscopyPython import Settings
from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow
from MicroscopyPython.Positioners import MotionController

#from MicroscopyPython.Devices.LaserCobolt import CoboltRS232
from MicroscopyPython.Devices.LaserCobolt06MLD import Cobolt06MLD
from MicroscopyPython.Devices.LaserKATANA import KATANARS232
from MicroscopyPython.Positioners import PI_C863_GCS2_Controller
from MicroscopyPython.Positioners import AnalogPositioner
from MicroscopyPython.Cameras.OrcaFlash import OrcaFlash
#from MicroscopyPython.Cameras.UEyeCamera import UEyeUI3881
from MicroscopyPython.Cameras.FLIR import FLIRCam
#from MicroscopyPython.Devices.Shutter import ThorlabsShutter
from MicroscopyPython.Devices.FilterWheel import FilterWheel

# import dummy devices if needed 
#from MicroscopyPython.Cameras.DummyCamera import DummyCamera # just here for avoid Orca and UEye
from MicroscopyPython.Devices.LaserCobolt import CoboltRS232Dummy # just here until new RS232 adapters are here
#from MicroscopyPython.Devices.LaserMPB import MPBRS232Dummy # just here until new RS232 adapters are here
#from MicroscopyPython.Devices.LaserKATANA import KATANARS232Dummy
#from MicroscopyPython.Positioners import DummyLaserScanner # until NIDAQ works properly
#from MicroscopyPython.Positioners import Dummy_PI_C863_GCS2_Controller # to circumvent PI stages

from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.Controllers.HologramController import HologramController

from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.wxGlade import PositionerControlWindow, CameraControlWindow
from MicroscopyPython.FormBuilder.rotatorControlWindow import RotatorControlWindow
from MicroscopyPython.FormBuilder.MiserbScanMirrorWindow import MiserbScanMirrorWindow
from MicroscopyPython.FormBuilder.Sted2PMiserbControlWindow import Sted2PMiserbControlWindow

from MicroscopyPython.Microscopes import Lightsheet_single_Laser, Lightsheet_double_Laser, Lightsheet_single_Laser_sparse_flir_frames

import MicroscopyPython as M
import numpy as N #@UnusedImport
import pylab as P #@UnusedImport
from MicroscopyPython.DataStructures import Wave #@UnusedImport
from MicroscopyPython.Displays.Autoplot import autoPlot #@UnusedImport
#from tifffile import imsave
##### remove camera #######
#cam=flir.getCamPointer()
#flir.image.Release()
#cam.EndAcquisition()
#cam.DeInit()
###############################
#from MicroscopyPython.Cameras.FLIR import FLIRCam
#from MicroscopyPython import Settings
#flir=FLIRCam(Settings.Cameras.Grasshopper3LabB4)
#flir.open() 
#from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
#from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
# ***** setup a GUI *****
app = M.application = MicPyWxApplication(shellPos=(1,875), shellSize=(750,525))
logWindow = LogWindow(pos=(810,550))

logWindow.SetSize((400, 225))

##############################################################################################################
############################################# CAMERAS are here ##############################################
#################################################################################################
# **** setup the Orca Flash*****
#orca = DummyCamera()
orca = OrcaFlash(Settings.Cameras.OrcaFlashLabB4, flipped = (True, False), objective='40x')
#orca = OrcaFlash(Settings.Cameras.OrcaFlashLabB4 ,expTime=10e-3,region = (0, 2047, 0, 2047),binning=(1,1), flipped = (False, False),objective='63x')
orca.open()

# if orca is water cooled make sure that water is flowing before turn on orca cooling 
orca.turnSensorCoolerOn()

#camera window orca
cwOrca = VTK2dWindow(title='OrcaFlash', statusBar=True, pos = (1, 1), size=orca.getFrameSize()*0.4)
cwOrca.setDynamicResize(True)	

cmOrca = CameraManager(orca, cwOrca, 'wx')
cmOrca.setBitDepthAdaptation(True)	
cmOrca.setContinuousAutoscale(True)

# Set output trigger mode in orca and start camera manager
if orca.opened:
	
	orca.setOutputTrigger('READOUTEND', kind='LOW', portNum=1) # set output trigger port 1 (ARM) to constant low
	orca.setOutputTrigger('READOUTEND', kind='LOW', portNum=2) # set output trigger port 2 (FIRE) to constant low
	orca.setOutputTrigger('READOUTEND', kind='LOW', portNum=3) # set output trigger port 3 (HSYNC) to constant low
	cmOrca.start()

#camera control window orca
ccwOrca = CameraControlWindow(cmOrca, pos=(2100,400), title="CameraControl - OrcaFlash")


# ***** setup scatter cam *****
#uEye = UEyeUI3881(Settings.Cameras.UEyeLabB4, 0.5e-3, region = [3088/2-1024, 3088/2+1024, 2076/2-1024, 2076/2+1024])
#uEye = DummyCamera()
#uEye.open()

#cwuEye = VTK2dWindow(title='uEye UI3881', statusBar=True, pos = (800, 1), size=uEye.getFrameSize()*0.5)	
#cwuEye.setDynamicResize(True)	
#
#cmuEye = CameraManager(uEye, cwuEye, 'wx')
#cmuEye.setContinuousAutoscale(True)
#cmuEye.showCenterCross(show=True, color=(0, 1, 1, 0.2))
#if uEye.opened:
#	cmuEye.start()
#	
#ccwuEye = CameraControlWindow(cmuEye, pos=(2100,0), \
#							title="CameraControl - uEye UI3881") 


# ***** setup FLIR cam *****
flir=FLIRCam(Settings.Cameras.Grasshopper3LabB4)
flir.initFlirAcquisition()

#flir.open() 
#
##camera window flir
#cwFlir=VTK2dWindow(title = 'FLIR Scat Cam', statusBar = True, pos = (800, 1), size=flir.getFrameSize()*0.25)
#cwFlir.setDynamicResize(True)
#
##if flir.opened:
##	flir.start()
#	
##camera manager flir
#cmFlir = CameraManager(flir, cwFlir, 'wx')
#
#if flir.opened:
#	cmFlir.start()
##camera control window FLIR
#ccwFlir=CameraControlWindow(cmFlir, pos=(2100,0), \
#							title="CameraControl - FLIR") 
###################################################################################################
###################################################################################################
###################################################################################################
# ***** setup the PI motors *****
stage = PI_C863_GCS2_Controller(Settings.Positioners.PI_C863_Controller.LabB4)
#stage = Dummy_PI_C863_GCS2_Controller(Settings.Positioners.PI_C863_Controller.LabB4)
stageCtrlWindow = PositionerControlWindow(stage, (int(1240/1.5),int(410/1.5)), 'PI Stage Control')	

# ***** setup the rotator *****
rotator = MotionController(0, Settings.Positioners.MotionController.LabB4, scopeWindow=None)
rotCtrlWindow = RotatorControlWindow(rotator,(int(1970/1.5), int(950/1.5)),title = 'Rotator Control')

# ***** setup the FilterWheel *****
wheel = FilterWheel(8) # 8 for COM9
wheel.open()


# ***** setup the galvo *****
galvoPos = AnalogPositioner(Settings.Positioners.AnalogPositioner.LabB4.GalvoMirror)
#galvoPos = DummyLaserScanner(None, Settings.Positioners.AnalogPositioner.LabB4.GalvoMirror)
galvoPos.open()
galvoPosCtrlWindow = PositionerControlWindow(galvoPos, \
	(int(1600/1.5), int(410/1.5)), 'Mirror Control (static)')
galvoPosScanCtrlWindow = MiserbScanMirrorWindow(galvoPos, (int(2375/1.5) ,int(950/1.5)), \
	mirrorGui = galvoPosCtrlWindow, title = 'Mirror Control (scan)')
app.shellWindow.todoOnClose.extend([galvoPosScanCtrlWindow.Close])


# ***** setup the lasers *****
cob = Cobolt06MLD(Settings.Devices.Laser.LabB4_Cobolt06MLD, logWindow)
#cob = CoboltRS232Dummy(Settings.Devices.Laser.LabB4_Cobolt, logWindow)
#mpb = MPBRS232(Settings.Devices.Laser.LabB4_MPB, logWindow)
mpb = KATANARS232(Settings.Devices.Laser.LabB4_KATANA, logWindow)
coh = CoboltRS232Dummy(Settings.Devices.Laser.LabB4_Coherent, logWindow) # Laser Dummy for Coherent Laser

#close lasers at shutdown
app.atExit(cob.close)
app.atExit(mpb.close)
app.atExit(coh.close)


# ***** setup the Hamamatsu SLM *****
smsHa = Lightsheet_single_Laser_sparse_flir_frames.STED_MISERB_SLM_D2D(Settings.Devices.SLM.Hamamatsu_X10468_04.labB4)

holoCtrlHa = HologramController(smsHa.slmWindow)
holoCtrlHa.checkWindow = smsHa.checkWindow
holoCtrlHa.checkWinUpdateByEvent = False

# ***** setup the Holoeye SLM *****
smsHo = Lightsheet_single_Laser_sparse_flir_frames.STED_MISERB_SLM_2P(Settings.Devices.SLM.PLUTO.labB4)

holoCtrlHo = HologramController(smsHo.slmWindow)
holoCtrlHo.checkWindow = smsHo.checkWindow
holoCtrlHo.checkWinUpdateByEvent = False


# ***** setup laser shutter *****
#sht = ThorlabsShutter(Settings.Devices.Shutter.LabB4)
#sht.testShutterRoutine() #


# ***** Get the microscope *****
#sm = STED_MISERB_2P_Yatish_FLIR_AO3.STED_MISERB_2P_LineConfocal(Settings.Microscopes.STED_MISERB, cmOrca, cmuEye, flir, stage,\
#				rotator, wheel, galvoPos, cob, mpb, coh, sht, smsHa, holoCtrlHa, smsHo, holoCtrlHo) 
#sm = STED_MISERB_2P_Yatish_FLIR_AO3.STED_MISERB_2P_LineConfocal(Settings.Microscopes.STED_MISERB, cmOrca, cmuEye, flir, stage,\
#				rotator, wheel, galvoPos, cob, mpb, coh, smsHa, holoCtrlHa, smsHo, holoCtrlHo) 
#sm = STED_MISERB_2P_Yatish_FLIR_AO3.STED_MISERB_2P_LineConfocal(Settings.Microscopes.STED_MISERB, cmOrca, cmuEye, stage,\
#				rotator, galvoPos, cob, mpb, coh, sht, smsHa, holoCtrlHa, smsHo, holoCtrlHo) 
sm = Lightsheet_single_Laser_sparse_flir_frames.STED_MISERB_2P_LineConfocal(Settings.Microscopes.STED_MISERB, cmOrca, flir, stage,\
				rotator, wheel, galvoPos, cob, mpb, coh, smsHa, holoCtrlHa, smsHo, holoCtrlHo) 

smCtrlWin = Sted2PMiserbControlWindow(app.shellWindow, sm, pos=(int(2650/1.5), int(1180/1.5)))

#set Control window for laser to STED MISERB Control Window
cob.controlWindow = smCtrlWin
mpb.controlWindow = smCtrlWin


# ***** Some configuration stuff before starting the program *****
#M.Utilities.generateWorkingDirectoryByDate('C://Programming//MicPy_Data_Yatish//')
M.Utilities.generateWorkingDirectoryByDate('F://Yatish//MicPy_Data_Yatish//')

# ***** start the GUI *****
app.mainLoop(False)