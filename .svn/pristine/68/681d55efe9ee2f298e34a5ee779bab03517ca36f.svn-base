#***** AxioCam.py *****

# This file contains the definition of the AxioCam class that can be
# used to interface to Zeiss AxioCam cameras.

# python libraries:
import numpy as N
import ctypes as C
from time import sleep

# MicPy imports:
from MicroscopyPython import Definitions, Settings
from MicroscopyPython.Core import info, warning
from MicroscopyPython.Cameras import Camera

class AxioCam(Camera):
	"""Class that represents a Zeiss AxioCam.
	
	Objects of this class can be used to communicate with a camera
	that uses the mrfw.dll driver. The methods open() and
	close() have to be called before and after use. The pixel
	data will be located in the member frame. After opening the
	camera for the first time, the chip size can be found in the
	member chipSize."""
	
	def __init__(self, settings, expTime = 10e-3, \
	   region = (100, 200, 100, 200), binning = (1, 1), \
	   flipped = (False, False), sequentialMode = True):
		"""Constructor.
		
		@param settings: Settings class in L{Settings}"""
		
		Camera.__init__(self)
		self.settings = settings
		self.definitions = Definitions.Cameras.AxioCam
		try:
			self.dll = C.windll.LoadLibrary(settings.dllpath)
		except OSError:
			self.dll = None
			warning('Camera: dll could not be opened')
		
		self.expTime = expTime
		self.region = N.asarray(region)
		self.binning = N.asarray(binning)
		self.sequentialMode = sequentialMode
		self.flipped = flipped
		self.magnification = settings.magnification
		
		self.chipSize = self.definitions.chipSize
		
		if hasattr(settings, 'objectives'):
			self.objectives = self.settings.objectives
			self.activeObjectiveKey = self.settings.defaultObjectiveKey
			self.magnification = self.getMagnification()
		
		self._userFunctionAfterReadout = lambda: None
		# flag indicating that continuous acquisition is in progress
		self._continousAcquisition = not sequentialMode
		# flag indicating that acquisition is completed
		self.acquisitionReady = False
		
	def _errCheck(self, returnValue):
		"""Processes the return value of a called camera method. If 
		an error occurs, the error code is translated to its 
		description.
		
		@param returnValue: Return value of a camera method.
		@type returnValue: C.c_long""" 
		if returnValue == 0:
			return
		# else:
		raise EnvironmentError, \
            Definitions.Cameras.AxioCam.errorCode[ \
		 returnValue]
	
	def _setSingleCallbackFunc(self):
		"""Sets a callback function for single acquisition mode."""
		self.acquisitionReadyEvent.clear()
		callbackFunc = C.CFUNCTYPE(C.c_voidp)
		self.singleCallbackFunc = \
			callbackFunc(self._singleCallbackFunc)		
		self.dll.McammSetImagedoneCallback(self.camIndex, \
			self.singleCallbackFunc, None)
	
	def _singleCallbackFunc(self):
		"""Sets acquisitionReady flag to True. If a user-defined function
		is set, it is executed after readout."""
		self.acquisitionReadyEvent.set()
		try:
			self._userFunctionAfterReadout()
		except:
			pass
	
	def _setContinousCallbackFunc(self):
		"""Sets a callback function for continuous acquisition mode."""
		self.acquisitionReadyEvent.clear()
		callbackFunc = C.CFUNCTYPE(C.c_bool, C.c_int32, C.c_long, C.c_long, \
			C.c_longlong, C.c_int32)
		self.continousCallbackFunc = callbackFunc( \
			self._continousCallbackFunc)
	
	def _continousCallbackFunc(self, imagePtr, byteSize, currbufnr, FrameTime, \
		UserParam):
		"""Uncompresses camera memory to self.buffer. If a user-defined function
		is set, it is executed after readout."""
		self.dll.McammExecuteIPFunction(self._context, \
			self.buffer.ctypes.data, imagePtr)
		self.acquisitionReadyEvent.set()
		try:
			self._userFunctionAfterReadout()
		except:
			pass
		return True
	
	def _setBuffer(self):
		"""Set the dimensions of the buffer and the frame.
		
		This method will create a buffer. The camera driver
		will write the pixel data to that buffer."""
		
		width, height = self.getFrameSizeFromCamera()
		self.buffer = N.zeros(width * height, dtype = N.int16)
		self.frame = self.buffer.view()
		self.frame.shape = (width, height)
		if self.flipped[0]:
			self.frame = self.frame[-1 : : -1]
		if self.flipped[1]:
			self.frame = self.frame[:, -1 : : -1]
		
		if not self.sequentialMode:
			self._context = C.c_void_p()
			self._contextByteSize = C.c_long()
			self._pImgByteSize	= C.c_ulong()
			self._errCheck(self.dll.McammGetIPInfo(self.camIndex, \
				C.addressof(self._context),\
				C.addressof(self._contextByteSize), \
				self.continousCallbackFunc,\
				C.addressof(self._pImgByteSize)))
	
	def open(self):
		"""Initialize the camera.
		
		This method has to be called before the camera can be
		used to acquire frames."""
		if self.opened:
			warning('AxioCam: Warning, ' + \
				'trying to open an open camera')
			return
		
		self._errCheck(self.dll.McamInit())
		# Possibilty to use McammInit(cameraIndex) for multiple 
		# Axiocams on one setup. 
		# In the case of only one Camera, cameraIndex=0 by default
		self.camIndex = 0
		self.opened = True
		
		self._setContinousCallbackFunc()
		self._setSingleCallbackFunc()
		self.shutterControl(state=0, invert=0)
		self.setParams(self.expTime, self.region, self.binning, \
			self.sequentialMode)
		
	def close(self):
		"""Close and uninitialize the camera.
		
		This method has to be called before the application
		exits."""
		
		if not self.opened:
			warning('PVCamera: Warning, ' + \
				'trying to close non-open camera')
			return
		if self._continousAcquisition:
			self._errCheck(self.dll.McammStopContinuousAcquisition( \
				self.camIndex))
		self.dll.McamClose()
		self.opened = False
	
	def setExposureTime(self, expTime):
		"""Sets the exposure time.
		
		@param expTime: Exposure time in seconds.
		@type expTime: Int
		"""
		if expTime < self.definitions.minExposureTime or \
		  expTime > self.definitions.maxExposureTime:
			warning('AxioCam: Exposure time must be between ' + \
			 str(self.definitions.minExposureTime) + 'and ' + \
			 str(self.definitions.maxExposureTime))
			return
		# else:
		self._errCheck(self.dll.McammSetExposure( \
		 self.camIndex, C.c_long(int(expTime*1e6))))
		self.expTime = expTime
	
	def setAOI(self, region):
		"""Sets the camera region of interst.
		
		self.region stores [top, bottom, left, right], while AxioCam 
		needs [left, top, right, bottom].
		@param region: region of interest in pixels
		@type region: 4-tuple Int list or numpy array"""
		self.region = N.array(region, dtype = N.int)
		self.cameraRegion = self.getAllowedCameraRegion(self.region)
		rgn = self.cameraRegion.copy()[[2, 0, 3, 1]]
		rgn[[2,3]] += 1
		self._errCheck(self.dll.McammSetFrameSize( \
		 self.camIndex, rgn.__array_interface__['data'][0]))
		self._setBuffer()
	
	def setBinning(self, binning):
		"""Sets the binning.
		
		@param binning: Binning factor.
		@type binning: Int"""
		if len(binning) == 2:
			if binning[0] != binning[1]:
				warning('AxioCam warning: Different binning' + \
				 'for rows and columns not supported!')
			self._errCheck(self.dll.McammSetBinning( \
			 self.camIndex, C.c_long(binning[1])))
			self.binning = N.array(binning)
		elif len(binning) == 1:
			self._errCheck(self.dll.McammSetBinning( \
			 self.camIndex, C.c_long(binning)))
			self.binning = N.array((binning, binning))
		self._setBuffer()
	
	def getBinning(self):
		"""Reads the current binning factor from the camera.
		
		@return: binning factor
		@rtype: Int"""
		returnValue = C.c_long(0)
		self._errCheck(self.dll.McammGetCurrentBinning( \
			self.camIndex, C.byref(returnValue)))
		return returnValue.value
	
	def setParams(self, expTime, region, binning, sequentialMode):
		"""Set acquisition parameters.
		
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
			warning('AxioCam: Warning, ' + \
				'trying to set parameters of a ' + \
				'non-open camera')
			return
		if self._continousAcquisition:
			self._errCheck(self.dll.McammStopContinuousAcquisition( \
				self.camIndex))
			self._continousAcquisition = False
		self.setExposureTime(expTime)
		self.setBinning(binning)
		self.setAOI(region)
		self.setMode(sequentialMode)
	
	def setBitDepth(self, depth):
		"""Changes pixel depth. 
		
		Pixel depth between 6 and 16 possible (default 12). 
		Camera output values are of int16 type in any case.
		
		Seems not to be supported by CoolSnap ES."""
		self._errCheck(self.dll.McammSetBitsPerPixel( \
			self.camIndex, C.c_long(depth)))
		info('Camera bit depth: ' + str(self.getBitDepth()))
	
	def getAllowedCameraRegion(self, region):
		"""For AxioCams, all entries of region must be even; 
		the offset in X and	the value for width - devided by the 
		current binning	factor - must be a multiple of 4."""
		top, buttom, left, right = region
		bin = self.binning[0]
		t = top / bin /4 * 4 * bin
		t = N.maximum(t, 0)
		l = left / bin /4 * 4 * bin
		l = N.maximum(l, 0)
		width = (right - l) / bin / 4 * 4 * bin
		r = l + width - 1
		r = N.minimum(r, self.chipSize[1])
		height = (buttom - t) / bin / 4 * 4 * bin
		b = t + height - 1
		b = N.minimum(b, self.chipSize[0])
		return N.array((t, b, l, r))
	
	def getBitDepth(self):
		"""Returns current camera pixel depth."""
		returnValue = C.c_long(0)
		self._errCheck(self.dll.McammGetCurrentBitsPerPixel( \
			self.camIndex))
		return returnValue
	
	def getFrameSizeFromCamera(self):
		"""Reads the current frame size from camera firmware.
		
		@param return: frame size (width, height)
		@type return: 2-tuple"""
		width = C.c_long(1)
		height = C.c_long(1)
		self._errCheck(self.dll.McammGetCurrentDataSize( \
			self.camIndex, C.byref(width), C.byref(height)))
		return (height.value, width.value)
	
	def checkAcquisitionReady(self):
		"""Check if a frame is acquired and read out.
		
		This method will return True if the camera is in the
		'readout_complete'-state."""
		if not self.opened:
			warning('AxioCam: Warning, ' + \
				'trying to get a frame from a ' + \
				'non-open camera')
			sleep(Settings.Managers.standardSleepTime)
			return False
		if self.acquisitionReady:
			self.acquisitionReady = False
			return True
		else:
			return False
	
	def acquireFrame(self):
		"""Start acquisition.
		
		This method will start the acquisition of one frame and is meant
		to be used in sequential camera mode. It will return 
		immediately. The user can check with checkAcquisitionReady() 
		if the acquisition is completed."""
		if not self.opened:
			warning('AxioCam: Warning, ' + \
				'trying to acquire frame with a ' + \
				'non-open camera')
			return
		if self.sequentialMode:
			self._errCheck(self.dll.McammAcquisitionEx( \
				self.camIndex, \
				self.buffer.ctypes.data, \
				C.c_long(self.buffer.shape[0] * 2), \
				None, None))
	
	def waitForAcquisition(self):
		self.acquisitionReadyEvent.wait()
		self.acquisitionReadyEvent.clear()
		
	def getData(self):
		"""Provides the right part of the buffer as self.frame and 
		returns a copy.
		If camera runs in sequential mode, the buffer holds exactly
		one frame."""
		self.setAcquisitionTime()
		return self.frame.copy()
	
	def getReadoutTime(self):
		""" Obtains the current readout time of the camera
		and saves it to self.readOutTime (in seconds!)
		
		Help text from SDK-Help-File:
		
		This function informs you of the readout time of the 
		camera's CCD sensor. The readout time is related to the 
		current camera settings like the binning factor and the ROI.
		
		NOTE: do not call this function during a running acquisition.
		
		NOTE: this function is only available for the AxioCam MR Rev.3
		 and HS.
		 
		As long as the exposure time is shorter than the readout time, 
		the sensor readout limits the resulting frames per second you 
		get. For optimum performance, set the exposure time equal to 
		the readout time for the camera settings (resolution, binning 
		factor and ROI) you are acquiring with.
		"""
		
		retVal = C.c_long(0)
		self._errCheck(self.dll.McammGetCurrentReadouttime( \
			self.camIndex, C.byref(retVal)))
		
		self.readoutTime = retVal.value*1e-6
		
		
	def setTrigger(self, waitForTrigger=True, polarity=False):
		""" Sets the trigger status and polarity of the trigger signal.
		
		The AxioCam HR and MR are level triggered, 
		i.e. the camera will execute a requested triggered acquisition 
		as soon as it detects a certain polarity on the trigger cable 
		(high or low voltage level of a TTL trigger pulse).
		
		The AxioCam MRc5, MR Rev.3 and HS are edge triggered, 
		i.e. the camera will execute a requested triggered acquisition 
		as soon as it detects a change of polarity on the trigger cable.
		--> The Signal has to drop about 1.5 Volts
		
		After deactivation of the Trigger, one last trigger signal
		has to be sent to the camera to return to normal (continous)
		mode.
		
		@param waitForTrigger: if set True, camera uses external \
			trigger signal if 
		@type waitForTrigger: Boolean
		
		@param polarity: TRUE sets the polarity to low level / low edge,
			FALSE sets it to high level / high edge.
		@type polarity: Boolean 
		"""
		self._errCheck(\
						self.dll.McammEnableHardwareTrigger(\
						self.camIndex, waitForTrigger))
						
		self._errCheck(\
						self.dll.McammSetHardwareTriggerPolarity(\
						self.camIndex, polarity))
	
	def getTrigger(self):
		""" Returns True if the Camera trigger is being used.
		  
		Not yet perfeclty implemented:
		Needs a pointer to a C-boolean variable, which is not possible
		to define with ctypes...
		"""
		
		trigSta = C.c_byte(0)
		
		self._errCheck(\
						self.dll.McammIsHardwareTriggerEnabled(\
						self.camIndex, C.byref(trigSta)))
		
		if trigSta.value==1: 
			return True
		else: 
			return False
		
	def shutterControl(self, state=1, invert=0):
		"""Configures the behaviour of the trigger-out signal.
		When activated, the trigger signal will be inverted shortly before
		the exposure begins and is being restored to normal after the 
		acquisition has completed
		For the HXP120 choose invert=0
		"""
		self._errCheck(self.dll.McammShutterControl(\
			self.camIndex, state, invert))

	def setAnalogGain(self):
		"""
		This function sets the analog gain factor.
		NOTE: This mode is only available for the AxioCam MR Rev.3 
		and the AxioCam HS.
		"""
	
	def setMode(self, sequentialMode = True):
		"""Sets the camera mode. If sequentialMode is True, single images are
		acquired. If False, images are acquired continuously."""
		if sequentialMode==True:
			self.sequentialMode = True
			if self._continousAcquisition:
				self._errCheck(self.dll.McammStopContinuousAcquisition( \
					self.camIndex))
			self._continousAcquisition = False
			self._setSingleCallbackFunc()
			self._setBuffer()
			
		elif sequentialMode==False:
			self.sequentialMode = False
			self._setContinousCallbackFunc()
			self._setBuffer()
			# parameter 2: THREAD_PRIORITY_NORMAL = 0
			self._userParam = C.c_long(0)
			self._errCheck(self.dll.McammStartContinuousAcquisition( \
				self.camIndex, 0, \
				C.addressof(self._userParam)))
			self._continousAcquisition = True
			
	def setUserFunctionAfterReadout(self, function):
		self._userFunctionAfterReadout = function