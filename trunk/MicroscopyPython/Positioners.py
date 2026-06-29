#***** Positioners.py *****

# This file contains the definition of the class Positioner and its
# subclasses.

from DataStructures import Wave
from time import sleep, clock
import MicroscopyPython.CoordinateTransforms as cct #camera coordinate transforms
import Core
import NIDAQmx
import Definitions
import MicroscopyPython as M
import Settings
import Theory
import ctypes as C
import numpy as N
import serial
from math import *
import time as T
import threading as thr
import io

from MicroscopyPython.Core import info, warning,error


class Positioner:
	"""Class representing a positioner to move something.
	
	This class is used to represent devices that can move
	something in a orthogonal coordinate system. Three dimensions
	are supported, but this class can also be used for devices
	with less dimensions.
	
	This class is abstract and needs to be subclassed. The
	subclasses have to provide at least open() and close()
	methods for starting and stopping communication with the 
	device and a moveAbs() method for movement."""
	def __init__(self, settings):
		"""Constructor.
		
		"""
		
		self.controlWindow = None
		
		self.opened = False
		
		self.settings = settings
		
		self.coordinateToChannelMapping = \
			settings.coordinateToChannelMapping
		
		self.numberOfAxes = self.coordinateToChannelMapping.shape[0]
		# The position variable stores the current position
		# of the piezo stage in x, y, z in meters.
		self.position = N.zeros(self.numberOfAxes)
		
		# setup position loggging:
		self.clearPositionLog()
		self.logPositions(False)
		
		# An offset in meters can be added to every position coordinate.
		# Default is zero:
		if hasattr(settings, 'coordinateOffset'):
			self.coordinateOffset = settings.coordinateOffset
		else:
			self.coordinateOffset = N.zeros(self.numberOfAxes)
		
		if hasattr(settings, 'coordinateNames'):
			self.coordinateNames = settings.coordinateNames
		else:
			self.coordinateNames = ['x', 'y', 'z'][:self.numberOfAxes]
		
		self.lateralCenterPosition = \
		  self.settings.lateralCenterPosition
		
		# The data ranges define how far the positioner can be moved.
		self.dataRanges = settings.dataRanges
		
		# The coordinate ranges are only used for the sliders in a
		# PositionerControlWindow.
		self.coordinateRanges = self.settings.coordinateRanges
		# The following two members are also only used by a
		# PositionerControlWindow.
		self.directions = self.settings.directions
		self.sliderInversion = self.settings.sliderInversion
		
		Core.atExit(self.close)
	
	def __del__(self):
		"""Destructor.
		
		Calls self.close()."""
		
		self.close()
		
	def open(self, updateGUI = True):
		"""Open the device.
		
		Updates slider ranges of control window and sets self.opened  to
		True"""
		
		self.opened = True
		
		Core.atExit(self.close, False)
		
		if updateGUI:
			self.updateControlWindow('openClose')
	
	def close(self, updateGUI = True):
		self.opened = False
		
		if updateGUI:
			self.updateControlWindow('openClose')
	
	def openClose(self, state):
		"""Open or close this positioner.
		
		@param state: Defines if open() or close() is called.
		@type state: Bool"""
		if state:
			self.open()
		else:
			self.close()
	
	def moveAbs(self, position, updateGUI = True):
		"""Moves the positioner to an absolute position.
		
		@param position: The position has to be three elements long and 
		in	meters [x,y,z]. A range check according to self.dataRanges
		is performed and a warning is given if ranges are exceeded.
		@type position: built-in list with 3 elements
		@param updateGUI: If updateGUI is True, the associated 
		controlWindow will be updated.
		@type updateGUI: Boolean"""
		
		position = N.asarray(position, dtype = N.float64)
		if len(position) != self.numberOfAxes:
			augmentedPosition = self.position.copy()
			augmentedPosition[:len(position)] = position
			position = augmentedPosition
		
		# The data sent to the driver is found by a matrix
		# multiplication to map x, y, and z to channels 0, 1,
		# (and 2, if there is one).
		data = N.asarray(self.coordinateToChannelMapping * \
		 (self.coordinateOffset + position)[:,N.newaxis],dtype=N.float64)[:, 0]
		
		lowMask = data < self.dataRanges[0]
		highMask = data > self.dataRanges[1]
		
		if (lowMask.any() or highMask.any()):
			Core.warning('Positioner: Warning, ' + \
				'Range exceeded.')
			return
		
		#else:
		self.sendData(data)
#		info(data)
		self.position = position
		
		if self.loggingPositions:
			self._logPosition()
		
		if updateGUI:
			self.updateControlWindow('moveAbs')

	def moveAbsYaxis(self, position, updateGUI = True):
		"""Moves the positioner to an absolute position.
		
		@param position: The position has to be three elements long and 
		in	meters [x,y,z]. A range check according to self.dataRanges
		is performed and a warning is given if ranges are exceeded.
		@type position: built-in list with 3 elements
		@param updateGUI: If updateGUI is True, the associated 
		controlWindow will be updated.
		@type updateGUI: Boolean"""
		
		position = N.asarray(position, dtype = N.float64)
		if len(position) != self.numberOfAxes:
			augmentedPosition = self.position.copy()
			augmentedPosition[:len(position)] = position
			position = augmentedPosition
		
		# The data sent to the driver is found by a matrix
		# multiplication to map x, y, and z to channels 0, 1,
		# (and 2, if there is one).
		data = N.asarray(self.coordinateToChannelMapping * \
		 (self.coordinateOffset + position)[:,N.newaxis],dtype=N.float64)[:, 0]
		
		lowMask = data < self.dataRanges[0]
		highMask = data > self.dataRanges[1]
		
		if (lowMask.any() or highMask.any()):
			Core.warning('Positioner: Warning, ' + \
				'Range exceeded.')
			return
		
		#else:
		self.sendDataYaxis(data)
		self.position = position
		
		if self.loggingPositions:
			self._logPosition()
		
		if updateGUI:
			self.updateControlWindow('moveAbs')

	def moveRel(self, displacement, updateGUI = True):
		"""Moves the stage relative to its current position.
		
		The displacement has to be three elements long and in
		meters. The moveAbs() method of the subclass is used.
		
		updateGUI will be passed on to the moveAbs() method of the
		subclass."""
		displacement = N.asarray(displacement, \
			dtype = N.float64)
		self.moveAbs(self.position + displacement, updateGUI)
	
	def clearPositionLog(self):
		self.loggedPositions = N.zeros((int(self.numberOfAxes + 1), int(1e3)))
		self.logPositionIndex = 0
	
	def logPositions(self, on = True):
		self.loggingPositions = on
		if on:
			self._logPosition()
	
	def _logPosition(self):
		maxIndex = self.loggedPositions.shape[1]
		if self.logPositionIndex >= maxIndex:
			new = N.zeros((self.numberOfAxes + 1, 2 * maxIndex))
			new[:,:maxIndex] = self.loggedPositions
			self.loggedPositions = new
		
		i = self.logPositionIndex
		self.loggedPositions[0, i] = M.getApp().getTime()
		self.loggedPositions[1:, i] = self.position
		self.logPositionIndex += 1
	
	def getLoggingData(self):
		data = self.loggedPositions[:, :self.logPositionIndex]
		labels = ['t']
		labels.extend(self.coordinateNames)
		return Wave.Wave(data, labels, [0], [1], ['index'])
	
	def center(self):
		"""Moves the piezo to the lateral center.
		
		The lateral center is defined by self.lateralCenterPosition.
		Only the first n dimensions are affected, where
		n = len(self.lateralCenterPosition)."""
		
		position = self.position.copy()
		center = self.lateralCenterPosition
		position[:len(center)] = center
		self.moveAbs(position, updateGUI = True)
	
	def stepToCenter(self, stepSize):
		"""Move in direction of lateral center.
		
		This method will move the Positioner in the direction of
		self.lateralCenterPostion, with a maximum displacement of the
		given stepSize in each dimension. The axial position is not
		affected.
		
		@param stepSize: The maximum displacement in meters.
		@type stepSize: Float
		
		@return: Returns True if the center was reached.
		@rtype: Bool"""
		
		assert stepSize > 0
		center = self.lateralCenterPosition
		distance = center - self.position[:len(center)]
		newPosition = self.position.copy()
		
		newPosition[:len(center)] = N.where( \
			N.abs(distance) < stepSize, center, \
			self.position[:len(center)] + N.sign(distance) * stepSize)
		
		self.moveAbs(newPosition)
		
		return (distance < stepSize).all()
	
	def positionFromData(self, data):
		"""Finds the position in meters corresponding to the given data.
		
		This method uses the inverse of self.coordinateToChannelMapping
		to convert the given output data to a three dimensional
		position.
		
		@param data: output data in the dimensions of the positioner
		self.
		@type data: 3 element Numpy array
		
		@return: The position in meters.
		@rtype: 3 element Numpy array."""
		
		position = self.coordinateToChannelMapping.I * N.matrix(data).T
		return N.array(position)[:,0] - self.coordinateOffset
			
	def getPrincipalVectors(self):
		"""Get the principal directions.
		
		This method uses self.coordinateToChannelMapping to find the
		three unit vectors that causes the positioner to move in one
		channel only each.
		
		@return: Three unit vectors.
		@rtype: 3x3 Numpy array""" 
		vectors = self.coordinateToChannelMapping.I * N.matrix(N.eye(3))
		vectors = N.array(vectors)
		lengths = N.expand_dims(N.sqrt((vectors ** 2).sum(0)), 0)
		vectors = vectors / lengths
		return vectors
	
	def moveIfNecessary(self, position):
		"""Calls moveAbs if position differs from current position."""
		
		if (position == self.position).all():
			return
		self.moveAbs(position)
	
	def updateControlWindow(self, *args):
		"""Calls the update function of its GUI-controlWindow.
		
		@param *args: optional; specifies which part of the GUI to update
		@type *args: string -> list of strings"""
		if self.controlWindow and hasattr(self.controlWindow, 'update'):
			self.controlWindow.update(*args)

class JenaPiezo(Positioner):
	"""Class representing a three dimensional piezo stage.
	
	This class interfaces to a 'piezosystem jena' piezo driver.
	It uses the serial port to communicate. 
	Finde detailed description of serial port commands on 
	Shared\Instrumentation\PiezoJena\EDA_bed_20071015 """
	
	def __init__(self, settings):
		"""Constructor.
		
		"""
		Positioner.__init__(self, settings)
			
		# The variable lastPosition is used to store the
		# position between calls to close() and open(). At
		# the beginning it is initialized to the start 
		# position, so that at the first call to open(), the
		# piezo will move to this position.
		self.lastPosition = [
			self.settings.lateralCenterPosition[0],
			self.settings.lateralCenterPosition[1],
			self.settings.axialStartPosition]
		
		# The data variable stores the current data sent to
		# the controller. 
		self.data = N.zeros(3, dtype = N.uint16)
		
		# The serial port object is constructed here but will
		# be opened later.
		self.serial = serial.Serial(
			port = None,
			baudrate = self.settings.baudrate,
			bytesize = serial.EIGHTBITS,
			parity = serial.PARITY_NONE,
			stopbits = serial.STOPBITS_ONE,
			timeout = 10 * Settings.Managers.standardSleepTime,
			# no flow control:
			xonxoff = 0,
			rtscts = 0)
		self.serial.setPort(0)
	
	def open(self, updateGUI = True):
		"""Open the serial port and initialize the piezo.
		
		When this method is called, the piezo is moved to the
		last position before closing it. If it was not opened 
		before, a defined start position.
		
		This method will block the serial port. No other
		program can use the serial port while this JenaPiezo
		is opened.
		
		If updateGUI is True the associated
		controlWindow will be updated."""
		
		self.serial.open()
		
		# clear the input buffer because the piezo driver
		# sends some text after power on
		self.serial.flushInput()
		
		# enable DAC channels of the piezo driver
		self.serial.write('setk,0,1\r')
		self.serial.write('setk,1,1\r')
		self.serial.write('setk,2,1\r')
		
		Positioner.open(self, updateGUI)
		
		self.moveAbs(self.lastPosition)

	def close(self, updateGUI = True):
		"""Switch off all channels and close serial port.
		
		Moves the piezo stage to zero position and disables
		all channels. The serial port is freed so that other
		programs can use it.
		
		The current position is stored in self.lastPosition
		
		If updateGUI is True the associated
		controlWindow will be updated."""
		
		self.lastPosition = self.position.copy()
		
		self.moveAbs((0.0, 0.0, 0.0))
		
		# switch off all channels:
		self.serial.write('ka\r')
		sleep(0.5)
		
		self.serial.close()
		
		Positioner.close(self, updateGUI)
		
	def sendData(self, data):
		data = data.round()
		self.data = data.astype(N.uint16)
		
		cmd = 'setall,'
		for ch in range(3):
			cmd += repr(self.data[ch]) + ','
		cmd += '0'
		
		self.serial.write(cmd + '\r')
	
	def getData(self):
		# The command 'measure' measures all *eight*
		# channels. If acquiring only a single channel, the 
		# command 'rk' could be faster.
		self.serial.write('measure\r')
		answer = self.serial.readline()
		if not answer[0:3] == 'aw,':
			raise EnvironmentError, 'JenaPiezo: ' + \
				'Error, measure command did not ' + \
				'return correct answer'
		values = answer[3:-2].split(',')
		data = N.zeros(3, dtype = N.uint16)
		for ch in range(3):
			data[ch] = int(values[ch])
		return data
	
	def setCurve(self, type, dimension, offset, amplitude, \
			frequency, pointsPerPeriod, numberOfPeriods, \
			startAngle, apex, divider, sync):
		"""Setup automatic curve generation in one channel.
		
		This command will setup the piezo controller for
		automatic curve generation in one channel. It uses
		the current position as the offset parameter, so the
		curve will start at the current position.
		
		type: 'sine', 'triangle', 'step'
		dimension: 0, 1, or 2 standing for 'x', 'y', 'z'
		offset: offset in meters
		amplitude: meters
		frequency: Hertz
		pointsPerPeriod: number of intermediate steps (max. 128)
		numberOfPeriods: number of repetitions, 0 for
		infinite
		startAngle: degrees
		apex: only for triangle, position of apex
		divider: frequency divider
		sync: 0 or 1 for synchronisation of multiple
		channels"""		
		
		displacement = N.zeros(3)
		displacement[dimension] = 1.0
		data = N.asarray(self.settings.coordinateToChannelMapping * \
			displacement.reshape(3,1))[:,0]
		
		ch = data.nonzero()[0][0]
		
		amp = data[ch] * amplitude
		
		off = data[ch] * offset
		
		cmd = {'sine' : 'setsi', \
			'triangle' : 'setdr', \
			'step' : 'setsp'}[type]
		
		params = [ch, off, amp, frequency, pointsPerPeriod, \
			numberOfPeriods, startAngle, apex, divider, \
			sync]
		
		for param in params:
			cmd += ',' + repr(int(N.round(param)))
		cmd += '\r'
		
		self.serial.write(cmd)
		Core.info('JenaPiezo: setCurve sends "' + cmd[:-1] + '"')

	def startCurveGeneration(self):
		"""Start automatic curve generation in all channels.
		
		This method will send the start command to the piezo
		controller. It will start the curves defined by
		previous calls to JenaPiezo.setCurve."""
		
		cmd = 'start\r'
		self.serial.write(cmd)
	
	def stopCurveGeneration(self):
		"""Stops automatic curve generation in all channels.
		
		This method will send the stop command to the piezo
		controller."""
		
		self.serial.write('stop\r')
		self.serial.write('setk,0,1\r')
		self.serial.write('setk,1,1\r')
		self.serial.write('setk,2,1\r')
	
	def setupRectangularScan(self, scanWave, ordering = [0, 1], \
		rate = 10.0):
		"""Setup synchronous triangular movements.
		
		This method will setup automated triangular movements
		in two channels to achieve a rectangular scan of a 
		two dimensional region.
		
		scanWave: three dimensional wave, that defines the
		position, discretization, and extent of the scan
		
		ordering: defines which two dimensions of the scanWave are
		used for scanning and in which order; the first given
		dimension moves fastest; the number of points in this
		dimension, defined by scanWave, has to be even
		
		rate: steps per second; this value will be
		approximated using the integer valued frequency and divider
		parameters of the piezo controller"""
		
		dim1 = ordering[0]
		dim2 = ordering[1]
		dim3 = 3 - dim1 - dim2
		
		shape = scanWave.shape
		
		# The slow dimension has to have an even number of points, so
		# that in the slow dimension, we can have half of this value
		# as the number of periods.
		assert shape[dim2] % 2 == 0
		
		# We place the offset one step left of the scan region, for
		# the turning points.
		offsets = [ \
			scanWave.x0[dim1] - scanWave.dx[dim1], \
			scanWave.x0[dim2]]
		
		# The amplitude of the fast dimension is to steps bigger than
		# the scan region (+ 1) to cope with the turning around.
		# The amplitude of the slow dimension is just right (- 1).
		amplitudes = [ \
			(shape[dim1] + 1) * scanWave.dx[dim1], \
			(shape[dim2] - 1) * scanWave.dx[dim2]]
		
		# The number of points in the fast direction is two times the
		# number of scan points (back and forth) plus a turning point
		# on each side.
		# In the slow direction we choose exactly the number of points
		# in the scan region.
		pointsPerPeriod = [ \
			(shape[dim1] * 2) + 2, \
			shape[dim2]]
