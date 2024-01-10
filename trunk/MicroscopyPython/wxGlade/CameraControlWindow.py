from MicroscopyPython.Core import info
from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.Displays.Chaco import Wave1dPlotWindow
from MicroscopyPython.wxGlade.Misc import WaveContextMenu
from SharedDialogs import setupTodoItemsListCtrl
from _CameraControlWindow import _CameraControlWindow
import MicroscopyPython.CoordinateTransforms as cct #camera coordinate transforms
import MicroscopyPython as M
import numpy as N
import wx.lib.newevent

from MicroscopyPython import Settings
from MicroscopyPython import NIDAQmx

(UpdateGuiEvent, EVT_UPDATE_GUI) = wx.lib.newevent.NewEvent()

class CameraControlWindow(_CameraControlWindow):
	
	def __init__(self, cameraManager, pos=(-1,-1), title = None):
		_CameraControlWindow.__init__(self, \
			parent = M.getShell(), pos = pos)
		self.cameraManager = cameraManager
		self.cameraManager.controlWindow = self
		
		self.Bind(EVT_UPDATE_GUI, self.OnUpdate)
		
		# make sure that the ListBoxes receives char events so
		# that the delete-button works:
		listBoxes = [self.regionsListBox, \
					self.singleAcquisitionListBox, \
					self.movieListBox]
		for box in listBoxes:
			box.Bind(wx.EVT_CHAR, self.onChar)
			
		if title:
			self.SetTitle(title)
		self.Show()
		
		self.regionStartTextCtrls = [
			self.startXTextCtrl,
			self.startYTextCtrl,
			self.startZTextCtrl]
		
		self.regionStopTextCtrls = [
			self.stopXTextCtrl,
			self.stopYTextCtrl,
			self.stopZTextCtrl]
		
		self.regionStepTextCtrls = [
			self.stepXTextCtrl,
			self.stepYTextCtrl,
			self.stepZTextCtrl]
		
		self.linescanStartTextCtrls = [
		 self.linescanStartXTextCtrl,
	 	 self.linescanStartYTextCtrl]
		
		self.linescanStopTextCtrls = [
		 self.linescanStopXTextCtrl,
		 self.linescanStopYTextCtrl]
		
		self.movieContextMenu = WaveContextMenu( \
			parent = self, \
			waveList = self.cameraManager.movies, \
			waveNameGetFunction = self.getSelectedMovieName, \
			writeToTifs = True, writeToAvi = True, save = True, \
			waveSlice = True)
		
		self.movieListBox.Bind(wx.EVT_CONTEXT_MENU, \
			self.movieContextMenu.onWaveContextMenu)
		
		self.timelineContextMenu = WaveContextMenu( \
			parent = self,
			waveList = self.cameraManager.timelines, \
			waveNameGetFunction = self.getSelectedTimelineName, \
			save = True, linePlot = True, writeToIgorTextFile = True)
		
		self.movieTimelineListBox.Bind(wx.EVT_CONTEXT_MENU, \
			self.timelineContextMenu.onWaveContextMenu)
		
		self.imageContextMenu = WaveContextMenu( \
			parent = self, \
			waveList = self.cameraManager.images, \
			waveNameGetFunction = self.getSelectedImageName, \
			imagePlot = True, writeToTifs = True, \
			writeToTifStack = True, save = True, \
			writeToIgorTextFile = True, saveHDF5 = True)
		
		self.singleAcquisitionListBox.Bind(wx.EVT_CONTEXT_MENU, \
			self.imageContextMenu.onWaveContextMenu)
		
		setupTodoItemsListCtrl(self.todoItemsListCtrl)
		
		#self.rebuildTodoItemsListCtrl()
		
		self.onSetStepToPixel(None)
		
		# disable double camera features, if cameraManager with
		# single camera window is used
		if len(cameraManager.cameraWindowList) == 1:
			self.enableDoubleDisplayFeatures(False)
		elif len(cameraManager.cameraWindowList) == 2:
			self.enableDoubleDisplayFeatures(True)
			
		self.NIDAQSwitchArray1 = NIDAQmx.DigitalSwitchArray(Settings.NIDAQmx.DigitalSwitchArray.LabB4YatishOther)
			
		self.update()
	
	def update(self, *args):
		"""Updates those parts of the GUI specified in *args. 
			
			@param *args: arguments, that control, which part of the gui
			is updated! If no arguments are passed, every part is updated.
			
			Update is not called directly, but via an UpdateGuiEvent. This is 
			essential when update is called from another thread and the main 
			thread is waiting for this thread to join()."""
		wx.PostEvent(self, UpdateGuiEvent(args = args))
	
	def OnUpdate(self, evt):
		args = evt.args 
		if 'setState' in args or args==[]:
			stateDict = {'on' : 0, 'off' : 1}
			self.stateRadioBox.SetSelection(stateDict[self.cameraManager.state])
		if 'autoscale' in args or not args:
			self.updateRangeSettings()
		if 'setMode' in args or 'setParams' in args or not args:
			modeDict = {True : 0, False : 1}
			self.cameraModeRadioBox.SetSelection(modeDict[ \
				self.cameraManager.camera.sequentialMode])
		if 'setExpTime' in args or 'setParams' in args or not args:
			expTime = self.cameraManager.camera.expTime # expTime in seconds
			if self.cameraManager.autoExpTime:
				self.expTimeRadioBox.SetStringSelection('auto')
				self.autoExpTimeLabel.SetLabel('{0:.1f} ms'.format( \
					self.cameraManager.camera.expTime * 1e3))
			elif N.allclose(expTime, 0.01, 0.1):
				self.expTimeRadioBox.SetStringSelection('10 ms')
			elif N.allclose(expTime, 0.03, 0.1):
				self.expTimeRadioBox.SetStringSelection('30 ms')
			elif N.allclose(expTime, 0.1, 0.1):
				self.expTimeRadioBox.SetStringSelection('100 ms')
			elif N.allclose(expTime, \
				float(self.expTimeTextCtrl2.GetValue())*1.e-3, 0.1):
					self.expTimeRadioBox.SetStringSelection('user 2')
			else:
				self.expTimeRadioBox.SetStringSelection('user 1')
				self.expTimeTextCtrl1.Clear() # change 'user 1' to correct value
				self.expTimeTextCtrl1.write(repr(\
					self.cameraManager.camera.expTime * 1000.0)[0:6])
		if 'setRegion' in args or 'setParams' in args or not args:
			self.updateRegionParameters()
		if 'setBinning' in args or 'setParams' in args or not args:
			bin = int(self.cameraManager.camera.binning[0])
			if bin < 3:
				self.binningRadioBox.SetSelection(bin-1)
			else:
				self.binningRadioBox.SetSelection(2) # set radio box to 'nxn'
				self.binningTextCtrl.Clear() # change n to correct value
				self.binningTextCtrl.write( \
					repr(self.cameraManager.camera.binning[0]))
		if 'centerQuadrant' in args or not args:
			self.regionRadioBox.SetSelection(1)
		if 'fullChip' in args or not args:
			self.regionRadioBox.SetSelection(0)
		if 'setTemporalDifferentiationDisplay' in args or not args:
			number = {'off' : 0, 'bgSubtraction' : 1, 'differentiation' : 2}
			self.temporalDifferentiationRadioBox.SetSelection(\
				number[self.cameraManager.temporalDifferentiationDisplay])
		if 'setDisplayMode' in args or args==[]:
			modeDict = {'single': 0, 'double': 1, 'off': 2}
			self.displayModeRadioBox.SetSelection( \
				modeDict[self.cameraManager._displayMode])
		if 'todoItemListCtrl' in args or not args:
			self.rebuildTodoItemsListCtrl()
		if 'showAxes' in args or not args:
			checkBoxes = [self.axesCheckBox, self.axesCheckBox2]
			for win, check in zip(self.cameraManager.cameraWindowList, \
				checkBoxes):
				check.Set3StateValue(win.axesShown)
		if 'startStopStream' in args or not args:
			self.streamFileNameTextCtrl.Clear()
			if hasattr(self.cameraManager, 'streamFile'):
				text = self.cameraManager.streamFile.name.rsplit('.', 1)[0]
			else:
				text = 'movie01'
			self.streamFileNameTextCtrl.write(text)
			if self.cameraManager.isStreaming:
				label = 'Stop stream'
			else:
				label = 'Start stream'
			self.streamAcquisitionButton.SetLabel(label)
		if 'setIllumination' in args or not args:
			if hasattr(self.cameraManager, 'illuminationMode'):
				brightfield, fluorescence = self.cameraManager.illuminationMode 
				if brightfield == "on" :
					self.brightfieldOnRadioButton.SetValue(True)
				elif brightfield == "off":
					self.brightfieldOffRadioButton.SetValue(True)
				elif brightfield == "auto":
					self.brightfieldAutoRadioButton.SetValue(True)	
				if fluorescence == "on" :
					self.fluorescenceOnRadioButton.SetValue(True)
				elif fluorescence == "off":
					self.fluorescenceOffRadioButton.SetValue(True)
				elif fluorescence == "auto":
					self.fluorescenceAutoRadioButton.SetValue(True)
		if not args:
			self.cameraOpenCheckBox.Set3StateValue( \
				self.cameraManager.camera.opened)
	
	def enableDoubleDisplayFeatures(self, enable = True):
		"""Enables or disables the features of the display section
		which are not needed for a single camera display.
		
		@param enable: double display features are enabled if True
		@type enable: Boolean"""
		#self.displayGeneralNotebookPane.Enable(enable)
		self.overlayModeCheckbox.Enable(enable)
		self.displayWindow2NotebookPane.Enable(enable)
		
		self.autoSwitchIlluminationCheckBox.Enable(enable)
		self.brightfieldAutoRadioButton.Enable(enable)
		self.brightfieldOffRadioButton.Enable(enable)
		self.brightfieldOnRadioButton.Enable(enable)
		self.fluorescenceAutoRadioButton.Enable(enable)
		self.fluorescenceOffRadioButton.Enable(enable)
		self.fluorescenceOnRadioButton.Enable(enable)
		self.setIlluminationThresholdButton.Enable(enable)
		
		if not enable:	
			self.displayNotebook.SetSelection(1)
	
	def onStateChange(self, evt):
		newState = self.stateRadioBox.GetItemLabel( \
			self.stateRadioBox.GetSelection())
		self.cameraManager.setState(newState, \
			waitForStateReached = False)
	
	def onCameraModeChange(self, event):
		newMode = self.cameraModeRadioBox.GetSelection()
		modeDict = {0 : True, 1 : False}
		self.cameraManager.setMode(modeDict[newMode], \
			waitForSuccess = False)
	
	def onCameraOpenClose(self, evt):
		state = self.cameraOpenCheckBox.Get3StateValue()
		if state == 0:
			self.cameraManager.openCloseCamera(open = False, \
				updateGUI = False)
		
		elif state == 1:
			self.cameraManager.openCloseCamera(open = True, \
				updateGUI = False)
			
	def onClearTodoOnce(self, evt):
		"""Clears the todo-once list."""
		self.cameraManager.clearTodoOnce()
	
	def onExpTimeChange(self, evt):
		timesList = [10.0, 30.0, 100.0]	# milli seconds
		selection = self.expTimeRadioBox.GetSelection()
		if selection == 5:
			self.cameraManager.setAutoExpTime(True)
		else:
			self.cameraManager.setAutoExpTime(False)
			if selection in range(3):
				expTime = timesList[selection]
			elif selection == 3:	# user 1
				expTime = self.expTimeTextCtrl1.GetLineText(0)
				expTime = float(expTime)
			else: 	# selection == 4: user 2
				expTime = self.expTimeTextCtrl2.GetLineText(0)
				expTime = float(expTime)
			expTime /= 1000.0	# convert to seconds
			self.cameraManager.setExpTime(expTime, \
				waitForSuccess = False)
	
	def onBinningChange(self, evt):
		binningsList = [(1, 1), (2, 2)]
		selection = self.binningRadioBox.GetSelection()
		if selection in range(2):
			binning = binningsList[selection]
		else:		# selection == 2: user
			n = int(self.binningTextCtrl.GetLineText(0))
			binning = (n, n)
		
		self.cameraManager.setBinning(binning, \
			waitForSuccess = False)
	
	def onRegionChange(self, evt):
		if hasattr(self.cameraManager, 'hideAllRegions'):
			self.cameraManager.hideAllRegions()
		selection = self.regionRadioBox.GetSelection()
		if selection == 0:	# full chip
			self.cameraManager.fullChip( \
				waitForSuccess = False)
		if selection == 1:	# center quadrant
			self.cameraManager.centerQuadrant( \
				waitForSuccess = False)
		if selection == 2:	# user
			r0 = self.startRowTextCtrl.GetLineText(0)
			r0 = int(r0)
			c0 = self.startColumnTextCtrl.GetLineText(0)
			c0 = int(c0)
			r1 = self.endRowTextCtrl.GetLineText(0)
			r1 = int(r1)
			c1 = self.endColumnTextCtrl.GetLineText(0)
			c1 = int(c1)
			region = (r0, r1, c0, c1)
			# Here, we set updateGUI = True, so that if the user selected
			# region borders are corrected by the camera, the corrected
			# values shall be displayed in the GUI:
			self.cameraManager.setRegion(region, \
				waitForSuccess = False)
	
	def onDisplayModeChange(self, event):
		modeList = ['single', 'double', 'off']
		selection = self.displayModeRadioBox.GetSelection()
		self.cameraManager.setDisplayMode(modeList[selection])
	
	def onSetIlluminationThreshold(self, event):
		self.cameraManager.setIlluminationThreshold()
	
	def onAutoscaleUpperRange(self, evt):
		self.cameraManager.getImagePipeline(0).autoscale( \
		 lower = False)
	
	def onAutoscaleUpperRange2(self, evt):
		self.cameraManager.getImagePipeline(1).autoscale( \
		 lower = False)

	def onAutoscaleLowerRange(self, evt):
		self.cameraManager.getImagePipeline(0).autoscale( \
		 upper = False)
	
	def onAutoscaleLowerRange2(self, evt):
		self.cameraManager.getImagePipeline(1).autoscale( \
		 upper = False)
	
	def onContinuousAutoscale(self, evt):
		"""Autoscales every displayed image """
		state = self.continuousAutoscaleCheckbox.GetValue()
		self.cameraManager.getImagePipeline(0).setContinuousAutoscale(state)
		self.update('autoscale')
		
	def onContinuousAutoscale2(self, evt):
		"""Autoscales every displayed image """
		state = self.continuousAutoscaleCheckbox2.GetValue()
		self.cameraManager.getImagePipeline(1).setContinuousAutoscale(state)
		self.update('autoscale')
			
	def onColorModeChange(self, evt):
		modeList = ['bw', 'hue']
		selection = self.colorModeRadioBox.GetSelection()
		mode = modeList[selection]
		self.cameraManager.getImagePipeline(0).setColorMode(mode)
	
	def onColorModeChange2(self, evt):
		modeList = ['bw', 'hue']
		selection = self.colorModeRadioBox2.GetSelection()
		mode = modeList[selection]
		self.cameraManager.getImagePipeline(1).setColorMode(mode)
	
	def onOverlayMode(self, evt):
		self.cameraManager.setOverlayFrames(self.overlayModeCheckbox.GetValue())
	
	def onRangeChange(self, evt):
		type = evt.GetEventType()
		rangeElements = [
			[self.upperRangeTextCtrl, 
			self.lowerRangeTextCtrl, \
			self.upperRangeSlider, \
			self.lowerRangeSlider, 
			self.upperRangeAutoscaleButton, 
			self.lowerRangeSlider, 
			self.lowerRangeAutoscaleButton], \
			[self.upperRangeTextCtr2, 
			self.lowerRangeTextCtrl2, \
			self.upperRangeSlider2, \
			self.lowerRangeSlider2, 
			self.upperRangeAutoscaleButton2, 
			self.lowerRangeAutoscaleButton2]]
		for pipeline, element in zip(self.cameraManager.imagePipelines, \
			rangeElements):
			if type == wx.wxEVT_SCROLL_THUMBTRACK:
				high = element[2].GetValue() # upperRangeSlider
				low = element[3].GetValue() # lowerRangeSlider
			if type == wx.wxEVT_COMMAND_TEXT_ENTER:
				high = element[0].GetLineText(0) # upperRangeTextCtrl
				low = element[1].GetLineText(0) # lowerRangeTextCtrl
			pipeline.setColorScale(int(low), int(high))
		self.updateRangeSettings()

	def onRangeChange2(self, evt):
		# Change to onTangeChnage in CameraControlWindow.wxg
		self.onRangeChange(evt)
		
	def updateRangeSettings(self):
		rangeElements = [
			[self.upperRangeTextCtrl, 
			self.lowerRangeTextCtrl, \
			self.upperRangeSlider, \
			self.lowerRangeSlider, 
			self.upperRangeAutoscaleButton, 
			self.lowerRangeSlider, 
			self.lowerRangeAutoscaleButton], \
			[self.upperRangeTextCtr2, 
			self.lowerRangeTextCtrl2, \
			self.upperRangeSlider2, \
			self.lowerRangeSlider2, 
			self.upperRangeAutoscaleButton2, 
			self.lowerRangeAutoscaleButton2]]
		
		checkBoxes = [self.continuousAutoscaleCheckbox, \
			self.continuousAutoscaleCheckbox2]
		
		for pipeline, element, box in zip(self.cameraManager.imagePipelines, \
			rangeElements, checkBoxes):
			if pipeline.continuousAutoscale:
				for item in element:
					item.Disable()
				box.SetValue(True)
			else:
				for item in element:
					item.Enable()
				box.SetValue(False)
				
			low, high = pipeline.getColorScale()
			low, high = int(low), int(high)
			upperText = element[0] #self.upperRangeTextCtrl
			lowerText = element[1] #self.lowerRangeTextCtrl
			upperSlider = element[2] #self.upperRangeSlider
			lowerSlider = element[3] #self.lowerRangeSlider
			upperText.Clear()
			upperText.write(str(high))
			lowerText.Clear()
			lowerText.write(str(low))
			upperSlider.SetRange(0, self.cameraManager.camera.maxValue)
			upperSlider.SetValue(high)
			lowerSlider.SetRange(0, self.cameraManager.camera.maxValue)
			lowerSlider.SetValue(low)
	
	def onAxesChange(self, evt):
		state = self.axesCheckBox.Get3StateValue()
		self.cameraManager.showAxes(state, index=0)

	def onAxesChange2(self, evt):
		state = self.axesCheckBox2.Get3StateValue()
		self.cameraManager.showAxes(state, index=1)
	
	def onTemporalDifferentiation(self, evt):
		number = self.temporalDifferentiationRadioBox.GetSelection()
		state = ['off', 'bgSubtraction', 'differentiation'][number]
		self.cameraManager.setTemporalDifferentiationDisplay(state)
		
	def onTemporalDifferentiation2(self, evt):
		number = self.temporalDifferentiationRadioBox2.GetSelection()
		state = ['off', 'bgSubtraction', 'differentiation'][number]
		self.cameraManager.setTemporalDifferentiationDisplay(state, \
			self.cameraManager.getWindow(1))
	
	def onSetBackground(self, evt):
		self.cameraManager.setBackground()

	def onSetBackground2(self, evt):
		self.cameraManager.setBackground(self.cameraManager.getWindow(1))
	
	def onGetStartByClick(self, evt):
		self.cameraManager.appendToTodoOnLeftDown( \
			lambda pos : \
			self._setStartStopByClick(self.regionStartTextCtrls, pos))
	
	def onGetStopByClick(self, evt):
		self.cameraManager.appendToTodoOnLeftDown( \
			lambda pos : \
			self._setStartStopByClick(self.regionStopTextCtrls, pos))
	
	def _setStartStopByClick(self, textCtrls, pos):
		
		#check in which window of the camera manager the click occured
		for win in self.cameraManager.cameraWindowList:
			if win.win.leftPressed:
				self.cameraManager.cameraWindowForMostRecentNewLinescan = win
				# get coordinates in camera reference system in meters:
				coords = cct.wxIndicesToCoordinates( \
								self.cameraManager.camera, win ,pos)
				# scale to micro meters:
				coords *= 1e6
		
		for dim in range(2):
			textCtrls[dim].Clear()
			textCtrls[dim].write(repr(coords[dim])[0:6])
	
	def onSetStartZero(self, evt):
		for textCtrl in self.regionStartTextCtrls:
			textCtrl.Clear()
			textCtrl.write('0.0')

	def onSetStopZero(self, evt):
		for textCtrl in self.regionStopTextCtrls:
			textCtrl.Clear()
			textCtrl.write('0.0')
	
	def onSetStep(self, evt):
		commonStep = self.commonStepTextCtrl.GetLineText(0)
		
		for textCtrl in self.regionStepTextCtrls:
			textCtrl.Clear()
			textCtrl.write(commonStep)
	
	def onSetStepToPixel(self, evt):
		step = self.cameraManager.camera.magnification * \
			self.cameraManager.camera.binning
		#scale to micro meters and make positive:
		step = 1e6 * N.abs(step)
		
		for dim in range(2):
			self.regionStepTextCtrls[dim].Clear()
			self.regionStepTextCtrls[dim].write(repr(step[dim])[0:6])
	
	def onGenerateRegion(self, evt):
		# read dimensions in micro meters:
		start = self._readTextCtrlsToArray(self.regionStartTextCtrls)
		stop = self._readTextCtrlsToArray(self.regionStopTextCtrls)
		step = self._readTextCtrlsToArray(self.regionStepTextCtrls)
		
		name = self.regionNameTextCtrl.GetLineText(0)
		
		# scale to meters:
		region = Wave.generateWaveStartStop(1e-6 * start, \
			1e-6 * stop, 1e-6 * step, iterationMode = 'straight')
		
		self.cameraManager.addRegion(region, name)
	
	def appendRegionDescription(self, name):
		region = self.cameraManager.regions[name]
		description = name + ': start '
		for coord in region.x0:
			description += repr(coord * 1e6)[:6] + ' '
		description += '; shape '
		for dim in region.shape:
			description += repr(dim) + ' '
		
		self.regionsListBox.Append(description)
	
	def removeRegionDescription(self, name):
		descriptions = self.regionsListBox.GetStrings()
		
		for id in range(len(descriptions)):
			listName = descriptions[id].split(':')[0]
			if name == listName:
				self.regionsListBox.Delete(id)

	def onRegionSelection(self, evt):
		name = self.getSelectedRegionName()
		if name is not None:
			self.regionNameTextCtrl.Clear()
			self.regionNameTextCtrl.write(name)
			self.cameraManager.showRegion(name)
			

	
	def getSelectedRegionName(self):
		id = self.regionsListBox.GetSelection()
		if id == -1:	# no selection
			return
		return self.regionsListBox.GetString(id).split(':')[0]
	
	def getSelectedRegion(self):
		id = self.regionsListBox.GetSelection()
		if id == -1:	# no selection
			return
		nameOfRegion = self.regionsListBox.GetString(id).split(':')[0]
		
		return self.cameraManager.regions[nameOfRegion]
	
	def updateRegionParameters(self):
		region = self.cameraManager.camera.cameraRegion
		chipSize = self.cameraManager.camera.chipSize
		if region[1]== chipSize[0]-1 and region[3]==chipSize[1]-1:
			self.regionRadioBox.SetSelection(0)
		else:
			# set radio box to 'user'
			self.regionRadioBox.SetSelection(2)
			# adjust text fields
			self.startRowTextCtrl.Clear()
			self.startRowTextCtrl.write( \
				repr(self.cameraManager.camera.region[0])[0:6])
			self.endRowTextCtrl.Clear()
			self.endRowTextCtrl.write( \
				repr(self.cameraManager.camera.region[1])[0:6])
			self.startColumnTextCtrl.Clear()
			self.startColumnTextCtrl.write( \
				repr(self.cameraManager.camera.region[2])[0:6])
			self.endColumnTextCtrl.Clear()
			self.endColumnTextCtrl.write( \
				repr(self.cameraManager.camera.region[3])[0:6])
	
	def _readTextCtrlsToArray(self, textCtrls):
		list = []
		for textCtrl in textCtrls:
			value = float(textCtrl.GetLineText(0))
			list.append(value)
		
		return N.asarray(list)

	def onChar(self, evt):
		if evt.GetKeyCode() == wx.WXK_DELETE:
			listBox = evt.GetEventObject()
			id = listBox.GetSelection()
			if id == -1:   # no item selected
				return
			description = listBox.GetStrings()[id]
			name = description.split(':')[0]
			if listBox == self.regionsListBox:
				self.cameraManager.showRegion(name, \
					show = False)
				self.cameraManager.removeRegion(name)
			elif listBox == self.singleAcquisitionListBox:
				self.cameraManager.removeImage(name)
			elif listBox == self.movieListBox:
				self.cameraManager.removeMovieAndTimeline(name)
				
	
	def onCenterAtClick(self, evt):
		info('Click in camera window!')
		self.cameraManager.displaceRegionAccordingToClick()
	
	def onSetFrameToRegion(self, evt):
		"""Sets the camera frame to the currently selected region; works 
		via the toDo-once list!"""
		region = self.getSelectedRegion()
		if region==None:
			print 'No region selected'
			return
		if hasattr(self.cameraManager, 'hideAllRegions'):
			self.cameraManager.hideAllRegions()
		self.cameraManager.setFrameToRegion(region)
	
	def onStreamAcquisition(self, evt):
		if self.streamAcquisitionButton.GetLabel() == 'Start stream':
			region = self.getAcquisitionRegion()
			filename = self.streamFileNameTextCtrl.GetLineText(0)
			format = self.streamFormatRadioBox.GetStringSelection()
			self.cameraManager.startStream(region, filename, format=format)
		else:
			self.cameraManager.stopStream()
	
	def onReadStream(self, evt):
		filename = self.streamFileNameTextCtrl.GetLineText(0)
		self.cameraManager.readStream(filename)
	
	def updateMovieListBox(self):
		self.movieListBox.Clear()
		
		for name in self.cameraManager.movies.keys():
			description = name + ': '
			description += repr( \
				self.cameraManager.movies[name].shape[2])
			description += ' frames'
			self.movieListBox.Append(description)
	
	def updateTimelineListBox(self):
		self.movieTimelineListBox.Clear()
		items = self.cameraManager.timelines.keys()
		items.sort()
		self.movieTimelineListBox.AppendItems(items)

	def getSelectedMovieName(self):
		id = self.movieListBox.GetSelection()
		if id == -1:
			return None
		
		description = self.movieListBox.GetString(id)
		name = description.split(':')[0]
		
		return name
	
	def getSelectedTimelineName(self):
		id = self.movieTimelineListBox.GetSelection()
		if id == -1:
			return None
		
		return self.movieTimelineListBox.GetString(id)
	
	def getAcquisitionRegion(self):
		mode = self.acquisitionAreaRadioBox.GetSelection()
		# 0 : 'full frame', 1 : 'selected region'
		if mode == 0:
			return	self.cameraManager.getRegionFromFullFrame()
		elif mode == 1:
			return self.getSelectedRegion()
	
	def onSingleAcquisition(self, evt):
		region = self.getAcquisitionRegion()
		name = self.singleAcquisitionNameTextCtrl.GetLineText(0)
		self.cameraManager.acquireRegion(region, name)
		self.updateSingleAcquisitionListBox()
	
	def updateSingleAcquisitionListBox(self):
		self.singleAcquisitionListBox.Clear()
		
		for name in self.cameraManager.images.keys():
			description = name + ': '
			description += 'size ' + \
				repr(self.cameraManager.images[name].shape)
			self.singleAcquisitionListBox.Append(description)
			
	def onSaveTIF(self, evt):
		"""Saves an image and writes it to a TIF-file in the current folder.
		Subsequently the image is deleted from the images-dictionary. 
		Accordingly it's not included into the GUI-listbox of images! """
		from MicroscopyPython.DataStructures.Convert.Tiff import waveToTIFFStack
		region = self.getAcquisitionRegion()
		name = self.singleAcquisitionNameTextCtrl.GetLineText(0)
		self.cameraManager.acquireRegion(region, name)
		waveToTIFFStack(self.cameraManager.images[name], 0, name)
		del self.cameraManager.images[name]
		info('TIF image \'' + name + '\' saved')
	
	def getSelectedImageName(self):
		id = self.singleAcquisitionListBox.GetSelection()
		if id == -1:
			return None
		
		description = self.singleAcquisitionListBox.GetString(id)
		name = description.split(':')[0]
		
		return name
	
	def onGetByClickStartLinescan(self, evt):
		self.cameraManager.getWindow().appendToTodoOnLeftDown( \
			lambda pos : \
			self._setStartStopByClick(self.linescanStartTextCtrls, pos))
		
	def onGetByClickStopLinescan(self, evt):
		self.cameraManager.getWindow().appendToTodoOnLeftDown( \
			lambda pos : \
			self._setStartStopByClick(self.linescanStopTextCtrls, pos))
	
	def onMakeLinescan(self, evt):
		# get name 
		name = self.linescanNameTextCtrl.GetValue()
		if name == '': # should also check whether name exists already in cm.linescanSetups
			info('Enter a name for the line scan!')
			return
		elif name in self.cameraManager.linescanSetups.keys():
			info('Choose another name!')
			return
		# read dimensions in micro meters:
		start = self._readTextCtrlsToArray(self.linescanStartTextCtrls)
		stop = self._readTextCtrlsToArray(self.linescanStopTextCtrls)
		step = N.abs(self.cameraManager.camera.magnification)
		# scale to meters:
		region = Wave.generateWaveStartStop(1e-6 * start, \
			1e-6 * stop, step, iterationMode = 'straight')
		# create a window
	
		for i in range(N.size(self.cameraManager.imagePipelines)):
			newName = name + N.str(i)
			nameWindow = 'linescanWindow_' + newName
			linescanWindow = Wave1dPlotWindow((100,0),(400,400), \
		                    nameWindow)
		
			# create line scan and connect with window
			self.cameraManager.linescan(newName, region, self.cameraManager.imagePipelines[i])
			self.cameraManager._computeLinescans()
			self.cameraManager.setLinescanWindow(newName, linescanWindow)
		# switch on line scan computation and display
		self.cameraManager.switchOnTodoItems(['computeLinescans', \
		 'displayLinescans'])
		
	def onDisplayLineCheckbox(self, evt):
		"""Display the line scan in the camera window. """
		nameLinescan = self.listBoxLinescans.GetStringSelection()
		if nameLinescan == '':
			info('Choose a line scan!')
			return
		boolDisplay = self.checkboxDisplayLinescan.GetValue()
