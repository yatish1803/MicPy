#===============================================================================
# NIDAQmx.py
# 
# This file includes classes for interfacing data I/O cards from National 
# Instruments. The NIDAQmx driver is used.
#===============================================================================

# python libraries:
import numpy as N
import ctypes as C
from time import time, sleep
import threading

# MicPy imports:
from Core import info, warning
import Settings
import Definitions

def nidaqDLL():
	"""Open the .dll to control a NIDAQmx device.
	
	This function opens 'C:/windows/system32/nicaiu.dll' which is
	used to control a National Instruments data acquisition
	device.
	
	@rtype:	ctypes dll object
	@return:	The object representing the opened library."""
	try:
		dll = C.windll.LoadLibrary(Settings.NIDAQmx.dllpath)
	except OSError('NIDAQmxTask: dll could not be opened'):
		dll = None
	return dll

def resetDevice(dll, device):
	"""resets the nidaq-device
	seems to have no effect, strange...
	@param device: device number"""
	
	dll.DAQmxResetDevice("dev" + repr(device))

def registerStartTriggerForOutputTask(dll, task, analogTriggerSource, \
	edgeDetection, triggerLevel):
	"""@param edgeDetection: Determines whether the callback function is 
						executed upon detection of a falling or rising edge or 
						both
						0: rising edge
						1: falling edge"""
	defs = Definitions.NIDAQ
	if edgeDetection:
		triggerSlope = C.c_int32(defs.DAQmx_Val_FallingSlope)
	else:
		triggerSlope = C.c_int32(defs.DAQmx_Val_RisingSlope )
		
	dll.DAQmxCfgAnlgEdgeStartTrig(task.handle,analogTriggerSource,triggerSlope,C.c_double(triggerLevel))


	

class NIDAQmxTask:
	"""Data acquisition or generation with a NIDAQmx device.
	
	This class represents a task of a National Instruments data
	acquisition device. A task can control input or output or
	both."""
	def __init__(self, name):
		"""
		@param dll:	The library to use; use L{nidaqDLL} to open it.
		@type dll:	ctypes dll object
		
		@param name:	Name of the Task, only used for identification;
							must be unique.
		@type name:		String
		"""
		self.dll = nidaqDLL()
		
		# size of Taskhandle is 4 bytes:
		self.handle = C.c_uint64(0)
		self.errCheck(self.dll.DAQmxCreateTask( \
			C.create_string_buffer(name), \
			C.byref(self.handle)))
		self.name = name

		self.started = False
		
		self.taskStartEvent = threading.Event()
		self.taskDoneEvent = threading.Event()
	
	def route(self, source, destination):
		
		s = C.create_string_buffer(source)
		d = C.create_string_buffer(destination)
		self.errCheck(self.dll.DAQmxConnectTerms(s, d, \
			Definitions.NIDAQ.DAQmx_Val_DoNotInvertPolarity))
		
	def deRoute(self, source, destination):
		
		s = C.create_string_buffer(source)
		d = C.create_string_buffer(destination)
		self.errCheck(self.dll.DAQmxDisconnectTerms(s, d, \
			Definitions.NIDAQ.DAQmx_Val_DoNotInvertPolarity))
	
	def getMasterTimebaseSource(self):
		bufferSize = 100
		data = C.create_string_buffer('', bufferSize)
		self.errCheck(self.dll.DAQmxGetMasterTimebaseSrc( \
			self.handle, \
			data,
			bufferSize))
		return data.value
	
	def getMasterTimebaseRate(self):
		data = C.c_double(0)
		self.errCheck(self.dll.DAQmxGetMasterTimebaseRate( \
			self.handle, \
			C.byref(data)))
		return data.value
	
	def setReferenceClockSource(self, source):
		data = C.create_string_buffer(source)
		self.errCheck(self.dll.DAQmxSetRefClkSrc( \
			self.handle, \
			data))
	
	def setReferenceClockRate(self, rate):
		data = C.c_double(rate)
		self.errCheck(self.dll.DAQmxSetRefClkRate( \
			self.handle,
			data))
	
	def setDelayFromSampleClockUnits(self, unit = 'ticks'):
		if unit == 'ticks':
			data = C.c_int32(Definitions.NIDAQ.DAQmx_Val_Ticks)
		else:
			raise NotImplementedError
		self.errCheck(self.dll.DAQmxSetDelayFromSampClkDelayUnits( \
			self.handle, data))
	
	def getDelayFromSampleClock(self):
		data = C.c_double(0)
		self.errCheck(self.dll.DAQmxGetDelayFromSampClkDelay( \
			self.handle, C.byref(data)))
		return data.value
	
	def setDelayFromSampleClock(self, delay):
		data = C.c_double(delay)
		self.errCheck(self.dll.DAQmxSetDelayFromSampClkDelay( \
			self.handle, data))
	
	def setStartTriggerDelayUnits(self, unit = 'ticks'):
		if unit == 'ticks':
			data = C.c_int32(Definitions.NIDAQ.DAQmx_Val_Ticks)
		else:
			raise NotImplementedError
		self.errCheck(self.dll.DAQmxSetStartTrigDelayUnits( \
			self.handle, data))
	
	def getStartTriggerDelay(self):
		data = C.c_double(0)
		self.errCheck(self.dll.DAQmxGetStartTrigDelay( \
			self.handle, C.byref(data)))
		return data.value

	def setStartTriggerDelay(self, delay):
		data = C.c_double(delay)
		self.errCheck(self.dll.DAQmxSetStartTrigDelay( \
			self.handle, data))
	
	def getSampleClockActiveEdge(self):
		data = C.c_int32(0)
		self.errCheck(self.dll.DAQmxGetSampClkActiveEdge(self.handle, \
			C.byref(data)))
		return data.value
	
	def setSampleClockActiveEdge(self, mode):
		data = C.c_int32(mode)
		self.errCheck(self.dll.DAQmxSetSampClkActiveEdge(self.handle, \
			data))
	
	def start(self):
		"""Starts the task by calling DAQmxStartTask."""
		self.errCheck(self.dll.DAQmxStartTask(self.handle))
		self.started = True
		self.startingTime = time()
	
	def stop(self):
		"""Stops the task by calling DAQmxStopTask."""
		self.errCheck(self.dll.DAQmxStopTask(self.handle))
		self.started = False
		
	def clear(self):
		"""Stops and clears the Task and frees its recources"""
		self.errCheck(self.dll.DAQmxClearTask(self.handle))
		self.started = False
		
	def checkTaskDone(self):
		done = C.c_uint32(0)
		self.errCheck(self.dll.DAQmxIsTaskDone( \
			self.handle, C.byref(done)))
		return done.value != 0
		

	def waitTaskDone(self, sleeptime = None):
		"""
		Don't call this on continuous tasks."""
		while not self.checkTaskDone():
			if sleeptime:
				sleep(sleeptime)
			else:
				sleep(Settings.Managers.standardSleepTime)

	def setTiming(self, sampleRate, numberOfSamples, finite, clock=None):
		"""Set timing parameters of the task.
		
		This method will call DAQmxCfgSampClkTiming to set the
		given parameters. If the task is running, it will be stopped.
		
		@param sampleRate:	defines the number of samples acquired or
		generated per second
		@type sampleRate:		Float
		
		@param numberOfSamples: The behaviour of this parameter depends 
		on whether the task is finite or not and whether it is an
		acquisition or a generation task. See NIDAQmx documentation for
		details.
		@type numberOfSamples:	Integer
		
		@param finite: Defines if the task is finite or continuous.
		@type finite: Bool"""
		
		if self.started:
			warning('NIDAQmxTask: Warning, ' + \
				'setting timing of a started task')
		self.stop()
		
		defs = Definitions.NIDAQ
		
		if finite:
			mode = defs.DAQmx_Val_FiniteSamps
		else:	# continuous
			mode = defs.DAQmx_Val_ContSamps
		
