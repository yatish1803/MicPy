#***** ProsilicaGigE.py *****

# This is a temporary file and can replace ProsilicaGigE in the future.

from MicroscopyPython import Definitions, getModulePath
from MicroscopyPython.Cameras import Camera
from MicroscopyPython.Utilities import log
from time import sleep
import os
import ctypes as C
import numpy as N


class TPvCameraInfo(C.Structure):
	_fields_ = [ \
			('UniqueID', C.c_ulong), \
			('SerialString', (C.c_char * 32)), \
			('PartNumber', C.c_ulong), \
			('PartVersion', C.c_ulong), \
			('PermittedAccess', C.c_ulong), \
			('InterfaceID', C.c_ulong), \
			('InterfaceType', C.c_int), \
			('DisplayName', (C.c_char * 16)), \
			('_reserved', (C.c_ulong * 4))]	

class TPvFrame(C.Structure):
	_fields_ = [ \
				## *** IN ***
				('ImageBuffer', C.c_void_p), \
				('ImageBufferSize', C.c_ulong), \
				('AncillaryBuffer', C.c_void_p), \
				('AncillaryBufferSize', C.c_ulong), \
				('Context', (C.c_void_p * 4)), \
				('_reserved', (C.c_ulong * 8)), \
				## *** OUT ***
				('Status', C.c_int), \
				('ImageSize', C.c_ulong), \
				('AncillarySize', C.c_ulong), \
				('Width', C.c_ulong), \
				('Height', C.c_ulong), \
				('RegionX', C.c_ulong), \
				('RegionY', C.c_ulong), \
				('Format', C.c_int), \
				('BitDepth', C.c_ulong), \
				('BayerPattern', C.c_int), \
				('FrameCount', C.c_ulong), \
				('TimestampLo', C.c_ulong), \
				('TimestampHi', C.c_ulong), \
				('_reserved2', (C.c_ulong * 32))]

