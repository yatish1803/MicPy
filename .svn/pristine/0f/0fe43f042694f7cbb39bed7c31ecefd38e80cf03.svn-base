from MicroscopyPython import Utilities
from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.wxGlade._Misc import _WavePlotDialog, _TranspositionDialog
import pylab as P
import wx


class WaveContextMenu:
	def __init__(self, parent, waveList, waveNameGetFunction, \
		linePlot = False, imagePlot = False, contourPlot = False, \
		scalarCut = False, waveSlice = False, surfacePlot = False, \
		displacedSurface = False, reduceDimensions = False, \
		save = False, saveHDF5 = False, reset = False, \
		transpose = False, writeToTifs = False, \
		writeToTifStack = False, writeToAvi = False, \
		writeToIgorTextFile = False, writeTo1dStream = False):
		
		self.parent = parent
		self.waveList = waveList
		self.waveNameGetFunction = waveNameGetFunction
		
		if linePlot:
			self.linePlotId = wx.NewId()
		
		if imagePlot:
			self.imagePlotId = wx.NewId()
		
		if scalarCut:
			self.waveScalarCutId = wx.NewId()
		
		if waveSlice:
			self.waveSliceId = wx.NewId()
		
		if surfacePlot:
			self.waveSurfacePlotId = wx.NewId()
		
		if displacedSurface:
			self.displacedSurfaceId = wx.NewId()
		
		if reduceDimensions:
			self.reduceDimensionsId = wx.NewId()
		
		if save:
			self.saveId = wx.NewId()
		
		if saveHDF5:
			self.saveHDF5Id = wx.NewId()
		
		if reset:
			self.resetId = wx.NewId()
		
		if transpose:
			self.transposeId = wx.NewId()
		
		if writeToTifs:
			self.writeToTifsId = wx.NewId()
		
		if writeToTifStack:
			self.writeToTifStackId = wx.NewId()
		
		if writeToAvi:
			self.writeToAviId = wx.NewId()
		
		if writeToIgorTextFile:
			self.writeToIgorTextFileId = wx.NewId()
		
		if writeTo1dStream:
			self.writeTo1dStreamId = wx.NewId()
	
	def onWaveContextMenu(self, evt):
		menu = wx.Menu()
		
		menuItems = [ \
		['linePlotId', \
			'show with M.wave1DPlot', self.onLinePlot],
		['imagePlotId', \
			'show with M.waveImagePlot', self.onImagePlot],
		['waveScalarCutId', \
			'show with M.waveScalarCut', self.onWaveScalarCut],
		['waveSliceId', \
			'slice wave', self.onWaveSlice],
		['waveSurfacePlotId', 'show with M.waveSurfacePlot', \
		 	self.onWaveSurfacePlot],
		['displacedSurfaceId', \
		 	'show with M.waveDisplacementSurface', \
		 	self.onDisplacementSurface], 
		['reduceDimensionsId', \
			'reduce dimensions', self.onReduceDimensions],
		['saveId', \
			'save to file (*.pkl)', self.onSave],
		['saveHDF5Id', \
			'save to file (*.h5)', self.onSaveHDF5],
		['transposeId', \
			'transpose', self.onTranspose],
		['resetId', \
			'reset wave', self.onReset],
		['writeToTifsId', \
			'write to TIFs', self.onWriteToTifs],
		['writeToTifStackId', \
			'write first dataset to TIF stack', self.onWriteToTifStack],
		['writeToAviId', \
			'save as compressed AVI', self.onWriteToAvi],
		['writeToIgorTextFileId', \
			'write to IGOR text file', self.onWriteToIgorTextFile],
		['writeTo1dStreamId', \
			'save as .MicPyVoltage', self.onWriteTo1dStream]]
		
		for item in menuItems:
			if hasattr(self, item[0]):
				id = getattr(self, item[0])
				menu.Append(id, item[1])
				self.parent.Bind(wx.EVT_MENU, item[2], id = id)
		
		self.parent.PopupMenu(menu)
		menu.Destroy()
	
	def _getParams(self, function):
		wave = self.waveList[self.waveNameGetFunction()]
		
		if function.__doc__ is not None:
			docstring = function.__doc__
		else:
			docstring = ''
		dialog = WavePlotDialog(self.parent, wave.dataLabels, docstring)
		dialog.ShowModal()
		return (wave, dialog)
	
	def onLinePlot(self, evt):
		from MicroscopyPython.Displays.Matplotlib import wave1dPlot
		(wave, dialog )  = self._getParams(wave1dPlot)
		
		if dialog.clickedDoit:
			if dialog.plotInNewFigure:
				P.figure()
			wave1dPlot(wave, dialog.selectedSet, **dialog.paramDict)
	
	def onImagePlot(self, evt):
		from MicroscopyPython.Displays.Matplotlib import waveImagePlot
		(wave, dialog )  = self._getParams(waveImagePlot)
		
		if dialog.clickedDoit:
			if dialog.plotInNewFigure:
				P.figure()
			waveImagePlot(wave, dialog.selectedSet, **dialog.paramDict)
	
	def onWaveScalarCut(self, evt):
		from MicroscopyPython.Displays.Matplotlib import waveScalarCut
		(wave, dialog )  = self._getParams(waveScalarCut)
		
		if dialog.clickedDoit:
			waveScalarCut(wave, dialog.selectedSet)
	
	def onWaveSlice(self, evt):
		from MicroscopyPython.Displays.Chaco import Chaco2dSlicer
		name = self.waveNameGetFunction()
		wave = self.waveList[name]
		
		if hasattr(self.parent, 'theoryController'):
			theoryController = self.parent.theoryController
		else:
			theoryController = None
		
		Chaco2dSlicer(wave, title = name, \
			theoryController = theoryController)
	
	def onWaveSurfacePlot(self, evt):
		from MicroscopyPython.Displays.Mayavi import waveSurfacePlot
		(wave, dialog) = self._getParams(waveSurfacePlot)
		
		if dialog.clickedDoit:
			waveSurfacePlot(wave, dialog.selectedSet, \
				**dialog.paramDict)
	
	def onDisplacementSurface(self, evt):
		from MicroscopyPython.Displays.Mayavi import waveDisplacementSurface
		name = self.waveNameGetFunction()
		wave = self.waveList[name]
		waveDisplacementSurface(wave, fill = False)
	
	def onReduceDimensions(self, evt):
		name = self.waveNameGetFunction()
		wave = self.waveList[name]
		self.waveList[name] = Wave.waveReduceDimensions(wave)
	
	def onSave(self, evt):
		name = self.waveNameGetFunction()
		wave = self.waveList[name]
		Utilities.store(wave, name)
	
	def onSaveHDF5(self, evt):
		name = self.waveNameGetFunction()
		wave = self.waveList[name]
		Wave.waveSaveAsHDF5(wave, name)
	
	def onTranspose(self, evt):
		name = self.waveNameGetFunction()
		TranspositionDialog(self.parent, self.waveList, name)
		
	def onReset(self, evt):
		name = self.waveNameGetFunction()
		Wave.waveReset(self.waveList[name])
	
	def onWriteToTifs(self, evt):
		from MicroscopyPython.DataStructures.Convert.Tiff import waveToTIFs
		name = self.waveNameGetFunction()
		wave = self.waveList[name]
		waveToTIFs(wave, name + '-tifs')
	
	def onWriteToTifStack(self, evt):
		from MicroscopyPython.DataStructures.Convert.Tiff import waveToTIFFStack
		name = self.waveNameGetFunction()
		wave = self.waveList[name]
		waveToTIFFStack(wave, 0, name)
	
	def onWriteToAvi(self, evt):
		from MicroscopyPython.DataStructures.Convert.ImageJ import waveToAvi
		name = self.waveNameGetFunction()
		wave = self.waveList[name]
		waveToAvi(wave, name)
	
	def onWriteToIgorTextFile(self, evt):
		from MicroscopyPython.DataStructures.Convert.Igor import \
			waveToIgorText
		name = self.waveNameGetFunction()
		wave = self.waveList[name]
		waveToIgorText(wave, name)
	
	def onWriteTo1dStream(self, evt):
		from MicroscopyPython.DataStructures.Convert.MicPyVoltage \
			import waveTo1dStream
		name = self.waveNameGetFunction()
		wave = self.waveList[name]
		selection = wave.dataLabels
		waveTo1dStream(wave, selection, name)


