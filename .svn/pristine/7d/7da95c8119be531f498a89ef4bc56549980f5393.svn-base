#***** setupBioMiserbDev.pyw *****
#setupfile for BioMiserb in development 
#for test and trial

"""
TODO: quelle fuer code angeben...
"""
from MicroscopyPython import GUIElements, \
	Display, wxGlade
from MicroscopyPython.HardwareManagers import CameraManagers
from MicroscopyPython.Cameras.QImagExiAqua import QImagExiAqua
from MicroscopyPython.Positioners import Mercury_C863_DCMotionController
from MicroscopyPython.DataIO import NIDAQmxOutputTask, NIDAQmxTriggerOutTask , nidaqDLL, resetDevice
from MicroscopyPython import Settings, Positioners
from MicroscopyPython.HardwareManagers.CallBackManagerII import CallBackManager
from MicroscopyPython.Utilities	import store
from MicroscopyPython.FormBuilder.rotatorControlWindow import RotatorControlWindow
from MicroscopyPython.FormBuilder.MiserbScanMirrorWindow import MiserbScanMirrorWindow
from MicroscopyPython.FormBuilder.MiserbMainGuiWindow import MiserbMainGuiWindow
from MicroscopyPython.Settings import Devices 
from MicroscopyPython.Devices import AOTFncCtrl, LaserUnit
from MicroscopyPython.FormBuilder.MiserbLaserControl	import MiserbLaserControl

from MicroscopyPython import Imaging

from MicroscopyPython.Cameras.SoliosMil import SoliosMil
from MicroscopyPython.Cameras.PF_DS1_80 import PF_DS1_80


import MicroscopyPython as M
import numpy as N
import time as T

#import thread 
import threading
import Queue

import os
import pylab as P

import sys





