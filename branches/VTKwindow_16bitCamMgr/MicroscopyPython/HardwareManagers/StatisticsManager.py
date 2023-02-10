#===============================================================================
# ***** StatisticsManager.py *****
#===============================================================================

from HardwareManager import HardwareManager
from MicroscopyPython.Core import info
from MicroscopyPython.DataStructures import Wave
from time import sleep
import Theory
import numpy as N


class StatisticsManager(HardwareManager):
	"""Display live-histograms and -spectra.
	
	This class can be used to collect data from a L{ScopeManager} and
	compute statistics from them and display plots of the statistics
	online.
	
	The StatisticsManager is a HardwareManager. This way it runs in
	its own thread and does not influence the performance of the
	scopeManager too much."""
	
	def __init__(self, scopeManager, longTerm):
		"""
		@param scopeManager: This object will be used to receive data
		from.
		@type scopeManager: L{ScopeManager}
		
		@param longTerm: Time in seconds for long term statistics.
		@type longTerm: Float"""
		
		HardwareManager.__init__(self)
		self.controlWindow = None
		
		self.scopeManager = scopeManager
		self.scaling = N.ones(len(self.scopeManager.channels))
		
		self.todoOften = [ \
			'getData',
			'generateScalarStatistics',
			'displayScalarStatistics',
			'generateHistograms2d', 
			'displayHistograms2d', 
			'generateSpectra', 
			'displaySpectra']
		
		self.todoItems = {
			'getData' : [self._getData, True],
			'generateScalarStatistics' : \
				[self._generateScalarStatistics, False],
			'displayScalarStatistics' : \
				[self._displayScalarStatistics, False],
			'generateHistograms2d' : [self._generateHistograms2d, False],
			'displayHistograms2d' : [self._displayHistograms2d, False],
			'generateSpectra' : [self._generateSpectra, False],
			'displaySpectra' : [self._displaySpectra, False]}
		
		# recentData will store a Wave object of the most recently
		# received data chunk
		self.recentData = None
		
		# longTermData will store a Wave object that contains a
		# collection of the data of several recentData objects. The
		# length of longTermData is given by longTerm (in seconds).
		self.longTermData = None
		self.setLongTerm(longTerm)
		
		# The newLongTermData flag is used to tell the _generateSpectra
		# and _displaySpectra method that enough recentData has been
		# collected to fill the longTermData. It will be set and unset
		# by the _getData method.
		self.newLongTermData = False
		
		# The acquisition number is used to synchronize with the
		# scopeManager. Only if the scopeManager's acquisitionNumber
		# differs from this one, the data is new.
		self.acquisitionNumber = -1
		
		# The histogramSetups2d dictionary stores information on the
		# 2d histograms to generate, as well as the histograms
		# themselves.
		self.histogramSetups2d = {}
			
		# While there are different histogram setups possible, there is
		# only one set of parameters for powerspectra. These are the
		# default values.
		self._setPsdParams(nFFT = 1024, averaging = 0.0)
		
		# The psdWindows list stores the plot windows for the
		# live spectra.
		self.psdWindows = []
	
	def setState(self, state, waitForStateReached = False, \
	  updateGUI = True):
		HardwareManager.setState(self, state, \
			waitForStateReached)
		if updateGUI and self.controlWindow:
			stateDict = {'on' : 0, 'off' : 1}
			self.controlWindow.stateRadioBox. \
				SetSelection(stateDict[state])
	
	def setLongTerm(self, time, updateGUI = True):
		"""Set the time for long term statistics.
		
		@param time: Time to use for long term statistics like power
		spectra. Given in seconds.
		@type time: Float
		"""
		self.longTerm = time
		# set the timeStep to zero so that longTermData will be
		# initialized in _getData:
		self.timeStep = 0
		
		if self.controlWindow and updateGUI:
			text = '%.3g' % self.longTerm
			self.controlWindow.longTermTextCtrl.SetValue(text)
	
	def setHistogram2d(self, name, updateGUI = True, **kwargs):
		"""Set the parameters of a 2d histogram.
		
		@param name: The name of the histogram setup.
		@type name: String
		
		@param channels: The channels of the input data to use for the
		histogram.
		@type channels: 2 element list of integers
		
		@param bins: The number of bins for the histogram in both
		dimensions.
		@type bins: Integer
		
		@param ranges: The data ranges for the histogram.
		[[lower0, upper0], [lower1, upper1]]
		@type ranges: 2 element list of 2 element lists of floats
		
		@param averaging: The averaging coefficient for the histogram.
		Use 0.0 for no averaging. The new histogram data is computed
		by (averaging * oldData) + ((1.0 - averaging) * newData).
		@type averaging: Float
		
		@param window: The window to display a live representation of
		the histogram. Can be None for no display.
		@type window: L{Display.Chaco2dWindow}"""
	
		if not kwargs.has_key('channels'):
			kwargs['channels'] = \
				self.histogramSetups2d[name]['channels']
		
		if not kwargs.has_key('bins'):
			kwargs['bins'] = self.histogramSetups2d[name]['bins']
		
		if not kwargs.has_key('ranges'):
			kwargs['ranges'] = self.histogramSetups2d[name]['ranges']
		
		if not kwargs.has_key('averaging'):
			kwargs['averaging'] = \
				self.histogramSetups2d[name]['averaging']
		
		if not kwargs.has_key('window'):
			kwargs['window'] = \
				self.histogramSetups2d[name]['window']
		
		ranges = kwargs['ranges']
		assert ranges[0][0] <= ranges[0][1]
		assert ranges[1][0] <= ranges[1][1]
		
		self.todoOnce.append(lambda : \
			self._setHistogram2d(name, kwargs, updateGUI))
	
	def _setHistogram2d(self, name, setup, updateGUI):
		self.histogramSetups2d[name] = setup
		
		if updateGUI and self.controlWindow:
			self.controlWindow.updateHistogram2dParameters()
	
	def autoRangeHistogram2d(self, name, updateGUI = True):
		chs = self.histogramSetups2d[name]['channels']
		
		if not self.recentData:
			return
		
		#else:
		data, _ = Wave.waveGetData(self.recentData, chs[0])
		lower0, upper0 = data.min(), data.max()
		data, _ = Wave.waveGetData(self.recentData, chs[1])
		lower1, upper1 = data.min(), data.max()
		self.setHistogram2d(name, updateGUI = updateGUI, \
			ranges = [[lower0, upper0],[lower1, upper1]])
	
	def expandHistogramRanges2d(self, name, channel, updateGUI = True):
		newRanges = self.histogramSetups2d[name]['ranges']
		
		span = newRanges[channel][1] - newRanges[channel][0]
		
		newRanges[channel][0] -= span * 0.1
		newRanges[channel][1] += span * 0.1
		self.setHistogram2d(name, updateGUI = updateGUI, \
			ranges = newRanges)
	
	def centerHistogram2d(self, name, channel, updateGUI = True):
		"""
		@param channel: 0 or 1
		@type channel: Integer"""
		
		newRanges = self.histogramSetups2d[name]['ranges']
		selection = self.histogramSetups2d[name]['channels'][channel]
		data = Wave.waveGetData(self.recentData, selection)[0]
		mean = data.mean()
		
		span = newRanges[channel][1] - newRanges[channel][0]
		
		newRanges[channel][0] = mean - (span / 2.0)
		newRanges[channel][1] = mean + (span / 2.0)
		self.setHistogram2d(name, ranges = newRanges, \
			updateGUI = updateGUI)
		
	
	def setPsdParams(self, **kwargs):
		self.todoOnce.append(lambda: self._setPsdParams(**kwargs))
	
	def _setPsdParams(self, **kwargs):
		if not kwargs.has_key('nFFT'):
			kwargs['nFFT'] = self.psdSetup['nFFT']
		
		if not kwargs.has_key('averaging'):
			kwargs['averaging'] = self.psdSetup['averaging']
		
		if kwargs.has_key('updateGUI'):
			updateGUI = kwargs['updateGUI']
			kwargs.pop('updateGUI')
		else:
			updateGUI = True

		self.psdSetup = kwargs
		
		if self.controlWindow and updateGUI:
			self.controlWindow.updatePsdParams()
	
	def addPsdWindow(self, window):
		self.todoOnce.append(lambda : self._addPsdWindow(window))
	
	def _addPsdWindow(self, window):
		self.psdWindows.append(window)
		if self.psdSetup.has_key('spectrum'):
			window.setWave(self.psdSetup['spectrum'])
	
	def _getData(self):
		# wait until new data is available:
		while self.acquisitionNumber == \
			self.scopeManager.getAcquisitionNumber():
			# If state switching is desired, return even if scopeManager
			# has no data. This is necessary to allow state switching
			# while the scopeManager is 'off' or 'stop'-ed.
			if not self.nextState == 'on':
				return
			sleep(0.1)
		
		self.acquisitionNumber = self.scopeManager.getAcquisitionNumber()
		
		self.recentData = self.scopeManager.getWaveData()
		
		if not self.timeStep == self.recentData.dx[0]:
			# setup new longTermData
			self.timeStep = self.recentData.dx[0]
			
			numberOfChannels = len(self.recentData.dataLabels)
			numberOfSamples = int(self.longTerm / self.timeStep)
			
			data = N.zeros((numberOfChannels, numberOfSamples), \
				dtype = float)
			
			self.longTermData = Wave.Wave(data, self.recentData.dataLabels, \
				[0.0], [self.timeStep], self.recentData.coordinateLabels)
			
			self.longTermPosition = 0
			
			# Delete the spectrum. This is necessary, since the timing 
			# has changed.
			if self.psdSetup.has_key('spectrum'):
				self.psdSetup.pop('spectrum')
		
		indices = (self.longTermPosition + \
			N.arange(self.recentData.shape[0])) % \
			self.longTermData.shape[0]
		
		self.longTermData.data[:, indices] = self.recentData.data
		
		self.longTermPosition = (self.longTermPosition + \
			self.recentData.shape[0])
		
		if self.longTermPosition >= self.longTermData.shape[0]:
			self.longTermPosition -= self.longTermData.shape[0]
			self.newLongTermData = True
		else:
			self.newLongTermData = False

	def setScaling(self, scaling):
		"""Set the scaling for scalar statistics.
		
		This method sets the scaling for self.scaledMeans and
		self.scaledStds.
		
		@param scaling: self.scaledMeans = self.means * scaling
		@type scaling: numpy array, length must equal the number of
		channels."""
		
		assert len(scaling) == len(self.scopeManager.channels)
		self.scaling = scaling

	def _generateScalarStatistics(self):
		self.means = self.recentData.data.mean(1)
		self.covariance = N.cov(self.recentData.data)
		self.scaledMeans = self.means * self.scaling
		#self.scaledStds = self.stds * self.scaling
	
	def _displayScalarStatistics(self):
		if not self.controlWindow:
			return
		
		N.set_printoptions(2)
		
		output1 = ''
		
		for ch in range(len(self.means)):
			output1 += 'avg' + repr(self.scopeManager.channels[ch]) + \
			   ': ' + repr(N.round(self.means[ch], decimals = 5))[:6] + ' V\n'
		
		
		output1 += 'cov: \n' + repr(self.covariance)[6:-1] + '\n'
