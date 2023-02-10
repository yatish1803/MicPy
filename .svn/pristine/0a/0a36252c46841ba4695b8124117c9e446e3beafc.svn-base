#***** DCAMCamera.py *****

# This file contains the DCAMCamera class that can be used to
# control cameras that provide a DCAM interface.

# python libraries:
import numpy as N
import ctypes as C

# MicPy imports:
from MicroscopyPython import Definitions, Settings
from MicroscopyPython.Cameras import Camera

import threading
import time
from MicroscopyPython.Core import info


class DCAMCamera(Camera):
	def __init__(self, expTime = 10e-3, region = (0, 1, 0, 1), \
		binning = (1, 1), sequentialMode = True):
		
		Camera.__init__(self)
		
		self.model = 'Hamamatsu Orca C8484 - 05G'
		self.expTime = expTime
		self.region = region
		self.binning = binning
		self.sequentialMode = sequentialMode
		self.gain = 0
		self.trigMode = None
		self.trigPol = None
		
		path = Settings.Cameras.DCAMCamera.STIRF.dllpath
		self.dll = C.windll.LoadLibrary(path)
		
		self.handle = 0
	
	def open(self):
		
		self.hInstance = C.windll.kernel32.GetModuleHandleA(0)
		numberOfCameras = C.c_long()
		self._errCheck(self.dll.dcam_init(self.hInstance, \
			C.byref(numberOfCameras), 0))
		
		self.handle = C.c_long()
		self._errCheck(self.dll.dcam_open(C.byref(self.handle), 0, 0))
		
