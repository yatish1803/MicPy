# ***** setupMiSerB *****
"""This file is a setup file for the Miserb setup."""

#==================================
# **** basic setup parameter *****
#==================================
wavelength = 491.5
L = correctionWavelength='488'   # '488', '800'
objectiveDet='20x' # '20x', '40x'

#==================================
# **** import *****
#==================================

# often needed modules:
import 	ctypes 				as C	#@UnusedImport 
import  glob 				as G	#@UnusedImport
import os
import sys							#@UnusedImport 
import 	MicroscopyPython 	as M	#@UnusedImport 
import	numpy 				as N	#@UnusedImport 
import	matplotlib.pyplot 	as P	#@UnusedImport 
import 	matplotlib.image 	as mPi 	#@UnusedImport
import	scipy 				as S	#@UnusedImport
from 	scipy import stats			#@UnusedImport
import	time 				as T	#@UnusedImport 
import wx


import	MicroscopyPython.Geometry 			as Geom		#@UnusedImport
import	MicroscopyPython.Settings			as Settings
import	MicroscopyPython.Definitions		as Definitions
import	Theory 								as Theo		#@UnusedImport 

# modules:
from MicroscopyPython 							import 	Positioners, \
														Holograms
from MicroscopyPython.wxGlade 					import 	WxCore
from MicroscopyPython.Controllers				import MiserbHologramController

# classes:
from MicroscopyPython.Cameras.OrcaFlash 				import OrcaFlash
from MicroscopyPython.Cameras.PF_DS1_80 				import PF_DS1_80_MIL9 
from MicroscopyPython.Displays.Direct2dWindow			import Direct2dWindow
from MicroscopyPython.Displays.VTKWindows 				import VTK2dWindow
from MicroscopyPython.Devices.LaserUnit	 				import LaserUnit	
from MicroscopyPython.Devices.LaserCobolt				import CoboltRS232
from MicroscopyPython.HardwareManagers.ScopeManager		import ScopeManager
from MicroscopyPython.HardwareManagers.CameraManagers 	import CameraManager
from MicroscopyPython.wxGlade 							import PositionerControlWindow, \
                                    			    			   CameraControlWindow,\
                                    			    			   ScopeControlWindow
from MicroscopyPython.FormBuilder.rotatorControlWindow 	import RotatorControlWindow
from MicroscopyPython.FormBuilder.MiserbLaserControl	import MiserbLaserControl
from MicroscopyPython.FormBuilder.MiserbScanMirrorWindow import MiserbScanMirrorWindow	#@UnusedImport 
from MicroscopyPython.Microscopes 						import Miserb 
from MicroscopyPython.Microscopes 						import STED_MISERB
#==================================
# **** setup general GUI and log Window *****
#==================================
gui = M.application = WxCore.MicPyWxApplication(shellPos = (-757, 690), shellSize = (757, 506))

gui.logWindow = WxCore.LogWindow()
gui.logWindow.SetPosition(pt=(-757,520))
gui.logWindow.SetSize(size=(757,169))


#==================================
#**** setup OrcaFlash camera *****
#==================================
cam = OrcaFlash(Settings.Cameras.OrcaFlash,\
			expTime=10e-3,\
			region = (0, 2047, 0, 2047),\
			binning=(1,1), \
			flipped = (False, False),\
			objective=objectiveDet)
cam.open()
# if cam is water cooled make sure that water is flowing before turn on cam cooling 
cam.turnSensorCoolerOn()

gui.cameraWindow = VTK2dWindow(title='OrcaFlash', \
							statusBar=True, \
							pos = (182, 0), \
							size=cam.getFrameSize()*0.25)
gui.cameraWindow.setDynamicResize(True)	

cM = cameraManager = CameraManager(cam, gui.cameraWindow)
cM.setBitDepthAdaptation(True)
cM.setContinuousAutoscale(True)

# if cam.opened:
# 	cM.start()
# 	a=cM.getCornerCoords(cM.getWaveFromCurrentFrame())[0,0]*1e6
# 	cM.wholeRegion=cM.getRegionWave([a,a],[-a,-a])
# 	del a

