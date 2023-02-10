# ***** setupMiSerB *****

"""This file is a setup file for the Miserb setup."""

# often needed modules:
import 	ctypes 				as C	#@UnusedImport 
import  glob 				as G	#@UnusedImport
import 	MicroscopyPython 	as M	#@UnusedImport 
import	numpy 				as N	#@UnusedImport 
import  scipy.optimize		as O	#@UnusedImport
import	matplotlib.pyplot 	as P	#@UnusedImport  
import	scipy 				as S	#@UnusedImport
from 	scipy import stats			#@UnusedImport
import	time 				as T	#@UnusedImport 
os, sys = G.os, G.sys

import	MicroscopyPython.Microscopes.Miserb as Mise		#@UnusedImport
import	MicroscopyPython.Geometry 			as Geom		#@UnusedImport
import	MicroscopyPython.Settings			as Settings
import	Theory 								as Theo		#@UnusedImport 

# modules:
from Theory 								import 	*				#@UnusedWildImport 
from MicroscopyPython 						import 	NIDAQmx,\
													Positioners, \
													wxGlade,\
													Holograms
from MicroscopyPython.Displays 				import 	Direct2dWindow, \
													VTKWindows
from MicroscopyPython.Displays.VTKWindows 	import 	VTK2dWindow 
from MicroscopyPython.wxGlade 				import 	WxCore, \
													PositionerControlWindow, \
                                    			    CameraControlWindow 
from MicroscopyPython.Devices			  	import 	LaserUnit
from MicroscopyPython.Microscopes.Miserb 	import 	MiserbMicroscope,\
													AllignBeam

# classes:
from MicroscopyPython.Cameras.AxioCam 						import AxioCam 
from MicroscopyPython.Cameras.OrcaFlash 					import OrcaFlash
from MicroscopyPython.Cameras.PF_DS1_80 					import PF_DS1_80_MIL9 
from MicroscopyPython.HardwareManagers.CameraManagers 		import CameraManager
from MicroscopyPython.FormBuilder.rotatorControlWindow 		import RotatorControlWindow
from MicroscopyPython.FormBuilder.MiserbLaserControl		import MiserbLaserControl
from MicroscopyPython.FormBuilder.MiserbScanMirrorWindow	import MiserbScanMirrorWindow

#==================================
# **** setup general GUI and log Window *****
#==================================
gui = M.application = WxCore.MicPyWxApplication(shellPos = (1680, 720), shellSize = (674, 334))

gui.logWindow = WxCore.LogWindow()
gui.logWindow.SetDimensions(2770,0,584,212)

#==================================
#**** setup OrcaFlash camera *****
#==================================

cam = OrcaFlash(Settings.Cameras.OrcaFlash ,\
				expTime=10e-3,\
				region = (0, 2047, 0, 2047),\
				binning=(1,1), \
				flipped = (False, False))
cam.open()

gui.cameraWindow = VTK2dWindow(title='OrcaFlash', \
								statusBar=True, \
								pos = (1680, 0), \
								size=cam.getFrameSize()/3)
gui.cameraWindow.setDynamicResize(True)    

cameraManager = CameraManager(cam, gui.cameraWindow)
cameraManager.setBitDepthAdaptation(True)
cameraManager.setContinuousAutoscale(True)
cM=cameraManager
if cam.opened:
	cM.start()

cam.append = lambda function,*args,**kwargs: cM.appendTodoOnceItem(getattr(cam,function),*args,**kwargs)


gui.cameraControlWindow = CameraControlWindow(cM,\
												pos=(2355,0),\
												title="CameraControl - OrcaFlash")

#==================================
# **** setup PhotonFocus camera *****
#==================================
# 
# camPF = PF_DS1_80_MIL9(Settings.Cameras.SoliosMil.LabA4)
# camPF.open()
# 
# gui.cameraWindowPF = VTK2dWindow(title="PhotonFocus", \
# 									statusBar=True, \
# 									pos = (1178,0), \
# 									size=camPF.getFrameSize()/2)
# gui.cameraWindowPF.setDynamicResize(True)
# cameraManagerPF = CameraManager(camPF,gui.cameraWindowPF)
# cameraManagerPF.setContinuousAutoscale(True)
# cMPF =cameraManagerPF
# if camPF.opened:
# 	cMPF.start()
# cameraManagerPF.showCenterCross(True, color=(1,0,0,1))
# camPF.append = lambda function,*args,**kwargs: cMPF.appendTodoOnceItem(getattr(camPF,function),*args,**kwargs)	
# 
# gui.cameraControlWindowPF=CameraControlWindow(cMPF, \
# 							pos=(765,0), \
# 							title="cameraControl - PhotonFocus" )
# cam.getFrameSize
# 	

