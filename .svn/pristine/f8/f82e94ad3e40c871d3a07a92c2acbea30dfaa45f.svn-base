#***** Microscopes.py *****

"""This module contains the definition of the class Microscope and
its subclasses. A Microscope is something that combines different
hardware elements to allow a coordinated use of them."""

from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.Core import autoLog, info
from MicroscopyPython.Microscopes.PhotonicForceMicroscope import \
	PFMwithLaserScanner
from scipy import ndimage
import MicroscopyPython as M
import numpy as N
import pyximport
from time import clock

pyximport.install(setup_args={'include_dirs':[N.get_include()]})
from ParticleSorterCalculations import _calculateTrapPath


class ParticleSorter(PFMwithLaserScanner):
	"""Class with particle sorting capabilities.
	
	A ParticleSorter is a PFMwithLaserScanner, but with disabled 
	data acquisition capabilities. It provides methods to detect 
	and displace particles."""
	def __init__(self, settings, cameraManager, positioner, laserScanner, \
		digitalSwitchArray = None):
		"""Constructor.
		
		Communication to a ScopeManager is disabled by default.
		
		@param cameraManager: See L{Microscope.__init__}
		@param positioner: See L{Microscope.__init__}
		@param laserScanner: See L{PFMwithLaserScanner.__init__}
		@param digitalSwitchArray: DigitalSwithArray instance to control 
		illumination. If None, hardware switching is assumed."""
		PFMwithLaserScanner.__init__(self, None, \
			cameraManager, positioner, laserScanner)
		self.settings = settings
		self.digitalSwitchArray = digitalSwitchArray
		
		# The sorterControlWindow variable will be set when a
		# ParticleSorterControlWindow is instantiated.
		self.controlWindow = None
		
		# fill itemList of cameraManager
		self._modifyCameraManager()
		
		# registry
		self.registryFile = None
		self.manipulationStart = False
		self.isRegistering = False
		self.registeredStart = False
		
		self.laserScanner.waveFormOutput.registerTaskDoneEvent(enable = True, \
			minNumberOfSamples = 3)
		
		# sorting mode can be: only brightfield 'B', only fluorescence 'F', or
		# fluorescence for classification and brightfield for contour detection 'FB'
		self.setSortingMode('B')
		
		# default regions
		self.setImageProcessingRegion()
		self.setSortingRegion()
		
		# positions of particles are stored with global coordinates;
		self.particleCoords = N.zeros((2,0), dtype=float)
		self.lastParticleCoords = N.zeros((2,0), dtype=float)
		self.posParticleCoords = N.zeros((2,0), dtype=float)
		self.negParticleCoords = N.zeros((2,0), dtype=float)
		self.overlayParticleCoords = N.zeros((2,0), dtype=float)
		self.wrongSizeParticleCoords = N.zeros((2,0), dtype=float)
		self.particleContourCoords = N.zeros((2,0), dtype=float)
		self.trapStartCoordinates = N.zeros((2,0), dtype=float)
		
		# threshold value for particle detection
		self.setBrightfieldThreshold(settings.brightfieldThreshold)
		self.setBrightfieldSizeThreshold(settings.brightfieldSizeThreshold)
		self.setFluorescenceThreshold(settings.fluorescenceThreshold)
		self.setFluorescenceSizeThreshold(settings.fluorescenceSizeThreshold)
		self.cameraManager.setBackground()
		self.classificationTolerance = 30 # in pixels
		
		# set default drag direction and velocity
		self.setDragDirection(settings.dragDirection)
		self.setDragVelocities(settings.dragVelocities)
		
		# the velocity of transport medium
		self.autoFlowVelocity = settings.autoFlowVelocity
		self.flowVelocity = settings.flowVelocity
		self.autoFlowVelList = [self.flowVelocity] * 20
		self.flowMarkerPos = N.array([[0.],[0.]])
		
		self.setImageProcessing(False)
		
		# time between image acquisition and reaction of 
		# the laser mirror in seconds
		self.actionDelay = []
		self.cameraManager.appendTodoOnceItem(self._updateActionDelay)
		
		# drag particle at center by default; parameters for contour handling
		self.setDragHandle(settings.isDraggingAtCenter, settings.contourFactor)
		
		# default position for trap if not used for dragging
		self.trapParkingCoordinates = settings.trapParkingCoordinates
		
		# timing and arrays for trap positions
		self.setTiming(settings.sampleRate, settings.numberOfSamples)
			
		# Here, disabling of some functionalities of 
		# PFMwithLaserScanner might be necessary
	
	def _modifyCameraManager(self):
		self.cameraManager.insertTodoItem('checkDragDone', 2, \
			self.checkDragDone)
		self.cameraManager.insertTodoItem('imageProcessing', 5, \
			self.imageProcessing)
		self.cameraManager.insertTodoItem('updateImageProcessingWin', 6, \
			self._updateImageProcessingWin)
		self.cameraManager.insertTodoItem('classification', 7, \
			self.classification)
		self.cameraManager.insertTodoItem('localization', 8, \
			self.localization)
		self.cameraManager.insertTodoItem('manipulation', 9, \
			self.manipulation)
	
	@autoLog
	def setTiming(self, sampleRate, numberOfSamples, finite = True):
		"""Sets the timing of the laserScanner and the modifies the 
		concerned properties of the particleSorter."""
		self.sampleRate = sampleRate
		self.numberOfSamples = numberOfSamples
		self.path = self.trapParkingCoordinates.repeat( \
			numberOfSamples, 1)
		self.output = self.path[:,:2]
		self.timeLine = N.arange(numberOfSamples, dtype = float) / sampleRate
		self.laserScanner.setTiming(sampleRate, numberOfSamples, \
			finite)
	
	def setImageProcessing(self, on = True):
		self._isImageProcessing = on
		if on:
			frame  = self.cameraManager.getImageFromRegion( \
		 		self.cameraManager.frame, self.imageProcessingRegion)
			self.diff = N.empty_like(frame)
			self.diff2 = N.empty_like(frame)
			self.max = N.empty_like(frame)
			self.filter = N.empty_like(frame)
			self.close = N.empty_like(frame)
			self.open = N.empty_like(frame)
			self.dilate = N.empty(frame.shape, N.bool)
			self.water = N.empty(frame.shape, N.bool)
			self.erode = N.empty(frame.shape, N.bool)
			self.label = N.empty(frame.shape, N.int32)
			self.lastLabel = N.empty(frame.shape, N.int32)
			self.labelFluo = N.empty(frame.shape, N.int32)
		else:
			self.setClassification(False)
			self.setLocalization(False)
		self.cameraManager.switchOnTodoItems(['imageProcessing'], on = on)
		self.updateControlWindow('setImageProcessing')
	
	def setClassification(self, on = True):
		self._isClassifying = on
		if on:
			self.setImageProcessing(True)
			self.fluoShift = N.zeros(tuple(N.diff( \
				self.cameraManager.getCornerIndices( \
				self.imageProcessingRegion), axis=1).flatten()+1), \
				dtype=N.int16)
		self.cameraManager.switchOnTodoItems( \
			['classification'], on = on)
		self.updateControlWindow('setClassification')
	
	def setLocalization(self, on = True):
		self._isLocalizing = on
		if on:
			self.setImageProcessing(True)
		else:
			self.setManipulation(False)
		self.cameraManager.switchOnTodoItems(['localization'], on = on)
		self.updateControlWindow('setLocalization')
		
	def setManipulation(self, on = True, resetCounter = True):
		self._isManipulating = on
		if on:
			if resetCounter:
				self.counter = 0
			self.setLocalization(on)
		self.cameraManager.switchOnTodoItems( \
			['checkDragDone', 'manipulation'], on = on)
		self.cameraManager.appendTodoOnceItem(self.markTrapPath)
		self.updateControlWindow('setManipulation')
	
	@autoLog
	def setBrightfieldThreshold(self, value):
		self.brightfieldThreshold = value
		self.updateControlWindow('setBrightfieldThreshold')
	
	@autoLog
	def setBrightfieldSizeThreshold(self, value, maxValue=None):
		self.brightfieldSizeThreshold = value
		if maxValue == None:
			maxValue = self.camera.getFrameSize().prod()
		self.brightfieldSizeThresholdMax = maxValue
		self.updateControlWindow('setBrightfieldSizeThreshold')
	
	@autoLog
	def setFluorescenceThreshold(self, value):
		self.fluorescenceThreshold = value
		self.updateControlWindow('setFluorescenceThreshold')
	
	@autoLog
	def setFluorescenceSizeThreshold(self, value):
		self.fluorescenceSizeThreshold = value
		self.updateControlWindow('setFluorescenceSizeThreshold')
	
	def setImageProcessingRegion(self, region = None):
		if region == None:
			region = self.cameraManager.getRegionFromFullFrame()
		self.imageProcessingRegion = region
		self.cameraManager.addRegion(region, 'Image Processing')
		self.cameraManager.showRegion('Image Processing', True, \
			color=(1,0,0,0.5))
	
	def setSortingRegion(self, region = None, dragDistanceFactor = 0.1):
		"""Defines the sorting region. dragDistanceFactor defines which part 
		of the region is walked across by the trap. For example, if 
		dragDistanceFactor = -0.1, only 90% of the region is walked across."""
		if region == None:
			region = self.imageProcessingRegion
		self.sortingRegion = region
		self.dragDistanceFactor = dragDistanceFactor
		self.cameraManager.addRegion(region, 'Sorting')
		self.cameraManager.showRegion('Sorting', True, color=(1,0,0,0.5))
	
	def setSortingMode(self, mode):
		"""Sets the sorting mode. Only brightfield 'B', only fluorescence 'F', 
		or fluorescence for classification and brightfield for contour 
		detection 'FB'."""
		assert mode in ['B', 'F', 'FB']
		self.sortingMode = mode
		if mode == 'FB':
			self.cameraManager.setIllumination('auto', 'on')
		elif mode == 'B':
			self.cameraManager.setIllumination('on', 'off')
		elif mode == 'F':
			self.cameraManager.setIllumination('off', 'on')
		self.updateControlWindow('setSortingMode')
		
	@autoLog
	def setDragDirection(self, direction):
		"""Sets to drag direction.
		
		@param dragDirection: Direction to be dragged at. +1 
		for positive, -1 for negative direction relative to 
		global coordinate system.
		@type dragDirection: int"""
		assert direction in [-1, 1]
		self.dragDirection = direction
		self.updateControlWindow('setDragDirection')
	
	@autoLog
	def setDragVelocities(self, velocities):
		"""Sets the drag velocities.
		
		@param velocities: Maximum velocity, minimum velocity, and 
		acceleration with which the laserScanner is moved. Minimum
		velocity and acceleration are optional. Values in m/s or m/s^2.
		@type velocities: list of floats"""
		self.dragVelocities = velocities
		self.updateControlWindow('setDragVelocities')
	
	def setDragVelocitiesWithDistance(self, vmin=0, vmax=100e-6, \
		distance=10e-6):
		"Linear increase of velocity from vmin to vmax within distance."
		acc = (vmax**2 - vmin**2) / (2 * distance)
		self.setDragVelocities([vmin, vmax, acc])
	
	@autoLog
	def setFlowVelocity(self, velocity):
		"""Sets the flow velocity to a certain value. If velocity is None, 
		the flow velocity is detected automatically by change of particle 
		positions."""
		if velocity == None:
			self.autoFlowVelocity = True
		else:
			self.autoFlowVelocity = False 
			self.flowVelocity = velocity
		self.updateControlWindow('setFlowVelocity')
	
	@autoLog
	def setDragHandle(self, center, contourFactor = None):
		"""Defines whether a particle is dragged at its center or at
		its contour.
		
		@param center: True if drag at center, False if drag at 
		contour.
		@type center: Boolean
		@param contourFactor: In case of dragging at contour, this factor 
		scales the distance between particle center and contour. By setting 
		this value smaller than 1, one can make sure the particle is grabbed 
		within the contour.
		@type contour: Float"""
		self.isDraggingAtCenter = center
		if contourFactor:
			self.contourFactor = contourFactor
		self.updateControlWindow('setDragHandle')
	
	def setRegistry(self, enable, filename = None, mode = 'w', \
		autoDisable = False):
		"""If enabled information about every particle sorted is written to 
		a file. If filename is None, a filename is generated with help of 
		MicPy's LogAssistant. If singleParticle is True, only one particle per 
		manipulation is registered.
		
		Columns are (11 in total):
		manipulation counter | x before manipulation | y before manipulation |
		flow velocity | drag direction |drag velocity min | drag vel max | 
		drag accelaration | drag duration | x after manipulation | 
		y after manipulation"""
		self.cameraManager.appendTodoOnceItem(self._setRegistry, \
			enable, filename, mode, autoDisable)
	
	def _setRegistry(self, enable, filename, mode, autoDisable):
		if enable:
			if filename == None:
				logAss = M.getLogAssistant()
				filename = logAss.name + ' registry.csv'
			self.registryFile = open(filename, mode)
			self.registerAutoDisable = autoDisable
			self.registerEnable = True
		else:
			if self.registryFile:
				self.registryFile.close()
			self.cameraManager.cameraWindow.showLine( \
				self.settings.registerMarkerName, False)
		self.isRegistering = enable
	
	def imageProcessing(self):
		"""Image processing. 
		
		This method can be put into the todoOften list."""
		if self.cameraManager.isBrightfieldImage():
			self.processBrightfieldImage()
		else:
			self.processFluorescenceImage()
		self.markFlowVelocity()
	
	def processBrightfieldImage(self):
		"""Detects the position of a multiple particles located within 
		the sorting region."""
		self.background = self.cameraManager.getImageFromRegion( \
		 self.cameraManager.background, self.imageProcessingRegion)
		self.image = self.cameraManager.getImageFromRegion( \
		 self.cameraManager.frame, self.imageProcessingRegion)
		N.subtract(self.image, self.background, self.diff)
		N.subtract(self.background, self.image, self.diff2)
		N.maximum(self.diff, self.diff2, self.max)
		#self.filter = ndimage.filters.minimum_filter(self.diff, size=3)
		self.thres = N.where(self.max<self.brightfieldThreshold, 0, self.max)
		st = ndimage.morphology.generate_binary_structure(rank=2, \
			connectivity=1)
