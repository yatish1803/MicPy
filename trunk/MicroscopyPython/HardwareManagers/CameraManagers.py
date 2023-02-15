#===============================================================================
# ***** CameraManagers.py *****
#===============================================================================

from MicroscopyPython import Core, Utilities
from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.DataStructures.Convert.MicPyMovie import \
	waveFromCameraStream
from MicroscopyPython.DataStructures.HDF5ImageStack import HDF5ImageStack
from MicroscopyPython.DataStructures.TiffFolder import TiffFolder
from MicroscopyPython.Displays.Chaco import Wave1dPlotWindow
from MicroscopyPython.Displays.Matplotlib import waveImagePlot
from MicroscopyPython.HardwareManagers import HardwareManager
from MicroscopyPython.ImageProcessing import getContrastFast
import MicroscopyPython.CoordinateTransforms as cct #camera coordinate transforms
from time import sleep
import MicroscopyPython as M
import numpy as N
import scipy.fftpack
import threading as Th
import os
import pylab as P


class CameraManager(HardwareManager):
	"""HardwareManager to manage frame acquisition and display.
	
	The CameraManager is used to have a live display of camera
	frame data. It will continuously acquire frames and pass them
	to a VTK2dWindow.
	
	It is possible to extend the todo-lists of this manager to
	do image processing with the acquired frames. However, this
	will slow down the live display. An alternative is to get
	frames with the getFrame method and do the image processing
	in another thread."""
	def __init__(self, camera, windows, displayManager = 'wx'):
		"""CameraManager.
		
		camera: camera to acquire frames from
		
		windows: a list of VTK2dWindow objects to display frames on
		
		displayManager: Manager for displays like cameraWindow. 
			Options:
			- None: The CameraManager itself manages displays. Use this 
				option, if other CPU-consuming threads are running. 
			- 'wx': A WxTimedManager is	used. Use this option, if items of 
				this CameraManager are important to be processed fast or 
				regularly.
		"""
		HardwareManager.__init__(self)
		
		self.camera = camera
		self.cameraWindowList = []
		self.imagePipelines = []
		
		if type(windows) != type([]):
			windows = [windows]
		for win in list(windows):
			self._addWindow(win)
		
		# backwards compatibility
		self.cameraWindow = self.getWindow()
		
		for win in self.cameraWindowList: 
			if win.StatusBar is not None:
				win.StatusBar.SetFieldsCount(5)
				win.win.todoOnMotion.append(self.updateStatusBar)
		
		self.setParams(self.camera.expTime, self.camera.region, \
			self.camera.binning, self.camera.sequentialMode, \
			waitForSuccess = False)
		
		# current consensus: methods of the camera manager are inserted here, but
		# not actively (=False); methods of other classes not
		self.todoItems = {
			'startAcquisition' : [self._acquireFrame, True], \
			'waitForAcquisition' : [self._waitForAcquisition, True], \
			'saveFrame' : [self._saveFrame, True], \
			'stream' : [self._streamToHD, False], \
			'computeLinescans' : [self._computeLinescans, False], \
			'computeContrast' : [self._computeContrast, False], \
			'computeHistogram' : [self._computeHistogram, False]}
		
		self.todoOften = [
			'startAcquisition', \
			'waitForAcquisition', \
			'saveFrame', \
			'stream', \
			'computeContrast', \
			'computeHistogram', \
			'computeLinescans']
		
		displayItems = {
				'displayLinescans' : [self._displayLinescans, False], \
				'updateCameraWindow' : [self._sendToCameraWindow, True], \
				'updateCameraFFTWindow' : [self._sendToCameraFFTWindow, False], \
				'displayContrast' : [self._displayContrast, False], \
				'displayHistogram' : [self._displayHistogram, False]}
		
		displayTodoOftenList = [
				'updateCameraWindow', \
				'updateCameraFFTWindow', \
				'displayContrast', \
				'displayHistogram', \
				'displayLinescans']
		
				
		#Additional Threads and Events for data processing
		self.processDataEvents = {
 		'fftProcessingRunning' : Th.Event(),
 		'fftProcessingThreadRunning' : Th.Event()}
		self.processDataEvents['fftProcessingRunning'].clear()
		self.processDataEvents['fftProcessingThreadRunning'].set()
		
		self.processFFTDataThread = Th.Thread(target = self.processFFTDataThreadFunc, name = 'Process FFT data')
		self.processFFTDataThread.start()
			
		
		if displayManager == None:
			for k, i in displayItems.iteritems():
				self.todoItems[k] = i
			self.todoOften.extend(displayTodoOftenList)
			self.displayManager = None
		else: 
			if displayManager == 'wx':
				from WxTimedManager import WxTimedManager
				DisplayManager = WxTimedManager
			else:
				raise NotImplementedError
			self.displayManager = DisplayManager()
			self.displayManager.todoItems = displayItems
			self.displayManager.todoOften = displayTodoOftenList
			self.displayManager.start()
			M.getShell().todoOnClose.append(self.displayManager.stop)
		
		self.frame = N.zeros(self.camera.getFrameSize().astype(int), dtype=N.int16)
		
		self.regions = {}
		
		self.images = {}
		self.movies = {}
		self.timelines = {}
		self.isStreaming = False
		
		# start: image statistics
		self.linescanSetups = {}
		
		self.histogramSetup = {}
		self.camBitDepth = None
		self.histogramWindow = None
		self.yRangeHistHigh = 0
		
		self.contrastWindow = None
		data = N.zeros((1,50))
		self.contrastWave = Wave.Wave(data, ['contrast'], [0], [1], ['index'])
		self.contrastWave.indices[0] = -1
		# end: image statistics
		
		self.oldFrame = N.zeros((2, 2), dtype = N.int32)
		self.background = N.zeros((2, 2), dtype = N.int32)
		self.setTemporalDifferentiationDisplay('off')
		
		self.continuousAutoscale = False
		self.autoExpTime = False
		self.bitDepthAdaptation = False #automatic adaptation
		
		self.timeOutAtExit = None 	#amount of seconds to wait before forcing the shutdown
									#of the camera manager. if None wait infinitely for close
									#functions to return
		
		self.todoOnLeftDown = self.cameraWindowList[0].win.todoOnLeftDown
		for win in self.cameraWindowList:
			win.win.todoOnLeftDown = self.todoOnLeftDown
		
		Core.atExit(self.setState, 'stop', True)
		Core.atExit(self.camera.close)
		
		self.axisCrossCenter=False

	def appendToTodoOnLeftDown(self, function):
		self.todoOnLeftDown.append(function)
			
	def isTodoItemOn(self, item):
		"""Returns whether a todoItem is on."""
		if item in self.todoItems:
			on = self.todoItems[item][1]
		else:
			on = self.displayManager.todoItems[item][1]
		return on
	
	def _switchOnTodoItem(self, item, on = True):
		"""Switch on or off an item of the todoOften-list.
		
		This method is meant to be placed in the todoOnce-list. Do not
		call it explicitely. See L{HardwareManager.switchOnTodoItems}.
		
		@param item:	The item to be switched. It has to be listed in
		the todoItems-dictionary of this HardwareManager.
		@type item:	String
		
		@param on:	See L{HardwareManager.switchOnTodoItems}."""
		if self.displayManager and self.displayManager.todoItems.has_key(item):
			self.displayManager.todoItems[item][1] = on
		else:
			self.todoItems[item][1] = on
		self.updateControlWindow('todoItemListCtrl')
	
	def iterTodoOftenList(self):
		i = 0
		for item in self.todoOften:
			yield i, item, self.todoItems[item][1]
			i += 1
		if self.displayManager != None:
			for item in self.displayManager.todoOften:
				yield i, item, self.displayManager.todoItems[item][1]
				i += 1
	
	def _addWindow(self, window):
		self.cameraWindowList.append(window)
		self.imagePipelines.append(window._getImagePipeline(0))
	
	def _addImagePipeline(self, window):
		window._addImagePipeline()
		self.imagePipelines.append( \
			window._getImagePipeline( \
				window.getNumberImagePipelines() - 1))
	
	def _removeImagePipeline(self, index):
		self.imagePipelines.pop(index)
	
	def _appendImagePipeline(self, window, index):
		self.imagePipelines.append(window._getImagePipeline(index))
		
	def getWindow(self, index=0):
		return self.cameraWindowList[index]
	
	def getImagePipeline(self, index = 0):
		return self.imagePipelines[index]
		
	def _acquireFrame(self):
		self.camera.acquireFrame()
	
	def _waitForAcquisition(self):
		self.camera.waitForAcquisition()
	
	def updateStatusBar(self, pos):
		
		for win in self.cameraWindowList:
			coords = cct.wxIndicesToCoordinates(self.camera, win, pos) * 1e6
			text = 'coords (um): %.4g, %.4g' % tuple(coords)
		
			win.StatusBar.SetStatusText(text, 1)
			
			indices = cct.wxIndicesToFrameIndices(self.camera, win, pos)
			try:
				value = 'value: ' + str(self.frame[tuple(indices)])
			except IndexError:
				value = 'no value'
			win.StatusBar.SetStatusText(value, 2)
			
			win.StatusBar.SetStatusText("binning: " + str(self.camera.binning[0]) + \
								"x" + str(self.camera.binning[1]),3)
			
			magArray = win.getMagnification()
			win.StatusBar.SetStatusText("mag: " + ", ".join("%.2f" % x for x in magArray),4)
	
	def setState(self, state, waitForStateReached = True):
		"""Change the state of this CameraManager.
		
		The CameraManager is a HardwareManager and can be in
		one of the states 'on', 'off' or 'stop'."""
		
		if self.displayManager != None and state == 'off':
			self.displayManager.stop()
		HardwareManager.setState(self, state, \
			waitForStateReached,self.timeOutAtExit)
		if self.displayManager != None and state == 'on':
			self.displayManager.start()
		self.appendTodoOnceItem(lambda: self.updateControlWindow('setState'))	
	
	def openCloseCamera(self, open = True, updateGUI = True):
		"""Open or close the camera.
		
		When open is True, this method will call self.camera.open.
		When open is False, this method will change the state of the
		CameraManager to 'off' and call self.camera.close."""
		
		if open:
			self.camera.open()
			if updateGUI and self.controlWindow:
				pass
			
			return
		
		# else:
		self.setState('off')
		self.camera.close()
		
		if updateGUI and self.controlWindow:
			pass
	
	def autoscale(self, window, upper = True, lower = True):
		"""Autoscale the given window to the data displayed.
		
		This method will place the autoscale() method of the given
		window in the todoOnce list. This will adapt the color range of
		the window to the displayed data to maximize contrast.
		
		@param window: The display window to be autoscaled.
		@type window: VTK2dWindow
		
		@param upper: Defines, if the upper range is autoscaled.
		@type upper: Bool
		
		@param lower: Defines, if the upper range is autoscaled.
		@type lower: Bool"""
		
		self.todoOnce.append( \
			lambda : self._autoscale(window, upper, lower))
		
		self.todoOnce.append(lambda: self.updateControlWindow('autoscale'))
	
	def _autoscale(self, window, upper = True, lower = True):
		# window can be removed. Has to be done in
		# CameraControlWindow.py, too.
		
		"""Autoscale the given window to the data displayed.
		
		This method is meant to be placed in the todoOnce list by
		self.autoscale. Do not call it explicitely."""
		for pipeline in self.imagePipelines:
			pipeline.autoscale(upper, lower)
	
	def getFrame(self):
		"""Return a recent frame.
		
		This method will insert the self._saveFrame method
		to the todoOnce-list. The self._saveFrame method will
		save a copy of the current pixel data to 
		self.frame. This function will return self.frame."""
		self.todoOnce.append( \
			self._saveFrame)
		
		self.waitTodoOnceEmpty()
		
		return self.frame
	
	def getDataLabel(self):
		timeString = repr(self.camera.getLastAcquisitionTime()).replace('.', '_')
		return 'pixelValues' + timeString		
	
	def _setWindowSize(self):
		region = self.camera.region
		binning = self.camera.binning
		for win in self.cameraWindowList:
			if not win.dynamicResize:
				win.setSize(( \
					(region[3] - region[2] + 1 ) / binning[1],
					(region[1] - region[0] + 1 ) / binning[0]))
		
	def setParams(self, expTime, region, binning, \
		sequentialMode, waitForSuccess = True):
		"""Sets the camera- and cameraWindow-parameters via the toDo-
		once list."""
		self.switchOnTodoItems(['startAcquisition'], on = sequentialMode)
		self.appendTodoOnceItem(self.camera.setParams, \
				expTime = expTime, region = region, \
				binning = binning, sequentialMode = sequentialMode)
		self.appendTodoOnceItem(self._setWindowSize)
		for win in self.cameraWindowList:
			if win.axesShown:
				self.appendTodoOnceItem(win.setAxes, self.camera.getPixelSize())
			else:
				self.appendTodoOnceItem(win.setAxes, None)
		
		if waitForSuccess:
			self.waitTodoOnceEmpty()
			
		self.appendTodoOnceItem(self.updateControlWindow, 'setParams')
	
	def setMode(self, sequentialMode, waitForSuccess = True):
		self.setParams(self.camera.expTime, self.camera.region, \
			self.camera.binning, sequentialMode, \
			waitForSuccess = waitForSuccess)
	
	def setExpTime(self, expTime, waitForSuccess = True):
		self.setParams(expTime, self.camera.region, \
			self.camera.binning, self.camera.sequentialMode, \
			waitForSuccess)
	
	def setAutoExpTime(self, enable=True):
		"""Exposure time is adjusted automatically.
		"""
		if 'autoExpTime' not in self.todoOften:
			self.insertTodoItem('autoExpTime', None, self._autoExpTime)
		self.autoExpTime = enable
		self.switchOnTodoItems('autoExpTime', on=enable)
		self.updateControlWindow('setExpTime')
	
	def _autoExpTime(self):
		maxExpTime = 5 # 5 seconds is a reasonable value
		intensity = self.frame.max()
		cam = self.camera
		diff = cam.maxValue - intensity - 1
		if diff > 0:
			if diff < 0.1 * cam.maxValue:
				return # difference not significant
			expTime = cam.expTime * (0.9 + 1.0 * diff / cam.maxValue)
		else:
			# estimate factor by counting saturated pixels
			subFrame = self.frame[::5,::5]
			count = N.sum(subFrame == cam.maxValue)
			expTime = cam.expTime * (0.9 - 1.0 * count / subFrame.size)
		if expTime < maxExpTime:
			self.setExpTime(expTime, waitForSuccess=False)
		else:
			Core.info('CameraManager._autoExpTime() is limited to {0}s.' \
				.format(maxExpTime))
	
	def setRegion(self, region, waitForSuccess = True):
		"""Sets the camera region via the toDo-once list."""
		self.setParams(self.camera.expTime, region, \
			self.camera.binning, self.camera.sequentialMode, \
			waitForSuccess = waitForSuccess)
	
	def displaceRegion(self, displacement, waitForSuccess = True):
		"""Displace the center of the acquisition region.
		
		This method will call setRegion, so that the size of the
		acquisition region will not change, but the center will move
		according to the given displacement (x, y) in meters.
		camera.magnification is used."""
		
		displacement = N.asarray(displacement)
		flip = N.where(self.camera.flipped, -1, 1)
		dispPixel = displacement / self.camera.magnification * flip
		newRegion = self.camera.getAllowedCameraRegion( \
			self.camera.region - dispPixel[[0, 0, 1, 1]])
		
		self.setRegion(newRegion, waitForSuccess)
	
	def displaceRegionAccordingToClick(self):
		win = self.getWindow() 
		win.appendToTodoOnLeftDown( \
			lambda pixelPos : self.displaceRegion( \
			cct.wxIndicesToCoordinates(self.camera, win, pixelPos), \
			waitForSuccess = False))
		
	def setFrameToRegion(self, region, waitForSuccess=False):
		"""Sets the camera frame to the currently selected region; 
		via the toDo-once list!"""
		coords = self.camera.coordinatesToFrameIndices( \
			Wave.waveGetCornerCoordinates(region)[0:2,:])
		coords = self.camera.frameIndicesToChipIndices(coords)
		self.setRegion(coords.flatten(), waitForSuccess)
	
	def resizeAOI(self, pixels, waitForSuccess = True):
		"""Resizes the AOI symmetrically around its centre by adding pixels to
		all area boundaries."""
		new = [r + pixels*i for r, i in zip(self.camera.region, [-1, 1, -1, 1])]
		self.setRegion(new, waitForSuccess)
	
	def setBinning(self, binning, waitForSuccess = True):
		
		if not binning[0] == binning[1]:
			Core.warning('CameraManager: Warning, ' + \
				'assymetric binning not yet ' + \
				'supported')
			return
		
		# are there any linescans to adapt to the new binning?
		# if yes stop updating these linescans until new binning is set
		linescansOn = False 
		if self.isTodoItemOn('computeLinescans'):
			self.switchOnTodoItems('computeLinescans', on=False)
			linescansOn = True
		
		
		#get old binning for rescaling of line objects in camera window
		oldBinning = self.camera.binning
		
		self.setParams(self.camera.expTime, self.camera.region, \
			binning, self.camera.sequentialMode, waitForSuccess)
		
		#adapt computation of linescans to new binning  
		if linescansOn: 
			self.appendTodoOnceItem(self._adaptLineScansToBinning, \
									oldBinning[0])
			self.switchOnTodoItems('computeLinescans', on=True)
		
		self.appendTodoOnceItem(self._adaptCamWindowToBinning, oldBinning)

				
	def _adaptCamWindowToBinning(self, oldBinning):
		self.updateStatusBar((0,0))
	"""
		if self.camera.binning[0] == oldBinning[0]:
			return
		
		for win in self.cameraWindowList:
			win.setData(N.zeros(self.camera.getFrameSize(), dtype='int16'))
			win.setDynamicResize(win.dynamicResize) #update the camerawindow renderer size
			win.resizeLines([self.camera.binning[0]],[oldBinning[0]])
	"""
	
	def centerQuadrant(self, waitForSuccess = True):
		size = self.camera.getCenterQuadrantSize()
		region = N.array((size[0], 2 * size[0], size[1], 2 * size[1]))
		self.setRegion(region, waitForSuccess)
		
		self.updateControlWindow('centerQuadrant')
	
	def fullChip(self, waitForSuccess = True):
		size = self.camera.chipSize
		region = N.array((0, size[0] - 1, 0, size[1] - 1))
		self.setRegion(region, waitForSuccess)
		
		self.updateControlWindow('fullChip')
	
	def getFrameRate(self):
		return self.camera.getFrameRate()
	
	def setAxisTitle(self, titleX, titleY, index = None):
		if index == None:
			winList = self.cameraWindowList
		else:
			winList = [self.getWindow(index)]
		
		for win in winList:
			win.xaxis.SetTitle(titleX)
			win.yaxis.SetTitle(titleY)
						
	def setAxisTypeCrossCenter(self, crossCenter=True, index = None):
		if index == None:
			winList = self.cameraWindowList
		else:
			winList = [self.getWindow(index)]
		if crossCenter:
			for win in winList:
				shift=[None, None]
				shift[0] = N.double(-self.camera.shift[0])/self.camera.chipSize[0]+0.5 
				shift[1] = N.double(self.camera.shift[1])/self.camera.chipSize[1]+0.5 
				win.xaxis.SetPosition(shift[1], shift[0]+0.4)
				win.xaxis.SetPosition2(shift[1], shift[0]-0.4)
				win.yaxis.SetPosition(shift[1]-0.4, shift[0])
				win.yaxis.SetPosition2(shift[1]+0.4, shift[0])
				win.xaxis.SetTitlePosition(0)
				win.yaxis.SetTitlePosition(0)
				self.axisCrossCenter=True
								
		else:
			for win in winList:
				win.xaxis.SetPosition(0.1, 0.9)
				win.xaxis.SetPosition2(0.1, 0.1)
				win.yaxis.SetPosition(0.1, 0.1)
				win.yaxis.SetPosition2(0.9, 0.1)
				win.xaxis.SetTitlePosition(0.5)
				win.yaxis.SetTitlePosition(0.5)
				self.axisCrossCenter=False
				
		self.showAxes()		
		
	def showAxes(self, axes = True, index = None):
		"""Displays axes in camera windows.
		
		@param axes: If True, axes are shown.
		@param index: Index of window to be addressed. If None, all windows 
		are addressed. 
		"""
		if index == None:
			winList = self.cameraWindowList
		else:
			winList = [self.getWindow(index)]
		if axes:
			for win in winList:
				shift = self.camera.shift * self.camera.getPixelSize()
				if self.axisCrossCenter==True:
					win.setAxes(self.camera.getPixelSize(), 0*shift)
				else:
					win.setAxes(self.camera.getPixelSize(), shift)
		else:
			for win in winList:
				win.setAxes(None)
		self.updateControlWindow('showAxes')
	
	def showCenterCross(self, show=True, color=(1,0,0,0.2)):
		"""Displays a cross at the origin of the global coordinate system."""
		for win in self.cameraWindowList:
			win.generateCross( \
				cct.coordinatesToVtkIndices(self.camera,win,N.zeros((1,2))), \
				20, 'centerCross', color)
			win.showLine('centerCross', show)
	
	
	def _saveFrame(self):
		if not self.camera.acquisitionFailed:
			if self.bitDepthAdaptation:
				self.camBitDepth = self.camera.getBitDepth()
				if self.camBitDepth >= 16:
					self.frame = self.camera.getData().astype('int32')
				else:
					self.frame = self.camera.getData().astype('int16')
			else:
				self.frame = self.camera.getData()
	
	def setBitDepthAdaptation(self, state):
		"""
		adapt the data type of self.frame according to bitDepth of the camera or not?
		"""
		self.bitDepthAdaptation = state
	
	
	def setBackground(self):
		self.background = self.frame.copy()
	
	def _selectImagePipeline(self):
		return self.imagePipelines[0]
	
	def _sendToCameraWindow(self):
		imagePipeline = self._selectImagePipeline()
		
		oldShape = imagePipeline.data.shape
				
		if self.temporalDifferentiationDisplay == 'differentiation':
			if self.oldFrame.shape != self.frame.shape:
				self.oldFrame = self.frame.copy()
			else:
				diff = self.frame - self.oldFrame
				diff += (self.camera.maxValue / 2)
				imagePipeline.setData(diff)
				self.oldFrame = self.frame.copy()
		
		elif self.temporalDifferentiationDisplay == 'bgSubtraction':
			if self.background.shape != self.frame.shape:
				self.setBackground()
			
			diff = self.frame - self.background
			diff += (self.camera.maxValue / 2)
			imagePipeline.setData(diff)
				
		elif self.temporalDifferentiationDisplay == 'off':
			imagePipeline.setData(self.frame)
		
		
		if imagePipeline.window.dynamicResize and \
				oldShape != self.frame.shape:
			newClientSize = imagePipeline.window.resizeFrame()
			imagePipeline.window.setSize(newClientSize)
		
		if imagePipeline.continuousAutoscale:
			imagePipeline.autoscale()
			self.updateControlWindow('autoscale')
		
		imagePipeline.window.render()
		
	def _sendToCameraFFTWindow(self):
					
		if self.temporalDifferentiationDisplay == 'differentiation':
			if self.oldFrame.shape != self.frame.shape:
				self.oldFrame = self.frame.copy()
			else:
				diff = self.frame - self.oldFrame
				diff += (self.camera.maxValue / 2)
				self.fftProcessData=diff
									
		
		elif self.temporalDifferentiationDisplay == 'bgSubtraction':
			if self.background.shape != self.frame.shape:
				self.setBackground()
		
			diff = self.frame - self.background
			diff += (self.camera.maxValue / 2)
			self.fftProcessData=diff
							
		elif self.temporalDifferentiationDisplay == 'off':
			self.fftProcessData=self.frame

	
	def startFFTProcessing(self, cameraWindowIndex=1):
		if len(self.imagePipelines)>=(cameraWindowIndex+1):
			self.fftProcessData=None
			self.fftCameraWindowIndex=cameraWindowIndex
			self.processDataEvents['fftProcessingRunning'].set()
			self.switchOnTodoItems(['updateCameraFFTWindow'],True)
		else:
			Core.info('No camera Window (with the given index) to show FFT!')
			
	def stopFFTProcessing(self):
		self.processDataEvents['fftProcessingRunning'].clear()
		self.switchOnTodoItems(['updateCameraFFTWindow'],False)
	
	def processFFTDataThreadFunc(self):
		while self.processDataEvents['fftProcessingThreadRunning'].isSet(): 	
			self.processDataEvents['fftProcessingRunning'].wait()
			while not self.fftProcessData==None: 
				
				imagePipeline = self.imagePipelines[self.fftCameraWindowIndex]	
				oldShape = imagePipeline.data.shape
			
				data=self.fftProcessData.copy()
				self.fftProcessData=None
			
				imagePipeline.setData(self.calcFFT(data))
			
				if imagePipeline.window.dynamicResize and oldShape != self.frame.shape:
					newClientSize = imagePipeline.window.resizeFrame()
					imagePipeline.window.setSize(newClientSize)
		
				if imagePipeline.continuousAutoscale:
					imagePipeline.autoscale()
					self.updateControlWindow('autoscale')
		
				imagePipeline.window.render()
			
			
	def calcFFT(self, data):
		#dataOut=scipy.fftpack.fft2(data)
		dataOut=scipy.fftpack.fft(data,axis=0)
		dataOut=scipy.fftpack.fft(dataOut,axis=1)
		dataOut=N.log(abs(dataOut))
		dataOut=dataOut-dataOut.min()
		dataOut=(dataOut/dataOut.max())*(self.camera.maxValue-1)
		dataOut=dataOut.astype(self.frame.dtype.name)
		dataOut=scipy.fftpack.fftshift(dataOut)
		return dataOut
	
	def setAcquisitionArea(self, region):
		"""Stores the area for acuisition in self.acquisitionRegion.
		
		@param region: Area to be acquired as a region wave.
		@type region: L{Datastructures.wave}"""
		self.acquisitionRegion = region			
	
	def acquireRegion(self, region, name):
		"""Acquire a subset of the current frame to a wave.
		
		This method will generate a L{DataStructures.Wave} object that
		holds pixel information. The coordinates are scaled according
		to the magnification and the dataset is labeled with the
		acquisition time.
		
		@param region: A L{DataStructures.Wave} object that defines
		the region of the frame to acquire.
		@type region: L{DataStructures.Wave}, 2 dimensional
		
		@param name: The name of the entry of self.images to generate.
		self.images is a dictionary with the given name as key and the
		acquired data as value.
		@type name: String"""
		
		# [x1,x2,y1,y2] with x1<x2 and y1<y2
		coords = Wave.waveGetCornerCoordinates(region)[0:2,:]
		x1,x2,y1,y2 = N.sort( \
			self.camera.coordinatesToFrameIndices(coords), \
			axis=1).flatten()
		
		pixelData = self.frame[x1:x2+1,y1:y2+1].copy()
		length = N.diff(coords, axis = 1).flatten()
		number = (N.array(region.shape)[[0,1]])
		dx = length / number
				
		self.images[name] = Wave.Wave(pixelData[N.newaxis], \
			[self.getDataLabel()], region.x0[[0, 1]], dx, ['x', 'y'])
	
	def startStream(self, region, filename, skip=0, average=1, \
	 duration=0, totalNrOfImages = None, timeStep=0.0, \
	 streamAcquisitionTime='end', format='MicPyMovie', framesPerFile=None, \
	 postProcessing=lambda:None):
		"""
		@param timeStep: time between images
		@type timeStep: float
		
		@param streamAcquisitionTime: If 'start', start clock of image 
		acquisition is streamed to an HDF5ImageStack. If 'end', the end of 
		acquisition is streamed. If 'expTime', the exposure time for each 
		image is streamed. If None, the array for time remains empty.
		
		@param format: Format in which to save the stream file. Either 
		'MicPyMovie', 'HDF5ImageStack', 'TiffFolder', or 'ScreenCopy'. 
		Please note that 'ScreenCopy' saves all contents (including lines) 
		of the first camera window. 
		@type: String
		
		@param postProcessing: optional function that is executed after 
							   streaming has been finished
		@type postProcessing: function
		
		*header:
		startIndices: 2 * int16
		stopIndices: 2 * int16
		x0: 3 * float64
		dx: 3 * float64
		
		*for each frame:
		[acquisitionTime: float64,
		pixeldata: int16]"""
		
		if self.todoItems['stream'][1]:
			Core.warning("CameraManager: Warning, already streaming")
			return
		
		# streamIndices [x1,x2,y1,y2] with x1<x2 and y1<y2
		self.streamCornerCoordinates = \
			Wave.waveGetCornerCoordinates(region)
		self.streamIndices = x1,x2,y1,y2 = N.sort( \
			self.camera.coordinatesToFrameIndices( \
			self.streamCornerCoordinates[0:2,:]), \
			axis=1).flatten()
		
		self.pixelData = N.zeros((x2 - x1, y2 - y1), dtype=N.int16)
		
		self.streamImagesToSkip = skip
		self.streamImagesToAverage = average
		self.streamDuration = duration
		self.streamImageNumber = 0
		self.streamTimeStep = float(timeStep)
		self.streamTimeStepCounter = 1
		self.totalNrOfImages = totalNrOfImages
		assert streamAcquisitionTime in [None, 'start', 'end', 'expTime']
		self.streamAcquisitionTime = streamAcquisitionTime
		self.streamPostProcessing = postProcessing
		
		self.streamFormat = format
		self.setTodoItemFunction('stream', self._streamToHD)
		
		if streamAcquisitionTime == 'start' and \
			self.camera.sequentialMode == False:
			Core.warning('Warning: Camera not in sequential mode. Start of '+\
				'acquisition will not be streamed.')
		
		if format=='MicPyMovie':
			self.streamFile = M.getApp().openCheckOverwrite( \
				filename + '.MicPyMovie', 'wb')
			if not self.streamFile:
				return
			
			for i in [x1, y1, x2, y2]:
				N.array(i, dtype = N.int16).tofile(self.streamFile)
			x0 = self.camera.frameIndicesToCoordinates([x1, y1])
			x0 = N.hstack((x0, region.x0[2]))
			dx = N.hstack((-self.camera.magnification, region.dx[2]))
			for f in [x0, dx]:
				N.array(f, dtype = N.float64).tofile(self.streamFile)
		
		elif format=='HDF5ImageStack':
			# streamFile is not a proper name here but easier to use
			self.streamFile = M.getApp().openCheckOverwrite( \
				filename + '.h5', mode = 'w', force = None, \
				returnClass = HDF5ImageStack, \
				frameSize=self.pixelData.shape, maxFrames=framesPerFile)
		
		elif format=='TiffFolder':
			self.streamFile = TiffFolder(os.path.join('.\\', filename))
		
		elif format == 'CopyScreen':
			for win in self.cameraWindowList:
				win.Raise()
			self.streamFile = TiffFolder(os.path.join('.\\', filename))
		
		if not self.streamFile:
			return False
		
		self.streamBeginTime = M.getApp().getTime()
		self.switchOnTodoItems(['stream'])
		self.isStreaming = True
		
		self.updateControlWindow('startStopStream')
	
	def newStreamFile(self, filename=None):
		if self.streamFormat == 'HDF5ImageStack':
			self.appendTodoOnceItem(self.streamFile._startNewFile, filename = filename)
		else:
			Core.warning("CameraManager: Warning, newStreamFile not supported for " + \
				"this file type. Use 'HDF5ImageStack' as format!")
			
	def stopStream(self):
		if self.todoItems['stream'][1]:
			self.switchOnTodoItems(['stream'], False)
			self.isStreaming = False
			
			if self.streamFormat == 'MicPyMovie':
				self.todoOnce.append(self.streamFile.close)
			
			elif self.streamFormat=='HDF5ImageStack':
				streamEndTime = M.getApp().getTime()
				numberOfFrames = self.streamImageNumber
				if self.streamFile.maxFrames != None:
					numberOfFrames += len(self.streamFile.closedFiles)* \
						self.streamFile.maxFrames
				frameDuration = (streamEndTime-self.streamBeginTime)/ \
					numberOfFrames
				# store x0 and dx in case the the file wants to be opened as 
				# MicPy Wave object
				self.streamFile.setMetaData('x0', N.array( \
					[self.streamBeginTime, self.streamCornerCoordinates[0,0], \
					self.streamCornerCoordinates[1,0]], dtype=N.float32))
				w,h = self.camera.getPixelSize()
				self.streamFile.setMetaData('dx', N.array( \
					[frameDuration, w, h], dtype=N.float32))
				# element_size_um is used by the Ronneberger group 
				# the ImageJ plug-in expects an array of float32 values
				self.streamFile.setMetaData('element_size_um', N.array( \
					[frameDuration, w * 1e6, h * 1e6], dtype=N.float32))
				self.streamFile.setMetaData('first_dimension', 't')
				# store camera parameters
				for key, value in self.camera.getAllParams().iteritems():
					self.streamFile.setMetaData(key, value)
				self.todoOnce.append(self.streamFile.close)
				
			elif self.streamFormat == 'TiffFolder':
				self.streamFile.updateFilenames()
			
			elif self.streamFormat == 'CopyScreen':
				self.streamFile.updateFilenames()
			
			if self.streamPostProcessing != None:
				self.todoOnce.append(self.streamPostProcessing)
			