##		# get chipsize:
##		iCmd = C.c_uint(Definitions.Cameras.DCAMCamera.\
##		 others['DCAM_IDMSG_GETPARAM'])
##		# eight values:
##		# cbsize, id, iflag, oflag, hpos, vpos, hsize, vsize
##		param = N.zeros(8, dtype = N.uint32)
##		
##		# 8 longs with 4 bytes each:
##		size = 8 * 4
##		param[0] = size
##		param[1] = Definitions.Cameras.DCAMCamera.\
##		 others['DCAM_IDPARAM_SUBARRAY']
##		
##		self._errCheck(self.dll.dcam_extended(self.handle, iCmd, \
##			param.__array_interface__['data'][0], C.c_int16(size)))
##		
##		self.chipSize = (param[7], param[6])
		
		# region can only be set in certain steps:
		# hPosUnit, vPosUnit, hUnit, vUnit 
		# -> these must be read from the camera
		iCmd = C.c_uint(Definitions.Cameras.DCAMCamera.\
		 others['DCAM_IDMSG_GETPARAM'])
		# 11 values: DCAM_HDR_PARAM and
		# binning [in], hmax, vmax, hposunit, vposunit, hunit, vunit [all out]
		param = N.zeros(11, dtype = N.uint32)
		# 11 longs (4byte)
		size = 11 * 4
		param[0] = size
		param[1] = Definitions.Cameras.DCAMCamera.\
		 others['DCAM_IDPARAM_SUBARRAY_INQ']
		
		self._errCheck(self.dll.dcam_extended(self.handle, iCmd, \
		param.__array_interface__['data'][0], C.c_int16(size)))
		
		# according to PVCam: chipsize = (lines, columns), e.g. (1344,1024)
		self.chipSize = N.array((param[6],param[5]))
		
		self.hPosUnit = param[7]
		self.vPosUnit = param[8]
		self.hUnit = param[9]
		self.vUnit = param[10]
		
		# set Parameters
		self.setParams(self.expTime, self.region, self.binning, \
		  self.sequentialMode)
		
		self.opened = True
	
	def close(self):
		
		self.dll.dcam_close(self.handle)
		self.dll.dcam_uninit(self.hInstance, 0)
		
		self.opened = False
	
	def setParams(self, expTime, region, binning, sequentialMode):
		"""
		
		@param expTime: exposure time in seconds
		@type expTime: Float
		
		@param region: region of the chip to acquire from
		@type region: (row1, row2, col1, col2)
		
		@param binning: only square binning is supported
		@type binning: (bin, bin)"""
		self._errCheck(self.dll.dcam_idle(self.handle))
		self._errCheck(self.dll.dcam_freeframe(self.handle))
		
		assert binning[0] == binning[1]
		
		#self.region = N.asarray(region)
		self.binning = N.asarray(binning)
		
		# set region
		
		# format region = (x1, x2, y1, y2)
		# format dcamregion = (x1, y1, dx, dy)
		hsize = region[3] - region[2]
		vsize = region[1] - region[0]		
		DCAMregion = N.zeros(4, dtype = N.uint32)
		
		# this conversion generally leads to 
		# - a shift to the upper left and
		# - a smaller area being recorded that initially specified
		# one could include some rounding at this point...
		DCAMregion[0] = region[2] - N.mod(region[2], self.hPosUnit)
		DCAMregion[1] = region[0] - N.mod(region[0], self.vPosUnit)
		DCAMregion[2] = hsize - N.mod(hsize, self.hUnit) + self.hUnit
		DCAMregion[3] = vsize - N.mod(vsize, self.vUnit) + self.vUnit
		if DCAMregion[2] < self.hUnit:
			DCAMregion[2] = self.hUnit
		if DCAMregion[3] < self.vUnit:
			DCAMregion[3] = self.vUnit
		
		iCmd = C.c_uint(Definitions.Cameras.DCAMCamera.\
		 others['DCAM_IDMSG_SETPARAM'])
		size = 8 * 4
		param = N.zeros(8, dtype = N.uint32)
		param[0] = size
		param[1] = Definitions.Cameras.DCAMCamera.\
		 others['DCAM_IDPARAM_SUBARRAY']
		param[2] = 15	#dec for bin: 1111 - set write flags for 4 variables
		param[4:] = DCAMregion #(hpos, vpos, hsize, vsize)
		self._errCheck(self.dll.dcam_extended(self.handle, iCmd, \
			param.__array_interface__['data'][0], C.c_int16(size)))
		
		self.region = N.array(( \
			DCAMregion[1], DCAMregion[1] + DCAMregion[3] - 1, \
			DCAMregion[0], DCAMregion[0] + DCAMregion[2] - 1))		
		
		self.cameraRegion = self.region
		
		# set binning
		binningParam = C.c_long(binning[0])
		self._errCheck(self.dll.dcam_setbinning(self.handle, binningParam))
		
		self._errCheck(self.dll.dcam_precapture(self.handle, \
		 Definitions.Cameras.DCAMCamera.captureMode[ \
		  'ccCapture_Sequence']))
		
		# set exposure time
		expTimeParam = C.c_double(expTime)
		self._errCheck(self.dll.dcam_setexposuretime(self.handle, \
			expTimeParam))
		self.expTime = expTime
		
		# reserve 3 frames because camera-internally we are in
		# sequence-mode:
		self._errCheck(self.dll.dcam_allocframe(self.handle, C.c_long(3)))
		
		self.frame = N.zeros(self.getFrameSize(), dtype = N.uint16)
		
		# set triggermode: 'software' to operate the camera in the
		# 'MicPy-Sequential-Mode' 
		if sequentialMode:
			self.setTrigger('software')
			
		# puts the camera in busy-mode
		self._errCheck(self.dll.dcam_capture(self.handle))
		
	def acquireFrame(self):
		"""Initiates the image capturing process.
		
		camera must be in the 'busy' status. 
		dcam_firetrigger() sends the signal to start with the 
		acquisition of an image with the given exposure-time.
		It ensures that the image acquisition starts NOW."""
		
		self._errCheck(self.dll.dcam_firetrigger(self.handle))	   
	
	def checkAcquisitionReady(self):
		"""Checks whether image acquisition has been accomplished. 
		For now this method just waits until image acquisition has 
		been terminated. This should not be the long term solution as 
		it doesn't coincide with the concept of the camera-manager and 
		its 'waitForFrame'-method. """
		
		waitStatus = C.c_uint32( \
		 Definitions.Cameras.DCAMCamera.waitEvents['DCAM_EVENT_FRAMEEND']) 
		waitingTime = C.c_uint32(10000)
		event = C.c_uint32(0)
#		self._errCheck(self.dll.dcam_wait(self.handle, \
#		 C.byref(waitStatus), waitingTime, event ))
#		
#		Aenderung FJ ...
		self.acquisitionFailed = not self.dll.dcam_wait(self.handle,C.byref(waitStatus), waitingTime, event )
#		self._errCheck(not self.acquisitionFailed) 
# 		AEnderung Ende

		return True
	