#		self.numberOfSamples = int(numberOfSamples)
		self.numberOfSamples = N.array([numberOfSamples], dtype=N.int32)[0]

		self.finite = finite
		self.clock=clock
		
		#self.errCheck(self.dll. \
		#	DAQmxCfgSampClkTiming( \
		#	self.handle, \
		#	0, # clock source is 'OnBoardClock' \
		#	C.c_double(sampleRate), \
		#	defs.DAQmx_Val_Rising, \
		#	C.c_int32(mode), \
		#	C.c_uint64(self.numberOfSamples)))
		
		if self.clock==None:
			self.errCheck(self.dll. \
				DAQmxCfgSampClkTiming( \
					self.handle, \
					0, # clock source is 'OnBoardClock' \
					C.c_double(sampleRate), \
					defs.DAQmx_Val_Rising, \
					C.c_int32(mode), \
					C.c_uint64(self.numberOfSamples)))
		else:
			self.errCheck(self.dll. \
				DAQmxCfgSampClkTiming( \
					self.handle, \
					C.create_string_buffer(self.clock), # clock source is 'OnBoardClock' \
					C.c_double(sampleRate), \
					defs.DAQmx_Val_Rising, \
					C.c_int32(mode), \
					C.c_uint64(self.numberOfSamples)))
		
		
		self.sampleRate = self.getSampleRate()
	
	def getSampleRate(self):
		"""Get the current sample rate of this task.
		
		The NIDAQ-Hardware does not provide arbitrary sample rates. The
		real sample rate may differ from the one that was chosen with
		setTiming. This method returns the sample rate that the hardware
		actually uses.
		
		@return: The sample rate in samples / second.
		@rtype: Float"""
		data = C.c_double(0)
		self.errCheck(self.dll.DAQmxGetSampClkRate( \
			self.handle, C.byref(data)))
		return data.value		
	
	def taskControl(self, action):
		"""Provides more detailed control of NIDAQmx tasks.
		
		This method DAQmxTaskControl to set the state of the Task.
		
		@param action:	Available actions are 'Start', 'Stop', 'Verify', 
		'Commit', 'Reserve', 'Unreserve', 'Abort'. Use one of the
		entries called 'DAQmx_Val_Task_...' in Definitions.NIDAQ
		@type action:	Integer"""
		self.errCheck(self.dll.DAQmxTaskControl( \
			self.handle, C.c_int32(action)))
	
	def synchronize(self, device, type):
		"""Set trigger to synchronize with the given input device.
		
		@param type: Defines if this task should be synchronized to an
		input or output task.
		@type type: 'input' or 'output'
		
		This method will call DAQmxCfgDigEdgeStartTrig to set the start
		trigger for the output task to the 'StartTrigger' source of the
		given device, defined by Settings['dataIO']['inputDeviceName'].
		This way the output task will start when the input task is
		started. Use L{unsetTrigger} to restore untriggered
		behaviour."""
		defs = Definitions.NIDAQ
		
		sourceName = defs.deviceIdentifierString + repr(device)
		if type == 'input':
			sourceName += defs.inputIdentifierString
		elif type == 'output':
			sourceName += defs.outputIdentifierString
		else:
			raise NotImplementedError
		sourceName += defs.startTriggerIdentifierString
		
		self.errCheck(self.dll.DAQmxCfgDigEdgeStartTrig( \
			self.handle, \
			C.create_string_buffer(sourceName), \
			defs.DAQmx_Val_RisingSlope))
	
	def unsetTrigger(self):
		"""Remove the triggering using DAQmxDisableStartTrig.
		
		See also L{NIDAQmxInputTask.setTrigger}."""
		self.triggered = False
		
		self.triggerChannel = 0
		self.triggerLevel = 0
		self.triggerSlope = 'rising'
		
		self.errCheck(self.dll. \
			DAQmxDisableStartTrig( \
			self.handle))
	
	def registerTaskDoneFunc(self, callbackFunc, *args, **kwargs):
		"""Register a function which is called after a task is done.
		
		@param callbackFunction: The error code returned by the function in 
		the event of an error or warning. A value of 0 indicates success. 
		A positive value indicates a warning. A negative value indicates an 
		error."""
		# options:
		# 	0: function is called in thread which called registerTaskDoneFunc()
		# 	Definitions.NIDAQ.DAQmx_Val_SynchronousEventCallbacks
		self._callbackData = C.c_int(0)
		def _cviCallback(handle, status, callbackData = C.byref(self._callbackData)):
			if callbackFunc != None:
				try:
					callbackFunc(*args, **kwargs)
					return 0
				except:
					return -1
		wrapper = C.CFUNCTYPE(C.c_int32, C.c_uint32, C.c_uint32, C.c_void_p)
		self.callbackFunc = wrapper(_cviCallback)
		options = 0
		self.errCheck(self.dll.DAQmxRegisterDoneEvent(self.handle, \
			C.c_uint32(options), self.callbackFunc, None))
	
	def __del__(self):
		"""Clears the NIDAQmx task by calling DAQmxClearTask."""
		self.errCheck(self.dll.DAQmxClearTask( \
			self.handle))
	
	def errCheck(self, errorCode):
		"""Raise an exception if errorCode indicates an error.
		
		This method will analyse the passed errorCode. If an error is
		indicated an exception with the corresponding error string
		will be raised. If a warning is indicated, the corresponding
		warning message is logged.
		
		@param errorCode:	An error code returned by a NIDAQmx library
		function call.
		@type errorCode:	Integer"""
		if errorCode == 0:
			return
		
		# else:
		n = Definitions.NIDAQ.errorStringLength
		errorString = C.create_string_buffer(n)
		self.dll.DAQmxGetErrorString(errorCode, \
			errorString, n)
		if errorCode > 0: # warning
			warning('NIDAQmxTask: Warning, ' + \
				errorString.value)
		else:	# error
			raise EnvironmentError, errorString.value
		
class DummyTask:
	"""Data acquisition or generation with a NIDAQmx device.
	
	This class represents a task of a National Instruments data
	acquisition device. A task can control input or output or
	both."""
	def __init__(self, name, channels = None, sampleRate = 10000, \
		numberOfSamples = 1000, finite = False):
		
		"""
		@param dll:	The library to use; use L{nidaqDLL} to open it.
		@type dll:	ctypes dll object
		
		@param name:	Name of the Task, only used for identification;
							must be unique.
		@type name:		String
		"""
		self.dll = None
		self.handle = C.c_uint32(0)
		self.name = name
		self.started = False
		self.taskStartEvent = threading.Event()
		self.taskDoneEvent = threading.Event()
		self.channels = channels
		self.setTiming(sampleRate, numberOfSamples, finite)
		self.callbackFunc = None
	
	def start(self):
		"""Starts the task by calling DAQmxStartTask."""
		th = threading.Thread(target = self.callbackFunc)
		th.start()
		self.started = True
		self.startingTime = time()
	
	def stop(self):
		"""Stops the task by calling DAQmxStopTask."""
		self.started = False
		
	def clear(self):
		"""Stops and clears the Task and frees its recources"""
		self.started = False
	
	def setTiming(self, sampleRate, numberOfSamples, finite):
		"""Set timing parameters of the task.
		
		This method will call DAQmxCfgSampClkTiming to set the
		given parameters. If the task is running, it will be stopped.
		
		@param sampleRate:	defines the number of samples acquired or
		generated per second
		@type sampleRate:		Float
		
		@param numberOfSamples: The behaviour of this parameter depends 
		on wether the task is finite or not and wether it is an
		acquisition or a generation task. See NIDAQmx documentation for
		details.
		@type numberOfSamples:	Integer
		
		@param finite: Defines if the task is finite or continuous.
		@type finite: Bool"""
		
		if self.started:
			warning('NIDAQmxTask: Warning, ' + \
				'setting timing of a started task')
		self.stop()
		
		self.sampleRate = sampleRate
		self.numberOfSamples = int(numberOfSamples)
		self.finite = finite
		
		#self.sampleRate = self.getSampleRate()
	
	def getSampleRate(self):
		return self.sampleRate
	
	def setData(self, data):
		"""Writes data to output buffer.
		
		This method will call L{setTiming} with the given number of
		samples and then use DAQmxWriteAnalogF64 to give the data to
		the NIDAQ Hardware. The ScopeWindow will be used to display
		the data.
		
		@param data:	The voltage values to be output. The length of
		the first dimension has to match the number of channels
		assigned to this output task.
		@type data:	A 2D numpy array"""
		
		numberOfSamples = data.shape[1]
		if (numberOfSamples < 500) and (not self.finite):
			repeats = N.ceil(500.0 / numberOfSamples)
			data = data.repeat(repeats, 0)
			data = data.reshape(len(self.channels), -1)
		else:
			assert data.flags.contiguous
		
		self.data = data
		
		self.stop()
		
		self.setTiming(self.sampleRate, \
		    numberOfSamples = data.shape[1], finite = self.finite)
		
		self.start()
	
	def registerTaskDoneFunc(self, callbackFunc, *args, **kwargs):
		"""Register a function which is called after a task is done.
		
		@param callbackFunction: The error code returned by the function in 
		the event of an error or warning. A value of 0 indicates success. 
		A positive value indicates a warning. A negative value indicates an 
		error."""
		# options:
		# 	0: function is called in thread which called registerTaskDoneFunc()
		# 	Definitions.NIDAQ.DAQmx_Val_SynchronousEventCallbacks
		self.callbackFunc = lambda: callbackFunc(*args, **kwargs)
	
	def _setTaskDoneEvent(self):
		if self.data.shape[1] >= self.taskDoneMinNumberOfSamples:
			self.taskDoneEvent.set()
			#self.taskDoneEvent.clear()
	
	def registerTaskDoneEvent(self, enable, minNumberOfSamples = 3):
		if enable:
			self.taskDoneMinNumberOfSamples = minNumberOfSamples
			self.registerTaskDoneFunc(self._setTaskDoneEvent)
		else:
			self.waitTaskDone()
			self.registerTaskDoneFunc(None)
	
	def _callCallbackFunc(self):
		sleep(self.numberOfSamples / self.sampleRate)
		self.callbackFunc()