class WavePlotDialog(_WavePlotDialog):
	def __init__(self, parent, dataLabels, docstring = ''):
		_WavePlotDialog.__init__(self, parent = parent, \
		pos = parent.Position)
		self.datasetComboBox.AppendItems(dataLabels)
		self.datasetComboBox.SetSelection(0)
		
		toolTip = wx.ToolTip(docstring)
		self.parametersTextCtrl.SetToolTip(toolTip)
		
		self.clickedDoit = False
	
	def onDoit(self, evt):
		self.clickedDoit = True
		self.selectedSet = self.datasetComboBox.GetValue()
		self.plotInNewFigure = \
			[False, True][self.newFigureCheckBox.Get3StateValue()]
			
		paramText = self.parametersTextCtrl.GetValue().replace(' ', '')
		self.paramDict = {}
		if not len(paramText) == 0:
			list = paramText.split(';')
			for item in list:
				key, value = item.split('=')
				key = str(key)
				value = eval(value)
				self.paramDict[key] = value	
		self.Destroy()


class TranspositionDialog(_TranspositionDialog):
	def __init__(self, parent, waveList, name):
		_TranspositionDialog.__init__(self, parent = parent, \
			pos = parent.Position)
		self.Show()
		wave = waveList[name]
		self.coordinatesListBox.SetItems(wave.coordinateLabels)
		
		self.waveList = waveList
		self.waveName = name		
	
	def onUp(self, evt):
		position = self.coordinatesListBox.GetSelection()
		if position > 0:
			labels = self.coordinatesListBox.GetItems()
			label = labels.pop(position)
			labels.insert(position - 1, label)
			self.coordinatesListBox.SetItems(labels)
	
	def onDown(self, evt):
		position = self.coordinatesListBox.GetSelection()
		
		if position < \
			len(self.waveList[self.waveName].coordinateLabels) - 1 and \
			position > -1:
			
			labels = self.coordinatesListBox.GetItems()
			label = labels.pop(position)
			labels.insert(position + 1, label)
			self.coordinatesListBox.SetItems(labels)
		
	def onDoIt(self, evt):
		labels = self.coordinatesListBox.GetItems()
		wave = self.waveList[self.waveName]
		transposition = \
			Wave.waveGetDimensionsFromCoordinateLabels( \
			wave, labels)
		
		self.waveList[self.waveName] = \
			Wave.waveTranspose(wave, transposition)
		self.Destroy()
