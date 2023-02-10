# ***** setupMiSerB *****
"""This file is a setup file for the Miserb setup."""

#==================================
# **** set some basic setup parameter *****
#==================================

objectiveDet='20x' # '20x', '40x'

#==================================
# **** import *****
#==================================

import numpy as N
import ctypes as C
import matplotlib.pyplot as P
import time as T
import os
from MicroscopyPython.Core import info, warning,error

import MicroscopyPython as M
from MicroscopyPython import 	NIDAQmx,\
							 	Positioners, \
							 	Definitions, \
							 	Settings, \
							 	wxGlade, \
								Holograms, \
								Controllers

from MicroscopyPython.Devices import 	LaserUnit, \
										AOTFncCtrl

from MicroscopyPython.Devices.LaserCobolt import CoboltRS232

from MicroscopyPython.Microscopes.Miserb import 	MiserbMicroscope,\
													MiserbMicroscopeFast

from MicroscopyPython.Controllers.MiserbHologramController import 	AlignUnit											

from MicroscopyPython.Displays import 	Direct2dWindow, \
										VTKWindows 
from MicroscopyPython.Displays.VTKWindows import VTK2dWindow

from MicroscopyPython.wxGlade import 	WxCore, \
										PositionerControlWindow, \
										CameraControlWindow, \
										ScopeControlWindow	

from MicroscopyPython.Cameras.AxioCam import AxioCam
from MicroscopyPython.Cameras.OrcaFlash import OrcaFlash
from MicroscopyPython.Cameras.PF_DS1_80 				import PF_DS1_80_MIL9  
	
from MicroscopyPython.HardwareManagers.CameraManagers import CameraManager

from MicroscopyPython.FormBuilder.rotatorControlWindow import RotatorControlWindow
from MicroscopyPython.FormBuilder.MiserbLaserControl	import MiserbLaserControl
from MicroscopyPython.FormBuilder.MiserbScanMirrorWindow import MiserbScanMirrorWindow
from MicroscopyPython.HardwareManagers.ScopeManager import ScopeManager
from MicroscopyPython.Microscopes 						import STED_MISERB


from Theory import Physics as Ph


#==================================
# **** setup general GUI and log Window *****
#==================================
gui = M.application = WxCore.MicPyWxApplication(shellPos = (-674, 725), shellSize = (674, 475))
	
gui.logWindow = WxCore.LogWindow()
gui.logWindow.SetDimensions(-674,511,674,215)


#==================================
# **** setup camera Orca *****
#==================================


cam = OrcaFlash(Settings.Cameras.OrcaFlash ,expTime=10e-3,region = (0, 2047, 0, 2047),binning=(1,1), flipped = (False, False),objective=objectiveDet)
cam.open()
# if cam is water cooled make sure that water is flowing before turn on cam cooling 
cam.turnSensorCoolerOn()


gui.cameraWindow = VTK2dWindow(title='OrcaFlash', statusBar=True, pos = (127, 0), size=[1165,1165])
gui.cameraWindow.setDynamicResize(True)	
	
cameraManager = CameraManager(cam, gui.cameraWindow)
cameraManager.setBitDepthAdaptation(True)	
cameraManager.setContinuousAutoscale(True)

if cam.opened:
	cameraManager.start()

gui.cameraControlWindow = CameraControlWindow(cameraManager, pos=(-410,150), title="CameraControl - OrcaFlash")

#==================================
# **** setup camera Photon Focus *****
#==================================

cam2 = PF_DS1_80_MIL9(Settings.Cameras.SoliosMil.LabA4)
cam2.open()
cam2.setExposureTime(0.00001)

gui.cameraWindow2 = VTK2dWindow(title="PhotonFocus", \
									statusBar=True, \
									pos = (1284,0), \
									flipped=(False, True),\
									size=[645,645])
gui.cameraWindow2.setDynamicResize(True)
cameraManager2 = CameraManager(cam2,gui.cameraWindow2, 'wx')
cameraManager2.setContinuousAutoscale(True)
cM2 =cameraManager2

if cam2.opened:
	cM2.start()
gui.cameraControlWindow2=CameraControlWindow(cM2,pos=(-820,150),	title="PhotonFocus ctrl" )

cM2.ell=STED_MISERB.EllipseFitAlignment(cM2, 0.3, "ellFit")
cM2.ell.fitRunning = True
cM2.insertTodoItem("fitEllipse", None, cM2.ell._ellFit)
cM2.switchOnTodoItems(["fitEllipse"])
cM2.ell._ellFit()

#==================================
# ***** setup piezo positioner ****
#==================================

#piezoPositioner = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA4.PJnanoSX400cap)
piezoPositioner = Positioners.DigitalStepAnalogPositioner(Settings.Positioners.AnalogPositioner.LabA4.PJnanoSX400capDigitalControl)
	
