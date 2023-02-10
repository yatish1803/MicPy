#***** QImageExiAqua.py *****

# This file contains the definition of the class QImageExiAqua.py that can be
# used to control cameras with a Qimag driver.

# python libraries:
from MicroscopyPython.Cameras import Camera
from MicroscopyPython.Core import info, warning

import ctypes as C
import numpy as N
import time as T
from MicroscopyPython.Definitions import Cameras as CameraDefinitions
from MicroscopyPython.Settings import Cameras as CameraSettings
#multicameraSupport is added
#_QImagExiAquaCam is the cameraClass for Camera,
#it is managed by QImagExiAqua which loads the dll and the driver
#the purpose is to have the possibility to use several cameras, controlled
#by the same driver with several cameraManagers

class _QImagExiAquaCam(Camera):
	
	def __init__(self,cameraID,dll, \
		expTime = 10e-3, region = [0, 1040, 0, 1392], 
		binning = (1, 1), flipped = (False, False), \
		sequentialMode = True):
		"""
		@param sequentialMode: if mode is not sequentialMode,
		camera is in queue-mode, which means, that on
		acquireFrame queues a frame, which is taken on the next
		image trigger (software, hardware, cameraIntern)
		and returns immediately 
		"""
		
		#For Debug Purposes Only!!
		self._Verbose = False
		
		self.queueCounter = 0
		self.numFramesQueued = 0
		
		Camera.__init__(self)
		self.defs = CameraDefinitions.QImagExiAqua
		self.settings = CameraSettings.QImagExiAqua.BioMiserb
		self.dll = dll
		self.cameraID = cameraID
		
		self.expTime = expTime
		self.region = N.asarray(region)
		self.cameraRegion = self.region
		
		self.binning = N.asarray(binning)
		self.flipped = flipped
		self.sequentialMode = sequentialMode
		self.chipSize = self.defs.chipSize
		
		self.TriggerType = 0
		self.SoftTriggerCounter = 0
		
		self.height = region[1]-region[0]
		self.width = region[3]-region[2]
		self._framewidth = self.width
		self._frameheight = self.height
		self.camHandle = C.c_voidp()

		"""buffer twiced for testing purposes"""
		self.buffer = N.zeros((self.chipSize[0]*self.chipSize[1]*2),dtype = N.int16)
		"""qcam_frame used to store the images during sequential acquisition
			mode"""
		self.qcam_Frame = self.defs.QCam_Frame()
		self.qcam_Frame.pBuffer = self.buffer.__array_interface__['data'][0]
		
		#bufferSize in bytes, so 2*Byte (uint16) 
		self.qcam_Frame.bufferSize = self.buffer.size*2
		
		"""qcam_frame array used during continuous acquisition mode,
			they are initialized in initQueueFrame"""
		self._qcam_queueFrame = 0
		self._qcam_queueFrameNum = 0
		self._queueBuffer = 0
		self._queueFrameIndex = 0
		#self._queueCallBackUserDefFkt = 0
		#functionpointer that can be overwritten by external functions 
		self._cbFktOnExposureFinished = 0
		self._cbFktOnReadoutFinished = 0
		
		"""create a functionPointer to _queueCallBack function, 
			that can be executed by the camera. 
			the pointer is passed to the camera when queuing a frame.
			First define the function type of the callback function passed to the QImaging DLL
			Make sure it is not garbage collected by defining it as object variable
			instead of defining it as local variable within the __init__ - function""" 
		self._qcam_asyncCallbackType = C.WINFUNCTYPE(C.c_voidp,C.c_voidp,\
								C.c_ulong, C.c_ulong,C.c_ulong)
		self.__queueCallBack = self._qcam_asyncCallbackType\
			(self._queueCallBack)
		
		self.camSettings = self.defs.QCam_Settings()
		self.camSettings.size = C.sizeof(self.camSettings)
		
		self._sizeInBytes = C.c_ulong()
		self._errOutput = [] #for debugging, error codes see dll-header
		
		
		self.readoutTime = self.defs.readOutTime

		#to monitor readout when queing a frame, callback after exposure
		#and readout are necessary
		#self._callBackFlag = self.defs.QCam_qcCallbackFlags.\
		#						qcCallbackReadOutAndExposureDone
		
		self._callBackFlag = self.defs.QCam_qcCallbackFlags.\
								qcCallbackReadoutDone

		
		"""flags to monitor the state of the cam and to coordinate its actions"""
		#monitoring readoutState
		self.readOut = False
		self.readOutTimer	= 0.0
		self.readOutTimeLast = []
		#monitoring acquisitionState	
		self.acquisitionReady = False
		
		#take settings form Settings.py
		self.magnification = self.settings.magnification
		
		# For test purposes only
		self.MeasurementStarted = False
		
		
		#Test readouttime and duration
		self.CBReadOutDoneTime = []
		self.CBReadOutDoneDuration = []
		

	def getReadoutTime(self):
		"""sets a self.readOutTime
		as long no method for acquiring the readoutTime is realised, 
		a dummy value is set"""
		return self.readoutTime
	
	def _queueCallBack(self,userPtr,_queueFrameIndex,errcode,flags):
		""" this function is executed after readout and exposure, depending on
			the flag set during queueFrame and defined during setting the user defined
			CallBackFunctions"""
		
		#if self.MeasurementStarted and self._Verbose:
		#if self.TriggerType != self.defs.qcTriggerFreerun:
		#	print "In cam._queueCallBack with flag ", str(flags), ", Trigger Type: ", str(self.TriggerType)
			
		if flags == self.defs.QCam_qcCallbackFlags.qcCallbackReadoutDone.value:
			#readoutFinished
			
			t_start = T.clock()
			self.CBReadOutDoneTime.append(t_start)
			
			self.readOutTimeLast.append(T.clock() - self.readOutTimer)
			
			self.queueCounter += 1
			self.buffer = self._queueBuffer[_queueFrameIndex].copy()
			#frame never needed
			#self.frame 	= (self.buffer.copy())[0:self._framewidth*self._frameheight:]\
			#				.reshape((self._frameheight, self._framewidth))
			
			self.acquisitionReady = True
			#cbFktOnReadoutFinished = userPtr
			#if (cbFktOnReadoutFinished):	 
			#	cbFktOnReadoutFinished(self._queueBuffer[_queueFrameIndex],\
			#					(self._frameheight, self._framewidth))
			if (self._cbFktOnReadoutFinished):
							self._cbFktOnReadoutFinished()
							
			#Synchronisation von Frame und Frame-Info nicht zwingend gegeben
			
			
			self.readOut = False
			
			self.CBReadOutDoneDuration.append(T.clock()-t_start)
				
			return
		
		elif flags == self.defs.QCam_qcCallbackFlags.qcCallbackExposeDone.value:
			#exposureFinished
			#=> readout is started
			self.readOut = True
			self.readOutTimer = T.clock()
			
			if self._cbFktOnExposureFinished:
				self._cbFktOnExposureFinished()
			
			return
			

	def setUserDefinedCBFktOnReadOutFinished(self,fktPointer):
		"""defines a CBFkt which is executed after ReadOut"""
		self._cbFktOnReadoutFinished = fktPointer
		#self.__queueCallBack = self._qcam_asyncCallbackType\
		#	(self._queueCallBack)

	def setUserDefinedCBFktOnExposureFinished(self,fktPointer):
		"""defines a CBFkt which is executed after Exposure"""
		self._cbFktOnExposureFinished = fktPointer
		#self.__queueCallBack = self._qcam_asyncCallbackType\
		#	(self._queueCallBack)
		
	def setUserFunctionAfterReadout(self, fktPointer):
		"""defines a CBFkt which is executed after ReadOut"""
		self._cbFktOnReadoutFinished = fktPointer
		#self.__queueCallBack = self._qcam_asyncCallbackType\
		#	(self._queueCallBack)
		
	
	def setCallBackFlags(self, ExpDone = True, ReadOutDone = True):
		"""activates the callback on special events. In Continous-Mode
			a callback on ReadOutFinished is necessary for setting the 
			acqusitionReady-Flag"""
		_callBackFlag = 0
		if ReadOutDone:
			_callBackFlag += self.defs.QCam_qcCallbackFlags.qcCallbackReadoutDone.value
		if ExpDone:
			_callBackFlag += self.defs.QCam_qcCallbackFlags.qcCallbackExposeDone.value
			
		
		self._callBackFlag = _callBackFlag
		
	def initQueueFrame(self,numQueues = 3):
		"""initializes the queueBuffer - Array, used to store the images
			in queue-Mode. Every queued Frame can be stored to a different
			memory-address!!
			this works as a self-made ring-buffer for images
			the array-entries are QCam_Frames, a structure that is required
			by the camera
			
			@param numQueues: size of the ring-buffer"""
		
		self.MeasurementStarted = False
		
		self._queueBuffer = None
		self._qcam_queueFrame = None
		
		self._queueBuffer = N.zeros((numQueues,\
									self.chipSize[0]*self.chipSize[1]*2)\
									,dtype = N.int16)
		#self._queueBuffer 	= self.buffer
		self._qcam_queueFrameNum = numQueues
		self._qcam_queueFrame = [[]]
		self._qcam_queueFrame[0] = self.defs.QCam_Frame()
		self._qcam_queueFrame[0].pBuffer = self._queueBuffer[0].\
			__array_interface__['data'][0]
		self._qcam_queueFrame[0].bufferSize = self._queueBuffer[0].size*2
		
		for i in range(1,numQueues):
			self._qcam_queueFrame.append(self.defs.QCam_Frame())
			self._qcam_queueFrame[i].pBuffer = self._queueBuffer[i].\
			__array_interface__['data'][0]
			self._qcam_queueFrame[i].bufferSize = self._queueBuffer[i].size*2
			
		self._queueFrameIndex = 0
		
	def queueFrame(self):
		"""
		queues one Frame which is going to be acquired on the next triggering
		event, if the camera is ready.
		Triggering events can be a Software Trigger, a Hardware Trigger or a 
		camera internal Trigger (freerun mode)!
		for a faster framerate queue more than 1 frame in a row,
		it will expose the next frame parallel to the readout of the last frame
		"""
		
		#if self.TriggerType != self.defs.qcTriggerFreerun and self._Verbose:
		#	print "Frame No. ", str(self._queueFrameIndex), " queued"  
		
		self._errOutput = []
		# Duration of self.dll.QCam_QueueFrame: ca. 15ms
		# If error / no acquisition acquired: duration 0ms
		self._errOutput.append(\
		self.dll.QCam_QueueFrame(self.camHandle,C.byref(self._qcam_queueFrame\
			[self._queueFrameIndex]),self.__queueCallBack,\
			self._callBackFlag ,0,\
			C.c_long(self._queueFrameIndex))
		)
		
		for item in self._errOutput:
			if item != self.defs.qerrSuccess and self._Verbose:
				print "Error in queueFrame(): " + str(item)
		
		self._queueFrameIndex+=1
		self.numFramesQueued += 1
		if (self._queueFrameIndex < self._qcam_queueFrameNum):
			return
		
		self._queueFrameIndex = 0
	
	def setTrigger(self, waitForTrigger=True, polarity=False,\
			hardwareTrigger = False):
		""" Sets the trigger that starts an acquisition. 
		It also aborts all current grabs as well as queued grabs and its 
		callbacks immediately 
		
		@param waitForTrigger: if set True, camera uses external \
			trigger signal.If False, the camera Internal Trigger is used 
		@type waitForTrigger: Boolean
		
		@param hardwareTrigger: if hardwareTrigger is True, the Camera waits 
		for an Hardware Trigger from an external device. If False, 
		the camera is Triggered via a Software Trigger by "triggerSoftware" 
		"""
		
		if waitForTrigger:
			#
			
			if hardwareTrigger:
				self.setTriggerHardware(polarity = polarity)
			else:
				self.setTriggerSoftware()
		else:
			#self.setStreaming(False)
			self.setTriggerFreerun()
		#self.setStreaming(True)
		
	def setTriggerSoftware(self):
		#self.queueFrame()
		self._errOutput = []
		self._errOutput.append(\
		self._setParam32(self.defs.Param32.qprmTriggerType,\
						 self.defs.qcTriggerSoftware)\
		)
		self.SoftTriggerCounter = 0
		self.TriggerType = self.defs.qcTriggerSoftware
		
	def setTriggerHardware(self,polarity = False):
		self._errOutput = []
		#self.queueFrame()
		if polarity:
			self._errOutput.append(\
				self._setParam32(self.defs.Param32.qprmTriggerType,\
						 self.defs.qcTriggerEdgeHi))
			self.TriggerType = self.defs.qcTriggerEdgeHi
		else:
			self._errOutput.append(\
				self._setParam32(self.defs.Param32.qprmTriggerType,\
						 self.defs.qcTriggerEdgeLow))
			self.TriggerType = self.defs.qcTriggerEdgeLow
			
		
		
	def setTriggerFreerun(self):
		self._errOutput = []
		self._errOutput.append(\
		self._setParam32(self.defs.Param32.qprmTriggerType,\
						 self.defs.qcTriggerFreerun)\
		)
		self.TriggerType = self.defs.qcTriggerFreerun
		
	def getTriggerType(self):
		self.TriggerType = self._getParam32(self.defs.Param32.qprmTriggerType)
		return self.TriggerType
		

	def triggerSoftware(self):
		self._errOutput = []
		self._errOutput.append(\
		self.dll.QCam_Trigger(self.camHandle)\
		)
		self.SoftTriggerCounter += 1
		for item in self._errOutput:
			if item != self.defs.qerrSuccess and self._Verbose:
				print "Error in triggerSoftware(): " + str(item)
		
		
	def abortCurrentAcquisition(self):
		""" """
		self.dll.QCam_Abort(self.camHandle)
		if self._Verbose:
			print 'Current acquisition aborted'
	
	def abort(self):
		""" abort after Readout, but only if readout and exposure callbacks
			are set Aborts any pending frame grabs as well as clearing
			the frame and settings queues."""
			
		"""check if readout is monitored, and if wait for it to finish"""		
		"""if  self._callBackFlag.value == self.defs.QCam_qcCallbackFlags.qcCallbackReadoutDone.value \
			or self._callBackFlag.value == self.defs.QCam_qcCallbackFlags.qcCallbackReadOutAndExposureDone.value:
			while self.readOut:
				T.sleep(0.01)
		"""
		self.dll.QCam_Abort(self.camHandle)
		if self._Verbose:
			print 'Acquisition aborted'
		
	
	def acquireFrame(self):
		"""initiates the acquiring of one frame, 
			if the cam is in sequential mode, a single Grab is performed
			immediately and stored in self.buffer. The complete acquistion
			including readout are performed in this function and so the
			execution of this function takes the time to readout and exposure.
			
			If the cam is not in the sequentialMode, but in "queue-mode" or
			continous mode, the readout of one exposure is queued in a 
			queue and is performed after all other queued frames are acquired
			and by the next trigger! Please wait for acuqisitionReady to
			readout the frame. Readout is done in an Callback-Function after
			the readout of the camera-chip. 
			
			the Sequential mode showed instability, especially with a lot of 
			gui windows opened.
			"""
		
		#self._errOutput = []
		#self.acquiring = True
		#if self.sequentialMode:
			
		#	self.qcam_Frame.pBuffer = self.buffer.__array_interface__['data'][0]
			
		#	self._errOutput.append(self.dll.QCam_GrabFrame\
		#		(self.camHandle,		C.byref(self.qcam_Frame)))
		#	
		#	self.buffer = self.buffer.copy()
		#	self.acquisitionReady = True
		#else:
		self.queueFrame()
		#self.acquiring = False
		return 0
	



	def _getData(self):
		return (self.buffer.copy())[0:self._framewidth*self._frameheight:]\
			.reshape((self._frameheight, self._framewidth))
	
	def checkAcquisitionReady(self):
		if self.acquisitionReady:
			self.acquisitionReady = False
			return True
		return False
	
	def close(self):
		if self.opened == True:
			self.dll.QCam_CloseCamera(self.camHandle)
			self.opened = False					
		return
	

	def open(self):
	
		if self.opened == True:
			return 0
		
		self._errOutput = []
		self._errOutput.append(self.dll.\
			QCam_OpenCamera(self.cameraID,C.byref(self.camHandle)))
		
		self._errOutput.append(
			self._setParam32(self.defs.Param32.qprmReadoutSpeed,\
			 self.settings.readOutSpeed))
		
		if not(self._errOutput[0]):
			self.opened = True
					#imageFormat to 16bitMono
			self._setParam32(self.defs.Param32.qprmImageFormat, \
							 self.defs.ImageFormat.qfmtMono16)	 
			self.setParams(self.expTime, self.region, self.binning, \
							self.sequentialMode)
		
		
		self.initQueueFrame(numQueues = 5)
		self.setStreaming(True)
		
		return 0
		
	def setParams(self, expTime, region, binning, sequentialMode):
		#self._setParam64(qprm64Exposure,expTime*1000,)
		"""@param expTime: exposureTime in seconds as float"""
		self.setExposureTime(expTime)
		self.setBinning(binning)
		self.setAOI(region)
		self.sequentialMode = sequentialMode
		return   
		
	#	def queueSettings(self,
	
	def setExposureTime(self,expTime):
		"""expTime in nano-seconds"""
		self._setParam64(self.defs.Param64.qprm64Exposure\
						 ,int(expTime*1000000000))
		self.expTime = self._getParam64\
			(self.defs.Param64.qprm64Exposure)/1000000000.0
	
	def setAOI(self,region):
		
		self._setParam32(self.defs.Param32.qprmRoiX,\
						 region[2]/self.binning[0])
		self._setParam32(self.defs.Param32.qprmRoiY,\
						 region[0]/self.binning[1])
		self._setParam32(self.defs.Param32.qprmRoiWidth,\
						 (region[3] - region[2])/self.binning[0])
		self._setParam32(self.defs.Param32.qprmRoiHeight,\
						 (region[1] - region[0])/self.binning[1])
		
		self.width = region[3] - region[2]
		self.height= region[1] - region[0]
		
		self.region  = N.asarray(region)
		self.cameraRegion = N.asarray(region)
		self._framewidth  = self._getParam32(self.defs.Param32.qprmRoiWidth)
		self._frameheight = self._getParam32(self.defs.Param32.qprmRoiHeight)
		
		#Estimate ReadOut Time (see Measurements from 25.03, in OneNote File)
		self.estimateReadOutTime()
		
	
	def setAOINoValueSafe(self,region):
		"""set the AOI without changing self.cameraRegion or self.region, 
			gives the possibility to lower the cycle-time with a fast readout
			for a dummy trigger reaction without picture acquisition.
			As a trigger cannot easily ignored this might be useful to at least
			make the reaction/busy-time after a trigger very short"""
		self._setParam32(self.defs.Param32.qprmRoiX,\
						 region[2]/self.binning[0])
		self._setParam32(self.defs.Param32.qprmRoiY,\
						 region[0]/self.binning[1])
		self._setParam32(self.defs.Param32.qprmRoiWidth,\
						 (region[3] - region[2])/self.binning[0])
		self._setParam32(self.defs.Param32.qprmRoiHeight,\
						 (region[1] - region[0])/self.binning[1])
		
		
	def estimateReadOutTime(self):
		#Use max estimation from 1/MicPy-FrameRate for Cam27161 with running GUI. Cam in continuous mode
		#Data from 25.03.2011
		self.readoutTime = ( 0.0681*self.height + 25.5)*1E-3 + self.defs.readOutTimeBuffer 
		info("Estimated ReadOut time [ms]: " + str(self.readoutTime*1E3))
		
		
	def setBinning(self,binning):
		#vertical and horizontal binning is not supported
		
		#binningOld = self._getParam32\
		#   (self.defs.Param32.qprmBinning,)
		self._setParam32(self.defs.Param32.qprmBinning,binning[0])
		self._setParam32(self.defs.Param32.qprmBinning,binning[1])
		
		#binFak = float(binningOld)/binning[0]
		self.binning[0] = self._getParam32(self.defs.Param32.qprmBinning)
		#self.binning[1] = self._getParam32(qprmBinning,)
		self.binning[1] = self.binning[0]
		
		if binning[0] != self.binning[0]:
			warning("binning-mode not supported")
			
		self._framewidth  = self._getParam32(self.defs.Param32.qprmRoiWidth)
		self._frameheight = self._getParam32(self.defs.Param32.qprmRoiHeight)	
		#self.setAOI([int(self.region[0]*binFak),int(self.region[1]*binFak),\
		#int(self.region[2]*binFak),int(self.region[3]*binFak)])
	
	def getExposureTime(self):
		"""returns expTime in us"""
		self.expTime = self._getParam64\
			(self.defs.Param64.qprm64Exposure)/1000000000.0
		return self.expTime 
	
	
	
	def _getExposureTimeSettingsMinAndMax(self):
		"""Get ExpsureTimeSettings min and max ([/ns])"""
		umin = C.c_uint64()
		umax = C.c_uint64()
		self.camSettings.size = C.sizeof(self.camSettings)
		self.dll.QCam_ReadDefaultSettings(self.camHandle,\
						C.byref(self.camSettings))
		if (self.dll.QCam_IsRangeTable64(C.byref(self.camSettings),\
						self.defs.Param32.qprm64Exposure) == \
							self.defs.Param32.qerrSuccess):
			self.dll.QCam_GetParam64Min(C.byref(self.camSettings), \
						self.defs.Param32.qprm64Exposure, C.byref(umin))
			self.dll.QCam_GetParam64Max(C.byref(self.camSettings), \
						self.defs.Param32.qprm64Exposure, C.byref(umax))
		return int(umin.value), int(umax.value)
	
	def setMode(self,sequentialMode = True):
		""" changes between normal sequentialMode and faster Continuous Mode,
			once the Continuous Mode is started, several settings cannot be change
			until it is stopped again
			use stopContMode and startContMode for stop and start it manually"""
			
		self.sequentialMode = sequentialMode
		#reset buffer!, could have been changed on the activation of the trigger
		#mode!
		#if self.sequentialMode:
		#	self.qcam_Frame.pBuffer = self.buffer.__array_interface__['data'][0]
		#else:
		#	self.setCallBackFlags()
		self.abort()
		self.setStreaming(True)
			
			
	def setStreaming(self, state):
		"""@param state: True or False, 
			streaming has to be on to queue Frames"""
		return self.dll.QCam_SetStreaming\
				(self.camHandle,int(state))
		
	
	def _getParam32(self,QCam_Param):
		self._errOutput = []
		value32 = C.c_uint32()
		self._errOutput.append(self.dll.QCam_ReadSettingsFromCam\
					  (self.camHandle, C.byref(self.camSettings)))
		self._errOutput.append(self.dll.QCam_GetParam(C.byref(self.camSettings),\
											 QCam_Param,C.byref(value32)))
		
		for item in self._errOutput:
			if item != self.defs.qerrSuccess and self._Verbose:
				print "Error in _getParam32(): " + str(item)
		
		return int(value32.value)
		
	def _setParam32(self, QCam_Param,value):
		if self._Verbose:
			OldVal = self._getParam32(QCam_Param)
			print "Set Param32() with Parameter: ", str(QCam_Param), " , Value: ", str(value), " (Old Value: ", str(OldVal) ," )" 
		
		self._errOutput = []
		value32 = C.c_uint32(value)
		self._errOutput.append(self.dll.QCam_ReadSettingsFromCam\
					  (self.camHandle, C.byref(self.camSettings)))
		self._errOutput.append(self.dll.QCam_SetParam\
					  (C.byref(self.camSettings),QCam_Param,value32))
		self._errOutput.append(self.dll.QCam_SendSettingsToCam\
					  (self.camHandle,C.byref(self.camSettings)))
		
		for item in self._errOutput:
			if item != self.defs.qerrSuccess and self._Verbose:
				print "Error in _setParam32(): " + str(item)
				
		if self._Verbose:
			val = self._getParam32(QCam_Param)
			print "Param32() ended with Parameter: ", str(QCam_Param), " , Value: ", str(val), " set"
	
	def _getParam64(self, QCam_Param64):		
		self._errOutput = []
		value64 = C.c_uint64()
		self._errOutput.append(self.dll.QCam_ReadSettingsFromCam\
					  (self.camHandle, C.byref(self.camSettings)))
		self._errOutput.append(self.dll.QCam_GetParam64\
					  (C.byref(self.camSettings),QCam_Param64,C.byref(value64)))
	
		for item in self._errOutput:
			if item != self.defs.qerrSuccess and self._Verbose:
				print "Error in _getParam64(): " + str(item)
	
		return int(value64.value)
	
	def _setParam64(self, QCam_Param64,value):
		if self._Verbose:
			OldVal = self._getParam64(QCam_Param64)
			print "Set Param64() with Parameter: ", str(QCam_Param64), " , Value: ", str(value), " (Old Value: ", str(OldVal) ," )"
		
		self._errOutput = []
		value64 = C.c_uint64(value)
		self._errOutput.append(self.dll.QCam_ReadSettingsFromCam\
					  (self.camHandle, C.byref(self.camSettings)))
		self._errOutput.append(self.dll.QCam_SetParam64\
					  (C.byref(self.camSettings),QCam_Param64,value64))
		self._errOutput.append(self.dll.QCam_SendSettingsToCam\
					  (self.camHandle,C.byref(self.camSettings)))
		
		for item in self._errOutput:
			if item != self.defs.qerrSuccess and self._Verbose:
				print "Error in _setParam64(): " + str(item)
		
		if self._Verbose:
			val = self._getParam64(QCam_Param64)
			print "Param64() ended with Parameter: ", str(QCam_Param64), " , Value: ", str(val), " set"
	
	def _getInfo(self,QCam_Info):
		"""Returns information about the camera based on the parameter used"""
		info = C.c_ulong()
		self._errOutput = []
		self._errOutput.append(self.dll.QCam_GetInfo\
					  (self.camHandle,QCam_Info,C.byref(info)))
		
		for item in self._errOutput:
			if item != self.defs.qerrSuccess and self._Verbose:
				print "Error in _getInfo(): " + str(item)
		
		return info.value


