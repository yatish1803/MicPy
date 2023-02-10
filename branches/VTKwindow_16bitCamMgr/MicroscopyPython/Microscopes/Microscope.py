#***** Microscopes.py *****

"""This module contains the definition of the class Microscope and
its subclasses. A Microscope is something that combines different
hardware elements to allow a coordinated use of them."""

from MicroscopyPython import Settings
from MicroscopyPython.Core import info
from MicroscopyPython.DataStructures import Wave
from time import sleep
import Theory
import numpy as N
import pylab as P

class Microscope:
	"""Class that combines a CameraManager and a Positioner.
	
	A Microscope has control over a Positioner to move the object or
	another scanning device. It also has a Camera that is accessed via
	a CameraManager. All methods that require a coordinated way of
	controlling these two hardware elements are collected in this
	class."""
	def __init__(self, cameraManager, positioner):
		"""Constructor.
		
		@param cameraManager: The CameraManager to be used by this
		Microscope object.
		@type cameraManager: L{FlowControl.CameraManager}
		
		@param positioner: The Positioner to move the sample.
		@type positioner:  L{Positioners.Positioner}"""
		
		self.cameraManager = cameraManager
		self.camera = self.cameraManager.camera
		self.positioner = positioner
		
		self.microscopeControlWindow = None
		
		# fill itemList of cameraManager
		self._modifyCameraManager()
		
		# The stackWaves contain pixel data from acquired stacks.
		self.stackWaves ={}
		# The stackScanWaves contain only the z-coordinate information
		# that is used when the stack is acquired.
		self.stackScanWaves = {}
		
		self.cameraScanWaves = {}
		
		# setup positioner dragging with right mouse button:
		for win in self.cameraManager.cameraWindowList:
			win.appendToTodoOnRightDown(\
				self.storePositionerDragStart)
			win.appendToTodoOnDrag( \
				self.movePositionerAccordingToDrag, button = 'right')
			if self.positioner.controlWindow:
				win.win.todoOnWheel.append( \
					self.moveAccordingToMouseWheel)