#	def checkAcquisitionReady(self):
#		newestFrameIndex = C.c_long(0)
#		frameCount = C.c_long(0)
#		self._errCheck(self.dll.dcam_gettransferinfo(self.handle, \
#			C.byref(newestFrameIndex), C.byref(frameCount)))
#
#		return newestFrameIndex.value == 0
	
	def checkExposureReady(self):
		"""Checks whether exposure has been finished. """
		waitStatus = C.c_uint32( \
		 Definitions.Cameras.DCAMCamera.waitEvents['DCAM_EVENT_VVALIDBEGIN'])
		waitingTime = C.c_uint32(2000)
		event = C.c_uint32(0)
		self._errCheck(self.dll.dcam_wait(self.handle, \
		 C.byref(waitStatus), waitingTime, event))
		return True
	
	def getData(self):
		"""Gets the data from the latest acquired image and returns
		a copy of that frame."""
		self.setAcquisitionTime()
		
		source = C.c_voidp()
		sourceRow = C.c_long(0)
		self.frame = N.empty(self.getFrameSize(), dtype = N.int16)
		
		# get address of last frame (index -1):
		self._errCheck(self.dll.dcam_lockdata(self.handle, \
			C.byref(source), C.byref(sourceRow), -1))
		
		C.memmove(self.frame.__array_interface__['data'][0], \
			source.value, N.array(self.frame.shape).prod() * 2)
		
		self._errCheck(self.dll.dcam_unlockdata(self.handle))
		
		return self.frame.copy()
		

	def getTrigger(self):
		"""This function returns the trigger mode and trigger polarity from the 
		camera.
		Internal: 1, Edge: 2, Level: 4, Software: 32
		
		@return: 2-tuple of strings"""
		
		trigMode = C.c_long(0)
		trigPol = C.c_long(0)
		
		self._errCheck(self.dll.dcam_gettriggermode(self.handle, \
			C.byref(trigMode)))
		self._errCheck(self.dll.dcam_gettriggerpolarity(self.handle, \
			C.byref(trigPol)))
		
		self.trigPol = Definitions.Cameras.DCAMCamera.triggerModeInv[trigPol]
		self.trigMode = Definitions.Cameras.DCAMCamera.triggerModeInv[trigMode]
		return (self.trigMode, self.trigPol)
		
	def setTrigger(self, mode, polarity = 'neg'):
		"""
		This function sets the trigger mode of the camera.
		
		@param mode: Internal: 'internal', Edge: 'edge', 
					Level: 'level', Software: 'software'
		@type mode: string
		
		@param polarity: In EDGE mode, imaging begins at the 
			rising/falling edge with positive/negative logic, 
			respectively. In LEVEL mode, exposure time is high/low 
			level with positive/negative logic, respectively. 
			Set to: 'neg' for negative and 'pos' for positive polarity.
		@type polarity: string"""
		
		#Internal: 'DCAM_TRIGMODE_INTERNAL', 
		#Edge: 'DCAM_TRIGMODE_EDGE',
		#Level: 'DCAM_TRIGMODE_LEVEL'
		#Software: 'DCAM_TRIGMODE_SOFTWARE'
		
		self.trigMode = mode
		self.trigPol = polarity
		
		trigMode = C.c_long(0)
		trigPol = C.c_long(0)
		
		trigMode = Definitions.Cameras.DCAMCamera.triggerMode[ \
		 mode]
		trigPol = Definitions.Cameras.DCAMCamera.triggerMode[ \
		 polarity]
		
		self._errCheck(self.dll.dcam_settriggermode(self.handle, \
		 trigMode))
		if mode == 'level' or mode == 'edge':
			self._errCheck(self.dll.dcam_settriggerpolarity(self.handle, \
			 trigPol))
	
	def getStatus(self):
		"""Returns the status of the DCAM camera as a string."""
		
		status = C.c_uint32() 
		self._errCheck(self.dll.dcam_getstatus(self.handle, C.byref(status)))
		return Definitions.Cameras.DCAMCamera.status[status.value]
	
	def _errCheck(self, returnValue):
		
		if returnValue:
			return
		
		# else:
		errorString = C.create_string_buffer(500)
		self.dll.dcam_getlasterror(self.handle, errorString, 500)
		
		raise EnvironmentError, errorString.value
	
	def abortCurrentAcquisition(self):
		"""Aborts the current image acquisition. Should be called 
		when checkAcquisitionReady takes too long due to some error.
		"""
		self._errCheck(self.dll.dcam_idle(self.handle))
		
	def getExtendedIDFeatureParam(self, IDFeature):
		"""Gets the current status/value of the specified ID-feature. 
		
		@param IDFeature: specifies the ID-feature parameter. 
			  The current camera (Hamamatsu Orca C8484-05G) supports
			  'gain' (=contrast), 'gamma', 'exposureTime' (=shutter) 
			  and 'lightmode'.
		@type IDFeature: string"""
		
		iCmd = C.c_uint(Definitions.Cameras.DCAMCamera. \
		 others['DCAM_IDMSG_GETPARAM'])
		
		size = 7 * 4
		param = N.zeros(7, dtype=N.uint32)
		
		# 0-3 is the header
		param[0] = size
		param[1] = Definitions.Cameras.DCAMCamera. \
		 others['DCAM_IDPARAM_FEATURE']
		param[2] = 7	# iFlag, 7 as in the example, don't know why
		param[3] = 0	# 0Flag, 0 as in the example, don't know why
		param[4] = Definitions.Cameras.DCAMCamera. \
		 extendedIDFeatures[IDFeature]
		
		self._errCheck(self.dll.dcam_extended(self.handle, iCmd, \
		 param.__array_interface__['data'][0], C.c_uint16(size)))	
		returnValue = N.fromstring(param[6].tostring(), N.float32)[0]
			
		if IDFeature=='exposureTime':
			return returnValue, 'seconds'
		elif returnValue==0.0:
			return 'off'
		else:
			return 'on'
		
	def setExtendedIDFeatureParam(self, IDFeature, value):
		"""Sets the current status/value of the specified ID-feature.
		
		@param IDFeature: specifies the ID-feature parameter. 
			  The current camera (Hamamatsu Orca C8484-05G) supports
			  'gain' (=contrast), 'gamma', 'exposureTime' (=shutter) 
			  and 'lightmode'.
		@type IDFeature: string
		@param value: for 'gain', 'gamma' and 'lighmode': 
					  0 = off, 1 = on
					  for 'exposureTime' 1e-5 - 1 seconds
		@type value: float"""
		
		iCmd = C.c_uint(Definitions.Cameras.DCAMCamera. \
		 others['DCAM_IDMSG_SETPARAM'])
		
		size = 7 * 4
		param = N.zeros(7, dtype=N.uint32)
		
		# 0-3 is the header
		param[0] = size
		param[1] = Definitions.Cameras.DCAMCamera. \
		 others['DCAM_IDPARAM_FEATURE']
		param[2] = 7	# iFlag, 7 as in the example, don't know why
		param[3] = 0	# 0Flag, 0 as in the example, don't know why
		param[4] = Definitions.Cameras.DCAMCamera. \
		 extendedIDFeatures[IDFeature]
		param[5] = 2	# DCAM_FEATURE_FLAGS_MANUAL
		param[6] = N.fromstring(N.float32(value).tostring(), N.uint32)
		
		self._errCheck(self.dll.dcam_extended(self.handle, iCmd, \
		 param.__array_interface__['data'][0], C.c_int16(size)))
		
		if IDFeature == 'gain':
			self.gain = value
		
	def getExtendedIDFeatureInfo(self, IDFeature):
		"""Gets information about the specified ID-feature.
		
		Using param[10:26].tostring() one could acces the units; it's
		seconds for the exposure time.
		
		@param IDFeature: the ID-feature to get information about. 
			  For the current camera (Hamamatsu Orca C8484-05G) these 
			  are: 'gain' (=contrast), 'gamma', 'exposureTime' 
			  (=shutter) and 'lightmode'. 
		@type IDFeature: string"""
		
		iCmd = C.c_uint(Definitions.Cameras.DCAMCamera. \
		 others['DCAM_IDMSG_GETPARAM'])
		
		size = 26 * 4
		param = N.zeros(26, dtype=N.uint32)
		
		param[0] = size
		param[1] = Definitions.Cameras.DCAMCamera.\
 		 others['DCAM_IDPARAM_FEATURE_INQ']
 		param[2] = 7  # iFlag
 		param[3] = 0  # oFlag
 		param[4] = Definitions.Cameras.DCAMCamera. \
 		 extendedIDFeatures[IDFeature]
 		 
 		self._errCheck(self.dll.dcam_extended(self.handle, iCmd, \
		 param.__array_interface__['data'][0], C.c_uint16(size)))
		
		returnDict = { \
		 'min' : N.fromstring(param[6].tostring(), N.float32)[0],
		 'max' : N.fromstring(param[7].tostring(), N.float32)[0],
		 'step' : N.fromstring(param[8].tostring(), N.float32)[0],
		 'defaultValue' : N.fromstring(param[9].tostring(), \
						   N.float32)[0]}
		
		return returnDict
	
	def getReadOutTime(self):
		"""Inquiring the read-out time of the camera. """
		
		iCmd = C.c_uint(Definitions.Cameras.DCAMCamera. \
		 others['DCAM_IDMSG_GETPARAM'])
		
		size = 6 * 4
		param = N.zeros(6, dtype = N.uint32)
		
		param[0] = size
		param[1] = Definitions.Cameras.DCAMCamera. \
		 others['DCAM_IDPARAM_FRAME_READOUT_TIME_INQ']
		
		self._errCheck(self.dll.dcam_extended(self.handle, iCmd, \
		 param.__array_interface__['data'][0], C.c_uint16(size)))
		
		return N.fromstring((param[4].tostring() + \
		 param[5].tostring()), N.float64)[0], 'seconds'
		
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
			'gain' : self.gain,
			'trigger_mode' : self.trigMode,
			'trigger_polarity' : self.trigPol}
		return params

	def setExpTime(self, expTime):
		# set exposure time
		expTimeParam = C.c_double(expTime)
		self._errCheck(self.dll.dcam_setexposuretime(self.handle, \
			expTimeParam))
		self.expTime = expTime
