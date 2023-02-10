from MicroscopyPython.wxGlade.Misc import WaveContextMenu
from _PFMControlWindow import _PFMControlWindow
import MicroscopyPython as M
import numpy as N
import wx



class PFMControlWindow(_PFMControlWindow):
	def __init__(self, pfm, pos=(-1, -1)):
		_PFMControlWindow.__init__(self, \
			parent = M.getShell(), pos = pos)
		
		self.pfm = pfm
		self.pfm.controlWindow = self
		
		self.Show()
		
		self.scanWaveListBox.Bind(wx.EVT_CHAR, self.onScanWaveListChar)
		self.laserScanWaveListBox.Bind(wx.EVT_CHAR, \
			self.onLaserScanWaveListChar)
		
		self.scanWaveContextMenu = WaveContextMenu( \
			parent = self, \
			waveList = self.pfm.scanWaves, \
			waveNameGetFunction = self.getSelectedScanWaveName, \
			linePlot = True, waveSlice = True, \
			imagePlot = True, scalarCut = True, save = True, \
			transpose = True, writeToIgorTextFile = True, saveHDF5 = True)
		
		self.scanWaveListBox.Bind(wx.EVT_CONTEXT_MENU, \
			self.scanWaveContextMenu.onWaveContextMenu)
		
		hasLaserScanner = hasattr(self.pfm, 'laserScanner')
		
		if hasLaserScanner:
			self.laserScanWaveContextMenu = WaveContextMenu( \
			parent = self, \
			waveList = self.pfm.laserScanWaves, \
			waveNameGetFunction = self.getSelectedLaserScanWaveName, \
			linePlot = True, waveSlice = True, \
			imagePlot = True, scalarCut = True, save = True, \
			reset = True, transpose = True, writeToIgorTextFile = True)
		
			self.laserScanWaveListBox.Bind(wx.EVT_CONTEXT_MENU, \
				self.laserScanWaveContextMenu.onWaveContextMenu)
		
		self.enableLaserScanningFeatures(enable = hasLaserScanner)
		
		self.channelCheckBoxes = [
			self.channelCheckBox0,
			self.channelCheckBox1,
			self.channelCheckBox2,
			self.channelCheckBox3,
			self.channelCheckBox4,
			self.channelCheckBox5,
			self.channelCheckBox6,
			self.channelCheckBox7,
			self.channelCheckBox8,
			self.channelCheckBox9]
		
		if self.pfm.scopeManager != None:
			chList = [repr(ch) for ch in self.pfm.scopeManager.channels]
			self.surfaceChannelComboBox.SetItems(chList)
			self.surfaceChannelComboBox.SetSelection(0)
			
			for ch in self.pfm.scopeManager.channels:
				self.channelCheckBoxes[ch].Enable()
				self.channelCheckBoxes[ch].SetValue(True)
		
	def enableLaserScanningFeatures(self, enable):
		self.laserScanNotebookPane.Enable(enable)
		self.variousNotebookPane.Enable(enable)
	
	def onScanWaveGeneration(self, evt):
		name = self.scanWaveNameTextCtrl.GetLineText(0)
		region = self.pfm.cameraManager.controlWindow. \
			getSelectedRegion()
		
		if region:
			self.pfm.generateScanWave(region, name)
	
	def updateScanWaveList(self):
		self.scanWaveListBox.Clear()
		
		for name in self.pfm.scanWaves.keys():
			numberOfPoints = N.array( \
				self.pfm.scanWaves[name].shape).prod()
			description = name + ': points '
			description += repr(numberOfPoints)
			self.scanWaveListBox.Append(description)
	
	def onScanWaveListChar(self, evt):
		if evt.GetKeyCode() == wx.WXK_DELETE:
			name = self.getSelectedScanWaveName()
			self.pfm.scanWaves.pop(name)
			self.updateScanWaveList()
	
	def getSelectedScanWaveName(self):
		id = self.scanWaveListBox.GetSelection()
		if id == -1:
			return
		description = self.scanWaveListBox.GetString(id)
		name = description.split(':')[0]
		return name
	
	def onStartScan(self, evt):
		name = self.getSelectedScanWaveName()
		stream = [False, True] \
			[self.scanStreamCheckBox.Get3StateValue()]
		self.pfm.pfmScan(name, stream = stream)
		self.stopScanButton.SetLabel(u'stop scan')
	
	def onStopScan(self, evt):
		action = self.stopScanButton.GetLabel()
		if action == u'stop scan':
			self.pfm.startScan(False)
			self.stopScanButton.SetLabel(u'continue')
		if action == u'continue':
			self.pfm.startScan(True)
			self.stopScanButton.SetLabel(u'stop scan')
	
	def onStartQPDCalibration(self, evt):
		step = 1e-6 * \
			float(self.QPDCalibrationStepTextCtrl.GetLineText(0))
		
		frequency = float( \
			self.QPDCalibrationFrequencyTextCtrl.GetLineText(0))
		
		dimension = self.QPDCalibrationDimensionRadioBox. \
			GetItemLabel(self.QPDCalibrationDimensionRadioBox. \
			GetSelection())
		
		self.pfm.calibrateQPD(step, frequency, dimension)
	
	def onStopQPDCalibration(self, evt):
		self.pfm.stopWaveForm()
	
	def onOszillationCalibration(self, evt):
		if not self.oszillationCalibrationButton.GetValue():
			self.pfm.stopWaveForm()
			return
		
		f = self.oszillationCalibrationFrequencyTextCtrl.GetValue()
		f = float(f)
		df = self.oszillationCalibrationDfTextCtrl.GetValue()
		df = float(df)
		x = self.oszillationCalibrationXTextCtrl.GetValue()
		x = 1e-9 * float(x)
		y = self.oszillationCalibrationYTextCtrl.GetValue()
		y = 1e-9 * float(y)
		name = self.oszillationCalibrationNameTextCtrl.GetValue()
		time = self.oszillationCalibrationTimeTextCtrl.GetValue()
		time = float(time)
		
		self.pfm.oszillationCalibration(df, f, x, y, \
			measurementTime = time, name = name)

	def onLaserScanWaveGeneration(self, evt):
		name = self.laserScanWaveNameTextCtrl.GetLineText(0)
		
		region = self.pfm.cameraManager.controlWindow. \
			getSelectedRegion()
		
		stepTime = float(self.fastScanSteptimeTextCtrl.GetValue())
		emptyShift = self.fastScanEmptyShiftSpinCtrl.GetValue()
		emptyRatio = float(self.fastScanEmptyRatioTextCtrl.GetValue())
		parkingRatio = float(self.fastScanParkingTextCtrl.GetValue())
		parkingStepTime = float(self.fastScanParkingStepTimeTextCtrl.GetValue())
		darkBefore = 1e-3 * \
			float(self.fastScanDarkBeforeTimeTextCtrl.GetValue())
		darkAfter = 1e-3 * \
			float(self.fastScanDarkAfterTimeTextCtrl.GetValue())
		if region:
			self.pfm.generateLaserScanWave(region, name, stepTime, \
				emptyShift = emptyShift, emptyRatio = emptyRatio, \
				parkingRatio = parkingRatio, \
				parkingStepTime = parkingStepTime, \
				referencePosition = [0, 0], \
				referenceTime = 0.0, darkTimes = [darkBefore, darkAfter])
	
	def updateLaserScanWaveList(self):
		self.laserScanWaveListBox.Clear()
		
		names = self.pfm.laserScanWaves.keys()
		names.sort()
		
		for name in names:
			numberOfPoints = N.array( \
				self.pfm.laserScanWaves[name].shape).prod()
			description = name + ': points '
			description += repr(numberOfPoints)
			self.laserScanWaveListBox.Append(description)
	
	def onLaserScanWaveListChar(self, evt):
		if evt.GetKeyCode() == wx.WXK_DELETE:
			name = self.getSelectedLaserScanWaveName()
			self.pfm.laserScanWaves.pop(name)
			self.updateLaserScanWaveList()
	
	def onLaserScanWaveSelection(self, evt):
		name = self.getSelectedLaserScanWaveName()
		wave = self.pfm.laserScanWaves[name]
		
		info = wave.fastLaserScanInformation
		self.fastScanSteptimeTextCtrl.SetValue('%.3g' % info['stepTime'])
		self.fastScanEmptyRatioTextCtrl.SetValue('%.2f' % info['emptyRatio'])
		self.fastScanEmptyShiftSpinCtrl.SetValue(info['emptyShift'])
		self.fastScanParkingTextCtrl.SetValue('%.2f' % info['parkingRatio'])
		self.fastScanParkingStepTimeTextCtrl.SetValue('%.3g' % info['parkingStepTime'])
		self.fastScanDarkBeforeTimeTextCtrl.SetValue('%.2f' % (1e3 * info['darkTimes'][0]))
		self.fastScanDarkAfterTimeTextCtrl.SetValue('%.2f' % (1e3 * info['darkTimes'][1]))
	
	def getSelectedLaserScanWaveName(self):
		id = self.laserScanWaveListBox.GetSelection()
		if id == -1:
			return
		description = self.laserScanWaveListBox.GetString(id)
		name = description.split(':')[0]
		return name

	def onStartLaserScan(self, evt):
		name = self.getSelectedLaserScanWaveName()
		self.pfm.pfmLaserScan(name)
		self.stopLaserScanButton.SetLabel(u'stop scan')
	
	def onStopLaserScan(self, evt):
		action = self.stopLaserScanButton.GetLabel()
		if action == u'stop scan':
			self.pfm.startScan(False)
			self.stopLaserScanButton.SetLabel(u'continue')
		if action == u'continue':
			self.pfm.startScan(True)
			self.stopLaserScanButton.SetLabel(u'stop scan')
	
	def onMoveTrapAccordingToClick(self, evt):
		self.pfm.moveTrapAccordingToClick()
	
	def onTrapDragging(self, evt):
		state = self.trapDraggingRadioBox.GetItemLabel( \
			self.trapDraggingRadioBox.GetSelection())
		
		self.pfm.moveTrapAccordingToDrag( \
			{'on' : True, 'off' : False}[state], updateGUI = False)
	
	def updateDragging(self, state):
		self.trapDraggingRadioBox.SetSelection( \
			{True : 1, False : 0}[state])
	
	def onSurfaceApproach(self, evt):
		threshold = \
			1e-9 * float(self.surfaceThresholdTextCtrl.GetValue())
		channel = int(self.surfaceChannelComboBox.GetStringSelection())
		surfaceTest = lambda w: \
		 self.pfm.surfaceTestDisplacement(w, channel, threshold)
		
		stepsize = 1e-9 * float(self.surfaceStepSizeTextCtrl.GetValue())
		
		self.pfm.approachSurface(surfaceTest, stepsize)
	
	def onSetupSurfaceScan(self, evt):
		speed = 1e-6 * float(self.surfaceSpeedTextCtrl.GetValue())
		stepTime = 1e-3 * float(self.surfaceStepTimeTextCtrl.GetValue())
		separation = \
		 1e-9 * float(self.surfaceSeparationTextCtrl.GetValue())
		emptyStepSize = \
		 1e-9 * float(self.surfaceEmptyStepTextCtrl.GetValue())
		emptyStepTime = \
		 1e-3 * float(self.surfaceEmptyStepTimeTextCtrl.GetValue())
		emptyParkingRatio = \
		 float(self.surfaceParkingRatioTextCtrl.GetValue())
		movieExtent = \
		 1e-6 * float(self.surfaceMovieExtentTextCtrl.GetValue())
		primaryDirection = str( \
		 self.surfacePrimaryDirectionRadioBox.GetStringSelection())
		name = self.surfaceNameTextCtrl.GetValue()
		
		regionWave = \
		 self.pfm.cameraManager.controlWindow.getSelectedRegion()
		self.pfm.setupSurfaceScan(regionWave, name, speed, stepTime, \
		 separation, primaryDirection, emptyStepSize, emptyStepTime, \
		 emptyParkingRatio, movieExtent)
	
	def onFastLaserScan(self, evt):
		if not self.fastLaserScanButton.GetValue():
			self.pfm.stopFastLaserScan()
			return
		# else start scan:
		waveName = self.getSelectedLaserScanWaveName()
