# ***** setupMiSerBBasic.pyw *****

"""This file is a setup file for the Miserb setup."""

#==================================
# general definitions, -DO NOT REMOVE UNUSED, so they are available in PyShell ---
#==================================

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

import	MicroscopyPython.Geometry 			as Geom		#@UnusedImport
import	MicroscopyPython.Holograms 			as Holo 
import	MicroscopyPython.Microscopes.Miserb as Mise
import	Theory 								as Theo		#@UnusedImport 

# modules:
from Theory 					import 	*				#@UnusedWildImport 
from MicroscopyPython 			import 	NIDAQmx,\
										Positioners, \
										wxGlade
from MicroscopyPython.Displays 	import 	Direct2dWindow, \
										VTKWindows 
from MicroscopyPython.wxGlade 	import 	WxCore
from MicroscopyPython.Devices	import 	LaserUnit

# classes:
from MicroscopyPython.Cameras.AxioCam 						import AxioCam 
from MicroscopyPython.HardwareManagers.CameraManagers 		import CameraManager
from MicroscopyPython.FormBuilder.rotatorControlWindow 		import RotatorControlWindow
from MicroscopyPython.FormBuilder.MiserbLaserControl		import MiserbLaserControl
from MicroscopyPython.FormBuilder.MiserbScanMirrorWindow	import MiserbScanMirrorWindow

# functions:
daq = NIDAQmx.nidaqDLL() 

#==================================
#general GUI ---------------
#==================================

gui = M.application = WxCore.MicPyWxApplication( \
	shellPos = (1681, 629), shellSize = (640, 420))
	
gui.logWindow = WxCore.LogWindow()
	# explanation:
	# creates a log Window, that Logs all problems, missfunctions 
	# and can log user defined stuff like the cam magnification
gui.logWindow.SetDimensions(1680,0,500,130)

#==================================
# camera ---------
#==================================

gui.cameraWindow = VTKWindows.VTK2dWindow(pos = (145,0), \
	size =(1320,1000), title = 'Camera', statusBar = True) 
	# explanation: Window of the camera

cam = AxioCam(M.Settings.Cameras.AxioCamLabA4, 1e-3, (0,1000,0,1300), \
	(1,1), (False, True), True)
	# explanation:
	# AxioCam(sets the class in Sett containing the settings of \
	# the AxioCam, exposure time, region viewed, \
	# binning--> AxioCam only supperts (1,1)(horizontally,vertically)
	#, flipped? (horizontally,vertically), sequential mode?)

cam.open()

cam.magnification = cam.settings.magnification['40x']


gui.logWindow.log("Vergroesserung: " + str(cam.magnification[0]*1e06) + "x" \
		+ str(cam.magnification[1]*1e06) + "um/Pixel") 

cam.trigger = NIDAQmx.NIDAQmxImmediateSingleOutputTask(
	'Camera Trigger', 1, cam.settings.channels,N.array([[-10,10]]) ) 
	#explanations:
	#sets the trigger
	#(assigned Name for the task in here, index number of device,
	# outputchannel on NIDAQmx device, range of Voltage, 
	#returns upper and lower range of the output channel)

cameraManager = CameraManager(cam, gui.cameraWindow)
	#explanations:
	# links the cam in with the gui of cameraWindow and
	# sets the camera manager to 'wx' so the cam display is
	# processed fast and regularly, other possibility here is 'None'.
	# WxTimed Manager works as followed:
	# The CameraManager opens the cam and waits. Because 'wx' is set,
	# the WxTimedManager starts a 50 milliseconds lasting interval
	# during which the todo list of the CameraManager is processed   
	# after these 50 ms the list is processed again and so on...
	# the time can be adjusted by:
#cameraManager.displayManager.setTiming(60)	
	
##cameraManager._switchOnTodoItem('waitForAcquisition', False)
	# explanations:
	# don't wait for the cam's new image, just run trough 
	# the TodoItems

gui.cameraControlWindow = wxGlade.CameraControlWindow(cameraManager, \
	pos = (1680, 275))
gui.cameraControlWindow.cameraModeRadioBox.Disable()

gui.shellWindow.todoOnClose.extend([\
	lambda : cameraManager.setState('stop'), cam.close, gui.cameraWindow.Close])

#==================================
# piezo positioner ----------
#==================================

piezoPositioner = Positioners.AnalogPositioner( \
	M.Settings.Positioners.AnalogPositioner.LabA4.PJnanoSX400cap)
	#explanations:
	#positioners.AnalogPositioner = can change the position by analog output
	#and assigns the properties of PJnanpSX400cap as set in S 
	#to the attributes of the AnalogPositioner defined in Positioner
	
gui.piezoPositionerControl = wxGlade.PositionerControlWindow(piezoPositioner, \
	(1460-4,380-4), 'Sample Mount Piezo Positioner')

piezoPositioner.lateralCenterPosition=piezoPositioner.coordinateRanges[1]/2.0
	#explanations: otherwise it'd be 0

#==================================
# galvo positioner ----------
#==================================