class MiMeasControl:
	def __init__(self, gui, daqDevice = 1, Qim=0, cams = [], camNames = [],\
				stage = 0, stageType = "digital",mirror = 0, mirrorType = "analog",\
				aotf = 0, rotator = 0, daq = 0, path = "d:\\temp"):
		"""
		@param gui: a MicPyWxApplication
		@param daqDevice: device number of the used DAQ - Card (digital acquisition)
		@param Qim: Instance of QImagExiAqua, used to initialize and deinitialize the QImaging driver
		@param cams: array of the camera-objects used, items can be 0
		@param camNames: the names of the cameras as strings, each item correspond to one item\
			in cams
		@param stage:	control-object of the stage used to move the probe, if zero no stage\
			will be used during measurement
		@param stageType:	digital or analog, is the stage controlled via rs232/usb... or an\
			analog output of the nidaq-card
		@param mirror: control-object used to move the mirror, which position the laser beam\
			in the probe-chamber. 
		@param mirrorType: digital or analog, is the mirror controlled via rs232/usb... or an\
			analog output of the nidaq-card
		@param aotf:	aotf-object used to set the power and color of the laser
		@param rotator:	rotator-object, used to rotate the probe in the probe-chamber
		@param daq:	dll of the nidaqCard, used to control the analog and digital input and\
			output channels
		"""
		
		"""global defined sampleRate to the 25k"""
		self.sampleRate 		= 25000
		"""infoLock for locking info setting while info reading"""
		#self.infoLock 			= thread.allocate_lock()
		self.infoLock 			= threading.Lock()
		"""infoArray, which is filled via setInfo by the HardwareControllers"""
		self.info = []
		"""controlobject which is used during the measurement to store the images"""
		self.storeCtrl = self._storageCtrl(path, "test 2010-28-07", \
				format='TIFF', getInfoFunc = self.getInfo)
		
		self.path = path
		self.Qim = Qim
		self._cams		 = cams
		self._cm		   = []
		self._camNames = camNames
		self._stage				= stage
		self._stageType 		= stageType
		self._mirror			= mirror
		self._mirrorType		= mirrorType
		self._aotf				= aotf
		
		self.averageLeadTime = 0
		self.confocalLeadTime = 0
		
		
		if self._aotf:
			self._aotfType		= aotf.settings.controlType	
		else:	
			self._aotfType	= 0
		
		self._rotator			= rotator
		self._gui				= gui
		self._daq				= daq
		self._daqDevice 		= daqDevice
		
		#Parameters defining the Control Window of the MiMeasControl Class and the Update GUI status
		self.controlWindow = None
		self.updateGUI  =False
		
		self.MaxWriteRate = 25 # max write speed to HD [MB/s]
		
		
		""" --- Parameters defining the measurement --- """
		self.mp = self.measParam()
		
		
		#Hardware Parameters - redefinition required according to num of cams / AOTF on / etc.
		self.mp.CameraOn = [False]*len(self._cams)		#boolean array determining if the camera will be included in the measurement or not
															#(this kind of assignment works only for non-mutable list items, as each list item is copied by reference!!)
		self.mp.TsExp = [0.1]*len(self._cams)				# Array of exposure times
		self.mp.maxExposureTime	= 0							# Max Exposure Time
		self.mp.camReadOutTimes	= [0]*len(self._cams)		# Readout times for both cams
		self.mp.camReadOutTimesMax = 0						# Max readout times
		self.mp.ImgWidths = [0]*len(self._cams)				# Width of the Images to be stored - Updated everytime estimateMeasurementTime is called (crap, but works...)
		self.mp.ImgHeights = [0]*len(self._cams)			# Height of the images to be stored -  - Updated everytime estimateMeasurementTime is called (crap, but works...)
		self.mp.numSamples = [0]*len(self._cams)			# if the exposure times are different, then different number of samples have to be put out
		self.mp.positions = []								# Stage Positions
		self.mp.positionSteps = 1							# Stage Pos steps
		self.mp.sampleOrientation = 'vertical'				# Valid values: 'vertical', 'horizontal'
		self.mp.mirrorPos_vert = [[0, 0],[1E-6, 1E-6]]		# Mirror positions: Start- and End-Values for vertical sample orientation 
		self.mp.mirrorPos_hor = [[0, 0],[1E-6, 1E-6]]		# Mirror positions: Start- and End-Values for horizontal sample orientation
		self.mp.BeamsPerImage = 1							# Confocal parameter: Bpi
		self.mp.ImgsPerPlane = 1							# Confocal parameter: Imgs Per Plane
		self.mp.mirrorSteps	= 1 							# Confocal Parameter: kept with compatibility with PSims version
		
		if self._aotf:
			self.mp.LaserOn = range(self._aotf.numberOfAxes)		#boolean array saying whether laser is on or off
			self.mp.LaserPowers	= range(self._aotf.numberOfAxes)	# AOTF powers
			self.mp.LaserColors	= range(self._aotf.numberOfAxes)	# AOTF lines
			for i in range(self._aotf.numberOfAxes):
				self.mp.LaserOn[i] = False
				self.mp.LaserColors[i] = self._aotf.settings.lineNames.keys()[i]
				self.mp.LaserPowers[i] = self._aotf.settings.minPower[i]
			self.mp.LaserColors.sort() #Grosser Pfusch!! s. auch MiserbMainGuiWindow
		else:
			self.mp.LaserOn = []
			self.mp.LaserPowers	= []
			self.mp.LaserColors	= []
	
		#Software Parameters
		self.mp.path = self.path
		
		# PostProcessing Stuff
		self.mp.ImgsPerPlaneCal = 20
		self.mp.dxPP = [0]*len(self._cams) # slope for on-the-fly PP
		self.mp.x0PP = [0]*len(self._cams) # o for on-the-fly PP
		self.mp.confWidth = [0]*len(self._cams)
		self.mp.mask = [0]*len(self._cams) #array containing the confocal mask to be applied to each beam pos
		self.mp.corrFactor = [1]*len(self._cams)
		
		# Controllers for measurement
		self.mCtrls = self._MeasCtrls()
		# Function-lists defining measurement sequence 
		self.mFcts = self._MeasFcts()
		
		#List of functions that will be executed when measurement gets aborted
		self.mp.functionsToStopMeasurement = []
		
		
		


	def setTimer_Repetitions(self,value):
		self.mp.timer_numberOfReruns = value
		#M.application.log("Set Timer Repetitions to " + str(value))
		
	def setTimer_TimeBtwRepetitions(self,value):
		self.mp.timer_secondsBetweenReruns = value
		#M.application.log("Set Timer TimeBtwRepetitions to " + str(value))
	
	def setTimer_Active(self, value):
		self.mp.timerActive = value
		self.updateControlWindow('TimerState')
		#M.application.log("Set Timer Active State to " + str(value))
	
	def setAbortMeasurement(self,value):
		self.mp.abortMeasurement = value

	def setCameraOn(self, index, value):
		self.mp.CameraOn[index]	= value
		self.getMaxExpTime()
		self.getMaxReadOutTime()
		self.estimateDurationOfMeasurement()
		self.updateControlWindow('IncludeCamsInMeas')

	def setExposureTimes(self, index, value):
		self.mp.TsExp[index] = value
		self.getMaxExpTime()
		self.mp.numSamples[index] = value*self.sampleRate
		self.estimateDurationOfMeasurement()
		self.updateControlWindow('ExposureTimes')
		
	def setStagePositions(self,val_list):
		self.mp.positions = val_list
		self.estimateDurationOfMeasurement()
		#M.application.log("Set Stage Positions to " + str(val_list))
		
	def setStageSteps(self, value):
		self.mp.positionSteps = value
		self.estimateDurationOfMeasurement()
		#M.application.log("Set Stage NoOfSteps to " + str(value))
		
	def setMirrorPositions_Vertical(self, val_list):
		self.mp.mirrorPos_vert = val_list
		#M.application.log("Set Mirror Pos Vertical to " + str(val_list))
		
	def setMirrorPositions_Horizontal(self, val_list):
		self.mp.mirrorPos_hor = val_list
		#M.application.log("Set Mirror Pos Horizontal to " + str(val_list))
		
	def setSampleOrientation(self, value):
		if value == 'vertical' or value == 'horizontal':
			self.mp.sampleOrientation = value
			self.updateControlWindow('SampleOrientation')
			#M.application.log("Set Sample Orientation to " + str(value))
		else:
			M.application.log("Invalid sample orientation selected")
	
	def setBeamsPerImage(self, value):
		self.mp.BeamsPerImage = value
		self.mp.mirrorSteps = self.mp.ImgsPerPlane * self.mp.BeamsPerImage
		#M.application.log("Set Beams Per Image to " + str(value))
		
	def setImgsPerPlane(self,value):
		self.mp.ImgsPerPlane = value
		self.mp.mirrorSteps = self.mp.ImgsPerPlane * self.mp.BeamsPerImage
		self.estimateDurationOfMeasurement()
		#M.application.log("Set Imgs Per Plane to " + str(value))
	
	def setLaserOn(self, index, value):
		self.mp.LaserOn[index]	= value
		self.estimateDurationOfMeasurement()
	
	def setLaserPowers(self, index, value):
		self.mp.LaserPowers[index]	= value
		
	def setLaserColors(self, index, value):
		self.mp.LaserColors[index]	= value
		
	def setModeConfocal(self,value):
		self.mp.confocal = value
		self.mp.average = not value
		self.estimateDurationOfMeasurement()
		self.updateControlWindow('MeasMode')
		#M.application.log("Set Mode Confocal to " + str(value))
		
	def setModeAverage(self,value):
		self.mp.average	= value
		self.mp.confocal = not value
		self.estimateDurationOfMeasurement()
		self.updateControlWindow('MeasMode')
		#M.application.log("Set Mode Average to " + str(value))
		
	def setMeasurementActive(self, value):
		self.mp.measurementActive = value
		self.updateControlWindow('MeasurementActive')
			
	def setApproxDurationOfMeasurement(self, val):
		self.mp.DurationOfMeasurement = val
		self.updateControlWindow('DurationOfOneMeasurement')
		
	
	def estimateDurationOfMeasurement(self):
		
		#t_Single_NIDAQ_Out = 0.025 #estimated
		t_aotfCtrl_cb_change_State = 0.41 #measured
		t_stage_axis = 0.065 #measured
		t_measEndOffset = 2.65 #measured
		
		
		if self.mp.confocal:
			ImgsPerPlane = self.mp.ImgsPerPlane
		elif self.mp.average:
			ImgsPerPlane = 1
		
		
		
		# DataWriteTime
		DataSave = 0
		self.getImgDimensions()
		for i in range(len(mi.mp.CameraOn)):
			DataSave = DataSave + ( self.mp.ImgWidths[i]*self.mp.ImgHeights[i])* 2.0 / 1024**2
		
		t_write_wait = DataSave / self.MaxWriteRate
		
		
		
		#Time for Image Acquisition
		"""
		if self.mp.maxExposureTime > self.mp.camReadOutTimesMax:
			t_imag = self.mp.positionSteps*ImgsPerPlane*self.mp.maxExposureTime + self.mp.camReadOutTimesMax
		else:
			t_imag = self.mp.positionSteps*ImgsPerPlane*self.mp.camReadOutTimesMax + self.mp.maxExposureTime
		"""
		t_anaOutMax = self.mp.maxExposureTime + 0.02	#Max time for analog Output
		t_comp = 0
		if t_write_wait > t_anaOutMax:
			t_comp = t_write_wait
		else:
			t_comp = t_anaOutMax

		if t_comp > self.mp.camReadOutTimesMax:
			t_imag = self.mp.positionSteps*ImgsPerPlane*t_comp + self.mp.camReadOutTimesMax
		else:
			t_imag = self.mp.positionSteps*ImgsPerPlane*self.mp.camReadOutTimesMax + t_comp
		
		print "t_imag = ", t_imag
		
		#Time for NIDAQ-Output
		#t_NIDAQ = self.mp.positionSteps*ImgsPerPlane*t_Single_NIDAQ_Out
		
		#Time for setting AOTF settings:
		t_AOTF = self.mp.LaserOn.count(True) *  t_aotfCtrl_cb_change_State
		print "t_AOTF = ", t_AOTF
		
		#Time for Stage Movements during stack acquisition
		dx = (N.asarray(self.mp.positions[1]) - N.asarray(self.mp.positions[0]))/self.mp.positionSteps
		N_axis = len(dx) - dx.tolist().count(0) # No of axes that will be moved
		t_stage = (self.mp.positionSteps - 1)*( max(abs(dx*1E3/self._stage._velocity)) + N_axis*t_stage_axis) 
		
		print "t_stage = ", t_stage
		
		#Time for _cb_init_pos() - Phase -> Dominated by stageMovement
		dx = N.asarray(self._stage.position) - N.asarray(self.mp.positions[0])
		N_axis = len(dx) - dx.tolist().count(0) # No of axes that will be moved
		t_init_pos = max(abs(dx*1E3/self._stage._velocity)) + N_axis*t_stage_axis
		
		print "t_init_pos = ", t_init_pos 
		
		#Time for finishing the measurement
		t_measEnd = t_measEndOffset + self.mp.camReadOutTimesMax
		
		print "t_measEnd = ", t_measEnd
		
		self.setApproxDurationOfMeasurement(t_imag + t_AOTF + t_stage + t_init_pos + t_measEnd)
		
		
		
	def getImgDimensions(self):
		for i in range(len(self.mp.CameraOn)):
			if self.mp.CameraOn[i]:
				self.mp.ImgWidths[i] = self._cams[i].width
				self.mp.ImgHeights[i] = self._cams[i].height
			else:
				self.mp.ImgWidths[i] = 0
				self.mp.ImgHeights[i] = 0
		
	def getMaxExpTime(self):
		IncExpTime = [] 
		for i in range(len(self.mp.CameraOn)):
			if self.mp.CameraOn[i]:
				IncExpTime.append(self.mp.TsExp[i])
		
		if IncExpTime:
			self.mp.maxExposureTime = max(IncExpTime)
		else:
			self.mp.maxExposureTime = 0
			
	
	def getMaxReadOutTime(self):
		IncROTime = [] 
		for i in range(len(self.mp.CameraOn)):
			if self.mp.CameraOn[i]:
				IncROTime.append(self.mp.camReadOutTimes[i])
		
		if IncROTime:
			self.mp.camReadOutTimesMax = max(IncROTime)
		else:
			self.mp.camReadOutTimesMax = 0
		
	
		
	def getCamsAndCamNamesAndCamMgrs(self):
		"""the used camera-objects and it's names and
			camera-managers are returned for debugging purposes"""
		return self._cams, self._camNames, self._cm
	
	def initCamManagers(self):
		"""initializes for all valid cameras in self._cams one 
			CameraManager"""
		for i in range(len(self._cams)):
			if self._cams[i]:
				if not self._cm[i]:
					cam = self._cams[i]
					logWindow = GUIElements.LogWindow(pos = (0,200))
					#cameraWindow = Display.VTK2dWindow(pos = (0,0), \
					#	size = (100, 100), name = 'Camera', statusBar = True)
					cameraWindow = Display.VTK2dWindow(pos = (0,0), \
						size = (100, 100), name = 'Camera ' + self._camNames[i], statusBar = True)
					self._windows.camLogWindows[i] = logWindow
					self._windows.cameraWindows[i] = cameraWindow
					
					self._gui.shellWindow.todoOnClose.append(cameraWindow.Close)
					self._gui.shellWindow.todoOnClose.append(logWindow.Close)
					
					cam.open()
					
					cameraManager = CameraManagers.CameraManager(cam, cameraWindow)
					
					
					cameraControlWindow = wxGlade.CameraControlWindow(cameraManager, \
						pos = (1715,170), title = 'Camera Control ' + self._camNames[i])
					cameraControlWindow.cameraModeRadioBox.Disable()
					cameraControlWindow.upperRangeSlider.SetRange(0,16384)
					cameraControlWindow.lowerRangeSlider.SetRange(0,16384)
					cameraControlWindow.upperRangeTextCtrl.SetValue(str(16384))
					cameraWindow.setColorScale(0,16384)
					
					gui.shellWindow.todoOnClose.extend([\
						lambda : cameraManager.setState('stop'),
						cam.close,
						cameraWindow.Close,
						logWindow.Close])
					
					
					self._cm[i] = cameraManager
					
	"""following functions are executed by the MiserbMainGui, 
		when the CamaeraManager is opened and closed"""
	def initCamManager(self,camNumber):
		"""initializes the CameraManager for the camera in self._cams with
		the given camNumber. It doesn't start the CameraManager"""
		i = camNumber
		if i < len(self._cams):
			if self._cams[i]:
				if not self._cm[i]:
					cam = self._cams[i]
					logWindow = GUIElements.LogWindow(pos = (0,200))
					#cameraWindow = Display.VTK2dWindow(pos = (0,0), \
					#	size = (100, 100), name = 'Camera', statusBar = True)
					cameraWindow = Display.VTK2dWindow(pos = (0,0), \
						size = (100, 100), name = 'Camera ' + self._camNames[i], statusBar = True)
					self._windows.camLogWindows[i] = logWindow
					self._windows.cameraWindows[i] = cameraWindow
					
					#self._gui.shellWindow.todoOnClose.append(cameraWindow.Close)
					#self._gui.shellWindow.todoOnClose.append(logWindow.Close)
					
					
					#cam.open()
					
					cameraManager = CameraManagers.CameraManager(cam, cameraWindow)
					
					
					cameraControlWindow = wxGlade.CameraControlWindow(cameraManager, \
						pos = (1715,170), title = 'Camera Control ' + self._camNames[i])
					cameraControlWindow.cameraModeRadioBox.Disable()
					cameraControlWindow.upperRangeSlider.SetRange(0,16384)
					cameraControlWindow.lowerRangeSlider.SetRange(0,16384)
					cameraControlWindow.upperRangeTextCtrl.SetValue(str(16384))
					cameraWindow.setColorScale(0,16384)
					self._cm[i] = cameraManager
					
	"""functions, once used to start and stop the cameraManager"""
	def startCamManager(self,camNumber):
		"""starts cameraManger in self._cm with the number "camNumber" """
		if camNumber < len(self._cams):
			cm = self._cm[camNumber]
			if cm:
				cm.start()
				
	def startCamManagers(self):
		"""starts all CameraManagers in self._cm"""
		for cm in self._cm:
			if cm:
				if cm.state != 'on':
					cm.start()
					
	def closeCamManager(self,camNumber):
		"""closes cameraManger in self._cm with the number "camNumber" """
		if camNumber < len(self._cm):
			if self._cm[camNumber]:
				self._cm[camNumber].setState('off')#instead of off
				self._cm[camNumber].controlWindow.Close()
				
		
		if camNumber < len(self._windows.camLogWindows):
			if self._windows.camLogWindows[camNumber]:
				self._windows.camLogWindows[camNumber].Close()
				
		if camNumber < len(self._windows.cameraWindows):
			if self._windows.cameraWindows[camNumber]:
				self._windows.cameraWindows[camNumber].Close()
				
	def deInitCamManager(self,camNumber):
		"""deinitializes cameraManger in self._cm with the number "camNumber" """
		if camNumber < len(self._cm):
			if self._cm[camNumber]:
				self._cm[camNumber].setState('stop')
				self._cm[camNumber] = 0

	######new functions for BioMiserb:
	
	
	def open(self):
		"""opens the Hardware and includes them in the BioMiserbStructure"""
		
		"""open the cameras and reserve entries for their CameraManagers, 
			CameraControl - and CameraWindows"""
		
		if not self.Qim.DriverInitialized:
			self.Qim.initDriver()
				
		for i in range(len(self._cams)):
			if self._cams[i]:
				self._cams[i].open()
				self._cams[i].setTrigger\
					(waitForTrigger=False, polarity=False, hardwareTrigger = False)
				self._cams[i].estimateReadOutTime()
				self.mp.camReadOutTimes[i] = self._cams[i].getReadoutTime()
			self._cm.append(0)
			self._windows.camLogWindows.append(0)
			self._windows.cameraWindows.append(0)
			
		self.mp.camReadOutTimesMax = max(self.mp.camReadOutTimes)
		
		
		"""open the stage for moving the probe, try to initialize the motors
			which moves the stage to it's limit for orientation. This is
			only possible and necessary with the mercury:C863-stage"""
		if self._stage:
			self._stage.open()
			
			"""create with lambda a openFunction for the stageGui.
			It is a PositionerGui. 
			Append it to a ControlWindow list with openFunctions
			which are executed in the openMicPyGui-function..."""
			self._windows.controlWindowsInit.append(lambda : wxGlade.PositionerControlWindow\
				(self._stage, (2125,160), 'Stage Control'))
			"""the ControlWindow will be inserted to the ControlWindows list
				during opening in the openMicPyGui-function. It's index number 
				must be the same as it's corresponding InitFunction in
				self._windows.controlWindowsInit """
			self._windows.controlWindows.append(0)
			""" because the settings in this gui are needed for other
			guis, it's list-index-number is stored"""
			stageGui_indx = len(self._windows.controlWindows)-1
			
			#initialize StartValues for Measurement
			self.mp.positions = [(self._stage.getData()/1E3).tolist(), (self._stage.getData()/1E3).tolist()]
			
			
			
		"""open the mirror for positioning the laser in the probe-chamber"""
		if self._mirror:
			self._mirror.open()
			"""doing the same with the mirror as with the stage"""
			self._windows.controlWindowsInit.append(lambda : wxGlade.PositionerControlWindow\
				(self._mirror, (2365,160), 'Mirror Control Manual'))
			self._windows.controlWindows.append(0)
			mirrorGui_indx = len(self._windows.controlWindows)-1
			"""appends the init-functions for the MiserbScanMirrorWindow, 
				used to start and stop the scanning of the beam over the
				field of view of the camera"""
			self._windows.controlWindowsInit.append(lambda : MiserbScanMirrorWindow\
							(self._mirror, (2065,5),\
							mirrorGui = self._windows.controlWindows[mirrorGui_indx],\
							title = 'Mirror Control Scan'))
			self._windows.controlWindows.append(0)
			
			
			
		"""open the rotator for rotating the probe in the probe-chamber"""
		if self._rotator:
			"""doing the same with the mirror as with the stage and mirror"""
			self._rotator.open()
			self._windows.controlWindowsInit.append(lambda : RotatorControlWindow\
							(self._rotator,(2600,220),title = 'Rotator Control'))
			self._windows.controlWindows.append(0)
		
		"""open the aotf for controlling the laser power and color"""
		"""create the initFunction for the MiserbMainGui. 
			Look which devices are present. Tell the MiserbMainGuiWindow
			the guiParts present, as it is used to open and close the 
			gui windows."""
		if self._aotf:
			"""doing the same with the mirror as with the stage and mirror"""
			self._aotf.open()
			self._windows.controlWindowsInit.append(lambda :  MiserbLaserControl\
							(self._aotf,(2550,40)))
			self._windows.controlWindows.append(0)
			aotfW_indx = len(self._windows.controlWindows)-1
			
		#miserbMainGui:
			if self._stage and self._stage.opened:
					self._windows.mainWindowInit.append(lambda : MiserbMainGuiWindow(\
									self,(2845,5),mirrorGui = self._windows.controlWindows[mirrorGui_indx],\
									mirror = self._mirror, stageGui = self._windows.controlWindows[stageGui_indx],\
									stage = self._stage, laserControl = self._windows.controlWindows[aotfW_indx])\
									)
									
			else:
				self._windows.mainWindowInit.append(lambda : MiserbMainGuiWindow(\
								self,(2845,5),mirrorGui = self._windows.controlWindows[mirrorGui_indx],\
								mirror = self._mirror, stageGui = 0,\
								stage = self._stage, laserControl = self._windows.controlWindows[aotfW_indx])\
								)
								
			self._windows.mainWindow = 0
			
		else: 
			"""no AOTF"""
			if self._stage and self._stage.opened:
					self._windows.mainWindowInit.append(lambda : MiserbMainGuiWindow(\
									self,(2845,5),mirrorGui = self._windows.controlWindows[mirrorGui_indx],\
									mirror = self._mirror, stageGui = self._windows.controlWindows[stageGui_indx],\
									stage = self._stage, laserControl = 0)\
									)
			else:
				self._windows.mainWindowInit.append(lambda : MiserbMainGuiWindow(\
								self,(2845,5),mirrorGui = self._windows.controlWindows[mirrorGui_indx],\
								mirror = self._mirror, stageGui = 0,\
								stage = self._stage, laserControl = 0)\
								)
			self._windows.mainWindow = 0
		"""analog output controller:
		doesn't matter at this point what sampleRate is defined"""
		numberOfSamples = 2
		self.analogOutCtrl = self._analogOutCtrl(self._daq,self.sampleRate,\
			numberOfSamples,listAnalogHardware = [], device = self._daqDevice,\
			channels = [0,1,2,3])
		
		""" Store queue removed
		#initialize the storeQueue
		#self.storeCtrl.OpenStoreQueue()
		"""
			
	def close(self):
		"""close all hardware, inclusing the cameras, stages, mirrors, 
			rotators and aotf. Also close all gui elements with
			self.closeMicPyGui and close all CameraManager. Also close
			the NidaqCard and try to reset it"""
		self.closeMicPyGui()
		for cam in self._cams:
			if cam:
				cam.close()
				
		self.Qim.ReleaseDriver()
		
		#self._cams 	= []
		if self._stage:
			self._stage.close()
			
		if self._mirror:
			self._mirror.close()
		
		if self._rotator:
			self._rotator.close()
			
		if self._aotf:
			self._aotf.close()

		""" Store queue removed
		#deinitialize the storeQueue
		#self.storeCtrl.CloseStoreQueue()
		"""
				
		self._windows.cameraWindows = []
		self._windows.controlWindows = []
		self._windows.controlWindowsInit = []
		self._windows.camLogWindows = []
		self._windows.mainWindowInit = []
		self._windows.mainWindow = 0
		self.controlWindow = None
		
		"""close and clear the outPutTask 
			(for the possibility of redefinition)"""
		self.analogOutCtrl.close()
		#resetDevice(self._daq,self._daqDevic	

	def openMicPyGui(self, cams = True):
		"""opening cameraManager, cameraWindow, controlWindows"""
		#self.initCamManagers()
		#self.startCamManagers()
		
		for i in range(len(self._windows.controlWindows)):
			if not self._windows.controlWindows[i]:
				self._windows.controlWindows[i] = \
					self._windows.controlWindowsInit[i]()
					
		if not self._windows.mainWindow:
			self._windows.mainWindow = self._windows.mainWindowInit[0]()
			
		if not self.controlWindow:
			self.controlWindow = self._windows.mainWindow
			self.updateGUI = True
		
		mi.showAndEnableGuiAfterMeasurement()
		
	def closeMicPyGui(self):
		"""closing cameraManager, cameraWindow, controlWindows
			=> close all gui-elements"""
		"""for i in range(len(self._cm)):
			if self._cm[i]:
				self._cm[i].setState('off')
				self._cm[i].controlWindow.Close()
		"""		#self._cm[i] = 0
		
		for i in range(len(self._cm)):
			if self._cm[i]:
				self.closeCamManager(i)
		for i in range(len(self._cm)):
			if self._cm[i]:
				self.deInitCamManager(i)
		
		#for i in range(len(self._windows.camLogWindows)):
		#	if self._windows.camLogWindows[i]:
		#		self._windows.camLogWindows[i].Close()
				
		#for i in range(len(self._windows.cameraWindows)):
		#	if self._windows.cameraWindows[i]:
		#		self._windows.cameraWindows[i].Close()
		
		for i in range(len(self._windows.controlWindows)):
			if self._windows.controlWindows[i]:
				self._windows.controlWindows[i].Close()
				self._windows.controlWindows[i] = 0
		
		self._windows.mainWindow.Close()
		self._windows.mainWindow = None
		
		self.controlWindow = None
		self.updateGUI = False
		
		
	def getInfo(self):
		"""collects from from self.info Information about the actual status, 
			and returns them as a list of several strings
			the information in self.info is stored by the devices
			during measurements, if they are told to do so.
			information can be the actual positioner-position or the
			actual laser-power...
			maybe an information sorting algorithm after priority
			can be added. This would be useful, because the output
			filename is called after that infoString"""
		self.infoLock.acquire()
		infoString = ""
		for i in range(len(self.info)):
			try:
				infoString += str(self.info[i][0]) + str(self.info[i][1])
			except:
				pass
		self.infoLock.release()
		return infoString
	
	def setInfo(self,name, value):
		"""set or change a information-value in self.info
			depending on if name already exists
			this function is executed by the setup-devices during
			measurement"""
		self.infoLock.acquire()
		nameInList = False
		for i in range(len(self.info)):
			if self.info[i][0] == name:
				nameInList = True
				self.info[i][1] = value
		if not nameInList:
			self.info.append([name,value])	 
		
		self.infoLock.release()
		return
	
	
	"""following classes:
	supplies the function for Measuring
	and sets the call-back and trigger signal functions"""
	
	def hideAndDisableGuiForMeasurement(self):
		"""stops all open CameraManager and disables them, 
			hides or disables the rest of all windows
			
			"""
			
		#### problem: what if the cameraManager is stuck somewhere
		for cm in self._cm:
			if cm:
				cm.setState('off')
				cm.controlWindow.Hide()
		
		for caw in self._windows.cameraWindows:
			if caw:
				caw.Hide()
		for cow in self._windows.controlWindows:
			if cow:
				cow.Disable()
				
		#disable certain controls in mainWindow
		self._windows.mainWindow.Disable()
		
		
	def _cb_hideAndDisableGuiForMeasurement\
		(self,group,groupItem,_threadFinished,_threadTerminated):
		"""wrapper function that executes the hideAndDisableGuiForMeasurement
			in a callbackManager Thread """
		self.hideAndDisableGuiForMeasurement()
		_threadFinished(group,groupItem)
			
	def showAndEnableGuiAfterMeasurement(self):
		"""restarts all open CameraManager and enables them, 
			show or enables the rest of all windows
			"""
		
		for func in self.mp.functionsToReStartCamMgrMode:
			if func:
				func()
		"""
		for cm in self._cm:
			if cm:
				cm.setState('on')
				cm.controlWindow.Show()
		
		for caw in self._windows.cameraWindows:
			if caw:
				caw.Show()
				if hasattr(caw, 'update'):
					caw.update()
		"""			
		for cow in self._windows.controlWindows:
			if cow:
				cow.Enable()
				if hasattr(cow, 'update'):
					cow.update()
					
		#disable certain controls in mainWindow
		self._windows.mainWindow.Enable()
		self.updateControlWindow()
				
	def _cb_showAndEnableGuiAfterMeasurement\
		(self,group,groupItem,_threadFinished,_threadTerminated):
		"""wrapper function that executes the showAndEnableGuiAfterMeasurement
			in an callbackManager Thread """	
		self.showAndEnableGuiAfterMeasurement()
		_threadFinished(group,groupItem)
	
	
	def updateControlWindow(self, *args):
		"""Calls the update function of its GUI-controlWindow.
		
		@param *args: optional; specifies which part of the GUI to update
		@type *args: string -> list of strings"""
		if self.controlWindow and self.updateGUI and \
		  hasattr(self.controlWindow, 'update'):
			self.controlWindow.update(*args)
			
			
	def _cb_SynchronizeTriggerWithCam\
		(self,group,groupItem,_threadFinished,_threadTerminated):
		
		#cmCtrl0 = self.mCtrls.camCtrls[0]
		#cmCtrl1 = self.mCtrls.camCtrls[1]
		
		try:
			"""
			while True:
				
				self.mCtrls.camCtrls[i].counter counts the number of times a image is being queued in the saveQueue
				only allow the next trigger to be set if the but-last frame from both cameras are going to be saved
				like this we make sure that we don't miss a camera callback
				
				ready = True
				for i in range(len(self.mCtrls.camCtrls)):
					ready = ready and ((self.analogOutCtrl.AnaOutCounter - 2) <= self.mCtrls.camCtrls[i].counter)
					
				if not ready:
					T.sleep(0.005)
				else:
					break
				
			
			"""
			
			
			DataSave = 0
			for i in range(len(mi.mCtrls.camCtrls)):
				DataSave = DataSave + ( mi.mCtrls.camCtrls[i].cam.height*mi.mCtrls.camCtrls[i].cam.width )*2.0 / 1024**2
			
			t_write_wait = DataSave / self.MaxWriteRate
			
			print "Wait " + str(t_write_wait) + " s for files to be written. Data [MB]: " + str(DataSave)
			
			T.sleep(t_write_wait)
			
			_threadFinished(group,groupItem)
		except:
			print "Unexpected error: ", sys.exc_info()[0]
			_threadFinished(group,groupItem)
					

	
	
		
	class _camCtrl:
		"""internal class for controlling the cameras during measurement"""
		def __init__(self,cam,anzPics, storeFunc = 0, camName = "", maxPic = 0, mp=0, camIndex=0):
			"""
			@param cam: camera object
			@param anzPics: maximum number of pictures taken with 
				_camCtrl._camReadOutDoneFuncCB set as CallBackFunction
			@param storeFunc: storeFunction used to store the pictures
				in the preset CallBackFunction after ReadOut
			@param camName: Name of the Camera, committed to the preset
				storeFunction
			@param maxPic: the expected number of pictures to take with this camera,
				this value is used to calculate the number of digits of the
				picture counter	
			@param mp: Copy of mi.mp - Object containing all Measurement relevant parameters
			@param camIndex: Index used in mi._cams[], mi.mp, etc. of the camera controlled by#
				this _camCtrl instance 
			"""
			
			self.cam = cam
			self.counterMax = anzPics
			self._storeFunc = storeFunc
			"""calculate the maximum number of digits of the picture-counter"""
			self.maxPic = maxPic
			if self.maxPic != 0:
				self.maxDigits = len(str(int(self.maxPic)))	
			else:
				self.maxDigits = 5
			
			
			self.counter = 0
			self.frame = 0
			self.frames= []
			self.frameCtr = 0
			self.frameTimes = []
			
			self.group = 0
			self.groupItem = 0
			self._threadFinished = 0
			self._threadTerminated = 0
			self._bufferTime = 0
			self.camName = str(camName)
			self._expTimeNorm = 0
			self._aoiNorm = 0
			
			self.FrameQueuedTime = []
			self.CBReadOutDoneTime = []
			self.CBReadOutDoneDuration = []
			
			#Parameters for On-the-fly Confocal Processing
			self.SaveAllImages = mp.SaveAllImages
			self.OTF_Confocal = mp.OTF_Confocal
			self.mask = mp.mask[camIndex]
			self.dx= mp.dxPP[camIndex]
			self.x0= mp.x0PP[camIndex]
			self.confWidth = mp.confWidth[camIndex]
			self.corrFactor = mp.corrFactor[camIndex] 
			
			self.confImage = 0 #store confocal Image here
			self.ConfCounter = 0
			
		def defineInfoFunc(self,setInfoFunc):
			"""tell the camCtrl-Object the function, which it will
			use to tell the measurement-control its status and name
			which will be a part of the output filename"""
			self.setInfo = setInfoFunc
		
		def reset(self, anzPics):
			self.counterMax = anzPics
			self.frames = []
			self.frame = 0
			self.counter = 0
			self.frameCtr = 0
			self.frameTimes = []
			
			
		def _abort(self):
			"""function, tries to abort an ongoing acquisition"""
			
			try:
				""" not every camera supplies the abort-function"""
				self.cam.abort()
			except:
				pass
			
			self.cam.setExposureTime(self._expTimeNorm)
			#self.cam.setAOI(self._aoiNorm)
			#wait for all readouts to get stored!
			
			self.cam.setUserFunctionAfterReadout(0)
			#self.cam.setMode(sequentialMode=True)
			self.cam.setTrigger(\
				waitForTrigger=False, polarity=False, hardwareTrigger = False)
			
		def getAbortFunc(self):
			"""returns a function pointer to the abort function. 
			"""
			return self._abort
	
			
		def _cb_init(self,group,groupItem,_threadFinished,_threadTerminated):
			"""initialition function of the camController! 
				stores the camera-exposure and region settings, 
				for the cb_function setExposureTimeShort...,
				which is used to shorten the reaction of 
				of the camera when no picture is acquired"""
			self.CBReadOutDoneTime = []
			self.CBReadOutDoneDuration = []
			self.FrameQueuedTime = []
			
			self.counter = 0
			self.ConfCounter = 0
				
			self._expTimeNorm 	= self.cam.expTime
			self._aoiNorm		= self.cam.region
			
			if self.OTF_Confocal:
				self.confImage = N.zeros([self.cam.height, self.cam.width])
			
			_threadFinished(group,groupItem)
				
		def _cb_camTriggerSoftware(self,group,groupItem,_threadFinished,_threadTerminated):
			"""applies a software Trigger which starts an acquisition. The 
				disadvantage of software Trigger is that there will be a 
				unpredictable delay between the trigger and the moment
				of acquisition of perhaps some milli-seconds 
			"""
			self.cam.triggerSoftware()
			self.group = group
			self.groupItem = groupItem
			self._threadFinished = _threadFinished
			self._threadTerminated = _threadTerminated
			
		"""
		def _cb_camAcqFunc(self,group,groupItem,_threadFinished,_threadTerminated):
			
			self.cam.queueFrame()
			self.group = group
			self.groupItem = groupItem
			self._threadFinished = _threadFinished
			self._threadTerminated = _threadTerminated
		"""
		
		def _cb_camAcqSingleFunc(self,group,groupItem,_threadFinished,_threadTerminated):
			"""measurement function which asks for an acquisition of a frame. 
				On the next Trigger (software, hardware or camera-internal) 
				an image-acquisition will take place"""
			
			
			self.cam.acquireFrame()
			
			self.FrameQueuedTime.append(T.clock())
			
			#M.application.log("cam.queueCounter: " + str(self.cam.queueCounter))
			
			"""
			self.group = group
			self.groupItem = groupItem
			"""
			_threadFinished(group,groupItem)
		
		def _cb_camSetTriggerSoftware(self,group,groupItem,_threadFinished,_threadTerminated):
			"""deactivate Hardware Trigger, so that the cam doesn't react on a Hardware-Trigger
				anymore"""
			
			self.cam.setTriggerSoftware()
			
			_threadFinished(group,groupItem)
			
		def _cb_camSetTriggerHardware(self,group,groupItem,_threadFinished,_threadTerminated):
			"""activate Hardware Trigger, so that the cam does react on a Hardware-Trigger
				from now on"""
			self.cam.setStreaming(False)
			self.cam.setStreaming(True)
			
			self.cam.setTriggerHardware()
			
			_threadFinished(group,groupItem)
			
		def _cb_camSetExposureShort(self,group,groupItem,_threadFinished,_threadTerminated):			
			self.cam.setExposureTime(0.0001)
			#self.cam.setAOINoValueSafe([0,10,0,10])
			_threadFinished(group,groupItem)
			
		def _cb_camSetExposureNorm(self,group,groupItem,_threadFinished,_threadTerminated):
			
			
			
			self.cam.setExposureTime(self._expTimeNorm)
			#self.cam.setAOI(self._aoiNorm)
			
			_threadFinished(group,groupItem)
		
		def storeFunc(self, frame,camInfo = "",subfolder = "", counter = 0):		
			self._storeFunc(frame,camInfo = camInfo,subfolder = subfolder, counter = counter)
			
		
		
		def _camReadOutDoneCBFunc_StorePP(self):
			
			self.frames.append(self.cam.getData())
		
		
		def _camReadOutDoneFuncCB(self):
			"""function that can be set as a callback-function after readout, 
				which uses the storeFunction to store the image.
				At the moment this function can only  be set as a 
				callbackfunction with the QImagExiAqua-Camera"""
			
			T1= T.clock()
			
			frame = self.cam.getData()	#Gibt Kopie des aktuellen Frames heraus
			
			
			
			if self.SaveAllImages:
				
				if self.storeFunc:
					print self.camName +  " Save with counter " + str(self.counter)
					
					#Start a separate thread for each store operation
					threading.Thread(\
								target=self.storeFunc,\
								args=(frame,self.camName + "-" +\
								format(self.counter,"0" + str(self.maxDigits) +  "d") + "-",\
								self.camName, self.counter)).start()
				else:
					print "Try to save image but no storeFunc defined."


			if self.OTF_Confocal:
				confSlice = frame * N.array([self.mask[0,self.ConfCounter]]).transpose()
				self.confImage += confSlice
				
				self.ConfCounter += 1
				
				if self.ConfCounter >= self.mask.shape[1]:
					if self.corrFactor != 0:
						self.confImage /= self.corrFactor
					
					print self.camName +  " Save Confocal Image!"
					#Start a separate thread for each store operation
					camInfo = self.camName + "-" + format(self.counter,"0" + str(self.maxDigits) +  "d") + "-"
					subfolder = self.camName+ "\\" + "w" + str(round(self.confWidth,3)) + "-x0" + str(self.x0.round(3)) + "dx" + str(self.dx.round(3))
					
					threading.Thread(\
								target=self.storeFunc,\
								args=(self.confImage, camInfo, subfolder, self.counter)).start()
					
					self.ConfCounter = 0
				
				
			self.counter += 1
				
			dt = T.clock() - T1
			
			self.CBReadOutDoneTime.append(T1+dt)
			self.CBReadOutDoneDuration.append(dt)
			
			#M.application.log("Start _camReadOutDoneFuncCB: " + str(T1) + "Duration [ms]: " + str(dt*1E3))
			
			