##			3, 3]
		
		# This is the reason why shape[dim2] has to be even.
		numberOfPeriods = [ \
			shape[dim2] / 2 + 1,
			1]
		
		# To be sure that the slow and fast movements are coordinated
		# in the right way, the following fixed divider values are
		# chosen.
		dividers = [ \
			10,
			10 * (numberOfPeriods[0] - 1)]
##			5, 5]
		
		# Now we can chose the same frequency parameter for both
		# movements.
		frequency = (rate / float(pointsPerPeriod[0])) * 10
		
		# The start angle of the fast dimension is chosen so that the
		# scanning will start at the position 1 (not 0) because of the
		# chosen offset.
		startAngles = [ \
##			0,
			(pointsPerPeriod[0] - 2) * 360 / (pointsPerPeriod[0] + 1),
			0]
		
		# The fast triangle is centered. (remember that
		# pointsPerPeriod[0] is roughly 2 * shape[dim1]). The slow one
		# has the apex at the end.
		apexes = [ \
			shape[dim1] + 1,
			shape[dim2] - 1]
##		apexes = [0, 0]
		
		for dim in (0, 1):
			self.setCurve('triangle', \
				ordering[dim], \
				offsets[dim], \
				amplitudes[dim], \
				frequency, \
				pointsPerPeriod[dim], \
				numberOfPeriods[dim], \
				startAngles[dim], \
				apexes[dim], \
				dividers[dim], \
				sync = 0)
		
		# Set the automatic curve generation of the third channel to a
		# constant. Only this way it is possible to start in a
		# synchronized way, because this requires starting all three
		# channels.
		self.setCurve('triangle',
			dim3, \
			offset = self.position[dim3], \
			amplitude = 0, \
			frequency = 1, \
			pointsPerPeriod = 1, \
			numberOfPeriods = 1, \
			startAngle = 0, \
			apex = 0, \
			divider = 1, \
			sync = 0)

class MCLPiezo(Positioner):
	"""Class representing a piezo device steered by a 'nano-view' driver from Mad City Labs. It 
	communicates via Madlib 1.5.
	
	"""
	def __init__(self, settings):
		Positioner.__init__(self, settings)
		try:
			self.dll = C.cdll.LoadLibrary(self.settings.dllpath)
		except OSError:
			self.dll = None
			Core.warning('MCLPiezo: dll could not be opened')
		self.handle = C.c_int(0)
		self.serial = settings.serial
		self.lastPosition = None
		self.calibrationVoltages = settings.calibrationVoltages
		self.waveNumberOfSamplesMax = settings.waveNumberOfSamplesMax
		self.waveMilliseconds = settings.waveMilliseconds
		self.multiWaveFormActive = False
	
	def _errCheck(self, returnValue):
		"""Check the return value of a madlib call.
		
		This method will check the return value of a pvcam
		call and print the appropriate message if there is an
		error.
		@param returnValue: Return value of a called C function.
		@type returnValue: int"""
		if returnValue >= 0:	# no error
			return
		# else:
		raise EnvironmentError, Definitions.MCL.errorCodes[returnValue]
	
	def _calibratePiezo(self):
		"""Performs a calibration of the piezo.
		
		The calibration values for the [x, y, z] axes in 
		micrometers are stored in an the array self.calibration."""
		self.calibration = N.zeros((self.numberOfAxes), \
			dtype = N.float64)
		calibrationMethod = self.dll.MCL_GetCalibration
		calibrationMethod.restype = C.c_double
		for axis in range(1, self.numberOfAxes + 1):
			cal = calibrationMethod(C.c_uint(axis), self.handle)
			self._errCheck(cal)
			self.calibration[axis-1] = cal
		
	def refreshProperties(self):
		
		
		if self.settings.autoRanges:
			self.dataRanges= N.zeros((2, self.numberOfAxes), \
		 	dtype = N.float)
			self.dataRanges[1, :] = self.calibration
			# refresh coordinate ranges with precise values read from
			# firmware
			self.coordinateRanges = self.dataRanges * 1e-6
			self.coordinateOffset = N.zeros((self.numberOfAxes))
			if self.numberOfAxes == 3:
				if self.settings.isRotated180Deg:
					self.coordinateOffset[[0,1]] -= \
					   self.calibration[[0,1]]*1e-6
					self.coordinateToChannelMapping[[0,1]] *= -1
		else:
			# take coordinate ranges from settings
			self.coordinateRanges = self.settings.coordinateRanges
		
		self.lateralCenterPosition = (\
				self.coordinateRanges[0])[0:2]+(N.diff( \
				self.coordinateRanges, 1, 0) / 2.0)[0,0:2]
							
	def open(self, updateGUI = True):
		"""Initializes the piezo.
		
		When this method is called, the piezo is moved to the
		last position before closing it. If it was not opened 
		before, a defined start position.
		
		If updateGUI is True the associated
		controlWindow will be updated."""
		if self.opened:
			Core.warning('MCLPiezo: Warning, ' + \
				'trying to open an open device')
		Positioner.open(self, updateGUI)
		
		# else:
		C.c_int(self.dll.MCL_GrabAllHandles())
		self.handle = C.c_int(self.dll.MCL_GetHandleBySerial(self.serial))
		if self.handle.value == 0:
			Core.warning('Could not open MCL piezo')
			return
			
		self._calibratePiezo()
		self.refreshProperties()
		if self.lastPosition == None:
			self.lastPosition = self.lateralCenterPosition
			if self.numberOfAxes == 3:
				self.lastPosition = N.hstack((self.lastPosition, \
					self.settings.axialStartPosition))
		
		self.moveAbs(self.lastPosition)
		
	def close(self, updateGUI = True):
		"""Switches off all channels.
		
		Moves the piezo stage to zero position and disables
		all channels. The serial port is freed so that other
		programs can use it.
		
		The current position is stored in self.lastPosition
		
		If updateGUI is True the associated
		controlWindow will be updated."""
		if not self.opened:
			Core.warning('MclPiezo: Warning, ' + \
				'trying to close non-open device')
			return
		
		# else:
		self.stopMultiWaveForm()		
		self.lastPosition = self.position.copy()
		
		#self.moveAbs((0.0, 0.0, 0.0))
		
		# switch off all channels:
		self.dll.MCL_ReleaseAllHandles()
		self.handle = None
		sleep(0.5)
		
		self.opened = False
		
		if updateGUI:
			self.updateControlWindow('openClose')
	
	def sendData(self, data):
		"""Sends the postion data.
		
		@param data: position [x, y, z] in micrometers
		@type data: list"""
		for ch in range(self.numberOfAxes):
			self._errCheck(self.dll.MCL_SingleWriteN( \
			 C.c_double(data[ch]), C.c_uint(ch+1), self.handle))
	
	def getData(self):
		"""Gets the position data for [x, y, z] in micrometers."""
		data = N.zeros(self.numberOfAxes, dtype = N.float32)
		readFunction = self.dll.MCL_SingleReadN
		readFunction.restype = C.c_double
		for ch in range(self.numberOfAxes):
			data[ch] = readFunction( \
			 C.c_uint(ch+1), self.handle)
			self._errCheck(data[ch])
		return data
	
	def setSingleWaveForm(self, positions, seconds, ch):
		"""Set a single waveform output to a single channel
		After the movement the positioner stays at the last position
		of "positions"
		@param positions: Numpy array of positions in micrometers or microrad
		@type data: Numpy array
		@param seconds: time between two samples of wave in seconds
		@type seconds: float
		@param ch: channel: 0=x, 1=y, 2=z
		"""
		if len(positions) > self.waveNumberOfSamplesMax:
			Core.warning('MCL Driver: Warning, output wave is to long!!')
			return
		
		milliseconds = 1000. * seconds
		if milliseconds < self.waveMilliseconds[0] or \
			milliseconds > self.waveMilliseconds[1]:
			Core.warning('MCL Driver: Warning, output frequency is out of range ' + \
				'( 200Hz..30kHz)')
			return
		
		self._errCheck(self.dll.MCL_LoadWaveFormN(C.c_uint(ch+1), \
			C.c_uint(len(positions)), C.c_double(milliseconds), \
			positions.ctypes.data, self.handle))
		sleep(0.1)
	
	def setMultiWaveForm(self, positions, seconds, iterations = 1):
		"""Set a a multi axis waveform output.
		
		The position before the output is stored and restored after 
		stopMultiWaveForm() is called.
		
		@param positions: Numpy array of positions in meters or radians
		@type positions: Numpy array
		@param seconds: time between two samples of wave in seconds
		@type seconds: float
		@param iterations: Number of iterations of waveform. 0 for inifinite 
		iterations.
		"""
		if len(positions) > self.waveNumberOfSamplesMax:
			Core.warning('MCL Driver: Warning, output wave is to long!!')
			return
		
		milliseconds = 1000. * seconds
#		if milliseconds < self.waveMilliseconds[0] or \
#			milliseconds > self.waveMilliseconds[1]:
#			Core.warning('MCL Driver: Warning, output frequency is out of range ' + \
#				'( 200Hz..30kHz)')
#			return
		
		micrometers = self.coordinateToChannelMapping * \
			(positions + self.coordinateOffset.reshape((3,1)))
		
		self._startPos = self.position.copy()
		self._errCheck(self.dll.MCL_WfmaSetup( \
			micrometers[0].ctypes.data, micrometers[1].ctypes.data, \
			micrometers[2].ctypes.data, \
			C.c_int(micrometers.shape[1]), C.c_double(milliseconds), \
			C.c_ushort(iterations), self.handle))
		self._errCheck(self.dll.MCL_WfmaTrigger(self.handle))
		self.multiWaveFormActive = True
	
	def stopMultiWaveForm(self):
		if self.multiWaveFormActive:
			self._errCheck(self.dll.MCL_WfmaStop(self.handle))
			self.multiWaveFormActive = False
			self.moveAbs(self._startPos)
	
	def calibrationStep(self, index):
		"""Uses "calibration voltages" from settings.
		This method will apply the predefined steps(voltages) in
		self.calibrationVoltages[index] and return the voltage
		values."""
		if self.numberOfAxes > 2:
			Core.warning("Calibration Error: This method should only be used for a 2D (max) scanning device")
			return
		data = self.calibrationVoltages[:, index]
		data = data.reshape(-1, 1)
		self.sendData(data)
		return data
	
