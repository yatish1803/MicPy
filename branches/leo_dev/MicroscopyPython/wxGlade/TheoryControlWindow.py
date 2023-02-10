from MicroscopyPython import Settings, Utilities
from MicroscopyPython.Core import info
from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.DataStructures.Convert.MicPyMovie import \
	waveFromCameraStream
from MicroscopyPython.DataStructures.Convert.MicPyVoltage import \
	waveFrom1dStream
from MicroscopyPython.Displays import Matplotlib
from MicroscopyPython.Displays.Autoplot import autoPlot
from MicroscopyPython.wxGlade.Misc import WaveContextMenu
from _TheoryControlWindow import _TheoryControlWindow
import MicroscopyPython as M
import Theory
import numpy as N
import os
import pylab as P
import wx


class LoadDropTarget(wx.FileDropTarget):
	def __init__(self, theoryController):
		wx.FileDropTarget.__init__(self)
		self.theory = theoryController
	def OnDropFiles(self, x, y, filenames):
		for f in filenames:
			try:
				wave, name = Utilities.autoLoad(f)
				self.theory.addWave(wave, name)
			except IOError:
				info('TheoryController: could not load ' + f)

class TheoryControlWindow(_TheoryControlWindow):
	def __init__(self, theoryController, pos=(-1,-1)):
		_TheoryControlWindow.__init__(self, \
			parent = M.getShell(), pos = pos)
		
		self.theoryController = theoryController
		self.theoryController.controlWindow = self
		
		self.waveTreeCtrl.Bind(wx.EVT_CHAR, self.onWaveTreeChar)
		
		self.Show()
		
		self.waveContextMenu = WaveContextMenu( \
			parent = self, \
			waveList = self.theoryController.waves, \
			waveNameGetFunction = self.getSelectedWaveName, \
			linePlot = True, \
			imagePlot = True, scalarCut = True, waveSlice = True, \
			surfacePlot = True, displacedSurface = True, \
			reduceDimensions = True, save = True, saveHDF5 = True, \
			transpose = True, \
			writeToIgorTextFile = True, writeToTifs = True, \
			writeToTifStack = True, writeToAvi = True, \
			writeTo1dStream = True)
		self.waveTreeCtrl.Bind(wx.EVT_CONTEXT_MENU, \
			self.waveContextMenu.onWaveContextMenu)
		
		root = self.waveTreeCtrl.AddRoot('Waves')
		self.theoryNode = self.waveTreeCtrl.AppendItem(root, 'Theory')
		
		pfm = self.theoryController.pfm
		if pfm != None:
			channels = \
			   [repr(ch) for ch in pfm.scopeManager.channels]
			self.pfmChannelsListBox.SetItems(channels)
		
		dt = LoadDropTarget(self.theoryController)
		self.waveTreeCtrl.SetDropTarget(dt)

	def getSelectedWaveName(self):
		index = self.waveTreeCtrl.GetSelection()
		if not index.IsOk():
			return None
		name = self.waveTreeCtrl.GetItemText(index)
		return name