#		if self.cameraManager.linescanSetups[nameLinescan].has_key('displayWindow'):
#			linescanCameraWindow = \
#				self.cameraManager.linescanSetups[nameLinescan]['displayWindow']
#		else:
#			linescanCameraWindow = self.cameraManager.getWindow()
		
		linescanCameraWindow = self.cameraManager.linescanSetups[nameLinescan]['pipeline'].window
		linescanCameraWindow.showLine(nameLinescan, boolDisplay)

	def onCaptureBrightField(self, evt):
		"""Display the line scan in the camera window. """
		boolCapture = self.checkboxBrightField.GetValue()
#		NIDAQSwitchArray1 = NIDAQmx.DigitalSwitchArray(Settings.NIDAQmx.DigitalSwitchArray.LabB4YatishOther)		
		
		if boolCapture:
			self.NIDAQSwitchArray1.switchOn(2, True)
			self.NIDAQSwitchArray1.switchOn(3, True)
		else:
			self.NIDAQSwitchArray1.switchOn(2, False)
			self.NIDAQSwitchArray1.switchOn(3, False)
		
	def onShowLinescanWindowCheckbox(self, evt):
		nameLinescan = self.listBoxLinescans.GetStringSelection()
		if nameLinescan == '':
			info('Choose a line scan!')
			return
		boolWindow = self.checkboxShowLinescanWindow.GetValue()
		
		if boolWindow == True:
			self.cameraManager. \
			 linescanSetups[nameLinescan]['window'].Show()
		else:
			self.cameraManager. \
			 linescanSetups[nameLinescan]['window'].Hide()
		
	def onDeleteLinescan(self, evt):
		"""cameraManager.removeLinescan works via todoOnce! """
		nameLinescan = self.listBoxLinescans.GetStringSelection()
		if nameLinescan == '':
			info('Choose a line scan!')
			return
		self.cameraManager.removeLinescan(nameLinescan)
	
	def onSelectLinescan(self, evt):
		"""updates the checkboxes. """
		nameLinescan = self.listBoxLinescans.GetStringSelection()
		
		# update showLinescanWindow checkbox
		status = self.cameraManager.linescanSetups[nameLinescan]['window'].Shown
		self.checkboxShowLinescanWindow.SetValue(status)
		
		# update displayLinescan checkbox