class DummyPiezo(Positioner):
	def __init__(self, settings):
		Positioner.__init__(self, settings)
	
	def open(self, updateGUI = True):
		self.opened = True
		
		if updateGUI:
			self.updateControlWindow('openClose')
	
	def close(self, updateGUI = True):
		self.opened = False
		
		if updateGUI:
			self.updateControlWindow('openClose')
	
	def sendData(self, data):
		pass

class ETLPositioner(Positioner):
	"""Positioner that is controlled by analogue voltages."""
	def __init__(self, settings, etl, scopeWindow = None):
		Positioner.__init__(self, settings)
		
		self.etl=etl
		
	def open(self, updateGUI = True):
		"""Open the device.
		
		Updates slider ranges of control window and sets self.opened  to
		True"""
		
		self.opened = True
		
		Core.atExit(self.close, False)
		
		if updateGUI:
			self.updateControlWindow('openClose')
					
		self.etl.open()
	
	def moveAbs(self, position, updateGUI = True):
		"""Moves the positioner to an absolute position.
		
		@param position: The position has to be three elements long and 
		in	meters [x,y,z]. A range check according to self.dataRanges
		is performed and a warning is given if ranges are exceeded.
		@type position: built-in list with 3 elements
		@param updateGUI: If updateGUI is True, the associated 
		controlWindow will be updated.
		@type updateGUI: Boolean"""
		
		position = N.asarray(position, dtype = N.float64)
		if len(position) != self.numberOfAxes:
			augmentedPosition = self.position.copy()
			augmentedPosition[:len(position)] = position
			position = augmentedPosition
		
		
		data=self.coordinateToChannelMapping*position
		
		lowMask = data < self.dataRanges[0]
		highMask = data > self.dataRanges[1]
		
			
		if (lowMask.any() or highMask.any()):
			Core.warning('Positioner: Warning, ' + \
				'Range exceeded.')
			return
		
		else:
			info(str(data))
			self.etl.setPower(data)
		
		self.position = position
		
		if self.loggingPositions:
			self._logPosition()
		
		if updateGUI:
			self.updateControlWindow('moveAbs')
			
	def close(self, updateGUI = True):
		
		self.etl.close()
		
		# eventually we will need something like 'unreserve' here...?
		
		Positioner.close(self, updateGUI)		
	
class AnalogPositioner(Positioner):
	"""Positioner that is controlled by analog voltages."""
	def __init__(self, settings, scopeWindow = None):
		Positioner.__init__(self, settings)
		
		self.calibrationVoltages = settings.calibrationVoltages
		nameSuffix = str(settings.device)
		for ch in settings.channels:
			nameSuffix += '_' + str(ch) 
		self.sampleRate = float(settings.sampleRate)
		self.numberOfSamples = settings.numberOfSamples
#		self.actualNumberOfSamples = settings.actualNumberOfSamples
		ranges = settings.dataRanges.transpose()
		self.waveFormOutput = NIDAQmx.NIDAQmxOutputTask_old(\
			'scannerWaveFormOutput' + nameSuffix, settings.device, \
			settings.channels, ranges, self.sampleRate, \
			self.numberOfSamples, finite = False, \
			scopeWindow = scopeWindow)
		
		# switch off waveFormOutput for now, so that singleOutput can
		# be used:
		self.waveFormOutput.taskControl( \
			Definitions.NIDAQ.DAQmx_Val_Task_Unreserve)
		self.waveFormOutputActive = False
		
		self.singleOutput = NIDAQmx.NIDAQmxImmediateSingleOutputTask( \
			'laserScannerSingleOutput' + nameSuffix, \
			settings.device, settings.channels, ranges)

	def open(self, updateGUI = True):
		"""Initializes scanner control.
		
		This function calls L{self.center}. This way, some data is
		sent to the connected device which will automatically
		initialize the communication.
		
		@param updateGUI:	If this is True and there is an
		asscociated controlWindow, the checkbox controlling opening
		and closing will be updated.
		@type updateGUI:	True"""
				
		Positioner.open(self, updateGUI)
		
		self.center()
	
	def close(self, updateGUI = True):
		
		self.singleOutput.stop()
		
		# eventually we will need something like 'unreserve' here...?
		
		Positioner.close(self, updateGUI)
	
	def sendData(self, data):
		if not self.opened:
			raise EnvironmentError, 'Laser scanner not open'
		self.singleOutput.setData(data.reshape((self.numberOfAxes, 1)))
	
	def outputWave(self, wave):
		assert wave.nDims == 1
		sampleRate = 1.0 / wave.dx[0]
		if not sampleRate == self.sampleRate:
			self.setTiming(sampleRate, wave.shape[0], finite = False)		
				
		data = []
		mapping = []
		for name in wave.dataLabels:
			if name in self.coordinateNames:
				data.append(Wave.waveGetData(wave, name)[0])
				mapping.append(self.coordinateNames.index(name))
		print 'ole'
		self.setWaveForm(N.array(data), mapping = mapping)
		
	def setTiming(self, sampleRate, numberOfSamples, finite):
		self.waveFormOutput.setTiming(sampleRate, numberOfSamples, \
			finite)
		self.numberOfSamples = numberOfSamples
		self.sampleRate = self.waveFormOutput.getSampleRate()
	
	def setWaveForm(self, positions, inplace = False, mapping = None):
		"""
		Warning:
		if inplace: positions will be modified
		
		Use stopWaveForm or moveAbs to stop waveForm generation.
		stopWaveForm will stop at the current position, while moveAbs
		steps to the given, new position.
		
		@param positions: The positions to visit in meters. Shape
		(n, m), where n is the number of waveforms (can be lower than
		self.numberOfAxes) and m is the number of samples to output
		@type positions: 2d-N.array
		
		@param inplace: Defines if the given position array can be
		modified to save memory.
		@type inplace: Bool
		
		@param mapping: Maps the given waveforms (n) to the axes of
		the positioner. Example: mapping = [3, 2]: The first waveform
		in positions is assigned to axis 3 and the second waveform is
		assigned to axis 2.
		Can be None for direct mapping.
		@type mapping: List of Integers of length n"""
		
		if mapping == None:
			mapping = N.arange(len(positions))
		
		assert len(mapping) == len(positions)
				
		map = N.arange(self.numberOfAxes)
		if not ((len(mapping) == len(map)) and (mapping == map).all()):
			nSamples = positions.shape[1]
			positionData = N.ones((self.numberOfAxes, nSamples))
			positionData *= self.position.reshape(-1, 1)
			for i in range(len(mapping)):
				positionData[mapping[i]] = positions[i]
				
		elif inplace:
			positionData = positions
		
		else:
			positionData = positions.copy()
			
		if not self.waveFormOutputActive:
			self.singleOutput.stop()
			self.singleOutput.taskControl( \
				Definitions.NIDAQ.DAQmx_Val_Task_Unreserve)
			self.waveFormOutputActive = True
		
		positionData += self.coordinateOffset[:, N.newaxis]
		Theory.inplaceDot(self.coordinateToChannelMapping, \
			positionData, 1000)
		
		# perform dataRange checking:
		for dim in range(self.numberOfAxes):
			positionData[dim] = N.clip(positionData[dim], \
				self.dataRanges[0, dim], self.dataRanges[1, dim])
		#self.matze = positionData
		#self.waveFormOutput.stop()
		self.waveFormOutput.setData(positionData)
		
	def stopWaveForm(self):
		if not self.waveFormOutputActive:
			Core.debug('LaserScanner: stopWaveForm not necessary')
			return
		
		try:
			data = self.waveFormOutput.getCurrentData()
			position = self.positionFromData(data)
		# When no data was output yet, use the current non-waveform-
		# position:
		except IndexError:
			position = self.position
		
		Core.debug('Galvos.stopWaveForm: restoring position ' + \
			repr(position))
		self.moveAbs(position)
	
	def checkWaveFormDone(self):
		return self.waveFormOutput.checkTaskDone()
	
	def moveAbs(self, position, updateGUI = True):
		if self.waveFormOutputActive:
			self.waveFormOutput.stop()
			self.waveFormOutput.taskControl( \
				Definitions.NIDAQ.DAQmx_Val_Task_Unreserve)
			self.waveFormOutputActive = False
		
		Positioner.moveAbs(self, position, updateGUI)
	
	def moveAbsSlow(self, position, speed = None):
		"""Move to the given position with the given speed.
		
		This method uses self.waveFormOutput to generate a smooth
		movement from the current position to the given target position.
		self.sampleRate is not changed; if this value is too low, the
		movement will not be smooth, but jerky.
		NIDAQmxTask.waitTaskDone() is used, so that this method may
		freeze the application for the time of the movement. To avoid
		this, place this method in a todoOnce-list of a running
		HardwareManager. 
		
		@param position: The position to move to in meters. If
		n = len(position) is less than self.numberOfAxes, only the first
		n axes are moved.
		@type position: List of Floats
		
		@param speed: The speed at which the position shall be updated
		in meters per second. If None, self.settings.maxSpeed is used.
		@type speed: Float"""
		if speed == None:
			speed = self.settings.maxSpeed
		position = N.array(position)
		current = self.position[:len(position)]
		distance = N.sqrt(N.sum((position - current)**2))
		time = distance / speed
		nPoints = N.round(time * self.sampleRate)
		if nPoints > 1:
			trajectory = [N.linspace(current[i], position[i], nPoints) \
				for i in range(len(position))]
			trajectory = N.array(trajectory)
			self.waveFormOutput.setTiming( \
				self.sampleRate, 100, finite = True)
			self.setWaveForm(trajectory)
			self.waveFormOutput.waitTaskDone()
		self.moveAbs(position)
	
	def moveAbsScanMirror(self, position):
		"""A scan mirror position can be defined by rotation angle and radius.
		position = [direction, radius]; direction in degrees 0-360
		"""
		xPos = cos(position[0]*pi/180)*position[1]
		yPos = sin(position[0]*pi/180)*position[1]
		position[0] = xPos
		position[1] = yPos
		# position=[dir,rad] changed to position=[xPos,yPos]
		self.moveAbs(position)	
	
	def calibrationStep(self, index):
		"""Applies calibration voltages.
		
		This method will apply the predefined voltages in
		self.calibrationVoltages[index] and return the voltage
		values."""
		data = self.calibrationVoltages[:, index]
		data = data.reshape(-1, 1)
		output = self.singleOutput.data.copy()
		output[:data.shape[0], :] = data
		self.singleOutput.setData(output)
		return data
	
	def useOutputAsOffset(self):
		"""Uses the actual output values to calculate and set the coordinate 
		offset."""
		self.coordinateOffset= N.asarray(self.singleOutput.data.T * \
			self.coordinateToChannelMapping.I).flatten()
	
	def interactiveCalibrate(self, cam, cameraWindow, \
		voltages = None):
		"""Interactive calibration method for coordinatesToChannelMapping 
		and coordinateOffset. So far only for AnalogPositioners with two axis.
		
		self.coordinateToChannelMatrix and self.coordinateOffset must be 
		copied to the settings file by hand.
		
		@param cam: Camera providing methods to convert coordinates of 
			cameraWindow to global coordinate system.
		@param cameraWindow: Camera window that provides a method 
			appendToDoOnLeftDown() evaluating click positions.
		@param voltages: Voltages applied for calibration. The first column 
		must be [0,0] to determine the coordinateOffset."""
		assert self.numberOfAxes == 2
		if voltages == None:
			voltages = self.calibrationVoltages
		else:
			voltages = N.array(voltages)
			self.calibrationVoltages = voltages
		assert voltages.shape == (2,3)
		assert (voltages[:,0] == 0).all()
		
		p = N.zeros((2,3), dtype=N.float)
		
		def set_p(p, index, pos, *funcList):
			x, y = cct.wxIndicesToCoordinates(cam, cameraWindow, pos)
			p[:,index] = [x,y]
			for f in funcList:
				f()
		
		def calc(p):
			# displacement d
			d = p[:,1:3] - p[:,0:1]
			d = N.matrix(d)
			# voltage differences v
			v = voltages[:,1:3] - voltages[:,0:1]
			v = N.matrix(v)
			self.coordinateToChannelMapping = N.dot(v, d.I)
			self.coordinateOffset = -p[:,0]
			Core.info('self.coordinateToChannelMapping:')
			Core.info(repr(self.coordinateToChannelMapping))
			Core.info('self.coordinateOffset:')
			Core.info(repr(self.coordinateOffset))
			
		cameraWindow.setCursorToCross()
		cameraWindow.win.todoOnLeftDown = []
		Core.info('''For calibration of AnalogPositioner click at the addressed 
			position in camera window three times. Do not forget to copy 
			the resulting matrices from log window to settings file.''')
		self.calibrationStep(0)
		cameraWindow.appendToTodoOnLeftDown(lambda pos: set_p(p, 0, pos, \
			lambda : self.calibrationStep(1)))
		cameraWindow.appendToTodoOnLeftDown(lambda pos: set_p(p, 1, pos, \
			lambda : self.calibrationStep(2)))
		cameraWindow.appendToTodoOnLeftDown(lambda pos: set_p(p, 2, pos, \
			lambda : calc(p), cameraWindow.setCursorToArrow))

		def setPosZero(self):
			return
class DummyLaserScanner(Positioner):
	"""
	
	"""
	def __init__(self, dll, settings):
		Positioner.__init__(self, settings)
		self.waveFormOutput = NIDAQmx.DummyTask('scannerWaveFormOutput')
		self.waveFormOutputActive = False
		
	def open(self, updateGUI = True):
		self.opened = True
		
		self.center()
		
		if updateGUI:
			self.updateControlWindow('openClose')
	
	def close(self, updateGUI = True):
		self.opened = False
		
		if updateGUI:
			self.updateControlWindow('openClose')
	
	def sendData(self, data):
		pass
	
	def calibrationStep(self, index):
		pass
	
	def outputWave(self, wave):
		pass
	
	def stopWaveForm(self):
		pass
	
