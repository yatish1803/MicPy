

import numpy as N
import pylab as P
import ctypes as C
from time import sleep
import thread

from MicroscopyPython import Definitions, Settings
from MicroscopyPython.Cameras import Camera
from MicroscopyPython.Core import info, warning


class AndorClara(Camera):

	def __init__(self, settings, expTime = 10e-3, \
		region = (346, 692, 464, 928), binning = (1, 1), \
		flipped = (False, False), sequentialMode = False, \
		defaultTargetChipTemp = 0):
		
		# seuquentialMode uses continiousMode, except that frames are not grabbed
		# continuously from the camera. Instead, a software trigger is send to be sure
		# when a frame is acquired. 
		
		# default region = center quadrant defined by self.chipSize.
		
		# region = (top, bottom, left, right)
		#	-> work with that convention and pass to the camera 
		#	   whatever it needs (see setParams()).
		#	   This convention means for AndorCam fullchip
		#	   (see self.chipSize): (1, 1040, 1, 1392)
		
		Camera.__init__(self)
		
		## initialized variables:
		self.settings = settings
		self.expTime = expTime
		self.region = N.asarray(region)
		self.binning = N.asarray(binning)
		self.flipped = flipped
		self.sequentialMode = sequentialMode
		self.targetChipTemp = defaultTargetChipTemp
		self.preAmpGain = 1

		## other variables, mainly for later use
		self.acquisitionReady = False
		self.cameraRegion = self.region.copy()
		self.chipSize = Definitions.Cameras.AndorClara.chipSize
		self.continiousAcquisition = not self.sequentialMode
		self.magnification = settings.magnification
		self.numberOfLastAcquiredImage = 0
		self.objectives = settings.objectives
		self.shutdownInProgress = False
		self.shutdownLock = thread.allocate_lock()
		self.readoutTimePerPixel = settings.readoutTimePerPixel
		self.dllPath = Settings.Cameras.AndorClara.dllPath
		
		if hasattr(settings, 'objectives'):
			self.objectives = self.settings.objectives
			self.activeObjectiveKey = self.settings.defaultObjectiveKey
			self.magnification = self.getMagnification()
		
		if hasattr(settings, 'shift'):
			self.shift = settings.shift
		
	def open(self):
		if self.opened:
			warning('AndorClara: Warning, ' + \
				'trying to open an open camera')
			return
		
		# If camera shutdown is in progress interrupt
		# it and wait for success.
		if self.shutdownInProgress == True:
			self.shutdownInProgress = False
			self.shutdownLock.acquire()
		
		try:
			self.dll = C.windll.LoadLibrary(self.dllPath)
		except OSError:
			self.dll = None
			warning('Camera: dll could not be opened')
		self._errCheck(self.dll.Initialize(self.dllPath))
		
		minTargetChipTemp = C.c_int32()
		maxTargetChipTemp = C.c_int32()
		self._errCheck(self.dll.GetTemperatureRange(\
			C.addressof(minTargetChipTemp),\
			C.addressof(maxTargetChipTemp)))
		self.minTargetChipTemp = minTargetChipTemp.value
		self.maxTargetChipTemp = maxTargetChipTemp.value
		self.setChipTemp(self.targetChipTemp)
		self.switchCoolerOn()
		self.setVibrationFreeCoolingMode(False)
		
		self.opened = True
		self.setBitDepth()
		self.setSpeedMode()
		self.setReadMode()
		self.setTriggerMode()
		self.setParams(self.expTime, self.region, self.binning, \
			self.sequentialMode)
	
	def checkCameraStatus(self, status):
		"""Checks whether camera is in a certain status. See Definitions for 
		all possibilities.
		@type status: String"""  
		return Definitions.Cameras.AndorClara.errorCodes[ \
			self.getCameraStatus()] == status
	
	def close(self):
		"""Closes the camera and calls shutdown() via a thread.
		Shutdown() then waits until chip temperature has rissen
		to 0 degree before really shuting down the device.
		
		DO NOT POWER OFF THE CAMERA BEFORE SHUTDOWN PROCESS HAS FINISHED!!!
		THIS WOULD DESTROY THE CAMERA CHIP!"""
		
		if self.opened == False:
			warning('AndorClara: Warning, ' + \
				'trying to close a closed camera. Maybe shutdown in progress?')
			return
		
		if self.checkCameraStatus('DRV_ACQUIRING') or self.continiousAcquisition:
			self.abortAcquisition()
		
		self.setChipTemp(10)
		self.shutdownInProgress = True
		thread.start_new_thread(self.shutdown, ())
		self.opened = False
	
	def shutdown(self):
		"""Should not be called from shell when chip is cooled
		below 0 degree because function needs to sleep until
		chip temperature has rissen to 0 degree	in order to not
		damage the camera chip. Call close() instead.
		
		DO NOT POWER OFF THE CAMERA BEFORE SHUTDOWN PROCESS HAS FINISHED!!!
		THIS WOULD DESTROY THE CAMERA CHIP!"""
		
		temp = self.getChipTemp()
		if temp < 0 and self.shutdownInProgress == True:
			sleep(1)
			self.shutdown()
		elif temp < 0 and self.shutdownInProgress == False:
			self.shutdownLock.release()
		elif temp >= 0:
			self._errCheck(self.dll.ShutDown())
			self.shutdownInProgress = False
			info('Andor Clara can now be switched off')
	
	def setChipTemp(self, temp):
		""" Sets the new target chip temperature for the cooler.
		
		@param temp: New target chip temperature.
		@type temp: C.c_long"""
		
		if temp >= self.minTargetChipTemp and\
			temp <= self.maxTargetChipTemp:
			self.targetChipTemp = temp
			self._errCheck(self.dll.SetTemperature(C.c_int32( \
				self.targetChipTemp)))
		else:
			warning('Desired chip temperature out of range.')
		
	def getChipTemp(self):
		currentChipTemp = C.c_int32()
		self.dll.GetTemperature(C.addressof(currentChipTemp))
		return currentChipTemp.value
		
	def switchCoolerOn(self):
		"""Switches camera cooling on. Despite this, there is also the
			possibility to cool with and without an active fan.
			See setVibrationFreeCoolingMode()."""
			
		self._errCheck(self.dll.CoolerON())
		self.coolerOn = True

	def switchCoolerOff(self):
		"""Switches camera cooling off.  Despite this, there is also the
			possibility to cool with and without an active fan.
			See setVibrationFreeCoolingMode()."""
			
		self._errCheck(self.dll.CoolerOFF())
		self.coolerOn = False
		
	def setVibrationFreeCoolingMode(self, mode):
		"""Switches off the camera fan while maintaining the chip temperature.
		Switching of the fan for a long time could affect temperature
		stability. In off state, camera should be able to stably hold -40C.
		Camera cooling should be in on state -> switchCoolerOn().
		
		@param mode: Mode to be set.
		@type: bool."""
		fanMode = C.c_int32()
		if mode == True:
			fanMode.value = 2
		elif mode == False:
			fanMode.value = 0
		else:
			raise EnvironmentError, 'mode = True or False'
			return
		self.vibrationFreeCooling = mode
		self._errCheck(self.dll.SetFanMode(fanMode))
		
	def getCameraStatus(self):
		cameraStatus = C.c_int32()
		self._errCheck(self.dll.GetStatus(C.addressof(cameraStatus)))
		return cameraStatus.value

	def _errCheck(self, returnValue):
		"""Processes the return value of a called camera method. If 
		an error occurs, the error code is translated to its 
		description.
		
		@param returnValue: Return value of a camera method.
		@type returnValue: C.c_long""" 
		
		if returnValue == 20002:
			return
		raise EnvironmentError, \
			Definitions.Cameras.AndorClara.errorCodes[ \
			returnValue]
	
	def getFrameSizeFromCamera(self):
		"""Returns the size of the camera chip in pixel."""
		
		width = C.c_int32()
		height = C.c_int32()
		self._errCheck(self.dll.GetDetector(C.addressof(width), C.addressof(height)))
		return (width.value, height.value)
	
	def setBinning(self, binning):
		"""Only sets the binning factors in the software. Does not send
			the binning values to the camera. In command line operation
			execute setParams() afterwards or use it directly.
			
		@param binning: Binning values in horizontal (x) and vertical (y) \
						direction
		@type binning: (int, int)"""
		
		modX = P.mod(self.region[3] - self.region[2] + 1, \
				binning[1])
		modY = P.mod(self.region[1] - self.region[0] + 1, \
				binning[0])
		region = self.region.tolist()
		if not modX == 0:
			region[3] -= modX
			self.setAOI(region)
			warning('Horizontal size of region and binning do not fit.\
				Reduced size of region accordingly.')
		if not modY == 0:
			region[1] -= modY
			self.setAOI(region)
			info('Vertical size of region and binning do not fit.\
				Reduced size of region accordingly.')
		self.binning = N.asarray(binning)
	
	def setAOI(self, region):
		"""Sets the region of interest. As with setBinning, setAOI does not\
			directly send the region parameters to the camera. In command \
			line operation one has to execute setParams() afterwards. Using
			setParams() directly could be simpler."""
		
		# cameraManager counts from zero to pixels - 1 (see
		# CameraManagers.fullChip()), but AndorCam starts at 1.
		
		if region[2] == 0:
			region[2] += 1
			region[3] += 1
		if region[0] == 0:
			region[0] += 1
			region[1] += 1
			
		self.region = N.array(region, dtype = N.int)
		self.cameraRegion = self.region.copy()
	
	def setMode(self, sequentialMode):
		assert sequentialMode in [True, False]
		if sequentialMode:
			self.setAcquisitionMode('SingleScan')
		else:
			self.setAcquisitionMode('RunTillAbort')
			self._errCheck(self.dll.StartAcquisition())
		self.sequentialMode = sequentialMode
		self.continiousAcquisition = not self.sequentialMode
	
	def setParams(self, expTime, region, binning, sequentialMode):
		"""	If camera is acquiring (also valid in sequentialMode), acquisition 
		gets aborted! Eventually, this is not needed. 
		Check GetCapabilities function in AndorClara SDK.pdf"""
		
		if not self.opened:
			warning('AndorCam: Warning, ' + \
				'trying to set parameters of a ' + \
				'non-open camera')
			return
		if self.checkCameraStatus('DRV_ACQUIRING'):
			self.abortAcquisition()
				
		self.setAOI(region)
		self.setBinning(binning)
		self._setBuffer()
		
		# The way AndorCam needs the coordinates.
		xBin = C.c_int32(self.binning[0])
		yBin = C.c_int32(self.binning[1])
		xStart = C.c_int32(self.region[2])
		xEnd = C.c_int32(self.region[3])
		yStart = C.c_int32(self.region[0])
		yEnd = C.c_int32(self.region[1])
		self._errCheck(self.dll.SetImage(xBin, yBin, xStart, xEnd, yStart, yEnd))
		
		self.setExposureTime(expTime)
		self.setMode(sequentialMode)
		self.numberOfLastAcquiredImage = 0
		
		# Add horizintal pixel shift preamplifier gain to get lower
		# noise or higher dynamic range. 
	
	def setTriggerMode(self, mode = 'Internal'):
		""" Sets the trigger mode used by the camera.
		
		@param mode: trigger mode
		@type mode: 'Internal' (default, used by continuous mode),
					'External',
					'Software' (used in sequential mode)""" 
		triggerModes = Definitions.Cameras.AndorClara.triggerModes
		assert mode in triggerModes.iterkeys()
		value = triggerModes[mode]
		triggerMode = C.c_int32()
		triggerMode.value = value
		self._errCheck(self.dll.SetTriggerMode(triggerMode))
		self.triggerMode = mode
		
	def setAcquisitionMode(self, mode = 'RunTillAbort'):
		"""Sets the acquisition mode of the camera.
		
		@param mode: acquisition mode.
		@type mode: 'SingleScan' (default value)
					'Accumulate'
					'KineticSeries'
					'FastKinetics'
					'RunTillAbort'"""
		acquisitionModes = Definitions.Cameras.AndorClara.acquisitionModes
		assert mode in acquisitionModes.iterkeys()
		value = acquisitionModes[mode]
		acquisitionMode = C.c_int32()
		acquisitionMode.value = value
		self._errCheck(self.dll.SetAcquisitionMode(acquisitionMode))
		self.acquisitionMode = mode
	
	def setReadMode(self, mode = 'Image'):
		"""Sets the read out mode of the chip.
		
		@param mode: read out mode.
		@param type: 'FVB' (Full Vetical Binning)
					 'SingleTrack'
					 'MultiTrack'
					 'RandomTrack'
					 'Image' (default value)"""
		
		readModes = Definitions.Cameras.AndorClara.readModes
		assert mode in readModes.iterkeys()
		value = readModes[mode]
		if value < 0 or value > 4:
			warning('AndorClara: acquisitionMode not supported.')
			return		
		if not value == 4:
			warning('AndorClara.setReadMode(): Mode ' + \
				mode + ' not supported by MicPy so far.')
			return
		readMode = C.c_int32()
		readMode.value = value
		self._errCheck(self.dll.SetReadMode(readMode))
		self.readMode = mode
		
	def setExposureTime(self, exposureTime):
		eTime = C.c_float()
		eTime.value = exposureTime
		accumulationTime = C.c_float()
		kineticTime = C.c_float()
		self._errCheck(self.dll.SetExposureTime(eTime))
		self._errCheck(self.dll.GetAcquisitionTimings(C.addressof(eTime), \
			C.addressof(accumulationTime), \
			C.addressof(kineticTime)))
		self.expTime = eTime.value
		self.accumulationTime = accumulationTime.value
		self.kineticTime = kineticTime.value
				
	def _setBuffer(self):
		"""Sets the dimension of the image buffer."""
		
		width = (self.region[3] - self.region[2] + 1)
		height = (self.region[1] - self.region[0] + 1)
		size = width * height / self.binning[0] / self.binning[1]
		self.pixelsPerFrame = width * height / self.binning[0] / self.binning[1]
		self.buffer = N.zeros(size, dtype = N.int16()) # N.int16
		
		# make a 2D image of buffer with correct shape.
		self.frame = self.buffer.view('uint16')
		self.frame.shape = (height / self.binning[0], \
			width / self.binning[1])
	
		if self.flipped[0]:
			self.frame = self.frame[-1 : : -1]
		if self.flipped[1]:
			self.frame = self.frame[:, -1 : : -1]
		
		
	def acquireFrame(self):
		"""Only starts acquisition. Grabbing data from the camera into
			the buffer is done in getData()."""
		Camera.acquireFrame(self)
		if self.sequentialMode:
			self._errCheck(self.dll.StartAcquisition())
		else:
			if self.triggerMode == 'Software':
				self._errCheck(self.dll.SendSoftwareTrigger())
		
	def abortAcquisition(self):
		self._errCheck(self.dll.AbortAcquisition())

	def getData(self):
		"""Provides the right part of the buffer as self.frame and 
		returns a copy."""

		if not self.acquisitionMode == 'RunTillAbort':
			self._errCheck(self.dll.GetAcquiredData16(self.buffer.ctypes.data, \
				C.c_long(self.pixelsPerFrame)))
		else:
			self._errCheck(self.dll.GetMostRecentImage16(self.buffer.ctypes.data, \
				C.c_long(self.pixelsPerFrame)))
		
		self.setAcquisitionTime()
		return self.frame.copy()
		
	def checkAcquisitionReady(self):
		if self.sequentialMode:
			if self.checkCameraStatus('DRV_ACQUIRING'):
				self.acquisitionReady = False
				return False
			else:
				self.acquisitionReady = True
				return True
		#else:
		a = C.c_long() # number of first available image in buffer
		b = C.c_long() # number of last available image in buffer
		
		if Definitions.Cameras.AndorClara.errorCodes[self.dll.GetNumberNewImages(\
			C.addressof(a), C.addressof(b))] == 'DRV_NO_NEW_DATA':
			self.acquisitionReady = False
			return False
		if b.value > self.numberOfLastAcquiredImage:
			if self.sequentialMode and not b.value == \
				self.numberOfLastAcquiredImage + 1:
				warning('AndorCam: Warning, last frame grabbed from camera not ' + \
					'equal with last acquired frame by camera!')
			
			self.numberOfLastAcquiredImage = b.value
			self.acquisitionReady = True
			return True
		else:
			self.acquisitionReady = False
			return False

	def getBitDepth(self):
		""" Return the bit depth of the current preampgain settings """
		if self.bitDepth == '14':
			out = 14
		elif self.bitDepth == '16':
			out = 16
		else:
			raise EnvironmentError, "Could not recognize bit depth"
		
		return out
	
	def setBitDepth(self, bit = '14'):
		bitDepth = C.c_int32()
		if bit == '14':
			bitDepth.value = 1
			self.maxValue = 2**14
		elif bit == '16':
			bitDepth.value = 0
			self.maxValue = 2**16
		else:
			warning('Bit depth ' + bit + ' not supported by AndorClara')
			return
		self._errCheck(self.dll.SetADChannel(bitDepth))
		self.bitDepth = bit
		info('AndorCam: changed pixel bit depth to ' + bit + 'Bit.')
	
	def setSpeedMode(self, mode = 'High'):
		speedMode = C.c_int32()
		if self.bitDepth == '14':
			if mode == 'High':
				speedMode.value = 0
			elif mode == 'Low':
				speedMode.value = 1
			else:
				warning('SpeedMode: only Low and High supported')
				return
			self._errCheck(self.dll.SetHSSpeed(0, speedMode))
			warning('AndorCam: set speed mode to ' + mode)
			self.speedMode = mode
		else:
			warning('Only one speed mode available in 16Bit \
			operation mode')
			return

	def setPreAmpGain(self, gain = 1):
		"""Setting preamp gain. Has direct influence on exposure time
			and noise/contrast.
	
		@param gain: gain to apply.
		@param type: float. possible values: 1, 1.5 in 14bit operation mode and
			1, 2 in 16 bit operation mode. """
		
		t14 = {1 : 0, 1.5 : 1}
		t16 = {1 : 0, 2 : 1} # note: there is also an index = 2 with gain = 0.5, but
							 # there is something strange since this mode seems more
							 # to be kind of gain = 40....
		t = {'14' : t14, '16' : t16}
		
		if not N.array([i == gain for i in t[self.bitDepth]]).any():
			warning('AndorCam: preAmpGain not supported. Refer to documentation.')
			return
		
		if not self.acquisitionReady:
			warning('Andor cam: stop acquisition befor setting preAmpGain.')
			return
		
		index = t[self.bitDepth][gain]
		self.dll.SetPreAmpGain(index)
		self.preAmpGain = gain	