###########################################################################################################################################################	
	
	class _deviceCtrl_analog:
		"""
			general device Ctrl Unit, controls analog mirrors or stages
		"""
		#def __init__(self,device,StateA=[0.0],StateE=[0.0],anzSteps=0, deltaStep = 0, scanning=False,\
		#			 deviceName = "device", mode = "scanning", leadTime = 0):
		def __init__(self,device,StateA=[0.0],StateE=[0.0],TotalSteps=0, \
					BeamsPerImage=0, ImgsPerPlane=0, \
					 deviceName = "device", mode = "scanning", leadTime = 0):
			""""@param StateA: list of start-Values for output Voltage or Position (/m)
			    @param StateE: list of end-Values for output Voltage or Position (/m)
			    @param TotalSteps: total number of steps the positioner has to move 
				@param BeamsPerImage: Confocal, number of Beams per Image
				@param ImgsPerPlane: Confocal, number of Images per Plane
				@param deviceName: name appears in the outputFile				
				@param mode: operating mode, could be: 
				{scanning, confocal, trigger} in trigger mode, the trigger-high
				time scales with the length of the exposureTime"""
			
			self.settings    = device.settings
			"""numberOfSamples is going to be set during measurement 
				"""
			self.leadTime	= leadTime
			self.device		= device
			self._numberOfSamples = 4
			self.numAxis     = len(device.settings.channels)
			#beginning State
			self.StateA	     = N.array(StateA[0:self.numAxis:],dtype = N.float) 
			#self.StateA 	 = N.asarray(self.settings.coordinateToChannelMapping * \
			#		(self.settings.coordinateOffset + self.StateA)[:,N.newaxis])[:, 0]
			
			#end State
			self.StateE      = N.array(StateE[0:self.numAxis:],dtype = N.float)
			#self.StateE 	 = N.asarray(self.settings.coordinateToChannelMapping * \
			#		(self.settings.coordinateOffset + self.StateE)[:,N.newaxis])[:, 0]
			
			
			"""actual State"""
			self.State       = 0
			"""number of steps done"""
			self.stepNumb    = 0	# may change if stepNumb > anzSteps
			self.StepsDuringOneMeasPeriod = 0 # only Changes in _cb_init() or _cb_initPos() 
			"""mode of data Output"""
			#self.scanning    = scanning
			"""number of steps to do, defines the discretization between
				StateA and StateE"""
			self.anzSteps    = TotalSteps
			
			self.BeamsPerImage = BeamsPerImage
			self.ImgsPerPlane = ImgsPerPlane
			
			"""function which to tell the analog-output-task-Controller
				the data to output for this channel""" 
			#self._setData = 0
			"""function to ask the analog-output-task-Controller for the current
				number of samples, which controlls the duration of the task"""
			self._getNumberOfSamples = 0
			
			
			self.setInfo = 0
			self.infoName = " " + deviceName
			self.mode = mode
			
			"""calculate the  stepwidth for each axis of the positioner from the number of steps"""
			if self.mode == 'confocal':
				if not self.anzSteps == self.BeamsPerImage*self.ImgsPerPlane:
					self.anzSteps = self.BeamsPerImage*self.ImgsPerPlane
				
				if self.anzSteps > 1:
					self.ConfStepwidth = (N.asarray(self.StateE) - N.asarray(self.StateA))/float(self.anzSteps)
					self.BeamGap = (N.asarray(self.StateE) - N.asarray(self.StateA))/float(self.BeamsPerImage)
					
					nums = self.StateA.tolist()
					nums.extend(self.StateE.tolist())
					
					self._setFormatOutputStateNumber(nums = nums, deltasNum = self.ConfStepwidth.tolist())
					
				else:
					"""no steps no change..."""
					self.ConfStepwidth = 0
					
				"""set the inforValue for the scanning mode, 
				the infoValue for the confocal mode is set during measurement, 
				when changing the state of the device.
				The trigger-mode doesn't need a infoValue"""
			elif self.mode == "scanning":
				self.infoValue = "_Scan-Va_"
				for i in range(len(self.StateA)-1):
					self.infoValue += str(self.StateA[i]) + ","
				self.infoValue += str(self.StateA[len(self.StateA)-1])
				self.infoValue += "-Ve_"
				for i in range(len(self.StateE)-1):
					self.infoValue += str(self.StateE[i]) + ","
				self.infoValue += str(self.StateE[len(self.StateE)-1])

			else:
				self.infoValue = ""

			self.setStartSettings()

		def setStartSettings(self):
			"""sets and resets every settings to its start-values. 
				(e.g. sets the output data-arrays dataOut to the start-values, 
				resets the infoValue, sets the number of steps stepNumb to 0"""
			self.State		= self.StateA.copy()
			self.NewState	= self.State.copy()
			
			#coordintateToChannelMapping
			CTC = self.settings.coordinateToChannelMapping
			
			"""first compute the state to the units of the controller!
				e.g. in Volt, or m*E-3..."""
			StateAInCtrlValues = N.asarray(CTC * \
				((self.settings.coordinateOffset + self.State)[:,N.newaxis]))[:, 0]
			StateEInCtrlValues = N.asarray(CTC * \
				((self.settings.coordinateOffset + self.StateE)[:,N.newaxis]))[:, 0]
				
			"""
			print "StateE [V] = ", StateEInCtrlValues
			print "StateA  [V] = ", StateAInCtrlValues
			"""
			
			self.stepNumb = 0
			
			
			"""defines the scan-direction, 
			(from StateA to StateB or vice versa
			it changes from 1 to -1 !"""
			self.scanDir  = 1
			
			
			"""update the number of samples per image"""
			if self._getNumberOfSamples:
				self._numberOfSamples = self._getNumberOfSamples()
				
			#M.application.log("Samples per Image: " + str(self._numberOfSamples))
			
			
			""" calculate the different output-data-arrays for the different 
				modes"""
			if self.mode == "confocal":
				
				""" Important to reevaluate these values here, because when changing the orientation
					of the sample holder the scan region and confocal parameters might change!!"""
				if not self.anzSteps == self.BeamsPerImage*self.ImgsPerPlane:
					self.anzSteps = self.BeamsPerImage*self.ImgsPerPlane
				
				if self.anzSteps > 1:
					#Compute Stepwidth and BeamGap in um for Logging only
					self.ConfStepwidth = (N.asarray(self.StateE) - N.asarray(self.StateA))/float(self.anzSteps)
					self.BeamGap = (N.asarray(self.StateE) - N.asarray(self.StateA))/float(self.BeamsPerImage)					
					
					nums = self.StateA.tolist()
					nums.extend(self.StateE.tolist())
					
					self._setFormatOutputStateNumber(nums = nums, deltasNum = self.ConfStepwidth.tolist())
				
				#Compute the StepWidth and BeamGap in V directly out of the Start- and End-State in V
				self.CSWInCtrlValues = (N.asarray(StateEInCtrlValues) - N.asarray(StateAInCtrlValues))/float(self.anzSteps)
				self.BeamGapInCtrlValues = (N.asarray(StateEInCtrlValues) - N.asarray(StateAInCtrlValues))/float(self.BeamsPerImage)
				
				"""
				print "StepWidth [V] = ", self.CSWInCtrlValues
				print "BeamGap [V] = ", self.BeamGapInCtrlValues
				print "BeamGap [V] / StepWidth [V] = ", self.BeamGapInCtrlValues/self.CSWInCtrlValues
				"""
				
				#No of Samples per Beam Position
				#self._numberOfSamples-1, because the last sample goes to switching the mirror to the start position of the next image
				sBeamPos = N.round((self._numberOfSamples-1)/float(self.BeamsPerImage))
				
				#M.application.log("Samples per BeamPosition: " + str(sBeamPos))
				
				self.dataOut = StateAInCtrlValues[:,N.newaxis] + \
							self.BeamGapInCtrlValues[:,N.newaxis]*N.repeat(N.arange(self.BeamsPerImage),sBeamPos)
				
				
				#jump with the last sample to the mirror position of the first beam of the next image plane
				self.dataOut = N.append(self.dataOut, StateAInCtrlValues[:,N.newaxis] + self.CSWInCtrlValues[:,N.newaxis], axis=1) 
				
				#TODO: Eventually implement smoother transition to next beam within image, but test
				
				
				#P.plot(self.dataOut)
				#P.show()
				
				
				"""output state information for the filename"""
				self.infoValue = " Pos" + \
				self._formatOutputStateNumber(self.State[0])
				"""self.state can have several dimensions which correspond to 
					the number of axes of a positioner for example.
					The infoValue needs to have information about every dimension
					of the device"""
				for i in range(1,len(self.State)):
					self.infoValue += "," + \
					self._formatOutputStateNumber(self.State[i])
			
			elif self.mode == "scanning":
				self.dataOut = self._getScanOutputArray()
				
				self.anzSteps = 1
				"""set stateInfo for the filename, shows the scan mode, and the
					start and end position of the mirror"""
				self.infoValue = " scan" + self._formatOutputStateNumber(self.StateA[0])
				"""self.state can have several dimensions which correspond to 
					the number of axes of a positioner for example.
					The infoValue needs to have information about every dimension
					of the device"""
				"""following method creates text like: "1,2,3to3,4,5" """
				for i in range(1,len(self.State)):
					self.infoValue += "," + self._formatOutputStateNumber(self.StateA[i])
				
				self.infoValue += "to" + self._formatOutputStateNumber(self.StateE[0])
				for i in range(1,len(self.StateE)):
					self.infoValue += "," + self._formatOutputStateNumber(self.StateE[i])
				
				if self.setInfo:
					self.setInfo(self.infoName,self.infoValue)
			
				"""deviceCtrl will trigger a camera"""	
			elif self.mode == "trigger":
				self.anzSteps = 1
				self.dataOut = self._getTriggerOutputArray()
				
			else:
				self.dataOut = (N.zeros((self._numberOfSamples,self.numAxis),dtype = N.float)\
							*self.StateAInCtrlValues.transpose()).transpose()
			
		def _getTriggerOutputArray(self):
			"""internal function to calculate a dataOutArray for Triggering, 
				taking into account the number of samples
				(self._numberOfSamples). At the moment the first 8th of the 
				period the output is zero or one (0V or 5V) and the last 7/8th
				it is the contrary
				CHANGED to 1/4th (16.02.2011)
				The triggerType (rising edge/falling edge) is defined in 
				the camera-settings (camera := trigger-device)"""
			if self.settings.triggerType:
					lengthZero 	= int(self._numberOfSamples/4)
					lengthOne 	= int(self._numberOfSamples - lengthZero) 
					self.dataOut = N.concatenate((N.zeros(lengthZero,dtype = N.float64),\
												(N.ones(lengthOne,dtype = N.float64))))*\
												self.settings.triggerVoltage
			else:
				lengthOne 	= int(self._numberOfSamples/4)
				lengthZero 	= int(self._numberOfSamples - lengthOne) 
				self.dataOut = N.concatenate((N.ones(lengthOne,dtype = N.float64),\
											(N.zeros(lengthZero,dtype = N.float64))))*\
											self.settings.triggerVoltage
				return self.dataOut*[[1]]
				
		def _getScanOutputArray(self):
			"""internal function to calculate a dataOutArray for 
				the scanning/average mode,taking into account the number 
				of samples (self._numberOfSamples). """
			stateAInCtrlValues = N.asarray(self.settings.coordinateToChannelMapping * \
				((self.settings.coordinateOffset + self.StateA)[:,N.newaxis]))[:, 0]
				
			stateEInCtrlValues = N.asarray(self.settings.coordinateToChannelMapping * \
				((self.settings.coordinateOffset + self.StateE)[:,N.newaxis]))[:, 0]
			
			"""
			-1 at _numberOfSamples, because the last sample isn't part of the exposure time
			and we want to scan only during the exposure time (see confocal mode - last sample
			used to jump to next beam position)
			"""
			return ((N.array([N.arange((self._numberOfSamples),dtype = N.float)]).transpose()\
								 )/float(self._numberOfSamples)\
					*(stateEInCtrlValues - stateAInCtrlValues)+ stateAInCtrlValues).transpose()

		def defineSetInfoFunc(self,setInfoFunc):
			"""define a Function which gives Information about 
				actual status of this controller for storage-Information"""
			self.setInfo = setInfoFunc
			self.setInfo(self.infoName,self.infoValue)
		
		def _setData(self,channels, data):
			self.__setData(channels,data,leadTime = self.leadTime)
			
		def _defineSetDataFunc(self,setData):
			"""define a Function which takes the dataOut-array (the Voltages
				that should be output during the next analog-output period.
				This function is set by and part of the _analogOutCtrl-object"""
			self.__setData = setData
			self.setStartSettings()
			self._setData(self.settings.channels,self.dataOut.copy())
		
		
		def _defineGetNumberOfSamplesFunc(self,getNumberOfSamples):
			"""define a Function which returns the number of Samples.
				Every time a new dataOut-array has to be calculated our output,
				the numberOfSamples are checked for any changes with this
				function. This function is set by and part of the 
				_analogOutCtrl-object"""
			self._getNumberOfSamples = getNumberOfSamples
			self._numberOfSamples = self._getNumberOfSamples()
			self.setStartSettings()
			
			
		def _setFormatOutputStateNumber(self,nums = [], deltasNum = []):
			"""computes the best format for the output String!
				respects the beginning state and end-state as well
				as the mode and the size of the state-change
				deltasNum should be smaller than the numbers in nums!
				
				after the execution of this function the 
				self._formatOutputStateNumber - function is overwritten
				by a new one which takes the calculation of this function 
				into account to format an appropriate output-string"""
			numbers = N.array(nums)
			deltasNumbers = N.array(deltasNum)
			mindNumber = N.abs(deltasNumbers).min()
			nMax = numbers.max()
			nMin = numbers.min()
			
			div = 1
			unit = ""
			#smallest unit used : pico: e-12
			lenMaxMax = len(str(int(nMax*1e12)))
			lenMaxMin = len(str(int(nMin*1e12)))
			
			if (lenMaxMax > lenMaxMin):
				lenMax = lenMaxMax
			else:
				lenMax = lenMaxMin
			
			#get the length before the comma
			#biggest unit used k e3
			if lenMax > 15:
				div = 1e3
				unit = "km"
			elif lenMax > 12:
				div = 1
				unit = "m"
			elif lenMax > 9:
				div = 1e-3
				unit = "mm"
			elif lenMax > 6:
				div = 1e-6
				unit = "um"
			elif lenMax > 3:
				div = 1e-9
				unit = "nm"
			else:
				div = 1e-12
				unit = "pm"
			
			
			#compute length of leading zeros needed
			lenMax = len(str(int(nMax/div)))
			lenMin = len(str(int(nMin/div)))
			if (lenMax > lenMin):
				LeadingZeros = lenMax
			else:
				LeadingZeros = lenMin
			
			#length of smallest number with 3 digits after comma maximum!
			lenMindNumber = len(str(int(mindNumber/div*1e4)))
			if lenMindNumber>0 :
				formatFunc = lambda number : str(\
					format(number/div,"0" + str(LeadingZeros+4) + ".3f") + unit)
			else:
				lenMindNumber = len(str(int(mindNumber/div*1e6)))
				formatFunc = lambda number : str(\
					format(number/div,"0" + str(LeadingZeros+7) + ".6f") + unit)

			
			self._formatOutputStateNumber = formatFunc

		def _formatOutputStateNumber(self,number):
			"""outputs a number as a string without specific formattings. 
				this function is overwritten by self._setFormatOutputStateNumber
				with a new function which takes the 
				calculation of _setFormatOutputStateNumber into account to 
				format an appropriate output-string"""
			return str(number)
		
		def _cb_init(self,group,groupItem,_threadFinished,_threadTerminated):
			"""can be executed in the measurement procedure. Initializes/resets
				all settings of the device, so that a new period can get started
				"""
			self.StepsDuringOneMeasPeriod = 0
			if self._getNumberOfSamples:
					self.numberOfSamples = self._getNumberOfSamples()
			self.setStartSettings()
			self.oldState = self.State
			if self._setData:
				self._setData(self.settings.channels,self.dataOut.copy())
			_threadFinished(group,groupItem)
			
		def _cb_initPos(self,group,groupItem,_threadFinished,_threadTerminated):
			"""can be executed in the measurement procedure. Initializes/resets
				all settings of the device, so that a new period can get started.
				
				It also sets the Position of the device to its "startPosition" 
				(StateA) make sure, that no NidaqTask uses the same  channel
				during the execution of this function
				"""
			
			t_start_initPos = T.clock()
			
			self.device.moveAbs(self.StateA)
			
			self.StepsDuringOneMeasPeriod = 0
			if self._getNumberOfSamples:
					self.numberOfSamples = self._getNumberOfSamples()
			self.setStartSettings()
			self.oldState = self.State
			if self._setData:
				self._setData(self.settings.channels,self.dataOut.copy())			
			
			T.sleep(0.2) #give the mirror enough time to settle at its start position
			
			
			print "Time for Mirror.init_Pos [s]: " + str(T.clock() - t_start_initPos)
			
			_threadFinished(group,groupItem)
			#_threadTerminated(group,groupItem)
			
			
		def _cb_nextState(self,group,groupItem,_threadFinished,_threadTerminated):
			"""changes data, but actually doesn't change anything physically! 
				Change is output to the analogOutCtrl with the next _cb_setState
			
				this functions checks if all settings are done for one period, 
				like one set of movement are done. If yes, it terminates this
				period (tells the callBackManager to stop this thread-list) 
			"""
			
			"""only in confocal-mode the state is changed each step!"""
			if self.mode == "confocal":
				"""kept for compatibility with InfoStructures and ScanMode (see _cb_setState)"""
				self.NewState = self.StateA + self.ConfStepwidth*self.stepNumb
				self.stepNumb+=1 # -> The first acquistion has stepNumb=1!!
				if self.stepNumb>=self.ImgsPerPlane:
					#movement is finished, reset to start-settings and terminate the thread! 
					"""
					buffer = self.StateA
					self.StateA = self.StateE
					self.StateE = buffer
					"""
					
					self.stepNumb = 0
					#self.NewState = self.StateA
					#self.setStartSettings()
					
					#self.device.moveAbs(self.StateA)
					#T.sleep
					
					
					_threadTerminated(group,groupItem)
					return

			else:
				
				self.stepNumb+=1
				
				if self.stepNumb>=self.anzSteps:
					self.stepNumb = 0
					_threadTerminated(group,groupItem)
					return
				
			_threadFinished(group,groupItem)
			
		def setInfoState(self):
			if self.mode == "confocal":
				self.infoValue = " Pos" + \
					self._formatOutputStateNumber(self.State[0])
				for i in range(1,len(self.State)):
					self.infoValue += "," + \
					self._formatOutputStateNumber(self.State[i])
			#set information for the filename!\
			#normally wouldn't be necessary, if nothing changed	
			if self.setInfo:
				self.setInfo(self.infoName,self.infoValue)
					
		def _cb_setState(self,group,groupItem,_threadFinished,_threadTerminated):
			"""initiates the output are settings of the actual 
				state/data/position. If nothing has changed since last execution
				of this function (numberOfSamples, the data itself...), the
				data-arrays aren't recalculated
				"""
			
			""" check if something has changed:
				with new confocal implementation check not really needed, but kept for compatibility 
				with scanning mode
				"""
			if (self.State == self.NewState).all()\
				and self._numberOfSamples == self._getNumberOfSamples():
				#In Confocal Mode this line will never be reached
				
				#Why do we need to set the data anew, if nothing has changed??
				self._setData(self.settings.channels,self.dataOut.copy())
				
				if self.mode == "scanning":
					self._setData(self.settings.channels,\
						self.dataOut[::,::self.scanDir].copy())
				"""change scan-direction  after every setData to create a
					saw tooth pattern"""
				self.scanDir = self.scanDir*-1
			
			else:
				self.State				= self.NewState.copy()
				self._numberOfSamples	= self._getNumberOfSamples()
				
				if self.mode == "confocal":
					#set new discrete state
					self.dataOut += self.CSWInCtrlValues[:,N.newaxis]
					
					self._setData(self.settings.channels,self.dataOut.copy())
					
					#output state information for the filename!
					self.setInfoState()
				
				elif self.mode == "scanning":	
					self.dataOut = self._getScanOutputArray()
					self._setData(self.settings.channels,\
						self.dataOut[::,::self.scanDir].copy())
					
					"""change scan-direction  after every setData to create a
					saw tooth pattern"""
					self.scanDir = self.scanDir*-1
					
					#infoValue was set during setStartSettings!
				elif self.mode == "trigger":
					self.dataOut = self._getTriggerOutputArray()
					self._setData(self.settings.channels,self.dataOut.copy())
					#infoValue was set during setStartSettings!
					
			self.StepsDuringOneMeasPeriod += 1
			_threadFinished(group,groupItem)
			
			
		""" Used only for CamTrigCtrl -> change to _cb_steState possible? """
		def _cb_change_State(self,group,groupItem,_threadFinished,_threadTerminated):
			"""
			changes data, but actually doesn't change anything physically! 
			Change is done with the next output of the analogOutCtr
			The change of the state takes place in the end of the function, 
			so the next analogData for output has the previous state!
			
			this function was programmed before the setState and nextState 
				functions. In principle it comprehends both function in one
			"""
			#get number of Samples:
			
			self.oldState = self.State
			
			self.StepsDuringOneMeasPeriod += 1
			
			if self.mode == "confocal":
				self.stepNumb+=1
				if self.stepNumb>self.anzSteps:
					#movement is finished, reset to start-settings and terminate the thread! 
					self.setStartSettings()
					_threadTerminated(group,groupItem)
					return
				
				if self._getNumberOfSamples:
					self._numberOfSamples = self._getNumberOfSamples()
				
				#set new discrete state
				#first compute the state to the units of the controller!
				stateInCtrlValues = N.asarray(self.settings.coordinateToChannelMapping * \
					((self.settings.coordinateOffset + self.State)[:,N.newaxis]))[:, 0]
				#define the outputArray for the nidaqCard!
				self.dataOut = (N.ones((self._numberOfSamples,self.numAxis),dtype = N.float)\
						*stateInCtrlValues).transpose()
				self._setData(self.settings.channels,self.dataOut.copy())
				
				#output state information for the filename!
				self.infoValue = " Pos" + self._formatOutputStateNumber(self.State[0])
				
				
				
				for i in range(1,len(self.State)):
					self.infoValue += "," + self._formatOutputStateNumber(self.State[i])
				if self.setInfo:
					self.setInfo(self.infoName,self.infoValue)
				
				#prepare next step
				self.State += self.ConfStepwidth
				#check if device movement is finished
				
				_threadFinished(group,groupItem)
			else: 
				
				if self._getNumberOfSamples:
					numberOfSamples = self._getNumberOfSamples()
					if self._numberOfSamples != numberOfSamples:
						self._numberOfSamples = numberOfSamples
						#self.dataOut = self._getScanOutputArray()
						self.setStartSettings()
				self._setData(self.settings.channels,self.dataOut.copy())
				
					
				#scanning forth an back
				if self.mode == "scanning":
					self.dataOut = self.dataOut[::,::-1]
					
				_threadFinished(group,groupItem)
		
		