class DummyGalvos(DummyLaserScanner):
	"""
	
	"""
	def __init__(self, dll, settings, scopeWindow = None):
		
		DummyLaserScanner.__init__(self, dll, settings)
		
		self.sampleRate = float(settings.sampleRate)
		self.numberOfSamples = settings.numberOfSamples
		
		self.lateralCenterPosition = [0.0, 0.0]
	
	def setFinite(self, finite = True):
		pass
	
	def setWaveForm(self, positions, inplace = False, mapping = None):
		"""
		Warning:
		if inplace: positions will be modified
		
		Use stopWaveForm or moveAbs to stop waveForm generation.
		stopWaveForm will stop at the current position, while moveAbs
		steps to the given, new position.
		
		@param positions: The positions to visit in meters. Shape
		(n, m), where n is the number of waveforms (can be lower than
		self.numberOfAxes) and m is the number of samples to output
		@type positions: 2d-N.array
		
		@param inplace: Defines if the given position array can be
		modified to save memory.
		@type inplace: Bool
		
		@param mapping: Maps the given waveforms (n) to the axes of
		the positioner. Example: mapping = [3, 2]: The first waveform
		in positions is assigned to axis 3 and the second waveform is
		assigned to axis 2.
		Can be None for direct mapping.
		@type mapping: List of Integers of length n"""
		
		if mapping == None:
			mapping = N.arange(len(positions))
		
		assert len(mapping) == len(positions)
				
		map = N.arange(self.numberOfAxes)
		if not ((len(mapping) == len(map)) and (mapping == map).all()):
			nSamples = positions.shape[1]
			positionData = N.ones((self.numberOfAxes, nSamples))
			positionData *= self.position.reshape(-1, 1)
			for i in range(len(mapping)):
				positionData[mapping[i]] = positions[i]
				
		elif inplace:
			positionData = positions
		
		else:
			positionData = positions.copy()
			
		if not self.waveFormOutputActive:
			self.waveFormOutputActive = True
		
		positionData += self.coordinateOffset[:, N.newaxis]
		Theory.inplaceDot(self.coordinateToChannelMapping, \
			positionData, 1000)
		
		# perform dataRange checking:
		for dim in range(self.numberOfAxes):
			positionData[dim] = N.clip(positionData[dim], \
				self.dataRanges[0, dim], self.dataRanges[1, dim])
		
		self.waveFormOutput.setData(positionData)
		
	def checkWaveFormDone(self):
		#v = N.random.random_sample()
		#return v > 0.2
		return True
	
	def moveAbs(self, position, updateGUI = True):
		self.waveFormOutputActive = False
		Positioner.moveAbs(self, position, updateGUI)
	
	def setTiming(self, sampleRate, numberOfSamples, finite):
		self.numberOfSamples = numberOfSamples
		self.sampleRate = sampleRate
		self.waveFormOutput.setTiming(sampleRate, numberOfSamples, finite)
		
class MotionController(object):
	"""A small and easy class for controlling the motion 
	of a motor attached to the Faulhaber motioncontroller."""
	def __init__(self, dll, settings, scopeWindow = None, controlWindow = None):
		""" @param dll: 			can be 0 or anything  - kept for backward compatibily
			@type dll:				None
			@param settings: 		settings of the motionController
			@type settings:			MicroscopyPython.Settings.Positioners.MotionController
			@param scopeWindow: 	scopeWindow is not used - kept for backward compatibily
			@type scopeWindow:		None
			@param controlWindow: 	controlWindow - TO BE IMPLEMENTED in order to
				properly update the controlWindow after input in commandline
			@type controlWindow: 	MicroscopyPython.FormBuilder.rotatorControlWindow
		"""
		self.settings 			= settings
		self.position 			= N.array([0.])
		self.numberOfAxes	    = self.settings.nAxes
		self.numberOfAxes	   = self.settings.nAxes
		self.port 				= self.settings.rs232Port
		self.baud				= self.settings.baud
		self.coordinateRanges	= self.settings.coordinateRanges
		self.coordinateToChannelMapping	= self.settings.coordinateToChannelMapping
		self.controlWindow		= controlWindow
		self.loggingPositions	= False
		self.opened = False
		
			
	def zero(self):
		#there is no absolute position monitoring
		#so the position can be set to zero at any time 
		self.position = N.array([0.])
		
	def moveAbs(self, position, updateGUI = True):
		"""Moves the positioner to an absolute position.
		
		@param position: The position has to be three elements long and 
		in	degre [x,y,z]. No range-check is necesarry. 
		@type position: built-in list with only one element
		@param updateGUI: If updateGUI is True, the associated 
		controlWindow will be updated.
		@type updateGUI: Boolean"""
		#this function is programmed to handle rotating positioners with more than one axe
		position = N.asarray(position, dtype = N.float64)
		#operationen +-... possible, because of numpyTypes
		position %= 360.0
		deltaPos = ( position - self.position[0] ) % 360
		
		
		if N.abs(deltaPos - 360.0) < N.abs(deltaPos):
			deltaPos = deltaPos - 360.0
		
		
		
		"""
		booleanArray = N.abs(deltaPos - 360.0) < N.abs(deltaPos)
		for i in range(len(booleanArray)):
			if booleanArray[i]:	
				deltaPos[i] = deltaPos[i] - 360.0
		
		
		if len(position) != self.numberOfAxes:
			augmentedPosition = self.position.copy()
			augmentedPosition[:len(position)] = position
			position = augmentedPosition
		"""
		
		# The data sent to the driver is found by a matrix
		# multiplication to map x, y, and z to channels 0, 1,
		# (and 2, if there is one).
		
		data = N.asarray(self.coordinateToChannelMapping * \
		 (deltaPos)[:,N.newaxis])[:, 0]
		
		self.sendData(data)#sending a relative movement
		
		self.position[0] = position[0]
		
		if self.loggingPositions:
			self._logPosition()
		
		if updateGUI and self.controlWindow:
			#there are no sliders:
			#self.controlWindow.updateSliders()
			self.controlWindow.updateCoordinates()

	def moveRel(self, displacement, updateGUI = True):
		"""Moves the stage relative to its current position.
		
		The displacement has to be in degree. 
		updateGUI will be passed on to the moveAbs() method of the
		subclass."""
		displacement = N.asarray(displacement, dtype = N.float64)
		
		data = N.asarray(self.coordinateToChannelMapping * \
		 (displacement)[:,N.newaxis])[:, 0]
		#displacement = N.asarray(displacement, \
			#dtype = N.float64)
		self.sendData(data)
		self.position[0] = (self.position[0] + displacement)%360.0
		
		if updateGUI and self.controlWindow:
			#there are no sliders:
			#self.controlWindow.updateSliders()
			self.controlWindow.updateCoordinates()
	
	def OpenPort(self, port, baud):
		self.ser = serial.Serial(port, baud)
		self.ser.timeout = 1
	
	def ClosePort(self):
		self.ser.close()
	
	def TurnDegree(self, degree):
		vdegree = int(degree * 1894.4 + 0.5)
		self.ser.write("EN\n\r")
		self.ser.readline()
		self.ser.write("LR")
		self.ser.write(str(vdegree))
		self.ser.write("\n\r")
		self.ser.readline()
		self.ser.write("M\n\r")
		self.ser.readline()
		
		
	#for other control and conversation with the motioncontroller 
	def querry(self, order):
		self.ser.write(str(order))
		self.ser.write("\n\r")
		return self.ser.readline()
	############# needed for integration in the micpy gui:
	def open(self,updateGUI = False):
		self.OpenPort(self.port, self.baud)
		self.opened = True
	
	def close(self,updateGUI = False):
		self.ClosePort()
		self.opened = False
		
	def sendData(self,data):
		self.ser.write("EN\n\r")
		self.ser.readline()
		self.ser.write("LR")
		self.ser.write(str(int(data[0])))
		self.ser.write("\n\r")
		self.ser.readline()
		self.ser.write("M\n\r")
		self.ser.readline()
		
	def getData(self):
		pass
	
	
class SMCI33Controller(Positioner):
	"""This class controls a Nanotec SMCI33-1-Controller that drives
	stepping motors.
	
	The Nanotec driver must be installed (there is a 
	'USB-Treiber-Installation.pdf').
	
	To find the serial commands:
	* there is 'Befehlsreferenz.pdf'
	* using the NanoPro software and monitoring the serial commands 
		using 'portMon' (freeware for windows; or whatever other 
		software to monitor a serial port).
	
	Some generally changeable parameters are fixed and thus found in 
	Definitions.py"""
	
	def __init__(self, settings):
		Positioner.__init__(self, settings)
		
		self.definitions = Definitions.Positioners.SMCI33Controller
		self.motor = settings.motor
		self.head = self.definitions.HEAD + self.motor
		
	def open(self, updateGUI = True):
		"""Opens a serial port."""
		self.ser = serial.Serial(self.settings.port)
		self.ser.timeout = self.settings.timeout
		self.ser.baudrate = self.settings.baudrate
		self.ser.bytesize = serial.EIGHTBITS
		self.ser.parity = serial.PARITY_NONE
		self.ser.stopbits = serial.STOPBITS_ONE
		
		Positioner.open(self, updateGUI)
		
		self.setParams(motorStepAngle = self.settings.motorStepAngle, \
			stepMode = self.settings.stepMode, maxFreq = \
			self.settings.maxFreq, minFreq = self.settings.minFreq, \
			ramp = self.settings.ramp)
		
	def close(self, updateGUI = True):
		"""Closes the serial port."""
		Positioner.moveAbs(self, [0], updateGUI=True)
		self.ser.close()
		Positioner.close(self, updateGUI)
	
	def getStatus(self):
		"""Returns a string of its current status. For details look in 
		the manual. """
		self.ser.write(self.head + self.definitions.STATUS + \
						self.definitions.TAIL)
		out = self.ser.readline()
		return out
	
	def getResponse(self):
		"""Must be run after every serial command to handle the serial response
		from the controller."""
		out = ''
		ch = self.ser.read();
		while(ch != '\r'):
			out += ch
			ch = self.ser.read();
		self.ser.flushInput()
		self.ser.flushOutput()
		return out + '\r'
	
	def getFirmwareVersion(self):
		"""Returns info on the version of the controller. """
		self.ser.write(self.head + self.definitions.VERSION + \
						self.definitions.TAIL)
		out = self.ser.readline()
		return out
	
	def setParams(self, **kwargs):
		"""Sets the motor parameters 'motor step angle' and 
		'step mode':
		
		@param motorStepAngle: natural step angle of the motor 
					(here '18' which means 1.8 deg).
	  @type motorStepAngle: integer
	  
	  @param stepMode: the fractional step size that the controller 
	  		actually uses (here it's set to '2' by default which means
	  		that a one-step-command by the controller results in half
	  		a step of the motor.)
	  		Possible values: 1, 2, 4, 5, 8, 10, 16, 32, 64
	  @type stepMode: integer
	  
	  @param maxFreq: maximum rotational velocity. Possible values are 
			60-25000 depending on your motor (and thus on your partial
			step size). 
	  @type maxFreq: integer
		
	  @param minFreq: the minimum rotational velocity every movement 
	  		starts with. Theoretically possible values are 60-25000 
	  		depending on your motor (and thus on your partial step 
	  		size).
	  @type minFreq: integer
		
	  @param ramp: controls the acceleration from minFreq to maxFreq
	  @type ramp: integer"""
		debug = ''
		if kwargs.has_key('motorStepAngle'):
			self.angle = str(kwargs['motorStepAngle'])
			self.ser.write(self.head + self.definitions.STEP_ANGLE + \
						self.angle + self.definitions.TAIL) 
			debug += self.getResponse()
		
		if kwargs.has_key('stepMode'):
			self.stepMode = str(kwargs['stepMode'])
			self.ser.write(self.head + self.definitions.STEP_MODE + \
						self.stepMode + self.definitions.TAIL)
			debug += self.getResponse() 
		
		if kwargs.has_key('maxFreq'):
			self.maxFreq = kwargs['maxFreq']
		if kwargs.has_key('minFreq'):
			self.minFreq = kwargs['minFreq']
		if kwargs.has_key('ramp'):
			self.ramp = kwargs['ramp']
		
		return debug
	
	def getParams(self):
		"""Returns a list containing the following parameters:
		[motorStepAngle, stepMode, maxFreq, minFreq, ramp] """
		return [self.angle, self.stepMode, self.maxFreq, self.minFreq, \
					self.ramp]
	
	def setZeroPosition(self):
		"""Sets the current position as the 0 degree reference. """
		tempVar = [self.angle, self.stepMode, self.maxFreq, \
					self.minFreq, self.ramp]
		self.ser.close()
		Positioner.close(self)
		self.open(self)
		self.setParams(motorStepAngle = tempVar[0], stepMode = \
			tempVar[1], maxFreq = tempVar[2], minFreq = tempVar[3], \
			ramp = tempVar[4])
		self.position = N.array([0.])
	
	def sendData(self, data):
		"""Moves the motor to an absolute position given by 'position'. Its 
		0-position reference is given by its initial position.
		
	  	@param data: the position to move to
	  	@type data: integer"""
		
		defs = self.definitions
		
#		debug = ''
		self.ser.write(self.head + defs.MODE + defs.POSITION + \
						defs.TAIL) ## mode
#		debug += self.getResponse()
		self.ser.write(self.head + defs.POSITION_MODE + \
						defs.ABS_POSITION + defs.TAIL)
#		debug += self.getResponse()
		self.ser.write(self.head + defs.DISTANCE + \
						str(int(N.round(data))) + defs.TAIL)
#		debug += self.getResponse()
		self.ser.write(self.head + defs.RECORD + defs.DEFAULT_RECORD + \
						defs.TAIL)
#		debug += self.getResponse()
		self.ser.write(self.head + defs.MAX_FREQ + str(self.maxFreq) + \
						defs.TAIL)
#		debug += self.getResponse()
		self.ser.write(self.head + defs.MIN_FREQ + str(self.minFreq) + \
						defs.TAIL)
#		debug += self.getResponse()
		self.ser.write(self.head + defs.RAMP + str(self.ramp) + \
						defs.TAIL)