#		ndimage.morphology.grey_dilation(self.thres, footprint = st, \
#			output = self.dilate)
		ndimage.morphology.binary_dilation(self.thres, st, output = self.dilate)
		ndimage.morphology.binary_fill_holes(self.dilate, st, \
			output = self.water)
		ndimage.morphology.binary_erosion(self.water, st, iterations=2, \
			output = self.erode)
		self.lastLabel[:] = self.label[:] 
		n = ndimage.measurements.label(self.erode, st, self.label)
		self.particleLabels = range(1, n+1)
		# list of slices for all particles in actual image 
		self.objects = ndimage.measurements.find_objects(self.label)
		self.control = self.erode
		# set labels for positive and negative classification in case of 
		# classification disabled
		self.posParticleLabels = [i for i in self.particleLabels]
		self.negParticleLabels = []
	
	def processFluorescenceImage(self):
		"""Detects the position of a multiple particle located within 
		the sorting region."""
		self.background = self.cameraManager.getImageFromRegion( \
		 self.cameraManager.fluorescenceBackground, self.imageProcessingRegion)
		self.image = self.cameraManager.getImageFromRegion( \
		 self.cameraManager.frame, self.imageProcessingRegion).view(N.int16)
		N.subtract(self.image, self.background, self.diff)
		ndimage.filters.minimum_filter(self.diff, size=3, output = self.filter)
		self.thres = N.where(self.filter<self.fluorescenceThreshold, 0, \
			self.filter)
		st = ndimage.morphology.generate_binary_structure(rank=2, \
			connectivity=1)
		ndimage.morphology.binary_closing(self.thres, structure=st, \
			iterations=2, output = self.close)
		ndimage.morphology.binary_opening(self.close, st, output = self.open)
		ndimage.measurements.label(self.open, st, self.labelFluo)
		self.control = self.open
	
	def classification(self):
		"""Extracts information from imageProcessing and updates list with 
		particle labels depending on sorting mode. 
		
		- self.sum: list of pixel sums
		- self.fluoShiftedParticleLabel: list of labels which corresponds to last 
			fluorescence image
		- self.inSizeParticleLabel: list of labels which fit into bright field 
			size range
		- self.posParticleLabel: list of labels with overall positive 
			classification
		- self.negParticleLabel: list of labels with overall negative 
			classification (all execpt positive)
		
		This method can be put into the todoOften list. """ 
		if self.sortingMode == 'FB':
			if not self.cameraManager.isBrightfieldImage():
				# estimate to positions of particles in subsequent bright 
				# field image
				shift = int(round(-self.flowVelocity/self.camera.getFrameRate()/ \
					self.camera.getPixelSize()[1]))
				self.fluoShift = N.roll(self.labelFluo, shift, axis=1)
				self.fluoShift[:,:shift+1] = 0
			else:
				# calculate sums of each labeled particle for classification in 
				# size
				self.sums = ndimage.measurements.sum(self.erode, \
					self.label, self.particleLabels)
				self.fluoShiftedParticleLabel = []
				self.inSizeRangeParticleLabel = []
				self.posParticleLabels = []
				self.negParticleLabels = []
				for label, sum in zip(self.particleLabels, self.sums):
					# check whether predicted position of a fluorescence signal
					# overlays with a particle in bright field image and size 
					# is in between threshold values
					xSlice, ySlice = self.objects[label-1]
					tol = self.classificationTolerance
					xSlice = slice(max(0, xSlice.start - tol), \
						min(self.fluoShift.shape[0], xSlice.stop + tol))
					predicted = self.fluoShift[(xSlice, ySlice)].any()
					inSize = sum > self.brightfieldSizeThreshold and \
						sum < self.brightfieldSizeThresholdMax
					if predicted:
						self.fluoShiftedParticleLabel.append(label)
					if inSize:
						self.inSizeRangeParticleLabel.append(label)
					if predicted and inSize:
						self.posParticleLabels.append(label)
					else:
						self.negParticleLabels.append(label)
				
		elif self.sortingMode == 'B':
			if self.cameraManager.isBrightfieldImage():
				self.sums = ndimage.measurements.sum(self.erode, self.label, \
					self.particleLabels)
				self.posParticleLabels = []
				self.negParticleLabels = []
				for label, sum in zip(self.particleLabels, self.sums):
					inSize = sum > self.brightfieldSizeThreshold and \
						sum < self.brightfieldSizeThresholdMax
					if inSize:
						self.posParticleLabels.append(label)
					else:
						self.negParticleLabels.append(label)
	
	# TODO: Not working yet. Might be a VTK problem
	def labelClassification(self):
		name = self.settings.classificationTextName
		if len(self.posParticleLabels) > 0:
			indices = [i-1 for i in self.posParticleLabels]
			coords = self.posParticleCoords
			wxCoords = self.camera.coordinatesToVtkIndices(coords)
			wxTextCoords = wxCoords + N.array([[0],[-30]]) 
			color = self.settings.classificationMarkerColor
			text = self.sums[indices]
			for win in self.cameraManager.cameraWindowList:
				win.displayText(name, show=self._isClassifying, text=text, \
					color=color, position=wxTextCoords, fontSize=12)
		else:
			for win in self.cameraManager.cameraWindowList:
				win.displayText(name, show=self._isClassifying)
	
	def _indicesToCoords(self, indices):
		"""Convert indices of frames after image processing to global
		coordinates. """
		globIndices = indices + self.cameraManager.getCornerIndices( \
			self.imageProcessingRegion)[:,0:1]
		globCoords = self.camera.frameIndicesToCoordinates(globIndices)
		return globCoords
	
	def _indexFromLabel(self, array, labels):
		"""Does label indexing in an array of shape ((2,)). Labels are 
		counted 1,2,..., but indexing in arrays needs 0,1,... """
		if array.shape[1] > 0:
			index = [i-1 for i in labels]
			return array[:, index]
		else:
			return array
	
	def localization(self):
		"""Extracts information from imageProcessing and classification and 
		updates particle coordinates. 
		
		This method can be put into the todoOften list. """ 
		if self.sortingMode == 'FB' or self.sortingMode == 'B':
			
			if self.cameraManager.isBrightfieldImage():
				
				# keep last coordinates for determination of flow velocity
				lastParticleCoords = self.posParticleCoords.copy()
				
				# coordinates of all particles
				self.particleIndices = centerIndices = N.array( \
					[ndimage.measurements.center_of_mass(self.erode, self.label, \
					i) for i in self.particleLabels]).T.reshape((2,-1))
				self.particleCoords = self._indicesToCoords(centerIndices)
				
				# generate arrays with frame indices from label lists
				posCenterIndices = self._indexFromLabel(centerIndices, \
					self.posParticleLabels)
				negCenterIndices = self._indexFromLabel(centerIndices, \
					self.negParticleLabels)
				inSizeRangeCenterIndices = self._indexFromLabel(centerIndices, \
					self.inSizeRangeParticleLabel)
				fluoShiftedCenterIndices = self._indexFromLabel(centerIndices, \
					self.fluoShiftedParticleLabel)
				
				# get global indices and coordinates 
				self.posParticleCoords = self._indicesToCoords(posCenterIndices)
				self.negParticleCoords = self._indicesToCoords(negCenterIndices)
				self.inSizeRangeParticleCoords = \
					self._indicesToCoords(inSizeRangeCenterIndices)
				self.fluoShiftedParticleCoords = \
					self._indicesToCoords(fluoShiftedCenterIndices)
				
				# keep last coordinates for determination of flow velocity
				self.lastParticleCoords = lastParticleCoords
				
				self.markLocalization()
				self._updateFlowVelocity()
				
				# localize contour position
				if not self.isDraggingAtCenter:
					contourIndices = posCenterIndices.copy()
					dy = N.sqrt(1. * self.brightfieldSizeThreshold / N.pi)
					for i in xrange(posCenterIndices.shape[1]):
						x0, y0 = posCenterIndices[:,i]
						x0n, y0n = int(round(x0)), int(round(y0))
						if self.dragDirection > 0:
							seg = self.thres[:x0n, y0n-dy:y0n+dy]
							segment = seg[::-1]
						else:
							segment = self.thres[x0n:, y0n-dy:y0n+dy]
						# maybe better: 
						# dx = N.argmax(N.median(segment, axis=1), axis=0)
						dx = N.median(N.argmax(segment, axis = 0))
						dx *= self.contourFactor * -self.dragDirection
						contourIndices[0,i] += dx
					self.particleContourCoords = \
						self._indicesToCoords(contourIndices)
				self.markContour()
	
	def markLocalization(self):
		"""Mark particle in camera window."""
		for win in self.cameraManager.cameraWindowList:
			if self._isLocalizing:
				win.generateCross( \
					self.camera.coordinatesToVtkIndices( \
					self.negParticleCoords), \
					self.settings.particleMarkerSize,\
					self.settings.particleMarkerName, \
					self.settings.particleMarkerColor)
			win.showLine(self.settings.particleMarkerName, \
				show = self._isLocalizing)
			if self._isClassifying:
				win.generateCross( \
					self.camera.coordinatesToVtkIndices( \
					self.posParticleCoords), \
					self.settings.classificationMarkerSize,\
					self.settings.classificationMarkerName, \
					self.settings.classificationMarkerColor)
			win.showLine(self.settings.particleMarkerName, \
				show = self._isClassifying)
	
	def markContour(self):
		for win in self.cameraManager.cameraWindowList:
			win.generateCross( \
				self.camera.coordinatesToVtkIndices( \
				self.particleContourCoords), \
				self.settings.contourMarkerSize, \
				self.settings.contourMarkerName, \
				self.settings.contourMarkerColor)
			win.showLine(self.settings.contourMarkerName, \
				show = not self.isDraggingAtCenter)
	
	def checkDragDone(self):
		"""Checks whether sorter is ready to drag."""
		self.dragDone = self.laserScanner.checkWaveFormDone()
		
	def manipulation(self):
		"""Checks whether last sorting operation is finished, checks whether 
		there is at least one particle to sort, calculates coordinates for 
		optical trap, and starts movement of the trap. 
		
		This method can be put into the todoOften list. """
		if self.dragDone:
			if self.manipulationStart:
				self._registerDone()
				self.manipulationStart = False
			
			if self.isDraggingAtCenter:
				trapStartCoordinates = self.posParticleCoords
			else:
				trapStartCoordinates = self.particleContourCoords
			
			self.trapStartCoordinates = \
				self.cameraManager.filterCoordsInRegion( \
				self.posParticleCoords, self.sortingRegion, \
				output = trapStartCoordinates)
			
			# make sure first to entries are far from sorting region in case no 
			# particle was detected
			self.path[0:2,:] = self.trapParkingCoordinates
			self.output = self.path[:,:2]
			
			if self.trapStartCoordinates.shape[1] > 0:
				self.counter += 1
				self._manipulation()
				self._updateActionDelay()
				self._registerStart()
				self.manipulationStart = True
				
		self.markTrapPath()
	
	def _getFlattenedParticleCoords(self, closeTo = (0,0)):
		coords = self.posParticleCoords
		if coords.shape[1] > 0:
			p = N.array(closeTo).reshape((2,1))
			dist = N.sqrt(N.sum((coords - p)**2, axis = 0))
			i = N.argmin(dist)
			x, y = coords[:,i:i+1].flatten()
		else:
			x, y = float('nan'), float('nan')
		return x, y
		
	def _registerStart(self):
		if self.isRegistering and self.registerEnable:
			x, y = self._getFlattenedParticleCoords()
			min, max, acc = self.dragVelocities
			self.registryFile.write( \
				'{0:d};{1:e};{2:e};{3:e};{4:d};{5:e};{6:e};{7:e};{8:e};'.format( \
				self.counter, x, y, self.flowVelocity, self.dragDirection, \
				min, max, acc, self.duration))
			self.registeredStart = True
	
	def _registerDone(self):
		if self.isRegistering and self.registerEnable and self.registeredStart:
			self.registeredStart = False
			x, y = self._getFlattenedParticleCoords()
			self.registryFile.write('{0:e};{1:e}\n'.format( \
				x, y))
			if self.registerAutoDisable:
				self.registerEnable = False
			coords = N.array([x,y]).reshape((2,1))
			self.cameraManager.cameraWindow.generateCross( \
				self.camera.coordinatesToVtkIndices(coords), 10, \
				self.settings.registerMarkerName, \
				self.settings.registerMarkerColor)
	
	def _manipulation(self):
		# determine order for particles to be sorted
		order = N.argsort(self.trapStartCoordinates[1])
		if self.flowVelocity >= 0:
			order = tuple(order)
		else:
			order = tuple(order[-1::-1])
		startCoords = self.trapStartCoordinates[:,order]
		# time array t has length self.numberOfSamples
		t = self.timeLine
		# t1 is the time between last image acquisition and last action of 
		# laser scanner
		t1 = N.mean(N.array(self.actionDelay))
		vmin, vmax, a1 = self.dragVelocities
		vflow = self.flowVelocity
		d = self.dragDirection
		f = self.dragDistanceFactor
		[[x1, x2], [_, _]] = self.cameraManager.getCornerCoords( \
			self.sortingRegion)
		# final position of trap path is set
		xend = x2 + (x1 - x2) * (0.5 + d * 0.5 + d * f)
		# calculate desired trap positions for each output sample with 
		# index i at time t[i] 
		i = _calculateTrapPath(self.path, startCoords, \
			xend, t + t1, t1, vmin * d, vmax * d, a1 * d, vflow)
		# number of necessary positions now in i
		# we make sure the trap is moved to parking positions afterwards
		# NIDAQ task needs at least 2 samples
		self.duration = 1.0 * i / self.sampleRate
		if i < self.numberOfSamples:
			i += 1
		else:
			self.path[:,-1:] = self.trapParkingCoordinates
		self.output = self.path[:,:i]
		# move galvos
		self.laserScanner.setWaveForm(self.output.copy())
	
	def _updateFlowVelocity(self):
		if self.autoFlowVelocity:
			coords = self.cameraManager.filterCoordsInRegion( \
				self.posParticleCoords, self.sortingRegion)
			last = self.cameraManager.filterCoordsInRegion( \
				self.lastParticleCoords, self.sortingRegion)
			# not too complicated: only calculate flow velocity if number of 
			# particles did not change since last frame
			if coords.shape == last.shape:
				# at least the sign of flowVelocity must be correct
				direction = self.flowVelocity / abs(self.flowVelocity)
				# only consider positions of particles that have not been moved 
				# by the trap
				closeTo = N.asscalar(N.abs(N.diff( \
					self.cameraManager.getCornerCoords( \
					self.sortingRegion)[0]))) / 5
				mask = N.abs(coords[0] - last[0]) < closeTo
				dist = coords[1,mask] - last[1,mask]
				vel = dist * self.camera.getFrameRate()
				if self.sortingMode == 'FB':
					vel *= 2
				# check if all particles moved to the right direction 
				# (otherwise one left the frame and a one new entered from 
				# the other side)	
				if (vel / direction > 0).all():
					del self.autoFlowVelList[:len(vel)]
					self.autoFlowVelList.extend(vel)
					self.flowVelocity = N.asscalar(N.mean(self.autoFlowVelList))
					self.updateControlWindow('setFlowVelocity')
			
	def _updateActionDelay(self):
		# estimate new time delay
		if len(self.actionDelay) > 20: self.actionDelay.pop(0)
		delay = clock() - self.camera.getLastAcquisitionClock()
		self.actionDelay.append(delay)
	
	def markTrapPath(self, enable = True):
		for win in self.cameraManager.cameraWindowList:
			win.generateLine( \
				self.camera.coordinatesToVtkIndices( \
				self.output[:,:-1]), self.settings.trapPathMarkerName, \
				self.settings.trapPathMarkerColor)
			win.showLine(self.settings.trapPathMarkerName, \
				show = self._isManipulating)
	
	def markFlowVelocity(self):
		x1,x2 = Wave.waveGetCornerCoordinates( \
			self.cameraManager.getRegionFromFullFrame())[1,0:2]
		self.flowMarkerPos[1] += self.flowVelocity / self.camera.getFrameRate()
		self.flowMarkerPos[1] = ((self.flowMarkerPos[1]-x1)%(x2-x1))+x1 
		for win in self.cameraManager.cameraWindowList:
			win.generateLine( \
				self.camera.coordinatesToVtkIndices(self.flowMarkerPos) + \
				N.array([[0,0],[-10,10]]), self.settings.flowMarkerName, \
				self.settings.flowMarkerColor)
			win.showLine(self.settings.flowMarkerName, True)
	
	def checkImageProcessing(self, controlMode='B'):
		assert controlMode in ['B', 'F', None]
		self.controlMode = controlMode
		if controlMode == None:
			if hasattr(self, 'imageProcessingWin'):
				self.imageProcessingWin.Hide()
			self.cameraManager.switchOnTodoItems(['updateImageProcessingWin'], \
				False)
		else:
			try:
				self.imageProcessingWin.Show()
			except:
				from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
				self.imageProcessingWin = VTK2dWindow(pos=(973,0), \
					title='Image processing', size=(600,500), statusBar=True)
			[[a,b],[c,d]] = self.cameraManager.getCornerIndices( \
				self.imageProcessingRegion)
			self.imageProcessingWin.setSize((d-c, b-a))
			self.imageProcessingWin.Show()
			self.control = N.empty_like( \
				self.cameraManager.getImageFromRegion( \
		 		self.cameraManager.frame, self.imageProcessingRegion))
			self.cameraManager.switchOnTodoItems(['updateImageProcessingWin'], \
				True)
	
	def _updateImageProcessingWin(self):
		if self.controlMode=='B' and self.cameraManager.isBrightfieldImage() \
			or self.controlMode=='F' and not \
			self.cameraManager.isBrightfieldImage():
			self.imageProcessingWin.setData(self.control.astype(N.int16))
			self.imageProcessingWin.setColorScale(0, self.control.max())
			self.imageProcessingWin.render()
	
	def count(self):
		# divide image processing region into four quadrants
		pass
	
	def updateControlWindow(self, *args):
		"""Calls the update function of its GUI-controlWindow.
		
		@param *args: optional; specifies which part of the GUI to update
		@type *args: string -> list of strings"""
		if self.controlWindow and hasattr(self.controlWindow, 'update'):
			self.controlWindow.update(*args)
