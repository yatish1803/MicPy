
'''
Created on May 12, 2011

@author: marc
'''
import numpy as N
import pylab as P
import MicroscopyPython as M
from MicroscopyPython import Definitions, Settings

################################
##			SETUP GUI
################################

from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow

gui = M.application = MicPyWxApplication(shellPos=(0,0))

logWindow = LogWindow()


 

################################
##		 SCOPE MANAGER
###############################


from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
from MicroscopyPython.wxGlade import ScopeControlWindow
  
scopeManager = ScopeManager(device = 1, channels = (0, 1, 2, 3, 4), \
   definitions = Definitions.NIDAQ.PCI6133, sampleRate = 100000, \
   numberOfSamples = 10000)
scopeManager.setTiming(finite = False)
gui.scopeControlWindow = ScopeControlWindow(scopeManager)
scopeManager.addScopeWindow([0, 1, 2], (80,0), (450, 600), 'x1, y1, z2')
scopeManager.addScopeWindow([3, 4], (530, 0), (450, 600), 'ch3, ch4')
scopeManager.start()
 


################################
##			 CAMERA
################################


from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.Cameras.AxioCam import AxioCam
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager
from MicroscopyPython.wxGlade import CameraControlWindow
# 
gui.cameraWindow = VTK2dWindow(title = 'Brightfield Display', statusBar = True)
cam = AxioCam(Settings.Cameras.AxioCam64LabB3)
cam.magnification = Settings.Cameras.AxioCam64LabB3.magnification
cam.open()
 
cameraManager = CameraManager(cam, gui.cameraWindow)
cameraManager.start()
gui.cameraControlWindow = CameraControlWindow(cameraManager)
# 
center = Settings.Cameras.AxioCam64LabB3.laserCenterPixel
size = cam.getCenterQuadrantSize()
region = N.vstack((center - (size/2), center + (size/2))).\
							transpose().ravel()
cameraManager.setRegion(region, waitForSuccess = False)

 

###############################
#			 PIEZO
###############################
 

from MicroscopyPython.Positioners import JenaPiezo
from MicroscopyPython.wxGlade.PositionerControlWindow import \
PositionerControlWindow, setPositionerKeyTable
 
piezo = JenaPiezo(Settings.Positioners.JenaPiezo)
gui.piezoControlWindow = PositionerControlWindow(piezo, title = 'Piezo')


###############################
#		 LASER POSITIONER
###############################
 
from MicroscopyPython.Positioners import AnalogPositioner
# PositionerControlWindow loaded above

  
laserPositioner = AnalogPositioner( \
	Settings.Positioners.AnalogPositioner.PfmEmbl.GalvosWithPowerModulation)
laserPositioner.waveFormOutput.setReferenceClockSource( \
	scopeManager.scopeInput.getMasterTimebaseSource())
laserPositioner.waveFormOutput.setReferenceClockRate( \
	scopeManager.scopeInput.getMasterTimebaseRate())
gui.laserPositionerControlWindow = PositionerControlWindow(laserPositioner, \
    title = 'laserPositioner')


################################
##			   2 Microscopes: PFM(Control of Laser,Piezo and QPD) & Microscope(Control of Piezo and Camera)
################################


from MicroscopyPython.Microscopes.PhotonicForceMicroscope import PFMwithLaserScanner
from MicroscopyPython.Microscopes.Microscope import Microscope 
from MicroscopyPython.wxGlade import PFMControlWindow, MicroscopeControlWindow

pfm = PFMwithLaserScanner(scopeManager, cameraManager, piezo, \
   laserPositioner)
pfm.scanSettings['avg'] = scopeManager.channels
pfm.scanSettings['std'] = scopeManager.channels


gui.pfmControlWindow = PFMControlWindow(pfm)
gui.microscopeControlWindow = MicroscopeControlWindow.MicroscopeControlWindow(pfm)


################################
##	  TRAJECTORY CONTROLLER
################################

# from MicroscopyPython.Controllers.TrajectoryController import \
# TrajectoryController
# from MicroscopyPython.wxGlade import TrajectoryControlWindow
 
##trajectoryController = TrajectoryController(scopeManager)
##gui.trajectoryControllerControlWindow = \
##   TrajectoryControlWindow(trajectoryController)
##trajectoryController.addPositioner(laserPositioner, 'laserPositioner')

#gui.microscopeControlWindow = MicroscopeControlWindow(pfm)



#===============================================================================


################################
##			 THEORY
################################

from MicroscopyPython.Controllers.TheoryController import TheoryController
from MicroscopyPython.wxGlade import TheoryControlWindow

theory = TheoryController(stats = None)
theoryControlWindow = TheoryControlWindow(theory)

################################
##			 Microscope
################################


################################
##         MISC STUFF
################################

#===============================================================================
# for window in [gui.logWindow, gui.cameraWindowBf, gui.cameraWindowFl, \
#	gui.cameraControlWindow]:
#	setPositionerKeyTable(window, gui.piezoControlWindow)
#===============================================================================

gui.mainLoop()





