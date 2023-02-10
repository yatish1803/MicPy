from MicroscopyPython.Core import info
from MicroscopyPython.wxGlade.Misc import WaveContextMenu
from MicroscopyPython.wxGlade.SharedDialogs import setupTodoItemsListCtrl
from _ScopeControlWindow import _ScopeControlWindow
import MicroscopyPython as M
import numpy as N
import wx


class ScopeControlWindow(_ScopeControlWindow):
	def __init__(self, scopeManager, pos=(-1,-1)):
		_ScopeControlWindow.__init__(self, \
			parent = M.getShell(), pos = pos)
		
		self.scopeManager = scopeManager
		self.scopeManager.controlWindow = self
		self.Show()
		
		self.measurementWavesListBox.Bind(wx.EVT_CHAR, \
			self.onMeasurementWavesListBoxChar)
		
		self.waveContextMenu = WaveContextMenu( \
			parent = self, \
			waveList = self.scopeManager.measurementWaves, \
			waveNameGetFunction = self.getSelectedMeasurementWaveName, \
			linePlot = True, save = True, writeTo1dStream = True, 
			saveHDF5 = True)
		
		self.measurementWavesListBox.Bind(wx.EVT_CONTEXT_MENU, \
			self.waveContextMenu.onWaveContextMenu)
		
		self.channelCheckBoxes = [
			self.streamChannelCheckBox0, \
			self.streamChannelCheckBox1, \
			self.streamChannelCheckBox2, \
			self.streamChannelCheckBox3, \
			self.streamChannelCheckBox4, \
			self.streamChannelCheckBox5, \
			self.streamChannelCheckBox6, \
			self.streamChannelCheckBox7, \
			self.streamChannelCheckBox8, \
			self.streamChannelCheckBox9]
		
		sizer = wx.BoxSizer(wx.HORIZONTAL)
		self.rangesPane.SetSizer(sizer)
	
		self.rangeLabels = []
		self.offsetLabels = []
		self.rangeSliders = []
		self.offsetSliders = []
		self.channelNames = []
		
		for ch in self.scopeManager.channels:
			channelBox = wx.StaticBox(self.rangesPane, \
				label = str(ch), style = wx.EXPAND)
			channelBoxSizer = wx.StaticBoxSizer(channelBox, \
				wx.VERTICAL | wx.EXPAND)
			
			subSizer = wx.FlexGridSizer(rows = 2, cols = 2)
			subSizer.AddGrowableRow(1)
			
			rangeLabel = wx.StaticText(self.rangesPane, label = 'range')
			offsetLabel = wx.StaticText(self.rangesPane, \
				label = '0.0')
			
			rangeSlider = wx.Slider(self.rangesPane, minValue = 0, \
				maxValue = len( \
				self.scopeManager.definitions.availableInputRanges) - 1, \
				size = (30, 130), style = wx.SL_VERTICAL | wx.SL_INVERSE)
			rangeSlider.Bind(wx.EVT_SLIDER, self.onRangeSlider)
			offsetSlider = wx.Slider(self.rangesPane, minValue = 0, \
				maxValue = 10, size = (30, 130), style = wx.SL_VERTICAL)
			offsetSlider.Disable()
			
			subSizer.AddMany([(rangeLabel,), (offsetLabel,), \
				(rangeSlider, 1), (offsetSlider, 0)])
			
			channelBoxSizer.Add(subSizer, 1, wx.EXPAND, 1)
						
			sizer.Add(channelBoxSizer, 1)
			
			self.offsetLabels.append(offsetLabel)
			self.rangeLabels.append(rangeLabel)
			self.rangeSliders.append(rangeSlider)
			self.offsetSliders.append(offsetSlider)
			
			self.channelCheckBoxes[ch].Enable()
			self.channelCheckBoxes[ch].SetValue(True)
			
			self.channelNames.append('ch_' + str(ch))
			
		self.rangesPane.Layout()
		
		for i in range(len(self.scopeManager.channels)):
			self.setRange(i, self.scopeManager.ranges[i])
		
		setupTodoItemsListCtrl(self.todoItemsListCtrl)
		
		self.rebuildTodoItemsListCtrl()
		
		chList = [str(ch) for ch in self.scopeManager.channels]
		for box in [self.soundChannelComboBox, \
			self.triggerChannelComboBox]:
			box.SetItems(chList)
			box.SetSelection(0)
		
		self.scatterPlotxDataDropdownBox.AppendItems(self.channelNames)
		self.scatterPlotyDataDropdownBox.AppendItems(self.channelNames)
		

	def onStateChange(self, evt):
		newState = self.stateRadioBox.GetItemLabel( \
			self.stateRadioBox.GetSelection())
		self.scopeManager.setState(newState, \
			waitForStateReached = False, \
			updateGUI = False)
		info("scopeManager.setState('" + newState + \
			"')")
	
	def onUserSampleRate(self, evt):
		rate = float(self.sampleRateTextCtrl.GetLineText(0))
		self.setSampleRate(rate)
			
	def on1000SamplesPerSecond(self, evt):
		self.setSampleRate(1000.0)
		
	def on10kSamplesPerSecond(self, evt):
		self.setSampleRate(10000.0)
		
	def on100kSamplesPerSecond(self, evt):
		self.setSampleRate(100000.0)
		
	def on1MSamplesPerSecond(self, evt):
		self.setSampleRate(1000000.0)
	
	def setSampleRate(self, sampleRate):
		auto = [None, 'auto'] \
			[self.autoNumberOfSamplesCheckBox.Get3StateValue()]
		self.scopeManager.setTiming(sampleRate = sampleRate, \
			numberOfSamples = auto)
	
	def onAutoNumberOfSamples(self, evt):
		value = int(self.numberOfSamplesTextCtrl.GetLineText(0))
		
		numberOfSamples = [value, 'auto'] \
			[self.autoNumberOfSamplesCheckBox.Get3StateValue()]
		
		self.scopeManager.setTiming(numberOfSamples = numberOfSamples)
	
	def onNumberOfSamples(self, evt):
		self.autoNumberOfSamplesCheckBox.Set3StateValue(0)
		self.onAutoNumberOfSamples(None)
	
	def onTimingChange(self, evt):
		rateDict = {0 : 1000, 1 : 10000, 2 : 100000}
		rateIndex = self.sampleRateRadioBox.GetSelection()
		if rateIndex in (0, 1, 2):
			rate = rateDict[rateIndex]
		else:	# user defined sample rate
			rate = float(self.userSampleRateTextCtrl. \
				GetLineText(0))
		numberOfSamples = int(self.numberOfSamplesTextCtrl. \
			GetLineText(0))
		
		self.scopeManager.setTiming(rate, numberOfSamples, \
			finite = self.scopeManager.scopeInput.finite, \
			updateGUI = False)
		info('scopeManager.setTiming(' + str(rate) + \
			', ' + str(numberOfSamples) + ')')
	
	def onRangeSlider(self, evt):
		i = self.rangeSliders.index(evt.GetEventObject())
		ch = self.scopeManager.channels[i]
		value = self.rangeSliders[i].GetValue()
		range = \
		 self.scopeManager.definitions.availableInputRanges[value]
		
		self.setRange(i, range, setSlider = False)
		
		self.scopeManager.setRange(ch, range, updateGUI = False)
	
	def setRange(self, sliderNumber, range, setSlider = True):
		range = tuple(range)
		self.rangeLabels[sliderNumber].SetLabel( \
			'%.2f' % (range[1] - range[0]))
		if setSlider:
			index = self.scopeManager.definitions. \
			   availableInputRanges.index(range)
			self.rangeSliders[sliderNumber].SetValue(index)
	
	def onTriggerChange(self, evt):
		if self.triggerCheckBox.Get3StateValue() == 0:
			self.scopeManager.unsetTrigger( \
				updateGUI = False)
			info('scopeManager.unsetTrigger()')
			return
		# else:
		channel = int(self.triggerChannelComboBox.GetValue())
		level = float(self.triggerLevelTextCtrl.GetLineText(0))
		slope = self.triggerSlopeRadioBox.GetItemLabel( \
			self.triggerSlopeRadioBox.GetSelection())
		
		self.scopeManager.setTrigger(channel, level, slope, \
			updateGUI = False)
		info('scopeManager.setTrigger(' + str(channel) \
			+ ', ' + str(level) + ", '" + slope + \
			"')")
	
	def onSoundSwitch(self, evt):
		if self.soundCheckBox.Get3StateValue() == 0:
			self.scopeManager.switchOnTodoItems(['soundOutput'], False)
			return
		
		channel = int(self.soundChannelComboBox.GetStringSelection())
		lowValue = float(self.soundLowValueTextCtrl.GetValue())
		range = float(self.soundRangeTextCtrl.GetValue())
		duration = 1e-3 * float(self.soundDurationTextCtrl.GetValue())
		
		self.scopeManager.soundSettings['channel'] = channel
		self.scopeManager.soundSettings['lowValue'] = lowValue
		self.scopeManager.soundSettings['range'] = range
		self.scopeManager.soundSettings['duration'] = duration
		self.scopeManager.switchOnTodoItems(['soundOutput'])
	
