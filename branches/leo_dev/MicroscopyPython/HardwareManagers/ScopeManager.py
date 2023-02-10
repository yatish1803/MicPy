from MicroscopyPython import NIDAQmx, Core
from MicroscopyPython.DataStructures import Wave, MicPyVoltage
from MicroscopyPython.Displays.VTKWindows import VTK1dWindow
from MicroscopyPython.HardwareManagers import HardwareManager
from time import sleep, time
import MicroscopyPython as M
import numpy as N
from MicroscopyPython.DataStructures.HDF5ScopeLikeData import HDF5ScopeLikeData
from MicroscopyPython.Displays.Chaco import Wave1dPlotWindow
import MicroscopyPython.Displays.ChacoRGB as chac
from numpy import dtype
from array import array
import matplotlib.pyplot as plt

#import matplotlib.pyplot as plt

class ScopeManager(HardwareManager):
	"""HardwareManager to manage data acquisition and display.
	
	The ScopeManager is used to have a live display of voltage
	data acquired with a NIDAQmx device. The ScopeManager
	provides methods to set different parameters of the data
	acquisition and display *while* the ScopeManager is 'on'. If 
	a ScopeControlWindow is used, the ScopeManager will update
	the ScopeControlWindow when settings are changed.
	
	It is possible to add your own signal processing and display
	code by extending todoOften and todoOnce.
	
	The ScopeManager supports continuous and finite acquisition.
	
	The ScopeManager supports scaled and raw acquisition. This is an
	internal technical detail but it can be important for high
	performance applications. The scaled acquisition mode is the
	default mode. In this mode, the data is retrieved from the data
	acquisition device in scaled form, that means in N.float64 values
	corresponding to real voltage values.
	In raw acquisition mode the data is retrieved in N.int16 and has to
	be scaled manually by the ScopeManager. Streaming data to harddisk
	without scaling is the most efficient way of storing long periods
	of data at high sample rates. However, to achieve a correct live
	display, the samples that are displayed are scaled manually by the
	ScopeManager."""
	def __init__(self, device, channels,
		definitions, sampleRate = 1000000, numberOfSamples = 65536, daqMode=None,\
		offsetChannels = None, outputDevice = None, dummyMode = False, random = False):
		"""Constructor.
		
		@param dll: The dll object to be used to create the
		NIDAQmx-tasks. Use L{NIDAQmx.nidaqDLL()} to create one. Pass None
		to setup the dummy mode with artificial random data for test
		purposes.
		@type dll: ctypes dll object
				
		@param device: The device to use for data acquisition.
		@type device: Integer
		
		@param channels: a list of input channel numbers to be used
		@type channels: List of Integers
		
		@param definitions: The device specific definitions. Use one of
		L{Definitions.NIDAQ.PCI6133}, L{Definitions.NIDAQ.PCI6110}
		@type definitions: Definitions class.
		
		@param sampleRate: samples per second to acquire
		@type sampleRate: Float
		
		@param numberOfSamples: The number of samples processed in one
		acquisition step.
		@type numberOfSamples: Integer
		
		@param daqMode: Type of data Acquisition: 
					"RSE","NRSE","Diff" or "PseudoDiff"
					--> See NIDAQmxInputTask for more details
		@type daqMode: String or None
		
		@param offsetChannels: NiDAQ channels to which an voltage Offset should be applied
		channels to which no outputTask corresponds should be initialized with -1
		(e.g. [-1, -1, 0, 1]  is output Channel 0 correspond to input Channel 2,
		output Channel 1 correspond to input Channel 3
		the other output channels are not used)
		@type offsetChannels: float array - same length as "channels"
		
		@param outputDevice: NiDaq device for output of offset Voltages
		@type outputDevice: integer
		
		@param dummyMode: Fills self.data with artificial data.
		@type dummyMode: boolean
		
		@param random: If True the artificial data is random noise which is normal distributed 
		with an amplitude modulation. If False the artificial data
		is a simulated brownian motion
		@type: random: boolean
		
		"""
		
		HardwareManager.__init__(self)
		
		self.meine_threads =[] 
		'''ich will wieder geloescht werden'''
		
		self.scopeWindows = []
		
		# The self.controlWindow reference will be set when a
		# scopeControlWindow-gui-element is constructed.
		self.controlWindow = None
		
		self.device = device
		self.channels = list(channels)
		self.definitions = definitions
		self.daqMode=daqMode
		
		# take maximum possible ranges:
		ranges = N.array(definitions.availableInputRanges[-1])
		self.ranges = N.repeat(ranges[N.newaxis], len(channels), 0)
		
		self.kB = 1.381/10.0**23 # in kg m^2/(s^2*K)
						
		self.todoOften = [ \
			'startAcquisition', \
			'acquireNewData', \
			'displayData', \
			'soundOutput', \
			'streamToWave', \
			'streamToHD', \
			'NIDAQClean']
		
		self.todoItems = {
			'startAcquisition' : [lambda : None, False], \
			'acquireNewData' : [lambda : sleep(0.05), True], \
			'displayData' : [self._display, True], \
			'soundOutput' : [self._soundOutput, False], \
			'streamToWave' : [self._streamToWave, False], \
			'streamToHD' : [self._streamDataToFile, False], \
			'NIDAQClean' : [self._cleanUpNIDAQ, False]}
		
		self.sampleRate = float(sampleRate)
		self.numberOfSamples = numberOfSamples
		self.data = N.zeros((len(channels), numberOfSamples))
		self.detectionranges = N.empty([len(channels), 5])
		self.streaming = False
		self.calibration = N.ones(len(channels))
		self.donecalibration = False
		
		self._setDisplayParameters(timeToDisplay = 10.0, \
			downsampling = 1000, averaging = 0.0, updateGUI = False)
		
		self.switchOnScaledAcquisition()
		
		self.acquisitionNumber = 0
		
		self.measurementWaves = {}
		
		self.streamFile = None
		self.resetErrors()
		
		self.soundSettings = {
		 'channel' : 0,
		 'lowValue' : 0,
		 'range' : 1.0,
		 'duration' : 0.1}
		
		self.offsetVoltage = N.NaN * N.ones(len(channels))
		self.outputDevice = outputDevice
		self.offsetChannels = offsetChannels 
		if offsetChannels == None:
			self.offsetChannels = list(-1 * N.ones(len(channels)))
		if dummyMode == True:
			if random == True:
				self.acquisitionTime = self.numberOfSamples/self.sampleRate
				self.setTodoItemFunction('acquireNewData', \
										self._getDummyData2, True)
				Core.warning('ScopeManager: Setting up dummy mode with random Noise')
			else:
				timestep = 2*10**6 #timestep of simulation
				self.simcalibration = N.ones(len(self.channels)) #simulation of V/m calibration factor
				self.simlastdata = N.zeros(len(self.channels)) #for recursion
				self.simdownsampling = int(timestep/self.sampleRate) #downsampling to match size of \
				#simulation data with numberofsamples
				self.simimax = self.numberOfSamples*self.simdownsampling #necessary to stop simulation cycle
				gamma = 9.425/10**9 # in Ns/m
				kappa = 10.0/10**6 # in N/m
				simgamma = N.linspace(gamma, gamma, len(self.channels))
				simkappa = N.linspace(kappa, kappa, len(self.channels))
				sinus = N.linspace(0.0, 100.0*2.0*N.pi, self.numberOfSamples)
				self.simsinusmodulation = 200*N.sin(sinus)
				simtemperature = 310 #in Kelvin
				
				self.setTodoItemFunction('acquireNewData', \
										self._getDummyData, True)
				Core.warning('ScopeManager: Setting up dummy mode with simulation of a brownian motion')
				self.simparam = N.zeros(len(self.channels))
				self.simamplitude = N.zeros(len(self.channels))
				for i in self.channels:
					self.simparam[i] = -simkappa[i]/(simgamma[i]*float(timestep))
					self.simamplitude[i] = N.sqrt(24.0*simgamma[i]*self.kB*\
											simtemperature*float(timestep))/(simgamma[i]*float(timestep))
		else:
			self.setupNIDAQ()
		
		Core.atExit(self.setState, 'stop')
	
	def setupNIDAQ(self):
		# The scopeInput NIDAQ-task is used during normal operation.
		taskName = 'scopeInput' + str(self.device)
		self.scopeInput = NIDAQmx.NIDAQmxInputTask(taskName, \
			self.device, self.channels, self.ranges, self.sampleRate, \
			self.numberOfSamples, finite = True, mode=self.daqMode)
		
		# The singleMeasurment NIDAQ-task is used by the method
		# performSingleMeasurement().
		taskName = 'singleMeasurement' + str(self.device)
		self.singleMeasurement = NIDAQmx.NIDAQmxInputTask( \
			taskName, self.device, self.channels, \
			self.ranges, self.sampleRate, self.numberOfSamples, \
			finite = True)
		
		self.setTiming(self.sampleRate, self.numberOfSamples)
				
		for chNumber in range(len(self.channels)):
			self.setRange(self.channels[chNumber], self.ranges[chNumber])
		
		self.setTodoItemFunction('startAcquisition', \
			self.scopeInput.start, True)
		self.setTodoItemFunction('acquireNewData', \
			self._getData, True)
		self.switchOnTodoItems(['displayData'])
		#outout task "offset"
		if self.offsetChannels != None:
			if self.outputDevice == None:
				Core.warning('ScopeManager: No outputDevice is defined'+\
				'- unable to produce offsetChannels')
			else:
				self.voltageOffsetTask = NIDAQmx.NIDAQmxImmediateSingleOutputTask(\
				'offset',\
				self.outputDevice,\
				list(N.array(self.offsetChannels)[N.array(self.offsetChannels)>=0]),\
				[[-10,10],[-10,10]])
				#initiate with zero:
				self.setOffsetVoltage(\
					list(N.array(self.channels)[N.array(self.offsetChannels)>=0]),\
					list(N.zeros(N.shape(N.array(self.offsetChannels)\
							[N.array(self.offsetChannels)>=0])[0])))

	def setOffsetVoltage(self, channels , offsets):
		"""
		set the offset voltage to corresponding input channels
		@param channels: input channels to which the offset should be applied
		@type channels: list of integers
		
		@param offsets: offset Voltages which should be applied to different channels
		@type offsets:  list of float
		"""
		assert(len(channels)==len(offsets))
		for i in xrange(len(channels)):
			index = self.channels.index(channels[i])
			assert self.offsetChannels[index] != -1
			self.offsetVoltage[index]=N.clip(offsets[i],-10,10)
			if offsets[i]> 10.0 or offsets[i]< -10.0:
				Core.warning('Scope Manager Warning:'+\
				" offset voltage out of boundary - clipped to (+-10V)")
			
		self.voltageOffsetTask.setData(\
						self.offsetVoltage[N.array(self.offsetChannels)>=0].reshape(-1,1))	
		
	def subtractOffset(self):
		"""Subtract current mean value via offset task.
		
		This method takes the current mean value of scope.manager.data per channel
		for the channels which have an output channel for offset values this 
		mean value will be subtracted.
		
		"""
		self.setOffsetVoltage(\
			list(N.array(self.channels)[N.array(self.offsetChannels)>=0]),\
			list((self.offsetVoltage-self.getScaledData().mean(1))\
				[N.array(self.offsetChannels)>=0]))
	
	def _getDummyData(self):
		"""
		This Method is a newer version to fill self.data with artificial data of a simulated brownian motion. Gamma and Kappa have to be defined in __init__.
		"""		
		for ch in range(len(self.channels)):
			i = 0
			j = 0
			while i<self.simimax:
				randomnumber = N.random.rand(1)[0]-0.5
				Fext = self.simparam[ch]*self.simlastdata[ch]
				Frandom = randomnumber*self.simamplitude[ch]
				newData = self.simlastdata[ch]+Fext+Frandom # in m
				if i%self.simdownsampling == 0:
					self.data[ch][j] = self.simsinusmodulation[j]+newData/self.simcalibration[ch]
					j = j+1
				self.simlastdata[ch] = newData
				i = i+1
							
	def _getDummyData2(self):
		"""Generate test data.
		
		This method updates self.data with some artificial data when the
		ScopeManager shall be tested without a NIDAQ-device. Harmonic
		oscillations with different frequencies and additional random
		noise is used as data. This method is meant to be placed in the
		todoOften list, do not call it explicitely."""
		acquisitionTime = self.numberOfSamples / self.sampleRate
		sleep(acquisitionTime)
		time = N.arange(self.numberOfSamples, dtype = float)
		time /= self.sampleRate
		time += self.acquisitionNumber * acquisitionTime
	
		frequencies = N.linspace(100, 1e10, len(self.channels))
		for ch in range(len(self.channels)):
			newData = N.sin(2 * N.pi * time * frequencies[ch])
			newData = N.random.randn(self.numberOfSamples)*newData
			self.data[ch] = newData
		self.acquisitionNumber += 1

	def addScopeWindow(self, channels, pos, size, title):
		"""Add a window with a live display.
		
		This method opens a VTK1dWindow to display the data of one or
		more channels.
		
		@param channels: The channels to display in the window.
		@type channels: List of Integers
		
		@param pos: The position of the window on the screen in pixels.
		@type pos: (x, y)
		
		@param size: The size of th window in pixels.
		@type size: (width, height)
		
		@param title: The title of the window
		@type title: String"""
		for ch in channels:
			assert ch in self.channels
		
		labels = [repr(ch) for ch in channels]
	
		window = VTK1dWindow(n = len(channels), \
			xlabel = 't(s)', ylabels = labels, pos = pos, size = size, \
			name = title)
	
		scopeWindowDefinition = {
			'window' : window,
			'channels' : list(channels),
			'offset' : N.zeros((len(channels), 1))}
	
		self.scopeWindows.append(scopeWindowDefinition)
		self.setScopeWindowXAxis()
	
	def getChannelNumber(self, channel):
		"""Get the number of the given channel.
		
		@param channel: One of the channels the ScopeManager is
		acquiring data from.
		@type channel: Integer
		
		@return: The number of the given channel, starting from 0. This
		number can be used to index self.data.
		@rtype: Integer"""
		
		channelNumber = self.channels.index(channel)
		return channelNumber
	
	def resetErrors(self):
		self.errors = []
	
	def setDisplayParameters(self, timeToDisplay = None, \
		downsampling = None, averaging = None, updateGUI = True):
		"""Set the parameters of the live display.
		
		Set those display parameters that you do not want to change to
		None.
		
		@param timeToDisplay: The length of the x-axes in the scope
		windows in seconds.
		@type timeToDisplay: Float
		
		@param downsampling: Defines which fraction of the acquired
		samples is used for the live display. For example, if
		downsampling is 3 only every third data point is displayed.
		@type downsampling: Integer
		
		@param averaging: Defines the averaging of the display. For
		every point in time not the current data d is displayed but the
		weighted sum
		(1 - averaging) * d + averaging * d2
		where d2 is the value that was displayed at the last iteration.
		@type averaging: Float (0...1)
		
		@param updateGUI: Defines if the associated ScopeControlWindow
		is updated to the given values.
		@type updateGUI: Bool"""
		
		self.todoOnce.append(lambda : self._setDisplayParameters( \
			timeToDisplay, downsampling, averaging, updateGUI))
	
	def _setDisplayParameters(self, timeToDisplay, downsampling, \
		averaging, updateGUI):
		"""Changes the displayParameters.
		
		This method is placed in the todoOnce list by
		self.setDisplayParameters. Do not call it explicitely."""
		
		if timeToDisplay == None:
			timeToDisplay = self.timeToDisplay
		
		if downsampling == None:
			downsampling = self.downsampling
		
		if averaging == None:
			averaging = self.displayAveraging
		
		if downsampling < 1:
			downsampling = 1
		
		numberOfDisplaySamples = int( \
			timeToDisplay * self.sampleRate / downsampling)
		
		self.displayData = N.zeros((len(self.channels), \
			numberOfDisplaySamples), dtype = N.float32)
		
		for wNumber in range(len(self.scopeWindows)):
			self.setOffset(wNumber, clear = True)
		
		self.displayPosition = 0
		
		self.timeToDisplay = timeToDisplay
		self.displayAveraging = averaging
		self.downsampling = downsampling
		
		self.setScopeWindowXAxis()
		
		if updateGUI and self.controlWindow:
			self.controlWindow.updateDisplayParameters()
		
		'''	
		if updateGUI and hasattr(self, 'StiffnessPlots'):
			if len(self.StiffnessPlots) != 0:
				on = self.todoItems['updateStiffnessPlot'][1]
				self.updateStiffnessPlot(on)
		'''
		
		if updateGUI and hasattr(self, 'StiffnessPlots'):
			win = self.StiffnessPlots.values()[0]['window']
			win.reset()
			
	def _display(self):
		"""Updates the live display with current data.
		
		This method is meant to be placed in the todoOften list. Do not
		call it explicitely."""
		displaySamples = self.displayData.shape[1]
		
		data = self.data[:, : : self.downsampling][:, : displaySamples]
		
		if not self.scaledAcquisition:
			data = self.getScaledData(data)
		
		nextDisplayPosition = self.displayPosition + data.shape[1]
		
		indices = N.arange(self.displayPosition, nextDisplayPosition) \
			% displaySamples
		
		self.displayData[:, indices] = \
			(1.0 - self.displayAveraging) * data.astype(N.float32) + \
			self.displayAveraging * self.displayData[:, indices]			
		
		for window in self.scopeWindows:
			channelNumbers = \
			   [self.getChannelNumber(ch) for ch in window['channels']]
			data = self.displayData[channelNumbers] - window['offset']
			window['window'].setYValues(data.astype(N.float32))
			window['window'].render()
			
		self.displayPosition = nextDisplayPosition % displaySamples
	
	def _soundOutput(self):
		"""Outputs a sound corresponding to the mean of recent data.
		
		This method uses the pc speaker to sound a beep, the frequency
		of which depends on the mean of the current data. It is meant to
		be placed in the todoOften list, do not call it explicitely. Use
		self.soundSettings to influence the behaviour."""
		settings = self.soundSettings
		channelNumber = self.getChannelNumber(settings['channel'])
		mean = self.getScaledData()[channelNumber].mean()
		frequency = (mean - settings['lowValue'])  / settings['range']
		frequency = (frequency * 5000) + 100
		frequency = N.clip(frequency, 37, 5000)
		settings['frequency'] =  frequency
		Core.beep(int(frequency), int(1e3 * settings['duration']))		
	
	def switchOnScaledAcquisition(self, on = True):
		"""Set acquisition mode.
		
		on: True or False
		
		This method will place the appropriate command in the todoOnce-
		list to switch on or off the scaled acquisition."""
		
		self.todoOnce.append(lambda : \
			self._switchOnScaledAcquisition(on))
	
	def _switchOnScaledAcquisition(self, on = True):
		"""Set acquisition mode.
		
		This method is meant to be placed in the todoOnce-list. Do not
		call it explicitly."""
		
		self.scaledAcquisition = on
		if self.controlWindow:
			self.controlWindow.updateDisplayParameters()
			

	def setState(self, state, waitForStateReached = True, \
		updateGUI = True):
		"""Change the state of this ScopeManager.
		
		The ScopeManager is a HardwareManager and can be in
		one of the states 'on', 'off' or 'stop'. This method
		changes the state and additionally updates the
		associated ScopeControlWindow if updateGUI is set to
		True."""
		HardwareManager.setState(self, state, \
			waitForStateReached)
		
		if state == 'stop':
			for window in self.scopeWindows:
				window['window'].Close()
			
		if updateGUI and self.controlWindow:
			stateDict = {'on' : 0, 'off' : 1}
			self.controlWindow.stateRadioBox. \
				SetSelection(stateDict[state])
	
	def setTiming(self, sampleRate = None, numberOfSamples = None, \
		finite = None, updateGUI = True, autoAdjustDownsampling = True):
		"""Change the timing of the scope.
		
		This method will change the timing of the acquisition and change the
		x-axis of the scopeWindow accordingly. 
		
		@param sampleRate: The number of samples to acquire per second
		@type sampleRate: Float
		
		@param numberOfSamples: The number of samples to acquire with one loop of
		the ScopeManager's todoOften list.
		@type numberOfSamples: Integer
		
		@param finite: finite or continuous acquisition mode
		@type finite: Bool
		
		@param updateGUI: If True, an associated ScopeControlWindow will be
		updated to reflect the new timing.
		@type updateGUI: Bool
		
		@param autoAdjustDownsampling: If this is True, the downsampling for the
		data display will be set to a sensible value for the new timing. See
		L{setDisplayParameters}.
		@type autoAdjustDownsampling: Bool"""
		
		# register the change of timing in the todo list:
		self.todoOnce.append(lambda : self._setTiming(sampleRate, \
			numberOfSamples, finite, autoAdjustDownsampling, \
			updateGUI = updateGUI))
	
	def _setTiming(self, sampleRate, numberOfSamples, finite, \
		autoAdjustDownsampling, updateGUI):
		"""Change the timing of the scope.
		
		This method is meant to be placed in self.todoOnce. Do not call
		it explicitely. Use setTiming() instead."""
		
		if sampleRate == None:
			sampleRate = self.sampleRate
		
		if numberOfSamples == None:
			numberOfSamples = self.numberOfSamples
		
		if numberOfSamples == 'auto':
			numberOfSamples = int(sampleRate / 10.0)
		
		if finite == None:
			finite = self.scopeInput.finite
		
		self.numberOfSamples = int(numberOfSamples)
		
		# we need to stop acquisition, just in case we are in
		# continuous acquisition mode:
		self.scopeInput.stop()
		
		if finite:
			# in finite acquisition we need to start the acquisiton
			# manually all the time:
			self.switchOnTodoItems(['startAcquisition'])
			
			# the buffer is just as long as needed:
			buffersize = self.numberOfSamples
		
		else: # continuous acquisition mode
			# in continuous acquisition mode the acquisition does
			# not need to be started manually:
			self.switchOnTodoItems(['startAcquisition'], False)
			
			# make the buffer in continuous acquisition mode 10 times
			# the number of samples acquired at each acquisition:
			buffersize = 10 * self.numberOfSamples
		
		self.scopeInput.setTiming(sampleRate, buffersize, finite)
			
		self.sampleRate = self.scopeInput.sampleRate
		self.finite = finite
		
		if autoAdjustDownsampling:
			downsampling = self.getAutoDownsampling()
		
			# updateGUI has to be True, even if setTiming is called with
			# updateGUI = False. This is because setTiming is called with
			# updateGUI = False if the GUI is updated by the user by
			# clicking somewhere. However, this will never update the
			# display parameters.
			self.setDisplayParameters(downsampling = downsampling, \
				updateGUI = True)
		
		if self.controlWindow:
			scw = self.controlWindow
			
			text = '%.6g' % self.sampleRate
			scw.sampleRateTextCtrl.SetValue(text)
			scw.loggingSampleRateTextCtrl.SetValue(text)
			scw.numberOfSamplesTextCtrl.Clear()
			scw.numberOfSamplesTextCtrl.write( \
				repr(self.numberOfSamples))
			
			if finite:
				scw.modeRadioBox.SetSelection(0)
				scw.loggingTimingLabel.SetLabel('finite')
			else:
				scw.modeRadioBox.SetSelection(1)
				scw.loggingTimingLabel.SetLabel('continuous')
	
	def getAutoDownsampling(self, timeToDisplay = None):
		# Choose downsampling so that we have roughly one sample per
		# pixel.
		pixelList = \
		   [w['window'].Size.Get()[0] for w in self.scopeWindows]
		
		if timeToDisplay == None:
			timeToDisplay = self.timeToDisplay
		
		# use sensible default:
		if len(pixelList) == 0:
			numberOfPixels = 2000
		else:
			numberOfPixels = max(pixelList)
		
		bestfordisplaydownsampling = \
			int((timeToDisplay * self.sampleRate) / numberOfPixels)
		quotient = float(self.numberOfSamples)/float(bestfordisplaydownsampling)
		Core.info("Quotient = "+str(quotient))
		if quotient < 2:
			downsampling = self.numberOfSamples
		else:
			modulo2 = quotient % 2
			quotient = quotient - modulo2
			Core.info("Quotien minus modulo2 = "+str(quotient))
			downsampling = int(float(self.numberOfSamples)/quotient)
			Core.info("Actual downsampling = "+ str(downsampling))
		
		return downsampling
			
	def setScopeWindowXAxis(self):
		"""Update the values of the x-axes of the scope windows.
		
		This method generates a list of time values that corresponds to
		the current timing and display settings. This list is then
		passed to all scope windows."""
		
		dt = self.downsampling * 1.0 / self.sampleRate
		tMax = (self.displayData.shape[1] - 1.0) * dt
		time = dt * N.arange(self.displayData.shape[1], dtype = float)
		
		for window in self.scopeWindows:
			window['window'].setXValues(time)
			window['window'].setXRange([0, tMax])
	
	def setRange(self, channel, ranges, updateGUI = True):
		"""Set the y-range of a scope channel.
		
		This method will change the input range of the
		NIDAQSingleInputTask self.scopeInput in the given
		channelNumber. Additionally, the y-range of the
		corresponding channel in the scopeWindow will be
		changed. If updateGUI is True the associated
		scopeControlWindow will be updated."""
		ranges = tuple(ranges)
		assert ranges in self.definitions.availableInputRanges
		
		channelNumber = self.getChannelNumber(channel)
		
		self.todoOnce.append(\
			lambda : self.scopeInput.setRanges(self.ranges))
		
		for window in self.scopeWindows:
			for i in range(len(window['channels'])):
				if window['channels'][i] == channel:
					window['window'].setRangeAndOffset(i, \
						range = ranges[1] - ranges[0], offset = 0)
			
		self.ranges[channelNumber] = ranges
		
		if updateGUI and self.controlWindow:
			self.controlWindow.setRange(channelNumber, ranges)
	
	
	def setOffset(self, windowNumber, clear = False):
		w = self.scopeWindows[windowNumber]
		if clear:
			w['offset'] = N.zeros((len(w['channels']), 1))
		else:
			chNumbers = [self.getChannelNumber(ch) for ch in w['channels']]
			w['offset'] = self.displayData[chNumbers]
	
	def setTrigger(self, channel, level = 0.0, slope = 'rising', \
		updateGUI = True):
		self.todoOnce.append(lambda : self.scopeInput. \
			setTrigger(channel, level, slope))
		
		if updateGUI and self.controlWindow:
			scw = self.controlWindow
			scw.triggerCheckBox.Set3StateValue(1)
			channelNumber = self.getChannelNumber(channel)
			scw.triggerChannelComboBox.SetSelection(channelNumber)
			scw.triggerLevelTextCtrl.SetValue(\
				repr(level)[0 : 6])
			slopeDict = {'rising' : 0, 'falling' : 1}
			scw.triggerSlopeRadioBox.SetSelection( \
				slopeDict[slope])
	
	def unsetTrigger(self, updateGUI = True):
		self.todoOnce.append(self.scopeInput.unsetTrigger)
		
		if updateGUI and self.controlWindow:
			self.controlWindow.triggerCheckBox.Set3StateValue(0)

	def performSingleMeasurement(self, ranges, time, sampleRate, name):
		"""Measure all channels for a given time.
		
		This method will modifiy the todoOnce list of this
		ScopeManager so that a single measurement apart from the
		usual acquisition is performed. 
				
		@param ranges: List of ranges in volts
		@type ranges: [[low0, high0], [low1, high1], ...]
		
		@param time: measurement time in seconds
		@type time: Float
		
		@param sampleRate: sample rate in samples / second
		@type sampleRate: Float
		
		@param name: The name to assign to the results. This can be used
		as a key to self.measurementWaves.
		@type name: String"""
		
		self.singleMeasurement.setTiming(sampleRate, \
			numberOfSamples = int(time * sampleRate), \
			finite = True)
		self.singleMeasurement.setRanges(ranges)
		
		self.todoOnce.extend([ \
			# stop scopeInput task in case we are in continuous
			# acquisition:
			self.scopeInput.stop, \
			self.singleMeasurement.start,
			lambda : self._getSingleMeasurementData(name)])
	
	def _getSingleMeasurementData(self, name):
		"""Save single measurement data to self.singleMeasurementData.
		
		This method is meant to be placed in self.todoOnce by
		self.performSingleMeasurment. Do not call it explicitely."""
		
		numberOfSamples = self.singleMeasurement.numberOfSamples
		dt = 1.0 / self.singleMeasurement.sampleRate
		timeout = dt * numberOfSamples * 2
		
		data = self.singleMeasurement.getScaledData(numberOfSamples, \
			timeout)
		
		dataLabels = ['ch_' + repr(i) for i in self.channels]
		
		start = self.singleMeasurement.startingTime
		start -= M.getApp().timeOffset
		self.measurementWaves[name] = Wave.Wave(data, dataLabels, [start], \
			[dt], ['t (s)'])
		
		if self.controlWindow:
			self.controlWindow.updateMeasurementWavesListBox()
		
		self.singleMeasurement.stop()

	def streamToWave(self, name, time, channels = 'all', \
					postProcessing = lambda : None):
		if channels == 'all':
			channels = self.channels
		elif channels == 'gui':
			channels = self.controlWindow.getSelectedLoggingChannels()
		else:
			for ch in channels:
				assert ch in self.channels
			
		self.todoOnce.append(lambda : \
			self._configureStreamToWave(name, time, channels))
		
		self.streamPostProcessing = postProcessing
		
		if self.controlWindow:
			self.controlWindow.updateLoggingStartStopButton(True)
			self.controlWindow.updateStreamChannels(channels)
			self.controlWindow.loggingNameTextCtrl.SetValue(name)
			self.controlWindow.loggingModeRadioBox.SetSelection(1)
			self.controlWindow.setLoggingSampleRateToCurrent()


	def _configureStreamToWave(self, name, time, channels):
		dt = [1 / self.sampleRate]
		t0 = [M.getApp().getTime()]
			
		dataLabels = ['ch_' + repr(i) for i in channels]
		
		timePerAcquisition = self.numberOfSamples / self.sampleRate
		numberOfAcquisitions = N.ceil(time / timePerAcquisition)
		numberOfSamples = numberOfAcquisitions * self.numberOfSamples
		empty = N.zeros((len(channels), numberOfSamples), dtype = self.data.dtype)
		
		streamWave = Wave.Wave(empty, dataLabels, t0, dt, ['t'], copy = False)
		
		self.switchOnTodoItems(['streamToWave'])
		
		self.waveStreamingSetup = {
			'channels' : channels,
			'streamWave' : streamWave,
			'numberOfAcquisitions' : numberOfAcquisitions,
			'currentAcquisition' : 0}
		self.measurementWaves[name] = streamWave
		
		if self.controlWindow:
			self.controlWindow.updateMeasurementWavesListBox()

	def _streamToWave(self):
		setup = self.waveStreamingSetup
		current = setup['currentAcquisition']
		if current >= setup['numberOfAcquisitions']:
			self.stopStreamToWave()
			return
		offset = current * self.numberOfSamples
		indices = N.arange(self.numberOfSamples) + offset
		channels = setup['channels']
		chNumbers = [self.getChannelNumber(ch) for ch in channels]
		setup['streamWave'].data[:, indices] = self.data[chNumbers]
		setup['currentAcquisition'] += 1
		
		if self.controlWindow:
			finished = float(current) / setup['numberOfAcquisitions']
			self.controlWindow.setLoggingGauge(finished)

	def stopStreamToWave(self):
		self.switchOnTodoItems(['streamToWave'], False)
		if self.controlWindow:
			window = self.controlWindow
			self.todoOnce.extend([ \
				lambda : window.setLoggingGauge(0.0), \
				lambda : window.updateLoggingStartStopButton(False)])
		self.todoOnce.append(self.streamPostProcessing)
		
	def startStream(self, filename, time, channels = 'all',
		round = False, forceOverwrite = False, format = 'MicPyVoltage', \
		postProcessing = lambda : None, maxFileSize = None):
		"""Streams all acquired data to a file on harddisk.
		
		This method will open a file with the given filename + 
		'.MicPyVoltage'. The 'streamToHD'-item in the todoOften-list 
		is switched on, so that all acquired data is written to the file
		 in binary mode. 
		The format depends on the current setting of scaledAcquisition. 
		The streaming will stop if data representing time seconds is written
		or stopStream() is called.
		
		@param filename: The name of the file on the disk to stream to.
		'.MicPyVoltage' is added automatically.
		@type filename: String
		
		@param time: The total time to stream in seconds.
		@type time: Float
		
		@param channels: The channels to use. If 'all', self.channels
		are used. If 'gui', the channels selected in the controlWindow
		are used.
		@type channels: List of Integers or 'all'
		
		@param round: By default the number of buffers to stream is
		determined using N.ceil, so that the given time is streamed for
		sure. If N.round shall be used instead, pass True.
		@type round: Bool
		
		@param forceOverwrite: If True and file already exists: 
		all data in the file will be overwritten. 
		If False and file already exists:-->openCheckOverwrite dialog
		
		@return: Returns True if the streaming is started and False if
		not. This can be the case if the user clicks 'cancel' in the
		openCheckOverwrite dialog.
		@rtype: Bool
		
		The file is started with a header containing the following
		information:
		30 bytes: String containing version information
		4*8 bytes: three float values for (numberOfChannels, sampleRate,
		startTime, scaledAcquisition)
		Then 116 bytes per channel containing:
		100 bytes: String containing channel name
		2*8 bytes: two float values for (upperRange, lowerRange)
		8 byte: float value for offsetVoltage
		
		Available versions:
		
		MicPyVoltage, vers. 2008-05-05
		-> dtype is float64
		
		MicPyVoltage, vers. 2008-07-16
		-> dtype changed to float32
		
		MicPyVoltage, vers. 2008-12-16
		-> supports unscaled acquisition for high performance
		-> dtype depends on self.scaledAcquisition flag
		
		MicPyVoltage, vers. 2011-05-10
		-> supports storage of voltageOffset
		"""
		self.format = format
		
		if channels == 'all':
			self.streamChannels = self.channels
		elif channels == 'gui':
			self.streamChannels = \
				self.controlWindow.getSelectedLoggingChannels()
		else:
			channels = list(channels)
			for ch in channels:
				assert ch in self.channels
			self.streamChannels = channels

		if self.streamFile:
			assert self.streamFile.closed
		
		if format == 'MicPyVoltage':
			self.streamFile = M.getApp().openCheckOverwrite( \
				filename + '.MicPyVoltage', 'wb', force = forceOverwrite)
			if self.streamFile:
				name = self.streamFile.name.rsplit('.', 1)[0]
		elif format == 'HDF5':
			self.streamFile = M.getApp().openCheckOverwrite( \
					filename + '.h5', mode = 'w', force = forceOverwrite, \
					returnClass = HDF5ScopeLikeData, \
					nChannels = N.size(self.streamChannels), \
					dtype = self.data.dtype, maxFileSize = maxFileSize)
			if self.streamFile:
				name = self.streamFile.name
		else:
			raise NotImplementedError
			
		if not self.streamFile:
			self.stopStream()
			return False
		
		self.streamPostProcessing = postProcessing
		
		self.switchOnTodoItems(['streamToHD'])
		
		# The stream is not configured here, because calls to
		# setTiming may still wait in todoOnce to be processed. This
		# will change self.numberOfSamples and self.sampleRate. But
		# to configure the stream correctly, it is necessary to have
		# the right values.
		self.todoOnce.append(lambda : self._configureStream(time, \
				round = round))
		
		if self.controlWindow:
			self.controlWindow.updateLoggingStartStopButton(True)
			self.controlWindow.updateStreamChannels(self.streamChannels)
			self.controlWindow.loggingNameTextCtrl.SetValue(name)
			if format == 'MicPyVoltage':
				self.controlWindow.loggingModeRadioBox.SetSelection(2)
			elif format == 'HDF5':
				self.controlWindow.loggingModeRadioBox.SetSelection(3)
			self.controlWindow.setLoggingSampleRateToCurrent()
			
		self.streaming = True
		self.logdata = ["Logfile for File: "+filename]
		self.logdata.append("Start at "+time())
		self.logdatei = open("Logfile for"+filename+".txt", "w")
		
		return True
	
	def startStreamAddTrigger(self, filename, time, highTime, lowTime,\
		triggerDelay = 0, channels = 'all', round = False, \
		forceOverwrite = False, format = 'MicPyVoltage', \
		postProcessing = lambda : None, maxFileSize = None):
		"""Does the same as startStream() but simultaneously starts a
		trigger signal on ctr0 of the same device. This is usefull 
		for instance to synchronize a camera recording to scope data.
		Careful: If the filename already exists, the trigger will start to 
		run anyway! So make sure to handle this beforehand.
		parameters: see startStream(...) method.
		
		@param highTime: length of the trigger pulse
		@type highTime: Float
		
		@param lowTime: time between pulses (lowTime+highTime = period)
		@type lowTime: Float
		
		@param triggerDelay: Time in seconds by which the trigger is delayed 
		with respect to the input task
		@type: Float
		""" 
		# Different from other NIDAQ task which are processed in the todo
		# list, it is OK for the trigger to be configured here,
		# since all necessary information is already available and the 
		# tasks waits for the other task anyway anyway
		self.triggerTaskName = 'syncTrigger' + str(self.device)
		triggerIdleState = int(0)
		self.syncTrigger = M.NIDAQmx.NIDAQmxSyncronizedTrigger(\
				self.triggerTaskName, self.device, triggerDelay, lowTime,\
				 highTime, triggerIdleState, time)

		self.todoOnce.append(lambda : self.syncTrigger.activateTrigger())
		

		
		
		# This is just to make sure the input task is restarted, so that 
		# the trigger can start simultaneously
		
		self.setTiming(sampleRate=None, numberOfSamples=None, \
					finite=None, updateGUI=True, autoAdjustDownsampling=True)

		print self.scopeInput.getStartTriggerDelay()
		

		self.startStream(filename, time, channels, \
						round, forceOverwrite, format, \
						postProcessing, maxFileSize)
		
		# 
		# Checks on self.syncTrigger and clears it when done
		self.switchOnTodoItems(['NIDAQClean'])


	def _cleanUpNIDAQ(self):			
		"""
		This method is meant to be placed in self.todoItems. Do not call
		it explicitly.
		
		Checks repeatedly on NIDAQ task if completed and can thus be 
		cleared. The concept could be extended for multiple tasks by 
		using lists.
		The function disables itself, when task is completed.
		"""
		
		if self.syncTrigger.checkTaskDone():
			self.syncTrigger.clear()
			del self.syncTrigger
			self.switchOnTodoItems(['NIDAQClean'], on=False)


		
	def _configureStream(self, time, round = False):
		"""Writes the header to the stream file.
		
		This method writes the header with information on the current
		timing and range settings to the stream file. It is placed in
		the todoOnce list by self.startStream(). Do not call it
		explicitly.
		
		@param time: The total time to stream.
		@type time: Float
		
		@param round: By default the number of buffers to stream is
		determined using N.ceil, so that the given time is streamed for
		sure. If N.round shall be used instead, pass True.
		@type round: Bool"""
		
		self.numberOfStreamedDataSets = 0
		
		numberOfSamplesToStream = time * self.sampleRate
		if round:
			round = N.round
		else:
			round = N.ceil
		self.numberOfDataSetsToStream = \
			int(round(numberOfSamplesToStream / self.numberOfSamples))
		
		allRanges = N.array(self.scopeInput.getRanges())
		
		labels, ranges, offsetVoltage, scaling = [], [], [], []		
		for ch in self.streamChannels:
			chNumber = self.getChannelNumber(ch)
			ranges.append(allRanges[chNumber])
			labels.append('ch_' + str(ch))
			offsetVoltage.append(self.offsetVoltage[ch])
			scaling.append(self.scopeInput.scaling[chNumber])
		
		if self.format == 'MicPyVoltage':
			header = MicPyVoltage.generateMicPyVoltageHeader( \
				sampleRate = self.sampleRate, \
				x0 = M.getApp().getTime(), \
				scaled = self.scaledAcquisition, \
				ranges = ranges, \
				offsetVoltage = offsetVoltage,\
				labels = labels)
		
			self.streamFile.write(header)
		elif self.format == 'HDF5':
			self.streamFile.setMetaData('sampleRate', self.sampleRate)
			self.streamFile.setMetaData('x0', M.getApp().getTime())
			self.streamFile.setMetaData('dataRanges', ranges)
			self.streamFile.setMetaData('offsetVoltage', offsetVoltage)
			self.streamFile.setMetaData('dataLabels', labels)
			self.streamFile.setMetaData('scaling', scaling)
		
	def stopStream(self):
		"""Stops streaming to file.
		
		This method only needs to be called, if the user wants to stop
		streaming before the given streaming time has elapsed. It
		switches off the 'streamToHD'-item in the todoOften-list and
		closes the streaming file in todoOnce."""
		
		self.switchOnTodoItems(['streamToHD'], False)
		if self.streamFile:
			self.todoOnce.append(self.streamFile.close)
		if self.controlWindow:
			window = self.controlWindow
			self.todoOnce.extend([ \
				lambda : window.setLoggingGauge(0.0), \
				lambda : window.updateLoggingStartStopButton(False)])
		self.todoOnce.append(self.streamPostProcessing)
		self.streaming = False
		i = 0
		while i<len(self.logdata):
			self.logdatei.write(self.logdata[i]+"\n")
			i = i+1
		self.logdatei.close()

	def _streamDataToFile(self):
		"""Writes current data to current streamFile.
		
		This method is meant to be placed in self.todoItems. Do not call
		it explicitly."""
		chNumbers = \
		 [self.getChannelNumber(ch) for ch in self.streamChannels]
		# transpose data, so that channels alternate (interleaved):
		
		if self.format == 'MicPyVoltage':
			data = self.data[chNumbers].transpose()
			if self.scaledAcquisition:
				data.astype(N.float32).tofile(self.streamFile)
			else:
				data.tofile(self.streamFile)
		elif self.format == 'HDF5':
			self.streamFile.appendData(self.data[chNumbers])
				
		self.numberOfStreamedDataSets += 1
		
		finished = float(self.numberOfStreamedDataSets) \
			/ self.numberOfDataSetsToStream
		
		if self.controlWindow:
			self.controlWindow.setLoggingGauge(finished)
		
		if self.numberOfStreamedDataSets >= \
			self.numberOfDataSetsToStream:
			self.stopStream()
	
	def synchronizedStream(self, name, time, device, \
		postProcessing = lambda : None, streamToWave = False):
		"""
		Append the triggering command to the todoOnce list of this
		ScopeManager!
		"""
		self.setTiming(finite = False)
		def post():
			self.scopeInput.stop()
			self.scopeInput.unsetTrigger()
			postProcessing()
		if self.controlWindow:
			channels = 'gui'
			format = 'MicPyVoltage'
			if self.controlWindow.loggingModeRadioBox.GetSelection() == 3:
				format = 'HDF5'
		else:
			channels = 'all'
		if streamToWave:
			self.streamToWave(name, time, channels, \
				postProcessing = post)
		else:
			self.startStream(name, time, channels, format = format, \
				postProcessing = post)
		# self.scopeInput is automatically stopped by setTiming,
		# however, if the overwrite-file-dialogue appears, the scopeManager
		# thread processes the setTiming command before the following
		# can take effect:
		self.todoOnce.extend([
			self.scopeInput.stop,
			lambda : self.scopeInput.synchronizeWithOutput(device),
			self.scopeInput.start])
	
	
	def _getData(self):
		"""Transfer data from the NIDAQ device to self.data
		
		This method retrieves data from the associated NIDAQ device and
		stores it to self.data. It is meant to be placed in the
		todoOften list. Do not call it explicitely."""
		
		expectedTime = self.numberOfSamples / \
		 float(self.scopeInput.sampleRate)
		
		#sleep(expectedTime / 2)
		
		try:
			if self.scaledAcquisition:
				self.data = \
					self.scopeInput.getScaledData(self.numberOfSamples, \
					timeout = 2 * expectedTime)
			else:
				self.data = \
					self.scopeInput.getRawData(self.numberOfSamples, \
					timeout = 2 * expectedTime)
			
			if self.scopeInput.finite:
				self.scopeInput.stop()
			
			else: # continuous acquisition:
				notYetRead = \
					self.scopeInput.getNumberOfAvailableSamples()
				
				bufferSize = self.scopeInput.numberOfSamples
				bufferFull = float(notYetRead) / bufferSize
				
				if self.controlWindow:
					self.controlWindow.setBufferGauge(bufferFull)
				else:
					Core.info('ScopeManager: buffer ' + \
						repr(bufferFull))
			
			self.acquisitionNumber += 1
		
		except EnvironmentError, error:
			self.errors.append(error)
			Core.warning('ScopeManager: Warning,' + \
				' could not acquire data.')
			self.scopeInput.stop()
	
	def getScaledData(self, data = None):
		"""Get scaled measurement data.
		
		Returns
		
		@param data: If None, the current self.data is used. It is also
		possible to pass any other unscaled data with the correct number
		of channels, this data will be scaled according to the current
		ranges.
		@type data: 2d-Numpy-array
		
		@return: Scaled data in volts.
		shape: (number of Channels, numberOfSamples)
		@rtype: 2d-Numpy-array"""
		if data == None:
			data = self.data
		
		if self.scaledAcquisition:
			return data
		else:
			return data * self.scopeInput.scaling.reshape(-1,1)
	
	def getAcquisitionNumber(self):
		return self.acquisitionNumber
	
	def getWaveData(self):
		
		dataLabels = ['ch' + repr(i) for i in self.channels]
		
		dt = 1.0 / self.sampleRate
		data = self.getScaledData()
		return Wave(data, dataLabels, [0], [dt], ['t(s)'])
	
	def startNewFile(self, time, channels='all', round=False,format = 'MicPyVoltage'):
		"""closes current streaming file and opens a new one with 
		increased part number. 
		--> Ending: _part_ + part number (3 digits)
		Overwriting of existing files is forced !!!
		
		@param time: time of new stream file in s
		@type time: Float
		
		@param channels: see scopeManager.startStream
		@param round: see scopeManager.startStream"""
		
		self.stopStream()
		name = self.streamFile.name.split('.')[0]
		if name[-9:-3]!='_part_' or name[-3:].isalpha()==True:
			name=name+'_part_000'
			
		filename= name[:-3]+ str(int(name[-3:])+1).zfill(3)
		self.todoOnce.append(lambda: self.startStream(filename,\
		time,channels=channels, round=round, forceOverwrite=True,format=format))
	
	def makeScatterPlot(self, xChannel, yChannel):
		"""Creates a 2D-scatter plot
		@param xChannel, yChannel: names of channels to plot.
		@type xChannel, yChannel: string
		"""
		channels = [xChannel, yChannel]
		
		if not hasattr(self, 'xyPlots'):
			self.xyPlots = {}
			self.insertTodoItem('updateScatterPlots', len(self.todoItems), lambda:None)
	
		title = xChannel + ' vs. ' + yChannel
		
		if self.xyPlots.has_key(title):
			Core.info('Scatter plot with selected channels already exists')
			return
		
		win = Wave1dPlotWindow((0,0), (300,300), title)
		win.setSelection(channels[1])
		win.setPlotStyle('scatter', 'red')
		win.plot.plots['plot0'][0].marker = 'dot'
		win.plot.plots['plot0'][0].marker_size = 1
		self.xyPlots[title] = {'window' : win, 'channels' : channels}
		self.updateScatterPlots()
	
	def deleteScatterPlot(self, title):
		if self.xyPlots.has_key(title):
			item = self.xyPlots.pop(title)
			item['window'].Close()
		if len(self.xyPlots) == 0:
			self.updateScatterPlots(False)
		
	def updateScatterPlots(self, on = True):
		self.setTodoItemFunction('updateScatterPlots', self._updateScatterPlots, on)
	
	def _updateScatterPlots(self):
		data = self.displayData
		labels = ['ch_' + str(ch) for ch in self.channels]
		dt = self.downsampling / self.sampleRate
		wave = Wave.Wave(data, labels, [0], [dt], ['t'], copy = False)
	
		for item in self.xyPlots.values():
			ch = item['channels']
			win = item['window']
			win.setWave(wave, xDataSelection = ch[0])
			win.update()
	
	def setScatterPlotXRange(self, title, xMin = False, xMax = False):
		item = self.xyPlots.get(title)
		if not xMin:							## compatibility reasons with gui
			xMin = item['window'].getXRange()[0]
		if not xMax:
			xMax = item['window'].getXRange()[1]
			
		item['window'].setXRange(xMin, xMax)
	
	def setScatterPlotYRange(self, title, yMin = False, yMax = False):
		item = self.xyPlots.get(title)
		if not yMin:							## compatibility reasons with gui
			yMin = item['window'].getYRange()[0]
		if not yMax:
			yMax = item['window'].getYRange()[1]

		item['window'].setYRange(yMin, yMax)
		
	
	'''
	The following methods are for controlling StiffnessPlots for given Channels
	implemented 12.2.2014 by leo
	'''	
	
	def makeStiffnessPlot(self, channels=[0,1,2], temperature = 30, gamma = 9.425/10**9, calcgamma = True, slower = 1, modus = 0):
		"""
		Creates a Plot showing the stiffness of trajectory for given channel. 
		
		@param channels: selection of channels to be picked out of self.data.
		@type channels: array of integers
		
		@param expectedtau: expected time in ms of autocorrelation for each channel, needed for proper fitlength
		@param expectedtau: array of floarts
		
		@param slower: defines how often with respect to data acquirement the calculation of 
		stiffness is triggered.
		@type slower: integer
		
		@param gamma: value of gamma in case gamma should not be calculated, units should be Ns/m, default value according to stokes
		with bead radius 500 nm in water at 20 degree celsius
		@param gamma: float
		
		@param calcgamma: defines if gamma gets calculated or default should be used
		@param calcgamma: bool
		"""
		if not hasattr(self, 'StiffnessPlots'):
			self.StiffnessPlots = {}
			self.insertTodoItem('updateStiffnessPlot', len(self.todoItems), lambda:None)
			
		title = 'Kappas of channel '+str(channels)
		
		if self.StiffnessPlots.has_key(title):
			Core.info('StiffnessPlot for selected channels already exists')
			return
		
		if calcgamma:
			title2 = "Gammas of channel"+str(channels)
		self.calcgamma = calcgamma
		#self.alternative = alternative
		self.expectedtau = [0.0002, 0.0002, 0.0002]

		maxupdaterate = self.sampleRate/self.numberOfSamples
		updateRate = maxupdaterate/slower
		if updateRate > maxupdaterate:
			updateRate = maxupdaterate
		maxiterator = self.timeToDisplay*maxupdaterate
			
		self.gamma = [gamma, gamma, gamma] # in Ns/m
		if self.numberOfSamples>=2**16:
			self.fftsize = 2**16			
		elif self.numberOfSamples>=2**15:
			self.fftsize = 2**15		
		elif self.numberOfSamples>=2**14:
			self.fftsize = 2**14
		elif self.numberOfSamples>=2**13:
			self.fftsize = 2**13
		elif self.numberOfSamples>=2**12:
			self.fftsize = 2**12
		elif self.numberOfSamples<2**12:
			Core.info('Program refuses obedience. NumberOfSamples has at least to be 2**12 large')
			return
		self.fftsize = self.numberOfSamples
		self.y = N.zeros(self.fftsize)
		
		self.temperature = temperature+273.15 #in Kelvin
		
		#Core.info("UpdateRate: "+str(updateRate))
		#Core.info("self.timeToDisplay"+ str(self.timeToDisplay))
		
		win = chac.chacoPlotRGB(self.timeToDisplay, channels, 10**6, updateRate, (0,0), (500,500), title, 'Kappa in pN/um', 'Time in s')
		if calcgamma:
			win2 = chac.chacoPlotRGB(self.timeToDisplay, channels, 10**9, updateRate, (0,501), (500,500), title2, 'Gamma in E-3 pN / (um/s)', 'Time in s')
			win2.setTrueValues([gamma, gamma, gamma])
			self.StiffnessPlots[title] = {'window' : win, 'channels' : channels, 'iterator' : 0, 'maxiterator' : maxiterator, 'slower' : slower, "window2" : win2}
		else:
			self.StiffnessPlots[title] = {'window' : win, 'channels' : channels, 'iterator' : 0, 'maxiterator' : maxiterator, 'slower' : slower}
			
		self.updateStiffnessPlot(True, modus)
		
	def resetStiffnessPlot(self):
		win = self.StiffnessPlots.values()[0]['window']
		win.reset()				
		self.StiffnessPlots.values()[0]['iterator'] = 0
		if self.calcgamma:
			win2 = self.StiffnessPlots.values()[0]['window2']
			win2.reset()
		
	def deleteStiffnessPlot(self):
		'''
		Deletes the Stiffnessplot for given Channel
		@param yChannel: Number of the Channel for which the Stiffnessplot should be 
		deleted
		@type yChannel: Integer  
		'''
		if not hasattr(self, 'StiffnessPlots'):
			Core.info("No existing Stiffnessplot")
			return
		
		item = self.StiffnessPlots.popitem()
		item[1]['window'].Close()
		item[1]['window2'].Close()
		del self.StiffnessPlots
		#del self.timescaleforAC
		del self.fftsize
		#del self.lastTrueKappa
		#del self.fitsize
		del self.calcgamma
		self.removeTodoItem('updateStiffnessPlot')		
	
	def updateStiffnessPlot(self, on = True, modus = 0):
		'''
		This method is able to pause or (re)-start updating of stiffnessplots.
		Depending on the parameter continuous creates arrays for datatoplot and
		sets the corresponding function in todoItems. 
		@param on: pause updating defined by False, (re)-starting by True
		@type on: Boolean
		'''
		if modus == 1:
			self.setTodoItemFunction('updateStiffnessPlot', self._updateStiffnessPlot1, on)
		elif modus == 2:
			self.setTodoItemFunction('updateStiffnessPlot', self._updateStiffnessPlot2, on)
		elif modus == 0:
			self.setTodoItemFunction('updateStiffnessPlot', self._updateStiffnessPlot0, on)
		elif modus != 0 or modus != 1 or modus != 2:
			Core.info("Modus has to be an integer with values 0, 1 or 2")
		
			
	def _updateStiffnessPlot1(self):
		'''
		Kappa from Tau_0
		Gamma from Diffusioncoeffizient
		'''
		win = self.StiffnessPlots.values()[0]['window']				
		iterator = self.StiffnessPlots.values()[0]['iterator']
		maxiterator = self.StiffnessPlots.values()[0]['maxiterator']
		slower = self.StiffnessPlots.values()[0]['slower']
		if (iterator % slower) == 0:
			if self.calcgamma:
				win2 = self.StiffnessPlots.values()[0]['window2']	
			values = [self.gettingkappa1(0), self.gettingkappa1(1), self.gettingkappa1(2)]
			kappas = [values[0][0], values[1][0], values[2][0]]
			win.setDataPoint(kappas)			
			try:
				win.update()
			except:
				Core.info('Plottingerror occured: KappaPlot')
			
			if self.calcgamma:				
				gammas = [values[0][1], values[1][1], values[2][1]]#in Ns/m
				win2.setDataPoint(gammas)
				try:
					win2.update()
				except:
					Core.info('Plottingerror occured: GammaPlot')
		iterator = iterator+1		
		if iterator == maxiterator:
			iterator = 0
			kappas = win.getmean()
			if self.calcgamma:
				gammas = win2.getmean()
			else:
				gammas = self.gamma
			self.gamma = gammas
			self.expectedtau = gammas/kappas
		self.StiffnessPlots.values()[0]['iterator'] = iterator
		
	def _updateStiffnessPlot2(self):
		'''
		Kappa from Autocorrelation t=0
		Gamma from Tau_0
		'''
		win = self.StiffnessPlots.values()[0]['window']				
		iterator = self.StiffnessPlots.values()[0]['iterator']
		maxiterator = self.StiffnessPlots.values()[0]['maxiterator']
		slower = self.StiffnessPlots.values()[0]['slower']
		if (iterator % slower) == 0:
			if self.calcgamma:
				win2 = self.StiffnessPlots.values()[0]['window2']	
			values = [self.gettingkappa2(0), self.gettingkappa2(1), self.gettingkappa2(2)]
			kappas = [values[0][0], values[1][0], values[2][0]]
			win.setDataPoint(kappas)			
			try:
				win.update()
			except:
				Core.info('Plottingerror occured: KappaPlot')
			
			if self.calcgamma:				
				gammas = [values[0][1], values[1][1], values[2][1]]#in Ns/m
				win2.setDataPoint(gammas)
				try:
					win2.update()
				except:
					Core.info('Plottingerror occured: GammaPlot')
		iterator = iterator+1		
		if iterator == maxiterator:
			iterator = 0
			kappas = win.getmean()
			if self.calcgamma:
				gammas = win2.getmean()
			else:
				gammas = self.gamma
			self.gamma = gammas
			self.expectedtau = gammas/kappas
		self.StiffnessPlots.values()[0]['iterator'] = iterator
		
	def _updateStiffnessPlot0(self):
		'''
		Kappa from Autocorrelation t=0
		Gamma from Diffusioncoeffizient		
		'''
		win = self.StiffnessPlots.values()[0]['window']				
		iterator = self.StiffnessPlots.values()[0]['iterator']
		maxiterator = self.StiffnessPlots.values()[0]['maxiterator']
		slower = self.StiffnessPlots.values()[0]['slower']
		if (iterator % slower) == 0:			
			values = [self.gettingkappa0(0), self.gettingkappa0(1), self.gettingkappa0(2)]
			kappas = [values[0][0], values[1][0], values[2][0]]
			lastkappas = win.lastTrueValues()
			win.setDataPoint(kappas)			
			try:
				win.update()
			except:
				Core.info('Plottingerror occured: KappaPlot')
			lastgammas = self.gamma
			if self.calcgamma:
				win2 = self.StiffnessPlots.values()[0]['window2']			
				gammas = [values[0][1], values[1][1], values[2][1]]#in Ns/m
				self.gamma = gammas
				lastgammas = win2.lastTrueValues()
				win2.setDataPoint(gammas)
				try:
					win2.update()
				except:
					Core.info('Plottingerror occured: GammaPlot')
			#Core.info("lastgammas:"+str(lastgammas))
			#Core.info("Lastkappas:"+str(lastkappas))
			self.expectedtau = lastgammas/lastkappas
			#Core.info("Taus: "+str(self.expectedtau))
		iterator = iterator+1
		if iterator == maxiterator:
			iterator = 0
			#Core.info("Kappa: "+str(win.getmean()))
			#Core.info("Std: "+str(win.getstd()))
			if self.calcgamma:
				gammas = win2.getmean()
				tau = gammas/win.getmean()
				#self.expectedtau = tau
				#Core.info("Taus: "+str(tau))
			else:
				gammas = self.gamma
			#self.gamma = gammas
				#Core.info("Gammas: "+str(win2.getmean()))
		self.StiffnessPlots.values()[0]['iterator'] = iterator	
	
	def gettingkappa1(self, channel):		
		#calculation of autocorrelation of given trajectory via FFT's (scipy)		
		self.y = N.resize(self.data[channel], [1, self.fftsize])[0]		
		self.y = self.y-N.mean(self.y)
		
		psd = N.fft.fftn(self.y)
		psd = N.absolute(psd)**2		
		acor = N.fft.ifftn(psd)	
		acor = N.absolute(acor)/(self.fftsize)					
		
		#calculation of fitsizes
		gamma = self.gamma[channel]
		if self.donecalibration:
			expectedtau = self.expectedtau[channel]
		else:
			expectedtau = 0.0002
		fitsize = int(expectedtau*self.sampleRate)
		if fitsize>len(acor):
			Core.info("Fitsize for Tau_0 is larger than timeinterval in numberofsamples. Maximal value choosen")
			fitsize = self.numberOfSamples
		if fitsize<3:
			Core.info("Fitsize for Tau_0 too small!")
			fitsize = 10
			
		
		#calculation of tau
		tforkappa = N.linspace(0.0, fitsize/self.sampleRate, fitsize)
		tredforkappa = tforkappa-N.mean(tforkappa)
		tmeanforkappa = N.mean(tredforkappa**2)
		logacor = N.log(acor)
		logacor = N.resize(logacor, [1, fitsize])[0]
		yred = logacor-N.mean(logacor)
		tau = -tmeanforkappa/N.mean(tredforkappa*yred) #in s		
		
		#calculation of gamma is wanted
		if self.calcgamma:
			gammafitsize = int(0.15*expectedtau*self.sampleRate)
			if gammafitsize<3:
				gammafitsize = 3
			tforgamma = N.linspace(0.0, float(gammafitsize)/self.sampleRate, gammafitsize)
			tredforgamma = tforgamma-N.mean(tforgamma)
			tmeanforgamma = N.mean(tredforgamma**2)
			linacor = N.resize(acor, [1, gammafitsize])[0]			
			yred = linacor-N.mean(linacor)			
			diffcoeff = -N.mean(tredforgamma*yred)/tmeanforgamma
			gamma = self.kB*self.temperature/diffcoeff*self.calibration[channel]**2 # in Ns/m			
		
		kappa = gamma/tau # in pN/um
		results = [kappa, gamma, tau]
		return results
	
	def gettingkappa0(self, channel):
		#calculation of autocorrelation of given trajectory via FFT's (scipy)		
		self.y = N.resize(self.data[channel], [1, self.fftsize])[0]		
		self.y = self.y-N.mean(self.y)
		
		psd = N.fft.fftn(self.y)
		psd = N.absolute(psd)**2		
		acor = N.fft.ifftn(psd)	
		acor = N.absolute(acor)/(self.fftsize)
		
		kappa = self.kB*self.temperature/acor[0]*self.calibration[channel]**2		
		
		#calculation of gamma
		gamma = self.gamma[channel]
		if self.donecalibration:
			expectedtau = self.expectedtau[channel]
		else:
			expectedtau = 0.0002
		if self.calcgamma:
			gammafitsize = int(0.15*expectedtau*float(self.sampleRate))
			if gammafitsize<3:
				gammafitsize = 3
			tforgamma = N.linspace(0.0, float(gammafitsize)/float(self.sampleRate), gammafitsize)
			tredforgamma = tforgamma-N.mean(tforgamma)
			tmeanforgamma = N.mean(tredforgamma**2)
			linacor = N.resize(acor, [1, gammafitsize])[0]			
			yred = linacor-N.mean(linacor)			
			diffcoeff = -N.mean(tredforgamma*yred)/tmeanforgamma
			gamma = self.kB*self.temperature/diffcoeff # in Ns/m

		gamma = gamma*self.calibration[channel]**2 # in nNs/m
		tau = gamma/kappa # dummy value
		results = [kappa, gamma, tau]
		return results
	
	def gettingkappa2(self, channel):
		#calculation of autocorrelation of given trajectory via FFT's (scipy)		
		self.y = N.resize(self.data[channel], [1, self.fftsize])[0]		
		self.y = self.y-N.mean(self.y)
		
		psd = N.fft.fftn(self.y)
		psd = N.absolute(psd)**2		
		acor = N.fft.ifftn(psd)	
		acor = N.absolute(acor)/(self.fftsize)
		
		kappa = self.kB*self.temperature/acor[0]*self.calibration[channel]**2		
		
		#calculation of gamma
		gamma = self.gamma[channel]
		if self.donecalibration:
			expectedtau = self.expectedtau[channel]
		else:
			expectedtau = 0.0002
		if self.calcgamma:
			gammafitsize = int(expectedtau*float(self.sampleRate))
			if gammafitsize<3:
				gammafitsize = 3
			tforgamma = N.linspace(0.0, float(gammafitsize)/float(self.sampleRate), gammafitsize)
			tredforgamma = tforgamma-N.mean(tforgamma)
			tmeanforgamma = N.mean(tredforgamma**2)
			linacor = N.resize(acor, [1, gammafitsize])[0]
			logacor = N.log(linacor)		
			yred = logacor-N.mean(logacor)
			tau = -tmeanforgamma/N.mean(tredforgamma*yred) #in s
			gamma = kappa*tau

		#gamma = gamma#*self.calibration[channel]**2 # in nNs/m
		tau = gamma/kappa # dummy value
		results = [kappa, gamma, tau]
		return results
	
	def setStagePositioner(self, positioner):
		'''keine ahung was das hier soll'''
		self.cpositioner = positioner
	
	def trapCalibration(self, channels = [0,1,2], expectedtau = [0.0004, 0.0004, 0.0004], numberOfDatapackeges = 1, fdrive = 32.0, amplitude = 10.0):
		self.cexpectedtau = expectedtau
		self.cchannels = channels
		self.cdata = N.empty([len(channels), numberOfDatapackeges], dtype=array)
		self.ci = 0
		self.cimax = numberOfDatapackeges
		self.insertTodoItem('trapcalibration', len(self.todoItems), lambda:None)
		self.setTodoItemFunction('trapcalibration', self._calibration, True)
	
	def _calibration(self):
		i = 0
		while i<len(self.cchannels):
			self.cdata[i][self.ci] = N.array(self.getPSD(self.data[self.cchannels[i]]))
			
			i = i+1
		self.ci = self.ci+1
		if self.ci == self.cimax:
			i = 0
			while i<len(self.cchannels):
				k = 1
				a = self.cdata[i][0]
				while k<self.cimax:
					a = a+self.cdata[i][k]
					#N.append(a, self.getPSD(self.cdata[i][k]))
					k = k+1
				#Core.info("self.data CH:"+str(self.channels[i])+" = "+str(a))
				Core.info("laenge:"+str(len(a)))
				i=i+1
				if i == 3:
					self.setTodoItemFunction('trapcalibration', self._calibration, False)
					self.psd = a
					Core.info("Maximum at:"+str(self.getMaximum(a)))
					Core.info('Noise: '+str(self.getNoise(a)))
					#self.setTodoItemFunction('acquireNewData', self._getDummyData2, False)
					
			#Core.info("self.data: "+str(self.cdata))
			
			
		
	
	def interuptTrapCalibration(self):
		pass
	
	def getMaximum(self, data):
		i = 0
		ymax = 0
		xmax = 0
		while i<len(data):
			if data[i]>ymax:
				ymax = data[i]
				xmax = i
			i=i+1
		return [ymax, xmax]
	
	def getNoise(self, data):
		data = N.resize(data, [1, 10])[0]
		m = N.mean(data)
		return m
	
	def getPSD(self, data):#, fdrive, fcorner
		data = data-N.mean(data)		
		psd = N.fft.fftn(data)
		psd = N.absolute(psd)**2
		psd = N.resize(psd, [1, self.numberOfSamples/2])[0]
		return psd
		#tmax = self.cimax*self.numberOfSamples/self.sampleRate
		#tforpsd = N.linspace(0, tmax, self.cimax*self.numberOfSamples/2)
		#plt.subplot(2,1,1)
		#plt.plot(N.log(tforpsd), N.log(psd))
		#plt.yscale('log')
		#plt.xscale('log')
		#plt.show()
		#self.r = [tforpsd, psd]
		
	def getTau(self, channel, expectedtau):
		y = self.data[channel]-N.mean(self.data[channel])		
		psd = N.fft.fftn(y)
		psd = N.absolute(psd)**2		
		acor = N.fft.ifftn(psd)	
		acor = N.absolute(acor)/(self.numberOfSamples)
		fitsize = int(expectedtau*self.sampleRate)
		tforkappa = N.linspace(0.0, fitsize/self.sampleRate, fitsize)
		tredforkappa = tforkappa-N.mean(tforkappa)
		tmeanforkappa = N.mean(tredforkappa**2)
		logacor = N.log(acor)
		logacor = N.resize(logacor, [1, fitsize])[0]
		yred = logacor-N.mean(logacor)
		tau = -tmeanforkappa/N.mean(tredforkappa*yred) #in s
		return tau
		
	def passiveCalibration(self, channels=[0,1,2], numberofdatapackeges = 50, \
						gamma = 9.425/10**9, expectedtau = [0.0002, 0.0002, 0.0002], temperature = 310):
		'''
		Performs a passive Calibration of particle tracking device. This method is usefull in combination
		with plots of stiffness in order to obtain results in interpretable units.
		
		@param channels: defines for which channels calibration should be performed.
		@type channels: array of integers
		
		@param numberofdatapackeges: number of measurements to be averaged
		@type numberofdatapackeges: integer
		
		@param gamma: estimated gamma which is used to calculate kappa from measured tau
		@type gamma: float
		
		@param expectedtau: Sets an expectationvalue of tau for each channel to use an appropriate 
		datasize for fits
		@type expectedtau: array of floats
		
		@param temperature: Necessary to calculate calibration factor from thermal equilibrium equation. 
		Units have to be Kelvin.
		@type temperature: float		
		'''
		if 'performCalibration' in self.todoItems:
			Core.info('Calibration already running')
			return
		if hasattr(self, 'StiffnessPlots'):
			self.updateStiffnessPlot(False)
		else:
			self.fftsize = self.getOptimalFFTSize()
		self.cgamma = gamma
		self.cexpectedtau = N.ones(len(channels))*expectedtau
		Core.info("Expectedtau = "+str(self.cexpectedtau))
		self.cparam = temperature*self.kB			
		self.meanValues = N.zeros(len(channels))
		self.citerator = 0
		self.cmax = numberofdatapackeges
		self.cchannels = channels
		self.insertTodoItem('performCalibration', len(self.todoItems), lambda:None)
		self.setTodoItemFunction('performCalibration', self._passiveCalibration, True)
		expectedtime = numberofdatapackeges*self.numberOfSamples/self.sampleRate
		datasize = numberofdatapackeges*self.numberOfSamples
		Core.info('Calibration for channels '+str(channels)+' started.')
		Core.info('Using '+str(datasize)+' datapoints per channel which equal a timeinterval of '+str(expectedtime)+' s')
	
	def interruptCalibration(self):
		if not 'performCalibration' in self.todoItems: 
			Core.info('No Calibration running at the moment')
		else:
			#self.setTodoItemFunction('performCalibration', self._passiveCalibration, False)
			self.removeTodoItem('performCalibration')			
			del self.cgamma
			del self.cexpectedtau
			del self.cparam
			del self.meanValues
			del self.citerator
			del self.cmax
			del self.cchannels
			if hasattr(self, 'StiffnessPlots'):
				self.resetStiffnessPlot()
				self.updateStiffnessPlot(True, self.alternative)
			else:
				del self.fftsize
			Core.info('Calibration interrupted')			
		
	def _passiveCalibration(self):
		channels = self.cchannels
		newcalibration = self._acquirePassiveCalibration(channels)
		i = 0
		while i<len(channels):
			self.meanValues[i] = self.meanValues[i]+newcalibration[i]
			i = i+1
		self.citerator=self.citerator+1
		Core.info("Ping")
		if self.citerator==self.cmax:
			self.meanValues = self.meanValues/self.cmax
			i = 0
			while i<len(channels):
				if N.isnan(self.meanValues[i]):
					Core.info("CH"+str(channels[i])+": No value could be acquired, setting calibration to g = 1.0")
					self.meanValues[i] = 1.0
				self.calibration[channels[i]] = self.meanValues[i]
				i = i+1
			self.setTodoItemFunction('performCalibration', self._passiveCalibration, False)
			self.removeTodoItem('performCalibration')
			del self.cgamma
			del self.cexpectedtau
			del self.cparam
			del self.meanValues
			del self.citerator
			del self.cmax
			del self.cchannels
			if hasattr(self, 'StiffnessPlots'):
				self.resetStiffnessPlot()
				self.updateStiffnessPlot(True)
			else:
				del self.fftsize
			self.donecalibration = True
			Core.info('Calibration finished resulting in g_i = '+str(self.calibration)+' m/V')
	
	def _acquirePassiveCalibration(self, channels):
		calibration = N.zeros(len(channels))
		for i in channels:
			#calculation autocorrelation for given channels
			y = N.resize(self.data[i], [1, self.fftsize])[0]
			sigma = N.std(y)
			y = y-N.mean(y)		
			psd = N.fft.fftn(y)
			psd = N.absolute(psd)**2		
			acor = N.fft.ifftn(psd)	
			acor = N.absolute(acor)/(self.fftsize)
			logacor = N.log(acor)
			Core.info("Laenge acor = "+str(len(logacor)))
			
			fitsize = int(self.cexpectedtau[i]*self.sampleRate)	
			Core.info("Fitsize = "+str(fitsize))
			#calculation of tau
			tforkappa = N.linspace(0.0, self.cexpectedtau[i], fitsize)
			tredforkappa = tforkappa-N.mean(tforkappa)
			tmeanforkappa = N.mean(tredforkappa**2)
			logacor = N.resize(logacor, [1, fitsize])[0]
			yred = logacor-N.mean(logacor)
			self.cexpectedtau[i] = -tmeanforkappa/N.mean(tredforkappa*yred) #in s
			#calculation of calibration factor
			kappa = self.cgamma/self.cexpectedtau[i]			
			g = sigma/N.sqrt(self.cparam/kappa)
			calibration[i] = g
		return calibration
	
	def getOptimalFFTSize(self):
		'''
		Gives back the optimal size of datapackeges for FFTs used 
		in calibration and stiffness plots
		'''
		if self.numberOfSamples>=2**16:
			fftsize = 2**16			
		elif self.numberOfSamples>=2**15:
			fftsize = 2**15		
		elif self.numberOfSamples>=2**14:
			fftsize = 2**14
		elif self.numberOfSamples>=2**13:
			fftsize = 2**13
		elif self.numberOfSamples>=2**12:
			fftsize = 2**12
		elif self.numberOfSamples<2**12:
			Core.info('NumberOfSamples should be at least to be 2**12 \
						in order to guarantee sufficient precision')
			fftsize = self.numberOfSamples
		return fftsize
		
	
	def makeStdPlot(self, yChannel, continuous = False):
		"""
		Creates a Plot showing the std(self.data) for given channel over
		either timetodisplay or continuous. The continuous version causes some trouble
		because the dynamic array causes many cases of rescaling the plots and therefor 
		slows down the whole program
		
		@param yChannel: selection of channel to be picked out of self.data.
		@type yChannel: integer
		
		@param continuous: Defines wheter the timeaxis is over the timeinterval zero to
		timetodisplay or is enlarged continuously. This parameter can be changed later by
		calling self.toggleUpdateStiffnessPlot(self, on = True, continuous = False)
		@type continuous: Boolean
		"""
		if not hasattr(self, 'StdPlots'):
			self.StdPlots = {}
			self.insertTodoItem('updateStdPlots', len(self.todoItems), lambda:None)
		
		title = 'Std of channel'  + str(yChannel)
		
		if self.StdPlots.has_key(title):
			Core.info('StdPlot for selected channel already exists')
			return
		
		self.stdnesscontinuous = continuous
		stdtimedata = N.zeros(1)
		stdydata = N.zeros(1)
				
		channels = ['time', 'std of ch_'+str(yChannel), yChannel]
		win = Wave1dPlotWindow((0,0), (300,300), title)
		win.setSelection(channels[1])
		win.setPlotStyle('scatter', 'blue')
		win.plot.plots['plot0'][0].marker = 'dot'
		win.plot.plots['plot0'][0].marker_size = 1
		self.StdPlots[title] = {'window' : win, 'channels' : channels, \
									'xdata' : stdtimedata, 'ydata' : stdydata,
									'iterator' : 0}
		self.toggleUpdateStdPlot(True, continuous)
		self.setDisplayParameters(timeToDisplay = None, \
		downsampling = None, averaging = None, updateGUI = True)
		
	def deleteStdPlot(self, yChannel):
		'''
		Deletes the Stiffnessplot for given Channel
		@param yChannel: Number of the Channel for which the Stiffnessplot should be 
		deleted
		@type yChannel: Integer  
		'''
		title = 'Std of channel'  + str(yChannel)
		if self.StdPlots.has_key(title):
			item = self.StdPlots.pop(title)
			item['window'].Close()
			if len(self.StdPlots) == 0:
				self.toggleUpdateStdPlot(False, False)
		else: 
			Core.info("No existing plot for given channel")
		
	
	def toggleUpdateStdPlot(self, on = True, continuous = False):
		'''
		This method is able to pause or (re)-start updating of stiffnessplots.
		Depending on the parameter continuous creates arrays for datatoplot and
		sets the corresponding function in todoItems. 
		@param on: pause updating defined by False, (re)-starting by True
		@type on: Boolean
		
		@param continuous: Selection of timescale to plot. If set to true a dynamic
		array for data to plot is generated, which is quite slow. If set to false a static
		array for data is generated. The timescale is coupled to scopeWindows if started
		at same time
		@type continuous: Boolean
		'''
		self.stdcontinuous = continuous
		if not continuous:
			self.setTodoItemFunction('updateStdPlots', self._updateStdPlots, on)
			
		else:
			self.setTodoItemFunction('updateStdPlots', self._updateStdPlotscontinuous, on)
		
		self.stdtimestep = self.numberOfSamples/self.sampleRate	
		for item in self.StdPlots.values():
				item['xdata'] = N.arange(0, self.timeToDisplay, self.stdtimestep)
				numberofdatapoints = self.timeToDisplay/self.stdtimestep
				item['ydata'] = N.zeros(numberofdatapoints)
				item['iterator'] = 0
		
	def _updateStdPlots(self):
		for item in self.StdPlots.values():
			ch = item['channels']
			ch2 = [ch[0], ch[1]]
			win = item['window']
			stditerator = item['iterator']
			xdata = item['xdata']
			ydata = item['ydata']
			
			if stditerator == int(N.size(item['xdata'])):
				stditerator = 0
		
			ydata[stditerator] = N.std(self.data[ch[2]])*10**9#N.std(self.data[ch[2]])
			Core.info('Meanvalues of trajectory: '+str(ydata[stditerator]))
			stditerator = stditerator+1
			item['ydata'] = ydata
			item['iterator'] = stditerator	
			combinedarray = N.array([xdata, ydata])
			wave = Wave.Wave(combinedarray, ch2, [0], [1], ['t'], copy = False)
			win.setWave(wave, xDataSelection = ch[0])
			win.update()
		
	def _updateStdPlotscontinuous(self):
		for item in self.StdPlots.values():
			ch = item['channels']
			ch2 = [ch[0], ch[1]]
			win = item['window']
			stditerator = item['iterator']
			xdata = item['xdata']
			ydata = item['ydata']			
			
			if stditerator == int(N.size(item['xdata'])):
				numberofdatapoints = self.timeToDisplay/self.stdtimestep
				xnewmin = xdata[stditerator-1]+self.stiffnesstimestep
				xnewmax = xnewmin+self.timeToDisplay
				xdata = N.append(xdata, N.arange(xnewmin,xnewmax,self.stdtimestep))
				ydata = N.append(ydata, N.zeros(numberofdatapoints))
				
			ydata[stditerator] = N.std(self.data[ch[2]])			
			
			combinedarray = N.array([xdata, ydata])
			wave = Wave.Wave(combinedarray, ch2, [0], [1], ['t'], copy = False)
			win.setWave(wave, xDataSelection = ch[0])
			
			win.update()	
			
			stditerator = stditerator+1
			item['xdata'] = xdata
			item['ydata'] = ydata
			item['iterator'] = stditerator
			
	def startDetectionCheck(self):
		if 'checkLinearDefinitDetection' in self.todoItems: 
			Core.info("Detection already running")
			return
		else:
			self.insertTodoItem('checkLinearDefinitDetection', len(self.todoItems), lambda:None)
			self.setTodoItemFunction('checkLinearDefinitDetection', self._checkdetector, True)
			Core.info('Check of lin/definite detection started.')
			
	def stopDetectionCheck(self):
		if not 'checkLinearDefinitDetection' in self.todoItems:
			Core.info("Detection is not running")
			return
		else:
			self.setTodoItemFunction('checkLinearDefinitDetection', self._checkdetector, False)
			self.removeTodoItem('checkLinearDefinitDetection')
			Core.info('Check of lin/definite detection stopped')
			
	def setDetectorRange(self, channel, lmin, lmax, emin, emax):
		newvalues = [lmin, lmax, emin, emax, 1]
		i = 0
		while i<4:
			if newvalues[i] == 0.0:
				newvalues[4] = 0
			i = i+1
		if newvalues[4] == 0:
			Core.info("Invalid boundaries found")
		else:
			i = 0
			while i<5:
				self.detectionranges[channel][i] = newvalues[i]
				i = i+1
		
	def getMeanOfChannel(self, channel):
		return N.mean(self.data[channel])
	
	def _checkdetector(self):
		y = self.detectionranges
		#start = time()
		i = 0
		while i<len(self.channels):
			#tf = self.detectionranges[i][4]
			tf = y[i][4]
			if tf == 1:
				#frac = self._checkinterval(i, self.detectionranges[i][0], self.detectionranges[i][1])
				frac = self._checkinterval(i, y[i][0], y[i][1])
				if frac>10.0: 
					#frac = self._checkinterval(i, self.detectionranges[i][2], self.detectionranges[i][3])
					frac = self._checkinterval(i, y[i][2], y[i][3])
					if frac>10.0:
						self._feedback(i, 2)
					else:
						self._feedback(i, 1)
				else:
					self._feedback(i, 0)
			i = i+1
		#ende = time()
		#duration = ende-start
		#Core.info("Time needed: "+str(duration))
	
	def _feedback(self, channel, intKey):
		if intKey==0:
			#return
			message = 'CH:' +str(channel)+' works fine'
			Core.info(message)
		elif intKey==1:
			Core.info('CH:' +str(channel)+' exceeded linear detection range')
			if self.streaming:
				self.logdata.append(time()+': Exceeding linear detection range for CH:'+str(channel))
		elif intKey==2:
			Core.info('CH:' +str(channel)+' exceeded definite detection range')
			if self.streaming:
				self.logdata.append(time()+': Exceeding definit detection range for CH:'+str(channel))
		
	def _checkinterval(self, channel, bmin, bmax):
		y = N.array(self.data[channel])
		#z = y<bmin
		#z2 = y>bmax
		n = N.sum(y<bmin)		
		n = n+N.sum(y>bmax)
		frac = float(n)/float(self.numberOfSamples)*100.0		
		return frac
	
	def activeCalibration(self, positioner, channels = [0,1,2], fdrive = 100, amplitude = 100, fc = 400):
		'''
		This method performs an active calibration via a sinusoidal driven motion of the bead.
		
		@param channels: defines the channels which should be calibrated
		@type channels: array of integers
		
		@param fdrive: Frequency of sinusoidal movement of the laserpositioner. Attention must be paid, when choosing. The 
		choosen frequency times an integer has to match numberOfSamples/sampleRate of the positioner. Otherwise parts of the 
		waveform will be cut.
		@type fdrive: float in Hz
		
		@param amplitude: amplitude of sinusoidal waveform
		@type amplitude: float in nm
		
		@param positioner: Hands over the laser positioner for linking it to the scopemanager
		@type positioner: AnalogPositioner defined in MicPy/Positioners
		'''
		numberofwavepoints = positioner.numberOfSamples
		timestep = positioner.numberOfSamples/positioner.sampleRate
		periodspertimestep = fdrive*timestep 
		wave = N.linspace(0.0, 2.0*N.pi*float(periodspertimestep), numberofwavepoints)
		dummass = N.zeros(numberofwavepoints)
		self.activeCalibrationWave = N.sin(wave)/10**9*amplitude # in nm
		positioner.setWaveForm([self.activeCalibrationWave, dummass,dummass], True)
		
		self.activeCalibrationChannels = channels
		
		self.fftsize = self.getOptimalFFTSize()
		measurementtime = self.fftsize/self.sampleRate
		#maxfrequency = self.fftsize*self.sampleRate
		maxfrequency = self.sampleRate/2.0
		self.activeCalibrationX = N.log10(N.linspace(0.0, maxfrequency, self.fftsize/2))
		self.fsolution = 1/measurementtime
		
		self.maxpoint = int(1.2*fdrive/self.fsolution)+1
		
		self.wth = (amplitude/10.0**9)**2*0.5/(1+fc**2/fdrive**2)
		#plt.plot(wave)
		# hier todolistupdate
		self._acquireActiveCalibration(0)
		
	def _activeCalibration(self):
		pass
		#g[i] = self._acquireActiveCalibration(channel[i])
	
	def _acquireActiveCalibration(self, channel):		
		y = N.resize(self.data[channel], [1, self.fftsize])[0]
		y = y-N.mean(y)		
		psd = N.fft.fft(y)
		psd = N.absolute(psd)**2/(self.sampleRate*self.fftsize)*2.0
		#Core.info(str(len(psd)))
		psd = N.resize(psd, [1, self.fftsize/2])[0]
		#Core.info(str(len(psd)))
				
		#finding maximum 
		i = 0
		psdmax = 0.0
		while i<self.maxpoint:
			#Core.info("Psd at"+str(i)+" = "+str(psd[i]))
			if psd[i]>psdmax:
				psdmax = psd[i]
			i = i+1
		Core.info("PSDmax = "+str(psdmax))
		#finding averarge
		plat = N.split(psd, 4)[1]
		plateau = N.mean(plat)
		Core.info("PSDPlateau = "+str(plateau))
		peakheight = psdmax-plateau
		
		wex = peakheight*self.fsolution
		Core.info("Wex = "+str(wex))
		beta = N.sqrt(self.wth/wex)
		Core.info("Kalibrationskonstante = "+str(beta))
		#wth = 
		#psd = N.log(psd)
		plt.plot(self.activeCalibrationX, N.log10(psd))
		