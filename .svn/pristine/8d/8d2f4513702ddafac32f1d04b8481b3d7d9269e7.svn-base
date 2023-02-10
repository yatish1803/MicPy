#***** ProsilicaGigE.py *****

# .\\dll\\PvAPI.dll

# python libraries:
import numpy as N
import ctypes as C
from time import sleep

# MicPy imports:
from MicroscopyPython import Definitions
from MicroscopyPython.Utilities import log
from MicroscopyPython.Cameras import Camera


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
			self.dll = C.windll.LoadLibrary(settings.dllpath)
		except OSError:
			self.dll = None
			print('Camera: dll could not be opened')
		
		self.model = 'Prosilica GigE'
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
		
		self.acquisitionReady = False
		self.framePtr = C.c_void_p()
		
		self.uniqueID = C.c_ulong(self.settings.uniqueID)
		self.handle = C.c_int()
		
		self.callbackFuncType = C.WINFUNCTYPE(None, C.c_void_p)
		self.callbackFunc = self.callbackFuncType(self.callbackAcquisitionReady)
	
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
			Definitions.Cameras.ProsilicaGigE.errorCode[ \
			returnValue]
	
	def listAvailableCameras(self):
		""" """
		pass
	
	def getCameraInfo(self):
		"""...intermediate status..."""
		tPvCameraInfo = TPvCameraInfo()
		tPvCameraInfo.interfaceType = 2
		
		listLength = C.c_ulong(1)
		pConNum = C.c_ulong()

		numCameras = self.dll.PvCameraList(C.byref(tPvCameraInfo), listLength, \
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
		self._errCheck(self.dll.PvCameraOpen(self.uniqueID, \
		 self.definitions.tPvAccessFlags['ePvAccessMaster'], \
		 C.byref(self.handle)))
		
		# See the API reference manual for handling multiple cameras
		# In the case of only one Camera, cameraIndex=0 by default
		self.camIndex = 0
		
		self.opened = True
		self._prepareForAcquisition()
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
		
		self._errCheck(self.dll.PvCommandRun(self.handle, 'AcquisitionStop'))
		self._errCheck(self.dll.PvCaptureQueueClear(self.handle))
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
	
	def _prepareForAcquisition(self):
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
		self.tPvFrame1 = TPvFrame()
		self.tPvFrame2 = TPvFrame()
		self.tPvFrame3 = TPvFrame()
		self.frameList = [self.tPvFrame1, self.tPvFrame2, self.tPvFrame3]
		
		height, width = self.chipSize
		
		# N.int16 neccessary for vtk-window!!
		self.buffer = N.zeros((3, width * height), dtype = N.int16)  
		for i in xrange(len(self.frameList)):
			self.frameList[i].ImageBuffer = \
								 self.buffer[i,:].__array_interface__['data'][0]
			self.frameList[i].ImageBufferSize = C.c_uint32(2*height*width)
			self.frameList[i].AncillaryBufferSize = C.c_ulong(0)
								
		# set acquisition mode
		self._errCheck(self.dll.PvAttrEnumSet(self.handle, 'AcquisitionMode', \
						'Continuous'))
						
		# set trigger mode
		if self.sequentialMode:
			self.setMode(True)
		else:
			self.setMode(False)
		
		# start acquisition
		self._errCheck(self.dll.PvCommandRun(self.handle, 'AcquisitionStart'))
		
		# queue three frames that will requeue themselves by the help of the
		# callback function
		for i in xrange(len(self.frameList)):
			self._errCheck(self.dll.PvCaptureQueueFrame(self.handle, \
							C.byref(self.frameList[i]), self.callbackFunc))

	def acquireFrame(self):
		"""Start acquisition of a single frame.
		
		This method will start the acquisition of one frame and is meant
		to be used in sequential camera mode. It will return 
		immediately. The user can check with checkAcquisitionReady() 
		if the acquisition is completed."""
		if not self.opened:
			log('Prosilica cam: Warning, ' + \
				'trying to acquire frame with a ' + \
				'non-open camera')
			return
		Camera.acquireFrame(self)
		if not self.sequentialMode:
			log('Camera in continuous mode')
			return
		self._errCheck(self.dll.PvCommandRun(self.handle, \
				 'FrameStartTriggerSoftware'))
		self.acquisitionReady = False
		
	def callbackAcquisitionReady(self, tPvFrameCPtr):
		"""Callback function that is executed when a frame is acquired.

		Queues the same buffer again, sets acquisitionReady to True and stores
		the pointer to the acquired frame in a self-variable."""
		status = int(TPvFrame.from_address(tPvFrameCPtr).Status)
		# 8: 'Camera was unplugged'
		# 14: 'Frame cancelled by user'
		if (status != 8) and (status != 14):
			self._errCheck(self.dll.PvCaptureQueueFrame(self.handle, \
									tPvFrameCPtr, self.callbackFunc))
		self.FramePtr = tPvFrameCPtr
		self.acquisitionReadyEvent.set()
	
	def waitForAcquisition(self):
		self.acquisitionReadyEvent.wait()
		self.acquisitionReadyEvent.clear()

	def getData(self):
		"""Gets the image data, stores it in self.frame and returns a copy.
		
		In continuous mode it will always grab the latest acquired frame."""
		if True: #self.acquisitionReady:
		# in sequential mode this check disables the opportunity to acquire the 
		# next frame into the next buffer before reading + copying the current 
		# frame using 'getData' as self.acquisitionReady ist set to False in 
		# 'acquireFrame'
			self.setAcquisitionTime()
			
			self.tPvFrame = TPvFrame.from_address(self.FramePtr)
			height, width = self.getFrameSize()
			self.frame = N.empty((height, width), dtype = N.int16)
			C.memmove(self.frame.__array_interface__['data'][0], \
					self.tPvFrame.ImageBuffer, self.tPvFrame.ImageSize)
	
		if self.flipped[0]:
			self.frame = self.frame[-1 : : -1]
		if self.flipped[1]:
			self.frame = self.frame[:, -1 : : -1]
		
		return self.frame.copy()

	def abortCurrentAcquisition(self):
		"""Instantly aborts the current acquisition."""
		self._errCheck(self.dll.PvCommandRun(self.handle, 'AcquisitionAbort'))
		self._errCheck(self.dll.PvCommandRun(self.handle, 'AcquisitionStart'))
	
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
			
	def getMode(self):
		"""Returns the current FrameStartTriggerMode. 
		
		'Software' == sequential (MicPy)
		'Freerun' == continuous (MicPy)"""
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
		"""Sets the camera in sequential or continuous mode.
		
		Actually it sets the FrameStartTriggerMode of the ProsilicaGigE camera.
		Available modes are 'Freerun', 'SyncIn1',...,'SyncIn4', 'FixedRate', 
		'Software'.

		@param sequentialMode: The mode in which to run the camera. 
							   True -> sequential mode
							   False -> continuous mode
		@type mode: boolean"""
		if sequentialMode == True:
			cameraMode = 'Software'
			self.sequentialMode = True
		elif sequentialMode == False:
			cameraMode = 'Freerun'
			self.sequentialMode = False
		else:
			raise ValueError
		
		# ginge evtl. auch mit 'PvCaptureWaitForFrameDone' statt 
		# 'AcquisitionAbort' + 'AcquisitionStart'?	
		self._errCheck(self.dll.PvCommandRun(self.handle, 'AcquisitionAbort'))
		self._errCheck(self.dll.PvAttrEnumSet(self.handle, \
						'FrameStartTriggerMode', cameraMode))
		self._errCheck(self.dll.PvCommandRun(self.handle, 'AcquisitionStart'))

	def setAOI(self, region):
		"""Sets the area of interest of the camera.
		
		self.region stores [top, bottom, left, right], while ProsilicaGigE cam 
		needs 'left', 'top', 'width' and 'height'. Note: for both the reference
		coordinate system has its origin in the upper left corner!
		
		@param region: region of interest in pixels
		@type region: 4-tuple Int list or numpy array"""
		self.region = N.array(region, dtype = N.int)
		self.region = self.getAllowedCameraRegion(self.region)
		self.cameraRegion = self.region
		self.aoi = self.region
		
		regionX = C.c_uint32(self.aoi[2])  # start of region readout, in pixels; left edge
		regionY = C.c_uint32(self.aoi[0])  # start of region readout, in pixels; top edge
		width = C.c_uint32(self.aoi[3] - self.aoi[2] + 1)
		height = C.c_uint32(self.aoi[1] - self.aoi[0] + 1)
		
		self._errCheck(self.dll.PvAttrUint32Set(self.handle, 'RegionX', \
												regionX))
		self._errCheck(self.dll.PvAttrUint32Set(self.handle, 'RegionY', \
												regionY))
		self._errCheck(self.dll.PvAttrUint32Set(self.handle, 'Width', width))
		self._errCheck(self.dll.PvAttrUint32Set(self.handle, 'Height', height))
	
	def getAllowedCameraRegion(self, region):
		"""Without binning all regions are allowed!
		(binning not yet completely implemented)"""
		return N.array(region)
		
	### ***** not yet completely implemented! 
	### ***** so far binning only works for full frame - but might lead to 
		   # conflicts due to 'getAllowedCameraRegion'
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
		"""..."""
		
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
			'gain' : self.gain}
		return params
			