class NIDAQmxInputTask(NIDAQmxTask):
	"""Data acquisition with a NIDAQmxTask.
	
	This class is used to perform data acquisition with a
	National Instruments data acquisition device."""
	def __init__(self, name, device, channels, ranges, \
		sampleRate, numberOfSamples, finite, mode=None):
		"""Constructor.
		
		@param dll: see L{NIDAQmxTask.__init__}
		@param name: see L{NIDAQmxTask.__init__}
		
		@param device: The number of the device to use.
		@type device: Integer
		
		@param channels:	The hardware channels that shall be used for
		acquisition.
		@type channels: A list of Integers
		
		@param ranges: see L{NIDAQmxInputTask.setRanges}
		
		@param sampleRate: see L{NIDAQmxInputTask.setTiming}
		@param numberOfSamples: see L{NIDAQmxInputTask.setTiming}
		
		@param mode: Type of data Acquisition: 
					"RSE": Referenced single ended mode
					"NRSE": Nonreferenced single ended mode
					"Diff": Differential mode
					"PseudoDiff":Pseudodifferential mode
					if None or not specified: NI-DAQmx chooses 
					default configuration for selected channels
					--> See NI-DAQmx Reference Help for details
		@type mode: String or None
		
		"""
		NIDAQmxTask.__init__(self, name)
		
		defs = Definitions.NIDAQ
		
		
		if mode=="RSE":
			DAQMode=defs.DAQmx_Val_RSE
		elif mode=="NRSE":
			DAQMode=defs.DAQmx_Val_NRSE
		elif mode=="Diff":
			DAQMode=defs.DAQmx_Val_Diff
		elif mode=="PseudoDiff":
			DAQMode=defs.DAQmx_Val_PseudoDiff		
		else:
			DAQMode=defs.DAQmx_Val_Cfg_Default
		
		self.scaling = N.zeros(len(channels), float)
		
		self.data = N.zeros((int(numberOfSamples), int(len(channels))), dtype = N.float64)
		
		for i in range(len(channels)):
			chName = defs.deviceIdentifierString + repr(device) + \
				defs.inputIdentifierString + repr(channels[i])
			self.errCheck(self.dll. \
				DAQmxCreateAIVoltageChan( \
				self.handle, \
				C.create_string_buffer(chName), \
				C.create_string_buffer(repr(i)), \
				#C.c_int32(defs.DAQmx_Val_Cfg_Default), \
				C.c_int32(DAQMode), \
				C.c_double(ranges[i][0]), \
				C.c_double(ranges[i][1]), \
				defs.DAQmx_Val_Volts, \
				0))
			if N.dtype(float) == N.dtype(N.float32):
				self.scaling[i] = self.getScaling(chName)
		
		self.device = device
		self.channels = channels
		self.ranges = ranges
		
		self.setTiming(sampleRate, numberOfSamples, finite)
		
		self.unsetTrigger()
	
	def setTiming(self, sampleRate, numberOfSamples, finite):
		"""Set the timing of the data acquisition.
		
		This method basically just calls L{NIDAQmxTask.setTiming}.
		However, an additional call to DAQmxCfgInputBuffer is made to
		set the buffer size explicitely to numberOfSamples. This way, 
		automatic buffer size determination by NIDAQmx is switched off.
		
		@param sampleRate: see L{NIDAQmxTask.setTiming}
		
		@param numberOfSamples: The buffer size to use. If the task is
		finite, the buffer size naturally equals the number of samples
		to acquire. If the task is continuous, the user is responsible
		for choosing an appropriate buffer size. See also 
		L{NIDAQmxTask.setTiming}
		@type numberOfSamples: Integer
		
		@param finite: see L{NIDAQmxTask.setTiming}"""
		NIDAQmxTask.setTiming(self, sampleRate, numberOfSamples, \
			finite)
		
		# Set buffer to numberOfSamples explicitely, so that we can
		# be sure how big the buffer is (no auto-size). This is
		# necessary to calculate the percentage of buffer-fillig
		# correctly.
		self.errCheck(self.dll. \
			DAQmxCfgInputBuffer( \
			self.handle, \
			C.c_uint32(self.numberOfSamples)))
	
	def setTrigger(self, channel, level = 0.0, slope = 'rising'):
		"""Set the trigger by calling DAQmxCfgAnlgEdgeStartTrig.
		
		Setting the trigger will cause the acquisition to start only,
		when the trigger condition is fulfilled. The trigger condition
		is fulfilled when the voltage in the given channel reaches the
		trigger level in the given direction (slope). See also
		L{NIDAQmxInputTask.unsetTrigger}.
		
		@param channel:	The number of the channel to trigger on.
		@type channel:		Integer
		
		@param level:	The trigger level in Volts.
		@type level:	Float
		
		@param slope:	Defines on which slope to trigger; can be
		'rising' or 'falling'.
		@type slope:	String"""
		self.triggered = True
		
		self.triggerChannel = channel
		self.triggerLevel = level
		self.triggerSlope = slope
		
		defs = Definitions.NIDAQ
		
		channelNumber = list(self.channels).index(channel)
		
		if slope == 'rising':
			slope = defs.DAQmx_Val_RisingSlope
		else:
			slope = defs.DAQmx_Val_FallingSlope
		
		self.errCheck(self.dll. \
			DAQmxCfgAnlgEdgeStartTrig( \
			self.handle, \
			C.create_string_buffer(repr(channelNumber)), \
			slope,
			C.c_double(level)))
	
	def synchronizeWithOutput(self, device):
		"""Set trigger to synchronize with the given output device.
		
		See L{NIDAQmxTask.synchronize}"""
		NIDAQmxTask.synchronize(self, device, 'output')
	
	def setRanges(self, ranges):
		"""Set the acquisition ranges using DAQmxSetAIMax / Min.
		
		This method sets the gains of the input amplifiers of the data
		acquisition card. To obtain an optimal resolution, the
		acquisition range should be chosen as small as possible.
		However, the NIDAQ device provides only a small number of
		possible gain settings. The setting that is finally chosen can
		be retrieved with L{NIDAQmxInputTask.getRanges}.
		
		@param ranges: [[low0, high0], [low1, high1], ...]
		@type ranges: Nested list of Floats"""
		if not self.finite:
			self.stop()
		
		defs = Definitions.NIDAQ
		
		for i in range(len(self.channels)):
			chName = defs.deviceIdentifierString + repr(self.device) + \
			   defs.inputIdentifierString + repr(self.channels[i])
			self.errCheck(self.dll. \
				DAQmxSetAIMax(self.handle, \
				C.create_string_buffer(chName), \
				C.c_double(ranges[i][1])))
			self.errCheck(self.dll. \
				DAQmxSetAIMin(self.handle, \
				C.create_string_buffer(chName), \
				C.c_double(ranges[i][0])))
			self.scaling[i] = self.getScaling(chName)
		self.ranges = ranges
		
		if not self.finite:
			self.start()

	def getScaledData(self, numberOfSamples, timeout):
		"""Retrieve acquired data.
		
		This method will try to get acquired data from the acquisition
		device. It will request acquired samples and wait for them until
		the timeout is over. If the timeout is over, an exception is
		raised.
		
		@param numberOfSamples:	The number of samples the command tries
		to retrieve.
		@type numberOfSamples:	Integer
		
		@param timeout:	The maximum time to wait for data in seconds.
		@type timeout:		Float
		
		@return:	The dimensions of the return array are
		(n, numberOfSamples) where n is the number of channels. The
		returned data is scaled so that every value corresponds is a
		real voltage value. (see L{NIDAQmxInputTask.getUnscaledData})
		@rtype: numpy array, dtype = N.float64"""
		
#		data = N.zeros((numberOfSamples, len(self.channels)), \
#			dtype = N.float64)
		
		sampsPerChanRead = C.c_int32(0)
		
		self.errCheck(self.dll. \
			DAQmxReadAnalogF64( \
			self.handle,
			C.c_int32(numberOfSamples),
			C.c_double(timeout),
			C.c_bool(Definitions.NIDAQ.DAQmx_Val_GroupByScanNumber),
			self.data.__array_interface__['data'][0],
#			C.c_uint32(data.size),
			C.c_uint32(numberOfSamples*len(self.channels)),
			C.byref(sampsPerChanRead),
			0))
#		print(data.__array_interface__['data'][0])
#		print(self.data.__array_interface__['data'][0])
#		print('data size' + str(data.size))
#		print('self.data size' + str(self.data.size))
#		info('memory address of self.data input: '+str(self.data.__array_interface__['data'][0]))
		data = self.data[:numberOfSamples, :]
		return data.transpose()