#####################################################################################################################################################				
	#internal class for controlling a digital stage (XYZ-Positioner)

	class _stageCtrl_digital:
		def __init__(self,device,StateA=[],StateE=[],anzSteps=0,scanning=False,\
					 deviceName = "device", mode = "scanning"):
			""""@param StateA: list of start-Values for output Voltage or Position (/m)
			    @param StateE: list of end-Values for output Voltage or Position (/m)
			    @param AnzSteps: number of steps between StateA and StateE in konfk-mode
				@param deviceName: name appears in the outputFile
				@param mode: there are only discrete or confocal-like operation modes supported,\
							as this is a digital stage more complex movements are only possible \
							with a timer"""
		
			self.settings    = device.settings
			self.device		 = device			
			self.numAxis     = self.settings.nAxes
			#beginning State
			self.StateA	     = N.array(StateA,dtype = N.float) 
			#self.StateA 	 = N.array(self.settings.coordinateToChannelMapping * \
			#	 			((self.settings.coordinateOffset + self.StateA)[:,N.newaxis]))[:, 0]
			
			#end State
			self.StateE      = N.array(StateE)
			#self.StateE 	 = N.array(self.settings.coordinateToChannelMapping * \
			#		((self.settings.coordinateOffset + self.StateE)[:,N.newaxis]))[:, 0]
		
		#actual State
			self.State       = 0
			#number of steps done
			self.stepNumb    = 0 
			self.StepsDuringOneMeasPeriod = 0
			#mode of data Output
			#self.scanning    = scanning
			#number of steps to do, defines the discretization between
			#StateA and StateE
			self.anzSteps    = anzSteps
			
			#function which to tell the analog-output-task-Controller
			#the data to output for this channel 
			self._setData = 0
			#function to ask the analog-output-task-Controller for the current
			#number of samples, which controlls the duration of the task
			self._getNumberOfSamples = 0
			
			#set all settings which have to be reseted after one complete run
			
			self.setInfo = 0
			self.infoName = deviceName
			self.mode = mode
			
			self.OldVel = []
			
			self.setStartSettings()
			self.infoValue = "stagePos"

		def setStartSettings(self):
			"""sets and resets to the start settings
				e.g. sets the stepNumb counter to zero"""
			self.State		= self.StateA.copy()
			self.stepNumb = 0
			
			if self.anzSteps > 1:
				self.dState = (self.StateE - self.StateA)/float(self.anzSteps-1)
			else:
				self.dState = N.zeros((self.numAxis),dtype = N.float)
				
			nums = self.StateA.tolist()
			nums.extend(self.StateE.tolist())
			self._setFormatOutputStateNumber(nums = nums, deltasNum = self.dState.tolist())
			self.infoValue = " Pos" + \
				self._formatOutputStateNumber(self.State[0])
			for i in range(1,len(self.State)):
				self.infoValue += "," + \
				self._formatOutputStateNumber(self.State[i])
			
			if self.setInfo:
					self.setInfo(self.infoName,self.infoValue)
					
		def defineSetInfoFunc(self,setInfoFunc):
			"""define a Function which gives Information about 
			actual status of this controller for storage-Information"""
			self.setInfo = setInfoFunc
			self.setInfo(self.infoName,self.infoValue)
			
			
			
		def BeatReversePlay(self):
			"""
			Beat Reverse Play with quick fix for now:
				* Move to StartPos and perform movement of 2um in direction of measurement
			However: This might result in an absolute offset 2um in the direction of measurement if there is no
			reverse play to beat!!
			"""					
			DirOfMovement = -N.nan_to_num(self.dState/N.abs(self.dState))
			
			"""
			First try, didn't really work
			self.device.moveAbs(self.StateA + 2E-6*DirOfMovement)
			"""
			
			#move the 2um reverseplay in the stepwidth that will be used during measurement
			#max stepwidth to use: 2um
			ReversePlay = 4E-6
			for i in range(self.device.numberOfAxes):
				if DirOfMovement[i] == 0:
					continue
				StepWidth = N.zeros(self.device.numberOfAxes)
				#StepWidth[i] = N.minimum(ReversePlay, abs(self.dState[i]))*DirOfMovement[i]
				StepWidth[i] = 1E-6*DirOfMovement[i]
				StepNo = N.ceil(ReversePlay/abs(float(StepWidth[i])))
				for j in range(int(StepNo)):
					self.device.moveAbs(self.StateA + j*StepWidth)
					print "Beat ReversePlay for axis " + str(i) + ", Step " + str(j) + ", StepWidth: " + str(StepWidth)
			
		def _cb_init(self,group,groupItem,_threadFinished,_threadTerminated):
			"""can be executed in the measurement procedure. Initializes/resets
				all settings of the device, so that a new period can get started
				"""
			self.setStartSettings()
			self.StepsDuringOneMeasPeriod = 0
			_threadFinished(group,groupItem)
			
		def _cb_initPos(self,group,groupItem,_threadFinished,_threadTerminated):
			"""can be executed in the measurement procedure. Initializes/resets
			all settings of the device, so that a new period can get started.
			
			It also sets the Position of the device to its "startPosition" and the velocity to
			10 x 'stepwidth'/s
			 
			"""
			
			
			
			self.StepsDuringOneMeasPeriod = 0
			
			
			DirOfMovement = N.nan_to_num(self.dState/N.abs(self.dState))
			ReversePlay = 4E-6
			
			self.device.moveAbs(self.StateA + ReversePlay*DirOfMovement)
			
			
			self.OldVel = self.device._getVelocity()
			print "Old Velocity: " + str(self.OldVel)
			#limit new velocitiy to the range between 1um and 1 mm/s
			self.NewVel = N.maximum(N.minimum(abs(self.dState)*1E3*10, N.ones(self.device.numberOfAxes)),1E-6*N.ones(self.device.numberOfAxes)) 			
			self.device._setVelocity(self.NewVel)
			print "New Velocity: " + str(self.device._getVelocity())
			
			self.BeatReversePlay()

			_threadFinished(group,groupItem)
			
		def _cb_nextState(self,group,groupItem,_threadFinished,_threadTerminated):
			"""changes data, but actually doesnt change anything physically! 
			Change is output to the analogOutCtrl with the next _sb_setState
			"""
			
			#only in confocal-mode the state is changed each step!
			if self.mode == "confocal":
				self.NewState = self.StateA + self.dState*self.stepNumb
				self.stepNumb+=1
				if self.stepNumb>=self.anzSteps:
					#movement is finished, reset to start-settings and terminate the thread! 
					self.setStartSettings()
					_threadTerminated(group,groupItem)
					return
			
			_threadFinished(group,groupItem)
			#_threadTerminated(group,groupItem)
			
			
		def StageEndMeasurement(self):
			"""
			Retrieve velocity at start of measurement
			"""
			#limit new velocitiy to the range between 1um and 1 mm/s
			SetVel = N.maximum(N.minimum(self.OldVel, N.ones(self.device.numberOfAxes)),1E-6*N.ones(self.device.numberOfAxes))
			self.device._setVelocity(SetVel)
			
		def setInfoState(self):
			
			self.infoValue = " Pos" + \
				self._formatOutputStateNumber(self.State[0])
			for i in range(1,len(self.State)):
				self.infoValue += "," + \
				self._formatOutputStateNumber(self.State[i])
			if self.setInfo:
				self.setInfo(self.infoName,self.infoValue)
			
			
		def _cb_setState(self,group,groupItem,_threadFinished,_threadTerminated):
			"""sets the actual state, e.g. moves the stage. 
				if the actual setting was already set before (e.g. this function
				is executed twice without a cb_next_state between), nothing
				is done"""
			#if (self.State == self.NewState).all():
			if (self.device.position == self.NewState).all():
				_threadFinished(group, groupItem)
				self.setInfoState()
				return
			
			self.State  = self.NewState.copy()
			
			"""
			stateInCtrlValues = N.asarray(\
						self.settings.coordinateToChannelMapping * \
			 			((self.settings.coordinateOffset + self.State)\
						[:,N.newaxis]))[:, 0]
			"""			
						
			"""
			self.device.sendData(stateInCtrlValues)	
			"""
			self.setInfoState()
			self.device.moveAbs(self.State, updateGUI = False)
			
			self.StepsDuringOneMeasPeriod += 1
			
			_threadFinished(group,groupItem)
			
			
		def _cb_change_State(self,group,groupItem,_threadFinished,_threadTerminated):
			"""
			The change of the state takes place in the end of the function, 
			first the movement is done, than the data for the next state is prepared!
			
			STATUS 20.12.2010: Not used anymore for stage movements"""
			self.oldState = self.State
			self.stepNumb+=1
			
			if self.stepNumb>self.anzSteps:
					#movement is finished, reset to start-settings and terminate the thread!
					self.setStartSettings()
					_threadTerminated(group,groupItem)
					return
			#send a copy, because the original array will be changed in the next function!
			"""
			stateInCtrlValues = N.asarray(\
						self.settings.coordinateToChannelMapping * \
			 			((self.settings.coordinateOffset + self.State)\
						[:,N.newaxis]))[:, 0]
						
			self.device.sendData(stateInCtrlValues)
			"""
			self.device.moveAbs(self.State)
			
			self.infoValue = " Pos" + \
				self._formatOutputStateNumber(self.State[0])
			for i in range(1,len(self.State)):
				self.infoValue += "," + \
				self._formatOutputStateNumber(self.State[i])	
			self.State += self.dState
			_threadFinished(group,groupItem)
			

		
			
		def _setFormatOutputStateNumber(self,nums = [], deltasNum = []):
			"""computes the best format for the output String!
				respects the beginning state and end-state as well
				as the mode and the size of the state-change
				deltasNum should be smaller than the numbers in nums!
				
				after the execution of this function the 
				self._formatOutputStateNumber - function is overwritten
				by a new one which takes the calculation of this function 
				into account to format an appropriate output-string"""
			numbers = N.array(nums)
			deltasNumbers = N.array(deltasNum)
			mindNumber = N.abs(deltasNumbers).min()
			nMax = numbers.max()
			nMin = numbers.min()
			
			div = 1
			unit = ""
			#smallest unit used : pico: e-12
			lenMaxMax = len(str(int(nMax*1e12)))
			lenMaxMin = len(str(int(nMin*1e12)))
			
			if (lenMaxMax > lenMaxMin):
				lenMax = lenMaxMax
			else:
				lenMax = lenMaxMin
			
			#get the length before the comma
			#biggest unit used k e3
			if lenMax > 15:
				div = 1e3
				unit = "km"
			elif lenMax > 12:
				div = 1
				unit = "m"
			elif lenMax > 9:
				div = 1e-3
				unit = "mm"
			elif lenMax > 6:
				div = 1e-6
				unit = "um"
			elif lenMax > 3:
				div = 1e-9
				unit = "nm"
			else:
				div = 1e-12
				unit = "pm"
			
			
			#compute length of leading zeros needed
			lenMax = len(str(int(nMax/div)))
			lenMin = len(str(int(nMin/div)))
			if (lenMax > lenMin):
				LeadingZeros = lenMax
			else:
				LeadingZeros = lenMin
			
			#length of smallest number with 3 digits after comma maximum!
			lenMindNumber = len(str(int(mindNumber/div*1e4)))
			if lenMindNumber>0 :
				formatFunc = lambda number : str(\
					format(number/div,"0" + str(LeadingZeros+4) + ".3f") + unit)
			else:
				lenMindNumber = len(str(int(mindNumber/div*1e6)))
				formatFunc = lambda number : str(\
					format(number/div,"0" + str(LeadingZeros+7) + ".6f") + unit)

			
			self._formatOutputStateNumber = formatFunc
				
		def _formatOutputStateNumber(self,number):
			"""outputs a number as a string without specific formattings. 
				this function is overwritten by self._setFormatOutputStateNumber
				with a new function which takes the 
				calculation of _setFormatOutputStateNumber into account to 
				format an appropriate output-string"""
			return str(number)