#		else:
#			Core.warning("CameraManager: Warning, not in streaming mode")
		
		self.updateControlWindow('startStopStream')
	
	def _streamToHD(self):
		self.streamImageNumber += 1
		
		if self.streamImageNumber % (self.streamImagesToSkip+1) != 0:
			return
		
		time = N.float64(self.camera.getLastAcquisitionTime())
		if self.streamDuration > 0 and \
		  time > self.streamBeginTime + self.streamDuration:
			self.stopStream()
			return
		
		if (self.streamBeginTime + self.streamTimeStepCounter* \
		 self.streamTimeStep) > time:
			return
		else:
			self.streamTimeStepCounter += 1
		
		x1,x2,y1,y2 = self.streamIndices
		self.pixelData += self.frame[x1:x2,y1:y2]
		
		if (self.streamImageNumber+1)%self.streamImagesToAverage == 0 \
		  or self.streamImagesToAverage == 1:
			
			if self.streamFormat=='MicPyMovie':
				time.tofile(self.streamFile)
				self.pixelData = self.pixelData/self.streamImagesToAverage
				self.pixelData.tofile(self.streamFile)
			
			elif self.streamFormat=='HDF5ImageStack':
				if self.streamAcquisitionTime == 'end':
					time = [self.camera.getLastAcquisitionClock()]
				elif self.streamAcquisitionTime == 'start':
					time = [self.camera.getLastAcquisitionStartClock()]
				elif self.streamAcquisitionTime == 'expTime':
					time = [self.camera.expTime]
				else:
					time = None
				self.streamFile.append(self.pixelData, time)
			
			elif self.streamFormat=='TiffFolder':
				imageName = 'frame' + str(self.streamImageNumber).zfill(5)
				self.streamFile.append(imageName, self.pixelData)
			
			elif self.streamFormat=='CopyScreen':
				imageName = 'frame' + str(self.streamImageNumber).zfill(5) + '.tif'
				path = os.path.join(self.streamFile.path, imageName)
				imagePipeline = self._selectImagePipeline()
				win = imagePipeline.getWindow()
				win.vtkSceneToFile(path, format = 'tiff')
			
			self.pixelData[:] = 0
			
		if self.streamImageNumber == self.totalNrOfImages:
			self.stopStream()
	
	def readStream(self, filename):
		movie, timeline = waveFromCameraStream(filename)
		self.movies[filename] = movie
		self.timelines[filename + '_timeline'] = timeline
		
		if self.controlWindow:
			self.controlWindow.updateMovieListBox()
			self.controlWindow.updateTimelineListBox()
		
	def startStreamToWave(self, region, name, nrOfImages, 
								postProcessing = lambda : None):
		"""Starts the streaming of the camera images to a wave, which
		is faster than writing them directly to the hard disc.
		
		@param region: the region to stream
		@type region: region-L{DataStructures.Wave}
		
		@param name: name of the data wave (movie) and its timeline
		@type name: string
		
		@param nrOfImages: number of images that will be acquired
		@type nrOfImages: integer"""
		if self.todoItems['stream'][1]:
			Core.warning("CameraManager: Warning, already streaming")
			return
		else:
			self.setTodoItemFunction('stream', self._streamToWave)	
		
		pixelData = N.zeros((1, region.shape[0], \
						region.shape[1], nrOfImages), dtype = N.uint16)
		timeData = N.zeros((1, nrOfImages), dtype = N.float64)
		streamDataWave = Wave.Wave(pixelData, ['pixelValues'], \
					[region.x0[0], region.x0[1],0], \
					[region.dx[0],region.dx[1],1], ['x', 'y', 'index'], \
					copy=False)
		streamTimelineWave = Wave.Wave(timeData, ['acquisitionTime'], \
									[0], [1], ['index'], copy=False)
		
		self.waveStreamingSetup = {
			'region' : region,
			'streamDataWave' : streamDataWave,
			'streamTimelineWave' : streamTimelineWave,
			'numberOfAcquisitions' : nrOfImages, 
			'currentAcquisition' : 0,
			'name' : name, 
			'postProcessing' : postProcessing}
		
		self.switchOnTodoItems(['stream'])
		
		if self.controlWindow:
			self.controlWindow.streamFileNameTextCtrl.Clear()
			self.controlWindow.streamFileNameTextCtrl.write( \
				self.waveStreamingSetup['name'])
			self.controlWindow.streamAcquisitionButton.SetLabel( \
				'Stop stream')
	
	def _streamToWave(self):
		"""Streams the camera images to a wave. """
		setup = self.waveStreamingSetup
		current = setup['currentAcquisition']
		
		setup['streamDataWave'].data[0,:,:, current] = \
		 self.getImageFromRegion(self.frame, \
									self.waveStreamingSetup['region'])
		setup['streamTimelineWave'].data[0,current] = \
													M.getApp().getTime() 
		setup['currentAcquisition'] += 1
		
		if setup['currentAcquisition'] >= setup['numberOfAcquisitions']:
			self.stopStreamToWave()
		
	def stopStreamToWave(self):
		"""Stops '_streamToWave' and adds the movie and its timeline to 
		the corresponding dictionaries of the cameraManager. """
		if self.todoItems['stream'][1]:
			self.switchOnTodoItems(['stream'], False)
		else:
			Core.warning("CameraManager: Warning, not in streaming mode")
		name = self.waveStreamingSetup['name']
		self.movies[name] = \
					self.waveStreamingSetup['streamDataWave']
		self.timelines[name + '_timeline'] = \
					self.waveStreamingSetup['streamTimelineWave']
		if self.waveStreamingSetup['postProcessing'] != None:
			self.todoOnce.append(self.waveStreamingSetup['postProcessing'])
		
		if self.controlWindow:
			self.controlWindow.updateMovieListBox()
			self.controlWindow.updateTimelineListBox()
	
	def removeMovieAndTimeline(self, name):
		self.movies.pop(name)
		self.timelines.pop(name+'_timeline')
		if self.controlWindow:
			self.controlWindow.updateMovieListBox()
			self.controlWindow.updateTimelineListBox()
	
	def setTemporalDifferentiationDisplay(self, mode):
		"""Switch on or off temporal differentiation.
		
		If temporal differentiation is turned on, not the current frame
		is displayed, but the difference between the current and another
		frame. However, self.frame is not affected, so that acquired
		movies and images stay the same.
		
		Because the difference may be negative, a constant offset of
		self.camera.maxValue / 2 is added.
		
		@param mode: Defines the mode of display.
		'off': displays the current frame
		'bgSubtraction': defines the current frame as the background and
		displays the difference between this background for the
		following frames.
		'differentiation': displays the difference between two
		successive frames
		@type on: String"""
		assert mode in ['off', 'bgSubtraction', 'differentiation']
		self.temporalDifferentiationDisplay = mode
		
		self.updateControlWindow('setTemporalDifferentiationDisplay')
		
	def removeImage(self, name):
		self.images.pop(name)
		if self.controlWindow:
			self.controlWindow.updateSingleAcquisitionListBox()
	
	def linescan(self, name, region, pipeline = None, showLine = True):
		
		if pipeline == None:
			pip = self.imagePipelines[0]
		else:
			pip = pipeline
		
		if name in self.linescanSetups.keys():
			Core.info('A linescan with this name exists already. You forgot?')
			return
		
		startIndices = \
			self.camera.coordinatesToFrameIndices(region.x0[[0, 1]])
		
		stop = region.x0 + ((N.array(region.shape) - 1) * region.dx)
		stopIndices = self.camera.coordinatesToFrameIndices(stop[[0, 1]])
		
		numberOfPixels = max(N.abs(stopIndices - startIndices))
		xIndices = N.linspace( \
			startIndices[0], stopIndices[0], numberOfPixels)
		yIndices = N.linspace( \
			startIndices[1], stopIndices[1], numberOfPixels)
		indices = N.array( \
			(xIndices.round(), yIndices.round()), dtype = int)
		
		shape = ((N.array(region.shape) - 1) * region.dx)[:2]
		length = N.sqrt((shape ** 2).sum())
		dx = length / (numberOfPixels - 1)
		
		# generate line with same name as linescan
		coords = cct.coordinatesToVtkIndices( self.camera, pip.window, \
			Wave.waveGetCornerCoordinates(region)[0:2,:])
		pip.window.generateLine(coords, name, color=(1,0,0))
		pip.window.showLine(name, showLine)
		
		self.linescanSetups[name] = {
			'startIndices' : startIndices,
			'stopIndices' : stopIndices,
			'numberOfPixels' : numberOfPixels,
			'ravelIndices' : \
				(self.frame.shape[1] * indices[0]) + indices[1],
			'dx' : dx,
			'setNewWave' : True,
			'setDisplayNewWave' : False,
			'linescan' : None,
			'window' : None,
			'pipeline' : pip}
		
		
		"""
		#if tracking of rounding errors due to binning is desired
		Core.info("Line '" + str(name) + "': Start " \
				+  str(startIndices) + ", Stop " + str(stopIndices))
		"""
	
		if self.controlWindow:
			self.controlWindow.listBoxLinescans.Append(name)
			self.controlWindow.checkboxDisplayLinescan.SetValue(True)
			self.controlWindow.checkboxShowLinescanWindow.SetValue(True)
			
	def _adaptLineScansToBinning(self, oldBin):
		
		newBin = self.camera.binning[0]
		if newBin == oldBin:
			return
		
		scaling = oldBin/float(newBin)
		
		frameSize = self.camera.getFrameSize()
		self.frame = N.zeros(frameSize, dtype='int16')
		
		linescanSetups = self.linescanSetups.values()
		for setup in linescanSetups:
			setup['stopIndices'] = N.round(setup['stopIndices']*scaling).astype(int)
			setup['startIndices'] = N.round(setup['startIndices']*scaling).astype(int)
			
			numberOfPixels = max(N.abs(setup['stopIndices'] - setup['startIndices']))
			xIndices = N.linspace( \
				setup['startIndices'][0], setup['stopIndices'][0], numberOfPixels)
			yIndices = N.linspace( \
				setup['startIndices'][1], setup['stopIndices'][1], numberOfPixels)
			indices = N.array( \
				(xIndices.round(), yIndices.round()), dtype = int)

			setup['ravelIndices'] = \
				(frameSize[1] * indices[0]) + indices[1],
			#setup['dx'] = setup['dx']/scaling
			
			
			setup['setNewWave'] = True  # necessary for proper rescaling
										# of x-coordinates in linescan window
			
			
		"""
		#if tracking of rounding errors due to binning is desired
		for key in self.linescanSetups.keys():
			setup = self.linescanSetups[key]
			Core.info("Line '" + str(key) + "': Start " \
				+  str(setup['startIndices']) + ", Stop " + str(setup['stopIndices']))
		"""
	
	def setLinescanWindow(self, name, window):
		self.todoOnce.append(lambda : self._setLinescanWindow(name, \
		 window))
	
	def _setLinescanWindow(self, name, window):
		if self.linescanSetups[name]['linescan']:
			window.setWave(self.linescanSetups[name]['linescan'])
			window.setSelection('pixelValues')
			self.linescanSetups[name]['window'] = window
		else:
			pass
	
	def _computeLinescans(self):
		linescanSetups = self.linescanSetups.values()
		for setup in linescanSetups:
			data = setup['pipeline'].data.ravel()[setup['ravelIndices']][N.newaxis]
			data=data-data.min()
			#if setup['linescan']:
			if not setup['setNewWave']:
				# update data:
				setup['linescan'].data = data
			else:
				# new linescan setup:
				setup['linescan'] = \
					Wave.Wave(data, ['pixelValues'], [0], [setup['dx']], ['distance'])
				setup['setNewWave'] = False
				setup['setDisplayNewWave'] = True
				
	
	def _displayLinescans(self):
		linescans = self.linescanSetups.keys()
		for item in linescans:
			if self.linescanSetups[item]['window'] != None:
				if self.linescanSetups[item]['setDisplayNewWave']:
					self.linescanSetups[item]['window'].setWave( \
									self.linescanSetups[item]['linescan'])
					self.linescanSetups[item]['setDisplayNewWave'] = False
				else:
					self.linescanSetups[item]['window'].update()
	
			
	def removeLinescan(self, name):
		"""works via todo-once list! """
		if (len(self.linescanSetups)==1 and \
		 self.linescanSetups.keys()==[name]):
			self.switchOnTodoItems(['computeLinescans','displayLinescans'],\
			False)
		if self.linescanSetups[name]['window'] != None:
			self.todoOnce.append( \
			 lambda : self.linescanSetups[name]['window'].Close())
