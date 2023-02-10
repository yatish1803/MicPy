#***** setupSTIRF.pyw *****

# This file will make the hardware and MicroscopyPython accessible

import numpy as N
import pylab as P

import MicroscopyPython as M
from MicroscopyPython.Utilities import load
from MicroscopyPython import Settings 

#-------------------------------------------------------------------------------   
#-------------------------------------------------------------------------------
#""" Graphical User Interface and LogWindow"""
from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow

gui = M.application = MicPyWxApplication()
gui.logWindow = LogWindow()


#-------------------------------------------------------------------------------   
#-------------------------------------------------------------------------------
#""" Analog Positioners """
from MicroscopyPython.Positioners import AnalogPositioner
from MicroscopyPython.wxGlade import PositionerControlWindow
# from MicroscopyPython.wxGlade.PositionerControlWindowScanMirror import PositionerControlWindowScanMirror

# MIPOS 100 z-piezo for objective ---------------------------------------------- 
objPositioner = AnalogPositioner(Settings.Positioners.AnalogPositioner.STIRF.Mipos100)
gui.miposControlWindow = PositionerControlWindow(objPositioner, (1350,0),\
                                                   'Mipos Objektivpiezo')
objPositioner.open(updateGUI = True)

# x-y-ax. scan mirror (physical instruments, piezo) ----------------------------
scanMirror = AnalogPositioner(\
        Settings.Positioners.AnalogPositioner.STIRF.PI_PiezoScanMirror)
scanMirrorControlWindow = PositionerControlWindow(\
        scanMirror, (0, 0), 'Scan Mirror')

scanMirror.open(updateGUI = True)

# z-ax. PhaseShifter (physical instruments, piezo) -----------------------------
phaseShifter = AnalogPositioner(\
        Settings.Positioners.AnalogPositioner.STIRF.PI_PiezoPhaseShiftMirror)
piezoPhaseShifterWindow = PositionerControlWindow(\
        phaseShifter, (0, 0), 'Phase Shift Mirror')
phaseShifter.open(updateGUI = True)


#-------------------------------------------------------------------------------    
#-------------------------------------------------------------------------------
#""" Laser AOTF objects """
from MicroscopyPython.Devices.Laser import LaserUSBPCI
from MicroscopyPython.wxGlade.LaserControlWindow import LaserControlWindow

# laser = Laser(Settings.Devices.Laser.STIRF_AOTF)
laserBlue = LaserUSBPCI(Settings.Devices.Laser.TIRFSIM_SM_AOTF_blue, \
                        name="blankingBlue")
gui.laserControlWindowBlue = LaserControlWindow(laserBlue)

laserYellow = LaserUSBPCI(Settings.Devices.Laser.TIRFSIM_SM_AOTF_yellow, \
                        name="blankingYellow")
gui.laserControlWindowYellow = LaserControlWindow(laserYellow)
laserBlue.controlWindow.SetTitle("Blue Laser Power Control")
laserYellow.controlWindow.SetTitle("Yellow Laser Power Control")


#-------------------------------------------------------------------------------    
#-------------------------------------------------------------------------------
#""" Hamamatsu Orca (DCAM from TIRF) Camera """
from MicroscopyPython.Cameras.DCAMCamera import DCAMCamera
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.wxGlade import CameraControlWindow

cam = DCAMCamera(8.5e-3, (0, 1023, 0, 1343), (1,1), True)
cam.magnification = N.array((64.6e-9, 64.6e-9)) 
cam.open()

gui.cameraWindow = VTK2dWindow(pos = (0, -25), \
     size = (200, 200), title = 'Hamamatsu Orca Cam', statusBar = True)

# cameraManager is the HardwareManager to manager frame acquisition and display -
cameraManager = CameraManager(cam, gui.cameraWindow, displayManager = None)
cameraManager.start()
gui.cameraControlWindow = CameraControlWindow(cameraManager, \
    pos = (2145, 112), title = 'Hamamatsu-Cam control')
cameraManager.getImagePipeline(0).setContinuousAutoscale(True)
cameraManager.setState('off')

# loading standard measurement regions
cameraManager.getImagePipeline(0).setContinuousAutoscale(True)
for name in ['measurement region 1', 'measurement region 2', \
             'measurement region 3']:
    path = 'D:\\Thomas\\toloadforMicPy\\regions\\' + name
    region = load(path)
    cameraManager.addRegion(region, name)
    
    
#-------------------------------------------------------------------------------    
#-------------------------------------------------------------------------------
psfName = 'D:\\Thomas\\toloadforMicPy\\psf_avg28_65,67nmPS'


#-------------------
#testweise mit trajectory controller
#--------------------
# from MicroscopyPython import Controllers, wxGlade
# from MicroscopyPython.Controllers.TrajectoryController import TrajectoryController
# 
#  
# trajectoryController = Controllers.TrajectoryController.TrajectoryController(None)
# gui.trajectoryControllerControlWindow = \
#     wxGlade.TrajectoryControlWindow( \
#         trajectoryController, (1425, 516))
# trajectoryController.addPositioner(scanMirror, 'scanMirror')

#-------------------------
#trajectory controller ende
#-------------------

#-------------------------------------------------------------------------------    
#-------------------------------------------------------------------------------
#""" Microscope control file including all methods for SIM measurement"""
from MicroscopyPython.Microscopes.TIRFSIMmicroscope import TIRFSIMmicroscope
mic = TIRFSIMmicroscope = TIRFSIMmicroscope(cameraManager, objPositioner, \
                scanMirror, phaseShifter, laserBlue, laserYellow, psfName)

#""" TIRFSIM microscope control window """
## from MicroscopyPython.FormBuilder.STIRFSMControlWindow import STIRFSMControlWindow
## from MicroscopyPython.FormBuilder.TIRFSIMfocusParamsControlWindow import \
##         TIRFSIMfocusParamsControlWindow
## gui.microscopeControlWindow = STIRFSMControlWindow(gui.shellWindow,\
##                                          mic, pos = (1840, 92))

gui.setTimeToZero()
gui.mainLoop()