#		if self.cameraManager.linescanSetups[name].has_key('displayWindow'):
#			win = self.cameraManager.linescanSetups[name]['displayWindow']
#		else:
#			win = self.cameraManager.getWindow()
		
		win = self.cameraManager.linescanSetups[nameLinescan]['pipeline'].window
		status = win.ren.HasViewProp(win.lines[nameLinescan])
		self.checkboxDisplayLinescan.SetValue(status)
	
	def onAutoSwitchIllumination(self, evt):
		state = self.autoSwitchIlluminationCheckBox.GetValue()
		self.cameraManager.switchOnTodoItems(['switchIllumination'], state)

	def	onIlluminationChange(self, evt):
		if self.brightfieldOnRadioButton.GetValue():
			brightfieldState = 'on'
		elif self.brightfieldOffRadioButton.GetValue():
			brightfieldState = 'off'
		elif self.brightfieldAutoRadioButton.GetValue():
			brightfieldState = 'auto'	
		else:
			brightfieldState = None
			
		if self.fluorescenceOnRadioButton.GetValue():
			fluorescenceState = 'on'
		elif self.fluorescenceOffRadioButton.GetValue():
			fluorescenceState = 'off'
		elif self.fluorescenceAutoRadioButton.GetValue():
			fluorescenceState = 'auto'		
		else:
			fluorescenceState  = None	
				
		self.cameraManager.setIllumination(brightfieldState, \
			fluorescenceState)
		
	def rebuildTodoItemsListCtrl(self):
		self.todoItemsListCtrl.ClearAll()
		for i, item, image in self.cameraManager.iterTodoOftenList():
			self.todoItemsListCtrl.InsertStringItem(i, item, image)
			
	def setWindowsToSameSize(self):
		size = self.cameraManager.cameraWindowList[0].GetSize().asTuple()
		for i in range(len(self.cameraManager.cameraWindowList) - 1):
			self.cameraManager.cameraWindowList[i+1].SetSize(size)

	def onSameWindowSizeButton(self, event):
		self.setWindowsToSameSize()
		event.Skip()