#		for win in self.cameraWindowList:
		win = self.linescanSetups[name]['pipeline'].window
		self.todoOnce.extend([ lambda : self.linescanSetups.pop(name), \
			 lambda : win.showLine(name, False), \
			 lambda : win.lines.pop(name)])
		
		if self.controlWindow:
			index = self.controlWindow.listBoxLinescans.GetSelection()
			self.controlWindow.listBoxLinescans.Delete(index)
		
			
	def switchOnLiveHistogram(self, displayHistogram = True, \
	 camBitDepth = 12, on = True):
		"""Switches on and off the automatic and continuous computation
		of the histogram of the current camera image
		
		@param displayHistogram: whether the histogram should be 
								 displayed or not
		@type displayHistogram: boolean
		 
		@param camBitDepth: bit depth of the camera
		@type camBitDepth: integer
		
		@param on: whether the histogram computation should be switched 
				   on or off
		@type on: boolean"""
		
		Utilities.loadMicPyCModule()
		
		if on:
			ma = (2**camBitDepth)-1
			bins = 100.  # fix for now
			self.histogramSetup = { \
					'displayHistogram' : displayHistogram, \
					'camBitDepth' : camBitDepth, \
					'dataWave' : Wave.Wave(N.zeros((1,bins)), ['histogram'], [0], \
							     [ma/bins], ['pixelValue']), \
					'xRangeLower' : N.array([0.], dtype = N.float32), \
					'xRangeUpper' : N.array([ma], \
									 dtype = N.float32), \
					'spacing' : N.array([ma/bins], dtype = N.float32)} 
			if self.histogramSetup['displayHistogram']:
				histWindow = Wave1dPlotWindow((0,0), (300,300), \
							 'histogram')
				histWindow.setWave(self.histogramSetup['dataWave'])
				histWindow.setSelection(0)
				self.histogramSetup['histogramWindow'] = histWindow