class QImagExiAqua():
	def __init__(self):
		
		self._defs = CameraDefinitions.QImagExiAqua
		self._dllPath = CameraSettings.QImagExiAqua.BioMiserb.dllpath
		
		#self._camHandles = C.c_voidp()
						
		self._camSettings = self._defs.QCam_Settings()
		self._camSettings.size = C.sizeof(self._camSettings)
	
		self._dll = C.windll.LoadLibrary(self._dllPath)
		
		self._camList = []
		self._camListLen = 0
		
		self._errOutput = [] #for debugging, error codes see dll-header
		self._cameras = []
		self._unusedCameras = []

		self.DriverInitialized = False

	def reset(self):
		pass
	
	def getCamListandCamListLen(self):
		camList = (self._defs.QCam_CamListItem*10)()   #works with 10 cameras
		camListLen = C.c_ulong(len(camList))
		self._dll.QCam_ListCameras(camList,C.byref(camListLen))
		return camList, camListLen
	
	def initDriver(self):
		self._dll.QCam_LoadDriver()
		self._camList, self._camListLen = self.getCamListandCamListLen()
		self._unusedCameras = range(int(self._camListLen.value))
		self.DriverInitialized = True

	def initCam(self, cameraSerialNumber = 0, expTime = 10e-3,\
				region = [0, 1040, 0, 1392], binning = (1, 1), \
				flipped = (False, False), \
				sequentialMode = True):
		"""inits one cam, and returns a cam-object, 
		it is possible to choose a Camera with its SerialNumber""" 
		
		if len(self._unusedCameras): 
			if cameraSerialNumber == 0:
				camNum = self._unusedCameras[0]
				self._unusedCameras.remove(camNum)
				self._cameras.append(_QImagExiAquaCam(\
					self._camList[camNum].cameraID,\
					self._dll, expTime, region , binning , flipped, \
					sequentialMode))
				return self._cameras[len(self._cameras)-1]
			else:
				for camNum in self._unusedCameras:
					if int(self._camList[camNum].uniqueID) \
							== cameraSerialNumber:
						self._unusedCameras.remove(camNum)
						self._cameras.append(_QImagExiAquaCam(\
						self._camList[camNum].cameraID,\
						self._dll, expTime, region , binning , flipped, \
						sequentialMode))
						return self._cameras[len(self._cameras)-1]
				return 0
		else:
			return 0
		
	def ReleaseDriver(self):
		self._dll.QCam_ReleaseDriver()
		self.DriverInitialized = False