galvoPositioner = Positioners.AnalogPositioner( \
	M.Settings.Positioners.AnalogPositioner.LabA4.GalvoMirror)
	#explanations:
	#positioners.AnalogPositioner = can change the position by analog output
	#and assigns the properties of GalvoMirror set in S 
	#to the attributes of the AnalogPositioner defined in Positioners
	
gui.galvoPositionerControl = wxGlade.PositionerControlWindow(galvoPositioner, \
	(1460-4,140-4), 'Scan Mirror Positioner')

gui.miserbScanMirrorWindow = MiserbScanMirrorWindow(galvoPositioner, (1680+40 ,125), \
	mirrorGui = gui.galvoPositionerControl, title = 'Mirror Control')
	#explanations:
	#This gui only controls the scan frequency and the start and 
	#end point, but isn't used

gui.shellWindow.todoOnClose.extend([gui.miserbScanMirrorWindow.Close])

#======================================
# piezo rotation controller ----------
#======================================

rotator = Positioners.MotionController(0, M.Settings.Positioners.\
			MotionController.LabA4, scopeWindow=None)
gui.rotWin = RotatorControlWindow(rotator,(1440-4,620-4),title = 'Rotator Control')
gui.rotWin.Show()
gui.shellWindow.todoOnClose.extend([gui.rotWin.Close])

#==================================
# laser unit ----------
#==================================

laserUnit = LaserUnit.LaserUnit(M.Settings.Devices.Laser.LabA4)

gui.laserControl = MiserbLaserControl(laserUnit,(1680 ,125), "Laser Control")
gui.shellWindow.todoOnClose.extend([gui.laserControl.Close])

#==================================
# SLM +  HoloClass --------------
#==================================

gui.slmWindow = Direct2dWindow.Direct2dWindow('slmScreen', (3360-4,0-23), \
				(M.Settings.Devices.SLM.PLUTO.labA4.screenSize))

#gui.slmWindow2 = Direct2dWindow.Direct2dWindow('slmScreen2', (1630,0), \
#				(Sett.Devices.SLM.PLUTO.labA4.screenSize))
#gui.slmWindow2.SetPosition(pt=(2250,-(Sett.Devices.SLM.PLUTO.labA4.screenSize[1]/4)-27))

L = "488"
H = Holo.MiserbHologram(\
		M.Settings.Devices.SLM.PLUTO.dimensions, \
		None,\
		list(M.Settings.Devices.SLM.PLUTO.labA4.angleRad),\
		M.Settings.Devices.SLM.PLUTO.maxLUT[L],
		M.Settings.Devices.SLM.PLUTO.correctionPolynom[L])

#==================================
# folders and scripts  ---------- 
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

execfile(G.glob(F.scripts+"/camera/*removeHotPixel.pys")[::-1][0])
cameraManager.removeHotPixels=HotPixels #@External
execfile(G.glob(F.scripts+"/*tools.pys")[0])

#==================================
# Holograms---------------
#==================================

H.py={"488":0}
#20.07		0		neu Exp	
#12.07  	7.6		neu Exp
#27.06		7.05 
H.px={"488":3.70}
#04.10		3.70 	adj	
#29.09 		4.73 	adj+Exp	
#20.07 		2.04	neu Exp	
#12.07		3.02	neu Exp	
#10.07		1.31
#05.07		1.49
#03.07		1.85 	adj
#27.06 		2.38
H.center={	"0":	(960,540),
			"488":	(1055,460)} # H.center[0]=H.axisPosition
H.stack = M.Utilities.load(\
	G.glob(F.data+"\holograms"+"\*standardStack*")[::-1][0][:-4])
gui.logWindow.log("\nH.stack loaded")

def showStack(typ,n):
	H.dataArray=H.stack[typ][n]
	H.show(gui.slmWindow,None)
H.showStack=showStack

#==================================
# all used measurement-modules in one artificial class --- 
#==================================
class Measurement:
	def __init__(self):
		pass
Meas=Measurement()

Meas.scan=Mise.ScannedMeasurement(gui, piezoPositioner, galvoPositioner,\
			cameraManager, laserUnit=laserUnit)

Meas.conf=Mise.ConfocalMeasurement(gui, piezoPositioner, galvoPositioner,\
			cameraManager, laserUnit=laserUnit)

#==================================
# initial Settings ---------- 
#==================================

cameraManager.start() 
T.sleep(1)
cameraManager.setExpTime(3*10**-2)
cameraManager.setContinuousAutoscale("on")
# #rhp=cameraManager.removeHotPixels(cameraManager, 2)
# #rhp=rhp.OnOff
#gui.logWindow.log("\n\nhot pixels removed")

H.showStack("pos1",1)
gui.logWindow.log("\n holo pos1, 1 on SLM")

laserUnit.setColor("blue", 8)
gui.laserControl.update("laserColor")
gui.logWindow.log("\nlaser on")

P.plot.func_doc = 'turned off - too much space needed...'
P.imshow.func_doc = 'turned off - too much space needed...'


#==================================
# run the whole thing ---------- 
#==================================

gui.mainLoop(False)