#		xAmplitude = 1e-9 * float(self.xAmplitudeTextCtrl.GetValue())
#		xFrequency = float(self.xFrequencyTextCtrl.GetValue())
		
		self.pfm.pfmFastLaserScan(waveName, \
		 parkingPosition = 'current')
	def on3dScan(self, evt):
		if self.laserScan3DButton.GetValue():
			waveName = self.getSelectedLaserScanWaveName()
			parkingDistance = self.parkingDistanceTextCtrl.GetValue()
			parkingDistance = 1e-6 * float(parkingDistance)
			post = lambda : None
			self.pfm.lineByLineScan(waveName, parkingDistance, post)
		else:
			self.pfm.stopLineByLineScan()
		
	def updateLaserScan3DButton(self):
		if self.pfm.lineByLineScanning == 'stopping':
			self.laserScan3DButton.Disable()
			return
		self.laserScan3DButton.Enable()
		value = self.pfm.lineByLineScanning == 'on'
		self.laserScan3DButton.SetValue(value)
	
	def onStream(self, evt):
		cCW = self.pfm.cameraManager.controlWindow
		
		filename = self.streamNameTextCtrl.GetValue()
		time = float(self.streamTimeTextCtrl.GetValue())
		cameraRegion = \
			cCW.getAcquisitionRegion()
		scopeChannels = []
		
		movieFormat = cCW.streamFormatRadioBox.GetItemLabel( \
			cCW.streamFormatRadioBox.GetSelection())
		
		for ch in range(len(self.channelCheckBoxes)):
			if self.channelCheckBoxes[ch].GetValue():
				scopeChannels.append(ch)
		
		self.pfm.startStream(filename, time, cameraRegion = cameraRegion, \
			scopeChannels = scopeChannels, movieFormat = movieFormat)
	
	def feedbackOnButtonChange(self, on):
		if on:
			self.feedbackOnButton.SetBackgroundColour([0, 255, 0, 255])
			self.feedbackOnButton.SetLabel('ON')
		else:
			self.feedbackOnButton.SetBackgroundColour([255, 0, 0, 255])
			self.feedbackOnButton.SetLabel('OFF')	
			
	def onFeedbackOnButton(self, evt):
		self.pfm.switchOnFeedback(self.feedbackOnButton.GetValue())
		self.feedbackOnButtonChange(self.feedbackOnButton.GetValue())
			
	def onSetpointButton(self, evt):
		self.pfm.feedbackSetpoint()
			
	def onFeedbackChangeParameters(self, evt):
		#pfm.feedbackParameters['gainP']=N.matrix(N.zeros((3,8)))
		#pfm.feedbackParameters['gainI']=N.matrix(N.zeros((3,8)))
		self.pfm.feedbackParameters['gainP'][0,0] = float(self.feedbackGainPX.GetValue())
		self.pfm.feedbackParameters['gainP'][1,1] = float(self.feedbackGainPY.GetValue())
		self.pfm.feedbackParameters['gainP'][2,2] = float(self.feedbackGainPZ.GetValue())
		#------ setting integral gain factor ------
		self.pfm.feedbackParameters['gainI'][0,0] = float(self.feedbackGainIX.GetValue())
		self.pfm.feedbackParameters['gainI'][1,1] = float(self.feedbackGainIY.GetValue())
		self.pfm.feedbackParameters['gainI'][2,2] = float(self.feedbackGainIZ.GetValue())
		#------ the last .... Samples are used for feedback ------
		self.pfm.feedbackParameters['numberOfSamples']=self.pfm.scopeManager.sampleRate*\
								float(self.feedbackSampleTime.GetValue())*1e-3
		#------ maximum piezo step (clipping) ------
		self.pfm.feedbackParameters['clip']=N.array([\
				float(self.feedbackClippingX.GetValue())*1e-9,\
				float(self.feedbackClippingY.GetValue())*1e-9,\
				float(self.feedbackClippingZ.GetValue())*1e-9])
		#------ treshold (minimal offset before doing something)-----
		self.pfm.feedbackParameters['threshold']=N.array([\
			 	float(self.feedbackThresholdX.GetValue())*1e-9,\
				float(self.feedbackThresholdY.GetValue())*1e-9,\
				float(self.feedbackThresholdZ.GetValue())*1e-9])
		#------ setpoint  ------
		self.pfm.feedbackParameters['setpoint']=N.array([\
				float(self.feedbackSetpointX.GetValue())*1e-9,\
				float(self.feedbackSetpointY.GetValue())*1e-9,\
				float(self.feedbackSetpointZ.GetValue())*1e-9,
				0.0,0.0,0.0,0.0,0.0])

	def update(self, *args):
		if 'feedback' in args or args==[]:
			# setpoint
			self.feedbackSetpointX.SetValue(str(self.pfm.feedbackParameters['setpoint'][0]*1e+9))
			self.feedbackSetpointY.SetValue(str(self.pfm.feedbackParameters['setpoint'][1]*1e+9))
			self.feedbackSetpointZ.SetValue(str(self.pfm.feedbackParameters['setpoint'][2]*1e+9))
			# threshold
			self.feedbackThresholdX.SetValue(str(self.pfm.feedbackParameters['threshold'][0]*1e+9))
			self.feedbackThresholdY.SetValue(str(self.pfm.feedbackParameters['threshold'][1]*1e+9))
			self.feedbackThresholdZ.SetValue(str(self.pfm.feedbackParameters['threshold'][2]*1e+9))
			# clip
			self.feedbackClippingX.SetValue(str(self.pfm.feedbackParameters['clip'][0]*1e+9))
			self.feedbackClippingY.SetValue(str(self.pfm.feedbackParameters['clip'][1]*1e+9))
			self.feedbackClippingZ.SetValue(str(self.pfm.feedbackParameters['clip'][2]*1e+9))
			# gainP
			self.feedbackGainPX.SetValue(str(self.pfm.feedbackParameters['gainP'][0,0]))
			self.feedbackGainPY.SetValue(str(self.pfm.feedbackParameters['gainP'][1,1]))
			self.feedbackGainPZ.SetValue(str(self.pfm.feedbackParameters['gainP'][2,2]))
			# gainI
			self.feedbackGainIX.SetValue(str(self.pfm.feedbackParameters['gainI'][0,0]))
			self.feedbackGainIY.SetValue(str(self.pfm.feedbackParameters['gainI'][1,1]))
			self.feedbackGainIZ.SetValue(str(self.pfm.feedbackParameters['gainI'][2,2]))
			# number of samples
			self.feedbackSampleTime.SetValue(str(self.pfm.feedbackParameters['numberOfSamples']\
											/self.pfm.scopeManager.sampleRate*1e+3))
			# on Button
			#self.feedbackOnButton.SetValue(self.pfm.scopeManager.todoItems['feedback'][1])
			#self.feedbackOnButtonChange( self.pfm.scopeManager.todoItems['feedback'][1])
			
											