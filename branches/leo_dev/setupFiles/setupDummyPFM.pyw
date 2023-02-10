
""" Piezo has to be started after camera, but does not explicitly need it. """

""" Galvo/AOD has to be started after scopeManager, but does not explicitly need it. """

################################################
##			SETUP COMPONENTS TO START
################################################

startTheoryWindow = True
startCamera = True
startScopeManager = True
startPiezo = True
startGalvo = True
startPFM = True
startMicroscope = True
startTrajectoryController = False


################################################
##     STANDARD AND MULTIPLE USED IMKPORTS
################################################

import numpy as N
import pylab as P
import MicroscopyPython as M
from MicroscopyPython import Definitions, Settings
from MicroscopyPython.wxGlade.PositionerControlWindow import PositionerControlWindow


################################################
##					SETUP GUI
################################################

from MicroscopyPython.wxGlade.WxCore import MicPyWxApplication, LogWindow

M.application = MicPyWxApplication()
gui = M.application
gui.logWindow = LogWindow()


################################################
##			STARTING THEORY WINDOW
################################################

if startTheoryWindow:
	
	from MicroscopyPython.Controllers.TheoryController import TheoryController
	from MicroscopyPython.wxGlade import TheoryControlWindow
	
	theory = TheoryController(stats = None)
	gui.theoryControlWindow = TheoryControlWindow(theory)


################################################
##				SCOPE MANAGER
################################################

if startScopeManager:
	
	from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
	from MicroscopyPython.wxGlade.ScopeControlWindow import ScopeControlWindow
	
	scopeManager = ScopeManager(0, [0, 1, 2], Definitions.NIDAQ.PCI6133, dummyMode = True)
	gui.scopeControlWindow = ScopeControlWindow(scopeManager, pos = (705, 0))
	scopeManager.addScopeWindow([0,1], (728, 228), (500,300), 'xy')
	scopeManager.start()


################################################
##				CAMERA MANAGER
################################################

if startCamera:
	from MicroscopyPython.Cameras.DummyCamera import DummyCamera
	from MicroscopyPython.wxGlade.CameraControlWindow import CameraControlWindow
	from MicroscopyPython.HardwareManagers.CameraManagers import \
		CameraManagerBrightFluoDigitalSwitch
	from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
	from MicroscopyPython.NIDAQmx import DummyDigitalSwitchArray
	
	digitalSwitchArray = DummyDigitalSwitchArray(Settings.NIDAQmx.DigitalSwitchArray.LabA2)
	gui.cameraWindowBf = VTK2dWindow(title = 'Bright Field', statusBar = True)
	gui.cameraWindowFl = VTK2dWindow(title = 'Fluorescence', statusBar = True)
	cam = DummyCamera()
	cam.open()
	
	cameraManager = CameraManagerBrightFluoDigitalSwitch(cam, \
		[gui.cameraWindowBf, gui.cameraWindowFl], digitalSwitchArray, \
		Settings.Managers.CameraManagerBrightFluoDigitalSwitch.LabA2, None)
	cameraManager.start()
	
	gui.cameraControlWindow = CameraControlWindow(cameraManager, \
		pos = (112, 0))


################################################
##					GALVOS
################################################

if startGalvo:
	from MicroscopyPython.Positioners import DummyGalvos
	
	galvos = DummyGalvos(None, Settings.Positioners.DummyGalvos)
	gui.galvoControlWindow = PositionerControlWindow(galvos, pos = (478, 243))


################################################
##					PIEZO
################################################

if startPiezo:
	from MicroscopyPython.Positioners import DummyPiezo
	
	piezo = DummyPiezo(Settings.Positioners.DummyPiezo)
	gui.piezoControlWindow = PositionerControlWindow(piezo, pos = (478, 0))


################################################
##				  	 PFM
################################################

if startPFM:
	from MicroscopyPython.Microscopes.PhotonicForceMicroscope import PFMwithLaserScanner
	from MicroscopyPython.wxGlade.PFMControlWindow import PFMControlWindow
	
	pfm = PFMwithLaserScanner(scopeManager, cameraManager, piezo, galvos)
	gui.pfmControlWindow = PFMControlWindow(pfm, (478, 241))


################################################
##		 	    MICROSCOPE OBJEKT
################################################

if startMicroscope:
	from MicroscopyPython.wxGlade.MicroscopeControlWindow import MicroscopeControlWindow
	
	gui.microscopeControlWindow = \
		MicroscopeControlWindow(pfm, pos = (264, 292))


################################################
##		     TRAJECTORY CONTROLLER
################################################

if startTrajectoryController:
	from MicroscopyPython.Controllers.TrajectoryController import TrajectoryController
	from MicroscopyPython.wxGlade.TrajectoryControlWindow import TrajectoryControlWindow
	
	trajectoryController = TrajectoryController()
	gui.trajectoryControlWindow = TrajectoryControlWindow(trajectoryController, \
		pos = (728, 526))
	trajectoryController.addPositioner(galvos, 'galvo')


################################################
##		     	   START MICPY
################################################

gui.mainLoop()