###################################################################################################################################################	

	#internal class for controlling the AOTF
	class _aotfCtrl:
		def __init__(self,aotf,laserPowers = [], laserColors = []):
			"""this class controls the analog or digital AOTF, 
			"""
			self._laserPowers = N.array(laserPowers,dtype = N.float)
			self._laserColors = laserColors
			#true (=1) if type == nidaq!
			self.laserUnit 	= aotf
			self.aotf 		= aotf
			self._nidaqCtrl = (self.laserUnit.settings.controlType == 'nidaq')
			self._multiLaserOperation	= self.laserUnit.settings.multiLaserOperation
			self.settings	= self.laserUnit.settings
			self.type = self.settings.controlType #rs232 or nidaq
			self.infoName = "_aotf-"
			self.infoValue = "_"
			self._setData				= 0
			self._getNumberOfSamples	= 0
			self._numberOfSamples = 0
			self.numAxis = self.laserUnit.settings.numberOfLaser
			self.setStartSettings()
						
		def setStartSettings(self):
			if self._getNumberOfSamples:
				self._numberOfSamples = self._getNumberOfSamples()
			
			if self._multiLaserOperation:
				self.anzSteps = 1
			else:
				self.anzSteps = len(self._laserColors)
			#if there are more than one power for each laser, 
			#than do extra steps!
			if self._laserPowers.ndim > 1 and self._laserPowers.shape[1] == \
							len(self._laserColors):
				self.anzSteps*=self._laserPowers.shape[0]	
				
			self.dataOut = (N.ones((self._numberOfSamples,self.numAxis),dtype = N.float)\
							*self._laserPowers[0][0:self.numAxis:]).transpose()
			self.stepNumb = 0
			self.newStepNumb = 0
			
			
		def setSingleLaserOperation(self):
			"""in singleLaserOperation only one Laser is active at the same time,
			in case of several holograms, the color and its power is changed first!"""	
			self._multiLaserOperation = False
		
		def tryMultiLaserOperation(self):
			"""if possible, (if allowed in settings) the modus is changed MultiLaserOperation, 
			with more than one Laser working at the same (Exposure -) Time"""
			self._multiLaserOperation = self.laserUnit.settings.multiLaserOperation
			return self._multiLaserOperation
		
		def _cb_nextState(self,group,groupItem,_threadFinished,_threadTerminated):
			"""changes data, but actually doesnt change anything physically! 
			Change is output to the analogOutCtrl with the next _sb_setState
			"""
			
			#only in confocal-mode the state is changed each step!
			self.newStepNumb+=1
			if self.newStepNumb>self.anzSteps:
				#movement is finished, reset to start-settings and terminate the thread! 
				self.setStartSettings()
				_threadTerminated(group,groupItem)
				return
		
			
			self._threadFinished(group,groupItem)
		
		def _cb_setState(self,group,groupItem,_threadFinished,_threadTerminated):
			if self.newStepNumb == self.stepNumb:
					if self._getNumberOfSamples:
						if self._numberOfSamples != self._getNumberOfSamples():
							self.__setData(self.stepNumb)
							_threadFinished(group,groupItem)
							return
						else:
							#send or resend acutal unchanged data to 
							#the analogOutCtrl 
							self.__onlyOutputData(self)
					#no numberOfSamples-Function or no new numberOfSamples\
					#nothing could have been changed => output of old data!
					_threadFinished(group, groupItem)
					return
			else:
				self.stepNumb = self.newStepNumb
				self.__setData(self.stepNumb)
				_threadFinished(group,groupItem)
		
		def _cb_change_State(self,group,groupItem,_threadFinished,_threadTerminated):
			
			t_start_aotf = T.clock()
			
			if self.stepNumb>=self.anzSteps:
					#movement is finished, reset to start-settings and terminate the thread!
					print "in _aotfCtrl._cb_changeState():  self.stepNumb>=self.anzSteps "
					self.setStartSettings()
					_threadTerminated(group,groupItem)
					return
				
			self.__setData(self.stepNumb)
			self.stepNumbOld = self.stepNumb	
			self.stepNumb+=1
			
			print "AOTF._cb_change_State finished. Duration [s]: " + str(T.clock() - t_start_aotf)
			
			_threadFinished(group,groupItem)
		
		def __onlyOutputData(self):
			self._setData(self.aotf.settings.channels,self.dataOut)			
			
		def __setData(self,stepNumb):
			if self._getNumberOfSamples:
					self._numberOfSamples = self._getNumberOfSamples()
					
			self.infoValue = ""
			if self._multiLaserOperation:
				if self.type == "nidaq":
					"""multiLaser operation with nidq-control is not really tested yet
						could be realized through more than one analogOutput\
						or just more lines active with the same power!"""
					self.dataOut = \
					(N.ones((self._numberOfSamples,self.numAxis),dtype = N.float)\
						*self._laserPowers[stepNumb]\
						[0:self.numAxis:]).transpose()
					for color in self._laserColors:
					#schalte alle Farben ein! zu beruecksichtigen ist noch
					#der Fall wenn die niedriegste AOTF-Power 
					#den Laser nicht abstellt!
						self.aotf.switchOnColor(color,on = True)
						self.infoValue += "-" + color + "-Power"+ \
							str(self._laserPowers[stepNumb]\
								[self._laserColors.index(color)])+\
								"V"
					self._setData(self.aotf.settings.channels,self.dataOut)
					
				elif self.type == "rs232":
					for color in self._laserColors:
					#schalte alle Farben ein! zu beruecksichtigen ist noch
					#der Fall wenn die niedriegste AOTF-Power 
					#den Laser nicht abstellt!
						colorIndx = self._laserColors.index(color)
						self.aotf.switchOnColor(color,on = True)
						self.infoValue += "-" + color + "-Power"+ \
							str(self._laserPowers[stepNumb]\
								[colorIndx])+\
								"db"
						self.aotf.setAOTFModulation(\
							self._laserPowers[stepNumb,colorIndx],\
							color)
			
			else:
				"""nur ein Laser zur gleichen Zeit
					schaltet erst alle Farben durch und wechselt dann das Hologram(?not tested...)"""
				if self.type == "nidaq":
					"""multiLaser operation with nidq-control is not really tested yet
						could be realized through more than one analogOutput\
						or just more lines active with the same power!"""
					self.dataOut = \
					(N.ones((self._numberOfSamples,self.numAxis),dtype = N.float)\
						*self._laserPowers.flat[stepNumb]).transpose()
					
					colorIndx = stepNumb%len(self._laserColors)
					color = self._laserColors[colorIndx]
					
					self.aotf.setSingleColor(self._laserColors[colorIndx])
					self.infoValue += "-" + color + "-Power"+ \
						str(self._laserPowers.flat[stepNumb]) +\
							"V"
					self._setData(self.aotf.settings.channels,self.dataOut)
					
				elif self.type == "rs232":
					
					
					colorIndx = stepNumb%len(self._laserColors)
					color = self._laserColors[colorIndx]
					self.aotf.setSingleColor(self._laserColors[colorIndx],\
											on = True)
					self.infoValue += "-" + color + "-Power"+ \
						str(self._laserPowers.flat[stepNumb]) +\
							"db"
					self.aotf.setAOTFModulation(\
						self._laserPowers[stepNumb,colorIndx],\
						color)
					
						
		def _defineSetDataFunc(self,setData):
			self._setData = setData
			#self.setStartSettings()
			self._setData(self.settings.channels,self.dataOut.copy())
		
		def _defineGetNumberOfSamplesFunc(self,getNumberOfSamples):
			self._getNumberOfSamples = getNumberOfSamples
			self._numberOfSamples = self._getNumberOfSamples()
			self.setStartSettings()
		
		def defineSetInfoFunc(self,setInfoFunc):
			"""define a Function which gives Information about 
			actual status of this controller for storage-Information"""
			self.setInfo = setInfoFunc
			self.setInfo(self.infoName,self.infoValue)
			
		def _cb_init(self,group,groupItem,_threadFinished,_threadTerminated):
			if self._getNumberOfSamples:
					self.numberOfSamples = self._getNumberOfSamples()
			self.setStartSettings()
			if self._setData:
				self._setData(self.settings.channels,self.dataOut.copy())
			_threadFinished(group,groupItem)
			
###################################################################################################################################################	
	
	class _analogOutCtrl:
		def __init__(self,dll,sampleRate,numberOfSamples,\
			listAnalogHardware = [], device = 1, channels = [0,1,2,3]):
			"""" @param listAnalogHardware: a list of analogHarware 
				controllers, like mirrorCtrl_analog... 
				they calculate the output arrays and set them in this object via
				the setData-Function of this object, which is defined by this
				object via a defineSetDataFunc of the analogHardware-Controller 
				object """
			#controls all analog output-channels which are defined
			self.dll = dll
			self.listAnalogHardware = listAnalogHardware
			self.sampleRate = sampleRate
			self.numberOfSamples = numberOfSamples
			self.channels	= channels
			self.device		= device
			self.dataRanges = N.array([[-0.1,0.1],[-0.1,0.1],[-0.1,0.1],[-0.1,0.1]])
			
			#Arrays for testing the output times of the analog data
			self.AnalogOutTimes = []
			self.AnalogOutDurations = []
			
			
			for analogHardware in listAnalogHardware:
				for i in range(len(analogHardware.settings.channels)):
					channel = analogHardware.settings.channels[i]
					#channel is controlled by this object?
					if (self.channels.count(channel) and self.device == analogHardware.settings.device):
						self.dataRanges[channel] = ((analogHardware.settings.dataRanges.transpose())[i])
						#if no channel is valid, the setDataFunc in the Object is not defined
						#any action of the analogHardware will have no effect...
						analogHardware._defineSetDataFunc(self.setData)
						analogHardware._defineGetNumberOfSamplesFunc(self.getNumberOfSamples)
			
			
			self.dataRanges = N.array(self.dataRanges,dtype = N.float)
			self.numChannels = len(self.channels)
			
			
			self.task = NIDAQmxOutputTask(self.dll, "analogOut", 1, self.channels ,\
					 self.dataRanges, self.sampleRate, self.numberOfSamples,\
					  True, scopeWindow=None)
			
			#self.task = None
			
			self.dataOut = N.zeros((self.numChannels,self.numberOfSamples),dtype = N.float)
			self.dataOutPreset = N.zeros((self.numChannels,0),dtype=N.float)
			self.sData = N.zeros((self.numChannels,1),dtype=N.float)
			
			self.AnaOutCounter = 0
			
			#self.task.setData(self.dataOut)
			
			self.task.waitTaskDone()
			self.task.taskControl(M.Definitions.NIDAQ.DAQmx_Val_Task_Unreserve)
			
			
			#lock allocated for later use in setData
			#self._lock = thread.allocate_lock()
			self._lock = threading.Lock()
			
			
		def addAnalogHardware(self,analogHardware):
			#check if analogHardware is going to be added twice
			if self.listAnalogHardware.count(analogHardware):
				#place it to the old place...
				id = self.listAnalogHardware.index(analogHardware)
				self.listAnalogHardware[id] = analogHardware
			else:
				self.listAnalogHardware.append(analogHardware)
			
			for i in range(len(analogHardware.settings.channels)):
					channel = analogHardware.settings.channels[i]
					#channel is controlled by this object?
					if (self.channels.count(channel) and self.device == analogHardware.settings.device):
						self.dataRanges[channel] = ((analogHardware.settings.dataRanges.transpose())[i])
						#if no channel is valid, the setDataFunc in the Object is not defined
						#any action of the analogHardware will have no effect...
						
						analogHardware._defineGetNumberOfSamplesFunc(self.getNumberOfSamples)
						analogHardware._defineSetDataFunc(self.setData)
						
			if self.task is not None:
				self.task.stop()
				self.task.setRanges(self.dataRanges)
				#unreserve the channels so that other hardware controllers can control the channels
				self.task.taskControl(M.Definitions.NIDAQ.DAQmx_Val_Task_Unreserve)
			
		def setData(self,channels,data, leadTime = 0):
			""" set the Data for Output
				@param channels: indices of the channels to set the data,
				@param data: data for the channel, must be a numpyArray of shape:
						(anzChannels,numberOfSamples) 
				@param leadTime: set a leadtime to a specific signal to make it start earlier
				
				The function may not be called out of the same thread, else it will produce a deadlock!!
			"""
			#lock this function, so that it can only be executed once at the same time
			
			#leadSamples = leadTime*self.numberOfSamples
			leadSamples	 = int(leadTime*float(self.sampleRate))
			self._lock.acquire()
			if self.dataOut.shape[1] != data.shape[1]:
				#self.numberOfSamples = data.shape[1]
				#self.dataOut = N.zeros((self.numChannels,self.numberOfSamples)\
				#					,dtype = N.float)
				print "Shape mismatch in analogOutCtrl.setData()"
				self._lock.release()
				return
			
			"""old leadTime > new leadTime?"""
			if self.dataOutPreset.shape[1]>leadSamples:
				"""new presetData has to start with the old
					presetData"""
				dataOutPresetNew = self.dataOutPreset[::,0:1:].copy()
					
				for i in range(N.array(channels).shape[0]):
					"""self.dataOut[(N.argwhere(self.channels == channels[i]))[0][0]]\
					= data[i]"""
					self.dataOut[self.channels.index(channels[i])]= data[i]
					dataOutPresetNew[self.channels.index(channels[i])] = data[i][0]
					
				"""combine the old preset data and the new"""
				offset = self.dataOutPreset.shape[1] - leadSamples
				self.dataOutPreset[::,offset::] = dataOutPresetNew*N.ones((leadSamples))
				
			elif self.dataOutPreset.shape[1] > 0:
				"""new presetData has to start with the new
					presetData"""
				dataOutPresetNew = self.sData.copy()
				
				dataOutPresetOld = self.dataOutPreset[::,0:1:].copy()
				
				for i in range(N.array(channels).shape[0]):
		
					self.dataOut[self.channels.index(channels[i])]= data[i]
					dataOutPresetNew[self.channels.index(channels[i])] = data[i][0]
					dataOutPresetOld[self.channels.index(channels[i])] = data[i][0]
					
				dataOutPresetNew = dataOutPresetNew*N.ones((leadSamples))
				
				"""combine the old preset data and the new"""
				offset = leadSamples  - self.dataOutPreset.shape[1]
				dataOutPresetNew[::,offset::] = dataOutPresetOld*N.ones((self.dataOutPreset.shape[1]))
				self.dataOutPreset = dataOutPresetNew
			
			else:
				dataOutPresetNew = self.sData.copy()
				
				for i in range(N.array(channels).shape[0]):
		
					self.dataOut[self.channels.index(channels[i])]= data[i]
					dataOutPresetNew[self.channels.index(channels[i])] = data[i][0]
					
				dataOutPresetNew = dataOutPresetNew*N.ones((leadSamples))
				self.dataOutPreset = dataOutPresetNew
			
			
			self._lock.release()
			
			
		def getNumberOfSamples(self):
			return self.numberOfSamples
		
		
		def setNumberOfSamples(self, numberOfSamples):
			if self.dataOut.shape[1] != numberOfSamples:
				self.dataOut = N.zeros((self.numChannels,numberOfSamples)\
									,dtype = N.float)
			self.numberOfSamples = numberOfSamples
			
			
		def _CB_setNumberOfSamples(self, numberOfSamples,group,groupItem,\
								_threadFinished,_threadTerminated):
			if self.dataOut.shape[1] != numberOfSamples:
				self.dataOut = N.zeros((self.numChannels,numberOfSamples)\
									,dtype = N.float)
			self.numberOfSamples = numberOfSamples
			_threadFinished(group,groupItem)
			
			
		def getCBFunc_setNumberOfSamples(self,numberOfSamples):
			func = lambda group,groupItem,_threadFinished,_threadTerminated:\
				self._CB_setNumberOfSamples(numberOfSamples,\
							group,groupItem,_threadFinished,_threadTerminated)
			return func	
		
		
		
		def prepareAnalogOut(self,group,groupItem,_threadFinished,_threadTerminated):
			
			if self.task is None:
				self.task = NIDAQmxOutputTask(self.dll, "analogOut", 1, self.channels ,\
					 self.dataRanges, self.sampleRate, int(self.numberOfSamples),\
					  True, scopeWindow=None)
			self.AnaOutCounter = 0
		
		
		
		def _cb_prepareAnalogOut(self,group,groupItem,_threadFinished,_threadTerminated):
			
			if self.task is None:
				self.task = NIDAQmxOutputTask(self.dll, "analogOut", 1, self.channels ,\
					 self.dataRanges, self.sampleRate, int(self.numberOfSamples),\
					  True, scopeWindow=None)
				
			self.AnaOutCounter = 0
			
			"""
			self.task.stop()
			self.task.setTiming(self.sampleRate,self.numberOfSamples,True)
			"""
			
			_threadFinished(group,groupItem)
			#_threadTerminated(group,groupItem)
			
			
		def _cb_analogOut(self,group,groupItem,_threadFinished,_threadTerminated):
			
			t_start = T.clock()
			
			self.complDataOut = N.concatenate((self.dataOutPreset,self.dataOut),axis = 1).copy()
			self.task.setData(self.complDataOut)
			self.sData	= self.dataOut[::,self.dataOut.shape[1]-1:self.dataOut.shape[1]:].copy() #standard/start Data
			self.task.waitTaskDone(sleeptime=0.005)	#wartet bis tatsaechlich alle Daten von der NIDAQ-Karte ausgegeben wurden -> mindestens Belichtungszeit + x (bisher ca. 30-40ms)
			self.task.taskControl(M.Definitions.NIDAQ.DAQmx_Val_Task_Unreserve) #noetig hier? Ja, falls sich mirrCtrl._cb_init() in stage.nextState bewaehrt
			
			self.AnalogOutDurations.append(T.clock()-t_start)
			
			self.AnalogOutTimes.append(T.clock())
			
			self.AnaOutCounter += 1
			
			_threadFinished(group,groupItem)
			
			"""
			self.dataOut = N.concatenate((self.dataOutPreset,self.dataOut),axis = 1)
			self.task.setData(self.dataOut)
			self.sData	= self.dataOut[::,self.dataOut.shape[1]-1:self.dataOut.shape[1]:].copy() #standard/start Data
			self.task.waitTaskDone()
			self.task.taskControl(M.Definitions.NIDAQ.DAQmx_Val_Task_Unreserve)
			_threadFinished(group,groupItem)
			"""
			
			
		def EndAnalogOut(self):
			#Unreserve my Task
			t_start = T.clock()
			if self.task is not None:
				self.task.taskControl(M.Definitions.NIDAQ.DAQmx_Val_Task_Unreserve)
				#self.task = None
			print "Task unreserved. Duration [s]: ", T.clock() - t_start
		
		
		def close(self):
			"""deletes its task, object can be deleted and be reinitialized"""
			self.task.clear()
			