#			output2 += 'avg' + repr(ch) + ': ' + repr(N.round( \
#				1e6 * self.scaledMeans[ch], decimals = 5))[:6] + ' um\n'
#			output2 += 'std' + repr(ch) + ': ' + repr(N.round( \
#				1e6 * self.scaledStds[ch], decimals = 5))[:6] + ' um\n'
		
		self.controlWindow.scalarTextCtrl.SetLabel(output1)
		#self.controlWindow.scaledScalarTextCtrl.SetLabel(output2)
		
	def _generateHistograms2d(self):
		for setup in self.histogramSetups2d.values():
			hist = Theory.waveHistogram(self.recentData, \
				selection = setup['channels'], \
				bins = setup['bins'], \
				ranges = setup['ranges'])
			
			if not N.isfinite(hist.data).all():
				hist.data = N.zeros_like(hist.data)
			
			if setup.has_key('histogram'):
				# settings have not been changed since last histogram
				# computation -> use averaging
				oldData = setup['histogram'].data
				newData = hist.data
				
				setup['histogram'].data = \
					setup['averaging'] * oldData + \
					(1.0 - setup['averaging']) * newData
			
			else:
				# settings have changed because 'histogram' is not
				# defined -> start new histogram
				#hist.data *= (1.0 - setup['averaging'])
				setup['histogram'] = hist
				if setup['window']:
					setup['window'].setWave(hist)
				

	def _displayHistograms2d(self):
		for setup in self.histogramSetups2d.values():
			if setup['window']:
				setup['window'].update()

	def _generateSpectra(self):
		if not self.newLongTermData:
			return
		
		#else:
		spectrum = Theory.wavePsd(self.longTermData, \
			self.psdSetup['nFFT'], self.longTermData.dataLabels)
		
		if self.psdSetup.has_key('spectrum'):
			# settings have not been changed since last spectrum
			# computation -> use averaging
			oldData = self.psdSetup['spectrum'].data
			newData = spectrum.data
			
			self.psdSetup['spectrum'].data = \
				self.psdSetup['averaging'] * oldData + \
				(1.0 - self.psdSetup['averaging']) * newData
		else:
			# settings have changed ('spectrum' not defined)
			# -> start new spectrum
			info('new spectrum')
			self.psdSetup['spectrum'] = spectrum
			for window in self.psdWindows:
				window.setWave(self.psdSetup['spectrum'])
	
	def _displaySpectra(self):
		if not self.newLongTermData:
			return
		
		for window in self.psdWindows:
			window.update()