#	
#		index = self.waveListBox.GetSelection()
#		if index == -1:
#			return
#		return self.waveListBox.GetString(id)
	
	def getSelectedWave(self):
		index = self.waveTreeCtrl.GetSelection()
		if not index.IsOk():
			return None
		parent = self.waveTreeCtrl.GetItemParent(index)
		name = self.waveTreeCtrl.GetItemText(index)
		if parent == self.theoryNode:
			return self.theoryController.waves[name]
	
	def onLoad(self, evt):
		wildcard = "pickled wave (*.pkl)|*.pkl*|" \
		    "HDF5 wave (*.h5)|*h5|" \
			"Micpy voltage data (*.MicPyVoltage)|*.MicPyVoltage|" \
			"Micpy movie (*.MicPyMovie)|*.MicPyMovie"
		
		dialog = wx.FileDialog(self, \
			message = "Choose a file to load", wildcard = wildcard, \
			defaultDir = os.getcwd(), style = wx.OPEN | wx.CHANGE_DIR)
		
		if dialog.ShowModal() == wx.ID_OK:
			filename = dialog.GetFilename()
			if filename[-12:] == 'MicPyVoltage':
				name = filename[:-13]
				wave = waveFrom1dStream(name)
				self.theoryController.addWave(wave, name)
			elif filename[-3:] == 'pkl':
				name = filename[:-4]
				wave = Utilities.load(name)
				self.theoryController.addWave(wave, name)
			elif filename[-10:] == 'MicPyMovie':
				name = filename[:-11]
				movie, timeline = waveFromCameraStream(name)
				self.theoryController.addWave(movie, name)
				self.theoryController.addWave(timeline, \
					name + '_timeline')
			elif filename[-2:] == 'h5':
				name = filename[:-3]
				wave = Wave.waveLoadFromHDF5(name)
				self.theoryController.addWave(wave, name)

	def onLoadAllWaves(self, evt):
		self.theoryController.loadAllWaves()
	
	def onClear(self, evt):
		self.theoryController.clearWaveList()
	
	def onLoadExternalWaves(self, evt):
		self.theoryController.importWaves()
	
	def onWaveToShell(self, evt):
		waveName = self.getSelectedWaveName()
		shellName = self.shellNameTextCtrl.GetValue()
		self.theoryController.waveToShell(waveName, shellName)
	
	def onWaveSelection(self, evt):
		wave = self.getSelectedWave()
		if wave == None:
			description = ''
			dataLabels = []
			coordinateLabels = []
		else:
			description = repr(wave)
			dataLabels = wave.dataLabels
			coordinateLabels = wave.coordinateLabels
		
		self.waveDescriptionLabel.SetLabel(description)
		self.waveSelectionListBox.Clear()
		self.waveSelectionListBox.AppendItems(dataLabels)
		
		self.contrastPlotDatasetComboBox.SetItems(dataLabels)
		if len(dataLabels) > 0:
			self.contrastPlotDatasetComboBox.SetSelection(0)
		
		for listBox in [
			self.make1DDimensionListBox, \
			self.contourDimensionListBox, \
			self.centerOfMassDimensionListBox, \
			self.sliceDimensionListBox, \
			self.offsetSubtractionDimensionComboBox]:
			
			listBox.SetItems(coordinateLabels)
			if len(dataLabels) > 0:
				listBox.SetSelection(0)
		
		self.updateDfLabel()
		self.updatePsdDfLabel()
	
	def onDatasetDoubleClick(self, evt):
		wave = self.getSelectedWave()
		if not wave == None:
			index = self.waveSelectionListBox.GetSelections()[0]
			autoPlot(wave, index)
	
	def onWaveTreeChar(self, evt):
		if evt.GetKeyCode() == wx.WXK_DELETE:
			name = self.getSelectedWaveName()
			if name:
				self.theoryController.delWave(name)
	
	def getSelectedDatasets(self, selectionListBox):
		selectedLabels = []
		selection = selectionListBox.GetSelections()
		labels = selectionListBox.GetItems()
		
		if len(selection) == 0:
			selection = range(len(labels))
		
		for sel in selection:
			selectedLabels.append(labels[sel])
		
		return selectedLabels
	
	def onScalingCheckbox(self, evt):
		if [False, True] \
			[self.scaleSensitivityCheckBox.Get3StateValue()]:
			self.scalingTextCtrl.Disable()
		else:
			self.scalingTextCtrl.Enable()
		
	def onScale(self, evt):
		waveName = self.getSelectedWaveName()
		
		if [False, True] \
			[self.scaleSensitivityCheckBox.Get3StateValue()]:
			scaling = 1.0 / N.array(\
				self.theoryController.calibrationData['sensitivity'])
		else:
			scalingStrings = \
				self.scalingTextCtrl.GetValue().split(',')
			scaling = [float(item) for item in scalingStrings]
		
		selection = self.getSelectedDatasets(self.waveSelectionListBox)
		
		newWaveName = waveName + \
		 	self.scalingNameExtensionTextCtrl.GetValue()
		
		if newWaveName == waveName:
			inplace = True
		else:
			inplace = False
		
		self.theoryController.addWave(Wave.waveScale( \
			self.theoryController.waves[waveName], \
			selection, scaling, inplace), newWaveName)
	
	def onMake1D(self, evt):
		waveName = self.getSelectedWaveName()
		wave = self.theoryController.waves[waveName]
		
		selection = self.getSelectedDatasets(self.waveSelectionListBox)
		
		dimension = self.make1DDimensionListBox.GetSelection()
		
		newName = waveName + \
			self.make1DNameExtensionTextCtrl.GetValue()
		
		if newName == waveName:
			useHarddisk = True
		else:
			useHarddisk = False
		
		result = Wave.waveMake1D(wave, selection, dimension, \
													useHarddisk)
		self.theoryController.addWave(result, newName)
	
	def onSlice(self, evt):
		name = self.getSelectedWaveName()
		wave = self.theoryController.waves[name]
		
		newName = name + self.sliceNameExtensionTextCtrl.GetValue()
		dimension = self.sliceDimensionListBox.GetSelection()
		
		limits = []
		for textCtrl in (self.sliceStartTextCtrl, \
		 self.sliceStopTextCtrl, self.sliceStepTextCtrl):
			content = textCtrl.GetValue()
			if content == '':
				limits.append(None)
			else:
				limits.append(float(content))
		
		width = int(self.sliceWidthTextCtrl.GetValue())
		
		result = Wave.waveSlice(wave, dimension, \
		 limits[0], limits[1], limits[2], width)
		
		self.theoryController.addWave(result, newName)
		
	def onResample(self, evt):
		waveName = self.getSelectedWaveName()
		wave = self.theoryController.waves[waveName]
		
		templateName = \
			self.resampleTemplateComboBox.GetStringSelection()
		template = self.theoryController.waves[templateName]
		
		newName = waveName + self.resampleTextCtrl.GetLineText(0)
		
		result = Wave.waveResample(wave, template)
		self.theoryController.addWave(result, newName)
	
	def onHistogramStyle(self, evt):
		style = self.histogramStyleRadioBox.GetStringSelection()
		if style == 'number of bins':
			self.histogramExtensionTextCtrl.Disable()
		else:
			self.histogramExtensionTextCtrl.Enable()
	
	def onWaveHistogram(self, evt):
		waveName = self.getSelectedWaveName()
		wave = self.theoryController.waves[waveName]
		datasets = self.getSelectedDatasets(self.waveSelectionListBox)
		newName = self.histogramNameTextCtrl.GetLineText(0)
		
		style = self.histogramStyleRadioBox.GetStringSelection()
		if style == 'number of bins':
			bins = int(self.binsizeTextCtrl.GetLineText(0))
			histogram = Theory.waveHistogram(wave, datasets, bins)
		else:
			binsize = float(self.binsizeTextCtrl.GetLineText(0))
			extension = \
				float(self.histogramExtensionTextCtrl.GetLineText(0))
			histogram = Theory.waveEquallySpacedHistogram(wave, \
				datasets, binsize, extension)
					
		self.theoryController.addWave(histogram, newName)
	
	def onSlidingAverage(self, evt):
		waveName = self.getSelectedWaveName()
		wave = self.theoryController.waves[waveName]
		
		newName = waveName + \
		 self.slidingAverageNameExtensionTextCtrl.GetValue()
		
		n = int(self.slidingAverageNTextCtrl.GetValue())
		
		selection = self.getSelectedDatasets(self.waveSelectionListBox)
		result = Theory.waveSlidingAverage(wave, selection, n)
		self.theoryController.addWave(result, newName)
	
	def onCenterOfMass(self, evt):
		waveName = self.getSelectedWaveName()
		wave = self.theoryController.waves[waveName]
		
		newName = waveName + \
			self.centerOfMassNameTextCtrl.GetLineText(0)
		
		dimension = self.centerOfMassDimensionListBox.GetSelection()
		
		result = Theory.waveCenterOfMass(wave, dimension)
		self.theoryController.addWave(result, newName)
	
	def updateWaveList(self):
		waveNames = self.theoryController.waves.keys()
		waveNames.sort()
		
		for item in [self.emptyWaveComboBox, \
			self.relativeToAbsoluteCoordinatesComboBox, \
			self.resampleTemplateComboBox, self.scanWaveComboBox]:
			item.Clear()
			item.AppendItems(waveNames)
		
		self.waveTreeCtrl.DeleteChildren(self.theoryNode)
		for name in waveNames:
			self.waveTreeCtrl.AppendItem(self.theoryNode, name)
		
	def updateExternalWaveList(self):
		self.externalWaveListBox.Clear()
		self.externalWaveListBox.AppendItems( \
			self.theoryController.externalWaves.keys())
	
	def onPsdNFFT(self, evt):
		nFFT = self.getPsdNFFT()
		self.psdNFFTLabel.SetLabel(str(nFFT))
		self.updatePsdDfLabel()
	
	def updatePsdDfLabel(self):
		wave = self.getSelectedWave()
		if wave == None:
			return
		if wave.nDims != 1:
			return
		dt = wave.dx[0]
		fMax = 0.5 / dt
		df = fMax / (self.getPsdNFFT() / 2.0)
		self.psdDfLabel.SetLabel(str(N.round(df, 2)))
	
	def getPsdNFFT(self):
		exponent = self.psdNFFTSpinCtrl.GetValue()
		return 2 ** exponent
	
	def onPsd(self, evt):
		wave = self.getSelectedWave()
		
		name = self.getSelectedWaveName()
		extension = self.psdNameExtensionTextCtrl.GetValue()
		newName = name + extension
		
		selection = self.getSelectedDatasets(self.waveSelectionListBox)
		
		nFFT = self.getPsdNFFT()
		
		keepDC = [False, True] \
			[self.psdZeroFrequencyCheckBox.Get3StateValue()]
		rectWindow = [False, True] \
			[self.psdRectWindowCheckBox.Get3StateValue()]		
		
		result = Theory.wavePsd(wave, nFFT, selection, keepDC, \
			rectWindow)
		self.theoryController.addWave(result, newName)
	
	def onNFFTChange(self, evt):
		nFFT = self.getNFFT()
		self.calibrationNFFTLabel.SetLabel(str(nFFT))
		self.updateDfLabel()
	
	def updateDfLabel(self):
		wave = self.getSelectedWave()
		if wave == None:
			return
		if wave.nDims != 1:
			return
		dt = wave.dx[0]
		fMax = 0.5 / dt
		df = fMax / (self.getNFFT() / 2.0)
		self.calibrationDfLabel.SetLabel(str(N.round(df, 2)))
	
	def getNFFT(self):
		exponent = self.calibrationNFFTSpinCtrl.GetValue()
		return 2 ** exponent
	
	def onLangevinCalibration(self, evt):
		fluctuations = self.getSelectedWaveName()
		selection = self.getSelectedDatasets(self.waveSelectionListBox)
		nFFT = self.getNFFT()
		eta = float(self.calibrationEtaTextCtrl.GetValue())
		radius = float(self.calibrationRTextCtrl.GetValue())
		gamma = Theory.stokesDrag(eta, radius)
		temperature = float(self.calibrationTemperatureTextCtrl. \
			GetValue())
		bins = int(self.calibrationBinsTextCtrl.GetValue())
		zChannel = int(self.calibrationZChannelTextCtrl.GetValue())
		maxFreq = float(self.calibrationMaxFreqTextCtrl.GetValue())
				
		self.theoryController.langevinCalibration(fluctuations, \
			selection, nFFT, gamma, temperature, bins, zChannel, maxFreq)
		
		self.updateCalibrationDisplay()
	
	def updateCalibrationDisplay(self):
		frequencies, stiffness, sensitivity = '', '', ''
		
		cal = self.theoryController.calibrationData
		
		for index in range(len(cal['cornerFrequency'])):
			
			frequencies += str( \
				int(N.round(cal['cornerFrequency'][index]))) + ', '
			
			stiffness += str(N.round( \
				1e6 * cal['stiffness'][index], 2))[:5] + ', '
			
			sensitivity += str( \
				N.round(1e-6 * cal['sensitivity'][index], 2))[:5] + ', '
			
		self.calibrationF0Label.SetLabel(frequencies[:-2])
		self.calibrationStiffnessLabel.SetLabel(stiffness[:-2])
		self.calibrationSensitivityLabel.SetLabel(sensitivity[:-2])
	
	def onShowStiffness(self, evt):
		Matplotlib.plotLangevinCalibrationResults( \
			self.theoryController.calibrationData, stiffness = True, \
			sensitivity = False)
	
	def onShowSensitivity(self, evt):
		Matplotlib.plotLangevinCalibrationResults( \
			self.theoryController.calibrationData, \
			stiffness = False, sensitivity = True)
	
	def onAssignSensitivityToPFM(self, evt):
		channelNumbers = self.pfmChannelsListBox.GetSelections()
		sens = self.theoryController.calibrationData['sensitivity']
		assert len(channelNumbers) == len(sens)
		
		for i in range(len(channelNumbers)):
			ch = self.theoryController.pfm. \
			   scopeManager.channels[channelNumbers[i]]
			self.theoryController.pfm.setSensitivity(sens[i], ch)			
	
	def onContrastEvaluation(self, evt):
		name = self.getSelectedWaveName()
		
		wave = self.theoryController.waves[name]
		selection = self.getSelectedDatasets(self.waveSelectionListBox)
		
		assert len(selection) == 1
		selection = selection[0]
		dimension = self.contrastDimensionSpinCtrl.GetValue()
		mode = ['maximum', 'minimum'] \
			[self.contrastModeRadioBox.GetSelection()]
		linewidth = self.contrastWidthSpinCtrl.GetValue()
		
		results = Theory.waveContrastEvaluation(wave, selection, \
			dimension, mode, linewidth)
		
		plot = [False, True][self.contrastPlotCheckBox.Get3StateValue()]
		if plot:
			newFigure = [False, True][self.contrastNewFigureCheckBox. \
				Get3StateValue()]
			if newFigure:
				P.figure(figsize = \
					Settings.Display.FigureParameters.longFigureSize)
			plotSelection = self.contrastPlotDatasetComboBox.GetValue()
			# We need the index because the labels have changed during
			# waveContrastEvaluation.
			plotSelection = Wave.waveGetIndicesFromSelection( \
				wave, [plotSelection])[0]
			Matplotlib.plotContrastResults(results, plotSelection)
		
		savelist = [
			['layer', \
			self.contrastLayerSaveCheckBox, self.contrastLayerTextCtrl],
			['line1', \
			self.contrastLine1SaveCheckBox, self.contrastLine1TextCtrl],
			['line2', \
			self.contrastLine2SaveCheckBox, self.contrastLine2TextCtrl]]
		
		for item in savelist:
			if [False, True][item[1].Get3StateValue()]:
				saveName = name + item[2].GetLineText(0)
				self.theoryController.addWave(results[item[0]], saveName)
	
	def onOffsetSubtraction(self, evt):
		name = self.getSelectedWaveName()
		wave = self.theoryController.waves[name]
		newName = name + self.offsetSubtractionNameTextCtrl.GetValue()
		selection = self.getSelectedDatasets(self.waveSelectionListBox)
		dimension = \
		 self.offsetSubtractionDimensionComboBox.GetSelection()
		mode = self.offsetSubtractionModeRadioBox.GetStringSelection()
		
		result = Theory.waveSubtractOffset(wave, selection, dimension, \
													mode)
		
		self.theoryController.addWave(result, newName)
	
	def onContour(self, evt):
		name = self.getSelectedWaveName()
		wave = self.theoryController.waves[name]
		
		newName = name + self.contourNameTextCtrl.GetValue()
		
		threshold = float(self.contourThresholdTextCtrl.GetValue())
		
		dimension = self.contourDimensionListBox.GetSelection()
		
		inverted = [False, True] \
			[self.contourInversionCheckBox.Get3StateValue()]
		
		result = Theory.waveContour( \
			wave, threshold, dimension, inverted)
		self.theoryController.addWave(result, newName)
	
	def onEmptyWave(self, evt):
		name = self.emptyWaveComboBox.GetStringSelection()
		if name == '':
			return
		empty = self.theoryController.waves[name]
		
		self.emptyWaveSelectionListBox.Clear()
		self.emptyWaveSelectionListBox.AppendItems(empty.dataLabels)		
	
	def onProcessScans(self, evt):
		waveName = self.getSelectedWaveName()
		scan = self.theoryController.waves[waveName]
		
		name = self.emptyWaveComboBox.GetStringSelection()
		empty = self.theoryController.waves[name]
		
		newName = waveName + \
			self.scanNameExtensionTextCtrl.GetValue()
		
		if newName == waveName:
			inplace = True
		else:
			inplace = False
				
		scanSelection = \
			self.getSelectedDatasets(self.waveSelectionListBox)
		emptySelection = \
			self.getSelectedDatasets(self.emptyWaveSelectionListBox)		
			
		sens = self.theoryController.calibrationData['sensitivity']
		
		result = Theory.processScans(scan, scanSelection, empty, \
											emptySelection, sens, inplace)
	
		self.theoryController.addWave(result, newName)
	
	def onProbeConvolution(self, evt):
		name = self.getSelectedWaveName()
		wave = self.theoryController.waves[name]
		
		newName = name + \
			self.probeConvolutionNameTextCtrl.GetLineText(0)
		
		radius = \
			float(self.probeConvolutionRadiusTextCtrl.GetLineText(0))
		
		mode = self.probeConvolutionModeRadioBox.GetStringSelection()
		
		result = Theory.probeConvolution(wave, radius, mode)
		self.theoryController.addWave(result, newName)
	
	def onVectorLength(self, evt):
		waveName = self.getSelectedWaveName()
		wave = self.theoryController.waves[waveName]
		
		newName = waveName + self.vectorLengthTextCtrl.GetLineText(0)
			
		selection = self.getSelectedDatasets(self.waveSelectionListBox)
		
		self.theoryController.addWave( \
			Theory.waveVectorLength(wave, selection), newName)
	
	def onWaveApplyReduction(self, evt):
		waveName = self.getSelectedWaveName()
		wave = self.theoryController.waves[waveName]
		
		newName = waveName + self.reductionNameTextCtlr.GetValue()
		
		fName = self.reductionFunctionComboBox.GetStringSelection()
		function = {'mean' : N.mean, 'std' : N.std, 'max' : N.max, \
					'min' : N.min}[fName]
		
		dimension = self.reductionDimensionSpinCtrl.GetValue()
		
		result = Wave.waveApplyReduction(wave, function, \
																dimension)
		
		self.theoryController.addWave(result, newName)
	
	def onRelativeToAbsolute(self, evt):
		waveName = self.getSelectedWaveName()
		wave = self.theoryController.waves[waveName]
		
		selection = self.getSelectedDatasets(self.waveSelectionListBox)
		
		name = self.relativeToAbsoluteCoordinatesComboBox. \
			GetStringSelection()
		if name == '':
			coordinates = None
		else:
			coordinates = self.theoryController.waves[name]
		
		newName = waveName + \
			self.relativeToAbsoluteNameExtensionTextCtrl.GetValue()
		
		if newName == waveName:
			inplace = True
		else:
			inplace = False
		
		result = Theory.waveRelativeToAbsolute(wave, selection, \
			coordinates, inplace)
		
		self.theoryController.addWave(result, newName)
	
	def onSortStreamWave(self, evt):
		waveName = self.getSelectedWaveName()
		wave = self.theoryController.waves[waveName]
		selection = self.getSelectedDatasets(self.waveSelectionListBox)
		
		newName = self.sortedStreamNameTextCtrl.GetValue()
		scanWaveName = self.scanWaveComboBox.GetStringSelection()
		
		scanWave = self.theoryController.waves[scanWaveName]
		
		result, reference = \
			Theory.sortStreamWave(wave, selection, scanWave)
		self.theoryController.addWave(result, newName)
		if reference != None:
			self.theoryController.addWave(reference, newName + 'Ref')