#	def getScaledData(self, numberOfSamples, timeout): # old one
#		"""Retrieve acquired data.
#		
#		This method will try to get acquired data from the acquisition
#		device. It will request acquired samples and wait for them until
#		the timeout is over. If the timeout is over, an exception is
#		raised.
#		
#		@param numberOfSamples:	The number of samples the command tries
#		to retrieve.
#		@type numberOfSamples:	Integer
#		
#		@param timeout:	The maximum time to wait for data in seconds.
#		@type timeout:		Float
#		
#		@return:	The dimensions of the return array are
#		(n, numberOfSamples) where n is the number of channels. The
#		returned data is scaled so that every value corresponds is a
#		real voltage value. (see L{NIDAQmxInputTask.getUnscaledData})
#		@rtype: numpy array, dtype = N.float64"""
#		
#		data = N.zeros((numberOfSamples, len(self.channels)), \
#			dtype = N.float64)
#		
#		sampsPerChanRead = C.c_int32(0)
#		
#		self.errCheck(self.dll. \
#			DAQmxReadAnalogF64( \
#			self.handle,
#			C.c_int32(numberOfSamples),
#			C.c_double(timeout),
#			C.c_bool(Definitions.NIDAQ.DAQmx_Val_GroupByScanNumber),
#			data.__array_interface__['data'][0],
#			C.c_uint32(data.size),
#			C.byref(sampsPerChanRead),
#			0))
#
#		return data.transpose()

	def getRawData(self, numberOfSamples, timeout):
		"""Retrieve acquired data.
		
		See L{NIDAQmxInputTask.getScaledData}. Use this method to save
		memory space (uint16 / float64) and time effort for scaling.
		
		Warning: This method assumes that the raw data of the device is
		UINT16. This is true for the Devices that were tested so far.
		However, the NIDAQmx documentation says that this may vary from
		device to device.
		
		@param numberOfSamples:	see L{NIDAQmxInputTask.getScaledData}
		@param timeout:	see L{NIDAQmxInputTask.getScaledData}
		
		@return: The dimensions of the return array are
		(n, numberOfSamples) where n is the number of channels. The
		returned data is unscaled. This means that 0 corresponds to the
		lower end of the input range and 2**16 - 1 corresponds to the
		upper end of the input range. To get the current input range,
		L{NIDAQmxInputTask.getRanges} can be used.
		@rtype:	numpy array, dtype = N.uint16"""
		data = N.zeros((numberOfSamples, len(self.channels)), \
			dtype = N.int16)
		
		sampsRead = C.c_int32(0)
		numBytesPerSamp = C.c_int32(0)
		
		self.errCheck(self.dll. \
			DAQmxReadRaw( \
			self.handle, \
			C.c_int32(numberOfSamples), \
			C.c_double(timeout),
			data.__array_interface__['data'][0], \
			C.c_uint32(data.nbytes), \
			C.byref(sampsRead), \
			C.byref(numBytesPerSamp), \
			0))
		
		return data.transpose()
	
	def getNumberOfAvailableSamples(self):
		"""Returns the number of samples that can be retrieved.
		
		This method can be used to get the number of
		samples that are available at the current time. It can be used
		for checking the data processing performance in continuous
		acquisition mode.
		
		@return:	The number of samples that can be retrieved with 
		L{NIDAQmxInputTask.getScaledData} or
		L{NIDAQmxInputTask.getUnscaledData} at the current time.
		@rtype:	Integer"""
		
		numberOfAvailableSamples = C.c_uint32(0)
		
		self.errCheck(self.dll. \
			DAQmxGetReadAvailSampPerChan( \
			self.handle,
			C.byref(numberOfAvailableSamples)))
		
		return int(numberOfAvailableSamples.value)
	
	def getRanges(self):
		"""Get the current acquisition ranges.
		
		When the input acuqisition ranges are set with 
		L{NIDAQmxInputTask.setRanges}, the actually active ranges can
		be different because only a small number of possible gains
		exist. Use this function to get the current active ranges.
		
		@return:	Each element of the list corresponds to one channel.
		The first element of each element is the upper and the second
		element the lower acquisition range in volts.
		@rtype: Nested list of floats"""
		ranges = []
		
		defs = Definitions.NIDAQ
		
		for i in range(len(self.channels)):
			chName = defs.deviceIdentifierString + repr(self.device) + \
			   defs.inputIdentifierString + repr(self.channels[i])
			
			high = C.c_double(0)
			low = C.c_double(0)
			
			self.errCheck(self.dll. \
				DAQmxGetAIRngHigh( \
				self.handle, \
				C.create_string_buffer(chName), \
				C.byref(high)))
			
			self.errCheck(self.dll. \
				DAQmxGetAIRngLow( \
				self.handle, \
				C.create_string_buffer(chName), \
				C.byref(low)))
			
			ranges.append((float(high.value), float(low.value)))
		
		return ranges

	def getScaling(self, channelName):
		"""Get the scaling for raw data.
		
		This method calls DAQmxGetAIDevScalingCoeff to retrieve the
		factor between raw data and volts. Only the first order
		coefficient is returned.
		
		@param channelName: The NIDAQ-name of the channel to get the
		scaling for.
		@type channelName: String
		
		@return: The scaling in Volt.
		@rtype: float"""
		temp = N.zeros(10, dtype = float)
		
		# There is a bug in the 64 bit version of DAQmxGetAIDevScalingCoeff.
		# So far, getScaling() is only really used if unscaled data is acquired.
		# But, on a 64bit machine it should be possible to acquire scaled data in all
		# circumstances, so unscaled and therefore getScaling() should not be necessary
		# anymore.
		# If you need to acquire unscaled data on a 64 bit machine use the code for the
		# 32 bit case and try to solve the error... I'm sorry for this, but it already
		# wasted houres of my time :-(
		
		if N.dtype(float) == N.dtype(N.float32):	# 32 bit windows
			temp = N.zeros(10, dtype = float)
			self.errCheck(self.dll.DAQmxGetAIDevScalingCoeff( \
				self.handle, \
				C.create_string_buffer(channelName), \
				temp.__array_interface__['data'][0], \
				C.c_uint32(10)))
			assert (0 == temp[N.arange(len(temp)) != 1]).all()
		elif N.dtype(float) == N.dtype(N.float64):	# 64 bit windows
			temp[1] = 1.
		return temp[1]

class NIDAQmxOutputTask_old(NIDAQmxTask):
	"""Data generation.
	
	This class can be used for generating analogue output with a
	NIDAQ device. It is best suited for generation of waveforms. To
	output single values use a L{NIDAQmxImmediateSingleOutputTask}."""
	
	def __init__(self, name, device, channels, ranges, \
		sampleRate, numberOfSamples, finite, scopeWindow = None, clock=None):
		"""
		@param dll:	see L{NIDAQmxTask.__init__}
		@param name:	see L{NIDAQmxTask.__init__}
		
		@param device: The number of the device to use.
		@type device: Integer
		
		@param channels:	The hardware channels to use.
		@type channels:	A list of Integers
		
		@param ranges: [[low0, high0], [low1, high1], ...]
		@type ranges: Nested NUMPY(!)-list of Floats.
		
		@param sampleRate: see L{NIDAQmxOutputTask.setTiming}
		
		@param numberOfSamples: This will determine the length of the
		output buffer in samples. Changing the length of the output
		buffer after construction is not supported by this class.
		@type numberOfSamples: Integer
		
		@param finite: see L{NIDAQmxOutputTask.setTiming}
		
		@param scopeWindow:	The scope window is used to display the
		current output data. It must have the correct number of
		channels.
		@type scopeWindow:	A M.VTK1dWindow"""
		NIDAQmxTask.__init__(self, name)
		
		defs = Definitions.NIDAQ
		
		self.scopeWindow = scopeWindow
		self.device = device
		self.channels = channels
		self.clock=clock
		
		for i in range(len(channels)):
			chName = defs.deviceIdentifierString + repr(device) + \
			   defs.outputIdentifierString + repr(channels[i])
			self.errCheck(self.dll. \
				DAQmxCreateAOVoltageChan( \
				self.handle, \
				C.create_string_buffer(chName), \
				0, \
				C.c_double(ranges[i][0]), \
				C.c_double(ranges[i][1]),
				defs.DAQmx_Val_Volts,
				0))
			
			# Seems to be unused on 2011-03-23
#			if self.scopeWindow:
#				self.scopeWindow.setYRange(i, \
#					[-constants['outputRange'], constants['outputRange']])
		