###################################################################################################################################################	
	
	class _storageCtrl:
		"""Class for storing the images, has a path and a format
		which it uses when storeImage is executed. When _cb_getNextImageInfo
		is executed, it asks for the name of the next image. It uses a 
		FirstInFirstOut-Image-Name-Stack, as next Images can be acquired before 
		the last one is saved."""
		def __init__(self, path, name, format='TIFF', getInfoFunc = 0):
			"""@param getInfoFunc: function-pointer to a function which
			gives back the next imageName, consisting of the next stage-setup-condition
			in string-format"""
			self.path = path
			if not os.path.isdir(path):
				os.makedirs(path)

			self.name = name
			self.format = format
			self.getInfoFunc = getInfoFunc
			self.nextImageInfo = ""
			self.fifoNextImageInfo = []
			self.subfolder = ""

			"""
			self.saveQueue = Queue.Queue()
			self.NoOfStoreThreads = 10
			"""
			
			#self.storeLock			= thread.allocate_lock()
			self.storeLock			= threading.Lock()
			
			
		def _cb_getNextImagInfo(self,group,groupItem,_threadFinished,_threadTerminated):
			self.nextImageInfo = self.getInfoFunc()
			"""
			Lock not necessary, as list.append is regarded as atomic operation -> does not get 
			interrupted by thread switches...
			"""
			#self.storeLock.acquire() 
			self.fifoNextImageInfo.append(self.nextImageInfo)
			#print "Next Image Info: " + self.nextImageInfo
			#self.storeLock.release()
			_threadFinished(group,groupItem)
		
		def setSubFolder(self,subfolder):
			self.subfolder = subfolder
			#return self.Path
		
		def delSubFolder(self):
			self.subfolder = ""
			
		def setPath(self,path):
			if not os.path.isdir(path):
				os.makedirs(path)
				
			self.path = path
			return path
		
		def makePath(self,path):
			if not os.path.isdir(path):
				os.makedirs(path)
			return path
		
		def getPath(self):
			return self.path
		
				
		def storeImage(self,frame,camInfo = "",subfolder = "", counter = 0):
			""""@param frame: Numpy2D-Array of 16bitIntegers"""
			#store(frame,self.path + "\\" + str(camInfo) + str(self.nextImageInfo),\
			#	format = self.format,force = True)
			if self.fifoNextImageInfo:
				#self.storeLock.acquire()
				print "Try saving image" + str(counter) + "with len(fifoNextImageInfo) = " + str(len(self.fifoNextImageInfo))
				ImageInfo = self.fifoNextImageInfo[counter]
				#self.fifoNextImageInfo.pop(0)
				#self.storeLock.release()
			else:
				print "Try to save but no image info"
				ImageInfo = ""
			
			#Entferne diesen Festplattenzugriff hier!!
			path = self.makePath(self.path + "\\" + self.subfolder + "\\" + \
							subfolder)
			
			store(frame,path + "\\" + str(camInfo) + str(ImageInfo),\
				format = self.format,force = True)
		
		
		
		""" Implementation of Store Queue Removed - probably too slow
		def OpenStoreQueue(self):
			for i in range(self.NoOfStoreThreads):
				self._SaveThread(self.saveQueue).start()
		
		def CloseStoreQueue(self):
			for i in range(self.NoOfStoreThreads):
				self.saveQueue.put(None)
		
		
		def storeImage(self, frame,camInfo = "",subfolder = "", counter = 0):
			
			if self.fifoNextImageInfo:
				self.storeLock.acquire()
				ImageInfo = self.fifoNextImageInfo[counter]
				self.storeLock.release()
			else:
				print "Try to save but no image info"
				ImageInfo = ""
			
			path = self.makePath(self.path + "\\" + self.subfolder + "\\" + \
							subfolder)
			
			filename = os.path.join(path,str(camInfo) + str(ImageInfo) )
			
			self.saveQueue.put((frame, filename, self.format)) #the actual saving will be done by the worker threads...
			
		class _SaveThread(threading.Thread):
			#Class implementing a threadpool together with the Queue-Object defined in _storageCtrl()
			#The storeFunctions of the corresponding image will
			def __init__(self, request_queue):
				threading.Thread.__init__(self)
				self.request_queue = request_queue
				
			def run(self):
				while True:
					# block waiting for something in the queue
					req = self.request_queue.get()
					if req is None:
						# Nothing more to process; quit
						break
					self.storeImage(req[0], req[1], req[2]) #
					
			#def storeImage(self,frame,camInfo = "",subfolder = ""):
			def storeImage(self, frame, filename, format):
				store(frame, filename, format = format,force = True)
			"""
			
			
		

###################################################################################################################################################	

	class _windows:
		""" class to store the gui-windows
			the XXXInit Lists and Variables contain functions that will be executed when opening
			the corresponing windows
			these functions are set dynamically during runtime dependand on the connexted hardware"""
		
		camLogWindows		= []
		cameraWindows		= []
		controlWindowsInit	= []
		controlWindows		= []
		mainWindowInit		= []
		mainWindow			= 0
		
		
	class measParam:
		""" class to save the parameters of the measurement """
		
		def __init__(self):
			self.functionsToStopMeasurement		= []
			self.functionsToStopTimer			= []
			self.functionsToReStartCamMgrMode	= []
			
			#Timer Options
			self.timer_numberOfReruns = 0			# No. of repetitions scheduled
			self.timer_numberOfRuns = 0				# Number of runs already passed
			self.timer_secondsBetweenReruns = 0		# Time between repetitions
			self.timer_timeOfNextMeasurement = 0 	# Time of next measuremnt in sec 		
			self.timer_timeToNextMeasurement = 0		# Time to next measuremts in sec
			self.timerActive = False					# Timer Active? Only Feedback to user and used during
														# measurement control
														
			self.DurationOfMeasurement = 0			# Duration of Measurement in seconds (approximation)
			
			#Control of measurement
			self.measurementActive = False			# Measurement active?
			self.abortMeasurement = False
			
			#Hardware Parameters - redefine most of them before measurement / object instantiation 
			self.CameraOn = [False]*1						#boolean array determining if the camera will be included in the measurement or not
															#(this kind of assignment works only for non-mutable list items, as each list item is copied by reference!!)
			self.TsExp = [0.1]*1							# Array of exposure times
			self.maxExposureTime	= 0						# Max Exposure Time
			self.camReadOutTimes	= [0]*1					# Readout times for both cams
			self.camReadOutTimesMax = 0						# Max readout times
			self.ImgWidths = [0]*1							# Width of the Images to be stored - Updated everytime estimateMeasurementTime is called (crap, but works...)
			self.ImgHeights = [0]*1							# Height of the images to be stored -  - Updated everytime estimateMeasurementTime is called (crap, but works...)
			self.numSamples = [0]*1							# if the exposure times are different, then different number of samples have to be put out
			self.positions = []								# Stage Positions
			self.positionSteps = 1							# Stage Pos steps
			self.sampleOrientation = 'vertical'				# Valid values: 'vertical', 'horizontal'
			self.mirrorPos_vert = [[0, 0],[1E-6, 1E-6]]		# Mirror positions: Start- and End-Values for vertical sample orientation 
			self.mirrorPos_hor = [[0, 0],[1E-6, 1E-6]]		# Mirror positions: Start- and End-Values for horizontal sample orientation
			self.BeamsPerImage = 1							# Confocal parameter: Bpi
			self.ImgsPerPlane = 1							# Confocal parameter: Imgs Per Plane
			self.mirrorSteps	= 1 							# Confocal Parameter: kept with compatibility with PSims version
			self.LaserOn = []
			self.LaserPowers	= []
			self.LaserColors	= []
			self.Holos = 0									# Holograms - not needed in Bio-MISERB
			
			#Software Parameters
			self.path = ""
			self.t_start_meas = 0
			self.t_meas_duration = 0
				
			#Measurement modes
			self.confocal = True
			self.average	= False
		
			#TODO: Restore Original State after measurement	
			self.TExpAtStart= []
			
			# Storage and Processing Stuff
			self.ImgsPerPlaneCal = 20
			self.dxPP = [0]*1 # slope for on-the-fly PP
			self.x0PP = [0]*1 # o for on-the-fly PP
			self.confWidth = [0]*1
			self.mask = [0]*1
			self.corrFactor = [1]*1
			self.SaveAllImages = True
			self.OTF_Confocal =  False
			self.OTFC_CalibDone = False		# used to poll for termination of OTF_Confocal CalibrationProcedure
											# in automated OTF_Confocal measurement
			
			
			
		def clear(self):
			self.__init__()
			
			
			
		def CopyPar(self, mp):
			"""
			Copy parameters from measParam Object mp
			"""
			
			assert mp.__class__.__name__ == "measParam"

			self.functionsToStopMeasurement		= mp.functionsToStopMeasurement[:] 
			self.functionsToStopTimer			= mp.functionsToStopTimer[:]
			self.functionsToReStartCamMgrMode	= mp.functionsToReStartCamMgrMode[:]
			
			#Timer Options
			self.timer_numberOfReruns = mp.timer_numberOfReruns
			self.timer_numberOfRuns = mp.timer_numberOfRuns
			self.timer_secondsBetweenReruns = mp.timer_secondsBetweenReruns
			self.timer_timeOfNextMeasurement = mp.timer_timeOfNextMeasurement 		
			self.timer_timeToNextMeasurement = mp.timer_timeToNextMeasurement
			self.timerActive = mp.timerActive
													
										
			self.DurationOfMeasurement = mp.DurationOfMeasurement
			
			#Control of measurement
			self.measurementActive = mp.measurementActive
			self.abortMeasurement = mp.abortMeasurement
			
			#Hardware Parameters - redefine most of them before measurement / object instantiation 
			self.CameraOn = mp.CameraOn[:]
			self.TsExp = mp.TsExp[:]
			self.maxExposureTime	= mp.maxExposureTime
			self.camReadOutTimes	= mp.camReadOutTimes[:]
			self.camReadOutTimesMax = mp.camReadOutTimesMax
			self.ImgWidths = mp.ImgWidths[:]
			self.ImgHeights = mp.ImgHeights[:]
			self.numSamples = mp.numSamples[:]
			self.positions = mp.positions[:]
			self.positionSteps = mp.positionSteps
			self.sampleOrientation = mp.sampleOrientation
			self.mirrorPos_vert = mp.mirrorPos_vert[:]
			self.mirrorPos_hor = mp.mirrorPos_hor[:]
			self.BeamsPerImage = mp.BeamsPerImage
			self.ImgsPerPlane = mp.ImgsPerPlane
			self.mirrorSteps	= mp.mirrorSteps
			self.LaserOn = mp.LaserOn[:]
			self.LaserPowers	= mp.LaserPowers[:]
			self.LaserColors	= mp.LaserColors[:]
			self.Holos = mp.Holos
		
			#Software Parameters
			self.path = mp.path
			self.t_start_meas = mp.t_start_meas
			self.t_meas_duration = mp.t_meas_duration
				
			#Measurement modes
			self.confocal = mp.confocal
			self.average	= mp.average
		
			#TODO: Restore Original State after measurement	
			self.TExpAtStart = mp.TExpAtStart[:]
			
			# Storage and Processing Stuff
			self.ImgsPerPlaneCal = mp.ImgsPerPlaneCal
			self.dxPP = mp.dxPP[:]
			self.x0PP = mp.x0PP[:]
			self.confWidth = mp.confWidth
			self.mask = mp.mask[:]
			self.corrFactor = mp.corrFactor[:]
			self.SaveAllImages = mp.SaveAllImages
			self.OTF_Confocal =  mp.OTF_Confocal
			self.OTFC_CalibDone = mp.OTFC_CalibDone
			
			
		
		
	class _MeasCtrls:
		""" Class storing the hardware controllers used during the measurement process (see _measure()) """
		
		def __init__(self):
			self.camCtrls				= []
			self.camTrigCtrls			= []
			self.mirrCtrl 				= 0
			self.stageCtrl 				= 0
			self.aotfCtrl				= 0
			
		def clear(self):
			self.camCtrls				= []
			self.camTrigCtrls			= []
			self.mirrCtrl 				= 0
			self.stageCtrl 				= 0
			self.aotfCtrl				= 0
			
		
	class _MeasFcts:
		""" Class storing the function lists used for measurement (see _measure()) """
		
		def __init__(self):
			self.analogDeviceFuncs 		= []
			self.camFuncsForAbort 		= []
			self.camAcqFuncs 			= []
			self.camsAcqFuncs			= []
			self.initFuncs 				= []
			self.measEndFuncs			= []
			self.aotfFuncs				= []
			self.camNextImageInfoFuncs	= []
			self.analogOutFuncs			= []
			
			#Fcts only for different exp times of both cams
			self.setExpFuncs = []
			self.camsControlSpeed = []
			
		def clear(self):
			self.analogDeviceFuncs 		= []
			self.camFuncsForAbort 		= []
			self.camAcqFuncs 			= []
			self.camsAcqFuncs			= []
			self.initFuncs 				= []
			self.measEndFuncs			= []
			self.aotfFuncs				= []
			self.camNextImageInfoFuncs	= []
			self.analogOutFuncs			= []
		
			#Fcts only for different exp times of both cams
			self.setExpFuncs = []
			self.camsControlSpeed = []
	
		
	def stopMeasurement(self):
		"""stops the timer if active, and aborts any running measurement """
		self.mp.abortMeasurement = True
		for func in self.mp.functionsToStopMeasurement:
			func()
		self.mp.functionsToStopMeasurement = []
		
		
		
	def measEnd(self, group, groupItem, _threadFinished, _threadTerminated):
		#execute defined cam stop functions
			
		t_start_measEnd = T.clock()
			
		T.sleep(float(self.mp.camReadOutTimesMax  + 1.0))
		
		self.analogOutCtrl.EndAnalogOut()
		
		for func in self.mFcts.camFuncsForAbort:
			func()
			
		if self._aotf:
			self._aotf.switchAllOff()
			
		if not self.mp.timerActive:
			self.showAndEnableGuiAfterMeasurement()
		
		self.mp.abortMeasurement = False
		
		self.setMeasurementActive(False)
		
		self.mp.functionsToStopMeasurement = []
		
		self.mp.t_meas_duration = T.clock() - self.mp.t_start_meas
		
		print "Duration of measEnd-Fct. [s]: " + str(T.clock() - t_start_measEnd)
		print "Stack Acquisition ended. Duration [s]: " + str(self.mp.t_meas_duration)
		
		_threadTerminated(group, groupItem)
	
	def waitReadOut(self, group, groupItem,_threadFinished,_threadTerminated):
		#T.sleep(float(self.mp.camReadOutTimesMax  + 0.025)) #0.025 for NIDAQ Output
		T.sleep(float(self.mp.camReadOutTimesMax))
		_threadFinished(group, groupItem)
	
	def waitOther(self, group,groupItem,_threadFinished,_threadTerminated):
		T.sleep(1.0)
		_threadFinished(group, groupItem)
		
