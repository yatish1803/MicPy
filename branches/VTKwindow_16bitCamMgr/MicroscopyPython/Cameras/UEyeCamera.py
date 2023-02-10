#***** UEyeCamera.py *****

# This file contains the definition of the UEyeCamera class that can
# be used to control IDS uEye cameras.

# python libraries:
import numpy as N
import ctypes as C

# MicPy imports:
from MicroscopyPython import Definitions
from MicroscopyPython.Core import warning
from MicroscopyPython.Cameras import Camera

class UEyeCamera(Camera):
	"""Class that represents an IDS uEye camera.
	
	"""
	def __init__(self, settings, expTime = 10e-3, \
	   region = [0, 1, 0, 1], binning = (1, 1), \
	   flipped = (False, False), sequentialMode = True):
		Camera.__init__(self)
		
		self.settings = settings
		self.definitions = Definitions.Cameras.UEyeCamera
		try:
			self.dll = C.cdll.LoadLibrary(settings.dllpath)
			self.dll.is_InitCamera.restype = C.c_int
		except OSError:
			self.dll = None
			warning('UEyeCamera: dll could not be opened')
		
		self.opened = False
		self.magnification = self.settings.magnification
		self.expTime = expTime
		self.region = N.asarray(region)
		self.binning = N.asarray(binning)
		self.sequentialMode = sequentialMode
		self.flipped = N.asarray(flipped)
		self.maxValue = 256
		
		self.bufferAddress = C.c_void_p(0)
		self.bufferId = C.c_int(0)
	
	def _errCheck(self, returnValue):
		if returnValue != 0:
			raise EnvironmentError, repr(returnValue)
		
	def open(self):
		if self.opened:
			warning("UEyeCamera: Warning, trying to " + \
				"open an open device")
		
		self.handle = C.c_voidp(0)
		window = C.c_voidp(0)
		
		self._errCheck(self.dll.is_InitCamera(C.byref(self.handle), window))
		self.opened = True
		self.getSensorParams()
		self.setParams(self.expTime, self.region, self.binning, \
		 self.sequentialMode)
	
	def close(self):
		if not self.opened:
			warning("UEyeCamera: Warning, trying to " + \
				"close a non-open device")
		if self.dll.is_GetActiveImageMem(self.handle, \
			C.byref(C.c_char()), C.byref(C.c_int())) == 0:
			self._errCheck(self.dll.is_FreeImageMem(self.handle, \
				self.bufferAddress, self.bufferId))
			
		self._errCheck(self.dll.is_ExitCamera(self.handle))
		self.opened = False
	
	def getSensorParams(self):
		
		self.info = self.definitions.UEyeSensorInfo()
		self._errCheck(self.dll.is_GetSensorInfo(self.handle, \
			C.byref(self.info)))
		
		self.chipSize[0] = self.info.nMaxHeight
		self.chipSize[1] = self.info.nMaxWidth
	
	def getAllowedCameraRegion(self, region):
		cameraRegion = N.asarray(region, dtype = int).copy()
		# [top, bottom, left, right]
		defs = self.definitions
		
		mod = defs.AOIVerticalGrid * self.binning[0]
		cameraRegion[0] += mod - ((cameraRegion[0] - 1) % mod + 1)			
		height = cameraRegion[1] - cameraRegion[0] + 1
		min, max = defs.AOIHeightMin, defs.AOIHeightMax
		cameraRegion[1] = cameraRegion[0] + N.clip(height, min, max) - 1
		cameraRegion[1] -= height % defs.AOIHeightStep
		
		mod = defs.AOIVerticalGrid * self.binning[1]
		cameraRegion[2] += mod - ((cameraRegion[2] - 1) % mod + 1)
		width = cameraRegion[3] - cameraRegion[2] + 1
		min, max = defs.AOIWidthMin, defs.AOIWidthMax
		cameraRegion[3] = cameraRegion[2] + N.clip(width, min, max) - 1
		cameraRegion[3] -= width % defs.AOIWidthStep
		return cameraRegion
		
	def setParams(self, expTime, region, binning, \
		sequentialMode):
		self.setExpTime(expTime)
		self.setRegion(region)
		self.setBinning(binning)
		self.setMode(sequentialMode)
		self.setColorMode(self.definitions.colorModes.IS_SET_CM_Y8)
	
	def setRegion(self, region):
		cr = self.getAllowedCameraRegion(region)
		type = self.definitions.IS_SET_IMAGE_AOI
		xPos = C.c_int(cr[2] / self.binning[1])
		yPos = C.c_int(cr[0] / self.binning[0])
		width = C.c_int((cr[3] - cr[2] + 1) / self.binning[1])
		height = C.c_int((cr[1] - cr[0] + 1) / self.binning[0])
		
		if self.dll.is_GetActiveImageMem(self.handle, \
			C.byref(C.c_char()), C.byref(C.c_int())) == 0:
			self._errCheck(self.dll.is_FreeImageMem(self.handle, \
				self.bufferAddress, self.bufferId))
		bitsPerPixel = C.c_int(8)
		self._errCheck(self.dll.is_AllocImageMem(self.handle, width, \
			height, bitsPerPixel, C.byref(self.bufferAddress), \
			C.byref(self.bufferId)))
		self._errCheck(self.dll.is_SetImageMem(self.handle, \
			self.bufferAddress, self.bufferId))
		self._errCheck(self.dll.is_SetAOI(self.handle, type, \
			C.byref(xPos), C.byref(yPos), C.byref(width), \
			C.byref(height)))
		
		self.region = region
		self.cameraRegion = cr
	
	def setExpTime(self, expTime):
		time = C.c_double(expTime * 1e3)
		newTime = C.c_double(0)
		
		self._errCheck(self.dll.is_SetExposureTime(self.handle, time, \
			C.byref(newTime)))
		
		self.expTime = newTime.value * 1e-3
	
	def setBinning(self, binning):
		"""Some UEye models do not provide binning, but 
		subsampling."""
		
		binning = N.array(binning)
		
		if self.settings.canDoBinning:
			xBinning = ['IS_BINNING_DISABLE', 
				'IS_BINNING_2X_VERTICAL', 
				'IS_BINNING_3X_VERTICAL', 
				'IS_BINNING_4X_VERTICAL'][binning[0] - 1]
			yBinning = ['IS_BINNING_DISABLE', 
			'IS_BINNING_2X_HORIZONTAL', 
				'IS_BINNING_3X_HORIZONTAL', 
				'IS_BINNING_4X_HORIZONTAL'][binning[1] - 1]
			xMode = self.definitions.binning[xBinning]
			yMode = self.definitions.binning[yBinning]
			mode = C.c_int(xMode | yMode)
			self._errCheck(self.dll.is_SetBinning(self.handle, mode))
			self.binning = binning
		
		if self.settings.canDoSubsampling:
			xSampling = ['IS_SUBSAMPLING_DISABLE', \
			'IS_SUBSAMPLING_2X_VERTICAL', \
			'IS_SUBSAMPLING_3X_VERTICAL', \
			'IS_SUBSAMPLING_4X_VERTICAL'][binning[0] - 1]
			ySampling = ['IS_SUBSAMPLING_DISABLE', \
			'IS_SUBSAMPLING_2X_HORIZONTAL', \
			'IS_SUBSAMPLING_3X_HORIZONTAL', \
			'IS_SUBSAMPLING_4X_HORIZONTAL'][binning[1] - 1]
			xMode = self.definitions.subSampling[xSampling]
			yMode = self.definitions.subSampling[ySampling]
			mode = C.c_int(xMode | yMode)
			self._errCheck(self.dll.is_SetSubSampling(self.handle, \
				mode))
			self.binning = binning
		
		# update frame memory:
		self.setRegion(self.region)
		
	def setMode(self, sequentialMode = True):
		"""Only sequentialMode is provided."""
		self.sequentialMode = True
		
	def setColorMode(self, mode):
		self._errCheck(self.dll.is_SetColorMode(self.handle, \
			C.c_int(mode)))
	
	def acquireFrame(self):
		wait = C.c_int(self.definitions.IS_DONT_WAIT)
		self._errCheck(self.dll.is_FreezeVideo(self.handle, wait))
	
	def checkAcquisitionReady(self):
		status = C.c_int(0)
		self._errCheck(self.dll.is_IsVideoFinish(self.handle, \
			C.byref(status)))
		return status.value == self.definitions.IS_VIDEO_FINISH
	
	def abortCurrentAcquisition(self):
		wait = self.definitions.IS_FORCE_VIDEO_STOP
		self._errCheck(self.dll.is_StopLiveVideo(self.handle, wait))
	
	def getData(self):
		self.setAcquisitionTime()
		
		shape = N.array(self.getFrameSize())
		frame = N.zeros(shape, dtype = N.uint8)
		C.memmove(frame.__array_interface__['data'][0], \
			self.bufferAddress.value, shape.prod())
		return frame.astype(N.int16)