#===============================================================================
# below functions and classes are added for the ScanMirror TIRFSIM setup
#===============================================================================
class DCAMCameraExtended(DCAMCamera):
	def __init__(self, expTime, region, binning, sequentialMode):
		DCAMCamera.__init__(self, expTime, region, binning, sequentialMode)
	
	def waitForAcquisition(self):
		"""Wait for frame acquisition with timeout.
		
		This method will call 
		self.checkAcquisitionReady() repeatedly in an extra thread until
		it returns True. A reasonable sleep time is set. This
		sleep time is 1.5 times the expected time. The expected
		time is the sum of the exposition time and the
		readout time. The readout time is estimated to 2e-6
		times the number of pixels.
		
		If a camera can execute a callback function after acquisition, it can
		call 
			self.acquisitionReadyEvent.set()
		and waitForAcquisition(self) can be overwritten with
			self.acquisitionReadyEvent.wait()
			self.acquisitionReadyEvent.clear()
		for a more efficient acquisition checking. Refer to AxioCam class as 
		an example."""
		self.waitForAcquisitionThread = WaitForAcquisitionThread(self)
		self.waitForAcquisitionThread.start()
		return True	
	
	def checkAcquisitionReady(self,timeout = 10000):
		""" Call dll.AT_WaitBuffer() with a given timeout.
		If frame was acquired, queue new buffer
		else abort acquisition.
		
		@param timeout: Timeout for AT_WaitBuffer in !!ms!!
		@type timeout:    int"""
		
		bufadr = C.c_longlong(0)
		bufsize = C.c_uint(0)
		
		waitStatus = C.c_uint32( \
		 			Definitions.Cameras.DCAMCamera.waitEvents['DCAM_EVENT_FRAMEEND']) 
		waitingTime = C.c_uint32(10000)
		event = C.c_uint32(0)
		self._errCheck(self.dll.dcam_wait(self.handle, \
		 C.byref(waitStatus), waitingTime, event ))
		
		waitStatus = C.c_uint32( \
		 			Definitions.Cameras.DCAMCamera.waitEvents['DCAM_EVENT_FRAMEEND'])
		waitingTime = C.c_uint32(timeout)
		event = C.c_uint32(0)
		
		#self._errCheck(self.dll.dcam_wait(self.camHandle,C.byref(waitStatus), waitingTime, event ))
		self.acquisitionFailed = not self.dll.dcam_wait(self.handle, \
									C.byref(waitStatus), waitingTime, event)
		
		self._errCheck(not self.acquisitionFailed) 

		if not self.acquisitionFailed:
			self.setAcquisitionTime()
			#self._queueBuffer(self.buffer, self.imgsb)
			self.acquisitionReadyEvent.set()        
		else:
			if self.acqStarted:
				self.abortCurrentAcquisition()
				info('Orca Flash info: Acquisition aborted, ran into timeout waiting for buffer...')
			self.acquisitionReadyEvent.set() 
			
	
class WaitForAcquisitionThread(threading.Thread):
	def __init__(self, camera, timeout = 10):
		threading.Thread.__init__(self)
		self.camera = camera
		self.timeout = timeout
	
	def run(self):
		numberOfPixels = self.camera.getFrameSize().prod()			
		#timePerPixel = 1e-6
		readoutTime = numberOfPixels * self.camera.readoutTimePerPixel
		expectedTime = self.camera.expTime + readoutTime
		#limit lowest timeout to 100 ms:
		sleepTime = max(expectedTime, 0.5)/100
		
		acquisitionFailed = True
		start = time.clock()
		while time.clock() < start + self.timeout:
			if self.camera.checkAcquisitionReady():
				acquisitionFailed = False
				break
			time.sleep(sleepTime)
		if acquisitionFailed:
			self.camera.abortCurrentAcquisition()
			info('Camera: Acquisition is aborted...')
		self.camera.acquisitionFailed = acquisitionFailed