#				self.yRangeHistHigh = 0
#				self.histogramWindow.setXRange(-(1+xHigh/15.0), \
#		 	 	 (xHigh+xHigh/15.0))
				self.switchOnTodoItems(['computeHistogram', \
			 	 'displayHistogram'])
			else: 
				self.switchOnTodoItems(['computeHistogram'])
		else: 
			self.switchOnTodoItems(['computeHistogram', \
			 'displayHistogram'], on=False)
			self.todoOnce.append(self.histogramSetup['histogramWindow'].Close)
	
	def snapshotHistogram(self, camBitDepth = 12):
		"""Computes and displays a histogram of the current image. 
		
		@param camBitDepth: bit depth of the camera
		@type camBitDepth: integer"""
		
		self.camBitDepth=camBitDepth
		if self.histogramWindow == None: 
			self.histogramWindow = Wave1dPlotWindow((0,0), \
			 (300,300), 'histogram')
		self.yRangeHistHigh = 0
		xHigh =  2**self.camBitDepth - 1
		self.histogramWindow.setXRange(-(1+xHigh/15.0), \
		 (xHigh+xHigh/15.0))
		self._computeHistogram()
		self._displayHistogram()
		self.switchOnTodoItems(['computeHistogram','displayHistogram'], \
		 on=False)
	
	def _computeHistogram(self):
		"""Computes the histogram of the current frame using the MicPyC-module. 
		"""
		
		step = N.clip(N.round(N.array(self.frame.shape)/250.),1,10)
		image = self.frame[::step[0],::step[1]].flatten()[N.newaxis].astype(N.float32)
		self.histogramSetup['dataWave'].data[0,:] = \
		 M.MicPyC.equallySpacedHistogram(image, \
		 self.histogramSetup['xRangeLower'], self.histogramSetup['xRangeUpper'], \
		 self.histogramSetup['spacing'])
	
	def _displayHistogram(self):
		"""Displays the histogram of the current frame in a 1D-plot-window."""
		