#==================================
# **** setup AxioCam camera *****
#==================================
# 
# camAxio = AxioCam(M.Settings.Cameras.AxioCamLabA4, \
# 					expTime=10e-3,\
# 					region= (0,1000,0,1300),\
# 					binning=(1,1),\
# 					flipped=(False, True),\
# 					sequentialMode = True)
# 					# flipped-> (horizontally,vertically)
# 
# camAxio.open()
# camAxio.magnification = camAxio.settings.magnification['40x']
# 
# gui.cameraWindowAxio = VTKWindows.VTK2dWindow(title = 'AxioCam',\
# 						statusBar = True,\
# 						pos = (145,0), \
# 						size =camAxio.getFrameSize()/2) 
# # gui.cameraWindowAxio.setDynamicResize(True)  
# 
# cMAxio = CameraManager(camAxio, gui.cameraWindow)
# cMAxio.setBitDepthAdaptation(True)
# cMAxio.setContinuousAutoscale(True)
# if camAxio.opened:
# 	cMAxio.start()
# camAxio.append = lambda function,*args,**kwargs: cMAxio.appendTodoOnceItem(getattr(camAxio,function),*args,**kwargs)
# 
# 
# gui.cameraControlWindowAxio = wxGlade.CameraControlWindow(cMAxio, \
# 														pos = (1680, 275),\
# 														title="CameraControl - AxioCam")
# camAxio.trigger = NIDAQmx.NIDAQmxImmediateSingleOutputTask(
# 	'Camera Trigger', 1, cam.settings.channels,N.array([[-10,10]]) ) 
# gui.cameraControlWindowAxio.cameraModeRadioBox.Disable()

#==================================
# ***** setup piezo positioner ****
#==================================

piezoPositioner = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA4.PJnanoSX400cap)

gui.piezoPositionerControl = wxGlade.PositionerControlWindow(piezoPositioner,\
																(2360,366),\
																'Sample Mount Piezo Positioner')
piezoPositioner.lateralCenterPosition=[0.0]


#==================================
# ***** setup galvo positioner *****
#==================================

galvoPositioner = Positioners.AnalogPositioner(Settings.Positioners.AnalogPositioner.LabA4.GalvoMirror)

gui.galvoPositionerControl = wxGlade.PositionerControlWindow(galvoPositioner,\
															 	(2360,621),\
															 	'Scan Mirror Positioner')

#======================================
# ***** setup piezo rotation controller *****
#======================================

rotator = Positioners.MotionController(0,\
										M.Settings.Positioners.MotionController.LabA4, \
										scopeWindow=None)
gui.rotWin = RotatorControlWindow(rotator,\
									(2360,875),\
									title = 'Rotator Control')
gui.rotWin.Show()

#==================================
# ***** setup laser unit *****
#==================================

laserUnit = LaserUnit.LaserUnit(Settings.Devices.Laser.LabA4)

gui.miserbLaserControl = MiserbLaserControl(laserUnit,(2770 ,212), "Laser Control")

#==================================
# SLM-hologram ----------
#==================================

gui.slmWindow = Direct2dWindow.Direct2dWindow('slmScreen',\
												(3360-4,0-23),\
												(Settings.Devices.SLM.PLUTO.labA4.screenSize))

Lambda = "488"
H = Holograms.MiserbHologram(\
        Settings.Devices.SLM.PLUTO.dimensions, \
        None,\
        list(Settings.Devices.SLM.PLUTO.labA4.angleRad), \
        Settings.Devices.SLM.PLUTO.maxLUT[Lambda], \
        Settings.Devices.SLM.PLUTO.correctionPolynom[Lambda])

#==================================
# generate new path for the day's data *****
#==================================

class Folders:
	def __init__(self):
		self.scripts 	= "G:/Alex/scripts"
		self.data 		= "G:/Alex/data"
		self.dataToday 	= "G:/Alex/data/"+T.strftime("%Y-%m-%d",T.gmtime())
F=Folders()

if not os.path.isdir(F.dataToday):
	os.mkdir(F.dataToday)
os.chdir(F.dataToday)

#==================================
# Holograms---------------
#==================================
L="488"

H.py={"488":1.76}
#15.11		1.76	4f und streucam
#15.11		1.742	adj Tobi
#20.07		0		neu Exp	
#12.07  	7.6		neu Exp
#27.06		7.05 
H.px={"488":6.26}
#21.11		6.26	adj Tobi
#15.11		5.8095	adj Tobi
#04.10		3.70 	adj	
#29.09 		4.73 	adj+Exp	
#20.07 		2.04	neu Exp	
#12.07		3.02	neu Exp	
#10.07		1.31
#05.07		1.49
#03.07		1.85 	adj
#27.06 		2.38
H.center={	"0":	(960,540),\
			"488":	(960,540)} # H.center[0]=H.axisPosition
H.stack = M.Utilities.load(\
	G.glob(F.data+"\holograms"+"\*standardStack*")[::-1][0][:-4])
gui.logWindow.log("\nH.stack loaded")

def showStack(typ,n):
	H.dataArray=H.stack[typ][n]
	H.show(gui.slmWindow,None)
H.showStack=showStack

#==================================
# measurement-modules --- 
#==================================

#mic		=	MiserbMicroscope(gui, piezoPositioner, cameraManager, galvoPositioner, laserUnit, cam)
#beam	=	AllignBeam(cam,H,cameraManager,gui)


#==================================
# **** start everything *****
#==================================

H.showStack("pos1",1)
gui.logWindow.log("\n holo pos1, 1 on SLM")

laserUnit.setColor("blue",4)
gui.miserbLaserControl.update("laserColor")
gui.logWindow.log("\nlaser on")

gui.mainLoop(False)
