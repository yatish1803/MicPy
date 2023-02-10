#***** UEyeCamera.py *****

# This file contains the definition of the UEyeCamera class that can
# be used to control IDS uEye cameras.

# python libraries:
import numpy as N
import ctypes as C
from time import sleep

# MicPy imports:
from MicroscopyPython import Definitions
from MicroscopyPython.Core import warning
from MicroscopyPython.Cameras import Camera

# PyUeye import:
from pyueye import ueye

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


# ++++++++ pyUeye implementation 2018
class UEyeUI3881(Camera):
	"""Class that represents an IDS uEye camera using the pyUEye wrapper.
	Tested with UI-3881LE-M-GL in setup B4	
	"""
	def __init__(self, settings, expTime = 10e-3,region = [0, 1, 0, 1], binning = (1, 1), flipped = (False, False), sequentialMode = True):
		Camera.__init__(self)
		
		self.ueye = ueye
		self.settings = settings
		self.definitions = Definitions.Cameras.UEyeUI3881

		self.opened = False
		self.magnification = self.settings.magnification
		self.expTime = expTime
		self.region = N.asarray(region)
		self.binning = N.asarray(binning)
		self.sequentialMode = sequentialMode
		self.flipped = N.asarray(flipped)
		self.maxValue = 2**12
		self.pxClock = self.settings.pxClock #self.definitions.minClockFreq
		self.rectAOI = None
		
		
		self.sensorinfo = ueye.SENSORINFO()
		self.camerainfo = ueye.CAMINFO()
		
		self.bufferAddress = ueye.c_mem_p()
		self.bufferId = ueye.c_int(0)
	
	def _errCheck(self, returnValue):
		if returnValue != 0:
			raise EnvironmentError, repr(returnValue)
		
	def open(self):
		if self.opened:
			warning("UEyeCamera: Warning, trying to " + \
				"open an open device")
		
		self.handle = ueye.HIDS(0)
		
		self._errCheck(ueye.is_InitCamera(self.handle, None))
		self.opened = True
		
		self.getSensorParams()
				
		self.setColorMode(ueye.IS_CM_MONO12) # MONO12 Bit
		self.setDisplayMode(ueye.IS_SET_DM_DIB)
		self.setPixelClock(self.pxClock)
		self.setParams(self.expTime, self.region, self.binning, self.sequentialMode)
		
		self.allocImageMem() # allocate memory for a frame
		
		
	def close(self):
		if not self.opened:
			warning("UEyeCamera: Warning, trying to " + \
				"close a non-open device")
		if ueye.is_GetActiveImageMem(self.handle, self.bufferAddress, self.bufferId) == 0:
			self._errCheck(ueye.is_FreeImageMem(self.handle, self.bufferAddress, self.bufferId)) 
			self._errCheck(ueye.is_ExitCamera(self.handle))
		self.opened = False
	
	def getSensorParams(self):
		
		self._errCheck(ueye.is_GetSensorInfo(self.handle, self.sensorinfo))
		self._errCheck(ueye.is_GetCameraInfo(self.handle, self.camerainfo))
		
		self.chipSize[0] = self.sensorinfo.nMaxHeight
		self.chipSize[1] = self.sensorinfo.nMaxWidth
	
	def getAllowedCameraRegion(self, region):
		# for some reason only quadratic AOI seem to work right now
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
		
	def setParams(self, expTime, region, binning, sequentialMode):
		self.setRegion(region)
		self.setBinning(binning)
		self.setMode(sequentialMode)
		self.setExpTime(expTime)
	
	def allocImageMem(self):
		""" Allocate image memory according to AOI size and color depth """
		if ueye.is_GetActiveImageMem(self.handle, self.bufferAddress, self.bufferId) == 0:
			self._errCheck(ueye.is_FreeImageMem(self.handle, self.bufferAddress, self.bufferId))
		
		bitsPerPixel = ueye.c_int(16) # depends on color mode, see reference handbook
		
		
		self._errCheck(ueye.is_AllocImageMem(self.handle, self.rectAOI.s32Width.value, self.rectAOI.s32Height.value, \
											bitsPerPixel.value, self.bufferAddress, self.bufferId))
		self._errCheck(ueye.is_SetImageMem(self.handle, self.bufferAddress, self.bufferId))
		
		sleep(1) # sleep for approx. 1s (somehow needed to allocate memory properly)
		
	def setRegion(self, region):
		# toDo: use getAllowedCameraRegion() to make sure the AOI can be set
		self.rectAOI = ueye.IS_RECT()
		self.rectAOI.s32X = ueye.int(region[0])					# AOI position in x
		self.rectAOI.s32Y = ueye.int(region[2])					# AOI position in y
		self.rectAOI.s32Width = ueye.int(region[1]-region[0])	# AOI width
		self.rectAOI.s32Height = ueye.int(region[3]-region[2])	# AOI height
				
		self._errCheck(ueye.is_AOI(self.handle, ueye.IS_AOI_IMAGE_SET_AOI, self.rectAOI, ueye.sizeof(self.rectAOI)))
		
				
	def getRegion(self):
		region = [0,0,0,0]
		self._errCheck(ueye.is_AOI(self.handle, ueye.IS_AOI_IMAGE_GET_AOI, self.rectAOI, ueye.sizeof(self.rectAOI)))
						
		region[0] = self.rectAOI.s32X.value						# AOI top boundary
		region[1] = self.rectAOI.s32Height.value + region[0]	# AOI left boundarys
		region[2] = self.rectAOI.s32Y.value						# AOI bottom boundary
		region[3] = self.rectAOI.s32Width.value + region[2]		# AOI right boundary

		
		self.region = region
		return region
		
		
	def setExpTime(self, expTime):
		""" sets exposure time and writes actual exposure time into self.expTime """
		time = ueye.c_double(expTime * 1e3)
		self._errCheck(ueye.is_Exposure(self.handle, ueye.IS_EXPOSURE_CMD_SET_EXPOSURE, time, ueye.sizeof(time)))
		self.expTime = time.value * 1e-3
	
	def setBinning(self, binning):
		"""Some UEye models do not provide binning, nor 
		subsampling."""

		binning = N.array(binning)
		
		if self.settings.canDoBinning:
			xBinningMode = [ueye.IS_BINNING_DISABLE, 
				ueye.IS_BINNING_2X_VERTICAL, 
				ueye.IS_BINNING_3X_VERTICAL, 
				ueye.IS_BINNING_4X_VERTICAL,
				ueye.IS_BINNING_5X_VERTICAL,
				ueye.IS_BINNING_6X_VERTICAL,
				][binning[0] - 1]
				
			yBinningMode = [ueye.IS_BINNING_DISABLE, 
				ueye.IS_BINNING_2X_HORIZONTAL, 
				ueye.IS_BINNING_3X_HORIZONTAL, 
				ueye.IS_BINNING_4X_HORIZONTAL,
				ueye.IS_BINNING_5X_HORIZONTAL,
				ueye.IS_BINNING_6X_HORIZONTAL,
				][binning[1] - 1]
				
			retX = ueye.is_SetBinning(self.handle,xBinningMode)
			retY = ueye.is_SetBinning(self.handle,yBinningMode)
			if (retX == ueye.IS_NOT_SUPPORTED) or (retY == ueye.IS_NOT_SUPPORTED): 
				warning("UEyeCamera: Binning not supported!")
			
			
		if self.settings.canDoSubsampling:
			xSamplingMode = [ueye.IS_SUBSAMPLING_DISABLE, 
				ueye.IS_SUBSAMPLING_2X_VERTICAL, 
				ueye.IS_SUBSAMPLING_3X_VERTICAL, 
				ueye.IS_SUBSAMPLING_4X_VERTICAL,
				ueye.IS_SUBSAMPLING_5X_VERTICAL,
				ueye.IS_SUBSAMPLING_6X_VERTICAL,
				][binning[0] - 1]
				
			ySamplingMode = [ueye.IS_BINNING_DISABLE, 
				ueye.IS_SUBSAMPLING_2X_HORIZONTAL, 
				ueye.IS_SUBSAMPLING_3X_HORIZONTAL, 
				ueye.IS_SUBSAMPLING_4X_HORIZONTAL,
				ueye.IS_SUBSAMPLING_5X_HORIZONTAL,
				ueye.IS_SUBSAMPLING_6X_HORIZONTAL,
				][binning[1] - 1]
				
			retX = ueye.is_SetSubSampling(self.handle,xSamplingMode)
			retY = ueye.is_SetSubSampling(self.handle,ySamplingMode)
			if (retX == ueye.IS_NOT_SUPPORTED) or (retY == ueye.IS_NOT_SUPPORTED): 
				warning("UEyeCamera: Subsampling not supported!")
		
		self.setRegion(self.region)
		
		
	def setMode(self, sequentialMode = True):
		"""Only sequentialMode is provided."""
		self.sequentialMode = True
		
	def setColorMode(self, mode):
		self._errCheck(ueye.is_SetColorMode(self.handle, mode))
		
	def setDisplayMode(self, mode):
		self._errCheck(ueye.is_SetDisplayMode(self.handle, mode))
		
	def setPixelClock(self, pxClock):
		# Set pixel clock
		if pxClock < self.definitions.minClockFreq or pxClock > self.definitions.maxClockFreq:
			warning("UEyeCamera: Invalid pixel clock")
		else:
			clock = ueye.c_uint(pxClock)
			self._errCheck(ueye.is_PixelClock(self.handle, ueye.IS_PIXELCLOCK_CMD_SET, clock, ueye.sizeof(clock)))
			self.getPixelClock()	# check if clock was set
			
	def getPixelClock(self):
		clock = ueye.c_uint(0)
		self._errCheck(ueye.is_PixelClock(self.handle, ueye.IS_PIXELCLOCK_CMD_GET, clock, ueye.sizeof(clock)))
		self.pxClock = clock.value
	
	def acquireFrame(self):
		# make sure to allocate memory first, don't forget to free memory afterwards
		self._errCheck(ueye.is_FreezeVideo(self.handle, ueye.IS_DONT_WAIT))
		
	def checkAcquisitionReady(self):
		status = ueye.c_int(0)
		self._errCheck(ueye.is_IsVideoFinish(self.handle, status))
		return status.value == ueye.IS_VIDEO_FINISH
	
	def abortCurrentAcquisition(self):
		self._errCheck(ueye.is_StopLiveVideo(self.handle, ueye.IS_FORCE_VIDEO_STOP))
	
	def getData(self):
		
		self.setAcquisitionTime()
		
		shape = N.array(self.getFrameSize())
		
		frame = N.zeros(shape, dtype = N.int16)
		ueye.is_CopyImageMem(self.handle, self.bufferAddress, self.bufferId, frame.__array_interface__['data'][0])
				
		return frame
	