class ProsilicaGigE(Camera):
	"""Class that represents a Prosilica GigE camera.
	
	Objects of this class can be used to comunicate with a camera
	that uses the PvAPI.dll driver. The methods open() and
	close() have to be called before and after use. The pixel
	data will be located in the member frame."""
	
	def __init__(self, settings, expTime = 50e-3, \
	   region = (0, 1023, 0, 1359), binning = (1, 1), \
	   flipped = (False, False), sequentialMode = True):
		"""Constructor.

		@param settings: Settings class in L{Settings}"""
		
		Camera.__init__(self)
		self.settings = settings
		self.definitions = Definitions.Cameras.ProsilicaGigE
		try:
			self.dll = C.windll.LoadLibrary(os.path.join( \
				getModulePath(), settings.dllpath))
		except OSError:
			self.dll = None
			print('Camera: DLL could not be opened')
		try:
			self.triggerDll = C.cdll.LoadLibrary(os.path.join( \
				getModulePath(), settings.dlltriggerpath))
		except OSError:
			self.triggerDll = None
			print('Camera: Software trigger DLL could not be opened')
		
		self.model = 'ProsilicaGigE'
		self.expTime = expTime
		self.region = N.asarray(region)
		self.cameraRegion = self.region
		self.binning = N.asarray(binning)
		self.sequentialMode = sequentialMode
		self.flipped = flipped
		self.magnification = settings.magnification
		self.gain = None
		
		self.chipSize = self.definitions.chipSize
		
		if hasattr(settings, 'objectives'):
			self.objectives = self.settings.objectives
			self.activeObjectiveKey = self.settings.defaultObjectiveKey
			self.magnification = self.getMagnification()
		
		self.uniqueID = self.settings.uniqueID
		self.handle = C.c_int()
		
		callbackFuncType = C.WINFUNCTYPE(None, C.c_void_p)
		self.callbackFunc = callbackFuncType(self._callbackFunc)
	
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
			Definitions.Cameras.ProsilicaGigE.errorCode[returnValue]
	
	def listAvailableCameras(self):
		""" """
		pass
	
	def getCameraInfo(self):
		"""...intermediate status..."""
		tPvCameraInfo = TPvCameraInfo()
		tPvCameraInfo.interfaceType = 2
		
		listLength = C.c_ulong(1)
		pConNum = C.c_ulong()

		self.dll.PvCameraList(C.byref(tPvCameraInfo), listLength, \
			C.byref(pConNum))
		return tPvCameraInfo

	def getListOfCameraAttributes(self):
		"""Returns a list of strings with all of the camera's attributes"""
		listPtr = C.c_ulong()
		listLength = C.c_ulong()
		self._errCheck(self.dll.PvAttrList(self.handle, C.byref(listPtr), \
						C.byref(listLength)))
		adr = (C.c_int * listLength.value).from_address(listPtr.value)
		listOfAttr = []
		for i in range(listLength.value):
			listOfAttr.append(C.string_at(adr[i]))
		return listOfAttr
	
	def open(self):
		"""Initialize the camera.
		
		This method has to be called before the camera can be
		used to acquire frames."""
		if self.opened:
			log('Prosilica GigE camera: Warning, ' + \
				'trying to open an open camera')
			return
		
		# initializing the driver
		self._errCheck(self.dll.PvInitialize())
		sleep(0.3)
		# opening the camera
		self._errCheck(self.dll.PvCameraOpen(C.c_ulong(self.uniqueID), \
		 self.definitions.tPvAccessFlags['ePvAccessMaster'], \
		 C.byref(self.handle)))
		
		# See the API reference manual for handling multiple cameras
		# In the case of only one Camera, cameraIndex=0 by default
		self.camIndex = 0
		self.opened = True
		
		self.timeStampFrequency = self.getTimeStampFrequency()
		self._setBuffer()
		self.setParams(self.expTime, self.region, self.binning, \
		 self.sequentialMode)
		
	def close(self):
		"""Close and uninitialize the camera.
		
		This method has to be called before the application
		exits.
		Within the camera manager this mehtod should be called using the 
		ToDo-once list! (As new frames are queued by a callback function)"""
		
		if not self.opened:
			log('Prosilica GigE camera: Warning, ' + \
				'trying to close a non-open camera')
			return
		
		self.queueNewFrameAllowed = False
		self._errCheck(self.dll.PvCaptureQueueClear(self.handle))
		self._errCheck(self.dll.PvCommandRun(self.handle, 'AcquisitionStop'))
		self._errCheck(self.dll.PvCaptureEnd(self.handle))
		self._errCheck(self.dll.PvCameraClose(self.handle))
		self._errCheck(self.dll.PvUnInitialize())
		self.opened = False
	
	def setParams(self, expTime, region, binning, sequentialMode):
		"""Set acquisition parameters.
		
		In continious mode, acquisition of images is started 
		automatically. Method acquireFrame() must not be called.
		
		@param expTime: exposure time in seconds
		@type expTime: Float
		
		@param aoi: area of interest in pixels
		@type aoi: 4-tuple Int list or numpy array
		
		@param binning: hardware binning in pixels
		@type binning: 2-tuple Int list or numpy array
		
		@param sequentialMode: camera mode
		@type sequentialMode: Boolean"""
		
		if not self.opened:
			log('Prosilica GigE cam: Warning, ' + \
				'trying to set parameters of a ' + \
				'non-open camera')
			return
		self._errCheck(self.dll.PvCommandRun(self.handle, 'AcquisitionStop'))
		self.setExposureTime(expTime)
		self.setBinning(binning)
		self.setAOI(region)
		self.setMode(sequentialMode)

	def getFrameSizeFromCamera(self):
		"""Reads the current frame size from the camera.
		
		@param return: frame size (width, height)
		@type return: 2-tuple"""
		width = C.c_int()
		height = C.c_int()
		self._errCheck(self.dll.PvAttrUint32Get(self.handle, 'Width', \
						C.byref(width)))
		self._errCheck(self.dll.PvAttrUint32Get(self.handle, 'Height', \
						C.byref(height)))
		return (height.value, width.value)
	
	def _setBuffer(self):
		"""Prepares the camera for acquisition.
		
		This method will create a buffer. The camera driver
		will write the pixel data to that buffer. 
		The buffer consists of more than one frame (here 3) so that the method
		getData() can read + copy that frame while the camera writes the next
		image into the next frame at the same time."""
		
		# initialize the image capture stream
		self._errCheck(self.dll.PvCaptureStart(self.handle))
		
		# set pixelFormat to 16bit so that the full bit depth of the 12bit 
		# camera is used
		self._errCheck(self.dll.PvAttrEnumSet(self.handle, 'PixelFormat', \
			'Mono16'))
		
		# allocate frame buffer
		height, width = self.chipSize
		self.queueNewFrameAllowed = True
		self.tpvframe = TPvFrame()
		self.buffer = N.zeros(width * height, dtype = N.int16)  
		self.tpvframe.ImageBuffer = self.buffer.ctypes.data
		self.tpvframe.ImageBufferSize = C.c_uint32(2*height*width)
		self.tpvframe.AncillaryBufferSize = C.c_ulong(0)
		self._errCheck(self.dll.PvCaptureQueueFrame(self.handle, \
			C.byref(self.tpvframe), self.callbackFunc))

	def acquireFrame(self):
		"""Start acquisition of a single frame.
		
		This method will start the acquisition of one frame and is meant
		to be used in sequential camera mode. It will return 
		immediately. The user can check with checkAcquisitionReady() 
		if the acquisition is completed."""
		if not self.opened:
			log('ProsilicaGigE: Warning, ' + \
				'trying to acquire frame with a non-open camera')
			return
		Camera.acquireFrame(self)
		# This would be the classic version:
#		if self.sequentialMode:
#			self._errCheck(self.dll.PvCommandRun(self.handle, \
#				'AcquisitionStart'))
		if self.triggerMode == 'Software':
			self.sendSoftwareTrigger()
	
	def sendSoftwareTrigger(self):
		"""Sends a software trigger to the camera. In AVT GigE SDK v1.24, 
		there is a bug in command 'FrameStartTriggerSoftware'. If this command 
		is executed to fast, an error ('Sequence of API calls is incorrect') 
		is returned. If a self-built triggerDll is available, its function 
		'PvSoftwareTrigger' is called instead."""
		if self.triggerDll:
			self._errCheck(self.triggerDll.PvSoftwareTrigger(self.handle))
		else:
			self._errCheck(self.dll.PvCommandRun(self.handle, \
				'FrameStartTriggerSoftware'))
	
	def _callbackFunc(self, tPvFrameCPtr):
		"""Callback function that is executed when a frame is acquired.

		Queues the TPvFrame structure again, extracts the time stamp and copies 
		the image buffer to self.frame. Finally, sets acuisitionReadyEvent.
		
		@param tPvFrameCPtr: Pointer to TPvFrame structure."""
		tPvFrame = TPvFrame.from_address(tPvFrameCPtr)
		status = tPvFrame.Status
		if status == 0:
			self.setAcquisitionTime()
			C.memmove(self.frame.ctypes.data, tPvFrame.ImageBuffer, \
				tPvFrame.ImageSize)
			self.acquisitionReadyEvent.set()