#		numberOfSamples = int(numberOfSamples)
		numberOfSamples = N.array([numberOfSamples], dtype=N.int32)[0]
		self.setTiming(sampleRate, numberOfSamples, finite, self.clock)
		
		self.setTaskStartEventThreshold()
		
		# To set the buffersize, we need to write data of length
		# bufferSize.
		data = ranges.mean(1).astype(N.float64)
		data = data.repeat(numberOfSamples, 0).T.copy()
				
		written = C.c_int64(0)
		self.errCheck(self.dll.DAQmxWriteAnalogF64( \
			self.handle, \
			numberOfSamples, \
			# autostart:
			True, \
			C.c_double(10.0), \
			defs.DAQmx_Val_GroupByChannel, \
			data.__array_interface__['data'][0],
			C.byref(written),
			0))
	
	def __del__(self):
		"""
		Calls L{NIDAQmxTask.stop}, L{NIDAQmxTask.taskControl} with the
		argument 'Unreserve', and L{NIDAQmxTask.__del__}."""
		self.stop()
		self.taskControl(Definitions.NIDAQ.DAQmx_Val_Task_Unreserve)
		NIDAQmxTask.__del__(self)
	
	def setTiming(self, sampleRate, numberOfSamples, finite, clock=None):
		"""Set the timing of the task and update scope window.
		
		This method will call L{NIDAQmxTask.setTiming} with the given
		parameters and update the x axis of the associated scope window
		if there is one.
		
		@param sampleRate:	see L{NIDAQmxTask.setTiming}
		@param numberOfSamples:	see L{NIDAQmxTask.setTiming}
		@param finite:	see L{NIDAQmxTask.setTiming}"""
		
		NIDAQmxTask.setTiming(self, sampleRate, numberOfSamples, finite, clock)
		
		if self.scopeWindow:
			dt = 1.0 / sampleRate
			tMax = numberOfSamples * dt
			xValues = N.arange(0, tMax, dt)
			
			self.scopeWindow.setXValues(xValues)
			self.scopeWindow.setXRange([0, tMax])
			self.scopeWindow.render()
	
	def setRanges(self, ranges):
		"""Set the ranges using DAQmxSetAOMax / Min.
		
		To obtain an optimal resolution, the
		output range should be chosen as small as possible.
		However, the NIDAQ device provides only a small number of
		possible gain settings. The setting that is finally chosen can
		be retrieved with L{NIDAQmxInputTask.getRanges}.
		
		@param ranges: [[low0, high0], [low1, high1], ...]
		@type ranges: Nested list of Floats"""
		if not self.finite:
			self.stop()
		
		defs = Definitions.NIDAQ
		
		for i in range(len(self.channels)):
			chName = defs.deviceIdentifierString + repr(self.device) + \
			   defs.outputIdentifierString + repr(self.channels[i])
			self.errCheck(self.dll. \
				DAQmxSetAOMax(self.handle, \
				C.create_string_buffer(chName), \
				C.c_double(ranges[i][1])))
			self.errCheck(self.dll. \
				DAQmxSetAOMin(self.handle, \
				C.create_string_buffer(chName), \
				C.c_double(ranges[i][0])))
		self.ranges = ranges
		
		if not self.finite:
			self.start()
	
	def setData(self, data,autostart=True):
		"""Writes data to output buffer.
		
		This method will call L{setTiming} with the given number of
		samples and then use DAQmxWriteAnalogF64 to give the data to
		the NIDAQ Hardware. The ScopeWindow will be used to display
		the data.
		
		@param data:	The voltage values to be output. The length of
		the first dimension has to match the number of channels
		assigned to this output task.
		@type data:	A 2D numpy array"""
		
		assert data.shape[0] == len(self.channels)
		assert data.dtype == N.dtype(float)
		
		numberOfSamples = data.shape[1]
		if (numberOfSamples < 500) and (not self.finite):
			repeats = N.ceil(500.0 / numberOfSamples)
			data = data.repeat(repeats, 0)
			data = data.reshape(len(self.channels), -1)
		else:
			assert data.flags.contiguous
		
		self.data = data
		
		self.stop()
		
		self.setTiming(self.sampleRate, \
		    numberOfSamples = data.shape[1], finite = self.finite, clock=self.clock)
		
		written = C.c_int64(0)
		
		self.errCheck( \
		    self.dll.DAQmxWriteAnalogF64( \
		    self.handle, \
		    self.data.shape[1], \
		    False, \
		    # timeout:
		    C.c_double(10.0), \
		    Definitions.NIDAQ.DAQmx_Val_GroupByChannel, \
		    self.data.__array_interface__['data'][0],
		    C.byref(written),
		    None ))
		
		if autostart==True:
			self.start()
		
		if self.scopeWindow:
			self.scopeWindow.setYValues(self.data.astype(N.float32))
			self.scopeWindow.render()
	
	def setTaskStartEventThreshold(self, minNumberOfSamples = 3):
		self.taskStartEventMinNumberOfSamples = minNumberOfSamples
	
	def start(self):
		"""Starts the task by calling DAQmxStartTask."""
		NIDAQmxTask.start(self)
		if self.data.shape[1] >= self.taskStartEventMinNumberOfSamples:
			self.taskStartEvent.set()
			self.taskStartEvent.clear()
	
	def synchronizeWithInput(self, device):
		"""Set trigger to synchronize with the given input device.
		
		See L{NIDAQmxTask.synchronize}"""
		NIDAQmxTask.synchronize(self, device, 'input')
	
	def triggerToDigitalInput(self, device, pfiLine):
		"""Set trigger to synchronize with a rising edge of the given digital pfiLine.
		
		@param device: The number of the device to use.
		@type device: integer
		@param pfiLine: The number of the PFI Line to use.
		@type pfiLine: integer
		
		This method will call DAQmxCfgDigEdgeStartTrig to set the PFI Line as the start
		trigger for the output task. (Positive edge trigger.) 
		"""
		
		self.stop()
		
		defs = Definitions.NIDAQ
		
		sourceName = defs.deviceIdentifierString + repr(device) + defs.pfiIdentifierString + repr(pfiLine)
		
		self.test=sourceName
				
		self.errCheck(self.dll.DAQmxCfgDigEdgeStartTrig( \
			self.handle, \
			C.create_string_buffer(sourceName), \
			defs.DAQmx_Val_RisingSlope))
	
	def getNumberOfSamplesWritten(self):
		"""Get the number of samples that were already written.
		
		Use this during continuous output to know, at which position
		the output has arrived.
		
		@return: The number of samples that were already written.
		@rtype: Integer"""
		
		data = C.c_uint64(0)
		self.errCheck(self.dll.DAQmxGetWriteTotalSampPerChanGenerated( \
			self.handle, C.byref(data)))
		return data.value
	
	def getCurrentData(self):
		"""Get the current voltage data that is active.
		
		This method uses self.getNumberOfSamplesWritten and checks in
		self.data to get the current data. If no data was written yet,
		an exception is raised.
		
		@return: The current data in volts
		@rtype: Numpy array"""
		
		position = self.getNumberOfSamplesWritten()
		if position == 0:
			raise IndexError, "No data written yet"
		return self.data[:, (position - 1) % self.data.shape[1]]
	
	def getRanges(self):
		"""Get the current output ranges.
		
		When the output ranges are set with 
		L{NIDAQmxInputTask.setRanges}, the actually active ranges can
		be different because only a small number of possible gains
		exist. Use this function to get the current active ranges.
		
		@return:	Each element of the list corresponds to one channel.
		The first element of each element is the upper and the second
		element the lower acquisition range in volts.
		@rtype: Nested list of floats"""
		ranges = []
		
		defs = Definitions.NIDAQ
		
		for i in range(len(self.channels)):
			chName = defs.deviceIdentifierString + repr(self.device) + \
			   defs.outputIdentifierString + repr(self.channels[i])
			
			high = C.c_double(0)
			low = C.c_double(0)
			
			self.errCheck(self.dll. \
				DAQmxGetAOMax( \
				self.handle, \
				C.create_string_buffer(chName), \
				C.byref(high)))
			
			self.errCheck(self.dll. \
				DAQmxGetAOMin( \
				self.handle, \
				C.create_string_buffer(chName), \
				C.byref(low)))
			
			ranges.append((float(high.value), float(low.value)))
		
		return ranges
	
	def generateFunction(self, function, amplitude, \
		frequency, phase):
		"""Generates a periodic function.
		
		@param function: periodic NumPy function, e.g. NumPy.sin"""
		t = N.arange(self.numberOfSamples) / self.sampleRate
		out = amplitude * function(2 * N.pi * t / frequency - phase)
		self.setData(N.repeat(out[N.newaxis], len(self.channels), 0))
	
	def _setTaskDoneEvent(self):
		if self.data.shape[1] >= self.taskDoneMinNumberOfSamples:
			self.taskDoneEvent.set()
			#self.taskDoneEvent.clear()
	
	def registerTaskDoneEvent(self, enable, minNumberOfSamples = 3):
		if enable:
			self.taskDoneMinNumberOfSamples = minNumberOfSamples
			self.registerTaskDoneFunc(self._setTaskDoneEvent)
		else:
			self.waitTaskDone()
			self.registerTaskDoneFunc(None)
			
class NIDAQmxOutputTask(NIDAQmxTask):
	"""Data generation.
	This modification was performed to avoid polling errors due to large memory addresses
	I kept the memory address same for everytime a data was set
	This class can be used for generating analogue output with a
	NIDAQ device. It is best suited for generation of waveforms. To
	output single values use a L{NIDAQmxImmediateSingleOutputTask}."""
	
	def __init__(self, name, device, channels, ranges, \
		sampleRate, numberOfSamples, data_size, finite, scopeWindow = None, clock=None):
		"""
		@param dll:	see L{NIDAQmxTask.__init__}
		@param name:	see L{NIDAQmxTask.__init__}
		
		@param device: The number of the device to use.
		@type device: Integer
		
		@param channels:	The hardware channels to use.
		@type channels:	A list of Integers
		
		@param ranges: [[low0, high0], [low1, high1], ...]
		@type ranges: Nested NUMPY(!)-list of Floats.
		
		@param sampleRate: see L{NIDAQmxOutputTask.setTiming}
		
		@param numberOfSamples: This will determine the length of the
		output buffer in samples. Changing the length of the output
		buffer after construction is not supported by this class.
		@type numberOfSamples: Integer
		
		@param finite: see L{NIDAQmxOutputTask.setTiming}
		
		@param scopeWindow:	The scope window is used to display the
		current output data. It must have the correct number of
		channels.
		@type scopeWindow:	A M.VTK1dWindow"""
		NIDAQmxTask.__init__(self, name)
		
		defs = Definitions.NIDAQ
		
		self.scopeWindow = scopeWindow
		self.device = device
		self.channels = channels
		self.clock=clock
		
		for i in range(len(channels)):
			chName = defs.deviceIdentifierString + repr(device) + \
			   defs.outputIdentifierString + repr(channels[i])
			self.errCheck(self.dll. \
				DAQmxCreateAOVoltageChan( \
				self.handle, \
				C.create_string_buffer(chName), \
				0, \
				C.c_double(ranges[i][0]), \
				C.c_double(ranges[i][1]),
				defs.DAQmx_Val_Volts,
				0))
			
			# Seems to be unused on 2011-03-23
#			if self.scopeWindow:
#				self.scopeWindow.setYRange(i, \
#					[-constants['outputRange'], constants['outputRange']])
		
#		numberOfSamples = int(numberOfSamples)
		numberOfSamples = N.array([numberOfSamples], dtype=N.int32)[0]
		self.setTiming(sampleRate, numberOfSamples, finite, self.clock)
		
		self.setTaskStartEventThreshold()
		
		# To set the buffersize, we need to write data of length
		# bufferSize.
#		data = ranges.mean(1).astype(N.float64)
#		data = data.repeat(numberOfSamples, 0).T.copy()
		
#		self.data = N.zeros((len(channels),int(data_size)), dtype=N.float64)
#		info('initial memory address of self.data: '+str(self.data.__array_interface__['data'][0]))
#		
#		while not int(self.data.__array_interface__['data'][0])<1e9:
#			self.data = N.zeros((len(channels),int(data_size)), dtype=N.float64)
#			info('new memory address of self.data: '+str(self.data.__array_interface__['data'][0]))
			
		written = C.c_int64(0)
		