#	def onSingleMeasurement(self, evt):
#		rate = int(self.singleAcquisitionRateTextCtrl.GetLineText(0))
#		time = float(self.singleAcquisitionTimeTextCtrl.GetLineText(0))
#		time = float(self.singleAcquisitionTimeTextCtrl.GetLineText(0))
#		name = self.singleAcquisitionNameTextCtrl. \
#			GetLineText(0).encode('ascii')
#		
#		ranges = self.scopeManager.scopeInput.ranges
#		
#		self.scopeManager.performSingleMeasurement(ranges, time, rate, name)
	
	def getSelectedMeasurementWaveName(self):
		id = self.measurementWavesListBox.GetSelection()
		if id == -1:
			return None
		
		description = self.measurementWavesListBox.GetString(id)
		measurementWaveName = description.split(':')[0]
		
		return measurementWaveName

	def updateMeasurementWavesListBox(self):
		self.measurementWavesListBox.Clear()
		
		names = self.scopeManager.measurementWaves.keys()
		names.sort()
		
		for name in names:
			wave = self.scopeManager.measurementWaves[name]
			description = name + ': '
			description += 'number of samples ' + str(wave.shape[0])
			description += ', sample rate ' + \
				str(N.round(1.0 / wave.dx[0], decimals = 10))
			
			self.measurementWavesListBox.Append(description)
	
	def onMeasurementWavesListBoxChar(self, evt):
		name = self.getSelectedMeasurementWaveName()
		if name:
			self.scopeManager.measurementWaves.pop(name)
			self.updateMeasurementWavesListBox()
	
	def getSelectedLoggingChannels(self):
		channels = []
		for ch in range(len(self.channelCheckBoxes)):
			if self.channelCheckBoxes[ch].GetValue():
				channels.append(ch)
		return channels

	def onStartStopLogging(self, evt):
		start = u'start' == self.loggingStartStopButton.GetLabel()

		time = float(self.loggingTimeTextCtrl.GetValue())
		name = self.loggingNameTextCtrl.GetValue()

		mode = self.loggingModeRadioBox.GetStringSelection()
		
		if mode == u'single' and start:
			ranges = self.scopeManager.scopeInput.ranges
			sampleRate = float(self.loggingSampleRateTextCtrl.GetValue())
			self.scopeManager.performSingleMeasurement(ranges, time, \
																	sampleRate, name)
			self.scopeManager.todoOnce.append(lambda : \
				self.updateLoggingStartStopButton(False))

		elif mode == u'streamToWave':
			if start:
				self.scopeManager.streamToWave(name, time, \
														channels = 'gui')
			else:
				self.scopeManager.stopStreamToWave()

		elif mode == u'streamToMPV':
			if start:
				self.scopeManager.startStream(name, time, \
													channels = 'gui')
			else:
				self.scopeManager.stopStream()
		
		elif mode == u'streamToHDF5':
			if start:
				self.scopeManager.startStream(name, time, \
					channels = 'gui', format = 'HDF5')
			else:
				self.scopeManager.stopStream()
		
		self.updateLoggingStartStopButton(start)

	def onLoggingModeChange(self, evt):
		mode = self.loggingModeRadioBox.GetStringSelection()
		if mode == u'single':
			self.loggingSampleRateTextCtrl.Enable()
		else:
			self.setLoggingSampleRateToCurrent()
	
	def setLoggingSampleRateToCurrent(self):
		text = "%.6g" % self.scopeManager.sampleRate
		self.loggingSampleRateTextCtrl.SetValue(text)
		self.loggingSampleRateTextCtrl.Disable()
			
	def updateLoggingStartStopButton(self, start = True):
		if start:
			self.loggingStartStopButton.SetLabel(u'stop')
			self.loggingModeRadioBox.Disable()
		else:
			self.loggingStartStopButton.SetLabel(u'start')
			self.loggingModeRadioBox.Enable()
		self.loggingStartStopButton.SetValue(start)

	def updateStreamChannels(self, channels):
		for ch in self.scopeManager.channels:
			if ch in channels:
				self.channelCheckBoxes[ch].Set3StateValue(1)
			else:
				self.channelCheckBoxes[ch].Set3StateValue(0)

	def onModeChange(self, evt):
		newMode = self.modeRadioBox.GetItemLabel( \
			self.modeRadioBox.GetSelection())
		
		sampleRate = self.scopeManager.scopeInput.sampleRate
		numberOfSamples = self.scopeManager.numberOfSamples	
		
		if newMode == 'finite':
			self.scopeManager.setTiming(sampleRate, numberOfSamples, \
				finite = True, updateGUI = False)
		elif newMode == 'continuous':
			self.scopeManager.setTiming(sampleRate, numberOfSamples, \
				finite = False, updateGUI = False)

	def setLoggingGauge(self, value):
		"""
		
		value: float between 0.0 and 1.0"""
		self.loggingProgressGauge.SetValue(int(value * 100))
	
	def setBufferGauge(self, value):
		"""
		value: float between 0.0 and 1.0"""
		value = int(value * 100)
		self.bufferGauge.SetValue(value)
		self.bufferGauge2.SetValue(value)
	
	def onChangeDisplayParameters(self, evt):
		timeToDisplay = float(self.displayTimeTextCtrl.GetLineText(0))
		
		if evt.GetEventObject() == self.displayTimeTextCtrl:
			downsampling = \
			   self.scopeManager.getAutoDownsampling(timeToDisplay)
		else:
			downsampling = int(self.downsamplingTextCtrl.GetLineText(0))
		
		averaging = float(self.averagingTextCtrl.GetLineText(0))
		
		# set updatedGUI = True to correct wrongly entered values, e.g.
		# downsampling = 0
		self.scopeManager.setDisplayParameters(timeToDisplay, \
			downsampling, averaging, updateGUI = True)
		
	def onScaledRadioButton(self,evt):
		self.scopeManager.switchOnScaledAcquisition(\
			on = self.scaledAquisitionButton.GetValue())
		
	def updateDisplayParameters(self):
		self.displayTimeTextCtrl.Clear()
		self.displayTimeTextCtrl.write(str(N.round( \
			self.scopeManager.timeToDisplay, decimals = 4)))
		
		self.downsamplingTextCtrl.Clear()
		self.downsamplingTextCtrl.write(str( \
			self.scopeManager.downsampling))
		
		self.averagingTextCtrl.Clear()
		self.averagingTextCtrl.write(str(N.round( \
			self.scopeManager.displayAveraging, decimals = 2)))
		self.scaledAquisitionButton.SetValue(self.scopeManager.scaledAcquisition)
	
	def rebuildTodoItemsListCtrl(self):
		self.todoItemsListCtrl.ClearAll()
		for i, item, image in self.scopeManager.iterTodoOftenList():
			self.todoItemsListCtrl.InsertStringItem(i, item, image)
	
	def update(self, *args):
		"""Updates the parts of the GUI specified in *args. """
		if 'todoItemListCtrl' in args or not args:
			self.rebuildTodoItemsListCtrl()

	def onScatterPlotMakeButton(self, event):
		xChannel = self.scatterPlotxDataDropdownBox.GetSelection()
		yChannel = self.scatterPlotyDataDropdownBox.GetSelection()
		title = self.channelNames[xChannel] + ' vs. ' + self.channelNames[yChannel]
		
		self.scopeManager.makeScatterPlot( \
			self.channelNames[xChannel], self.channelNames[yChannel])
		
		self.scatterPlotPlotList.Append(title)
		
	def onScatterPlotDeleteButton(self, event):
		title =  self.scatterPlotPlotList.GetStringSelection()
		item = self.scatterPlotPlotList.GetSelection()
		
		self.scopeManager.deleteScatterPlot(title)
		self.scatterPlotPlotList.Delete(item)
	
	def onScatterPlotScaling(self, event):
		values = [self.scatterPlotxScalingMinTextCtrl.GetValue(), \
			self.scatterPlotxScalingMaxTextCtrl.GetValue(), \
			self.scatterPlotyScalingMinTextCtrl.GetValue(), \
			self.scatterPlotyScalingMaxTextCtrl.GetValue()]

		for item, pos in zip(values, range(len(values))):
			if item:
				values[pos] = float(item)		## item is a string sos far
			else:
				values[pos] = False				## item is an empty string

		title =  self.scatterPlotPlotList.GetStringSelection()

		self.scopeManager.setScatterPlotXRange(title, xMin = values[0], xMax = values[1])
		self.scopeManager.setScatterPlotYRange(title, yMin = values[2], yMax = values[3])