if cam.opened:
	cM.start()
gui.cameraControlWindow = CameraControlWindow(cM,pos=(-380,150),title="OrcaFlash ctrl")
gui.cameraControlWindow.SetSize(size=(381,369))
#==================================
# **** setup PhotonFocus camera *****
#==================================
cam2 = PF_DS1_80_MIL9(Settings.Cameras.SoliosMil.LabA4)
cam2.open()
cam2.setExposureTime(0.0005)

gui.cameraWindow2 = VTK2dWindow(title="PhotonFocus", \
									statusBar=True, \
									pos = (180,665), \
									flipped=(False, True),\
									size=cam2.getFrameSize()*0.5)
gui.cameraWindow2.setDynamicResize(True)
cameraManager2 = CameraManager(cam2,gui.cameraWindow2, 'wx')
cM2 =cameraManager2

if cam2.opened:
	cM2.start()
cM2.setContinuousAutoscale(True)

cM2.ell=STED_MISERB.EllipseFitAlignment(cM2, 0.3, "ellFit")
cM2.ell.fitRunning = True
cM2.insertTodoItem("fitEllipse", None, cM2.ell._ellFit)
cM2.switchOnTodoItems(["fitEllipse"])
cM2.ell._ellFit()


def setell0():
	cM2.ell.data0 = [list(cM2.ell.center),cM2.ell.centerOfMass,cM2.ell.a,cM2.ell.b,cM2.ell.alpha,cM2.ell.ellipticity,0]

cM2.ell.data = [list(cM2.ell.center),cM2.ell.centerOfMass,cM2.ell.a,cM2.ell.b,cM2.ell.alpha,cM2.ell.ellipticity,None]
def getell():
	cM2.ell.data = [list(cM2.ell.center),cM2.ell.centerOfMass,cM2.ell.a,cM2.ell.b,cM2.ell.alpha,cM2.ell.ellipticity,None]
	cM2.ell.data[6] = Settings.Microscopes.Miserb.fromYtoAngle[objectiveDet]*(cM2.ell.data[0][0]-cM2.ell.data0[0][0])


gui.cameraControlWindow2=CameraControlWindow(cM2,pos=(-759,150),	title="PhotonFocus ctrl" )
gui.cameraControlWindow2.SetSize(size=(381,369))



# ***** setup piezo positioner ****
#==================================
#piezoPositioner = Positioners.DigitalStepAnalogPositioner(Settings.Positioners.AnalogPositioner.LabA4.PJnanoSX400capDigitalControl)
piezoPositioner = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA4.PJnanoSX400cap)
gui.piezoPositionerControl = PositionerControlWindow(piezoPositioner,(-985, 932),'piezo ctrl')
piezoPositioner.lateralCenterPosition=[0.0]
pPosi = piezoPositioner

#==================================
# ***** setup piezo monitor ****
#==================================

scopeManager = ScopeManager(1, (0,), Definitions.NIDAQ.PCI6229,sampleRate = 2000, numberOfSamples = 200)
sm = scopeManager
gui.scopeControlWindow = ScopeControlWindow( \
   scopeManager, pos = (-1130, 150))
gui.scopeControlWindow.SetSize(size=(370,265))

scopeManager.start()
scopeManager.setDisplayParameters(timeToDisplay=10)
gui.shellWindow.todoOnClose.extend([ \
   lambda : scopeManager.setState('stop', updateGUI = False)])

scopeManager.addScopeWindow((0,), (-1670, 150), (540, 520), \
    'piezo scope')
gui.piezoScope = sm.scopeWindows[0]["window"]
gui.piezoScope.setRangeAndOffset(0,range=N.array([14.5]),offset=N.array([4.5]))


#======================================
# ***** setup piezo rotation controller *****
#======================================
rotator = Positioners.MotionController(0,Settings.Positioners.MotionController.LabA4,scopeWindow=None)
gui.rotatorControl = RotatorControlWindow(rotator,(-985,519), title = 'rotator ctrl')
gui.rotatorControl.Show()
gui.rotatorControl.SetSize(size=(226,169))