#		debug += self.getResponse()
		self.ser.write(self.head + defs.RAMP_MODE + defs.TRAPEZOID + \
						defs.TAIL)
#		debug += self.getResponse()
		self.ser.write(self.head + defs.START_RECORD + defs.TAIL)
#		debug += self.getResponse()
#		return debug
	
	def moveRelViaController(self, distance):
		"""Moves the motor to a relative position given by 'distance'.
		
		@param distance: the distance to move in  dataCoordinates
		@type distance: integer"""
		
		defs = self.definitions
		
		debug = ''
		self.ser.write(self.head + defs.MODE + defs.POSITION + \
						defs.TAIL) ## mode
		debug += self.getResponse()
		self.ser.write(self.head + defs.POSITION_MODE + \
						defs.REL_POSITION + defs.TAIL)
		debug += self.getResponse()
		self.ser.write(self.head + defs.REVERSE_WITH_REPETITION + \
						defs.DONT_REVERSE + defs.TAIL)
		debug += self.getResponse()
		self.ser.write(self.head + defs.REPETITIONS + \
						defs.DEFAULT_REPETITIONS + defs.TAIL)
		debug += self.getResponse()
		self.ser.write(self.head + defs.PAUSE_BTW_RECORDS + \
						defs.DEFAULT_PAUSE + defs.TAIL)
		debug += self.getResponse()
		self.ser.write(self.head + defs.DIRECTION + defs.LEFT + \
						defs.TAIL)
		debug += self.getResponse()
		self.ser.write(self.head + defs.DISTANCE + str(distance) + \
						defs.TAIL)
		debug += self.getResponse()
		self.ser.write(self.head + defs.RECORD + defs.DEFAULT_RECORD + \
						defs.TAIL)
		debug += self.getResponse()
		self.ser.write(self.head + defs.MAX_FREQ + str(self.maxFreq) + \
						defs.TAIL)
		debug += self.getResponse()
		self.ser.write(self.head + defs.MIN_FREQ + str(self.minFreq) + \
						defs.TAIL)
		debug += self.getResponse()
		self.ser.write(self.head + defs.RAMP + str(self.ramp) + \
						defs.TAIL)
		debug += self.getResponse()
		self.ser.write(self.head + defs.RAMP_MODE + defs.TRAPEZOID + \
						defs.TAIL)
		debug += self.getResponse()
		self.ser.write(self.head + defs.START_RECORD + defs.TAIL)
		debug += self.getResponse()
		return debug 

class Mercury_C863_DCMotionController(Positioner):
	"""
	Class using the old Mercury-Commandset for controlling PI C863.10 Controllers
	Slower than using the GCS2 command set (see below) but still used in the
	Bio-MISERB setup so far.
	"""
	
	def __init__(self, settings):
		Positioner.__init__(self, settings)
		
		self.settings = settings
		
		self._dll = C.windll.LoadLibrary(self.settings.dllPath)
		
		self._rs232Port		 = C.c_int(self.settings.rs232Port)
		
		self.numberOfAxes	   = self.settings.nAxes
		
		self._szIDN			 = (C.c_char*1000)()
		self._szAxes			= (C.c_char*18)()
		self._szStagesNames	 = "M-110.1DG\nM-110.1DG\nM-110.1DG\n"
		self._szStages		  = (C.c_char*1000)()
		self._hasLimitSwitch	= (C.c_int*16)()
		self._hasLimitSwitch	= (C.c_int*16)()
		self._negRangeLimit	 = (C.c_double*16)()
		self._posRangeLimit	 = (C.c_double*16)()
		self._pos			   = (C.c_double*16)()
		self._posold			= (C.c_double*16)()
		
		self._velocity			= self.settings.velocity
		
		self.referenced			= False
		self.opened			 = False
		

	def _defPosRange(self):
		if (not self.referenced):
			return
	
		self._dll.Mercury_qTMN(C.c_int(self._ID),self._szAxes,self._negRangeLimit)
		self._dll.Mercury_qTMX(C.c_int(self._ID),self._szAxes,self._posRangeLimit)
		self._dll.Mercury_qPOS(C.c_int(self._ID),self._szAxes,self._pos)
	
	
	def InitMotors(self):
		"""let the DCMotors move to reference the Axes"""
			
		self._referenceAxes()
		self._defPosRange()
		self._setVelocity(self._velocity)
		self._CenterPosition = self._getLateralCenterPosition()
		self.moveAbs(self.settings.lateralCenterPosition)
		self.position = self.positionFromData(self.getData())
			
	def _referenceAxes(self):
			
		#bewegt sich zu den linken Grenzen, bis zum HardLimit
		#TODO:
		#first and second axis has to refere to the left side, 
		#but third axis hast to refere to the right side
		#this should be inserted in the settings of this positioner

		if (not self.opened):
			return
		
		self._dll.Mercury_MPL(self._ID,self._szAxes[0:1])
		
		bReferencing = C.c_int(1)
		safeStop = 0
		while (bReferencing.value):
			self._dll.Mercury_IsReferencing(self._ID,C.c_int(0),C.byref(bReferencing))
			sleep(0.2)
			safeStop += 0.2
			if safeStop > 30:
				break
		#self.referenced = True
		
		
		self._dll.Mercury_MNL(self._ID,self._szAxes[1:3])
		
		bReferencing = C.c_int(1)
		safeStop = 0
		while (bReferencing.value):
			self._dll.Mercury_IsReferencing(self._ID,C.c_int(0),C.byref(bReferencing))
			sleep(0.2)
			safeStop += 0.2
			if safeStop > 30:
				break
		self.referenced = True
		
		return
			
	def _getLateralCenterPosition(self):
		"""returns the lateralCenterPosition"""
		#die Laterale CenterPositionen sollten bei [2.5,2.5;2.5] 
		#liegen
		CenterPos = N.zeros(3,dtype = N.float)
		for i in range(self.numberOfAxes):
			CenterPos[i] = (self._posRangeLimit[i] - self._negRangeLimit[i])/2
		return CenterPos
	
	
	def open(self, updateGUI = False):
		self._ID = self._dll.Mercury_ConnectRS232(self._rs232Port,C.c_int(38400))
		
		if (self._dll.Mercury_IsConnected(self._ID)): #returns true if connected
			self.opened = True
		else:
			self.opened = False
			return
				
		#get the  Identification of the controller:
		self._dll.Mercury_qIDN(self._ID,self._szIDN,999)
		#querry all conected axes:
		self._dll.Mercury_qSAI_ALL(self._ID,self._szAxes,17)		  
		
		
		
		self._dll.Mercury_CST(self._ID,self._szAxes,self._szStagesNames)
		self._dll.Mercury_qCST(self._ID,self._szAxes,self._szStages,999)
		
		self._dll.Mercury_INI(C.c_int(self._ID), self._szAxes)

		self.InitMotors()
		
		if updateGUI and self.controlWindow:
			self.updateControlWindow('openClose')
				
	def close(self, updateGUI = False):
		self.opened = False
		self._dll.Mercury_qPOS(self._ID,self._szAxes,self._posold)
		
		self._dll.Mercury_CloseConnection(self._ID)   
		
		if updateGUI and self.controlWindow:
			controlWindow = self.controlWindow
			controlWindow.openCloseCheckBox. \
				Set3StateValue(0)
	
	
	def _setVelocity(self, vel):
		c_vel = (C.c_double*3)(vel[0], vel[1], vel[2])
		self._dll.Mercury_VEL(self._ID,self._szAxes,c_vel)
		self._velocity = vel
		
	def _getVelocity(self):
		c_vel = (C.c_double*3)()
		self._dll.Mercury_qVEL(self._ID,self._szAxes,c_vel)
		self._velocity = N.asarray(c_vel).tolist()
		return self._velocity
	
	#Debug Version: Measuring the time for stage movement and communication
	
	def sendData(self, data):
		
		if (not self.referenced):
			return
		
		#print "Move to: " + str(data*1E-3)
		stage_moved = False
		
		import time as T
		t_stage = T.clock()
		
		target = (C.c_double*1)()
		for i in range(self.numberOfAxes):
			if self.position[i] != data[i]*1E-3:
				stage_moved = True
				target[0] = C.c_double(data[i])
				#t_ax = T.time()
				self._dll.Mercury_MOV(self._ID,self._szAxes[i:i+1:],target)
				#print "Stage axis " + str(i) + " movement initiated. Duration [s]: " + str(T.time()-t_ax)
		
		if stage_moved:
			#self.waitForMovementDone()
			print "Wait for Stage: " + str(2*max(N.nan_to_num(abs(N.asarray(data)-N.asarray(self.position*1E3))/N.asarray(self._velocity))))
			sleep(2*max(N.nan_to_num(abs(N.asarray(data)-N.asarray(self.position*1E3))/N.asarray(self._velocity)))) #sleep estimated amount of time
		
		print "Stage movement complete. Duration [s]: " + str(T.clock()-t_stage)
	
	"""
	def sendData(self, data):
		if (not self.referenced):
			return
		
		#TODO:
		#store old position,
		#queue only the axes which has to move
		target = (C.c_double*1)()
		for i in range(self.numberOfAxes):
			target[0] = C.c_double(data[i])
			self._dll.Mercury_MOV(self._ID,self._szAxes[i:i+1:],target)
		self.waitForMovementDone()
	"""
	
	
	def getData(self):
		if (not self.referenced):
			return
		self._dll.Mercury_qPOS(self._ID,self._szAxes,self._pos)
		return N.array(self._pos[0:self.numberOfAxes],dtype = N.float)
	
	def isMoving(self):
		"""takes 200ms  for its execution, minima!!!"""
		bMoving = C.c_int(0)
		
		t_start = T.clock()
		
		self._dll.Mercury_IsMoving(self._ID,C.c_int(0),C.byref(bMoving))
		
		print "Check if Moving. Duration [s]: " + str(T.clock() - t_start)
		
		return bMoving.value
	
	def waitForMovementDone(self):
		while self.isMoving():
			sleep(0.01)
			
	def _strlen(self,chArr, length):
		n = 0
		while (chArr[n] != '\x00')and(n<length):
			n+=1
		return n
	
	def returnError(self):
		err = self._dll.Mercury_GetError(self._ID)
		errMSG = (C.c_char*1000)()
		self._dll.Mercury_TranslateError(err,errMSG,999)
		return errMSG[0:self._strlen(errMSG,999)]
		


class PI_C863_GCS2_Controller(Positioner):
	"""
	Class using the new GCS2 command set for controlling PI C863.11 Controllers
	Features among others faster startup due to initial referencing only if necessary
	and no search of complete Daisy chain for devices. Also faster command transmission
	due to 115200 baud rate.
	However not compatible with old Mercury command set (see above) 
	"""

	def __init__(self, settings):
		
		Positioner.__init__(self, settings)
		
		self.settings = settings
		
		self._dll = C.windll.LoadLibrary(self.settings.dllPath)
		
		self._rs232Port		 = C.c_int(self.settings.rs232Port)
		self._baud		= C.c_int(self.settings.baud)
		
		self.numberOfAxes	   = self.settings.nAxes
		
		self._daisyChainID 	= C.c_int(-1) 	# Daisy Chain identifier
		self._noOfDevDet 	= C.c_long(-1)	# Number of Devices Detected
		#self._szIDN			 = (C.c_char*1000)()		# controller identifiers as returned by IDN -> not needed so far...
		
		self._StagesNamesToSet  = self.settings.StagesNamesToSet	# stage names to be set by the CST command - not needed if alsways using the same stage type with a predefined controller (as we do!)
		self._StagesNames	   = (C.c_char*1000)()					# stage names as returned by qCST, not needed if alsways using same stage type in a predefined controller
		
		#initialization of these variables to the detected no of axis in open()
		self._devIDs			= 0		# devices identifiers
		self._axisIDs		   = 0		# axis identifiers
		self._negRangeLimit	 = 0		# neg. travel limit
		self._posRangeLimit	 = 0		# pos. travel limit
		self._pos			   = 0		# actual position
		self._stageMoved 		= 0		# bool array indicating if movement of a stage ha been initiated
		self._stageMovedYaxis 		= 0
		
		self._velocity		= 0
		self._startVelocity	= self.settings.velocity
		
		self.referenced			= False
		self.opened			 = False
		self.initalized 		= False
		
		# Flags for controlling stage behaviour
		self.measTime = self.settings.measTimeFlag
		self.waitForMov = self.settings.waitForMovFlag	
		
		# event that's set when the stage is not moving any more
		self.syncEventMovementDone = thr.Event()
				
		# start controller and stages
#		self.open()
		self.openViaUSB()


	def __del__(self):
		self.close()
		
		
	def _strlen(self,chArr, length):
		n = 0
		while (chArr[n] != '\x00')and(n<length):
			n+=1
		return n


	def _returnError(self, ID):
		err = self._dll.PI_GetError(ID)
		errMSG = (C.c_char*1000)()
		self._dll.PI_TranslateError(err,errMSG,999)
		return errMSG[0:self._strlen(errMSG,999)]


	def open(self, updateGUI = True):

		szDevices = (C.c_char*2048)()
	
		Core.info("Opening PI Controller...")
		
		# initialize Daisy Chain / OPen RS232 port
		self._daisyChainID = self._dll.PI_OpenRS232DaisyChain(self._rs232Port, \
			self._baud, C.byref(self._noOfDevDet), C.byref(szDevices), C.c_int(2048))