#		self.errCheck(self.dll.DAQmxWriteAnalogF64( \
#			self.handle, \
#			numberOfSamples, \
#			# autostart:
#			True, \
#			C.c_double(10.0), \
#			defs.DAQmx_Val_GroupByChannel, \
#			data.__array_interface__['data'][0],
#			C.byref(written),
#			0))
	
	def __del__(self):
		"""
		Calls L{NIDAQmxTask.stop}, L{NIDAQmxTask.taskControl} with the
		argument 'Unreserve', and L{NIDAQmxTask.__del__}."""
		self.stop()
		self.taskControl(Definitions.NIDAQ.DAQmx_Val_Task_Unreserve)
		NIDAQmxTask.__del__(self)
	
	def setTiming(self, sampleRate, numberOfSamples, finite, clock=None):
		"""Set the timing of the task and update scope window.
		
		This method will call L{NIDAQmxTask.setTiming} with the given
		parameters and update the x axis of the associated scope window
		if there is one.
		
		@param sampleRate:	see L{NIDAQmxTask.setTiming}
		@param numberOfSamples:	see L{NIDAQmxTask.setTiming}
		@param finite:	see L{NIDAQmxTask.setTiming}"""
		
		NIDAQmxTask.setTiming(self, sampleRate, numberOfSamples, finite, clock)
		
		if self.scopeWindow:
			dt = 1.0 / sampleRate
			tMax = numberOfSamples * dt
			xValues = N.arange(0, tMax, dt)
			
			self.scopeWindow.setXValues(xValues)
			self.scopeWindow.setXRange([0, tMax])
			self.scopeWindow.render()
	
	def setRanges(self, ranges):
		"""Set the ranges using DAQmxSetAOMax / Min.
		
		To obtain an optimal resolution, the
		output range should be chosen as small as possible.
		However, the NIDAQ device provides only a small number of
		possible gain settings. The setting that is finally chosen can
		be retrieved with L{NIDAQmxInputTask.getRanges}.
		
		@param ranges: [[low0, high0], [low1, high1], ...]
		@type ranges: Nested list of Floats"""
		if not self.finite:
			self.stop()
		
		defs = Definitions.NIDAQ
		
		for i in range(len(self.channels)):
			chName = defs.deviceIdentifierString + repr(self.device) + \
			   defs.outputIdentifierString + repr(self.channels[i])
			self.errCheck(self.dll. \
				DAQmxSetAOMax(self.handle, \
				C.create_string_buffer(chName), \
				C.c_double(ranges[i][1])))
			self.errCheck(self.dll. \
				DAQmxSetAOMin(self.handle, \
				C.create_string_buffer(chName), \
				C.c_double(ranges[i][0])))
		self.ranges = ranges
		
		if not self.finite:
			self.start()
	
	def setData(self, data,autostart=True):
		"""Writes data to output buffer.
		
		This method will call L{setTiming} with the given number of
		samples and then use DAQmxWriteAnalogF64 to give the data to
		the NIDAQ Hardware. The ScopeWindow will be used to display
		the data.
		
		@param data:	The voltage values to be output. The length of
		the first dimension has to match the number of channels
		assigned to this output task.
		@type data:	A 2D numpy array"""
		
		assert data.shape[0] == len(self.channels)
		assert data.dtype == N.dtype(float)
		
		numberOfSamples = data.shape[1]
		if (numberOfSamples < 500) and (not self.finite):
			repeats = N.ceil(500.0 / numberOfSamples)
			data = data.repeat(repeats, 0)
			data = data.reshape(len(self.channels), -1)
		else:
			assert data.flags.contiguous
		
		self.data = data
#		data_copy = data # maybe self.data without colon can also be used
		info('memory address of data: '+str(self.data.__array_interface__['data'][0]))
		self.stop()
		
		self.setTiming(self.sampleRate, \
		    numberOfSamples = data.shape[1], finite = self.finite, clock=self.clock)
		
		written = C.c_int64(0)
		

		self.errCheck( \
		    self.dll.DAQmxWriteAnalogF64( \
		    self.handle, \
		    self.data.shape[1], \
		    False, \
		    # timeout:
		    C.c_double(10.0), \
		    Definitions.NIDAQ.DAQmx_Val_GroupByChannel, \
		    self.data.__array_interface__['data'][0],
		    C.byref(written),
		    None ))
		
		if autostart==True:
			self.start()
		
		if self.scopeWindow:
			self.scopeWindow.setYValues(self.data.astype(N.float32))
			self.scopeWindow.render()
	
	def setTaskStartEventThreshold(self, minNumberOfSamples = 3):
		self.taskStartEventMinNumberOfSamples = minNumberOfSamples
	
	def start(self):
		"""Starts the task by calling DAQmxStartTask."""
		NIDAQmxTask.start(self)
		if self.data.shape[1] >= self.taskStartEventMinNumberOfSamples:
			self.taskStartEvent.set()
			self.taskStartEvent.clear()
	
	def synchronizeWithInput(self, device):
		"""Set trigger to synchronize with the given input device.
		
		See L{NIDAQmxTask.synchronize}"""
		NIDAQmxTask.synchronize(self, device, 'input')
	
	def triggerToDigitalInput(self, device, pfiLine):
		"""Set trigger to synchronize with a rising edge of the given digital pfiLine.
		
		@param device: The number of the device to use.
		@type device: integer
		@param pfiLine: The number of the PFI Line to use.
		@type pfiLine: integer
		
		This method will call DAQmxCfgDigEdgeStartTrig to set the PFI Line as the start
		trigger for the output task. (Positive edge trigger.) 
		"""
		
		self.stop()
		
		defs = Definitions.NIDAQ
		
		sourceName = defs.deviceIdentifierString + repr(device) + defs.pfiIdentifierString + repr(pfiLine)
		
		self.test=sourceName
				
		self.errCheck(self.dll.DAQmxCfgDigEdgeStartTrig( \
			self.handle, \
			C.create_string_buffer(sourceName), \
			defs.DAQmx_Val_RisingSlope))
	
	def getNumberOfSamplesWritten(self):
		"""Get the number of samples that were already written.
		
		Use this during continuous output to know, at which position
		the output has arrived.
		
		@return: The number of samples that were already written.
		@rtype: Integer"""
		
		data = C.c_uint64(0)
		self.errCheck(self.dll.DAQmxGetWriteTotalSampPerChanGenerated( \
			self.handle, C.byref(data)))
		return data.value
	
	def getCurrentData(self):
		"""Get the current voltage data that is active.
		
		This method uses self.getNumberOfSamplesWritten and checks in
		self.data to get the current data. If no data was written yet,
		an exception is raised.
		
		@return: The current data in volts
		@rtype: Numpy array"""
		
		position = self.getNumberOfSamplesWritten()
		if position == 0:
			raise IndexError, "No data written yet"
		return self.data[:, (position - 1) % self.data.shape[1]]
	
	def getRanges(self):
		"""Get the current output ranges.
		
		When the output ranges are set with 
		L{NIDAQmxInputTask.setRanges}, the actually active ranges can
		be different because only a small number of possible gains
		exist. Use this function to get the current active ranges.
		
		@return:	Each element of the list corresponds to one channel.
		The first element of each element is the upper and the second
		element the lower acquisition range in volts.
		@rtype: Nested list of floats"""
		ranges = []
		
		defs = Definitions.NIDAQ
		
		for i in range(len(self.channels)):
			chName = defs.deviceIdentifierString + repr(self.device) + \
			   defs.outputIdentifierString + repr(self.channels[i])
			
			high = C.c_double(0)
			low = C.c_double(0)
			
			self.errCheck(self.dll. \
				DAQmxGetAOMax( \
				self.handle, \
				C.create_string_buffer(chName), \
				C.byref(high)))
			
			self.errCheck(self.dll. \
				DAQmxGetAOMin( \
				self.handle, \
				C.create_string_buffer(chName), \
				C.byref(low)))
			
			ranges.append((float(high.value), float(low.value)))
		
		return ranges
	
	def generateFunction(self, function, amplitude, \
		frequency, phase):
		"""Generates a periodic function.
		
		@param function: periodic NumPy function, e.g. NumPy.sin"""
		t = N.arange(self.numberOfSamples) / self.sampleRate
		out = amplitude * function(2 * N.pi * t / frequency - phase)
		self.setData(N.repeat(out[N.newaxis], len(self.channels), 0))
	
	def _setTaskDoneEvent(self):
		if self.data.shape[1] >= self.taskDoneMinNumberOfSamples:
			self.taskDoneEvent.set()
			#self.taskDoneEvent.clear()
	
	def registerTaskDoneEvent(self, enable, minNumberOfSamples = 3):
		if enable:
			self.taskDoneMinNumberOfSamples = minNumberOfSamples
			self.registerTaskDoneFunc(self._setTaskDoneEvent)
		else:
			self.waitTaskDone()
			self.registerTaskDoneFunc(None)

class NIDAQmxImmediateSingleOutputTask(NIDAQmxTask):
	"""Class for immediate analogue data output.
	
	This is very similar to NIDAQOutputTask but it does not configure
	timing. This is the recommended way to output a single value
	instead of a complete waveform.
	
	Maybe, NIDAQOutputTask could be made a subclass of this class to
	save code."""
	def __init__(self, name, device, channels, ranges):
		"""
		@param dll: see L{NIDAQmxTask.__init__}
		@param name: see L{NIDAQmxTask.__init__}
		@param device: see L{NIDAQmxOutputTask.__init__}
		@param channels: see L{NIDAQmxOutputTask.__init__}
		@param ranges: see L{NIDAQmxOutputTask.__init__}
		"""
		NIDAQmxTask.__init__(self, name)
		
		defs = Definitions.NIDAQ
		
		for i in range(len(channels)):
			chName = defs.deviceIdentifierString + repr(device) + \
			   defs.outputIdentifierString + repr(channels[i])
			self.errCheck(self.dll. \
				DAQmxCreateAOVoltageChan( \
				self.handle, \
				C.create_string_buffer(chName), \
				0, \
				C.c_double(ranges[i][0]), \
				C.c_double(ranges[i][1]),
				defs.DAQmx_Val_Volts,
				0))
		
		self.device = device
		self.channels = channels

	def __del__(self):
		"""
		See L{NIDAQmxOutputTask.__del__}."""
		self.stop()
		self.taskControl(Definitions.NIDAQ.DAQmx_Val_Task_Unreserve)
		NIDAQmxTask.__del__(self)
	
	def setData(self, data):
		"""Outputs the given data.
		
		@param data:	The voltage values to be generated. The length
		of the first dimension has to match the number of channels
		assigned to this task. The length of the second dimension is
		arbitrary. However, the recommended length is one,
		corresponding to a single voltage value for each channel.
		@type data:	A 2D numpy array"""
		
		assert data.shape[0] == len(self.channels)
		info(0)
		self.data = data.astype(N.float64).copy()
