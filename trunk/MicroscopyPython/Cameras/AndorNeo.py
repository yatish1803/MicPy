import numpy as N
import pylab as P
import ctypes as C
from time import sleep, clock
import threading
import os

from MicroscopyPython import Definitions, Settings
from MicroscopyPython.Cameras import Camera
from MicroscopyPython.Core import info, warning


class AndorNeo(Camera):
	"""Class that represents an Andor Neo camera
	
	Objects of this class can be used to communicate with a camera
	that uses the atcore.dll driver (Andor SDK3). The methods open() and
	close() have to be called before and after use. The pixel
	data will be located in the member frame. After opening the
	camera for the first time, the chip size can be found in the
	member chipSize.
	
	Notes Cris:
	This Class is strongly leaned on the AxioCam and on the AndorClara classes!	
	"""
	
	def __init__(self, settings, expTime = 50e-3, \
		region = (1, 2160, 1, 2560), binning = (1, 1), \
		flipped = (False, False), sequentialMode = True):
		"""Constructor.
		
		@param settings: Settings class in L{Settings}"""
	
	
		Camera.__init__(self)
		
		self.settings = settings
		self.definitions = Definitions.Cameras.AndorNeo
		
		self.camHandle = C.c_int(-1)
		self.sysHandle = C.c_int(self.definitions.defs['AT_HANDLE_SYSTEM'])
			
		self.chipSize = self.definitions.chipSize
		
		self.magnification = self.settings.magnification
			
		self.expTime = expTime
		self.region = N.asarray(region)
		self.binning = N.asarray(binning)
		self.sequentialMode = sequentialMode
		self.flipped = flipped
		
		self.maxValue = 2**16 # check and change according to bitDepth
		
		self.acqStarted = False 
		
		#camera specific parameters, to be read after open()
		self.shutteringMode		= None
		self.pixelEncoding 		= None
		self.pixelReadOutRate	= None
		self.preAmpGain			= None
		self.bitDepth			= None #16 or 11 bit?
		
		self.triggerMode		= None
		self.overlap			= None #readout and exposure overlapped?
		self.cycleMode			= None #fixed or continuous?
		self.frameCount			= None
		
		self.maxTransferRate	= None
		self.frameRate			= None
		
		self.targetTemperature  = settings.targetTemperature
		self.sensorTemperature	= None
		self.coolingState		= None
		self.fanSpeed			= None
		
		self.buffer				= None
		self.frame				= None
		
		#values needed for proper buffer and frame handling
		self.imgw 				= None 	#image width
		self.imgh 				= None 	#image height
		self.imgs 				= None 	#image strides
		self.bpp 				= None 	#bytes per pixel
		self.imgsb 				= None 	#size of image in bytes
		self.padbytes 			= None 	#number of padding bytes added to each row in 
										#data stream  (see _setBuffer)
		
		#some parameters for seriesAcquisition
		self.maxSeriesSize =  4E9;	#4GB
		self.numBuffers = 0
		self.currentBuffer = 0
		self.seriesAcquisitionTimes = []
		
		try:
			self.dll = C.windll.LoadLibrary(settings.dllPath)
		except OSError:
			self.dll = None
			warning('Camera: dll could not be opened')
		
	
	def _errCheck(self, returnValue):
		"""Processes the return value of a called camera method. If 
		an error occurs, the error code is translated to its 
		description.
		
		@param returnValue: Return value of a camera method.
		@type returnValue: C.c_long""" 
		if returnValue == 0:
			return
		
		raise EnvironmentError, \
            self.definitions.errorCodes[ \
			returnValue]

		
	def open(self):
		"""	Initializes the library and opens the camera specified in the settings file"""
		
		if self.opened:
			warning('AndorNeo: Warning, ' + \
				'trying to open an open camera')
			return
		
		
		"""
		Initialise library:
		It is important to be in the dll base directory when initializing
		the library. This directory must contain all dll's of the Andor SDK3
		After initialisation we can get back to our working directory
		"""
		cwd = os.getcwd()
		os.chdir(self.settings.dllParentPath)
		self._errCheck(self.dll.AT_InitialiseLibrary())
		os.chdir(cwd)
		
		""" Check number of attached cameras """
		numCams = C.c_int(-1)
		wstr = C.c_wchar_p('Device Count')
		try:
			self._errCheck(self.dll.AT_GetInt(self.sysHandle, wstr, C.byref(numCams)))
			if numCams.value < 3: #the first 2 cameras are only SimCams!!
				raise EnvironmentError, 'No cameras detected'
		except EnvironmentError:
			warning("Andor Neo warning: No camera found camera -> return!")
			return
		
		""" Open Camera """
		try:
			self._errCheck(self.dll.AT_Open(self.settings.camIndex, C.byref(self.camHandle)))
			if self.camHandle.value == self.definitions.defs['AT_HANDLE_UNINITIALISED']:
				raise EnvironmentError, 'Error getting camera handle: AT_HANDLE_UNINITIALISED'
		except EnvironmentError:
			warning("Andor Neo warning: Error opening camera -> return!")
			return
		
		
		
		#set some parameters
		self.setTargetTemperature(self.targetTemperature)
		self.setSensorCooling(True)
		self.setFanSpeed(self.settings.fanSpeed)
		self.setShutteringMode(self.settings.shutteringMode)
		self.setExposureTime(self.expTime)
		self.setBinning(self.binning)
		self.setPreAmpGain(3) #set default to 16bit acquisition
		
		#get camera state and display in log Window
		self.getCameraState(True)
			
		self.opened = True
		
		
	def close(self):
		""" Close the camera and uninitialize the library """
		
		if not self.opened:
			warning('AndorNeo: Warning, ' + \
				'trying to close non-open camera')
			return
		
		if self.acqStarted:
			self.abortCurrentAcquisition()
			
		self._errCheck(self.dll.AT_Close(self.camHandle))
		self._errCheck(self.dll.AT_FinaliseLibrary())
		
		self.opened = False
		
	
	def getMaxNoOfFramesAcqSeries(self):
		return self.maxSeriesSize/self.imgsb 
		
		
	def startAcquisition(self):
		""" Start acquisition and queue first buffer.
			Ment to be used together with waitForAcquisition() and checkAcquisitionReady()
			for queueing only one buffer and requeuing it as soon as frame is ready
		"""
		self._queueBuffer(self.buffer, self.imgsb)
		self._command(self.camHandle, "Acquisition Start")
		self.acqStarted = True
		
		
	def startAcquisitionSeries(self, numOfFrames):
		""" Queue all buffers needed for acquiring a series of images and start
			acquisition.
			Only works if less than 4GB of buffers are acquired.
			
			Ment to be used together with waitForAcquisitionSeries() and 
			checkAcquisitionSeriesReady()
			
			 @param numOfFrames: 	number of frames to be  acquired
			 @type numOfFrames:		int 
		"""
		
		if numOfFrames*self.imgsb > self.maxSeriesSize:
			warning('Andor Neo WARNING: Trying to acquire too many frames: ' + \
						str(numOfFrames) + '. Currently supported: ' + \
						str(N.floor(self.maxSeriesSize/self.imgsb)))
			return False
		
		#allocate memory for my buffers
		self.bufferSeries = N.zeros((numOfFrames, self.buffer.shape[0]), \
								dtype=self.buffer.dtype)
		
		for it in range(numOfFrames):
			self.bufferSeries[it] = self.buffer.copy()
			self._queueBuffer(self.bufferSeries[it], self.imgsb)
		
		self.numBuffers = numOfFrames
		self.currentBuffer = 0
		
		#reset acquisition times
		self.seriesAcquisitionTimes = []
				
		self._command(self.camHandle, "Acquisition Start")
		self.acqStarted = True
		
		return True
		
		
	def abortCurrentAcquisition(self):
		"""Instantly aborts the current acquisition."""
		self._command(self.camHandle, "Acquisition Stop")
		self._flush()
		self.acqStarted = False
		
		
	def acquireFrame(self):
		"""Start acquisition of a single frame.
		
		This method will start the acquisition of one frame and is meant
		to be used in sequential camera mode. It will return 
		immediately. The user can check with checkAcquisitionReady() 
		if the acquisition is completed."""
		if not self.opened:
			warning('Andor Neo warning:  ' + \
				'Trying to acquire frame with a non-open camera')
			return
		Camera.acquireFrame(self)
		
		if self.triggerMode == 'Software':
			self.sendSoftwareTrigger()
			
	
	def waitForAcquisition(self):
		"""Wait for frame acquisition with timeout.
		
		This method will call self.checkAcquisitionReady() in an extra thread.
		The timeout will be handled by the SDK function AT_WaitBuffer()"""
		self.waitForAcquisitionThread = WaitForAcquisitionThread(self)
		self.waitForAcquisitionThread.start()
		self.acquisitionReadyEvent.wait()
		self.acquisitionReadyEvent.clear()
	
	
	def waitForAcquisitionSeries(self, timeout = 10E3):
		"""Wait until all frames of a given Acquisition series are ready.
		
		For each single acquisition a timeout will be applied (see timeout in 
		WaitForAcquisitionSeriesThread)
		
		This method will call self.checkAcquisitionSeriesReady() in an extra thread.
		The timeout will be handled by the SDK function AT_WaitBuffer()
		
		@param timeout:		time to wait for each frame to be acquired in !! ms !!
		@type timeout:		float
		"""
		
		self.waitForAcquisitionSeriesThread = WaitForAcquisitionSeriesThread(self, timeout)
		self.waitForAcquisitionSeriesThread.start()
		#self.acquisitionReadyEvent.wait()
		#self.acquisitionReadyEvent.clear()
	
	
	def checkAcquisitionReady(self,timeout = 1000):
		""" Call dll.AT_WaitBuffer() with a given timeout.
		
		If frame was acquired, queue new buffer
		else abort acquisition.
		
		@param timeout: Timeout for AT_WaitBuffer in !!ms!!
		@type timeout:	int"""
		
		bufadr = C.c_longlong(0)
		bufsize = C.c_uint(0)
		
		self.acquisitionFailed = bool( self.dll.AT_WaitBuffer(self.camHandle, \
							C.byref(bufadr), C.byref(bufsize), C.c_int(timeout)) )
		
		if not self.acquisitionFailed:
			self.setAcquisitionTime()
			self._queueBuffer(self.buffer, self.imgsb)
			self.acquisitionReadyEvent.set()		
		else:
			if self.acqStarted:
				self.abortCurrentAcquisition()
				info('Andor Neo info: Acquisition aborted, ran into timeout waiting for buffer...')
			self.acquisitionReadyEvent.set()
		
		
	def checkAcquisitionSeriesReady(self, timeout = 1000):
		""" Call dll.AT_WaitBuffer() with a given timeout.
		
		If frame was acquired, check whether it fits to the expected buffer and		
		increase bufferCounter
		
		@param timeout: Timeout for AT_WaitBuffer in ms. It should be larger than
						the time to acquire one frame in a measurement procedure.
		@type timeout:	int"""
		
		acqSeriesTimeout = 1.5*timeout*1E-3	#timeout for this function in sec.
											#strongly depends on the number of frames to acquire -> makes no sense here!
		clk = clock()
		
		while self.currentBuffer < self.numBuffers:
			
			bufadr = C.c_longlong(0)
			bufsize = C.c_uint(0)
			
			self.acquisitionFailed = bool( self.dll.AT_WaitBuffer(self.camHandle, \
								C.byref(bufadr), C.byref(bufsize), C.c_int(timeout)) )
			
			if not self.acquisitionFailed:
				if bufadr.value != self.bufferSeries[self.currentBuffer].ctypes.data:
					warning('Andor Neo WARNING: Returned buffer does not correspond to expected one')
					self.abortCurrentAcquisition()
					self.acquisitionReadyEvent.set()
					return
					#raise EnvironmentError('Andor Neo Error: Returned buffer does not correspond to expected one')
				self.seriesAcquisitionTimes.append(clock())
				self.setAcquisitionTime()
				self.currentBuffer += 1
			else:
				if self.acqStarted:
					self.abortCurrentAcquisition()
					info('Andor Neo info: Acquisition aborted, ran into timeout waiting for buffer...')
				self.acquisitionReadyEvent.set()
				return
		
		"""
		if (clock()-clk) > acqSeriesTimeout:
			warning('Andor Neo WARNING: checkAcquisitionSeriesReady() could not be finished \
						within the timeout!')
		"""
		
		self.acquisitionReadyEvent.set()			
		
	def getCameraState(self, display=False):
		""" Reads a range of camera specific parameters from the camera and displays
			them in the log window if requested
			
			@param display: Flag indicating whether to display params on log window
			@type disply:	Boolean 
		"""
		self.getBinning()
		self.getShutteringMode()
		self.getPixelEncoding()
		self.getPixelReadOutRate()
		self.getPreAmpGain()
		self.getSensorTemperature()
		self.getCoolingState()
		self.getCycleMode()
		self.getTriggerMode()
		self.getFrameCount()
		self.getOverlap()
		self.getMaxTransferRate()
		self.getReadoutTime()
		self.getFrameRateCam()
		
		if display:
			info("AndorNeo info: Camera State\n\t" + \
				 "Binning: " + str(self.binning) + "\n\t" + \
				 "Shuttering Mode: " + self.shutteringMode + "\n\t" + \
				 "Readout Rate: " + self.pixelReadOutRate + "\n\t" + \
				 "PreAmpGain: " + self.preAmpGain + "\n\t" + \
				 "PixelEncoding: " + self.pixelEncoding + "\n\t" + \
				 "CycleMode: " + self.cycleMode + "\n\t" + \
				 "TriggerMode: " + self.triggerMode + "\n\t" + \
				 "FrameCount: " + str(self.frameCount) + "\n\t" + \
				 "Overlap: " + str(self.overlap) + "\n\t" + \
				 "MaxTransferRate: " + str(self.maxTransferRate) + "\n\t" + \
				 "ReadOutTime: " + str(self.readoutTime) + "\n\t" + \
				 "FrameRate: " + str(self.frameRate) + "\n\t" + \
				 "SensorTemperature: " + str(self.sensorTemperature) + "\n\t" +  \
				 "CoolingState: " + self.coolingState)
	
	
	def setExposureTime(self, expTime):
		"""Sets the exposure time.
		
		@param expTime: Exposure time in seconds.
		@type expTime: float
		"""
		self._setFloat(self.camHandle, "ExposureTime", expTime)
		self.getExposureTime()
		
		if expTime != self.expTime:
			warning("!! Andor Neo WARNING: Could not set desired exposure time! \n" + \
						"                Exposure time set to: %0.2f ms !!" %(self.expTime*1E3))
		
	def getExposureTime(self):
		"""Sets the exposure time."""
		self.expTime = self._getFloat(self.camHandle, "ExposureTime")
		return self.expTime
		
	def getReadoutTime(self):
		""" Gets the current readout time from the camera
		and saves it to self.readOutTime (in seconds!)."""
		self.readoutTime = self._getFloat(self.camHandle, "ReadoutTime")
		return self.readoutTime
		
	def setAOI(self, region):
		"""Sets the camera region of interst.
		
		self.region stores [top, bottom, left, right], while Andor Neo 
		needs top, left, width and height seperately.
		@param region: region of interest in pixels
		@type region: 4-tuple Int list or numpy array"""
		if self.acqStarted:
			self.abortCurrentAcquisition()
	
		# adapt image height, image width, top and left pixel
		# in units of superpixel to binning constraints
		# 1 superpixel contains of (binning[0],binning[1]) pixels 
		# Neo SDK need the coordinates in superpixels
		
		self.region = N.asarray(region)

		self.imgt = int(region[0])
		if self.imgt == 0:
			self.imgt = 1
		self.imgl = int(region[2])
		if self.imgl == 0:
			self.imgl = 1
		self.imgh = int(N.floor((region[1]-region[0]+1)/self.binning[0]))
		self.imgw = int(N.floor((region[3]-region[2]+1)/self.binning[1]))
		
		#image flipped?
		if self.frame is not None:
			if self.flipped[0] and self.chipSize[0]>(self.imgh+self.imgt):
				self.imgt = self.chipSize[0]-self.imgh-self.imgt
			if self.flipped[1] and self.chipSize[1]>(self.imgw+self.imgl):
				self.imgl = self.chipSize[1]-self.imgw-self.imgl
		
		
		try:
			self._setInt(self.camHandle, "AOIHeight", self.imgh)
			self._setInt(self.camHandle, "AOIWidth", self.imgw)
			self._setInt(self.camHandle, "AOITop", self.imgt)
			self._setInt(self.camHandle, "AOILeft", self.imgl)
		except:
			warning("Andor Neo warning: cannot set desired region")
		
		self.cameraRegion = self.region.copy()
		self.getReadoutTime()
		self._setBuffer()
		
				
	def getBinning(self):
		"""Gets the binning."""
		binStr = self._getEnumString(self.camHandle, "AOIBinning")
		self.binning = N.array((int(binStr[0]),int(binStr[2])))
		return self.binning
		
	def setBinning(self, binning):
		"""Sets the binning.
		
		@param binning: Binning factor.
		@type binning: Int"""
		if self.acqStarted:
			self.abortCurrentAcquisition()
		
		if len(binning) == 2:
			if binning[0] != binning[1]:
				warning('AndorNeo warning: Different binning' + \
				 'for rows and columns not supported!')
			if not binning[0] in self.definitions.enumAOIBinning:
				warning('AndorNeo warning: Binning parameter not supported!')
				return
			self._setEnumString(self.camHandle, "AOIBinning", \
							self.definitions.enumAOIBinning[binning[0]])
			self.binning = N.array(binning)
		elif len(binning) == 1:
			self._setEnumString(self.camHandle, "AOIBinning", \
							self.definitions.enumAOIBinning[binning[0]])
			self.binning = N.array((binning[0], binning[0]))
		
		self.getReadoutTime()
		self._setBuffer()
		
	
	def getShutteringMode(self):
		"""Gets the shuttering mode."""
		self.shutteringMode = self._getEnumString(self.camHandle, "ElectronicShutteringMode")
		return self.shutteringMode
		
	def setShutteringMode(self, shutMode):
		""" Sets the shuttering mode of the camera
		
		@param shutMode: Shuttering mode
		@type shutMode: String or int 
		"""
		if type(shutMode) is str:
			if not shutMode in self.definitions.enumElectronicShutteringMode.values():
				warning("AndorNeo warning: Shuttering mode not supported")
				return
			self._setEnumString(self.camHandle, "ElectronicShutteringMode", \
							shutMode)
			self.shutteringMode = shutMode
		elif type(shutMode) is int:
			if not shutMode in self.definitions.enumElectronicShutteringMode:
				warning("AndorNeo warning: Shuttering mode not supported")
				return
			self._setEnumString(self.camHandle, "ElectronicShutteringMode", \
							self.definitions.enumElectronicShutteringMode[shutMode])
			self.shutteringMode = self.definitions.enumElectronicShutteringMode[shutMode]
		else:
			raise TypeError, "setShutteringMode() requires string or int argument"
		
		self.getReadoutTime()
		
		
	def getPixelEncoding(self):
		"""Gets the pixel encoding."""
		self.pixelEncoding = self._getEnumString(self.camHandle, "PixelEncoding")
		return self.pixelEncoding
		
	def setPixelEncoding(self, pixEnc):
		""" Sets the pixel encoding (if supported by PreAmpGainControl)
		right now an exception is raised if trying to set a pixel encoding not
		supported by the current PreAmpGainControl
		
		@param pixEnc: pixel encoding mode
		@type pixEnc: String or int 
		"""
		if self.acqStarted:
			self.abortCurrentAcquisition()
		
		if type(pixEnc) is str:
			if not pixEnc in self.definitions.enumPixelEncoding.values():
				warning("AndorNeo warning: Pixel Encoding not supported")
				return
			#TODO check if encoding is compatible with current PreAmpGainControl 
			self._setEnumString(self.camHandle, "PixelEncoding", \
							pixEnc)
			self.pixelEncoding = pixEnc
		elif type(pixEnc) is int:
			if not pixEnc in self.definitions.enumPixelEncoding:
				warning("AndorNeo warning: Pixel Encoding not supported")
				return
			#TODO check if encoding is compatible with current PreAmpGainControl 
			self._setEnumString(self.camHandle, "PixelEncoding", \
							self.definitions.enumPixelEncoding[pixEnc])
			self.pixelEncoding = self.definitions.enumPixelEncoding[pixEnc]
		else:
			raise TypeError, "setPixelEncoding() requires string or int argument"
		
		self.getReadoutTime()
		self._setBuffer()
	
	
	def getPixelReadOutRate(self):
		"""Gets the pixel readout rate."""
		self.pixelReadOutRate = self._getEnumString(self.camHandle, "PixelReadoutRate")
		return self.pixelReadOutRate
		
	def setPixelReadOutRate(self, pixReadRate):
		""" Sets the pixel readout rate
		
		@param pixReadRate: pixel readout rate
		@type pixReadRate: String or int 
		"""
		if type(pixReadRate) is str:
			if not pixReadRate in self.definitions.enumPixelReadOutRate.values():
				warning("AndorNeo warning: Pixel readout rate not supported")
				return
			self._setEnumString(self.camHandle, "PixelReadoutRate", \
							pixReadRate)
			self.pixelReadOutRate = pixReadRate
		elif type(pixReadRate) is int:
			if not pixReadRate in self.definitions.enumPixelReadOutRate:
				warning("AndorNeo warning: Pixel readout rate not supported")
				return
			self._setEnumString(self.camHandle, "PixelReadoutRate", \
							self.definitions.enumPixelReadOutRate[pixReadRate])
			self.pixelReadOutRate = self.definitions.enumPixelReadOutRate[pixReadRate]	
		else:
			raise TypeError, "setPixelReadOutRate() requires string or int argument"
		
		self.getReadoutTime()
		
	
	def getPreAmpGain(self):
		"""Gets the PreAmpGain according to SimplePreAmpGainControl."""
		self.preAmpGain = self._getEnumString(self.camHandle, "SimplePreAmpGainControl")
		return self.preAmpGain
	
	def setPreAmpGain(self, preAmpGainCtrl):
		"""Sets the PreAmpGain according to SimplePreAmpGainControl.
		
		@param preAmpGainCtrl: SimplePreAmpGainControl (11bit -> 2modes or 16bit)
		@type preAmpGainCtrl: String or int 
		"""
		if self.acqStarted:
			self.abortCurrentAcquisition()
		
		if type(preAmpGainCtrl) is str:
			if not preAmpGainCtrl in self.definitions.enumSimplePreAmpGainControl.values():
				warning("AndorNeo warning: PreAmpGain Setting not supported")
				return
			self._setEnumString(self.camHandle, "SimplePreAmpGainControl", \
							preAmpGainCtrl)
			self.preAmpGain = preAmpGainCtrl
		elif type(preAmpGainCtrl) is int:
			if not preAmpGainCtrl in self.definitions.enumSimplePreAmpGainControl:
				warning("AndorNeo warning: PreAmpGain Setting not supported")
				return
			self._setEnumString(self.camHandle, "SimplePreAmpGainControl", \
							self.definitions.enumSimplePreAmpGainControl[preAmpGainCtrl])
			self.preAmpGain = self.definitions.enumSimplePreAmpGainControl[preAmpGainCtrl]
		else:
			raise TypeError, "setPreAmpGain() requires string or int argument"
		
		self.getBitDepth()
		
		#make sure that we have the right pixel encoding
		#_setBuffer() is called in setPixelEncoding()
		if self.bitDepth == 11:
			self.setPixelEncoding("Mono12")
		elif self.bitDepth == 16:
			self.setPixelEncoding("Mono16")
		
	def getBitDepth(self):
		""" Return the bit depth of the current preampgain settings """
		if '16' in self.preAmpGain:
			self.bitDepth = 16  
		elif '11' in self.preAmpGain:
			self.bitDepth = 11
		else:
			raise EnvironmentError, "Could not recognize bit depth"
		self.maxValue = 2**self.bitDepth
		return self.bitDepth
			
	def setTargetTemperature(self, temp):
		""" Set target temperature for sensor cooling
		
		@param temp: target temperature in C 
		@type temp: float
		"""
		self._setFloat(self.camHandle, "TargetSensorTemperature", temp)
		self.targetTemperature = temp		
		
	def getSensorTemperature(self):
		""" Return current sensor temperature """
		self.sensorTemperature = self._getFloat(self.camHandle, "SensorTemperature")
		return self.sensorTemperature
	
	def setSensorCooling(self, flag):
		""" Switch sensor cooling on or off
		
		@param flag: switch cooling on(=true) or off(false)? 
		@type flag: boolean
		"""
		if not isinstance(flag, bool):
			raise TypeError, "setSensorCooling() requires boolean argument"
		self._setBool(self.camHandle, "SensorCooling", flag)
		
	def getCoolingState(self):
		""" Return the  current sensor cooling state """
		self.coolingState = self._getEnumString(self.camHandle, "Temperature Status")
		return self.coolingState
		
	def setFanSpeed(self, speed):
		""" Set fanSpeed of the camera
		
		@param speed: FanSpeed
		@type speed: String ("Off", "Low", "On") or int (0, 1, 2) 
		"""	
		if isinstance(speed, unicode) or isinstance(speed, str):
			speed = str(speed)
			if not speed in self.definitions.enumFanSpeeds.values():
				warning("AndorNeo warning: FanSpeed not supported")
				return
			self._setEnumString(self.camHandle, "FanSpeed", \
							speed)
			self.fanSpeed = speed
		elif type(speed) is int:
			if not speed in self.definitions.enumFanSpeeds:
				warning("AndorNeo warning: FanSpeed not supported")
				return
			self._setEnumString(self.camHandle, "FanSpeed", \
							self.definitions.enumFanSpeeds[speed])
			self.fanSpeed = self.definitions.enumFanSpeeds[speed]
		else:
			raise TypeError, "setFanSpeed() requires string or int argument"
		
	def getFanSpeed(self):
		""" Return the  current fanSpeed
			ATTENTION:  If the camera was forced to turn on the fan automatically
						due to overheating, the wrong (=old) fanSpeed will be returned """
		self.fanSpeed = self._getEnumString(self.camHandle, "FanSpeed")
		return self.fanSpeed
		
	def setTriggerMode(self, trig):
		""" Set trigger mode of the camera
		
		@param trig: Trigger mode
		@type trig: String or int 
		"""		
		if type(trig) is str:
			if not trig in self.definitions.enumTriggerModes.values():
				warning("AndorNeo warning: Trigger Mode not supported")
				return
			self._setEnumString(self.camHandle, "TriggerMode", \
							trig)
			self.triggerMode = trig
		elif type(trig) is int:
			if not trig in self.definitions.enumTriggerModes:
				warning("AndorNeo warning: Trigger Mode not supported")
				return
			self._setEnumString(self.camHandle, "TriggerMode", \
							self.definitions.enumTriggerModes[trig])
			self.triggerMode = self.definitions.enumTriggerModes[trig]
		else:
			raise TypeError, "setTriggerMode() requires string or int argument"
			
	def getTriggerMode(self):
		""" Get trigger mode of the camera"""
		self.triggerMode = self._getEnumString(self.camHandle, "TriggerMode")
		return self.triggerMode
		
	def sendSoftwareTrigger(self):
		""" Sends a software trigger """
		self._command(self.camHandle, "SoftwareTrigger")
		
	
	def setOverlap(self, flag):
		""" Set whether simultaneous exposure and readout is enabled or not
		
		@param flag: switch overlap mode on(=true) or off(false)? 
		@type flag: boolean
		"""
		if not isinstance(flag, bool):
			raise TypeError, "setOverlap() requires boolean argument"
		self._setBool(self.camHandle, "Overlap", flag)
		self.overlap = flag
		
	def getOverlap(self):
		""" Set whether simultaneous exposure and readout is enabled or not """
		self.overlap = self._getBool(self.camHandle, "Overlap")
		return self.overlap
		
	def setCycleMode(self, cm):
		""" Set cycle mode of the camera
		
		@param cm: Cycle mode
		@type cm: String or int 
		"""
		if type(cm) is str:
			if not cm in self.definitions.enumCycleMode.values():
				warning("AndorNeo warning: Cycle Mode not supported")
				return
			self._setEnumString(self.camHandle, "CycleMode", \
							cm)
			self.cycleMode = cm
		elif type(cm) is int:
			if not cm in self.definitions.enumCycleMode:
				warning("AndorNeo warning: Cycle Mode not supported")
				return
			self._setEnumString(self.camHandle, "CycleMode", \
							self.definitions.enumCycleMode[cm])
			self.cycleMode = self.definitions.enumCycleMode[cm]
		else:
			raise TypeError, "setCycleMode() requires string or int argument"
		
	def getCycleMode(self):
		""" Get cycle mode of the camera """
		self.cycleMode = self._getEnumString(self.camHandle, "CycleMode")
		return self.cycleMode
	
	def setFrameCount(self, fc):
		""" Set number of frames to be acquired in cycle mode 'fixed'
		
		@param fc: framecount
		@type fc: int
		"""
		if not self.cycleMode == "Continuous": 
			if not isinstance(fc, int):
				raise TypeError, "setOverlap() requires boolean argument"
			self._setInt(self.camHandle, "FrameCount", fc)
			self.frameCount = fc
		
	def getFrameCount(self):
		""" Get number of frames to be acquired in cycle mode 'fixed' """
		self.frameCount = self._getInt(self.camHandle, "FrameCount")
		return self.frameCount
		
	def getMaxTransferRate(self):
		""" Get the maximal interface (here: camera link) transfer rate 
			for the current image parameters """
		self.maxTransferRate = self._getFloat(self.camHandle, "MaxInterfaceTransferRate")
		return self.maxTransferRate
		
	def setFrameRateCam(self, fr):
		""" Set the frame rate """
		if not isinstance(fr, (int, long, float)):
			raise TypeError, "setFrameRate() requires numerical argument"
		
		try:
			self._setFloat(self.camHandle, "FrameRate", fr)
			self.frameRate = float(fr)
		except EnvironmentError:
			warning('Andor neo warning: FrameRate cannot be set to ' +  str(fr) +  ' Hz!!')
		
	def getFrameRateCam(self):
		""" Get the current frame rate stored in the camera
			Different from self.getFrameRate() which returns the frame rate
			according to the timestamps of the acquired frames"""
		self.frameRate = self._getFloat(self.camHandle, "FrameRate")
		return self.frameRate
	
	def setParams(self, expTime, region, binning, sequentialMode):
		"""Set acquisition parameters and start image aqcuisition.
		
		In continious mode, acquisition of images is started 
		automatically. Method acquireFrame() must not be called.
		@param expTime: exposition time in seconds
		@type expTime: Float
		@param region: region of interest in pixels
		@type region: 4-tuple Int list or numpy array
		@param binning: hardware binning in pixels
		@type binning: 2-tuple Int list or numpy array
		@param sequentialMode: camera mode
		@type sequentialMode: Boolean"""
		
		if not self.opened:
			warning("Andor Neo warning: Trying to access non-open camera -> abort")
			return
		
		if self.acqStarted:
			self.abortCurrentAcquisition()
			
		self.setExposureTime(expTime)
		self.setBinning(binning)
		self.setAOI(region)
		self.setMode(sequentialMode)
				
		if self.overlap:
			self.setFrameRateCam( N.floor(min(1/self.expTime, 1/self.readoutTime, self.getMaxTransferRate())) )
		else:
			self.setFrameRateCam( N.floor(min(1/(self.expTime+self.readoutTime), self.getMaxTransferRate())) )
		self.acquisitionReadyEvent.clear()
		self._setBuffer()
		self.startAcquisition()
	
	
	def getData(self):
		""" returns a copy of the current frame by calling _getData() 
		Note: 	setting a timestamp is not needed as this was
				alreay done in checkAcquisitionReady """
		return self._getData().copy()

	
	def _getData(self):
		"""Provides the right part of the buffer as self.frame and 
		returns a copy.
		If camera runs in sequential mode, the buffer holds exactly
		one frame."""

		self.frame = self._formatFrameRavel(self.buffer) #this could also be done immediately after the acquisition is finished
		
		if self.flipped[0]:
			self.frame = self.frame[-1 : : -1]
		if self.flipped[1]:
			self.frame = self.frame[:, -1 : : -1]
				
		return self.frame #return gives a copy of the array
	
	
	def getDataFromSeries(self, frameNo):
		"""
		Provides the right part of the buffer as self.frame and 
		returns a copy.
		
		If the desired frame was not read yet it returns None!
		
		@param frameNo:	frameNumber to be returned
		@type frameNo:	int		
		"""
		
		if frameNo >= self.currentBuffer:
			return None 
		
		frame = self._formatFrameRavel(self.bufferSeries[frameNo])
		
		if self.flipped[0]:
			frame = frame[-1 : : -1]
		if self.flipped[1]:
			frame = frame[:, -1 : : -1]
			
		return frame.copy()
	
	
	def setMode(self, sequentialMode = True):
		"""Sets the camera mode. If sequentialMode is True, single images are
		acquired. If False, images are acquired continuously.		
		"""
		if sequentialMode:
			self.setCycleMode("Continuous")
			self.setTriggerMode("Software")
		else:
			self.setCycleMode("Continuous")
			self.setTriggerMode("Internal")
		self.sequentialMode = sequentialMode
		
		
		
	"""
	---------------------------- Helper Functions -------------------------------
	"""	
		
	def _getInt(self, hdl, feature):
		""" Wrapper for the AT_GetInt() command
		
		@param hdl: Camera or system handle
		@type hdl: C.c_int
		@param feature: String containing the requested camera feature
		@type feature: string
		"""
		res = C.c_int(-1)
		self._errCheck(self.dll.AT_GetInt(hdl, C.c_wchar_p(feature), C.byref(res)))
		return res.value
	
	def _getFloat(self, hdl, feature):
		""" Wrapper for the AT_GetFloat() command
		
		@param hdl: Camera or system handle
		@type hdl: C.c_int
		@param feature: String containing the requested camera feature
		@type feature: string
		"""
		res = C.c_double(-1)
		self._errCheck(self.dll.AT_GetFloat(hdl, C.c_wchar_p(feature), C.byref(res)))
		return res.value
	
	def _getBool(self, hdl, feature):
		""" Wrapper for the AT_GetBool() command
		
		@param hdl: Camera or system handle
		@type hdl: C.c_int
		@param feature: String containing the requested camera feature
		@type feature: string
		"""
		res = C.c_int(-1)
		self._errCheck(self.dll.AT_GetBool(hdl, C.c_wchar_p(feature), C.byref(res)))
		return res.value
	
	def _getString(self, hdl, feature):
		""" Wrapper for the AT_GetString() command
		
		@param hdl: Camera or system handle
		@type hdl: C.c_int
		@param feature: String containing the requested camera feature
		@type feature: string
		"""
		strlen = 64 #bit
		res = (C.c_wchar*strlen)()
		self._errCheck(self.dll.AT_GetString(hdl, C.c_wchar_p(feature), C.byref(res), strlen))
		return res.value
	
	def _getEnumIndex(self, hdl, feature):
		""" Wrapper for the AT_GetEnumIndex() command
		
		@param hdl: Camera or system handle
		@type hdl: C.c_int
		@param feature: String containing the requested camera feature
		@type feature: string
		"""
		res = C.c_int(-1)
		self._errCheck(self.dll.AT_GetEnumIndex(hdl, C.c_wchar_p(feature), C.byref(res)))
		return res.value
	
	def _getEnumString(self, hdl, feature):
		""" Wrapper for the combination of AT_GetEnumIndex() with subsequent call 
		to AT_GetEnumStringByIndex()
		
		@param hdl: Camera or system handle
		@type hdl: C.c_int
		@param feature: String containing the requested camera feature
		@type feature: string
		"""
		resInd = self._getEnumIndex(hdl, feature)
		strlen = 64 #bit
		resStr = (C.c_wchar*strlen)()
		self._errCheck(self.dll.AT_GetEnumStringByIndex(hdl, C.c_wchar_p(feature), \
						C.c_int(resInd), C.byref(resStr), strlen))
		return resStr.value
	
	
	def _setInt(self, hdl, feature, val):
		""" Wrapper for the AT_SetInt() command
		
		@param hdl: Camera or system handle
		@type hdl: C.c_int
		@param feature: String containing the requested camera feature
		@type feature: string
		@param val: Value to set
		@type val: int
		"""
		assert isinstance(val, int)
		self._errCheck(self.dll.AT_SetInt(hdl, C.c_wchar_p(feature), C.c_int(val)))
		
	def _setFloat(self, hdl, feature, val):
		""" Wrapper for the AT_SetFloat() command
		
		@param hdl: Camera or system handle
		@type hdl: C.c_int
		@param feature: String containing the requested camera feature
		@type feature: string
		@param val: Value to set
		@type val: float
		"""
		assert isinstance(val, float)
		self._errCheck(self.dll.AT_SetFloat(hdl, C.c_wchar_p(feature), C.c_double(val)))	
	
	def _setBool(self, hdl, feature, val):
		""" Wrapper for the AT_SetBool() command
		
		@param hdl: Camera or system handle
		@type hdl: C.c_int
		@param feature: String containing the requested camera feature
		@type feature: string
		@param val: Value to set
		@type val: int (0=False or 1=True), see also definitions.defs
		"""
		assert isinstance(val, int) and (val==1 or val==0)
		self._errCheck(self.dll.AT_SetBool(hdl, C.c_wchar_p(feature), C.c_int(val)))
		
	def _setEnumString(self, hdl, feature, val):
		""" Wrapper for the AT_SetEnumString() command
		
		@param hdl: Camera or system handle
		@type hdl: C.c_int
		@param feature: String containing the requested camera feature
		@type feature: string
		"""
		assert isinstance(val, str)
		self._errCheck(self.dll.AT_SetEnumeratedString(hdl, C.c_wchar_p(feature), C.c_wchar_p(val)))
		
	def _setString(self, hdl, feature, val):
		""" Wrapper for the AT_SetString() command
		
		@param hdl: Camera or system handle
		@type hdl: C.c_int
		@param feature: String containing the requested camera feature
		@type feature: string
		"""
		assert isinstance(val, str)
		self._errCheck(self.dll.AT_SetString(hdl, C.c_wchar_p(feature), C.c_wchar_p(val)))
		
		
	def _command(self, hdl, feature):
		""" Wrapper for the AT_Command() command
		
		@param hdl: Camera or system handle
		@type hdl: C.c_int
		@param feature: String containing the requested camera feature
		@type feature: string
		"""
		self._errCheck(self.dll.AT_Command(hdl, C.c_wchar_p(feature)))
		
		
	def _queueBuffer(self, qbuf, buflen):
		""" Wrapper for the AT_QueueBuffer() command
		
		@param qbuf: buffer to be queued
		@type qbuf: (C.c_ubyte*buflen)()
		@param buflen: length of buffer in bytes
		@type buflen: int
		"""
		self._errCheck(self.dll.AT_QueueBuffer(self.camHandle, \
							qbuf.ctypes.data_as(C.POINTER(C.c_uint8)), C.c_int(buflen)))
		
		
	def _waitBuffer(self, buf, buflen, timeout=1000):
		""" Wrapper for the AT_WaitBuffer() command
		
		@param qbuf: adress of the filled buffer returned by the sdk,
		@type qbuf: (C.c_ubyte)()
		@param buflen: length of buffer in bytes
		@type buflen: C.c_int
		@param timeout: timeout for AT_WaitBuffer command (ms)
		@type timeout: unsigned int 
		"""
		self._errCheck(self.dll.AT_WaitBuffer(self.camHandle, \
							C.byref(buf), C.byref(buflen), C.c_int(timeout)))
		
	def _flush(self):
		""" Wrapper for the AT_Flush() command
		To be called after stopping the acquisition """
		self._errCheck(self.dll.AT_Flush(self.camHandle))
		
	
	def _setBuffer(self):
		"""
		Prepare the buffer for image acquisition
		No packed pixel encoding is supported!
		"""
		
		if self.pixelEncoding == "Mono12Packed":
			raise EnvironmentError, "Pixel encoding 'Mono12Packed' not supported"
		
		self.imgw = self._getInt(self.camHandle, "AOIWidth")
		self.imgh = self._getInt(self.camHandle, "AOIHeight")
		self.imgs = self._getInt(self.camHandle, "AOIStride")
		self.bpp = self._getFloat(self.camHandle, "BytesPerPixel")
	
		self.imgsb = self._getInt(self.camHandle, "ImageSizeBytes")
		
		
		self.padbytes = self.imgs-self.imgw*self.bpp	#number of bytes added by the camera to each row 
										#in order to comply with the camera link transmission standrad
										#see sdk manual p.29 -> delete these number if bytes
										#from the end of each row in order to acquire the image
		
		
		self.buffer = N.zeros(self.imgs*self.imgh, dtype=N.uint8)
		
		if self.buffer.nbytes != self.imgsb:
			raise EnvironmentError, "Buffer Size doesn't fit Image Size"
			
		self._checkBufferByteAlignment(self.buffer)
			

	def _formatFrameDel(self, buf):
		#SLOW!! Forget this!!
		#Use _formatFrameRavel() instead
		frame = N.delete(buf, N.s_[::self.imgs],0).view('uint16').reshape((self.imgh,self.imgw))
		return frame.byteswap(True)
		
		
	def _formatFrameRavel(self, buf):
		"""
		Reformatting of incoming data stream is necessary depending on the frame
		size and the PixelEncoding
		#takes about 10ms full frame -> tested with timeit on 16bit data (28.2.)
		"""
		if self.padbytes:
			frame = buf.reshape(self.imgh,self.imgs)[:,:-self.padbytes] #should not create a copy
		else:
			frame = buf.reshape(self.imgh,self.imgs)
		return frame.ravel().view('uint16').reshape(self.imgh,self.imgw) #ravel() might create a copy of the buffer if it is needed!
		
		
	def _checkBufferByteAlignment(self, buf):
		if buf.ctypes.data%8: # check if buffer is 8-byte aligned
			raise EnvironmentError, "Buffer not aligned to 8-byte memory border"
			
			
	def getSingleImage(self):
		"""
		Test function for acquiring a camera image, not used "in production"
		"""
		self._setBuffer()
		
		#geht das schoener?:
		self.dll.AT_QueueBuffer(self.camHandle, self.buffer.ctypes.data_as(C.POINTER(C.c_uint8)), C.c_int(self.imgsb))
		
		self._command(self.camHandle, "Acquisition Start")
		
		self.bufadrreturn = C.c_uint64(0)
		self.imgsb_ret = C.c_uint(0)
		self._waitBuffer(self.bufadrreturn, self.imgsb_ret)
		
		self._command(self.camHandle, "Acquisition Stop")
		self._flush()
		
		#do some tests if returned adress fits to
		if self.imgsb_ret.value != self.imgsb:
			raise EnvironmentError, "Image returned doesn't fit image queued"
			
		if self.bufadrreturn.value != self.buffer.ctypes.data:
			raise EnvironmentError, "Adress of reutrned array doen't fit queued one"
		
		

class WaitForAcquisitionThread(threading.Thread):
	def __init__(self, camera, timeout = 10000):
		threading.Thread.__init__(self)
		self.camera = camera
		self.timeout = timeout
	
	def run(self):
		self.camera.checkAcquisitionReady(self.timeout)
		

class WaitForAcquisitionSeriesThread(threading.Thread):
	def __init__(self, camera, timeout = 10000):
		threading.Thread.__init__(self)
		self.camera = camera
		self.timeout = timeout
	
	def run(self):
		self.camera.checkAcquisitionSeriesReady(self.timeout)
		
			