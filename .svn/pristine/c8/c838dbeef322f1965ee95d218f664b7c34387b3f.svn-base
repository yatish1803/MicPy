import numpy as N
import pylab as P
import MicroscopyPython as M
from MicroscopyPython import Definitions, Settings


################################
##			SETUP GUI
################################

from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow

M.application = MicPyWxApplication()
gui = M.application
logWindow = LogWindow()


################################
##		 SCOPE MANAGER
################################

from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
from MicroscopyPython.wxGlade import ScopeControlWindow

scopeManager = ScopeManager(device = 1, channels = (0, 1, 2, 3, 4, 5), \
   definitions = Definitions.NIDAQ.PCI6133, sampleRate = 100000, \
   numberOfSamples = 10000)
scopeManager.setTiming(finite = False)
gui.scopeControlWindow = ScopeControlWindow(scopeManager)
scopeManager.addScopeWindow([0, 1, 2], (80,0), (450, 600), 'x1, y1, z2')
scopeManager.addScopeWindow([3, 4, 5], (530, 0), (450, 600), 'refDiode, AOD X, AOD Y')
scopeManager.start()


################################
##			 CAMERA
################################

from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
from MicroscopyPython.Cameras.AxioCam import AxioCam
from MicroscopyPython.HardwareManagers.CameraManagers import \
	CameraManagerBrightFluoDigitalSwitch
from MicroscopyPython.wxGlade import CameraControlWindow
from MicroscopyPython.NIDAQmx import DigitalSwitchArray

gui.cameraWindowBf = VTK2dWindow(title = 'Brightfield Display', statusBar = True)
gui.cameraWindowFl = VTK2dWindow(title = 'Fluorescence Display', statusBar = True)
cam = AxioCam(Settings.Cameras.AxioCam64LabB3)
#cam.magnification = Settings.Cameras.PVCamera.PfmEmbl.magnification
cam.open()

digitalSwitchArraySettings = Settings.NIDAQmx.DigitalSwitchArray.LabA2
doubleDisplaySettings = Settings.Managers.CameraManagerBrightFluoDigitalSwitch.LabA2
digitalSwitchArray = DigitalSwitchArray(digitalSwitchArraySettings)

cameraManager = CameraManagerBrightFluoDigitalSwitch(cam, \
    [gui.cameraWindowBf, gui.cameraWindowFl], digitalSwitchArray, \
    doubleDisplaySettings, 'wx')
cameraManager.start()
gui.cameraControlWindow = CameraControlWindow(cameraManager)

center = Settings.Cameras.PVCamera.PfmEmbl.laserCenterPixel
size = cam.getCenterQuadrantSize()
region = N.vstack((center - (size/2), center + (size/2))).\
								transpose().ravel()
cameraManager.setRegion(region)
#<<<<<<< .mine
cameraManager.setExpTime(10e-3)
#=======
#cameraManager.setRegion([200, 800, 200, 800])
cameraManager.setExpTime(10e-3)
#cameraManager.setExpTime(100e-3)
#>>>>>>> .r2829
cameraManager.setBinning((1, 1))

cameraManager.switchOnTodoItems(['switchIllumination'], True)
gui.cameraControlWindow.autoSwitchIlluminationCheckBox.SetValue(True)


################################
##	   AOD / LASER SCANNER
################################

from MicroscopyPython.Positioners import AnalogPositioner
from MicroscopyPython.wxGlade.PositionerControlWindow import \
	PositionerControlWindow, setPositionerKeyTable

laserPositioner = AnalogPositioner( \
	Settings.Positioners.AnalogPositioner.PfmEmbl.GalvosWithPowerModulation)
laserPositioner.waveFormOutput.setReferenceClockSource( \
	scopeManager.scopeInput.getMasterTimebaseSource())
laserPositioner.waveFormOutput.setReferenceClockRate( \
	scopeManager.scopeInput.getMasterTimebaseRate())
gui.laserPositionerControlWindow = PositionerControlWindow(laserPositioner, \
	title = 'laserPositioner')


################################
##			 PIEZO
################################

from MicroscopyPython.Positioners import JenaPiezo

piezo = JenaPiezo(Settings.Positioners.JenaPiezo)
gui.piezoControlWindow = PositionerControlWindow(piezo, title = 'Piezo')


################################
##			  PFM
################################

from MicroscopyPython.Microscopes.PhotonicForceMicroscope import PFMwithLaserScanner
from MicroscopyPython.wxGlade.PFMControlWindow import PFMControlWindow

pfm = PFMwithLaserScanner(scopeManager, cameraManager, piezo, \
	laserPositioner)
pfm.scanSettings['avg'] = scopeManager.channels
pfm.scanSettings['std'] = scopeManager.channels
PFMControlWindow(pfm)


################################
##	  TRAJECTORY CONTROLLER
################################

#from MicroscopyPython.Controllers.TrajectoryController import \
#	TrajectoryController
#from MicroscopyPython.wxGlade import TrajectoryControlWindow

#trajectoryController = TrajectoryController(scopeManager)
#gui.trajectoryControllerControlWindow = \
#    TrajectoryControlWindow(trajectoryController)
#trajectoryController.addPositioner(laserPositioner, 'laserPositioner')

################################
##      NIDAQ MX (Multi) Positioner
################################

from MicroscopyPython.MultiPositioners.NIDAQmxPositioner import NIDAQmxPositioner
from MicroscopyPython.FormBuilder.NIDAQmxPositioner import TrapControl
   
s = Settings.Positioners.NIDAQmxPositioner.LabB3.ADOXYAODIntensityY
nidaqPos = NIDAQmxPositioner(s, scopeManager = scopeManager, cameraManager = cameraManager, \
    dummyMode = False, scopeWindows = True)
gui.NIDAQmxControlWindow = TrapControl(nidaqPos)
nidaqPos.activateSelectTrapByCtrlLeftDown()


################################
##			 THEORY
################################

from MicroscopyPython.Controllers.TheoryController import TheoryController
from MicroscopyPython.wxGlade import TheoryControlWindow

theory = TheoryController(stats = None)
theoryControlWindow = TheoryControlWindow(theory)


################################
##         MISC STUFF
################################

for window in [gui.logWindow, gui.cameraWindowBf, gui.cameraWindowFl, \
	gui.cameraControlWindow]:
    setPositionerKeyTable(window, gui.piezoControlWindow)

#mt = Controllers.MultiTrap(1e6, 50e3, trajectoryController = trajectoryController, \
#					cameraManager = cameraManager)

gui.mainLoop()