#		info('data_copy='+str(self.data))
		written = C.c_int32(0)
		self.errCheck(self.dll. \
			DAQmxWriteAnalogF64( \
			self.handle, \
			data.shape[1], \
			True, \
			C.c_double(0), \
			Definitions.NIDAQ.DAQmx_Val_GroupByChannel, \
			self.data.__array_interface__['data'][0],
			C.byref(written), \
			0))
	
	def getRanges(self):
		"""Get the current output ranges.
		
		When the output ranges are set with 
		L{NIDAQmxInputTask.setRanges}, the actually active ranges can
		be different because only a small number of possible gains
		exist. Use this function to get the current active ranges.
		
		@return:	Each element of the list corresponds to one channel.
		The first element of each element is the upper and the second
		element the lower acquisition range in volts.
		@rtype: Nested list of floats"""
		ranges = []
		
		defs = Definitions.NIDAQ
		
		for i in range(len(self.channels)):
			chName = defs.deviceIdentifierString + repr(self.device) + \
			   defs.outputIdentifierString + repr(self.channels[i])
			
			high = C.c_double(0)
			low = C.c_double(0)
			
			self.errCheck(self.dll. \
				DAQmxGetAOMax( \
				self.handle, \
				C.create_string_buffer(chName), \
				C.byref(high)))
			
			self.errCheck(self.dll. \
				DAQmxGetAOMin( \
				self.handle, \
				C.create_string_buffer(chName), \
				C.byref(low)))
			
			ranges.append((float(high.value), float(low.value)))
		
		return ranges

	
class NIDAQmxDigitalOutputTask(NIDAQmxTask):
	""" Data generation.
	
	This class can be used for generating digital output with a
	NIDAQ device. 
	A clock must be set (with setTiming), to obtain output."""
	
	def __init__(self, name, device, port, lines):
		NIDAQmxTask.__init__(self, name)
		
		defs = Definitions.NIDAQ
		#constants = M.Settings['dataIO']
		
		i=0
		for _ in lines:
			lineName = defs.deviceIdentifierString + repr(device) + \
				defs.portIdentifierString + repr(port) + \
				defs.lineIdentifierString + repr(lines[i])
			i+=1
			
#			print(str(lineName))
			
			self.errCheck(self.dll.DAQmxCreateDOChan( \
				self.handle, \
				C.create_string_buffer(lineName), \
				# auto name creation:
				0, \
				None ))
		
		self.lines = lines
		
#		self.finite = finite	
#		self.clock = 'OnBoard'
#		self.setTiming(sampleRate, numberOfSamples, finite)
		
		data = N.zeros((len(lines), 1), dtype = int)
#		print(data)
		self.setData(data)
	
	def __del__(self):
		"""
		Calls L{NIDAQmxTask.stop}, L{NIDAQmxTask.taskControl} with the
		argument 'Unreserve', and L{NIDAQmxTask.__del__}."""
		self.stop()
		self.taskControl(Definitions.NIDAQ.DAQmx_Val_Task_Unreserve)
		NIDAQmxTask.__del__(self)
	
	def setData(self, data, autostart=True):
		assert data.shape[0] == len(self.lines)
		#assert data.dtype == int
		self.stop()
		
#		self.setTiming(self.sampleRate, numberOfSamples = data.shape[1], \
#			finite = self.finite, clock = self.clock)		
		
		written = C.c_int32(0)
		self.errCheck(self.dll.DAQmxWriteDigitalLines( \
			self.handle, \
			data.shape[1], \
			autostart, \
			C.c_double(10.0), \
			0, \
			data.__array_interface__['data'][0], \
			C.byref(written), \
			None))
		
		self.data = data
#		print('inside setData, the data is: '+ str(self.data))
		self.started = True

	def setTiming(self, sampleRate, numberOfSamples, finite, clock=None):
		"""Set timing parameters of the task.
		
		This method will call DAQmxCfgSampClkTiming to set the
		given parameters. If the task is running, it will be stopped.
		
		@param sampleRate:	defines the number of samples acquired or
		generated per second
		@type sampleRate:		Float
		
		@param numberOfSamples: The behaviour of this parameter depends 
		on whether the task is finite or not and whether it is an
		acquisition or a generation task. See NIDAQmx documentation for
		details.
		@type numberOfSamples:	Integer
		
		@param clock: There are many ways to synchronize the output
		of the digital output task --> see NI-DAQmx C Reference Help
		The 3 more important ones are:
		'20MHzTimebase': works fine, but details not clear (to me)
		'ai/SampleClock': synchronisation with EXISTING 'analog in' task
		'ao/SampleClock': synchronisation with EXISTING 'analog out' task
		note that 'OnboardClock' which works fine for analogue output
		tasks did not work for digital output		 
		@type clock: char []
		
		@param finite: Defines if the task is finite or continuous.
		@type finite: Bool"""
		
		if self.started == True:
			warning('NIDAQmxDigitalOutputTask: Warning: Setting timing of a ' +\
				'started task!')
		self.stop()
		
		defs = Definitions.NIDAQ
		
		if finite:
			mode = defs.DAQmx_Val_FiniteSamps
		else:	# continuous
			mode = defs.DAQmx_Val_ContSamps
		
		self.sampleRate = sampleRate
		self.numberOfSamples = int(numberOfSamples)
		self.finite = finite
		self.clock = clock
		
		
		if self.clock==None:
			self.errCheck(self.dll. \
				DAQmxCfgSampClkTiming( \
					self.handle, \
					0, # clock source is 'OnBoardClock' \
					C.c_double(sampleRate), \
					defs.DAQmx_Val_Rising, \
					C.c_int32(mode), \
					C.c_uint64(self.numberOfSamples)))
		else:
			self.errCheck(self.dll. \
				DAQmxCfgSampClkTiming( \
					self.handle, \
					C.create_string_buffer(self.clock), # clock source is 'OnBoardClock' \
					C.c_double(sampleRate), \
					defs.DAQmx_Val_Rising, \
					C.c_int32(mode), \
					C.c_uint64(self.numberOfSamples)))
		
#		self.sampleRate = self.getSampleRate()
#
#		if self.sampleRate != sampleRate:
#			warning('NIDAQmxTask: Warning! ' + \
#				'Sample rate not supported: changed to' + \
#				str(self.sampleRate) + ' !')
	

	
class DigitalSwitchArray:
	"""Uses the digital output of a NIDAQ card to control up to 8 TTL on/off 
	switches."""
	def __init__(self, settings):
		self.settings = settings
		self.task = NIDAQmxDigitalOutputTask( \
			self.settings.deviceName, self.settings.device, \
			self.settings.port,self.settings.lines)
		#self.allOff()
	
	def switchOn(self, lines, on = True):
		"""Switches lines on if True and off if False.
		
		@param lines: list of line numbers
		@param on: True if lines shall be switched on"""
		newData = self.task.data.copy()
		if on:
			value = N.uint8(1)
		else:
			value = N.uint8(0)
			
		newData[lines] = value
#		print(newData)
		self.task.setData(newData)

	def allOff(self):
		self.switchOn([False for _ in self.task.lines])
	
	def allOn(self):
		self.switchOn([True for _ in self.task.lines])
	
class DummyDigitalSwitchArray:
	"""Uses the digital output of a NIDAQ card to control up to 8 TTL on/off 
	switches."""
	def __init__(self, settings):
		self.settings = settings
		self.task = DummyTask(settings.deviceName)
		#self.allOff()
	
	def switchOn(self, lines, on = True):
		"""Switches lines on if True and off if False.
		
		@param lines: list of line numbers
		@param on: True if lines shall be switched on"""
		pass

	def allOff(self):
		self.switchOn([False] for _ in self.task.lines)
		
		
class NIDAQmxDigitalInputTask(NIDAQmxTask):
	"""Class for digital data input.
	
	So far it's only programmed and used for registering a digital trigger 
	signal and executing a callback function."""
	
	def __init__(self, name, device, port, lines):
		"""Constructor """
		
		NIDAQmxTask.__init__(self, name)
		
		self.lines = lines
		self._callbackData = C.c_int(0)
		self.callbackFunction = None
		self.defs = Definitions.NIDAQ
		lineNameArr = ''
		for line in lines:
			lineName = self.defs.deviceIdentifierString + repr(device) + \
			            self.defs.portIdentifierString + repr(port) + \
			            self.defs.lineIdentifierString + repr(line)
			lineNameArr += lineName + ', '
			
			self.errCheck(self.dll.DAQmxCreateDIChan(self.handle, \
			 C.create_string_buffer(lineName), C.c_int(0), C.c_int(0)))
			
		self.lineNameArr = lineNameArr[0:len(lineNameArr)-2]
		
	def registerSignalEvent(self, edgeDetection, callbackFunction):
		"""Method for registering a TTL trigger signal and executing a callback
		function in response to it. 
		
		@param edgeDetection: Determines whether the callback function is 
						executed upon detection of a falling or rising edge or 
						both
						0: rising edge
						1: falling edge
						2: both
		@type edgeDetection: integer
		
		@param callbackFunction: A function that is executed upon detection of 
								a TTL trigger signal
		@type callbackFunction: A python function that must have three input 
				variables and returns a python variable (integer!?). Only the 
				third of these variables could be used to pass a parameter. 
				Don't actually use the others! 
				(See nidaq help 'DAQmxRegisterSignalEvent' for details)."""
		
		assert (0 <= edgeDetection < 3)
		
		# converts the python function in C-code
		# the python function must have three input parameters!
		callbackFuncCType = C.CFUNCTYPE(C.c_int, C.c_uint, C.c_int, C.c_voidp)
		self.callbackFunction = callbackFuncCType(callbackFunction)
		
		# activating the detection of changes in the input signal
		# this creates the event the 'registerSignalEvent'-function reacts on
		if edgeDetection == 0:
			risingEdge = self.lineNameArr
			fallingEdge = C.c_byte(0)
		elif edgeDetection == 1:
			risingEdge = C.c_byte(0)
			fallingEdge = self.lineNameArr
		else:
			risingEdge = self.lineNameArr
			fallingEdge = self.lineNameArr
		
		self.errCheck(self.dll.DAQmxCfgChangeDetectionTiming(self.handle, \
		 risingEdge, fallingEdge, C.c_int(self.defs.DAQmx_Val_ContSamps),\
		 C.c_uint64(0)))
		
		self.errCheck(self.dll.DAQmxRegisterSignalEvent(self.handle, \
		 C.c_int(self.defs.DAQmx_Val_ChangeDetectionEvent), C.c_uint(0), \
		 self.callbackFunction, C.byref(self._callbackData)))
		
	def getStatus(self):
		"""Returns the current status of the digital input pins of this task. 
		"""
		
		data = N.zeros(len(self.lines), dtype = N.uint8)
		
		self.errCheck(self.dll.DAQmxReadDigitalLines(self.handle, C.c_int(1), \
		 C.c_double(0), C.c_int(0), data.__array_interface__['data'][0], \
		 C.c_int(len(self.lines)), C.byref(C.c_int(0)), C.byref(C.c_int(0)), \
		 C.c_int(0)))
		return data