#		info('_daisyChainID: '+str(self._daisyChainID))		
		if self._daisyChainID < 0:
			Core.warning('Error in Initizalizing PI DaisyChain')
			#raise EnvironmentError, 'Error in Initizalizing PI DaisyChain'
			return
	
		#print "Debug print: szDevices=" + str(szDevices.value)
		
		if self._noOfDevDet.value != self.numberOfAxes:
			Core.info("Number of detected devices (" + str(self._noOfDevDet) + \
				") does not match number of expected devices (" + str(self.numberOfAxes) +")!")
			self.numberOfAxes = self._noOfDevDet.value
	
		self._devIDs = [C.c_int() for i in range(self.numberOfAxes)]
		self._axisIDs = [C.c_char() for i in range(self.numberOfAxes)]
	
		# initizalize controllers and get axis identifiers
		cBuffer = (C.c_char*255)()
		for i in range(self.numberOfAxes):
			self._devIDs[i] = self._dll.PI_ConnectDaisyChainDevice(self._daisyChainID, i+1);
			if self._devIDs[i] < 0:
				raise EnvironmentError, 'Error in Connecting PI stage ' + str(i+1)
			
			if not self._dll.PI_qSAI_ALL(self._devIDs[i], cBuffer, 255):
				Core.info("Could not read SAI? ALL for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "Could not read SAI? ALL for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
			else:
				self._axisIDs[i] = cBuffer.value[:-1]
	

		#initialize all other variables needed to the detected number of axis
		self._negRangeLimit	 = [C.c_double() for i in range(self.numberOfAxes)]
		self._posRangeLimit	 = [C.c_double() for i in range(self.numberOfAxes)]
		self._pos			   = [C.c_double() for i in range(self.numberOfAxes)]
		self._velocity			= [0 for i in range(self.numberOfAxes)]
		self._stageMoved		= [False for i in range(self.numberOfAxes)]
		self._stageMovedYaxis = False
	
		Positioner.open(self, updateGUI)
		
		if not self.initalized:
			self.initSequence()

	def openViaUSB(self, updateGUI = True):

		szDevices = (C.c_char*2048)()
		szBuffer = (C.c_char * 255)()
		
		Core.info("Opening PI Controller...")
		filter_string = b"C-863"  # Example filter string
		filter_char_array = (C.c_char * (len(filter_string) + 1))()  # +1 for null terminator
		filter_char_array.value = filter_string  # Copy the filter string to the character array
		szFilter = filter_char_array  # Pass the character array directly
		self._dll.PI_EnumerateUSB(C.byref(szBuffer), C.c_int(2048), C.byref(szFilter))

		# initialize Daisy Chain / OPen RS232 port
		self._daisyChainID = self._dll.PI_OpenUSBDaisyChain(C.byref(szBuffer), \
								C.byref(self._noOfDevDet), C.byref(szDevices), C.c_int(2048))
#		info('_daisyChainID: '+str(self._daisyChainID))			
		if self._daisyChainID < 0:
			Core.warning('Error in Initizalizing PI DaisyChain')
			#raise EnvironmentError, 'Error in Initizalizing PI DaisyChain'
			return
	
		#print "Debug print: szDevices=" + str(szDevices.value)
		
		if self._noOfDevDet.value != self.numberOfAxes:
			Core.info("Number of detected devices (" + str(self._noOfDevDet) + \
				") does not match number of expected devices (" + str(self.numberOfAxes) +")!")
			self.numberOfAxes = self._noOfDevDet.value
	
		self._devIDs = [C.c_int() for i in range(self.numberOfAxes)]
		self._axisIDs = [C.c_char() for i in range(self.numberOfAxes)]
	
		# initizalize controllers and get axis identifiers
		cBuffer = (C.c_char*255)()
		for i in range(self.numberOfAxes):
			self._devIDs[i] = self._dll.PI_ConnectDaisyChainDevice(self._daisyChainID, i+1);
			if self._devIDs[i] < 0:
				raise EnvironmentError, 'Error in Connecting PI stage ' + str(i+1)
			
			if not self._dll.PI_qSAI_ALL(self._devIDs[i], cBuffer, 255):
				Core.info("Could not read SAI? ALL for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "Could not read SAI? ALL for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
			else:
				self._axisIDs[i] = cBuffer.value[:-1]
	

		#initialize all other variables needed to the detected number of axis
		self._negRangeLimit	 = [C.c_double() for i in range(self.numberOfAxes)]
		self._posRangeLimit	 = [C.c_double() for i in range(self.numberOfAxes)]
		self._pos			   = [C.c_double() for i in range(self.numberOfAxes)]
		self._velocity			= [0 for i in range(self.numberOfAxes)]
		self._stageMoved		= [False for i in range(self.numberOfAxes)]
		self._stageMovedYaxis = False
	
		Positioner.open(self, updateGUI)
		
		if not self.initalized:
			self.initSequence()
			
	def close(self, updateGUI = True):
		
		if self.opened:		
			for i in range(self.numberOfAxes):
				self._dll.PI_CloseConnection(self._devIDs[i])
		
		if self._daisyChainID > -1:
			self._dll.PI_CloseDaisyChain(self._daisyChainID)
	
		Positioner.close(self, updateGUI)
		
		
	def initSequence(self):
		"""
		Sequence of commands that needs to be run once after connecting to the devices
		i.e. after succesfully finishing the open() command
		"""
		if self.opened:
			Core.info("Initialize Stages...")
			
			self.initStages()
			self.setServoOn()
			self.referenceIfNeeded()
			self.getLimits()
			
			self._setVelocity(self._startVelocity)
			self.moveAbs(self.lateralCenterPosition)
			
			self.initalized = True
		else:
			Core.info("Stage not open: initialization skipped...")
	

	def initStages(self):
		"""
		Implementation of CST and qCST for making sure that the connected stages
		are really the ones that are supposed to be used.
		Not needed if working with predefined controllers only.
		19.12.2012: Stage types 'M-110.1DG-NEW' used for each controller
		IMPLEMENT IF NEEDED (see also InitStage() in the PI C++ examples...)
		"""
		pass
	
	def setServoOn(self):
	
		if not self.opened:
			return

		svo_on = C.c_bool(True)
		for i in range(self.numberOfAxes):
			if not self._dll.PI_SVO(self._devIDs[i], self._axisIDs[i], C.byref(svo_on)):
				Core.info("PI_SVO failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_SVO failed for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
	
	def referenceIfNeeded(self):
	
		if not self.opened:
			return
		
		self.referenced = [False for i in range(self.numberOfAxes)]
	
		#check if axes are already referenced
		for i in range(self.numberOfAxes):
			
			bRef = C.c_bool(False)
			if not self._dll.PI_qFRF(self._devIDs[i], self._axisIDs[i], C.byref(bRef)):
				Core.info("PI_qFRF failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_qFRF failed for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
			else:
				self.referenced[i] = bRef.value
				
			if self.referenced[i]:
				Core.info("Device " + str(self._devIDs[i]) + ", axis " + \
					str(self._axisIDs[i]) + " already referenced.")
	
		if all(self.referenced):
			return
		
		#now reference the axes if it is still needed
		for i in range(self.numberOfAxes):
			if self.referenced[i]:
				continue
		
			bFlag = C.c_bool(False)
			if not self._dll.PI_qTRS(self._devIDs[i], self._axisIDs[i], C.byref(bFlag)):
				Core.info("PI_qTRS failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_qTRS failed for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
			
			if bFlag.value: 	#stage has reference switch
				#reference by move to reference switch
				if not self._dll.PI_FRF(self._devIDs[i], self._axisIDs[i]):
					Core.info("PI_FRF failed for device " + str(self._devIDs[i]) + \
						", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
					raise EnvironmentError, "PI_FRF failed for device " + \
						str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
		
				Core.info("Reference device " + str(self._devIDs[i]) + \
					", axis " + str(self._axisIDs[i]) + " by reference switch.")
			
			else:		# try referencing by negative limit switch
				#look for limit switches:
				if not self._dll.PI_qLIM(self._devIDs[i], self._axisIDs[i], C.byref(bFlag)): 
					Core.info("PI_qLIM failed for device " + str(self._devIDs[i]) + \
						", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
					raise EnvironmentError, "PI_qLIM failed for device " + \
						str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
				
				if bFlag.value:
					if not self._dll.PI_FNL(self._devIDs[i], self._axisIDs[i]): 
						Core.info("PI_FNL failed for device " + str(self._devIDs[i]) + \
						", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
						raise EnvironmentError, "PI_FNL failed for device " + \
							str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
				else:
					raise EnvironmentError, "Neither a limit nor a reference switch found for device " + \
						str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
		
		
		#wait for completion of reference movement
		timeout = 30;	# (s) approximately, due missing time import in Positioners
		for i in range(self.numberOfAxes):
			
			if self.referenced[i]:
				continue
			
			bCtrlReady = C.c_bool(False)
			counter = 0
			while not bCtrlReady.value:
				if not self._dll.PI_IsControllerReady(self._devIDs[i], C.byref(bCtrlReady)): 
					Core.info("PI_IsControllerReady failed for device " + str(self._devIDs[i]) + \
						", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
					raise EnvironmentError, "PI_IsControllerReady failed for device " \
						+ str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
				sleep(0.2)
				counter += 0.2
				if counter > timeout:
					raise EnvironmentError, "Device " + str(self._devIDs[i]) + \
						", axis" + str(self._axisIDs[i]) + "ran into timeout (" + str(timeout) + "s) at reference check."
				
		
		#Check if reference move was performed properly
		for i in range(self.numberOfAxes):
			
			if self.referenced[i]:
				continue
			
			bRef = C.c_bool(False)
			if not self._dll.PI_qFRF(self._devIDs[i], self._axisIDs[i], C.byref(bRef)):
				Core.info("PI_qFRF failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_qFRF failed for device " + \
					str(self._devIDs[i])
			else:
				self.referenced[i] = bRef.value
				
			if self.referenced[i]:
				Core.info("Device " + str(self._devIDs[i]) + ", axis " + \
					str(self._axisIDs[i]) + " successfully referenced.")
			else:
				Core.info("Device " + str(self._devIDs[i]) + ", axis " + \
					str(self._axisIDs[i]) + " not referenced!")
				Core.info("Error: " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "Device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + " not referenced!"
		
	def getLimits(self):
	
		if not all(self.referenced):
			raise EnvironmentError, "Not all devices referenced."
		
		for i in range(self.numberOfAxes):
			if not self._dll.PI_qTMN(self._devIDs[i], self._axisIDs[i], C.byref(self._negRangeLimit[i])):
				Core.info("PI_qTMN failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_qTMN failed for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
			if not self._dll.PI_qTMX(self._devIDs[i], self._axisIDs[i], C.byref(self._posRangeLimit[i])):
				Core.info("PI_qTMX failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_qTMX failed for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
		
			#Check consistency with data ranges provided in Settings file
			if self.dataRanges[0][i] < self._negRangeLimit[i].value:
				self.dataRanges[0][i] = self._negRangeLimit[i].value
				Core.info("Minimum data range adapted for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self.dataRanges[0][i]))
			if self.dataRanges[1][i] > self._posRangeLimit[i].value:
				self.dataRanges[1][i] = self._posRangeLimit[i].value
				Core.info("Maximum data range adapted for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self.dataRanges[1][i]))
				
			#Check consistency with coordinate ranges provided in Settings file
			if self.coordinateRanges[0][i] < self._negRangeLimit[i].value*1E-3:
				self.coordinateRanges[0][i] = self._negRangeLimit[i].value*1E-3
				Core.info("Minimum data range adapted for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self.coordinateRanges[0][i]))
			if self.coordinateRanges[1][i] > self._posRangeLimit[i].value*1E-3:
				self.coordinateRanges[1][i] = self._posRangeLimit[i].value*1E-3
				Core.info("Maximum data range adapted for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self.coordinateRanges[1][i]))


	def _setVelocity(self, vel):
	
		for i in range(self.numberOfAxes):
			if self._velocity[i] != vel[i]:
				target = C.c_double(vel[i])
				if not self._dll.PI_VEL(self._devIDs[i], self._axisIDs[i], C.byref(target)):
					Core.info("PI_VEL failed for device " + str(self._devIDs[i]) + \
						", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
					raise EnvironmentError, "PI_VEL failed for device " + \
						str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
			
		self._velocity = vel
		
	def _getVelocity(self):
		c_vel = [C.c_double() for i in range(self.numberOfAxes)]
		for i in range(self.numberOfAxes):
			if not self._dll.PI_qVEL(self._devIDs[i], self._axisIDs[i], C.byref(c_vel[i])):
				Core.info("PI_qVEL failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_qVEL failed for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
			
		self._velocity = [c_vel[i].value for i in range(self.numberOfAxes)]
		return self._velocity

	def sendData(self, data):
	
		if not all(self.referenced):
			raise EnvironmentError, "Not all devices referenced."
		
		if self.waitForMov:
			self.syncEventMovementDone.clear()
		
		if self.measTime:
			t_stage = clock()
		
		self._pos = [C.c_double(data[i]) for i in range(self.numberOfAxes)]
#		info(self._pos)
		for i in range(self.numberOfAxes):
			if self.position[i] != data[i]*1E-3:
				self._stageMoved[i] = True 
				
				if self.measTime:
					t_ax = clock()
				
				if not self._dll.PI_MOV(self._devIDs[i], self._axisIDs[i], C.byref(self._pos[i])):
					Core.info("PI_MOV failed for device " + str(self._devIDs[i]) + \
						", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
					raise EnvironmentError, "PI_MOV failed for device " + \
						str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
						
				if self.measTime:
					Core.info("Axis movement initiated. Duration (s): " + str(clock()-t_ax))
				
		if any(self._stageMoved) and self.waitForMov:
			self.waitForMovementDone()
#			pass
			
		self.syncEventMovementDone.set()
	
		#reses stageMoved flag
		self._stageMoved = [False for i in range(self.numberOfAxes)]
		
		if self.measTime:
			Core.info("Stage movement complete. Duration (s): " + str(clock()-t_stage))

	def sendDataYaxis(self, data):
	
		if not all(self.referenced):
			raise EnvironmentError, "Not all devices referenced."
		
		if self.waitForMov:
			self.syncEventMovementDone.clear()
		
		if self.measTime:
			t_stage = clock()
		
		self._pos = [C.c_double(data[i]) for i in range(self.numberOfAxes)]
#		for i in range(self.numberOfAxes):
		i=0
		if self.position[i] != data[i]*1E-3:
			self._stageMovedYaxis = True 
			
			if self.measTime:
				t_ax = clock()
			
			if not self._dll.PI_MOV(self._devIDs[i], self._axisIDs[i], C.byref(self._pos[i])):
				Core.info("PI_MOV failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_MOV failed for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
					
			if self.measTime:
				Core.info("Axis movement initiated. Duration (s): " + str(clock()-t_ax))
				
		if self._stageMovedYaxis and self.waitForMov:
#			self.waitForMovementDoneYaxis()
			self.waitForMovementDone()
#			pass
			
		self.syncEventMovementDone.set()
	
		#reses stageMoved flag
		self._stageMovedYaxis = False
		
		if self.measTime:
			Core.info("Stage movement complete. Duration (s): " + str(clock()-t_stage))

	def getData(self):
	
		if not all(self.referenced):
			raise EnvironmentError, "Not all devices referenced."
		
		for i in range(self.numberOfAxes):
			if not self._dll.PI_qPOS(self._devIDs[i], self._axisIDs[i], C.byref(self._pos[i])):
				Core.info("PI_qPOS failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_qPOS failed for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
			
		return [self._pos[i].value for i in range(self.numberOfAxes)]

	def isMoving(self):
		""" takes ca. 33ms / axis for 38400 baud
			takes ca. 25ms / axis for 115200 baud
		"""	
		
		if self.measTime:
			t_start = clock()
		
		bFlag = C.c_bool(False)
		for i in range(self.numberOfAxes):
			if self._stageMoved[i]:
				if not self._dll.PI_IsMoving(self._devIDs[i],  C.byref(C.c_int(0)), C.byref(bFlag)):
					Core.info("PI_IsMoving failed for device " + str(self._devIDs[i]) + \
						": " + str(self._returnError(self._devIDs[i])))
					raise EnvironmentError, "PI_IsMoving failed for device " + \
						str(self._devIDs[i])
				else:
					self._stageMoved[i] = bFlag.value
			
		if self.measTime:
			Core.info("Check if Moving. Duration (s): " + str(clock() - t_start))
		
		return any(self._stageMoved)

	def isMovingYaxis(self):
		""" takes ca. 33ms / axis for 38400 baud
			takes ca. 25ms / axis for 115200 baud
		"""	
		
		if self.measTime:
			t_start = clock()
		
		bFlag = C.c_bool(False)
		i = 0
		if self._stageMovedYaxis:
			if not self._dll.PI_IsMoving(self._devIDs[i],  C.byref(C.c_int(0)), C.byref(bFlag)):
				Core.info("PI_IsMoving failed for device " + str(self._devIDs[i]) + \
					": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_IsMoving failed for device " + \
					str(self._devIDs[i])
			else:
				self._stageMovedYaxis = bFlag.value
			
		if self.measTime:
			Core.info("Check if Moving. Duration (s): " + str(clock() - t_start))
		
		return self._stageMovedYaxis

	def waitForMovementDone(self, sleepTime=0.001):
		while self.isMoving():
			sleep(sleepTime)

	def waitForMovementDoneYaxis(self, sleepTime=0.025):
#		while self.isMovingYaxis():
		sleep(sleepTime)

class Dummy_PI_C863_GCS2_Controller(Positioner):
	"""
	Dummy class for PI stage on C863 controller
	"""

	def __init__(self, settings):
		
		Positioner.__init__(self, settings)
		
		self.settings = settings
		
		self._dll = C.windll.LoadLibrary(self.settings.dllPath)
		
		self._rs232Port		 = C.c_int(self.settings.rs232Port)
		self._baud		= C.c_int(self.settings.baud)
		
		self.numberOfAxes	   = self.settings.nAxes
		
		self._daisyChainID 	= C.c_int(-1) 	# Daisy Chain identifier
		self._noOfDevDet 	= C.c_long(-1)	# Number of Devices Detected
		
		#self._szIDN			 = (C.c_char*1000)()		# controller identifiers as returned by IDN -> not needed so far...
		
		self._StagesNamesToSet  = self.settings.StagesNamesToSet	# stage names to be set by the CST command - not needed if alsways using the same stage type with a predefined controller (as we do!)
		self._StagesNames	   = (C.c_char*1000)()					# stage names as returned by qCST, not needed if alsways using same stage type in a predefined controller
		
		#initialization of these variables to the detected no of axis in open()
		self._devIDs			= 0		# devices identifiers
		self._axisIDs		   = 0		# axis identifiers
		self._negRangeLimit	 = 0		# neg. travel limit
		self._posRangeLimit	 = 0		# pos. travel limit
		self._pos			   = 0		# actual position
		self._stageMoved 		= 0		# bool array indicating if movement of a stage ha been initiated
		
		self._velocity		= 0
		self._startVelocity	= self.settings.velocity
		
		self.referenced			= False
		self.opened			 = False
		self.initalized 		= False
		
		# Flags for controlling stage behaviour
		self.measTime = self.settings.measTimeFlag
		self.waitForMov = self.settings.waitForMovFlag	
		
		# event that's set when the stage is not moving any more
		self.syncEventMovementDone = thr.Event()
				
		# start controller and stages
		self.open()


	def __del__(self):
		self.close()
		
		
	def _strlen(self,chArr, length):
		n = 0
		while (chArr[n] != '\x00')and(n<length):
			n+=1
		return n


	def _returnError(self, ID):
		err = self._dll.PI_GetError(ID)
		errMSG = (C.c_char*1000)()
		self._dll.PI_TranslateError(err,errMSG,999)
		return errMSG[0:self._strlen(errMSG,999)]


	def open(self, updateGUI = True):

		szDevices = (C.c_char*2048)()
	
		Core.info("Opening PI Controller...")
		
#===============================================================================
#		# initialize Daisy Chain / OPen RS232 port
#		self._daisyChainID = self._dll.PI_OpenRS232DaisyChain(self._rs232Port, \
#			self._baud, C.byref(self._noOfDevDet), C.byref(szDevices), C.c_int(2048))
#		
#		if self._daisyChainID < 0:
#			Core.warning('Error in Initizalizing PI DaisyChain')
#			#raise EnvironmentError, 'Error in Initizalizing PI DaisyChain'
#			return
#	
#		#print "Debug print: szDevices=" + str(szDevices.value)
#		
#		if self._noOfDevDet.value != self.numberOfAxes:
#			Core.info("Number of detected devices (" + str(self._noOfDevDet) + \
#				") does not match number of expected devices (" + str(self.numberOfAxes) +")!")
#			self.numberOfAxes = self._noOfDevDet.value
#	
#		self._devIDs = [C.c_int() for i in range(self.numberOfAxes)]
#		self._axisIDs = [C.c_char() for i in range(self.numberOfAxes)]
#	
#		# initizalize controllers and get axis identifiers
#		cBuffer = (C.c_char*255)()
#		for i in range(self.numberOfAxes):
#			self._devIDs[i] = self._dll.PI_ConnectDaisyChainDevice(self._daisyChainID, i+1);
#			if self._devIDs[i] < 0:
#				raise EnvironmentError, 'Error in Connecting PI stage ' + str(i+1)
#			
#			if not self._dll.PI_qSAI_ALL(self._devIDs[i], cBuffer, 255):
#				Core.info("Could not read SAI? ALL for device " + str(self._devIDs[i]) + \
#					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
#				raise EnvironmentError, "Could not read SAI? ALL for device " + \
#					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
#			else:
#				self._axisIDs[i] = cBuffer.value[:-1]
#	
# 
#		#initialize all other variables needed to the detected number of axis
#		self._negRangeLimit	 = [C.c_double() for i in range(self.numberOfAxes)]
#		self._posRangeLimit	 = [C.c_double() for i in range(self.numberOfAxes)]
#		self._pos			   = [C.c_double() for i in range(self.numberOfAxes)]
#		self._velocity			= [0 for i in range(self.numberOfAxes)]
#		self._stageMoved		= [False for i in range(self.numberOfAxes)]
#	
#		Positioner.open(self, updateGUI)
#		
#		if not self.initalized:
#			self.initSequence()
#===============================================================================


	def close(self, updateGUI = True):
		
		if self.opened:		
			for i in range(self.numberOfAxes):
				self._dll.PI_CloseConnection(self._devIDs[i])
		
		if self._daisyChainID > -1:
			self._dll.PI_CloseDaisyChain(self._daisyChainID)
	
		Positioner.close(self, updateGUI)
		
		
	def initSequence(self):
		"""
		Sequence of commands that needs to be run once after connecting to the devices
		i.e. after succesfully finishing the open() command
		"""
		if self.opened:
			Core.info("Initialize Stages...")
			
			self.initStages()
			self.setServoOn()
			self.referenceIfNeeded()
			self.getLimits()
			
			self._setVelocity(self._startVelocity)
			self.moveAbs(self.lateralCenterPosition)
			
			self.initalized = True
		else:
			Core.info("Stage not open: initialization skipped...")
	

	def initStages(self):
		"""
		Implementation of CST and qCST for making sure that the connected stages
		are really the ones that are supposed to be used.
		Not needed if working with predefined controllers only.
		19.12.2012: Stage types 'M-110.1DG-NEW' used for each controller
		IMPLEMENT IF NEEDED (see also InitStage() in the PI C++ examples...)
		"""
		pass
	
	def setServoOn(self):
	
		if not self.opened:
			return

		svo_on = C.c_bool(True)
		for i in range(self.numberOfAxes):
			if not self._dll.PI_SVO(self._devIDs[i], self._axisIDs[i], C.byref(svo_on)):
				Core.info("PI_SVO failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_SVO failed for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
	
	def referenceIfNeeded(self):
	
		if not self.opened:
			return
		
		self.referenced = [False for i in range(self.numberOfAxes)]
	
		#check if axes are already referenced
		for i in range(self.numberOfAxes):
			
			bRef = C.c_bool(False)
			if not self._dll.PI_qFRF(self._devIDs[i], self._axisIDs[i], C.byref(bRef)):
				Core.info("PI_qFRF failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_qFRF failed for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
			else:
				self.referenced[i] = bRef.value
				
			if self.referenced[i]:
				Core.info("Device " + str(self._devIDs[i]) + ", axis " + \
					str(self._axisIDs[i]) + " already referenced.")
	
		if all(self.referenced):
			return
		
		#now reference the axes if it is still needed
		for i in range(self.numberOfAxes):
			if self.referenced[i]:
				continue
		
			bFlag = C.c_bool(False)
			if not self._dll.PI_qTRS(self._devIDs[i], self._axisIDs[i], C.byref(bFlag)):
				Core.info("PI_qTRS failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_qTRS failed for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
			
			if bFlag.value: 	#stage has reference switch
				#reference by move to reference switch
				if not self._dll.PI_FRF(self._devIDs[i], self._axisIDs[i]):
					Core.info("PI_FRF failed for device " + str(self._devIDs[i]) + \
						", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
					raise EnvironmentError, "PI_FRF failed for device " + \
						str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
		
				Core.info("Reference device " + str(self._devIDs[i]) + \
					", axis " + str(self._axisIDs[i]) + " by reference switch.")
			
			else:		# try referencing by negative limit switch
				#look for limit switches:
				if not self._dll.PI_qLIM(self._devIDs[i], self._axisIDs[i], C.byref(bFlag)): 
					Core.info("PI_qLIM failed for device " + str(self._devIDs[i]) + \
						", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
					raise EnvironmentError, "PI_qLIM failed for device " + \
						str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
				
				if bFlag.value:
					if not self._dll.PI_FNL(self._devIDs[i], self._axisIDs[i]): 
						Core.info("PI_FNL failed for device " + str(self._devIDs[i]) + \
						", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
						raise EnvironmentError, "PI_FNL failed for device " + \
							str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
				else:
					raise EnvironmentError, "Neither a limit nor a reference switch found for device " + \
						str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
		
		
		#wait for completion of reference movement
		timeout = 30;	# (s) approximately, due missing time import in Positioners
		for i in range(self.numberOfAxes):
			
			if self.referenced[i]:
				continue
			
			bCtrlReady = C.c_bool(False)
			counter = 0
			while not bCtrlReady.value:
				if not self._dll.PI_IsControllerReady(self._devIDs[i], C.byref(bCtrlReady)): 
					Core.info("PI_IsControllerReady failed for device " + str(self._devIDs[i]) + \
						", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
					raise EnvironmentError, "PI_IsControllerReady failed for device " \
						+ str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
				sleep(0.2)
				counter += 0.2
				if counter > timeout:
					raise EnvironmentError, "Device " + str(self._devIDs[i]) + \
						", axis" + str(self._axisIDs[i]) + "ran into timeout (" + str(timeout) + "s) at reference check."
				
		
		#Check if reference move was performed properly
		for i in range(self.numberOfAxes):
			
			if self.referenced[i]:
				continue
			
			bRef = C.c_bool(False)
			if not self._dll.PI_qFRF(self._devIDs[i], self._axisIDs[i], C.byref(bRef)):
				Core.info("PI_qFRF failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_qFRF failed for device " + \
					str(self._devIDs[i])
			else:
				self.referenced[i] = bRef.value
				
			if self.referenced[i]:
				Core.info("Device " + str(self._devIDs[i]) + ", axis " + \
					str(self._axisIDs[i]) + " successfully referenced.")
			else:
				Core.info("Device " + str(self._devIDs[i]) + ", axis " + \
					str(self._axisIDs[i]) + " not referenced!")
				Core.info("Error: " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "Device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + " not referenced!"
		
	def getLimits(self):
	
		if not all(self.referenced):
			raise EnvironmentError, "Not all devices referenced."
		
		for i in range(self.numberOfAxes):
			if not self._dll.PI_qTMN(self._devIDs[i], self._axisIDs[i], C.byref(self._negRangeLimit[i])):
				Core.info("PI_qTMN failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_qTMN failed for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
			if not self._dll.PI_qTMX(self._devIDs[i], self._axisIDs[i], C.byref(self._posRangeLimit[i])):
				Core.info("PI_qTMX failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_qTMX failed for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
		
			#Check consistency with data ranges provided in Settings file
			if self.dataRanges[0][i] < self._negRangeLimit[i].value:
				self.dataRanges[0][i] = self._negRangeLimit[i].value
				Core.info("Minimum data range adapted for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self.dataRanges[0][i]))
			if self.dataRanges[1][i] > self._posRangeLimit[i].value:
				self.dataRanges[1][i] = self._posRangeLimit[i].value
				Core.info("Maximum data range adapted for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self.dataRanges[1][i]))
				
			#Check consistency with coordinate ranges provided in Settings file
			if self.coordinateRanges[0][i] < self._negRangeLimit[i].value*1E-3:
				self.coordinateRanges[0][i] = self._negRangeLimit[i].value*1E-3
				Core.info("Minimum data range adapted for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self.coordinateRanges[0][i]))
			if self.coordinateRanges[1][i] > self._posRangeLimit[i].value*1E-3:
				self.coordinateRanges[1][i] = self._posRangeLimit[i].value*1E-3
				Core.info("Maximum data range adapted for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self.coordinateRanges[1][i]))


	def _setVelocity(self, vel):
	
		for i in range(self.numberOfAxes):
			if self._velocity[i] != vel[i]:
				target = C.c_double(vel[i])
				if not self._dll.PI_VEL(self._devIDs[i], self._axisIDs[i], C.byref(target)):
					Core.info("PI_VEL failed for device " + str(self._devIDs[i]) + \
						", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
					raise EnvironmentError, "PI_VEL failed for device " + \
						str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
			
		self._velocity = vel
		
	def _getVelocity(self):
		c_vel = [C.c_double() for i in range(self.numberOfAxes)]
		for i in range(self.numberOfAxes):
			if not self._dll.PI_qVEL(self._devIDs[i], self._axisIDs[i], C.byref(c_vel[i])):
				Core.info("PI_qVEL failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_qVEL failed for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
			
		self._velocity = [c_vel[i].value for i in range(self.numberOfAxes)]
		return self._velocity


	def sendData(self, data):
	
		if not all(self.referenced):
			raise EnvironmentError, "Not all devices referenced."
		
		if self.waitForMov:
			self.syncEventMovementDone.clear()
		
		if self.measTime:
			t_stage = clock()
		
		self._pos = [C.c_double(data[i]) for i in range(self.numberOfAxes)]
		for i in range(self.numberOfAxes):
			if self.position[i] != data[i]*1E-3:
				self._stageMoved[i] = True 
				
				if self.measTime:
					t_ax = clock()
				
				if not self._dll.PI_MOV(self._devIDs[i], self._axisIDs[i], C.byref(self._pos[i])):
					Core.info("PI_MOV failed for device " + str(self._devIDs[i]) + \
						", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
					raise EnvironmentError, "PI_MOV failed for device " + \
						str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
						
				if self.measTime:
					Core.info("Axis movement initiated. Duration (s): " + str(clock()-t_ax))
				
		if any(self._stageMoved) and self.waitForMov:
			self.waitForMovementDone()
			
		self.syncEventMovementDone.set()
	
		#reses stageMoved flag
		self._stageMoved = [False for i in range(self.numberOfAxes)]
		
		if self.measTime:
			Core.info("Stage movement complete. Duration (s): " + str(clock()-t_stage))
	
	def getData(self):
	
		if not all(self.referenced):
			raise EnvironmentError, "Not all devices referenced."
		
		for i in range(self.numberOfAxes):
			if not self._dll.PI_qPOS(self._devIDs[i], self._axisIDs[i], C.byref(self._pos[i])):
				Core.info("PI_qPOS failed for device " + str(self._devIDs[i]) + \
					", axis" + str(self._axisIDs[i]) + ": " + str(self._returnError(self._devIDs[i])))
				raise EnvironmentError, "PI_qPOS failed for device " + \
					str(self._devIDs[i]) + ", axis" + str(self._axisIDs[i])
			
		return [self._pos[i].value for i in range(self.numberOfAxes)]
		

	def isMoving(self):
		""" takes ca. 33ms / axis for 38400 baud
			takes ca. 25ms / axis for 115200 baud
		"""	
		
		if self.measTime:
			t_start = clock()
		
		bFlag = C.c_bool(False)
		for i in range(self.numberOfAxes):
			if self._stageMoved[i]:
				if not self._dll.PI_IsMoving(self._devIDs[i],  C.byref(C.c_int(0)), C.byref(bFlag)):
					Core.info("PI_IsMoving failed for device " + str(self._devIDs[i]) + \
						": " + str(self._returnError(self._devIDs[i])))
					raise EnvironmentError, "PI_IsMoving failed for device " + \
						str(self._devIDs[i])
				else:
					self._stageMoved[i] = bFlag.value
			
		if self.measTime:
			Core.info("Check if Moving. Duration (s): " + str(clock() - t_start))
		
		return any(self._stageMoved)

	def waitForMovementDone(self, sleepTime=0.001):
		while self.isMoving():
			sleep(sleepTime)


class Piezoconcept(Positioner):
	"""
	A simple class for the Piezo concept FOC100 nanopositioning system
	"""
	port_settings = {}
	
	"""A dictionary of serial port settings.  It is passed as the keyword
	arguments to the constructor of the underlying serial port object, so
	see the documentation for pyserial for full explanations.
	
	port
		Device name or port number number or None.
	baudrate
		Baud rate such as 9600 or 115200 etc.
	bytesize
		Number of data bits. Possible values: FIVEBITS, SIXBITS, SEVENBITS, EIGHTBITS
	parity
		Enable parity checking. Possible values: PARITY_NONE, PARITY_EVEN, PARITY_ODD PARITY_MARK, PARITY_SPACE
	stopbits
		Number of stop bits. Possible values: STOPBITS_ONE, STOPBITS_ONE_POINT_FIVE, STOPBITS_TWO
	timeout
		Set a read timeout value.
	xonxoff
		Enable software flow control.
	rtscts
		Enable hardware (RTS/CTS) flow control.
	dsrdtr
		Enable hardware (DSR/DTR) flow control.
	writeTimeout
		Set a write timeout value.
	interCharTimeout
		Inter-character timeout, None to disable (default).
	"""
	serial_port_lock = thr.Lock()

	def __init__(self, settings):
		"""Constructor.
		
		"""
		self.termination_character = '\n'
		self.port_settings = {
					'baudrate':115200,
					'bytesize':serial.EIGHTBITS,
					'parity':serial.PARITY_NONE,
					'stopbits':serial.STOPBITS_ONE,
					'timeout':1, #wait at most one second for a response
		  		  # 'writeTimeout':1, #similarly, fail if writing takes >1s
				  # 'xonxoff':False, 'rtscts':False, 'dsrdtr':False,
					}
		self.recenter()
		Positioner.__init__(self, settings)
		
		# The variable lastPosition is used to store the
		# position between calls to close() and open(). At
		# the beginning it is initialized to the start 
		# position, so that at the first call to open(), the
		# piezo will move to this position.
		self.lastPosition = [
			self.settings.lateralCenterPosition[0],
			self.settings.lateralCenterPosition[1],
			self.settings.axialStartPosition]
		
		# The data variable stores the current data sent to
		# the controller. 
		self.data = N.zeros(3, dtype = N.uint16)
		
		# The serial port object is constructed here but will
		# be opened later.

		
	def open(self, updateGUI = True):
		"""Open communications with the serial port.
		
		If no port is specified, it will attempt to autodetect.  If quiet=True
		then we don't warn when ports are opened multiple times.
		"""
		#old variables - still used?
		port=None
		quiet=True
		
		with self.communications_lock:
			if hasattr(self,'ser') and self.ser.isOpen():
				if not quiet: print "Warning: attempted to open an already-open port!"
				return
			if port is None: port=self.find_port()
			assert port is not None, "We don't have a serial port to open, meaning you didn't specify a valid port and autodetection failed.  Are you sure the instrument is connected?"
			self.ser = serial.Serial(port,**self.port_settings)
			self.ser_io = io.TextIOWrapper(io.BufferedRWPair(self.ser, self.ser, 1),  
										   newline = self.termination_character,
										   line_buffering = True)
			#the block above wraps the serial IO layer with a text IO layer
			#this allows us to read/write in neat lines.  NB the buffer size must
			#be set to 1 byte for maximum responsiveness.
			assert self.test_communications(), "The instrument doesn't seem to be responding.  Did you specify the right port?"
			
			#self.open(port, False)

			Positioner.open(self, updateGUI)

			self.moveAbs(self.lastPosition)
			
	def close(self, updateGUI = True):
		"""Release the serial port
		
		Moves the piezo stage to zero position. The serial port is freed so that other
		programs can use it.
		
		The current position is stored in self.lastPosition
		
		If updateGUI is True the associated
		controlWindow will be updated."""
		
		self.lastPosition = self.position.copy()
		
		self.recenter
		
		with self.communications_lock:
			try:
				self.ser.close()
			except Exception as e:
				print "The serial port didn't close cleanly:", e
				
		Positioner.close(self, updateGUI)
		
	def sendData(self,data):
		"""Write a string to the serial port"""
		cmd = ['MOVEX ','MOVEY ','MOVEZ ']
		unit = 'n'
		
		with self.communications_lock:
			assert self.ser.isOpen(), "Warning: attempted to write to the serial port before it was opened.  Perhaps you need to call the 'open' method first?"
			try:		
				if self.ser.outWaiting()>0: self.ser.flushOutput() #ensure there's nothing waiting
			except AttributeError:
				if self.ser.out_waiting>0: self.ser.flushOutput() #ensure there's nothing waiting

			for ch in range(self.numberOfAxes):
				self.write(cmd[ch]+str(data[ch])+unit)
				
	def getData(self):
		"""Gets the position data for [x, y, z] in micrometers."""
		data = N.zeros(self.numberOfAxes, dtype = N.float32)
		cmd = ['GET_X','GET_Y ','GET_Z']
		
		for ch in range(self.numberOfAxes):
			data[ch] = self.write(cmd[ch])
		return data
	
	def setVelocity(self,data):
		"""Sets velocity, which is defined as time between points in seconds"""
		unit = 's'
		self.write('STIME ' + str(data) + unit)
		
	def getVelocity(self):
		""" Gets velocity"""
		data = self.write('GTIME')
		
			
	def flush_input_buffer(self):
		"""Make sure there's nothing waiting to be read, and clear the buffer if there is."""
		with self.communications_lock:
			if self.ser.inWaiting()>0: self.ser.flushInput()
	def readline(self, timeout=None):
		"""Read one line from the serial port."""
		with self.communications_lock:
			return self.ser_io.readline().replace(self.termination_character,"\n")
	def test_communications(self):
		"""Check if the device is available on the current port.  
		
		This should be overridden by subclasses.  Assume the port has been
		successfully opened and the settings are as defined by self.port_settings.
		Usually this function sends a command and checks for a known reply."""
		with self.communications_lock:
			return True
	def find_port(self):
		"""Iterate through the available serial ports and query them to see
		if our instrument is there."""
		with self.communications_lock:
			success = False
			for port_name, _, _ in serial.tools.list_ports.comports(): #loop through serial ports, apparently 256 is the limit?!
				try:
					print "Trying port",port_name
					self.open(port_name)
					success = True
					print "Success!"
				except:
					pass
				finally:
					try:
						self.close()
					except:
						pass #we don't care if there's an error closing the port...
				if success:
					break #again, make sure this happens *after* closing the port
			if success:
				return port_name
			else:
				return None



	def INFO(self):
		return self.query("INFOS",multiline=True,termination_line= "\n \n \n \n",timeout=.1,)

			
			
class DigitalStepAnalogPositioner(Positioner):
	"""Analog Positioner that is controlled by digital signal. Digital Output is allways a relative distance to move
	only 1 axis
	"""
	def __init__(self, settings, scopeWindow = None):
		
		Positioner.__init__(self, settings)
		
		self.realativeMovePin = NIDAQmx.NIDAQmxDigitalOutputTask( \
			'digitalRelativePos', settings.device, settings.port, \
			settings.linesRelativeMove)
		
		self.clockPin = NIDAQmx.NIDAQmxDigitalOutputTask( \
			'clockPos', settings.device, settings.port, \
			settings.linesClock)
		
		self.clearPin = NIDAQmx.NIDAQmxDigitalOutputTask( \
			'clearPos', settings.device, settings.port, \
			settings.linesClear)
		
		self.positiveEdge=N.zeros((1, 3),dtype=N.uint8)
		self.positiveEdge[0,:]=N.append(N.append(N.zeros(1),N.ones(1)),N.zeros(1))
		
		self.clearPin.setData(self.positiveEdge)
				
		self.positionOld=0
		
	def sendData(self, data):
		
		if not self.opened:
			raise EnvironmentError, 'Laser scanner not open'
				
		dataInt16=N.uint16(data[0]/self.dataRanges[1]*2**16)
		
		if dataInt16>self.positionOld:
			self.relativeMove=dataInt16-self.positionOld
		else:
			self.relativeMove=2**16-self.positionOld+dataInt16

		self.positionOld=dataInt16

		self.convertBinary(self.relativeMove)
		
		self.realativeMoveSignal=self.dataBinaryArray
		
		self.realativeMovePin.setData(self.realativeMoveSignal)
		
		self.clockPin.setData(self.positiveEdge)
		
		
	def convertBinary(self, data):
		
		self.dataInt16=N.uint16(data)
		
		self.dataBinaryString=N.binary_repr(self.dataInt16,width=16)
		
		self.dataBinaryArray=N.zeros((16,1),dtype=N.uint8)
			
		for i in range(16):
			self.dataBinaryArray[i]=N.uint8(self.dataBinaryString[i])
			
	def setPosZero(self):
		self.clearPin.setData(self.positiveEdge)
				
		self.positionOld=0	
		 