#		if self.maxValueHistogram > self.yRangeHistHigh:
#			self.yRangeHistHigh = self.maxValueHistogram
#			self.histogramWindow.setYRange(-(1+self.yRangeHistHigh/15.0), \
#		 	 (self.yRangeHistHigh + self.yRangeHistHigh/15.0))
		self.histogramSetup['histogramWindow'].update() 
	
	def switchOnLiveContrast(self, displayContrast = True, on = True):
		"""Switches on and off the automatic and continuous computation
		of the contrast of the current camera image
		
		@param displayContrast: whether the contrast should be displayed or not
		@type displayContrast: boolean
				
		@param on: whether the contrast computation should be switched on or off
		@type on: boolean"""
		
		if on:
			if displayContrast:
				self.contrastWindow = Wave1dPlotWindow((0,0), \
			 	 (300,300), 'contrast')
				self.contrastWindow.setWave(self.contrastWave)
				self.contrastWindow.setSelection(0)
				self.switchOnTodoItems(['displayContrast'])
			self.switchOnTodoItems(['computeContrast'])
		else: 
			self.switchOnTodoItems(['computeContrast', \
			 'displayContrast'], on=False)
			self.contrastWindow.Close()
	
	def _computeContrast(self):
		"""Computes the contrast of the current camera image."""
		contrast = getContrastFast(self.frame)
		
		self.contrastWave.indices[0] += 1
		if self.contrastWave.indices[0] >= 50:
			self.contrastWave.indices[0] = 0
		self.contrastWave.data[0, self.contrastWave.indices[0]] = contrast

	def _displayContrast(self):
		"""Displays the contrast of the current camera image in a 
		1D-plot-window. """
