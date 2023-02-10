#***** setupSTIRF.pyw *****

# This file will make the hardware and MicroscopyPython accessible

import numpy as N
import pylab as P

import MicroscopyPython as M
from MicroscopyPython.Utilities import load, store
from MicroscopyPython import Settings 

#===============================================================================
# set up a GUI
#===============================================================================
from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow

gui = M.application = MicPyWxApplication()
gui.logWindow = LogWindow()


#===============================================================================
# set up Camera + cameraManager + cameraWindow
#===============================================================================
from MicroscopyPython.Cameras.DCAMCamera import DCAMCamera
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.wxGlade import CameraControlWindow

# cam is the Hammamatsu camera object ------------------------------------------ 
cam = DCAMCamera(expTime = 8.5e-3, region = (0, 1023, 0, 1343))
cam.magnification = N.array((64.6e-9, 64.6e-9)) 
cam.open()

gui.cameraWindow = VTK2dWindow(pos = (0, -25), \
 	size = (200, 200), title = 'Hamamatsu Cam', statusBar = True)

# cm is the HardwareManager to manage frame acquisition and display ------------
cm = cameraManager = CameraManager(cam, gui.cameraWindow, displayManager = None)
cm.start()
gui.cameraControlWindow = CameraControlWindow(cameraManager, \
	pos = (2145, 112), title = 'Hamamatsu-Cam control')
cm.getImagePipeline(0).setContinuousAutoscale(True)
cm.setState('off')

#===============================================================================
# loading standard measurement regions
#===============================================================================
for name in ['measurement region 1', 'measurement region 2', \
			 'measurement region 3']:
	path = 'D:\\Thomas\\toloadforMicPy_ScanMirror\\regions\\' + name
	region = load(path) # MicroscopyPython.Utilities.load
	cm.addRegion(region, name)

#===============================================================================
# setup laser device (AOTF)
#===============================================================================
from MicroscopyPython.Devices.Laser import LaserUSBPCI
from MicroscopyPython.wxGlade.LaserControlWindow import LaserControlWindow

# laser = Laser(Settings.Devices.Laser.STIRF_AOTF)
laserBlue = LaserUSBPCI(Settings.Devices.Laser.TIRFSIM_SM_AOTF_blue, \
						name="blankingBlue")
gui.laserControlWindowBlue = LaserControlWindow(laserBlue)

laserYellow = LaserUSBPCI(Settings.Devices.Laser.TIRFSIM_SM_AOTF_yellow, \
						name="blankingYellow")
gui.laserControlWindowYellow = LaserControlWindow(laserYellow)

#===============================================================================
# handle 'AnalogPositioner' objects: MIPOS, scan mirror, phase shift mirror
# handle 'SMCI33Controller' object: Polarization Rotator/ half-wave plate
#===============================================================================
from MicroscopyPython.Positioners import AnalogPositioner
from MicroscopyPython.wxGlade import PositionerControlWindow

# MIPOS 100 z-piezo for objective ---------------------------------------------- 
mipos = AnalogPositioner(Settings.Positioners.AnalogPositioner.STIRF.Mipos100)
gui.miposControlWindow = PositionerControlWindow(mipos, (1350,0),\
  												 'Mipos Objektivpiezo')
mipos.open(updateGUI = True)

# x-y-ax. scan mirror (physical instruments, piezo) ----------------------------
sm = ScanMirror = AnalogPositioner(\
		Settings.Positioners.AnalogPositioner.STIRF.PI_PiezoScanMirror)
scanMirrorControlWindow = PositionerControlWindow(\
		sm, (0, 0), 'Scan Mirror')
sm.open(updateGUI = True)

# z-ax. PhaseShifter (physical instruments, piezo) -----------------------------
psm = PhaseShifter = AnalogPositioner(\
		Settings.Positioners.AnalogPositioner.STIRF.PI_PiezoPhaseShiftMirror)
piezoPhaseShifterWindow = PositionerControlWindow(\
		psm, (0, 0), 'Phase Shift Mirror')
psm.open(updateGUI = True)

# polarization rotator/ rotated half-wave plate -------------------------------- 
# from MicroscopyPython.Positioners import SMCI33Controller
# polRotator = SMCI33Controller(Settings.Positioners.SMCI33Controller)
# polRotator.open()

#===============================================================================
# load PSF and create TIRFSIMmicroscopeSM object 
#===============================================================================
from MicroscopyPython.Microscopes.TIRFSIMmicroscopeSM import TIRFSIMmicroscopeSM
loadPath = 'D:\\Thomas\\toloadforMicPy_ScanMirror\\psf_avg28_65,67nmPS'
mic = TIRFSIMmicroscopeSM = TIRFSIMmicroscopeSM(cameraManager, mipos, sm, \
						psm, laserBlue, loadPath)

#===============================================================================
# import TIRFSIMmicroscopeSM --> main program code
# *import TIRFSIMcontrolWindowSM --> main control window which still doesn't exist
# *import TIRFSIMfocusParamsControlWindow
#===============================================================================
from MicroscopyPython.FormBuilder.STIRFSMControlWindow import STIRFSMControlWindow
# from MicroscopyPython.FormBuilder.TIRFSIMfocusParamsControlWindow import \
# 		TIRFSIMfocusParamsControlWindow
gui.microscopeControlWindow = STIRFSMControlWindow(gui.shellWindow,\
 										mic, pos = (1840, 92))
# gui.microscopeFocusParamsControlWindow = TIRFSIMfocusParamsControlWindowSM( \
#  										gui.shellWindow, stm, pos = (1500, 210))
# gui.microscopeFocusParamsControlWindow.Iconize()


# ***** run!!! *****

gui.setTimeToZero()
gui.mainLoop()