#		self.cameraManager.cameraWindow.win.todoOnRightDown = \
#		 [self.storePositionerDragStart]
#		self.cameraManager.cameraWindow.win.todoOnRightDrag = \
#		 [self.movePositionerAccordingToDrag]
	
		self.scanCoordinateMapping = \
			['positionerX', 'positionerY', 'positionerZ']
		
		# setup positioner z translation with mouse wheel

	
	def _modifyCameraManager(self):
		self.cameraManager.insertTodoItem('processScanData', 7, \
			lambda : None, False)
		self.cameraManager.insertTodoItem('moveToNextScanPosition', 8, \
			lambda : None, False)
	
	def moveAccordingToMouseWheel(self, rotation, clickpos):
		step = N.zeros(self.positioner.numberOfAxes)
		step[-1] = N.sign(rotation) * \
			self.positioner.controlWindow.axialStepSize
		self.positioner.moveRel(step)
	
	def storePositionerDragStart(self, clickPos):
		"""Store the given clickPos in self.positionerDragPosition.
		
		This method is meant to be placed in a todo list of a VTKWindow.
		This way it is possible to achieve positioner movement according
		to dragging movements with a mouse button.
		
		@param clickPos: The click position in wxCoordinates.
		@type clickPos: (x, y)"""
		
		self.positionerDragPosition = \
		 self.cameraManager.camera.wxIndicesToCoordinates(clickPos)
		self.cameraManager.cameraWindow.win.\
		 todoOnRightDown.append(self.storePositionerDragStart)

	def movePositionerAccordingToDrag(self, pos):
		"""Move the positioner according to the dragged distance.
		
		This method is meant to be placed in a todo list of a VTKWindow.
		It will find the difference between self.positionerDragPosition
		and the given mouse position pos. The positioner is then
		moved the corresponding distance.
		
		@param pos: The mouse position in wxCoordinates.
		@type pos: (x, y)"""
		
		newPos = self.cameraManager.camera.wxIndicesToCoordinates(pos)
		delta = N.hstack((newPos - self.positionerDragPosition,0))
		self.positioner.moveRel(delta)
		self.positionerDragPosition = newPos
	
	def acquireCalibrationFrames(self, step):
		"""Acquire two frames with a defined displacement.
		
		This method will acquire two frames. One is acquired
		at the current position and one at a displacement
		given by step. The two frames are processed with 
		L{Theory.absGradient}. The edges of the first frame are set to
		zero. The two frames are stored in self.calibrationFrame1 and
		self.calibrationFrame2. See also
		L{Microscope.calibrateCamera}.
		
		@param step: The displacement in meters to take between the
		acquisition of the first and the second frame.
		@type step: Three element list of coordinates"""
		
		frame1 = self.cameraManager.getFrame()
		frame1 = frame1.astype(N.float64)
		frame1 = Theory.absGradient(frame1)
		
		self.positioner.moveRel(step)
		sleep(0.5)
		
		frame2 = self.cameraManager.getFrame()
		frame2 = frame2.astype(N.float64)
		frame2 = Theory.absGradient(frame2)
		
		self.positioner.moveRel(-step)
		
		# fill the border of the first frame with zeros to 
		# avoid problems with wrap around:		
		row = frame1.shape[0] / 3
		col = frame1.shape[1] / 3
		
		frame1[0 : row] = 0
		frame1[2 * row : ] = 0
		frame1[:, 0 : col] = 0
		frame1[:, 2 * col : ] = 0
		
		# fill a one pixel border of the second frame with zeros to
		# avoid problems with wrap around:
		frame2[0] = 0
		frame2[-1] = 0
		frame2[:, 0] = 0
		frame2[:, -1] = 0
		
		frame1 = frame1 - frame1.mean()
		frame2 = frame2 - frame2.mean()
		
		# save the two frames
		self.calibrationFrame1 = frame1
		self.calibrationFrame2 = frame2

	def calibrateCamera(self, plotResults = False):
		"""Calibrate the magnification of the camera.
		
		This method will call L{Microscope.acquireCalibrationFrames}
		and use L{Theory.findDisplacement} to find the displacement of
		the two frames in pixels. With the known calibration step
		given in M.Settings.Microscope.cameraCalibrationStep it
		will find the magnification of the microscope in meter / pixel
		and store the values in self.camera.magnification.
		
		@param plotResults:	If set to True, a matplotlib figure will
		show the calibration frames and the crosscorrelation of them.
		@type plotResults:	Bool"""
		
		step = Settings.Microscopes.cameraCalibrationStep
		
		self.acquireCalibrationFrames(step)
		
		corr, displacement = Theory.findDisplacement(\
			self.calibrationFrame2, \
			self.calibrationFrame1)
		
		magnification = step[0:2] / displacement
		self.camera.magnification = magnification
		info("Microscope: calibrated camera to " + \
			repr(magnification) + " meter / pixel.")
		
		# store correlation array for later use:
		self.calibrationCorrelation = corr
		
		if plotResults:
			self.plotCameraCalibrationResults()
		
		if self.microscopeControlWindow:
			self.microscopeControlWindow.updateMagnificationDisplay()
	
	def plotCameraCalibrationResults(self):
		"""Show calibration frames and crosscorrelation.
		
		This method will show the contents of self.calibrationFrame1,
		self.calibrationFrame2 and self.calibrationCorrelation with
		the help of Matplotlib."""
		settings = Settings.Display
		P.figure(settings.FigureNumbers.cameraCalibration, \
			figsize = settings.FigureParameters.longFigureSize)
		
		P.clf()
		
		P.subplot(3, 1, 1)
		P.imshow(self.calibrationFrame1)
		P.title('frame 1')
		
		P.subplot(3, 1, 2)
		P.imshow(self.calibrationFrame2)
		P.title('frame 2')
		
		P.subplot(3, 1, 3)
		P.imshow(self.calibrationCorrelation)
		P.title('correlation')
	
	def scan(self, wave, manager, dataProcessing, \
		scanStep, postProcessing):
		"""Move a Positioner and acquire data.
		
		This method will reset the given wave and call scanStep once,
		in order to move to the start position of the scan. Then, the
		given manager is setup to call the functions dataProcessing
		and scanStep repeatedly. Depending on the given wave and the
		scanStep the scan can be a rectangular scan, a trajectory scan
		or something else.
		
		@param wave: This Wave object is stored in self.scanWave.
		It defines the coordinates of the scan and is used to store
		the data that is acquired during the scan.
		@type wave: L{Wave.Wave}
		
		@param manager: This HardwareManager has to provide the
		entries 'processScanData' and 'moveToNextScanPosition' in its
		todoOften list. It will be stored in self.scanManager.
		@type manager: L{FlowControl.HardwareManager}
		
		@param dataProcessing: This function will be placed in the
		manager's 'processScanData' entry.
		@type dataProcessing: A function without arguments
		
		@param scanStep: This function will be placed in the
		manager's 'moveToNextScanPosition' entry.
		@type scanStep: A function without arguments
		
		@param postProcessing: This function will be called when the
		scan is done. It is stored in self.postProcessing.
		@type postProcessing: A function without arguments"""
		self.scanWave = wave
		
		Wave.waveReset(self.scanWave)
		
		scanStep()
		
		self.scanManager = manager
		self.postProcessing = postProcessing
		
		if dataProcessing:
			manager.setTodoItemFunction('processScanData', dataProcessing)
		manager.setTodoItemFunction(\
			'moveToNextScanPosition', scanStep)
		
		self.startScan(True)
	
	def startScan(self, start = True):
		"""Activate or deactivate scanning.
		
		This method will switch on or off the todo items responsible
		for scanning in self.scanManager.
		
		@param start: If start is True, then the scanning functions
		are switched on; if start is False, they are switched off.
		@type start: Bool"""
		self.scanManager.switchOnTodoItems(['processScanData', \
			'moveToNextScanPosition'], start)
	
	def _rectangularScanStep(self):
		"""Move the stage according to self.scanWave.
		
		This method is meant to be placed in the
		'moveToNextScanPosition'-entry of a HardwareManager todoItems-
		dictionary. It will call self.scanWave.next and move the stage
		to the returned position until a StopIteration is raised. In
		this case, the 'processScanData'- and
		'moveToNextScanPosition'-entries of manager.todoItems are
		switched off and self.postProcessing is called."""
		
		coordinateMapping = N.zeros(3, dtype = int)
		for dim in range(3):
			coordinateMapping[dim] = \
			   self.scanWave.coordinateLabels.index( \
				self.scanCoordinateMapping[dim])		
		try:
			nextPosition = self.scanWave.next()[coordinateMapping]
			self.positioner.moveAbs(nextPosition)
		except StopIteration:
			self.startScan(False)
			self.postProcessing()
	
	def _trajectoryScanStep(self):
		"""Move the stage according to self.scanWave.

		This method is meant to be placed in the
		'moveeToNextScanPosition'-entry of a HardwareManager's
		todoItems-dictionary. It will call self.scanWave.next and get
		the data of the scanWave at this next position. It will use
		the first three values of this data as x, y, and z coordinates
		and move the positioner to the corresponding position."""
		try:
			self.scanWave.next()
			data = Wave.waveGetCurrentData(self.scanWave)
			nextPosition = data[[0, 1, 2]]
			self.positioner.moveAbs(nextPosition)
		except StopIteration:
			self.startScan(False)
			self.postProcessing()
	
	def generateStackAcquisitionWaves(self, regionWave, name):
		"""Generates stackWave and stackScanWave from regionWave.
		
		This method will generate two new waves and place them in
		self.stackWaves[name] and self.stackScanWaves[name]. The first
		one has the dimensions of the given regionWave and is used to
		store the pixel data acquired when L{Microscope.acquireStack} is
		called. The coordinates of the given regionWave are transformed
		from the camera coordinate system to the positioner coordinate
		system. The second wave is used to control the movement of the
		positioner. It is passed to L{Microscope.scan} when
		L{Microscope.acquireStack} is called. This wave contains only
		dummy data.
		
		@param regionWave: The wave that describes the region to be
		acquired. Coordinates are in the camera coordinate system.
		@type regionWave: L{Wave.Wave}
		
		@param name: The name of the stack acquisition wave to be
		generated.
		@type name: String"""
		stackScanWave = Wave.Wave(data = regionWave.data[0:1, 0:1, 0:1, :], \
			dataLabels = ['dummy'], \
			x0 = self.positioner.position - \
			N.array((0, 0, regionWave.x0[2])), \
			dx = -regionWave.dx, \
			coordinateLabels = \
			['positionerX', 'positionerY', 'positionerZ'])
		
		stackDataWave = Wave.Wave(regionWave.data, ['pixelValues'], \
			regionWave.x0, regionWave.dx, \
			['positionerX', 'positionerY', 'positionerZ'])
		
		self.stackWaves[name] = stackDataWave
		self.stackScanWaves[name] = stackScanWave
		
		if self.microscopeControlWindow:
			self.microscopeControlWindow.updateStackWaveList()
	
	def acquireStack(self, nameOfStackWave, average = 1, postProcessing = None):
		"""Acquire a stack of images.
		
		This method will call L{Microscope.scan} with the right
		settings to acquire pixeldata at different positions of the
		sample. L{Microscope._rectangularScanStep} is used together
		with L{Microscope._acquireStackData}.
		
		To allow averaging, _rectangularScanStep is called by
		_acquireStackData. 
		
		@param nameOfStackWave: A key to an entry in self.stackWaves.
		Use L{Microscope.generateStackAcquisitionWaves} to generate
		new entries.
		@type nameOfStackWave: String
		
		@param average: The number of images to average at every stack
		position. Only the average image is stored, not every single
		acquisition.
		@type average: positive integer"""
		
		# The scan wave defines the z-positions the positioner has to
		# go to.
		scanWave = self.stackScanWaves[nameOfStackWave]
		
		# self.stackWave is used to store the acquired data
		self.stackWave = self.stackWaves[nameOfStackWave]
		
		self.stackAveraging = average
		self.stackCurrentFrame = 0
		
		if postProcessing == None:
			postProcessing = lambda : None
		
		self.scan(scanWave, self.cameraManager, \
			dataProcessing = self._acquireStackData, \
			scanStep = self._rectangularScanStep, \
			postProcessing = postProcessing)
		
		self.cameraManager.switchOnTodoItems( \
			['moveToNextScanPosition'], False)
	
	def _acquireStackData(self):
		"""Save current image data to self.stackWave.
		
		This method is meant to be placed in the 'processScanData'-
		entry of the todoItems dictionary of a
		L{FlowControl.HardwareManager}. It will save a region of the
		current camera frame to self.stackWave. The region saved is
		defined by x0, dx, and the shape of self.stackWave."""
		image = self.cameraManager.frame
		region = self.stackWave
		pixelData = self.cameraManager.getImageFromRegion(image, region)
		zIndex = self.scanWave.indices[2]
		self.stackWave.data[0, :, :, zIndex] += pixelData

		if (1 + self.stackCurrentFrame) % self.stackAveraging == 0:
			self.stackWave.data[0, :, :, zIndex] /= self.stackAveraging
			self._rectangularScanStep()
		self.stackCurrentFrame += 1
		
	def generateCameraScanWave(self, regionWave, name):
		wave = Wave.Wave(data = N.zeros_like(regionWave.data), \
			dataLabels = ['dummy'], \
			x0 = self.positioner.position - regionWave.x0, \
			dx = -regionWave.dx, \
			coordinateLabels = ['positionerX', 'positionerY', 'positionerZ'], \
			iterationMode = 'meander')
		self.cameraScanWaves[name] = wave
		if self.microscopeControlWindow:
			self.microscopeControlWindow.updateCameraScanWaveList()
	
	def cameraScan(self, nameOfScanWave, streamRegion):
		scanWave = self.cameraScanWaves[nameOfScanWave]
		postProcessing = self.cameraManager.stopStream
		filename = nameOfScanWave + 'CameraStream'
		self.cameraManager.startStream(streamRegion, filename)
		self.scan(scanWave, self.cameraManager, lambda : None, 
			self._rectangularScanStep, postProcessing)		