gui.piezoPositionerControl = wxGlade.PositionerControlWindow(piezoPositioner, (-904,950), 'Sample Mount Piezo Positioner')

piezoPositioner.lateralCenterPosition=[0.0]

#==================================
# ***** setup galvo positioner *****
#==================================

galvoPositioner = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA4.GalvoMirror)
	
gui.galvoPositionerControl = wxGlade.PositionerControlWindow(galvoPositioner, (-904,696), 'Scan Mirror Positioner')

#======================================
# ***** setup piezo rotation controller *****
#======================================

rotator = Positioners.MotionController(0, M.Settings.Positioners.MotionController.LabA4, scopeWindow=None)
gui.rotWin = RotatorControlWindow(rotator,(-904,528),title = 'Rotator Control')
gui.rotWin.Show()

#==================================
# ***** setup laser unit *****
#==================================

laser491 = CoboltRS232(Settings.Devices.Laser.LabA4_Cobolt, gui.logWindow)   
laser491.open()
laser491.setLaserOnWaitForPower()

laserUnit = LaserUnit.LaserUnit(Settings.Devices.Laser.LabA4)

gui.miserbLaserControl = MiserbLaserControl(laserUnit,(-1210 ,788), "Laser Control")

#==================================
# SLM-hologram ----------
#==================================

gui.slmWindow = Direct2dWindow.Direct2dWindow('slmScreen', (1920-7,150-29), (Settings.Devices.SLM.PLUTO.labA4.screenSize))

H491 = Holograms.MiserbHologram(\
		Settings.Devices.SLM.PLUTO.labA4.dimensions, \
		None,\
		list(Settings.Devices.SLM.PLUTO.labA4.angleRad), \
		Settings.Devices.SLM.PLUTO.labA4.maxLUT['488'], \
		'488', \
		correctionLUTDatapath=Settings.Devices.SLM.PLUTO.labA4.correctionLUTDatapath)

AU = AlignUnit(Settings.Devices.SLM.PLUTO.labA4, Settings.Controllers.MiserbHologramController, cameraManager, gui.slmWindow)

B491 = Holograms.BesselBeam(491.5, '488', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
MB491 = Holograms.MultiBesselBeam(491.5, '488', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
G491 = Holograms.GaussBeam(491.5, '488', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)

B800 = Holograms.BesselBeam(800, '800', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
MB800 = Holograms.MultiBesselBeam(800, '800', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
G800 = Holograms.GaussBeam(800, '800', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)

B840 = Holograms.BesselBeam(840, '840', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
MB840 = Holograms.MultiBesselBeam(840, '840', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
G840 = Holograms.GaussBeam(840, '840', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)

B880 = Holograms.BesselBeam(880, '840', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
MB880 = Holograms.MultiBesselBeam(880, '840', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
G880 = Holograms.GaussBeam(880, '840', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)

B920 = Holograms.BesselBeam(920, '840', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
MB920 = Holograms.MultiBesselBeam(920, '840', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
G920 = Holograms.GaussBeam(920, '840', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)

B760 = Holograms.BesselBeam(760, '760', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
MB760 = Holograms.MultiBesselBeam(760, '760', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
G760 = Holograms.GaussBeam(760, '760', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)

B820 = Holograms.BesselBeam(820, '820', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
MB820 = Holograms.MultiBesselBeam(820, '820', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
G820 = Holograms.GaussBeam(820, '820', Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)


#==================================
# generate new path for the day's data *****
#==================================

path="G:\Tobias\micPyMeasurementData/"+T.strftime("%Y-%m.%d",T.gmtime())
if not os.path.isdir(path):
	os.mkdir(path)

os.chdir(path)

#==================================
# start Microscope *****
#==================================

mic=MiserbMicroscope(gui, piezoPositioner, cameraManager, galvoPositioner, laserUnit, cam, AU)
micFast=MiserbMicroscopeFast(gui, piezoPositioner, cameraManager, galvoPositioner, laserUnit, cam, Settings.Microscopes.MiserbFast, AU)

#==================================
# start Scope Manager *****
#==================================

scopeManager = sm = ScopeManager(device = 1, \
	   channels = [0], \
	   definitions = Definitions.NIDAQ.PCI6133, sampleRate = 2000, \
	   numberOfSamples = 200)
scopeControlWindow = ScopeControlWindow(scopeManager,pos=(-1292,940))
scopeManager.start()
#scopeManager.addScopeWindow([0], (1681, 0), (400, 600), 'yPos')
#scopeManager.scopeWindows[0]['window'].setFontFactor(0.92)



#==================================
# **** start everything *****
#==================================
gui.mainLoop(False)