#		self.contrastWindow.setWave(self.contrastWave)
		self.contrastWindow.update()
	
	def addRegion(self, region, name):
		if name in self.regions.keys():
			self.removeRegion(name)
		
		self.regions[name] = region
		if self.controlWindow:
			self.controlWindow.appendRegionDescription(name)
	
	def removeRegion(self, name):
		self.regions.pop(name)
		if self.controlWindow:
			self.controlWindow.removeRegionDescription(name)
	
	def showWave(self, wave, name, mode, show=True, color=(1,0,0,0.5)):
		"""Shows wave in camera windows dependent on mode. It is assumed that 
		the first two dimensions of wave contain x and y coordinates."""
		for win in self.cameraWindowList:
			coords = cct.coordinatesToVtkIndices( self.camera, win, \
													wave.data[0:2,:])
			if mode == 'rectangle':
				win.generateSquare(coords, name, color=color)
			elif mode == 'line':
				win.generateLine(coords, name, color=color)
			win.showLine(name, show)
		
	def showRegion(self, name, show=True, color=(1,0,0,0.5)):
		"""Marks a region in the camera window with a rectangle. It
		should not be mixed up the the camera region of interest. 
		
		@param show: region visible if True
		@type show: Boolean"""
		wave = self.regions[name]
		for win in self.cameraWindowList:
			coords = cct.coordinatesToVtkIndices( self.camera, win, \
						Wave.waveGetCornerCoordinates(wave)[0:2,:])
			win.generateSquare(coords, name, color=color)
			win.showLine(name, show)
			
	def hideAllRegions(self):
		"""Hides all markups for the regions in the camera window		
		"""
		for win in self.cameraWindowList:
			for name in self.regions.keys():
				win.showLine(name, False)
	
	def getCornerCoords(self, region):
		"""Returns corner coordinates of a camera region.
		
		@param region: Wave""" 
		return Wave.waveGetCornerCoordinates(region)[0:2,:]
	
	def getCornerIndices(self, region):
		"""Returns corner indices of a camera region.
		
		@param region: Wave""" 
		return self.camera.coordinatesToFrameIndices( \
			self.getCornerCoords(region))
		
	def getImageFromRegion(self, image, region):
		"""Returns the part of a camera frame which is marked by
		a region.
		
		@param region: A cameraManager region.
		@type regionName: L{Datastructures.wave}"""
		corners = self.camera.coordinatesToFrameIndices( \
			Wave.waveGetCornerCoordinates(region)[0:2,:])
		corners = N.sort(corners, 1)
		return image[corners[0,0]:corners[0,1] + 1, \
			corners[1,0]:corners[1,1] + 1]
	
	def getRegionFromFullFrame(self):
		"""Returns the current frame size as a region wave.
		
		@param return: Region wave
		@type return: L{Datastructures.wave}"""
		coords = self.camera.frameIndicesToCoordinates( \
			N.vstack((N.array([0, 0]), N.array( \
			self.camera.getFrameSize())-1)).transpose())
		start = N.hstack((coords[:,0], 0))
		stop = N.hstack((coords[:,1], 0))
		step = N.hstack((self.camera.magnification * \
			self.camera.binning, 1))
		return Wave.generateWaveStartStop(start, stop, step, \
			iterationMode = 'straight')
	
	def getWaveFromCurrentFrame(self):
		"""Returns the current frame as a wave. """
		
		reshapedFrame = self.frame[N.newaxis,:,:]
		return Wave.Wave(reshapedFrame, ['pixelValue'], \
			self.camera.frameIndicesToCoordinates([0,0]), \
			self.camera.magnification.tolist(), ['x','y'], \
			iterationMode='straight', copy=False)
	
	def acquireOverview(self, name, show = True):
		self.todoOnce.append(lambda : self._acquireOverview(name))
		if show:
			self.waitTodoOnceEmpty()
			P.figure(figsize = (8, 6))
			wave = self.images[name]
			waveImagePlot(wave, 0, ranges = (wave.data.min(), \
				wave.data.max()), cmap = P.cm.gray) #@UndefinedVariable
	
	def _acquireOverview(self, name):
		oldRegion = self.camera.region.copy()
		oldMode = self.camera.sequentialMode
		size = self.camera.chipSize
		fullChip = N.array((0, size[0] - 1, 0, size[1] - 1))
		self.camera.setParams(self.camera.expTime, fullChip, \
			self.camera.binning, True)
	
		self.camera.acquireFrame()
		while not self.camera.checkAcquisitionReady():
			sleep(0.1)
		pixelData = self.camera.getData()
	
		self.camera.setParams(self.camera.expTime, oldRegion, \
			self.camera.binning, oldMode)
	
		self.images[name] = Wave.Wave(pixelData[N.newaxis], \
			[self.getDataLabel()], [0, 0], self.camera.magnification, \
			['x', 'y'])
		
	def setContinuousAutoscale(self, on):
		"""To switch on and off the autoscaling of every displayed 
		image.
		
		@param on: for switching on (=True) and off (=False)
		@type on: bool """
		
		for pipeline in self.imagePipelines:
			pipeline.setContinuousAutoscale(on)
		self.updateControlWindow('autoscale')

	def setDisplayMode(self, mode, updateGUI = True):
		"""Sets the display mode.
		
		The user can either choose between 'single' and 'double' display 
		mode or switch of the display. When the display is switched off, data is not sent
		to camera window anymore.
		@param mode: display mode
		@typw mode: string"""
		self._displayMode = mode
		if mode == 'single':
			self.getWindow(0).Show()
			self.switchOnTodoItems(['updateCameraWindow'], True)
		elif mode == 'double':
			Core.info('Double window mode not available.')
		elif mode == 'off':
			self.getWindow(0).Hide()
			self.switchOnTodoItems(['updateCameraWindow'], False)
		self.appendTodoOnceItem(self.updateControlWindow, \
			'setDisplayMode', 'updateCameraWindow')
			
	def setShutter(self, on=True):
		"""Sets the state of the hardware shutter signal (Output Trigger)
		of the camera.
		Uses the "shutterControl" function of the camera.
		"""
		self.todoOnce.append(lambda: self.camera.shutterControl(on))
		
	def clearTodoOnce(self):
		"""Empties the todo-once list. """
		self.todoOnce = []
			
	def filterCoordsInRegion(self, coords, region, output=None):
		"""Returns those entries in coords which lie within region. If output 
		is an array, it must have the same shape as coords and the 
		corresponding entries of output are returned."""
		if coords.shape[1] == 0:
			return coords
		if output == None:
			output = coords
		else:
			assert output.shape == coords.shape
		corners = Wave.waveGetCornerCoordinates(region)[0:2,:]
		corners.sort(axis = 1)
		mask = N.logical_and(coords > corners[:,0:1], \
			coords < corners[:,1:2])
		# pick every row (x and y coordinate) and those columns where all 
		# entries are True
		return output[:,mask.all(axis = 0)]
	
	def filterIndicesInRegion(self, indices, region):
		"""Returns those entries in indices which lie within region."""
		coords = self.camera.frameIndicesToCoordinates(indices)
		coords = self.filterCoordsInRegion(coords, region)
		return self.camera.coordinatesToFrameIndices(coords)
	
	def setOverlayFrames(self, isOn = False):
		pass
	