#==================================
# ***** setup galvo positioner *****
#==================================
galvoPositioner = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA4.GalvoMirror)
gui.galvoPositionerControl = PositionerControlWindow(galvoPositioner,(-985, 690),'mirror ctrl')
gPosi = galvoPositioner

#==================================
# ***** setup laser unit *****
#==================================
laser491 = CoboltRS232(Settings.Devices.Laser.LabA4_Cobolt, gui.logWindow)   
laser491.open()
laser491.setLaserOnWaitForPower()
laserUnit = LaserUnit(Settings.Devices.Laser.LabA4)

gui.laserControl = MiserbLaserControl(laserUnit,(-1131 ,415), "Laser ctrl")
gui.laserControl.SetSize(size=(371,103))
#gui.atExit(laser491.close())


#==================================
# SLM-hologram ----------
#==================================
gui.slmWindow = Direct2dWindow('slmScreen',(1920,150),Settings.Devices.SLM.PLUTO.labA4.dataSize,\
								style=wx.NO_BORDER|wx.STAY_ON_TOP)

gui.slmWindowWX = wx.ClientDC(gui.slmWindow)
##gui.slmWindow.ToggleWindowStyle(wx.STAY_ON_TOP)

gui.slmWindow2 = Direct2dWindow('slmScreen2',(-1210,-1000),Settings.Devices.SLM.PLUTO.labA4.dataSize)
gui.slmWindow2.Show(False)

#miserbConfig = Miserb.MiserbConfig()
#M.application.atExit(miserbConfig.saveConfigFile)

#holo.Ctrl = MiserbHologramController.MiserbHologramController(gui.slmWindow,miserbConfig)
#holo.Ctrl.checkWindow = gui.slmWindow2
#holo.Ctrl.checkWinUpdateByEvent = False

Holograms.MiserbHologram.folder = "G:/Alex/data/Holograms"
H = Holograms.MiserbHologram(\
        Settings.Devices.SLM.PLUTO.dimensions, \
        None,\
        list(Settings.Devices.SLM.PLUTO.labA4.angleRad), \
        Settings.Devices.SLM.PLUTO.maxLUT[L],\
		correctionWavelength = correctionWavelength, \
		correctionLUTDatapath= Settings.Devices.SLM.PLUTO.labA4.correctionLUTDatapath)


AU = MiserbHologramController.AlignUnit(Settings.Devices.SLM.PLUTO.labA4, Settings.Controllers.MiserbHologramController, cameraManager, gui.slmWindow)
B = Holograms.BesselBeam(wavelength, correctionWavelength, Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
MB = Holograms.MultiBesselBeam(wavelength, correctionWavelength, Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
G = Holograms.GaussBeam(wavelength, correctionWavelength, Settings.Devices.SLM.PLUTO.labA4, gui.slmWindow, AU)
#holoCtrl.loadHolograms("1",H.folder)
#holoCtrl.displayHologram("1")

#==================================
# measurement-modules --- 
#==================================


mic = Miserb.MiserbMicroscope(gui, piezoPositioner, cameraManager, galvoPositioner, laserUnit, cam, AU)
micFast = Miserb.MiserbMicroscopeFast(gui, piezoPositioner, cameraManager, galvoPositioner, laserUnit, cam, Settings.Microscopes.MiserbFast, AU)




#==================================
# generate new path for the day's data *****
#==================================

path="G:\\Alex\\data\\"+T.strftime("%Y-%m-%d",T.gmtime())
if not os.path.isdir(path):
	os.mkdir(path)
os.chdir(path)
os.startfile(path)

#P.plot.doc = "".join(list(P.plot.__doc__))
P.plot.__doc__ ="moved to .doc, takes to much space and disturbs hologram"

#==================================
# **** start everything *****
#==================================
rHP = Miserb.removeHotPixels(cM2,2)
cM2.showCenterCross(show=True, color=(0, 1, 0.5, 0.2))

gui.mainLoop(False)