class NIDAQmxTriggerOutTask(NIDAQmxTask):
	""" Uses the trigger/counter channels
		
		this class intends to provide a easy trigger function for testing purposes
		
		You can define the low time and high Time, 
		a continuous or a finite but more complex trigger-pattern is also possible, 
		but not implemented	
		
		use triggerOut() for starting a trigger
	"""
	
	def __init__(self, name, device, counters, initialDelay, lowTime, \
		highTime, idleState):
		"""
		@param dll:	see L{NIDAQmxTask.__init__}
		@param name:	see L{NIDAQmxTask.__init__}
		
		@param device: The number of the device to use.
		@type device: Integer
		
		@param counters:	The Trigger/Counter to be used. (eg. 1 for p2.4)
		@type counters:	A list of Integers
		
		@param initialDelay: time till start
		@type initialDelay: Float
		
		@param lowTime: time for state 0 in seconds
		@type lowTime: Float
		
		@param highTime: time for state 1 in seconds
		@type highTime: Float
		
		
		@param idleState: start with which state (1 or 0)
		@type idleState: Integer
		
		"""
		NIDAQmxTask.__init__(self, name)
		self.defs = Definitions.NIDAQ
		self.counters = counters
		self.ctrNameArr = ""
		self.defs.ctrIdentifierString = "/ctr"
		self.defs.DAQmx_Val_Seconds = 10364
		self.defs.DAQmx_Val_High = 10192
		self.defs.DAQmx_Val_Low = 10214
		
		self.initialDelay = float(initialDelay)
		self.lowTime = float(lowTime)
		self.highTime = float(highTime)
		self.idleState = idleState #0 or 1
		self.highTimeArr = (C.c_double*2)()
		self.lowTimeArr = (C.c_double*2)()
		self.highTimeArr[0] = C.c_double(highTime)
		self.lowTimeArr[0] = C.c_double(lowTime)
		self.sampsWritten = C.c_int()
		if self.idleState:
			self.idleStateValue = self.defs.DAQmx_Val_High 
		else:
			self.idleStateValue = self.defs.DAQmx_Val_Low 
		
		for ctr in counters:
			ctrName = self.defs.deviceIdentifierString + repr(device) + \
			             self.defs.ctrIdentifierString + repr(ctr)\
			           
			self.ctrNameArr += ctrName + ', '
		
		self.ctrNameArr = self.ctrNameArr[0:len(self.ctrNameArr)-2]
			
		self.errCheck(self.dll.DAQmxCreateCOPulseChanTime(self.handle, \
			 C.create_string_buffer(self.ctrNameArr), C.c_int(0),\
			 self.defs.DAQmx_Val_Seconds, self.idleStateValue, \
			 C.c_double(self.initialDelay), C.c_double(self.lowTime),\
			 C.c_double(self.highTime)))
	
	def writeCtrTime(self):
		self.errCheck(self.dll.DAQmxWriteCtrTime (self.handle, 0, 1, C.c_double(0),0, self.highTimeArr, self.lowTimeArr, C.addressof(self.sampsWritten), 0))

	def triggerOut(self):
		self.start()
		self.waitTaskDone()
		self.stop()


class LED:
	def __init__(self, device, port, line, name='LED'):
		self.on = False
		self.intensity = 1.0
		try:
			self.task = NIDAQmxDigitalOutputTask(nidaqDLL(), \
				name, device, port, line)
		except:
			warning('LED: NIDAQ task could not be initialized!')
	
	def switchOn(self, on=True):
		pass
	
	
class NIDAQmxFrequenceGeneration(NIDAQmxTask):
	"""	
	This class represents a clock of arbitrary frequency and dutycycle at the output of counter1 on device1"""
	
	def __init__(self, name, freq, dutyCycle, number):
		"""
		@param dll:	see L{NIDAQmxTask.__init__}
		@param name:	see L{NIDAQmxTask.__init__}
		
		@param freq: frequency to be generated [Hz]
		@type device: float
		
		@param freq: ratio of high and low time
		@type device: float
		"""
		NIDAQmxTask.__init__(self, name)
		
		defs = Definitions.NIDAQ
		
		self.number=number
		
		self.errCheck(self.dll.DAQmxCreateCOPulseChanFreq( \
			self.handle, \
			C.create_string_buffer('Dev1/ctr1'), \
			C.create_string_buffer('clk'), \
			defs.DAQmx_Val_Hz, \
			defs.DAQmx_Val_Low, \
			C.c_double(0),\
			C.c_double(freq),\
			C.c_double(dutyCycle),))

		self.errCheck(self.dll.DAQmxCfgImplicitTiming(
			self.handle, \
			defs.DAQmx_Val_FiniteSamps, \
			C.c_uint64(number)))
		
		#self.errCheck(self.dll.DAQmxCfgImplicitTiming(
		#	self.handle, \
		#	defs.DAQmx_Val_ContSamps, \
		#	C.c_uint64(number)))
		
	def triggerToDigitalInput(self, device, pfiLine):
		"""Set trigger to synchronize with a rising edge of the given digital pfiLine.
		
		@param device: The number of the device to use.
		@type device: integer
		@param pfiLine: The number of the PFI Line to use.
		@type pfiLine: integer
		
		This method will call DAQmxCfgDigEdgeStartTrig to set the PFI Line as the start
		trigger for the output task. (Positive edge trigger.) 
		"""
		
		self.stop()
		
		defs = Definitions.NIDAQ
		
		sourceName = defs.deviceIdentifierString + repr(device) + defs.pfiIdentifierString + repr(pfiLine)
		
		self.test=sourceName
				
		self.errCheck(self.dll.DAQmxCfgDigEdgeStartTrig( \
			self.handle, \
			C.create_string_buffer(sourceName), \
			defs.DAQmx_Val_RisingSlope))
		
		self.errCheck(self.dll.DAQmxSetStartTrigRetriggerable( \
			self.handle, \
            True))

class NIDAQmxSyncronizedTrigger(NIDAQmxTask):
	"""Defines a continuous synchronized trigger. The output is programmed to ctr0
	on the same device as the reference task. 
	(see Trigger/Counter section on the BNC-2110 connector box). 
	The trigger signal is periodically repeated when the assigned NIDAQ task 
	is started or restarted.
	"""
	def __init__(self, name, device, initialDelay, lowTime, \
		highTime, idleState, repTime):
		"""
		@param dll:	see L{NIDAQmxTask.__init__}
		@param name:	see L{NIDAQmxTask.__init__}
		
		@param device: The number of the device to use.
		@type device: Integer
		
		@param counters:	List of Triggers/Counters to be used. (eg. [0] for ctr0, 
		also marked on the BNC2110 connector boxes)
		@type counters:	A list of Integers
		
		@param initialDelay: time till start
		@type initialDelay: Float
		
		@param lowTime: time for state 0 in seconds
		@type lowTime: Float
		
		@param highTime: time for state 1 in seconds
		@type highTime: Float
		
		
		@param idleState: default state of the trigger (high or low)
		@type idleState: Integer
		
		@param repTime: for how long the trigger signal is repeated
		@type repTime: Float
		
		"""
		NIDAQmxTask.__init__(self, name)
		self.defs = Definitions.NIDAQ
		self.defs.ctrIdentifierString = "/ctr0"
		self.defs.DAQmx_Val_Seconds = 10364
		self.defs.DAQmx_Val_High = 10192
		self.defs.DAQmx_Val_Low = 10214
		
		self.initialDelay = float(initialDelay)
		self.lowTime = float(lowTime)
		self.highTime = float(highTime)
		self.idleState = idleState #0 or 1
		self.repTime = float(repTime)
		self.repetitions = repTime/int(lowTime+highTime)
		self.highTimeArr = (C.c_double*2)()
		self.lowTimeArr = (C.c_double*2)()
		self.highTimeArr[0] = C.c_double(highTime)
		self.lowTimeArr[0] = C.c_double(lowTime)
		self.sampsWritten = C.c_int()
		if self.idleState:
			self.idleStateValue = self.defs.DAQmx_Val_High 
		else:
			self.idleStateValue = self.defs.DAQmx_Val_Low 
		
		self.ctrName = self.defs.deviceIdentifierString + \
							repr(device) + self.defs.ctrIdentifierString
		self.errCheck(self.dll.DAQmxCreateCOPulseChanTime(self.handle, \
			 C.create_string_buffer(self.ctrName), C.c_int(0),\
			 self.defs.DAQmx_Val_Seconds, self.idleStateValue, \
			 C.c_double(self.initialDelay), C.c_double(self.lowTime),\
			 C.c_double(self.highTime)))
		self.errCheck(self.dll.DAQmxCfgImplicitTiming(self.handle,self.defs.DAQmx_Val_FiniteSamps , C.c_uint64(self.repetitions)))
		self.synchronize(device, 'input')
		print self.handle
		
		
	def activateTrigger(self):
		self.start()


	