class CameraManagerBrightFluo(CameraManager):
	"""CameraManager which can control two cameraWindows."""
	
	def __init__(self, camera, windows, displayManager = 'wx'):
		CameraManager.__init__(self, camera, windows, displayManager)
		
		self.frameIsBrightfield = True
		self.overlayFrames = False
		self.wasAutoscale = False
		self.setDisplayMode('single')
		self.illuminationMode = ('on', 'off')
	
	def _saveFrame(self):
		CameraManager._saveFrame(self)
		self.frameIsBrightfield = self.isBrightfieldImage()
	
	def _selectImagePipeline(self):
		if N.size(self.imagePipelines) == 1:
			i = 0
		else:
			if self.isBrightfieldImage():
				i = 0
			else:
				i = 1
		return self.imagePipelines[i]
	
	def isBrightfieldImage(self):
		return N.sum(self.frame) > self.illuminationThreshold
	
	def setBackground(self):
		self.todoOnce.append(self._setBackground)
	
	def _setBackground(self):
		for _ in xrange(2):
			self._acquireFrame()
			self._waitForAcquisition()
			self._saveFrame()
			if self.isBrightfieldImage():
				self.background = (self.frame).astype(N.int16)
			else:
				self.fluorescenceBackground = (self.frame).astype(N.int16)
		Core.info('CameraManager: background saved...')
	
	def setIlluminationThreshold(self):
		self.todoOnce.append(self._setIlluminationThreshold)
	
	def _setIlluminationThreshold(self):
		mode = self.camera.sequentialMode
		self.camera.setParams(self.camera.expTime, \
			self.camera.region, self.camera.binning, \
			sequentialMode = True)
		self.camera.acquireFrame()
		self._waitForAcquisition()
		sum1 = N.sum(self.camera.getData())
		self.camera.acquireFrame()
		self._waitForAcquisition()
		sum2 = N.sum(self.camera.getData())
		threshold = (sum1+sum2)/2
		Core.info('Set illumination threshold: ' + str(threshold) + \
			' (' + str(sum1) + ', ' + str(sum2) + ')')
		self.illuminationThreshold = threshold
		self.camera.setParams(self.camera.expTime, \
			self.camera.region, self.camera.binning, \
			sequentialMode = mode)
	
	def setDisplayMode(self, mode, updateGUI = True):
		"""Sets the display mode.
		
		The user can either choose between 'single' and 'double' display 
		mode or switch of the display.
		@param mode: display mode
		@typw mode: string"""
		self._displayMode = mode
		if mode == 'single':
			self.illuminationThreshold = 0
			self.getWindow(0).Show()
			self.getWindow(1).Hide()
			if self.overlayFrames:
				self.setIlluminationThreshold()
				self.checkAppendImagePipeline()
			else:
				if N.size(self.imagePipelines) > 1:
					if N.size(self.cameraWindowList[0].imagePipelines) > 1:
						self.wasAutoscale = \
							self.imagePipelines[1].continuousAutoscale
						self.cameraWindowList[0]._removeImagePipeline(1)
						self.imagePipelines.pop(1)
					else:
						self._removeImagePipeline(1)
			self.switchOnTodoItems(['updateCameraWindow'], True)
		elif mode == 'double':
			self.setIlluminationThreshold()
			self.getWindow(0).Show()
			self.getWindow(1).Show()
			if self.overlayFrames:
				self.checkAppendImagePipeline()
			else:
				if N.size(self.cameraWindowList[0].imagePipelines) > 1:
					self.cameraWindowList[0]._removeImagePipeline(1)
				if N.size(self.imagePipelines) > 1:
					self.imagePipelines.pop(1)
				self._appendImagePipeline(self.cameraWindowList[1], 0)
				self.imagePipelines[1].setContinuousAutoscale( \
					self.wasAutoscale)
			self.switchOnTodoItems(['updateCameraWindow'], True)
		elif mode == 'off':
			self.getWindow(0).Hide()
			self.getWindow(1).Hide()
			self.switchOnTodoItems(['updateCameraWindow'], False)
		self.appendTodoOnceItem(self.updateControlWindow, \
			'setDisplayMode', 'updateCameraWindow')

	def checkAppendImagePipeline(self):
		if N.size(self.imagePipelines) > 1:
			self.wasAutoscale = \
				self.imagePipelines[1].continuousAutoscale
			self._removeImagePipeline(1)
		if N.size(self.cameraWindowList[0].imagePipelines) < 2:
			self._addImagePipeline(self.cameraWindowList[0])
			self.imagePipelines[1].setColorMode(mode = 'transparent_green')
			self.imagePipelines[1].setContinuousAutoscale(self.wasAutoscale)
		else:
			self._appendImagePipeline(self.cameraWindowList[0], 1)
	
	def setIllumination(self, brightfield = 'on', fluorescence = 'off'):
		"""Sets the illumination. 
		
		@param brightfield: True for 'on', False for 'off', 'auto' for switch
		in any case, None for no change."""
		self.illuminationMode = (brightfield, fluorescence)
		self.updateControlWindow('setIllumination')

	def setOverlayFrames(self, isOn = False):
		if isOn:
			self.overlayFrames = True
		else:
			self.overlayFrames = False
		self.setDisplayMode(self._displayMode)


