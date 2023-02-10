#***** setupSTIRF.pyw *****

# This file will make the hardware and MicroscopyPython accessible

import numpy as N
import pylab as P
import os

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
gui.miposControlWindow = PositionerControlWindow(objPositioner, (1350,1),\
                                                   'Mipos Objektivpiezo')
objPositioner.open(updateGUI = True)

# x-y-ax. scan mirror (physical instruments, piezo) ----------------------------
scanMirror = AnalogPositioner(\
        Settings.Positioners.AnalogPositioner.STIRF.PI_PiezoScanMirror)
scanMirrorControlWindow = PositionerControlWindow(\
        scanMirror, (1100, 1), 'Scan Mirror')

scanMirror.open(updateGUI = True)

# z-ax. PhaseShifter (physical instruments, piezo) -----------------------------
phaseShifter = AnalogPositioner(\
        Settings.Positioners.AnalogPositioner.STIRF.PI_PiezoPhaseShiftMirror)
piezoPhaseShifterWindow = PositionerControlWindow(\
        phaseShifter, (850, 1), 'Phase Shift Mirror')
phaseShifter.open(updateGUI = True)


#-------------------------------------------------------------------------------    
#-------------------------------------------------------------------------------
# #""" Laser AOTF objects """
from MicroscopyPython.Devices.Laser import LaserUSBPCI
from MicroscopyPython.wxGlade.LaserControlWindow import LaserControlWindow
#  
# # laser = Laser(Settings.Devices.Laser.STIRF_AOTF)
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

# ***** setup polarisation rotator *****

from MicroscopyPython.Positioners import SMCI33Controller

polRotator = SMCI33Controller(Settings.Positioners.SMCI33Controller)
#polRotator.open()
pr = polRotator
#gui.shellWindow.todoOnClose.append(lambda: pr.close(updateGUI = False))

#-------------------------------------------------------------------------------    
#-------------------------------------------------------------------------------
#""" Orca Flash Camera """
from MicroscopyPython.Cameras.OrcaFlash import OrcaFlash
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.wxGlade import CameraControlWindow

cam = OrcaFlash(Settings.Cameras.OrcaFlashLabB2 ,expTime=10e-3,region = (0, 2047, 0, 2047),binning=(1,1), flipped = (False, False))
cam.open()

cam.turnSensorCoolerOn()

gui.cameraWindow = VTK2dWindow(title='OrcaFlash', statusBar=True, pos = (1900, 1), size=cam.getFrameSize()/3)
gui.cameraWindow.setDynamicResize(True)    

#cameraManager is the HardwareManager to manager frame acquisition and display
cameraManager = CameraManager(cam, gui.cameraWindow)
cameraManager.setBitDepthAdaptation(True)    
cameraManager.setContinuousAutoscale(True)

if cam.opened:
    cameraManager.start()

gui.cameraControlWindow = CameraControlWindow(cameraManager, pos=(355,0), title="CameraControl - OrcaFlash")

# # loading standard measurement regions
#cameraManager.getImagePipeline(0).setContinuousAutoscale(True)
#    for name in ['measurement region 1', 'measurement region 2', \
#              'measurement region 3']:
#     path = 'D:\\Thomas\\toloadforMicPy\ \regions\\' + name
#     region = load(path)
#     cameraManager.addRegion(region, name)
#     
#-------------------------------------------------------------------------------    
#-------------------------------------------------------------------------------
psfName = 'C:\\Julian\\programming\\MicPy'
os.chdir('E:\\Julian\\01_Data\\_TIRFSIM')

# ***** Prosilica camera *****
# mic.startProsilicaCamera()
# mic.cmP.setState('off')
# mic.cameraControlWindowProsilica.Iconize()
# mic.cameraWindowProsilica.Iconize()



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
""" Microscope control file including all methods for SIM measurement"""
from MicroscopyPython.Microscopes.TIRFSIMmicroscope_JR_dualColor import TIRFSIMmicroscope_JR
mic = TIRFSIMmicroscope = TIRFSIMmicroscope_JR(cameraManager, objPositioner, \
              scanMirror, phaseShifter, laserBlue, laserYellow, polRotator, psfName)

""" TIRFSIM microscope control window """
from MicroscopyPython.FormBuilder.STIRFSMControlWindow import STIRFSMControlWindow
from MicroscopyPython.FormBuilder.STIRFfocusParamsControlWindow import \
         STIRFfocusParamsControlWindow
gui.microscopeControlWindow = STIRFSMControlWindow(gui.shellWindow,\
                                         mic, pos = (1840, 92))

print('Checklist:')
print('Laser in RUN Mode?')
print('Sample water immersed?')

gui.setTimeToZero()
gui.mainLoop()