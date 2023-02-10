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

gui = M.application = MicPyWxApplication(shellPos=(0,0), shellSize=(796, 1038))
gui.logWindow = LogWindow()
gui.logWindow.SetDimensions(1586,747,349,307)

#-------------------------------------------------------------------------------   
#-------------------------------------------------------------------------------
#""" Analog Positioners """
from MicroscopyPython.Positioners import AnalogPositioner
from MicroscopyPython.wxGlade import PositionerControlWindow
# from MicroscopyPython.wxGlade.PositionerControlWindowScanMirror import PositionerControlWindowScanMirror

# MIPOS 100 z-piezo for objective ---------------------------------------------- 
objPositioner = AnalogPositioner(Settings.Positioners.AnalogPositioner.STIRF.Mipos100)
gui.miposControlWindow = PositionerControlWindow(objPositioner, (1272,0),\
                                                   'Mipos Objektivpiezo')
objPositioner.open(updateGUI = True)

# x-y-ax. scan mirror (physical instruments, piezo) ----------------------------
scanMirror = AnalogPositioner(\
        Settings.Positioners.AnalogPositioner.STIRF.PI_PiezoScanMirror)
scanMirrorControlWindow = PositionerControlWindow(\
        scanMirror, (1034, 1), 'Scan Mirror')

scanMirror.open(updateGUI = True)

# z-ax. PhaseShifter (physical instruments, piezo) -----------------------------
phaseShifter = AnalogPositioner(\
        Settings.Positioners.AnalogPositioner.STIRF.PI_PiezoPhaseShiftMirror)
piezoPhaseShifterWindow = PositionerControlWindow(\
        phaseShifter, (803, 1), 'Phase Shift Mirror')
phaseShifter.open(updateGUI = True)


#-------------------------------------------------------------------------------    
#-------------------------------------------------------------------------------
# #""" Laser AOTF objects """
from MicroscopyPython.Devices.Laser import LaserUSBPCI
from MicroscopyPython.wxGlade.LaserControlWindow import LaserControlWindow
#  
#  laser = Laser(Settings.Devices.Laser.STIRF_AOTF)
laserBlue = LaserUSBPCI(Settings.Devices.Laser.TIRFSIM_SM_AOTF_blue, \
                         name="blankingBlue")
gui.laserControlWindowBlue = LaserControlWindow(laserBlue)
#gui.laserControlWindowBlue.setPosition(806, 288)
  
laserYellow = LaserUSBPCI(Settings.Devices.Laser.TIRFSIM_SM_AOTF_yellow, \
                         name="blankingYellow")
gui.laserControlWindowYellow = LaserControlWindow(laserYellow)
#gui.laserControlWindowBlue.setPosition(1078, 288)
laserBlue.controlWindow.SetTitle("Blue Laser Power Control")
laserYellow.controlWindow.SetTitle("Yellow Laser Power Control")


#-------------------------------------------------------------------------------    
#-------------------------------------------------------------------------------
#""" Andor Neo Camera """
from MicroscopyPython.Cameras.AndorNeo import AndorNeo
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.wxGlade import CameraControlWindow

# ***** setup the Andor Neo *****

cam = AndorNeo(Settings.Cameras.AndorNeo, flipped = (True, True))
cam.open()

gui.cameraWindow = VTK2dWindow(title='AndorNeo', statusBar=True, \
                            pos = (1920, 1), size=cam.getFrameSize()*0.45)
gui.cameraWindow.setDynamicResize(True)            #enable rescaling of camera frame to window size

cameraManager = CameraManager(cam, gui.cameraWindow, 'wx')
cameraManager.setBitDepthAdaptation(True)    #enable automatic adaption of frame datatype to camera bitDepth
                                            #needed for proper handling of 16bit data
cameraManager.setContinuousAutoscale(True)
cameraManager.timeOutAtExit = 5
cameraManager.showAxes()
cameraManager.showCenterCross(show=True, color=(0, 1, 1, 0.2))
if cam.opened:
    cameraManager.start()

gui.cameraControlWindow = CameraControlWindow(cameraManager, pos=(1504,1), \
                            title="CameraControl - AndorNeo")

# # loading standard measurement regions
#cameraManager.getImagePipeline(0).setContinuousAutoscale(True)
#    for name in ['measurement region 1', 'measurement region 2', \
#              'measurement region 3']:
#     path = 'D:\\Thomas\\toloadforMicPy\\regions\\' + name
#     region = load(path)
#     cameraManager.addRegion(region, name)
#     
#-------------------------------------------------------------------------------    
#-------------------------------------------------------------------------------
psfName = 'C:\\Julian\\programming\\MicPy'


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
#""" Microscope control file including all methods for SIM measurement"""
#from MicroscopyPython.Microscopes.TIRFSIMmicroscope import TIRFSIMmicroscope
#mic = TIRFSIMmicroscope = TIRFSIMmicroscope(cameraManager, objPositioner, \
#              scanMirror, phaseShifter, laserBlue, laserYellow, psfName)

""" TIRFSIM microscope control window """
#from MicroscopyPython.FormBuilder.STIRFSMControlWindow import STIRFSMControlWindow
#from MicroscopyPython.FormBuilder.TIRFSIMfocusParamsControlWindow import \
#         TIRFSIMfocusParamsControlWindow
#gui.microscopeControlWindow = STIRFSMControlWindow(gui.shellWindow,\
#                                         mic, pos = (1840, 92))





#-------------------------------------------------------------------------------    
#-------------------------------------------------------------------------------

gui.setTimeToZero()
gui.mainLoop()