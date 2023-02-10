#***** setupSTIRF.pyw *****

# This file will make the hardware and MicroscopyPython accessible
import numpy as N
import pylab as P
import MicroscopyPython as M
from MicroscopyPython.Utilities import generateWorkingDirectoryByDate
from MicroscopyPython import Settings 

#-------------------------------------------------------------------------------   
#-------------------------------------------------------------------------------
#""" Graphical User Interface and LogWindow"""
from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow
gui = M.application = MicPyWxApplication()
gui.logWindow = LogWindow()
gui.logWindow.Position = (1413, 498)
gui.logWindow.Size = (507, 176)

gui.shellWindow.Size = (750, 525)
gui.shellWindow.Position = (679, 503)


#-------------------------------------------------------------------------------   
#-------------------------------------------------------------------------------
#""" Analog Positioners """
from MicroscopyPython.Positioners import AnalogPositioner
from MicroscopyPython.wxGlade import PositionerControlWindow

# MIPOS 100 z-piezo for objective ---------------------------------------------- 
objPositioner = AnalogPositioner(Settings.Positioners.AnalogPositioner.STIRF.Mipos100)
gui.miposControlWindow = PositionerControlWindow(objPositioner, (1350,0),\
                                                   'Mipos Objektivpiezo')
gui.miposControlWindow.Size = (236, 255)
gui.miposControlWindow.Position = (680, 4)
objPositioner.open(updateGUI = True)

# x-y-ax. galvo mirror 
galvoSettings = Settings.Positioners.AnalogPositioner.STIRF.GalvosSunny
galvos = AnalogPositioner(galvoSettings)
galvos.open()
gui.galvoControlWindow = PositionerControlWindow( \
    galvos, title = 'Galvos')
gui.galvoControlWindow.Size = (236, 255)
gui.galvoControlWindow.Position = (927, 6)
#-------------------------------------------------------------------------------    
#-------------------------------------------------------------------------------
# #""" Laser AOTF objects """
from MicroscopyPython.Devices.Laser import LaserUSBPCI, Laser
from MicroscopyPython.wxGlade.LaserControlWindow import LaserControlWindow
laserBlue = LaserUSBPCI(Settings.Devices.Laser.TIRFSIM_SM_AOTF_blue, \
                         name="blankingBlue")
gui.laserControlWindowBlue = LaserControlWindow(laserBlue)
laserPurpel = Laser(Settings.Devices.Laser.TIRFSIM_Oxxius405, \
                         name="blankingYellow")
gui.laserControlWindowPurpel = LaserControlWindow(laserPurpel)
gui.laserControlWindowPurpel.Size = (257, 88)
gui.laserControlWindowPurpel.Position = (908, 275)

laserBlue.controlWindow.SetTitle("Blue Laser Power Control")
laserPurpel.controlWindow.SetTitle("Purpel Laser Power Control")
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

gui.cameraWindow = VTK2dWindow(title='OrcaFlash', statusBar=True, pos = (0, 0), size=cam.getFrameSize()/3)
gui.cameraWindow.setDynamicResize(True)    
# cameraManager is the HardwareManager to manager frame acquisition and display
cameraManager = CameraManager(cam, gui.cameraWindow)
cameraManager.setBitDepthAdaptation(True)    
cameraManager.setContinuousAutoscale(True)
if cam.opened:
    cameraManager.start()
gui.cameraControlWindow = CameraControlWindow(cameraManager, pos=(0,718), title="CameraControl - OrcaFlash")
gui.cameraControlWindow.Size = (675, 307)


from MicroscopyPython import Controllers, wxGlade
from MicroscopyPython.Controllers.TrajectoryController import TrajectoryController
trajectoryController = Controllers.TrajectoryController.TrajectoryController(None)
gui.trajectoryControllerControlWindow = \
     wxGlade.TrajectoryControlWindow( \
        trajectoryController, (1425, 516))

trajectoryController.addPositioner(galvos, 'Galvos')
gui.trajectoryControllerControlWindow.Size = (345, 426)
gui.trajectoryControllerControlWindow.Position = (1172, 5)

M.Utilities.generateWorkingDirectoryByDate('C:\\Users\\Dominic\\Desktop\\Measurements')

from MicroscopyPython.Microscopes.rocs import rocs
rocs = rocs(cameraManager, galvos, trajectoryController, objPositioner, laserPurpel)
rocs.start()

gui.setTimeToZero()
gui.mainLoop()