###################################################################################################################################################

	def measureCalibrationConfPP(self):
		
		threading.Thread( target=self._measureCalibrationConfPP, \
			args=()).start()


	def _measureCalibrationConfPP(self):
		"""
			Idea:
				Override meas parameter (self.mp) with Calibration conf parameters 
				Do measurement
				TODO: Test time for immediate PostProcessing from HD
		"""
		
		stime = T.clock()
		
		#create new meas param object for storing the original meas Parameters
		mp2 = self.measParam()
		mp2.CopyPar(self.mp)
		
		
		#Make changes to meas param neccesary for calibration purposes 
		self.mp.timer_numberOfReruns = 0	# only one measurement
		self.mp.timer_secondsBetweenReruns = 0	# only one measurement
		self.mp.timerActive = False
		self.mp.positionSteps = 1	# image only one plane!
		self.mp.ImgsPerPlane = self.mp.ImgsPerPlaneCal	#take the predefined number of images for calib purposes
		self.mp.mirrorSteps = self.mp.BeamsPerImage*self.mp.ImgsPerPlane
		self.mp.path += '\\_CAL'
		
		#Start measurement measurement
		self._measure(self.mp.timer_numberOfReruns, self.mp.timer_secondsBetweenReruns, self.mp.path)
		
		
		print "Juhuu, Messung fertig"
		

		for i in range(len(self.mp.CameraOn)):
			if self.mp.CameraOn[i]:
				
				print "Process Cam " + str(i)
				
				#Find the right folder for this cam
				MeasFolder = self.storeCtrl.path + "\\" + self.storeCtrl.subfolder
				subfolder = mi._camNames[i]
				
				#Start initiating PP parameters
				StartFolder = MeasFolder + "\\" + subfolder + "\\"
				DataFolder = subfolder
				filename = subfolder
				
				numPlanes = self.mp.positionSteps
				numPos = self.mp.ImgsPerPlane
				numHolos = 1
				numBeams = self.mp.BeamsPerImage
				
				scanDir, xPosStartVals, dx = self._EstimatePPStartValsFromMirrorPar(self._cams[i])
				x0=xPosStartVals[0] # in pixel
				confWidth=dx*1.5 # dx*1.5 # in pixel
				
				imgSize = (self._cams[i].getFrameSize() - N.array([1, 1])).tolist()
				
				zProjType='avg'
				yProjType='max'
				
				print "  StartFolder: " + StartFolder
				print "  Data Folder: " + DataFolder
				print "  Filename: " + filename
				
				print "  Planes: " + str(numPlanes) + ", Imgs/Plane: " + str(numPos) + ", Holos: " + str(numHolos) + ", Beams/Img: " + str(numBeams)
				print "  ScanDir: " + scanDir + ", StartVals: " + str(xPosStartVals) + ", dx: " + str(dx)
				
				print "  ImgSize: " + str(imgSize)
				
							
				pp = Imaging.ConfocalMiserbPP(StartFolder, False, DataFolder = DataFolder, filename=filename)
				print "PP Object Created"
				
				pp.init_PP(imgSize, numPlanes, numPos, numHolos, numBeams, scanDir, \
						xPosStartVals, x0, dx, confWidth)
				
				pp.doPlots = False
				
				print "Start PP"
				pp.StartPP()
				
				pp.CompOffsetFromSlope(dx)	
				
				
				#The slope, mask, etc. needs to be computed with the actual measurement parameters
				#Hack: Use the ComputeMaskIndividually()-function of the pp-class to compute the mask
				if self.mp.sampleOrientation == "vertical":
					self.mp.dxPP[i] = N.max( N.abs((N.asarray(self.mp.mirrorPos_vert[1]) - N.asarray(self.mp.mirrorPos_vert[0])))/float(self.mp.BeamsPerImage*mp2.ImgsPerPlane)/self._cams[0].magnification )
				else:
					self.mp.dxPP[i] = N.max( N.abs((N.asarray(self.mp.mirrorPos_hor[1]) - N.asarray(self.mp.mirrorPos_hor[0])))/float(self.mp.BeamsPerImage*mp2.ImgsPerPlane)/self._cams[0].magnification )
				
				pp.dx = N.array([self.mp.dxPP[i]])
				pp.confWidth = 1.5*self.mp.dxPP[i]
				self.mp.confWidth[i] = pp.confWidth
				
				
				#Take the Offset from this calibration measurement
				#BUT: Error if scanDir = 'Up' as then the LAST image (the one with the lowest px number!)
				#     is not equal for Calibration and Measurement
				#     This needs to be compensated here:
				#     First compute the maxPos of the FIRST image (the one with the lowest px number!)
				#     and then subtract the expected shift due to the measurement from it
				if scanDir == 'up':
					self.mp.x0PP[i] = pp.x0 + (self.mp.ImgsPerPlane-1)*dx - (mp2.ImgsPerPlane-1)*self.mp.dxPP[i]
				else:
					self.mp.x0PP[i] = pp.x0
				pp.x0 = self.mp.x0PP[i]
				
				
				pp.maxPositions = N.zeros([1, mp2.ImgsPerPlane, self.mp.BeamsPerImage])
				pp.numPos = mp2.ImgsPerPlane
				
				pp.ComputeMaskIndividually()
				self.mp.mask[i] = pp.mask
				
				self.mp.corrFactor[i] = pp.CompensateGaussMaskSummation()
								
				#Hack: If scanDir = 'up', flip the mask array
				if pp.scanDir == 'up':
					self.mp.mask[i] = self.mp.mask[i][:,::-1,:]
					
				print "pp.x0 = " + str(pp.x0)
				print "self.mp.x0PP[i] = " + str(self.mp.x0PP[i])
		
		#Restore original meas parameters
		self.mp.timer_numberOfReruns = mp2.timer_numberOfReruns	# only one measurement
		self.mp.timer_secondsBetweenReruns = mp2.timer_secondsBetweenReruns 
		self.mp.timerActive = mp2.timerActive
		self.mp.positionSteps = mp2.positionSteps	# image only one plane!
		self.mp.ImgsPerPlane = mp2.ImgsPerPlane	#take the predefined number of images for calib purposes
		self.mp.mirrorSteps = self.mp.BeamsPerImage*self.mp.ImgsPerPlane
		self.mp.path = mp2.path
		
		
		#send signal to measure-Fcts() that the Calibration has finished
		#remember to manually set it back to False if manually calibrating!! 
		if self.mp.OTF_Confocal:
			self.mp.OTFC_CalibDone = True
		
		print "Duration of Calib Procedure [s]: " + str(T.clock() - stime )
		


	def _EstimatePPStartValsFromMirrorPar(self, cam):
		"""
		Estimate the Start Positions for the Confocal On-the-fly Calibration Procedures
		Distinguishes between horizontal and vertical sample Orientations
		Requirements:
			* CoordinateToChannel Mapping of the Mirror must fit to the Camera Magnification
			* Offset of the Mirror must be set correctly, so that 0um correponds tp pixel 520 in full frame
		"""
		
		if self.mp.sampleOrientation == 'vertical':
			ScanCoordStateA = self.mp.mirrorPos_vert[0][1]
			ScanCoordStateE = self.mp.mirrorPos_vert[1][1] 
			
			if ScanCoordStateE > ScanCoordStateA:
				scanDir = "up"
				StartPos = ScanCoordStateE
			else: 
				scanDir = "down"
				StartPos = ScanCoordStateA
				
			StartVal = 520 - (StartPos - self._mirror.lateralCenterPosition[1])/float(cam.magnification[0])
			StartVal = StartVal - cam.region[0] #Correct for framesize
			
			#In case we have more than one beam position per image
			XStartVals = StartVal+N.arange(self.mp.BeamsPerImage)*abs(ScanCoordStateA-ScanCoordStateE)/float(cam.magnification[0]*self.mp.BeamsPerImage)
			
			#slope
			#Compute slope in pixels out of scanrange and ImgsPerPlane, etc.
			#Assume same magnification for both cameras and sample orientations
			dx = N.max( N.abs((N.asarray(self.mp.mirrorPos_vert[1]) - N.asarray(self.mp.mirrorPos_vert[0])))/float(self.mp.BeamsPerImage*self.mp.ImgsPerPlane)/self._cams[0].magnification )
			
		else: #horizontal sammple orientation
 			ScanCoordStateA = self.mp.mirrorPos_hor[0][0]
			ScanCoordStateE = self.mp.mirrorPos_hor[1][0] 
			
			if ScanCoordStateE > ScanCoordStateA:
				scanDir = "down"
				StartPos = ScanCoordStateA
			else: 
				scanDir = "up"
				StartPos = ScanCoordStateE
				
			StartVal = 520 + (StartPos - self._mirror.lateralCenterPosition[0])/float(cam.magnification[0])
			StartVal = StartVal - cam.region[0] #Correct for framesize
			
			#In case we have more than one beam position per image
			XStartVals = StartVal+N.arange(self.mp.BeamsPerImage)*abs(ScanCoordStateA-ScanCoordStateE)/float(cam.magnification[0]*self.mp.BeamsPerImage)
			
			dx = N.max( N.abs((N.asarray(self.mp.mirrorPos_hor[1]) - N.asarray(self.mp.mirrorPos_hor[0])))/float(self.mp.BeamsPerImage*self.mp.ImgsPerPlane)/self._cams[0].magnification )
			
		return scanDir, XStartVals, dx