class CameraManagerBrightFluoDigitalSwitch(CameraManagerBrightFluo):
	"""This class is initialised with a DigitalSwitchArray object to switch
	illumination."""
	def __init__(self, camera, windows, digitalSwitchArray, settings, \
		displayManager = 'wx'):
		
		CameraManagerBrightFluo.__init__(self, camera, windows, \
			displayManager)
		self.digitalSwitchArray = digitalSwitchArray
		
		self.brightfieldDigitalLine = settings.brightfieldDigitalLine
		self.fluorescenceDigitalLine = settings.fluorescenceDigitalLine
		self.switchOnBrightfieldIllumination(True)
		self.switchOnFluorescenceIllumination(False)
		self.setIllumination(brightfield = 'on', fluorescence = 'off')
	
		self.insertTodoItem('switchIllumination', 0, self._switchIllumination)
		self.switchOnTodoItems(['switchIllumination'], True)
		
	def isBrightfieldImage(self):
		return self.brightfieldOn
	
	def _switchIllumination(self):
		"""Switches the illumination. This method can be put into the todoList 
		of the cameraManager."""
		bf, fl = self.illuminationMode
		wasBrightfieldOn = self.brightfieldOn
		if bf != None:
			if bf == 'auto':
				newBf = not wasBrightfieldOn
			elif bf == 'on':
				newBf = True
			elif bf == 'off':
				newBf = False
			self.switchOnBrightfieldIllumination(newBf)
		if fl != None:
			if fl == 'auto':
				newFl = wasBrightfieldOn
			elif fl == 'on':
				newFl = True
			elif fl == 'off':
				newFl = False
			self.switchOnFluorescenceIllumination(newFl)			
			
	def switchOnBrightfieldIllumination(self, on = True):
		self.digitalSwitchArray.switchOn([self.brightfieldDigitalLine], on)
		self.brightfieldOn = on
	
	def switchOnFluorescenceIllumination(self, on = True):
		self.digitalSwitchArray.switchOn([self.fluorescenceDigitalLine], on)
		self.fluorescenceOn = on
	
	def _setBackground(self):
		current = self.isBrightfieldImage()
		self.switchOnBrightfieldIllumination(on = True)
		self._acquireFrame()
		self._waitForAcquisition()
		self._saveFrame()
		self.background = (self.frame).astype(N.int16)
		self.switchOnBrightfieldIllumination(on = False)
		self._acquireFrame()
		self._waitForAcquisition()
		self._saveFrame()
		self.fluorescenceBackground = (self.frame).astype(N.int16)
		self.switchOnBrightfieldIllumination(current)
		Core.info('CameraManager: background saved...')
	
	def setIlluminationThreshold(self):
		pass
	