#		else:
#			log(str(Definitions.Cameras.ProsilicaGigE.errorCode[status]))
		if self.queueNewFrameAllowed:
			self._errCheck(self.dll.PvCaptureQueueFrame(self.handle, \
				tPvFrameCPtr, self.callbackFunc))
	
	def waitForAcquisition(self):
		self.acquisitionReadyEvent.wait(10.)
		if not self.acquisitionReadyEvent.isSet():
			#self.camera.abortCurrentAcquisition()
			log('ProsilicaGigE: Acquisition is aborted...')
		self.acquisitionReadyEvent.clear()

	def getData(self):
		"""Gets the image data, stores it in self.frame and returns a copy.
		
		In continuous mode it will always grab the latest acquired frame."""
		if self.flipped[0]:
			self.frame = self.frame[-1 : : -1]
		if self.flipped[1]:
			self.frame = self.frame[:, -1 : : -1]
		return self.frame.copy()

	def abortCurrentAcquisition(self):
		"""Instantly aborts the current acquisition."""
		self._errCheck(self.dll.PvCommandRun(self.handle, 'AcquisitionAbort'))
	
	def setExposureTime(self, expTime):
		"""Sets the exposure time.
		
		@param expTime: Exposure time in seconds.
		@type expTime: Int
		"""
		if expTime < self.definitions.minExposureTime or \
		  expTime > self.definitions.maxExposureTime:
			log('Prosilica GigE camera: Exposure time must be between ' + \
			 str(self.definitions.minExposureTime) + 'and ' + \
			 str(self.definitions.maxExposureTime))
			return

		# else:
		expTimeValue = C.c_uint32(int(expTime * 1e6))
		self._errCheck(self.dll.PvAttrUint32Set(self.handle, 'ExposureValue', \
												expTimeValue))
		self.expTime = expTime
		
	def getExposureTime(self):
		"""Returns the current exposure time of the camera in seconds. """
		exposureTime = C.c_uint32()
		self._errCheck(self.dll.PvAttrUint32Get(self.handle, 'ExposureValue', \
						C.byref(exposureTime)))
		self.expTime = exposureTime.value * 1e-6
		return self.expTime
			
	def getTriggerMode(self):
		"""Returns the current FrameStartTriggerMode."""
		pBuffer = (C.c_char * 50)()
		bufferSize = C.c_ulong(50)
		pSize = C.c_ulong()
		self._errCheck(self.dll.PvAttrEnumGet(self.handle, \
			'FrameStartTriggerMode', C.byref(pBuffer), bufferSize, \
			C.byref(pSize)))
		mode = C.string_at(pBuffer.value)
		if len(mode) == pSize.value:
			return mode
		else:
			log('buffer not correctly read!')
	
	def setMode(self, sequentialMode):
		if sequentialMode:
			# This would be the classic version:
#			self._errCheck(self.dll.PvAttrEnumSet(self.handle, \
#				'AcquisitionMode', 'SingleFrame'))
#			self.setTriggerMode('Freerun')
			# But so far, this is more useful:
			self._errCheck(self.dll.PvAttrEnumSet(self.handle, \
				'AcquisitionMode', 'Continuous'))
			self.setTriggerMode('Software')
			self._errCheck(self.dll.PvCommandRun(self.handle, \
				'AcquisitionStart'))
		else:
			self._errCheck(self.dll.PvAttrEnumSet(self.handle, \
				'AcquisitionMode', 'Continuous'))
			self.setTriggerMode('Freerun')
			self._errCheck(self.dll.PvCommandRun(self.handle, \
				'AcquisitionStart'))
		self.acquisitionReadyEvent.clear()
		self.sequentialMode = sequentialMode
	
	def setTriggerMode(self, triggerMode = 'Freerun'):
		"""Sets trigger mode.
		
		Actually it sets the FrameStartTriggerMode of the ProsilicaGigE camera.
		Available modes are 'Freerun', 'SyncIn1',...,'SyncIn4', 'FixedRate', 
		'Software'."""
		self._errCheck(self.dll.PvAttrEnumSet(self.handle, \
			'FrameStartTriggerMode', triggerMode))
		self.triggerMode = triggerMode

	def setAOI(self, region):
		"""Sets the area of interest of the camera.
		
		self.region stores [top, bottom, left, right], while ProsilicaGigE cam 
		needs 'left', 'top', 'width' and 'height'. Note: for both the reference
		coordinate system has its origin in the upper left corner!
		
		@param region: region of interest in pixels
		@type region: 4-tuple Int list or numpy array"""
		region = N.array(region, dtype = N.int)
		self.region = self.getAllowedCameraRegion(region)
		self.cameraRegion = self.region
		self.aoi = self.region
		
		regionX = self.aoi[2]/self.binning[0]  # start of region readout, in pixels; left edge
		regionY = self.aoi[0]/self.binning[1]  # start of region readout, in pixels; top edge
		height, width = self.getFrameSize()
		
		self._errCheck(self.dll.PvAttrUint32Set(self.handle, 'RegionX', \
			C.c_uint32(regionX)))
		self._errCheck(self.dll.PvAttrUint32Set(self.handle, 'RegionY', \
			C.c_uint32(regionY)))
		self._errCheck(self.dll.PvAttrUint32Set(self.handle, 'Width', \
			C.c_uint32(width)))
		self._errCheck(self.dll.PvAttrUint32Set(self.handle, 'Height', \
			C.c_uint32(height)))
		
		self.frame = N.empty(self.getFrameSize(), dtype = N.int16)
	
	def getAllowedCameraRegion(self, region):
		"""Returns allowed camera aoi considering binning."""
		top, buttom, left, right = region
		t = N.maximum(top, 0)
		l = N.maximum(left, 0)
		r = N.minimum(right, self.chipSize[1])
		b = N.minimum(buttom, self.chipSize[0])
		r -= (r - l + 1) % self.binning[0]
		b -= (b - t + 1) % self.binning[1]
		return N.array((t, b, l, r))
	
	def setBinning(self, binning):
		"""Sets the binning.
		
		@param binning: Binning factors (binningX, binningY).
		@type binning: Int"""
		self.binning = N.asarray(N.round(binning), dtype = N.int)
		self.binning = N.clip(self.binning, self.definitions.minBinning, \
						 self.definitions.maxBinning)	
			
		bX = self.binning[0]
		if len(self.binning) == 2:
			bY = self.binning[1]
		elif len(binning) == 1:
			bY = self.binning[0]
		else:
			log('Wrong number of binning factors!')
			return
			
		self._errCheck(self.dll.PvAttrUint32Set(self.handle, 'BinningX', \
												C.c_uint32(bX)))
		self._errCheck(self.dll.PvAttrUint32Set(self.handle, 'BinningY', \
												C.c_uint32(bY)))
	
	def getBinning(self):
		"""Reads the current binning factors from the camera.
		
		@return: 2-tuple (binningX, binningY)
		@rtype: Int"""
		binningX = C.c_uint32()
		binningY = C.c_uint32()
		self._errCheck(self.dll.PvAttrUint32Get(self.handle, 'BinningX', \
												C.byref(binningX)))
		self._errCheck(self.dll.PvAttrUint32Get(self.handle, 'BinningY', \
												C.byref(binningY)))
		return (binningX.value, binningY.value)

	def setGain(self):
		pass
	
	def getTimeStampFrequency(self):
		freq = C.c_uint32()
		self._errCheck(self.dll.PvAttrUint32Get(self.handle, \
			'TimeStampFrequency', C.byref(freq)))
		return freq.value
		
	def getAllParams(self):
		"""Returns a dictionary of all the parameters of the camera. 
		This can be added to the meta data of a HDF5 image stack (movie)."""
		params = {
			'camera_model' : self.model,
			'exposure_time' : self.expTime,
			'camera_region' : self.cameraRegion,
			'binning' : self.binning,
			'magnification' : self.magnification,
			'sequential_mode' : self.sequentialMode,
			'frameRate' : self.getFrameRate(),
			'gain' : self.gain}
		return params