###################################################################################################################################################

	
	def measure(self, timer_numberOfReruns = 0, timer_secondsBetweenReruns = 300, path = ""):
		"""block the gui and stop all functions which could harm the process
			of measurement"""
			
		"""	
		thread.start_new_thread(self._measure, (TsExp,confocal, average, positions,positionSteps, mirrorPos,\
			BeamsPerImage, ImgsPerPlane, LaserPowers, LaserColors, Holos ,\
			timer_numberOfReruns, timer_secondsBetweenReruns,\
			path))	
		"""
		
		"""
		if self.mp.OTF_Confocal:
			self.measureCalibrationConfPP()
			#this only initiates the Calibration
			#we need to poll for the termination of the CalibProcedure in the _measure- Function!!
			#Polling here causes wxEvent Deadlock!!
			#Polling in_measure-Fct also causes Deadlock!!
		"""
		
		threading.Thread( target=self._measure, \
			args=(timer_numberOfReruns, timer_secondsBetweenReruns, path)).start()
			
			
	def _measure(self, timer_numberOfReruns, timer_secondsBetweenReruns, path_par):
		
		"""
		#before starting with measurement procedure poll for the termination
		#of the OTF_Confocal Calibreation procedure
		while self.mp.OTF_Confocal and not self.mp.OTFC_CalibDone:
				T.sleep(0.05)
		self.mp.OTFC_CalibDone = False
		"""
		"""
		if self.mp.OTF_Confocal:
			self.measureCalibrationConfPP()		
			
		#before starting with measurement procedure poll for the termination
		#of the OTF_Confocal Calibreation procedure
		while self.mp.OTF_Confocal and not self.mp.OTFC_CalibDone:
				T.sleep(0.05)
		self.mp.OTFC_CalibDone = False
		"""
		
		""" --- Set parameters that won't change during measurement --- """
		
		#just in case we gave a path ith the current measurement us this one
		if path_par == "":
			self.mp.path			= self.path
		else:
			self.mp.path			= path_par
		
		# --- Timer Parameters --- 
		self.mp.timer_numberOfReruns = timer_numberOfReruns	# No. of repetitions scheduled
		self.mp.timer_numberOfRuns = 0						# Number of runs already passed
		self.mp.timer_secondsBetweenReruns = timer_secondsBetweenReruns		#Time between repetitions
		
		# --- Hardware Parameters ---
		#Do this for compatibility with PSims version of camera assignment
		TsExp = []
		numSamples = []
		for i in range(len(self.mp.CameraOn)):
			if self.mp.CameraOn[i]:
				TsExp.append(self.mp.TsExp[i])
				numSamples.append(self.mp.TsExp[i]*self.sampleRate) #just in case we have changed the samplerate meanwhile
			else:
				TsExp.append(0)
				numSamples.append(0)
				
		if not len(TsExp):
			print "Please select a Camera. Abort Measurement..."
			return
				
		#Do this for compatibility with PSims _aotfCtrl()
		LaserPowers = [[]]	#2D array for later compatibility with multiple holograms with different power settings
		LaserColors = []
		for i in range(len(self.mp.LaserOn)):
			if self.mp.LaserOn[i]:
				LaserPowers[0].append(self.mp.LaserPowers[i])
				LaserColors.append(self.mp.LaserColors[i])
		
		if not len(LaserColors):
			print "Please select a Laser Line. Abort Measurement..."
			return
		
		
		self.hideAndDisableGuiForMeasurement()
		
		
		
		""" --- Start measurement loop --- """
		
		# Wait while measurement is running, proceed only if no measurement active
		# Thread also blocked if scheduled measurements are pending
		while self.mp.timerActive or self.mp.measurementActive:
			T.sleep(0.5)
			
		if self.mp.timer_numberOfReruns > 0:
			self.setTimer_Active(True)
	
		
		# Loop over scheduled measuremnts
		while (self.mp.timer_numberOfRuns <= \
				self.mp.timer_numberOfReruns):
			
			
			while (self.mp.measurementActive or \
				((T.time() < self.mp.timer_timeOfNextMeasurement) and
				not self.mp.abortMeasurement)):
				
				self.mp.timer_timeToNextMeasurement = \
					self.mp.timer_timeOfNextMeasurement - T.time()
				T.sleep(0.5)	# poll in 0.5sec steps for start of next measurement
			
			
			#Abort Measurement if requested
			if self.mp.abortMeasurement:
				self.mp.abortMeasurement = False
				self.showAndEnableGuiAfterMeasurement()
				self.setTimer_Active(False)
				self.setMeasurementActive(False)
				return
			
			
			t_start = T.clock()
			
			
			""" --- Set parameters that might change during a measurement --- """			
			if self.mp.sampleOrientation == 'vertical':
				mirrorPos = self.mp.mirrorPos_vert
			elif self.mp.sampleOrientation == 'horizontal':
				mirrorPos = self.mp.mirrorPos_hor
			else:
				M.application.log("Invalid sample orientation selected")
			
			#For Debug purposes
			#print self.mp.__dict__
			
			#controllers used during measurement
			#the storCtrl object and analogOutCtrl object are defined at __init__() / open() of the 
			#MiMeasControl directly as members of this class, they won't be reset every measurement cycle
			self.mCtrls.clear()
			#lists of functions to be filled corresponding to the necessary tasks 
			self.mFcts.clear()
			
			
			self.analogOutCtrl.AnalogOutTimes = []
			self.analogOutCtrl.AnalogOutDurations = []			
			
			######################## Set parameters for storage controller ###############################
			self.storeCtrl.fifoNextImageInfo = []
			tStruct = T.localtime()
			dateString = "%4i-" %tStruct.tm_year + "%02i-" %tStruct.tm_mon +\
				"%02i -" %tStruct.tm_mday + \
				" %02ih" %tStruct.tm_hour + "%02imin" %tStruct.tm_min +\
				"%02isec" %tStruct.tm_sec
					
			self.storeCtrl.setSubFolder(dateString)
			self.storeCtrl.setPath(self.mp.path)
			
			
			######################## Start preparation of measurement ###############################
			
			readOutAndExposureOverlapping 	= 1		#readout and exposure \
													#can take place in the same time?
			camsHaveSameExposureTime		= 1
			
			
			if TsExp.count(TsExp[0]) != len(TsExp): #a.count(i) counts the occurences of var i in list a
				camsHaveSameExposureTime = 0
				#cams have different exposureTimes
				#this only affect the measuring process in average(scanning)-mode
			
			
			#self.mFcts.initFuncs.append(self._cb_hideAndDisableGuiForMeasurement)
			self.mFcts.measEndFuncs.append(self._cb_showAndEnableGuiAfterMeasurement)	
			
			"""set cameras to measuring mode, enable cam-triggers,
			add camTriggerControls to the analog Out Controller, checks \
			if it is possible to exposure and readout in the same time and 
			checks if the readout-time is longer than the exposure-time"""
			camExpTimeCompare = None
			for cam in self._cams:
				if cam:
					camIndx = self._cams.index(cam)
					
					if cam.opened and TsExp[camIndx]:
						#if the camera was not selected for measuerement in the MiserbMainGui
						#the TsExp contains the value 0 and the if-query results in false... 
						
						M.application.log("Configure Cam: " + self._camNames[camIndx])
						
						if not camExpTimeCompare or camExpTimeCompare == TsExp[camIndx]:
							camsHaveSameExposureTime	= 1		#why checking twice for same exposure times??
							camExpTimeCompare = TsExp[camIndx]
						else:
							camsHaveSameExposureTime = 0
						
						
						cam.CBReadOutDoneTime = []
						cam.CBReadOutDoneDuration = []
						cam.readOutTimeLast = []
						
						
						#create a camController
						#storeCtrl was defined in the Constructor of MiMeasControl
						camCtrl = self._camCtrl(cam,0,storeFunc = self.storeCtrl.storeImage, camName = self._camNames[camIndx],\
											maxPic=self.mp.mirrorSteps*self.mp.positionSteps, mp=self.mp, camIndex=camIndx)
						self.mCtrls.camCtrls.append(camCtrl)
						self.mFcts.camAcqFuncs.append(camCtrl._cb_camAcqSingleFunc)
						#for each cam one ImageInfo - OutDated since fifoNextImage isn't cleared after Info is extracted...
						#self.mFcts.camNextImageInfoFuncs.append(self.storeCtrl._cb_getNextImagInfo)
						#set the camCtrl callbackFunction which doesnt end after a number of grabbed pictures
						#after the exposure is done it tells the manager to proceed 
						#after readout done it stores the picture
						camTrigCtrl = self._deviceCtrl_analog(cam,mode = "trigger",deviceName = "cam")
						self.mCtrls.camTrigCtrls.append(camTrigCtrl)
						
						self.analogOutCtrl.addAnalogHardware(camTrigCtrl)
						self.mFcts.analogDeviceFuncs.append(camTrigCtrl._cb_change_State)
						#mp.setOldStateFuncs.append(camTrigCtrl._cb_setOld_State)
						self.mFcts.initFuncs.append(camTrigCtrl._cb_init)
						self.mFcts.initFuncs.append(camCtrl._cb_init)
						
						
						#################camsettings
						cam.numFramesQueued = 0
						cam.queueCounter = 0
						
						self.mp.TExpAtStart.append(cam.expTime)
						
						cam.getReadoutTime()
						self.mp.camReadOutTimes.append(cam.readoutTime)
						
						
						if hasattr(cam, 'shutterControl'):	
							"""on some cameras, this activates the output of trigger-Signals"""
							cam.shutterControl(state=1, invert=0)
						
						cam.setExposureTime(TsExp[camIndx])
						
						cam.abort()
						T.sleep(TsExp[camIndx]+cam.readoutTime+0.2)
						
						
						""" After clearing the Queue with cam.abort() manually intialize it again
							by acquiring one frame with Software Trigger. Else the first frame 
							will always miss (i.e. no callback will be called for the first frame in
							the queue)
						cam.setTrigger(waitForTrigger=True, polarity=True, hardwareTrigger = False)
						T.sleep(TsExp[camIndx]+cam.readoutTime+0.2)

						
						
						#manually Trigger 3 Frames after calling QCam_Abort() - just to be on the safe side...
						#serves the purpose of transmitting all cam settings to the camera (in case they are queued in the imgae queue)
						
						for i in range(0,3):
							cam.acquireFrame()
							cam.triggerSoftware()
							T.sleep(TsExp[camIndx]+cam.readoutTime+0.2)
						"""
						
						#Now go for the Hardware Trigger, create a new QueueStructure and Set the right Callback function
						cam.setTrigger(waitForTrigger=True, polarity=True, hardwareTrigger = True)
						T.sleep(TsExp[camIndx]+cam.readoutTime+0.2)
						
						cam.initQueueFrame(numQueues = 5)
						
						cam.MeasurementStarted = True
						
						
						
						#T.sleep(mp.TsExp[camIndx]+cam.readoutTime)
						
						cam.setUserFunctionAfterReadout(camCtrl._camReadOutDoneFuncCB)	#here we set the function
																						#that saves the images as soon as teh readout has finished
						T.sleep(TsExp[camIndx]+cam.readoutTime+0.2)
						
						#if any of these cameras cannot cannot readOutAndExposure on the same time
						#the measureMode has to wait for the readout after exposure 
						readOutAndExposureOverlapping = (readOutAndExposureOverlapping \
														and cam.settings.readOutAndExposureOverlapping)
						
						#cam.setMode(sequentialMode = False)
						
						"""measurement finished => what should be done afterwards to restore normal conditions:"""
						
						#try:
						abortFunc = camCtrl.getAbortFunc()
						self.mFcts.camFuncsForAbort.append(abortFunc)
						#self.measParam.functionsToReStartCamMgrMode.append(abortFunc)
						#except:
							
						#	self.measParam.functionsToReStartCamMgrMode.append((lambda : cam.setTrigger\
							#					(waitForTrigger=False, polarity=False, hardwareTrigger = False)))
						#mp.camFuncsForAbort.append((lambda : cam.setTrigger\
						#	(waitForTrigger=False, polarity=False, hardwareTrigger = False)))
						
						
						
			"""
			Define the number of samples for our Analog-Output Arrays
			It corresponds to the number of samples corresponding to the longest exposure time
			PLUS 1 (needed to jump to the start position of the first beam position of the next image 
					in confocal mode - No effect in Scanning Mode) 
			"""
			self.mp.camReadOutTimesMax = N.array(self.mp.camReadOutTimes).max()
			
			if self.mp.confocal:
				# Use last sample to jump to startPosition of next iteration
				self.analogOutCtrl.setNumberOfSamples(max(numSamples) + 1)
				print "NumSamples: " + str(numSamples)
				print "max(numSamples) + 1: " + str(max(numSamples) + 1)
			else:
				self.analogOutCtrl.setNumberOfSamples(max(numSamples))
				print "NumSamples: " + str(numSamples)
				print "max(numSamples): " + str(max(numSamples))
			
			
			#one ImageInfo for both cams is enough!!
			self.mFcts.camNextImageInfoFuncs.append(self.storeCtrl._cb_getNextImagInfo)
			
			
			
			""" CGK: Call task.setTiming with the right sample rate and no of tasks before
				starting the measurement
				BUT: call with the total number of samples, not only the ones planned for CamExposure
				Finite: Call not necessary: setTiming will be called each time task.setData is called -> see DataIO.py"""
			#self.mFcts.initFuncs.append(self.analogOutCtrl._cb_prepareAnalogOut)
			#self.analogOutCtrl.prepareAnalogOut()
			
			
			""" Set the Stage (the Positioner), check if it is a digital or a analog Stage, 
				set the start and end positions, the number of movement steps, 
				if it is a analog stage, set a connection to the analogOutController,
				give the function for settings the informations to the global
				setup status storage """
			if self._stage:
				if self._stage.opened:
					if self._stageType == "analog":
						self.mCtrls.stageCtrl = self._deviceCtrl_analog\
						(self._stage,StateA=self.mp.positions[0],\
						StateE=self.mp.positions[1],\
						anzSteps=self.mp.positionSteps,\
						deviceName = "stage", mode = "confocal")
						
						self.analogOutCtrl.addAnalogHardware(self.mCtrls.stageCtrl)
						"""these functions are executed during measurement"""
						#mp.stageFuncs.append(mp.stageCtrl._cb_change_State)
						#mp.setOldStateFuncs.append(mp.stageCtrl._cb_setOld_State)
					
					elif self._stageType == "digital":
						self.mCtrls.stageCtrl = self._stageCtrl_digital\
						(self._stage,StateA=self.mp.positions[0]\
						,StateE=self.mp.positions[1],\
						anzSteps=self.mp.positionSteps,\
						deviceName = "stage", mode = "confocal")
						"""these functions are executed during measurement"""
						#mp.stageFuncs.append(mp.stageCtrl._cb_change_State)
						#mp.setOldStateFuncs.append(mp.stageCtrl._cb_setOld_State)
						
				self.mCtrls.stageCtrl.defineSetInfoFunc(self.setInfo)
				self.mFcts.initFuncs.append(self.mCtrls.stageCtrl._cb_initPos)
				self.mFcts.camFuncsForAbort.append(self.mCtrls.stageCtrl.StageEndMeasurement)
			
			"""Problem: wenn scanning und confocal mode ausgewaehlt sind
			momentan wird average nur ausgefuehrt wenn confocal nicht ausgewaehlt
			ist"""
			if self._mirror:
				if self._mirror.opened:
					if self._mirrorType == "analog":
						if self.mp.confocal:
							self.mCtrls.mirrCtrl  = self._deviceCtrl_analog\
								(self._mirror,StateA=mirrorPos[0],\
								StateE=mirrorPos[1],\
								TotalSteps=self.mp.mirrorSteps,\
								BeamsPerImage = self.mp.BeamsPerImage,\
								ImgsPerPlane = self.mp.ImgsPerPlane,\
								deviceName = "mirror", \
								mode = "confocal",
								leadTime = self.confocalLeadTime)
							self.analogOutCtrl.addAnalogHardware(self.mCtrls.mirrCtrl)
							self.mCtrls.mirrCtrl.defineSetInfoFunc(self.setInfo)
							self.mFcts.initFuncs.append(self.mCtrls.mirrCtrl._cb_initPos)
						elif self.mp.average:
							self.mCtrls.mirrCtrl  = self._deviceCtrl_analog\
								(self._mirror,StateA=mirrorPos[0],\
								StateE=mirrorPos[1],\
								TotalSteps=self.mp.mirrorSteps,\
								BeamsPerImage = self.mp.BeamsPerImage,\
								ImgsPerPlane = self.mp.ImgsPerPlane,\
								deviceName = "mirror", \
								mode = "scanning", leadTime = self.averageLeadTime)
							self.analogOutCtrl.addAnalogHardware(self.mCtrls.mirrCtrl)
							self.mCtrls.mirrCtrl.defineSetInfoFunc(self.setInfo)
							self.mFcts.initFuncs.append(self.mCtrls.mirrCtrl._cb_initPos)
							
						#mp.mirrorFuncs.append(mp.mirrCtrl._cb_change_State)
						#mp.setOldStateFuncs.append(mp.mirrCtrl._cb_setOld_State)
						
						
			if self._aotf:
				if self._aotf.opened:
					self.mCtrls.aotfCtrl = self._aotfCtrl(self._aotf,\
							laserPowers = LaserPowers,\
							laserColors = LaserColors)
	
					if self._aotfType == "nidaq":
						self.analogOutCtrl.addAnalogHardware(self.mCtrls.aotfCtrl)
						
						
					""""elif self._aotfType == "rs232":
						pass"""
					self.mFcts.aotfFuncs.append(self.mCtrls.aotfCtrl._cb_change_State)
					#mp.setOldStateFuncs.append(mp.aotfCtrl._cb_setOld_State)
					
					#mp.initFuncs.append(self.analogOutCtrl._cb_init)
					self.mCtrls.aotfCtrl.defineSetInfoFunc(self.setInfo)
			"""camFuncs.append(self.analogOutCtrl._cb_analogOut)"""
			
			
			########################################################################
			""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
			########################################################################
	
			self.mFcts.analogOutFuncs.append(self.analogOutCtrl._cb_analogOut)
			
			if readOutAndExposureOverlapping:
				self.mFcts.analogOutFuncs.append(self.waitReadOut)
			else:
				self.mFcts.camAcqFuncs.append(self.waitReadOut)
			
			self.mFcts.analogOutFuncs.extend(self.mFcts.camNextImageInfoFuncs)
			self.mFcts.analogOutFuncs.append(self._cb_SynchronizeTriggerWithCam)
			#first calculate the data, and acquire Frames, then output the data
			
			self.setMeasurementActive(True)
			
			#self.CBmirror = CallBackManager(threads = funcs)
			#############################################################
			""""""""""""""""""""""""""""""""""""""""""""""""""""""""""""
			############################################################
			if camsHaveSameExposureTime or self.mp.confocal:
				if self.mCtrls.stageCtrl and self.mCtrls.aotfCtrl:
					
					#mp.camAcqFuncs.extend(mp.aotfFuncs)
					#mp.stageFuncs.extend(mp.mirrorFuncs)
					self.mFcts.camAcqFuncs.extend([\
									#it doesnt matter for which camTrigger the state is set, 
									#because there is only one trigger Port for all cameras!
									#So all camTrigCtrls output the same array on the same Port
									self.mCtrls.camTrigCtrls[0]._cb_change_State,\
									self.mCtrls.mirrCtrl._cb_setState])
					self.CBanalog	= CallBackManager(\
								threads = [[self.mCtrls.mirrCtrl._cb_nextState],self.mFcts.camAcqFuncs,self.mFcts.analogOutFuncs])

					#TODO: Test mirrCtrl during stage-State
					self.CBstage	= CallBackManager(\
								threads = [[self.mCtrls.stageCtrl._cb_nextState, self.mCtrls.mirrCtrl._cb_initPos],[self.mCtrls.stageCtrl._cb_setState],[self.CBanalog._cb_start]])
					
					self.CBmain 	= CallBackManager(\
						threads = [self.mFcts.initFuncs,[self.mCtrls.aotfCtrl._cb_change_State, self.analogOutCtrl._cb_prepareAnalogOut],\
								[self.CBstage._cb_start],[self.measEnd]])
					
					"""someone pushed the abortMeasurement-Button, while preparing for measurement?
						If so, don't start the measurement"""
					if not self.mp.abortMeasurement:
						self.mp.t_start_meas = T.clock()
						
						self.CBmain.start()
						
						self.mp.functionsToStopMeasurement = \
							[self.CBanalog.stop,\
							self.CBstage.stop,
							self.CBmain.stop]
					
					else:
						self.mp.abortMeasurement = False
						self.showAndEnableGuiAfterMeasurement()
						self.setTimer_Active(False)
						self.setMeasurementActive(False)
						return
				
				else:	
					print "Please turn on AOTF and Sample Stage and restart program. Measurement aborted!"
					self.mp.abortMeasurement = False
					self.showAndEnableGuiAfterMeasurement()
					self.setTimer_Active(False)
					self.setMeasurementActive(False)
					return
				#############cams doesnt have same exposure time => sequential measurement 
				############# NOT SUPPORTED YET ##################
			else:
				#if len(mp.TsExp) == len(mp.camCtrls) and mp.TsExp.count(mp.TsExp[0])>1:
				"""exposure Times of the cameras is not equal, there will be only
				one exposure at a time!...
				this is only in average-mode neccessary"""
				
				"""as part  of a quick and dirty solution the following code assumes, that the first 2 cameras in the mi._cams-list
					are used for the measurement. They don't take into account a third or fourth... camera. 
					Actually this part won't function correct, if more than the first two cameras take are set to take part in 
					the measurement
					A solution can be, to use the Texp in the array mp.TsExp. If the submitted exposureTime of a camera is 0, the 
					camera does not take part in the measurment and must be excluded from the measurement"""
					#for Texp in mp.TsExp:
				
				for i in range(len(self.mCtrls.camCtrls)):
					self.mFcts.camsAcqFuncs.append([self.mCtrls.camCtrls[i].\
						_cb_camAcqSingleFunc])
				
				#array which deactivates the HardwareTrigger if no picture should be made
				camsControlTrigger = []
				for i in range(len(self.mCtrls.camCtrls)):
					
					camsControlTrigger.append([\
						self.mCtrls.camCtrls[i]._cb_camSetTriggerHardware])
					
					for j in range(len(self.mCtrls.camCtrls)):
						if i != j:
							camsControlTrigger[i].append(\
								self.mCtrls.camCtrls[j]._cb_camSetTriggerSoftware)
				
					#da aktuell nach der Messung die Stage verschoben wird, ist es
					#und dies laenger dauert als ein Readout einer Kamera ist es aktuell
					#nicht notwendig auf den Fall ruecksicht zu nehmen, wenn
					#die Readout-Zeit einer Kamera laenger ist als beide Exposure-Zeiten zusammen
					#falls jedoch die Stage-Verschiebung optimiert wird, 
					#kann hier bei extrem kurzen Belichtungszeiten ein Problem entstehen 
					"""prepare the array of the different exposureTimes for the 
						different cameras"""
					self.mFcts.setExpFuncs.append(\
						self.analogOutCtrl.getCBFunc_setNumberOfSamples(\
							self.mp.numSamples[i]))
					
				camsControlTrigger = [[self.mCtrls.camCtrls[0]._cb_camSetTriggerHardware, self.mCtrls.camCtrls[1]._cb_camSetTriggerSoftware],\
							[self.mCtrls.camCtrls[0]._cb_camSetTriggerSoftware,self.mCtrls.camCtrls[1]._cb_camSetTriggerHardware]]
							
				self.mFcts.camsControlSpeed	= [[self.mCtrls.camCtrls[1]._cb_camSetExposureShort, self.mCtrls.camCtrls[0]._cb_camSetExposureNorm],\
							[self.mCtrls.camCtrls[1]._cb_camSetExposureNorm,self.mCtrls.camCtrls[0]._cb_camSetExposureShort]]
				
				
				"""each entry in setExpFuncs corresponds to one laserColor!!!"""
				if self.mCtrls.stageCtrl and self.mCtrls.aotfCtrl:
					threads = [[self.mCtrls.mirrCtrl._cb_nextState]]
					
					for i in range(2):
					
						threads.append([self.mFcts.setExpFuncs[i]])
						threads.extend([[\
									self.mCtrls.camTrigCtrls[i]._cb_setState,\
									self.mCtrls.aotfCtrl._cb_setState,\
									self.mCtrls.stageCtrl._cb_setState,\
									self.mCtrls.mirrCtrl._cb_setState\
										]])
						
				
						threads.extend([self.mFcts.camsControlSpeed[i]])
						threads.extend([self.mFcts.camsAcqFuncs[i]])
						threads.append([self.analogOutCtrl._cb_analogOut,self.waitReadOut,self.mFcts.camNextImageInfoFuncs[i]])
				
					
						
					self.CBanalog	= CallBackManager(\
								threads = threads)
				#	self.CBmirror	= CallBackManager(\
					#			threads = [[mp.mirrCtrl._cb_nextState],[self.CBanalog._cb_start]])
					self.CBstage	= CallBackManager(\
								threads = [[self.mCtrls.stageCtrl._cb_nextState],[self.CBanalog._cb_start]])
					
					self.CBmain 	= CallBackManager(\
						threads = [self.mFcts.initFuncs,[self.mCtrls.aotfCtrl._cb_change_State],\
								[self.CBstage._cb_start],[self.measEnd]])
					
					
					if not self.mp.abortMeasurement:
						self.CBmain.start()
						
						self.mp.functionsToStopMeasurement = \
							[self.CBanalog.stop,\
							self.CBstage.stop,
							self.CBmain.stop]
					
					else:
						self.mp.abortMeasurement = False
						self.showAndEnableGuiAfterMeasurement()
						self.setTimer_Active(False)	
						self.setMeasurementActive(False)
						return
					
					
					
			self.mp.timer_numberOfRuns += 1
			self.mp.timer_timeOfNextMeasurement = T.time() + \
				self.mp.timer_secondsBetweenReruns
			print "Time for _measure - Fct. [s]: " + str(T.clock() - t_start)
			
			
		#While loop of timer repetititions ended
		self.mp.timer_numberOfRuns = 0
		if self.mp.timerActive:
			self.showAndEnableGuiAfterMeasurement()
			self.setTimer_Active(False)	
			
		"""
			except:
				print "Exception raised: ", sys.exc_info()
		"""	
			

###################################################################################################################################################
		
	
M.application = GUIElements.MicPyWxApplication( \
	shellPos = (2135,425), \
	shellSize = (700,500))

daq = nidaqDLL()
gui = M.application


def bioMiserb():
	cams = []
	
	Qim = QImagExiAqua()
	Qim.initDriver()
	
	cams.append(Qim.initCam(cameraSerialNumber = 27161,expTime=0.01,\
		region=[0, 1040, 0, 1392], binning=(1, 1),\
		flipped=(False, False), sequentialMode=True))
	cams.append(Qim.initCam(cameraSerialNumber = 27162,expTime=0.01,\
		region=[0, 1040, 0, 1392], binning=(1, 1),\
		flipped=(False, True), sequentialMode=True))
	
	
	try:
		pfcam = PF_DS1_80(Settings.Cameras.SoliosMil.BioMiserb,\
			expTime = 100e-3, region = [0, 1023, 0, 1023], \
			binning = (1, 1), flipped = (False, False), maxValue = 4095, \
			sequentialMode = True)
		cams.append(pfcam)
	except:
		pass
	
	for cam in cams:
		#no triggerPort yet defined
		if cam:
			cam.triggerAcq = [0,'None']
			#cam.magnification = N.array([0.3225e-6,0.3225e-6])
	
	galvoPos = Positioners.AnalogPositioner(daq, \
	Settings.Positioners.AnalogPositioner.BioMiserb.Newport_FSM300, scopeWindow = None)
	galvoPos.calibrationVoltages = 	N.array([[1.0, -1.0],[1.0, -1.0]])
		
		
	
	rotator = Positioners.MotionController(0, M.Settings.Positioners.\
		MotionController.BioMiserb, scopeWindow=None)
	
	
	merc = Mercury_C863_DCMotionController(Settings.Positioners.BioMiserb.Mercury_C863_DCMotionController)
	
	aotf = AOTFncCtrl(settings = Devices.Laser.BioMiserb.AOTFncCtrl )
	
	path="D:\\Data\\"+T.strftime("%Y-%m-%d",T.gmtime())
	if not os.path.isdir(path):
		os.mkdir(path)
		
	os.chdir(path)
	
	mi = MiMeasControl(gui, Qim=Qim, cams = cams,camNames = ["27161","27162","photon focus"], mirror = galvoPos, \
					mirrorType = "analog",stage = merc, stageType = "digital",aotf = aotf, daq = daq,\
					rotator = rotator, path = path) 
	
	mi.open()
	
	#gui.shellWindow.todoOnClose.append(Qim.ReleaseDriver())
	
	return mi

def labA4():
	from MicroscopyPython.Cameras.AxioCam import AxioCam 
	axioCam = AxioCam(M.Settings.Cameras.AxioCamLabA4, 1e-3, (0,1000,0,1300), \
	(1,1), (False, True), True)

	axioCam.magnification = N.array([250.0e-09, 250.0e-09])
	axioCam.triggerAcq = [0,'ctr']
	cams = [axioCam]
	
	piezoPos = Positioners.AnalogPositioner(daq, \
	Settings.Positioners.AnalogPositioner.LabA4.PJnanoSX400cap)
	
	galvoPos = Positioners.AnalogPositioner(daq, \
	Settings.Positioners.AnalogPositioner.LabA4.GalvoMirror)
	galvoPos.calibrationVoltages = \
		N.array([[-0.15,-0.1,-0.05,0,0.05,0.1,0.15]])
	#gui.galvoPosControl = wxGlade.PositionerControlWindow(galvoPos, \
	#			(1910,380), 'Scan Mirror Positioner')
	
	rotator = Positioners.MotionController(0, M.Settings.Positioners.\
			MotionController.LabA4, scopeWindow=None)
	laserUnit = LaserUnit(daq, Settings.Devices.Laser.LabA4)
	mi = MiMeasControl(gui, cams = cams, camNames = ["AxioCam"],mirror = galvoPos,\
					 stage = piezoPos, stageType = "analog",\
					 rotator = rotator,mirrorType = "analog",\
					 aotf = laserUnit, daq = daq)
	mi.open()
	#mi.openMicPyGui()
	axioCam.setExposureTime(0.5)
	#axioCam.shutterControl(state=1, invert=0)
	
	path="F:\\"+T.strftime("%Y-%m-%d",T.gmtime())
	if not os.path.isdir(path):
		os.mkdir(path)

	return mi,axioCam

#mi,cam  = labA4()

mi = bioMiserb()


mi.openMicPyGui()
#mi.konfktest2()
#cam = mi._cams[1]
gui.mainLoop()