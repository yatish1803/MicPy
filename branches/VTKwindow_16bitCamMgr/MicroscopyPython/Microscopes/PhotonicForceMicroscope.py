#***** Microscopes.py *****

"""This module contains the definition of the class Microscope and
its subclasses. A Microscope is something that combines different
hardware elements to allow a coordinated use of them."""

from MicroscopyPython import Settings, Utilities
from MicroscopyPython.Core import info, warning, debug
from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.DataStructures.Convert.MicPyVoltage import \
	waveFrom1dStream
from MicroscopyPython.HardwareManagers.FunctionList import FunctionList
from MicroscopyPython.Microscopes.Microscope import Microscope
from os import path as path
from scipy import linalg as linalg
from time import sleep
import MicroscopyPython as M
import Theory
import numpy as N
import pylab as P

def scanCoordinatesToWaveForm(scanCoordinates, scanSamples, \
	emptyCoordinates, emptySamples, parkingPosition, parkingSamples, \
	referencePosition = (0,0), referenceSamples = 0, \
	referencePeriod = 1):
	"""Convert scan coordinates to output coordinates for scanner.
	
	This function generates the output coordinates for a laser scanner.
	The output coordinates consist of the scanCoordinates that are to
	be visited during the scan and additional positions that are to be
	visited in between. These are:
	
	A time multiplexed empty scan of the given emptyCoordinates.
	
	A parking position that is visited once for every scan point. Can
	be used to hold a particle outside scan area during empty scan
	(non multiplexed)
	
	A reference position outside the scan area that is visited every n
	scan points (n = referencePeriod).	
	
	@param scanCoordinates: List of points that are to be scanned.
	@type scanCoordinates: Numpy-array(2 x n)
	
	@param scanSamples: The number of samples that are to be
	generated at each scan position.
	@type scanSamples: Integer
	
	@param emptyCoordinates: The positions of the time multiplexed
	empty scan.
	@type emptyCoordinates: Numpy-array(2 x n)
	
	@param emptySamples: The number of samples that are to be
	generated for every empty position (time multiplexed empty scan).
	@type emptySamples: Integer
	
	@param parkingPosition: The position the laser is pointed to
	during parking.
	@type parkingPosition: N.array(x,y)
	
	@param parkingSamples: The number of samples that are to be
	generated for every parking interval.
	@type parkingSamples: Integer
	
	@param referencePosition: The laser is pointed to this position for
	reference purposes to account for drifts etc.
	@type referencePosition: (x, y)
	
	@param referenceSamples: The number of samples of the output device
	that the laser shall stay at the reference position each time it
	goes there.
	@type referenceSamples: Integer
	
	@param referencePeriod: The number of points scanned before the
	reference point is visited again. Must be a factor of the total
	number of points in the scanCoordinates.
	@type referencePeriode: Integer
	
	@return: A list of positions for the scanner.
	@rtype: Numpy array (2 x m)"""
	
	nCoordinates = scanCoordinates.shape[1]
	assert nCoordinates % referencePeriod == 0
	
	parkingCoordinates = N.expand_dims( \
		N.array(parkingPosition), 1) \
		.repeat(nCoordinates, 1)

	coords1 = N.expand_dims(emptyCoordinates, 2) \
		.repeat(emptySamples, 2)
	coords2 = N.expand_dims(scanCoordinates, 2) \
		.repeat(scanSamples, 2)
	coords3 = N.expand_dims(parkingCoordinates, 2) \
		.repeat(parkingSamples, 2)

	coords = N.concatenate((coords1, coords2, coords3), 2)
	del coords1, coords2, coords3

	numberOfReferences = N.floor(nCoordinates / referencePeriod)
	referenceCoordinates = N.expand_dims( \
		N.array(referencePosition), 1) \
		.repeat(numberOfReferences, 1)
	coords4 = N.expand_dims(referenceCoordinates, 2) \
		.repeat(referenceSamples, 2)
	coords = coords.reshape(2, numberOfReferences, -1)
	coords = N.concatenate((coords4, coords), 2)

	coords = coords.reshape(2, -1)
	return coords

def getMultiplexedEmptyCoordinates(region, shift):
	"""Generate coordinates for time mulitplexed empty scan.
	
	This function uses L{Wave.waveGetAllScanCoordinates} to
	generate the scan coordinates for the given region. Then the
	coordinates are shifted in the x (first) dimension by the given
	amount of steps (shift). The result can be used to perform a
	time multiplexed empty scan where every scan line is shifted,
	regardless of the iterationMode of the region.
	
	@param region: A Wave that defines the scan region.
	@type region: L{Wave.Wave}
	
	@param shift: The shift in scan points
	@type shift: Integer
	
	@return: Coordinates of the region, in the desired order.
	@rtype: Numpy-array (nDim x n)"""
	
	emptyCoordinates = Wave.waveGetAllScanCoordinates(region)
	nDim = len(emptyCoordinates)
	shape = N.hstack(([nDim], N.array(region.shape)[::-1]))
	emptyCoordinates = emptyCoordinates.reshape(shape)
	emptyCoordinates = N.roll(emptyCoordinates, shift, -1)
	return emptyCoordinates.reshape(nDim, -1)	

def generatePowerOffAtJumps(coords, onPower, offPower, \
		offSamples):
	"""Generate wave form that lowers laser power during scanner jumps.
	
	This function finds the places in time in the given coords where
	the laser scanner is supposed to jump to a new position. A new
	wave form is created that can be used to control the laser power
	during scanning. The power is set to onPower be default, but at the
	jump positions it is set to offPower for an amount of time
	specified by offSamples.
	The first position is not treated as a jump.
	
	@param coords: List of coordinates, shape (n x m), where n is the
	number of coordinates and m is the total number of samples.
	@type coords: Numpy array
	
	@param onPower: The laser power in Watt to use by default.
	@type onPower: Float
	
	@param offPower: The laser power in Watt to use during jumps.
	@type offPower: Float
	
	@param offSamples: The number of samples the laser shall be in the
	offPower state before and after every jump. [before, after]
	@type offSamplesBefore: [Integer, Integer]
	
	@return: A list of laser powers (length m).
	@rtype: Numpy array"""
	
	const = coords == N.roll(coords, 1, 1)
	jump = N.logical_not(N.all(const, 0))
	# do not treat the first position as a jump: 
	jump[0] = False
	jumpSamples = N.zeros_like(jump) == 1
	for i in range(offSamples[0] + offSamples[1]):
		jumpSamples = N.logical_or( \
			jumpSamples, N.roll(jump, i - offSamples[0]))

	return N.where(jumpSamples, offPower, onPower)

def sort3DScanLine(scanSetup, selection):
	"""Sort the result of a PFMWithLaserScanner.scan3DPoints() scan.
	
	This function takes the 'data' entry from the given scanSetup and
	sorts it according to the 'scan' entry. This means that the 1D
	'data' is reshaped to a 2D Wave with the scan index as one
	dimension and the time spent at every scan point as the other
	dimension.
	
	@param scanSetup: Data that was generated by a call to
	PFMWithLaserScanner.scan3DPoints().
	@type scanSetup: Dictionary
	
	@param selection: The selection defines which datasets of the
	aqcuired data (scanSetup['data']) shall be sorted.
	@type selection: List of Integers or Strings
	
	@return: The sorted data.
	@rtype: 2D-Wave"""
	scan = scanSetup['scanWave']
	lat = scan.data[[0,1]]
	mask = (lat != N.roll(lat, 1, 1)).any(0)
	indices = N.arange(lat.shape[1])[mask]

	samplesPerStep = N.round(scan.dx[0] / scanSetup['data'].dx[0])
	outputData = scan.data[:, indices.repeat(samplesPerStep)]
	outputData = \
		outputData.reshape((len(outputData), -1, samplesPerStep))

	indices *= samplesPerStep
	indices = indices[:, N.newaxis].repeat(samplesPerStep, 1)
	indices += N.arange(samplesPerStep)[N.newaxis]
	channelNumbers = \
		Wave.waveGetIndicesFromSelection(scanSetup['data'], selection)
	inputData = scanSetup['data'].data[channelNumbers]
	inputData = inputData[:, indices.ravel()]
	inputData = inputData.reshape((len(selection), -1, samplesPerStep))

	data = N.vstack((outputData, inputData))
	dataLabels = []
	for l in scan.dataLabels:
		dataLabels.append(l + '_output')
	for ch in channelNumbers:
		dataLabels.append(scanSetup['data'].dataLabels[ch])
	dx = [1, scanSetup['data'].dx[0]]
	return Wave.Wave( \
		data, dataLabels, N.zeros(2), dx, ['index', 't'], copy = False)

def extractRelevantPartFrom3DScanData(scanSetup, selection, holdoff):
	"""Cut away parking and jump times from scan data
	
	This function calls sort3DScanLine to reshape the data in
	scanSetup. Then, the 'darkTimes' and 'parkingRatio' entry are used
	to cut away the irrelevant part of the data at each scan point.
	
	@param scanSetup: Data that was generated by a call to
	PFMWithLaserScanner.scan3DPoints().
	@type scanSetup: Dictionary
	
	@param selection: The selection defines which datasets of the
	aqcuired data (scanSetup['data']) shall be processed.
	@type selection: List of Integers or Strings
	
	@param holdoff: The time interval that shall be discarded in
	addition to the darkTime at the beginning of each scan point.
	In seconds.
	@type holdoff: Float
	
	@return: The cropped data.
	@rtype: 2D-Wave"""
	sort = sort3DScanLine(scanSetup, selection)
	start = scanSetup['darkTimes'][1] + holdoff
	stop = sort.shape[1] * sort.dx[1]
	stop *= (1 - scanSetup['parkingRatio'])
	stop -= scanSetup['darkTimes'][0]
	return Wave.waveSlice(sort, 1, \
											start = start, stop = stop)

class PFM(Microscope):
	"""Class combining a Microscope with a scope.
	
	A PFM is a Microscope that has an additional data acquisition
	device. This device is used to acquire voltage data from a
	quadrant photo diode (QPD)."""
	def __init__(self, scopeManager, cameraManager, positioner):
		"""
		@param cameraManager: See L{Microscope.__init__}
		@param positioner: See L{Microscope.__init__}
		
		@param scopeManager: The ScopeManager to be used to acquire
		QPD voltages. The ScopeManager can be set to None if no data
		acquisition is needed.
		@type scopeManager:L{FlowControl.ScopeManager}"""
		Microscope.__init__(self, cameraManager, positioner)
		self.scopeManager = scopeManager
		
		if self.scopeManager is not None:
			self.modifyScopeManager()
			
			# The sensitivity will be set by a TheoryManager.
			self.sensitivity = N.ones(len(scopeManager.channels))	
			#self.offsetVoltage = N.zeros(len(scopeManager.channels))
			
			# define what should be recorded when a scan is performed;
			# type : channels
			self.scanSettings = {
				'avg' : scopeManager.channels, # mean values
				'std' : scopeManager.channels, # standard deviations
				'positioner' : range(positioner.numberOfAxes)}
		
		# The controlWindow variable will be set when a
		# PFMControlWindow is instantiated.
		self.controlWindow = None
		
		# The scanWaves dictionary holds all M.Wave objects that are
		# used for rectangular scans with the PFM.
		self.scanWaves = {}
		
		# The positionWaves dictionary holds all wave that store
		# position data of the PFM's positioner. Used by
		# streamQPDDataAndPositions.
		self.positionWaves = {}
		
		self.continousStream = False
	
	def scan(self, wave, manager, dataProcessing, \
		scanStep, postProcessing):
		def storeParams():
			wave.scopeManagerSettings = {
				'numberOfSamples' : self.scopeManager.numberOfSamples}
		if self.scopeManager is not None:
			self.scopeManager.todoOnce.append(storeParams)
		Microscope.scan(self, wave, manager, dataProcessing, scanStep, \
							postProcessing)
	
	def setSensitivity(self, sensitivity, channel):
		chNumber = self.scopeManager.getChannelNumber(channel)
		self.sensitivity[chNumber] = sensitivity

	def generateScanWave(self, regionWave, name):
		"""Generates a M.Wave for scanning from regionWave.
		
		This method will create a new M.Wave object and place it in
		self.scanWaves[name]. The wave's x0 and dx will be adjusted
		according to the current settings of the Microscope's
		positioner, so that the coordinates of the scan Wave are with
		respect to the Positioner's coordinate system. The wave's data
		sets will be set up according to self.scanSettings.
		
		@param regionWave: The Wave object that defines the region to
		be scanned. The coordinates are with respect to the camera
		coordinate system.
		@type regionWave: A L{Wave.Wave} object"""
		
		dataLabels = []
		
		for typ, channels in self.scanSettings.items():
			for channel in channels:
				dataLabels.append(typ + repr(channel))
		
		shape = [len(dataLabels)]
		shape.extend(regionWave.shape)
		
		data = N.zeros(shape, dtype = float)
		
		x0 = self.positioner.position - regionWave.x0
		dx = -regionWave.dx
		
		# The coordinates are now in the positioner coordinate system.
		# So the coordinate labels are positionerX, etc.
		self.scanWaves[name] = Wave.Wave(data, dataLabels, x0, dx, \
			['positionerX', 'positionerY', 'positionerZ'], \
			copy = False, iterationMode = 'meander')
		
		if self.controlWindow:
			self.controlWindow.updateScanWaveList()
	
	def generateTrajectoryScanWave(self, trajectory, name):
		"""Transform given trajectory to start from current position.
		
		"""
		
		dataLabels = ['positionerX', 'positionerY', 'positionerZ']
		
		for typ, channels in self.scanSettings.items():
			for channel in channels:
				dataLabels.append(typ + repr(channel))
		
		shape = [len(dataLabels)]
		shape.extend(trajectory.shape)
		
		data = N.zeros(shape, dtype = float)
		
		for dim in range(3):
			data[dim] = self.positioner.position[dim] - trajectory.data[dim]
		
		self.scanWaves[name] = Wave.Wave(data, dataLabels, x0 = [0], \
			dx = [1], coordinateLabels = ['index'], copy = False, \
			iterationMode = 'straight')

	def _acquireScanData(self):
		"""Save current QPD data to self.scanWave.
		
		This method is ment to be placed in the 'processScanData'-
		entry of self.scopeManager. It will compute the necessary
		results from self.scopeManager.data and store them in
		self.scanWave. The necessary results are defined by
		self.scanSettings.
		
		self.scanHoldoff is used. """
		
		self.setScanData(self.scopeManager.data)
	
	def setScanData(self, data):
		dt = 1.0 / self.scopeManager.scopeInput.sampleRate
		nHoldoff = round(self.scanHoldoff / dt)
		data = data[:, nHoldoff:]
		
		for ch in self.scanSettings['avg']:
			label = 'avg' + repr(ch)
			chNumber = self.scopeManager.getChannelNumber(ch)
			Wave.waveSetCurrentData(self.scanWave, \
				data[chNumber].mean(), label)
		
		for ch in self.scanSettings['std']:
			label = 'std' + repr(ch)
			chNumber = self.scopeManager.getChannelNumber(ch)
			Wave.waveSetCurrentData(self.scanWave, \
				data[chNumber].std(), label)
		
		for ch in self.scanSettings['positioner']:
			label = 'positioner' + repr(ch)
			Wave.waveSetCurrentData(self.scanWave, \
				self.positioner.position[ch], label)
	
	def pfmScan(self, nameOfScanWave, trajectory = False, \
			stream = False, postProcessing = None, dataProcessing = True):
		"""Perform a scan and acquire QPD data.
		
		This method will call L{Microscope.scan} with the appropriate
		parameters so that a rectangular or trajectory scan is
		performed, using the positioner.
		
		@param nameOfScanWave:	A key to an entry in self.scanWaves.
		Use L{PFM.generateScanWave} to generate new entries.
		@type nameOfScanWave:	String
		
		@param trajectory: Decides, if self._trajectoryScanStep or
		self._rectangularScanStep is used for the motion of the
		positioner. If a trajectoryScan is desired, the first three
		datasets of the scanWave have to define the coordinates of the
		trajectory.
		@type trajectory: Bool
		
		@param stream: If set to True, the scopeManager will stream
		the whole data acquired during the scan to harddisk. After the
		scan the streamed data is loaded to self.scanWaves. The name of
		the wave is the given name of the scan wave with '_stream'
		attached.
		@type stream: Bool
		
		**param dataProcessing**: Whether data is processed or not. Turn it off
		if you simply want to stream data during a positioner motion.
		**type dataProcessing**: bool"""
		
		
		# The scan holdoff defines for which time after a scan step
		# the measurement data should be rejected. This is needed to 
		# account for slow positioners.
		self.scanHoldoff = self.positioner.settings.responseTime
		
		if trajectory:
			scanStep = self._trajectoryScanStep
		else:
			scanStep = self._rectangularScanStep
		
		scanWave = self.scanWaves[nameOfScanWave]
		
		if stream:
			scanPoints = N.array(scanWave.shape).prod()
			timePerPoint = float(self.scopeManager.numberOfSamples) / \
				self.scopeManager.sampleRate
			
			scanTime = scanPoints * timePerPoint
			filename = nameOfScanWave + 'Stream'
			form = 'MicPyVoltage'
			if self.scopeManager.controlWindow.loggingModeRadioBox.GetSelection() == 3:
				form = 'HDF5'
			
			self.scopeManager.startStream(filename, scanTime, \
				round = True, channels = 'gui', format = form)
			
			# We can not call _loadScanStream in the postprocessing
			# function itself, because the stream file has to be closed
			# before. This will be done by a function in
			# scopeManager.todoOnce, so we append _loadScanStream to
			# scopeManager.todoOnce. This way, it will be called *after*
			# closing the stream file.
#			postProcessing = lambda : \
#				self.scopeManager.todoOnce.append( \
#				lambda : self._loadScanStream(filename, nameOfScanWave))
#			
#		else:
		if not postProcessing:
			postProcessing = lambda : None
		
		if dataProcessing:
			dP = self._acquireScanData
		else:
			dP = None
			
		self.scan(scanWave, manager = self.scopeManager, \
			dataProcessing = dP, \
			scanStep = scanStep, postProcessing = postProcessing)

	def modifyScopeManager(self):
		"""Configure the scopeManager for special PFM purposes.
		
		A PFM should have the ability to switch on a feedback that uses
		acquired data. This method creates the necessary todo item in
		the scopeManager and inserts a corresponding entry in the
		todoOften list.
		
		Additionally the item 'logPosition' is inserted that is used to
		log the positions of this microscope's positioner."""
		
		# moveToNextScanPosition is deprecated. It is still used by most
		# of the scanning methods. However, it does not make sense that
		# it is at the end of the todoOften list. For future
		# developments, use 'movePositioner' instead! 
		self.scopeManager.insertTodoItem('movePositioner', \
												0, lambda : None)
				
		afterStreaming = 1 + \
			self.scopeManager.todoOften.index('streamToHD')
		self.scopeManager.insertTodoItem('moveToNextScanPosition', \
			afterStreaming, lambda: None)
		self.scopeManager.insertTodoItem('processScanData', \
			afterStreaming, lambda : None)
				
		afterAcquisition = 1 + \
			self.scopeManager.todoOften.index('acquireNewData')
		self.scopeManager.insertTodoItem('feedback', \
			afterAcquisition, self.feedback)
	
		# every channel has avg and std:
		k = len(self.scopeManager.channels) * 2
		
		self.feedbackParameters = {
			'numberOfSamples' : 10,
			'setpoint' : N.zeros(k),
			'threshold' : N.array([1e-9,1e-9,1e-9]),
			'error' : N.zeros(k),
			'errorP' : N.zeros(k),
			'errorI' : N.zeros(k),
			'gainP' : N.matrix(N.zeros((3, k))), 
			'gainI' : N.matrix(N.zeros((3, k))),
			'clip' : N.ones(3) * N.inf,
			'startPosition' : N.zeros(3)}
		
		self.scopeManager.updateControlWindow('todoItemListCtrl')
	
	def switchOnFeedback(self, on = True):
		"""Switch on an off feedback.
		
		This method switches on and off the 'feedback' entry of the
		scopeManager of this pfm.
		
		@param on: If True, the feedback is switched on, if False, it is
		switched off.
		@type on: Bool"""
		if on:
			assert len(self.sensitivity) == \
				len(self.scopeManager.channels)
			self.feedbackParameters['startPosition'] = \
				self.positioner.position.copy()
			self.feedbackParameters['errorI'][:] = 0
		self.scopeManager.switchOnTodoItems(['feedback'], on)
		
		if self.controlWindow:
			self.controlWindow.feedbackOnButton.SetValue(on)
			self.controlWindow.feedbackOnButtonChange(on)
	
	def feedback(self):
		"""Feedback controlling algorithm.
		
		This method is meant to be placed in the pfm's scopeManager's
		todoItems['feedback'] entry. It will process the current
		scopeManager's data according to pfm.feedbackParameters and
		then actuate the positioner."""
		
		p = self.feedbackParameters
		
		# *current* position and std.dev. relativ to trap center
		# *current* type: 8D Numpy array
		data = self.scopeManager.getScaledData(\
			self.scopeManager.data[:, -p['numberOfSamples']:])
		current = N.hstack((data.mean(1) / self.sensitivity, \
		                            data.std(1) / self.sensitivity))
		
		# *error* : vector between current position (and std.dev) 
		#  and setpoint position (and std.dev) 
		# *error* type: 8D Numpy array
		p['error'] = current - p['setpoint']
		
		# *errorP* and *errorI*: potential and integral part of *error*
		p['errorP'] = p['error'] 
		p['errorI'] += p['errorP']
		
		# *deltaP* and *deltaI* vektor of relative movement calculated from
		# the diffenrent entries of *errorP* and *errorI*  
		deltaP = p['gainP'] * N.matrix(p['errorP']).transpose()
		deltaI = p['gainI'] * N.matrix(p['errorI']).transpose()
		
		# *newposition* of the focus relativ to the current one  
		newPosition = N.array(deltaP + deltaI).ravel()
		
		# *step*: relative step of the piezostage (3D Numpy array)
		# do clipping and thresholding
		step = newPosition
		
		#clipping (quader)
		step = N.clip(step, -p['clip'], p['clip'])
		
		#thresholding (eliptical with 
		if (linalg.norm(step/p['threshold'], ord=None)<1.0):
			step = N.zeros(3)
		
		# move piezo stage if there is a movement calculated
		if (step == 0).all():
			return
		self.positioner.moveRel(step)
		
	def feedbackSetpoint(self):
		""" Sets the setpoint of the piezo feedback to the current position
		(scaled data of scope.Manager.data) 
		Usefull e.g. for subtraction of an offset etc. 
		"""
		self.feedbackParameters['setpoint']=\
		N.array([self.scopeManager.getScaledData(self.scopeManager.data)[0].mean()\
				/self.sensitivity[0],\
				self.scopeManager.getScaledData(self.scopeManager.data)[1].mean()\
				/self.sensitivity[1],\
				self.scopeManager.getScaledData(self.scopeManager.data)[2].mean()\
				/self.sensitivity[2],0,0,0,0,0])
		
		if self.controlWindow:
			self.controlWindow.update('feedback')
			

	def startStream(self, filename, time, scopeChannels='all', logPositioner=True,\
					streamCamera=True, cameraRegion=None, movieFormat ='MicPyMovie', skip=0, average =1, timeStep=0.0, continous = False):
		"""Streams scope data, camera images and piezo positions to harddisk.
		
		@param filename: Base of name of .MicPyVoltage file, movie and position data
		@type filename: String
		
		@param time: How long data is streamed in seconds if not interrupted using --> stopStream
		@type time: Float
		
		@param scopeChannels: See scopeManager.startStream (list of channels to stream)
		@type scopeChannels: List of Integers or 'all'
		
		@param logPositions: If "True" logged piezo positions are stored to file
		@type logPositions: Bool
		
		@param streamCamera: If "True" movie is streamed to file
		@type streamCamera: Bool
		
		@param cameraRegion: Region for camera stream normally one of 
		the list cameraManager.regions
				
		@param movieFormat: Format in which to save the camera stream file. Either 
		'MicPyMovie', 'HDF5ImageStack', or 'TiffFolder'. See cameraManager.startStream
		for details.
		@type: String
		
		@param skip: See cameraManager.startStream  (skips images)
		
		@param average: See cameraManager.startStream (average over images)
		
		@param timeStep: See cameraManager.startStream  (time between images)
		
		@param continous: quasi continous streaming - sets self.continousStream to True
		a new stream  is started - but some data might be lost between the streams!!! """
		
		if continous:
			self.continousStream = True
			
		def startNewStream():
			if filename[-3:].isdigit() and filename[-4]=='-':
				newName = filename[:-3] + str(int(filename[-3:])+1).zfill(3)
			else:
				newName = filename + '-001'
			self.startStream(newName,\
				time =time, scopeChannels =scopeChannels, \
				logPositioner = logPositioner, streamCamera = streamCamera,\
				cameraRegion = cameraRegion, skip = skip, average = average,\
				timeStep = timeStep, movieFormat = movieFormat,\
				continous = self.continousStream)
		
		if logPositioner:
			def post():
				self.positioner.logPositions(False)
				name = self.scopeManager.streamFile.name
				name = name.split('.MicPyVoltage')[0]+'_positioner'
				data = self.positioner.getLoggingData()
				Utilities.store(data, name, force = True)
				
				if self.continousStream:
					startNewStream()
				else:
					if streamCamera and self.cameraManager.isStreaming:
							self.cameraManager.stopStream()
					
			self.positioner.clearPositionLog()
			self.positioner.logPositions()

		else:
			def post():
				if self.continousStream:
					startNewStream()
				else:
					if streamCamera and self.cameraManager.isStreaming:
							self.cameraManager.stopStream()
						
		if path.exists(filename+ '.MicPyVoltage'):
			info(filename+ '  already exists!!  ' + \
				'streaming aborted')
			return
		self.scopeManager.startStream(filename, time, \
				forceOverwrite=True, postProcessing = post)

		if streamCamera:
			if cameraRegion==None:
				info('Camera Streaming Error: ' + \
				'no region defined! - streaming aborted')
				return
			if self.cameraManager.isStreaming:
				self.cameraManager.newStreamFile(filename = filename +'Movie')
			else:
				self.cameraManager.startStream(cameraRegion, \
					filename + 'Movie', skip=skip,\
					average = average, format = movieFormat, timeStep = timeStep)

				
	def stopStream(self):
		"""Stops streaming scope data, camera images and piezo positions to harddisk."""
		self.continousStream = False
		self.continousStreamNumber = 0
		self.cameraManager.stopStream()
		self.scopeManager.stopStream()
	
	def approachSurface(self, surfaceTest, step, postProcessing):
		"""Move the positioner until surface is reached.
		
		This method moves the positioner in axial direction with the
		given step size. At every step, the fluctuation data is
		analyzed and the movement is stopped, if a certain criterion is
		met.
		
		@param surfaceTest: A function that is used to decide if the
		surface is reached. The function has to return a Bool value and
		takes the scanWave as parameter.
		@type surfaceTest: Bool function(wave)
		
		@param step: The step size in axial direction in meters.
		@type step: Float
		
		@param postProcessing: A function to be called after the surface
		is reached.
		@type postProcessing: function without arguments."""
		
		self.surfaceTest = surfaceTest
		
		# provide a distance of 100e-6 m:
		nz = N.abs(100e-6 /step)
		data = N.zeros((1, 1, 1, nz), dtype = float)
		regionWave = Wave.Wave(data, ['dummy'], N.zeros(3), \
		 [0, 0, -step], ['x', 'y', 'z'])  
		self.generateScanWave(regionWave, 'surfaceApproach')
		wave = self.scanWaves['surfaceApproach']
		
		try:
			self.surfaceTest(wave)
		except:
			warning('PFM: surfaceTest failed, probably due to ' + \
				'wrong scan settings')
			return
		
		self.scopeManager.setTiming(finite = True)
		self.scanHoldoff = self.positioner.settings.responseTime
		
		self.scan(wave, self.scopeManager, self._approachSurface, \
		 self._rectangularScanStep, postProcessing)
	
	def _approachSurface(self):
		self._acquireScanData()
		if self.surfaceTest(self.scanWave):
			self.startScan(False)
			self.postProcessing()
	
	def surfaceTestDisplacement(self, scanWave, channel, threshold):
		"""Test for surface contact.
		
		This method can be used as argument for approachSurface().
		
		@param scanWave: The wave that holds the data while the surface
		is approached.
		@type scanWave: L{Wave.Wave}
		
		@param threshold: Detected displacement in the z channel. When
		this level is reached, the surface approach is stopped.
		@type threshold: Float"""
		
		selection = ['avg' + repr(channel)]
		i = Wave.waveGetIndicesFromSelection( \
			scanWave, selection)[0]
		start = scanWave.data[i, 0, 0, 0]
		current = Wave.waveGetCurrentData(scanWave)[i]
		chNumber = self.scopeManager.getChannelNumber(channel)
		delta = (current - start) / self.sensitivity[chNumber]
		return delta > threshold
	
	def surfaceTestFluctuationsHalf(self, wave, channel, start = None):
		"""Test for surface contact.
		
		This method can be used as an argument to approachSurface(). It
		test for the standard deviation in the given channel to reach
		a value below half of the start value.
		
		@param wave: The scan wave that holds the scan data while the
		surface is approached.
		@type wave: L{Wave.Wave}
		
		@param channel: The channel to test the fluctuations.
		@type channel: Integer
		
		@param start: The surface is reached when the fluctuations in
		the given channel are less than start / 2. If None, the data of
		the first scan point is used.
		@type start: Float"""
		
		selection = ['std' + str(channel)]
		i = Wave.waveGetIndicesFromSelection( \
			wave, selection)[0]
		if start == None:
			start = wave.data[i, 0, 0, 0]
		current = Wave.waveGetCurrentData(wave)[i]
		return current < (0.5 * start)
	
	def checkRanges(self, maxDisplacement = [250e-9, 250e-9, 250e-9, 250e-9],\
								 autoAdjust = True):
		""" Check if a displacement of --> maxDisplacement will lead to a Voltage
			which is within the choosen input Range of the scopeManager.
			
			@param maxDisplacement: maximal expected displacement on channels in m 
			@type maxDisplacement: list or Numpy array of length of 
			number of input channels
		"""
		return maxDisplacement*self.sensitivity<self.scopeManager.ranges[:,1]
		if autoAdjust:
			self.autoSetRanges(maxDisplacement=maxDisplacement)
	
	def autoSetRanges(self, maxDisplacement = [250e-9, 250e-9, 250e-9, 250e-9]):
		""" Set input Range of the scopeManager to the lowest Range where a
			displacement of -- > maxDisplacement is still detectable (in the range)
			
			@param maxDisplacement: maximal expected displacement on channels in m 
			@type maxDisplacement: list or Numpy array of length of 
			number of input channels
		"""
		maxVoltage = maxDisplacement*self.sensitivity
		availableRanges = N.array([j for _, j in \
						self.scopeManager.definitions.availableInputRanges])
		
		for channel in self.scopeManager.channels:
			possibleRanges = maxVoltage[channel] < N.array(availableRanges)
			if possibleRanges.any():
				index = possibleRanges.argmax()
			else:
				index = len(possibleRanges)-1
				warning('pfm warning: may exceed maximal ranges of DAQ')
				warning('pfm warning: check sensitivity off channel '\
									 + N.str(channel)+ ' !!')
			bestRange = self.scopeManager.definitions.availableInputRanges[index]
			self.scopeManager.setRange(channel, bestRange, updateGUI=True)
		
	
class PFMwithLaserScanner(PFM):
	def __init__(self, scopeManager, cameraManager, positioner, \
		laserScanner,  lamp = None, laser = None):
		"""
		@param cameraManager: See L{Microscope.__init__}
		@param positioner: See L{Microscope.__init__}
		
		@param laserScanner: A positioner to move the laser mirrors.
		@type laserScanner: A L{Positioners.Galvos} object"""
		PFM.__init__(self, scopeManager, cameraManager, positioner)
		
		self.laserScanner = laserScanner
		
		self.laserScanWaves = {}
		
		self.waveFormOutputActive = False
		
		self.fastLaserScanCoordinateMapping = ['x', 'y', 'positionerZ']
		
		self.lamp = lamp
		
		self.laser = laser
		
		self.lineByLineScanning = 'off'
		
		self._moveTrapAccordingToDrag = False
		
	
	def calibrateLaserScanner(self, plotResults = False):
		self.acquireLaserScannerCalibrationFrames()
		
		self.laserScannerCorrelations = []
		peaks = []
		for i in range(2):
			corr, peak = Theory.findDisplacement(\
				self.laserScannerCalibrationFrames[0], \
				self.laserScannerCalibrationFrames[i + 1])
			self.laserScannerCorrelations.append(corr)
			peaks.append(peak)
		
		self.peaks = peaks
		
		info('applied voltages u =' + \
			repr(self.laserScannerCalibrationVoltages))
		
		displacements = N.matrix(peaks).transpose().astype(N.float64)
		displacements[0] *= -self.camera.magnification[0] * \
			self.camera.binning[0]
		displacements[1] *= -self.camera.magnification[1] * \
			self.camera.binning[1]
		
		info('displacements in meters x =' + repr(displacements))
		self.laserScannerCalibrationDisplacements = displacements
		
		sensitivity = N.dot(self.laserScannerCalibrationVoltages, \
			displacements.I)
		info('galvo sensitivity in volts per meter is u * x^-1 =' + \
			repr(sensitivity))
		
		self.laserScanner.coordinateToChannelMapping[0:2, 0:2] = sensitivity
		
		if plotResults:
			self.plotLaserScannerCalibrationResults()
	
	def acquireLaserScannerCalibrationFrames(self):
		
		self.laserScannerCalibrationFrames = []
		voltages = []
		
		for i in range(3):
			voltages.append(self.laserScanner.calibrationStep(i))
			sleep(0.5)
			
			frame = self.cameraManager.getFrame()
			frame = frame.astype(N.float64)
			self.laserScannerCalibrationFrames.append(\
				Theory.absGradient(frame))
		
		self.voltages = voltages
		
		self.laserScannerCalibrationVoltages = N.matrix(N.hstack(\
			(voltages[1] - voltages[0], voltages[2] - voltages[0])))
		
		# move to start position:
		self.laserScanner.calibrationStep(0)
		
		# fill the border of the first frame with zeros to 
		# avoid problems with wrap around:		
		frame1 = self.laserScannerCalibrationFrames[0]
		row = frame1.shape[0] / 3
		col = frame1.shape[1] / 3
		
		frame1[0 : row] = 0
		frame1[2 * row : ] = 0
		frame1[:, 0 : col] = 0
		frame1[:, 2 * col : ] = 0
	
	def plotLaserScannerCalibrationResults(self):
		P.figure(Settings.Display.FigureNumbers.laserScannerCalibration)
		P.clf()
		
		for i in range(3):
			P.subplot(2, 3, i + 1)
			P.imshow(self.laserScannerCalibrationFrames[i])
		
		for i in range(2):
			P.subplot(2, 3, i + 5)
			P.imshow(self.laserScannerCorrelations[i])
	
	def interactiveCalibrateLaserScanner(self, voltages = None):
		"""Interactive calibration method for coordinatesToChannelMapping 
		and coordinateOffset of laserScanner."""
		self.laserScanner.interactiveCalibrate(self.camera, \
			self.cameraManager.cameraWindow, \
			voltages = voltages)
	
	def generateLaserScanWave(self, regionWave, name, stepTime, \
		emptyShift = 0, emptyRatio = 0.0, parkingRatio = 0.0, \
		parkingStepTime = 5e-3,	dx = None, referencePosition = (0, 0), \
		referenceTime = 0.0, darkTimes = [0,0]):
		"""Make a new wave that can be used for a laser scan.
		
		This method transforms the start and end points of the given
		regionWave from the camera coordinate system to the
		laserScanner / positioner coordinate system. The datasets
		defined by self.scanSettings are generated and filled with
		zeros. The newly generated scan wave is added to
		self.laserScanWaves. 
		
		@param regionWave: A wave that defines the start and end of the
		scan in camera coordinates.
		@type regionWave: 3d-L{Wave.Wave}
		
		@param name: The name to use for the new wave in
		self.laserScanWaves
		@type name: String
		
		@param stepTime: The time to wait and sample data at each step
		of the scan, in seconds.
		@type stepTime: Float
		
		@param parkingRatio: Defines the ratio between data acquistion
		and parking in one scan step. If set to zero, a pure scan is
		performed.
		@type parkingRatio: Float, 0.0 ... 1.0
		
		@param dx: The discretization of the scan. If None is passed,
		the dx of the given regionWave is used.
		@type dx: [dx, dy, dz]
		
		@param referenceTime: Defines the time to stay at the reference
		point. The reference point is scanned once per line.
		@type referenceTime: Float
		
		@param referencePosition: The point in camera coordinates to use
		as a reference.
		@type referencePosition: (x, y)
		
		@param darkTimes: The times the laser should be switched to low
		power during jumping to a new position (seconds).
		[before, after] 
		@type darkTime: [Float, Float]"""
		
		assert parkingRatio >= 0.0
		assert parkingRatio <= 1.0
		
		assert emptyRatio >= 0.0
		assert emptyRatio <= 1.0
		
		assert parkingRatio + emptyRatio <= 1.0
		
		dataLabels = []
	
		for typ, channels in self.scanSettings.items():
			for channel in channels:
				dataLabels.append(typ + repr(channel))
	
		# The x and y coordinates are in the camera coordinate system.
		start = regionWave.x0.copy()
		stop = regionWave.x0 + \
		 ((N.array(regionWave.shape) - 1) * regionWave.dx)
	
		start[2] = self.positioner.position[2] - start[2]
		stop[2] = self.positioner.position[2] - stop[2]
	
		if dx == None:
			dx = N.abs(regionWave.dx)
	
		# The x and y coordinates of the laser scanner are the same as
		# those of the camera coordinate system. However, the z
		# coordinate is in the positioner coordinate system. So
		# the coordinate labels are x, y and positionerZ.
	
		scanWave = Wave.generateWaveStartStop(start, \
		 stop, dx, 'meander', dataLabels, ['x', 'y', 'positionerZ'])
		
		scanWave.fastLaserScanInformation = {
			'stepTime' : stepTime,
			'parkingRatio' : parkingRatio,
			'parkingStepTime' : parkingStepTime,
			'emptyShift' : emptyShift,
			'emptyRatio' : emptyRatio,
			'darkTimes' : N.array(darkTimes)}
		
		scanWave.referenceInformation = {
			'position' : N.array(referencePosition),
			'time' : referenceTime}
		
		self.laserScanWaves[name] = scanWave
		
		if self.controlWindow:
			self.controlWindow.updateLaserScanWaveList()
	
	def pfmLaserScan(self, nameOfScanWave):
		self.scanHoldoff = self.laserScanner.settings.responseTime
		
		self.scan(self.laserScanWaves[nameOfScanWave], \
			manager = self.scopeManager, \
			dataProcessing = self._acquireScanData, \
			scanStep = self._rectangularLaserScanStep, \
			postProcessing = lambda : None)
	
	def _rectangularLaserScanStep(self):
		try:
			nextPosition = self.scanWave.next()
			nextPiezoPosition = N.array((
				self.positioner.position[0], 
				self.positioner.position[1], 
				nextPosition[2]))
			nextLaserScannerPosition = nextPosition[0:2]
			
			# only communicate to positioner if necessary:
			self.positioner.moveIfNecessary(nextPiezoPosition)
			self.laserScanner.moveAbs(nextLaserScannerPosition)
		except StopIteration:
			self.startScan(False)
			self.postProcessing()
	
	def pfmLaserCameraScan(self, nameOfScanWave, streamRegion):
		wave = self.laserScanWaves[nameOfScanWave]
		wave.iterationMode = 'straight'
		postProcessing = self.cameraManager.stopStream
		filename = nameOfScanWave + 'CameraStream'
		self.cameraManager.startStream(streamRegion, filename)
		self.scan(wave, self.cameraManager, lambda : None, \
			self._rectangularLaserScanStep, postProcessing)
	
	def setupSurfaceScan(self, regionWave, name, speed, stepTime, \
	  separation, primaryDirection, emptyStep, emptyStepTime, \
	  emptyParkingRatio, movieExtent):
		"""Convinience method to automate generation of some waves.
		
		This method takes the given regionWave and generates the
		following waves from it that can be used for a surface scan.
		
		* a wave in self.laserScanWaves called name that has a spacing
		corresponding to speed and stepTime in the one dimension and
		separation in the other direction.
		
		* a wave in self.laserScanWaves called name + '_empty' that has
		a spacing of emptyStep a stepTime of emptyStepTime and a
		parking ratio of emptyParkingRatio
		
		* a camera region with pixel spacing and movieExtent bigger in
		x and y; this can be used for making a movie and is thus named
		name + '_movieRegion'
		
		@param regionWave: The region to be scanned
		@type regionWave: 3d-L{Wave.Wave}
		
		@param name: The base name for the waves to be generated.
		@type name: String
		
		@param speed: The scanning speed in meters per second.
		@type speed: Float
		
		@param stepTime: The time to wait at every step of the scan in
		second.
		@type stepTime: Float
		
		@param separation: The spacing of the scan in the secondary scan
		direction in meters.
		@type separation: Float
		
		@param primaryDirection: The fast scan direction. Can be 'x' or
		'y'.
		@type primaryDirection: String
		
		@param emptyStep: Step size of the empty scan in meters.
		@type emptyStep: Float
		
		@param emptyStepTime: The time to wait at every step of the
		empty scan in seconds.
		@type emptyStepTime: Float
		
		@param emptyParkingRatio: The parking ratio for the empty scan.
		See L{pfmFastLaserScan}.
		@type emptyParkingRatio: Float
		
		@param movieExtent: The generated camera region is about this
		amount bigger in x and y.
		@type movieExtent: Float"""
		
		dx = regionWave.dx.copy()
		dx[0] = speed * stepTime
		dx[1] = separation
		dx[2] = N.abs(dx[2])
		
		if primaryDirection == 'x':
			transposition = [0, 1, 2]
		else:
			dx[[0, 1]] = dx[[1, 0]]
			transposition = [1, 0, 2]
		
		stepsPerAcquisition = N.ceil(0.1 / stepTime)
		self.generateLaserScanWave(regionWave, name, stepTime, \
		 stepsPerAcquisition, dx = dx)
		
		dx[0] = dx[1] = emptyStep
		stepsPerAcquisition = N.ceil(0.1 / emptyStepTime)
		self.generateLaserScanWave(regionWave, name + '_empty', \
		 emptyStepTime, stepsPerAcquisition, \
		 parkingRatio = emptyParkingRatio, dx = dx)
		
		for n in [name, name + '_empty']:
			self.laserScanWaves[n] = Wave.waveTranspose( \
				self.laserScanWaves[n], transposition)
		
		start = regionWave.x0.copy()
		stop = regionWave.x0 + \
		 ((N.array(regionWave.shape) - 1) * regionWave.dx)
		
		for dim in [0, 1]:
			if start[dim] < stop[dim]:
				start[dim] -= movieExtent
				stop[dim] += movieExtent
			else:
				start[dim] += movieExtent
				stop[dim] -= movieExtent
		
		dx[[0, 1]] = self.camera.magnification * self.camera.binning
		movieRegion = Wave.generateWaveStartStop(\
			start, stop, dx, 'straight')
		self.cameraManager.addRegion(movieRegion, name + '_movieRegion')
	
	def pfmFastLaserScan(self, nameOfScanWave, parkingPosition = \
	  'current'):
		"""Scan a given region with the help of the laser scanner.
		
		This method will generate one output waveform for the laser
		scanner for every plane in the given region. The positioner will
		be used to do the axial displacement. The scopeManager is set to
		continuous acquisition and the laser scanner waveform output is
		triggered to the start of this continuous acquisition. This way
		it is made sure that the correct measurement values are related
		to the correct scan positions. This scanning method is faster
		than L{PFMwithLaserScanner.pfmLaserScan} because the input and
		output tasks are not stopped while one plane is acquired. 
		
		@param nameOfScanWave: The name of the region defined in
		self.laserScanWaves.
		@type nameOfScanWave: String
		
		@param parkingPosition: The position to park a bead at. This
		position is given in meters and the trap will move to this
		position once per scan step. This way a bead can be held at the
		parking position during an empty scan. If 'current' is passed,
		the current trap position is used as parking position.
		@type parkingPosition: List of Floats, (x, y)"""
		
		assert self.laserScanner.opened
		assert self.positioner.opened
		
		scanWave = self.laserScanWaves[nameOfScanWave]
		
		# set reference period to one scan line:
		scanWave.referenceInformation['period'] = scanWave.shape[0]
		
		info = scanWave.fastLaserScanInformation
		
		if parkingPosition == 'current':
			info['parkingPosition'] = self.laserScanner.position[[0, 1]]
		else:
			info['parkingPosition'] = parkingPosition
		
		info['laserPower'] = self.laserScanner.position[2]
		
		coordinateMapping = N.zeros(3, dtype = int)
		for dim in range(3):
			coordinateMapping[dim] = scanWave.coordinateLabels.index( \
				self.fastLaserScanCoordinateMapping[dim])
		
		coords = Wave.waveGetAllScanCoordinates(scanWave)
		self.fastLaserScanCoordinates = coords[coordinateMapping]
		
		self.fastLaserScanEmptyCoordinates = \
			getMultiplexedEmptyCoordinates(scanWave, \
			info['emptyShift'])[coordinateMapping]
		
		# The scanPlaneNumber is the number of the plane that is scanned
		# at the moment. -1 signalizes that the scan has not started
		# yet. It is used to generate the scanning output.
		self.scanPlaneNumber = -1
		
		# Set the trigger for the output waveform generation:
		device = self.scopeManager.device
		self.laserScanner.waveFormOutput.synchronizeWithInput(device)
		
		# The output sample rate is chosen so that the smallest chosen
		# time can be generated:
		times = [info['stepTime'], \
					info['stepTime'] * info['emptyRatio'], \
					info['stepTime'] * info['parkingRatio']]
		times.extend(info['darkTimes'])
		times = N.array(times)
		outputSampleRate = 1/min(times[times != 0])
		
		# The output generation is finite, because it will be started
		# seperately for every plane.
		self.laserScanner.setTiming(outputSampleRate, 100, True)
		
		# The input sample rate needs to be an inter multiple of the
		# output sample rate
		sampleRate = self.scopeManager.sampleRate
		outSampleRate = self.laserScanner.sampleRate
		ratio = sampleRate / outSampleRate
		assert N.allclose(ratio % 1, 0)
		
		# Switch off scope Manager so that the scan can be started in a
		# defined way.
		self.scopeManager.setState('off')
		self.scopeManager.resetErrors()
		self.scopeManager.setTiming(finite = False)
		
		# register switchOnTodoItems in todoOnce list; additionally,
		# _fastRectangularLaserScanStep() is called once. This will set
		# up the output waveform generation. The output waveform
		# generation will start, when the data input generates a trigger
		# event. This will happen, when the continuous input task auto-
		# starts on data-retrieval.
		self.scan(scanWave, \
			manager = self.scopeManager, \
			dataProcessing = lambda : None, \
			scanStep = self._fastRectangularLaserScanStep, \
			postProcessing = lambda : Utilities.store( \
				self.scanWave, nameOfScanWave, force = True))
		
		# The call to self.scan makes a call to
		# self._fastRectangularLaserScanStep. There,
		# self.outputSamplesPerPlane is set, so that we can use it here:
		inputSamplesPerPlane = ratio * self.outputSamplesPerPlane
		self.acquisitionsPerPlane = N.ceil( \
			inputSamplesPerPlane / self.scopeManager.numberOfSamples)
		timePerPlane = self.acquisitionsPerPlane * \
			self.scopeManager.numberOfSamples / sampleRate
		numberOfPlanes = scanWave.shape[2]
		time = numberOfPlanes * timePerPlane
		filename = nameOfScanWave + 'Stream'
		self.scopeManager.startStream(filename, time)
		
		info['samplesPerAcquisition'] = \
			self.scopeManager.numberOfSamples
		
		# start the scan:
		self.scopeManager.setState('on')

	def _loadFastLaserScanStream(self, name, stepTime):
		"""Loads and sorts the streamed data of a recent fastLaserScan.
		
		This method loads the data in the file name + 'Stream' in the
		MicPyVoltage format. Then the streamed data is sorted using
		L{M.sortStreamWave} to fit the dimensions of the scan. The
		Wave object in the laserScanWaves dictionary is overwritten.
		
		Although it is nice, to have the sorted data immediately after
		the scan, this method is not called automatically, because it
		needs a lot of memory and may cause the application to crash."""
		
		stream = waveFrom1dStream(name + 'Stream')
		sortedStream = Theory.sortStreamWave(stream, \
			self.laserScanWaves[name], self.stepsPerAcquisition, \
			stepTime)
		self.laserScanWaves[name] = sortedStream
		
	def stopFastLaserScan(self):
		"""
		@return: Success.
		@rtype: Bool"""
		
		# if the scan is already (or still) off, do nothing:
		if not self.scopeManager.todoItems['moveToNextScanPosition'][1]:
			return False
		
		# switch off 'processScanData' and 'moveToNextScanPosition':
		self.startScan(False)
		
		# stop streaming of data:
		self.scopeManager.stopStream()
		
		# stop continuous output of laser scanner data.
		# wait until the scanning items are really switched off, so that
		# stopping the waveForm output is not overwritten by a following
		# call to 'moveToNextScanPosition'
		self.scopeManager.waitTodoOnceEmpty()
		self.laserScanner.stopWaveForm()
		pos = self.laserScanner.position.copy()
		pos[2] = self.scanWave.fastLaserScanInformation['laserPower']
		self.laserScanner.moveAbs(pos)
		return True
		
	def _fastRectangularLaserScanStep(self):
		"""Move the trap with laserScanner and stage.
		
		This method is meant to be placed in the
		'moveToNextScanPosition'-entry of the todoItems-dictionary of a
		HardwareManager. It will setup waveform generation for the
		laser scanner for one plane. If the plane is finished, it will
		move the stage and start the next plane-scan."""
		
		if self.laserScanner.waveFormOutputActive:
			acquisitions = self.scopeManager.getAcquisitionNumber() - \
				self.planeStartAcquisitionNumber + 1
			debug('pfm._fastRectangularLaserScanStep\n' + \
				'acquisitions: ' + str(acquisitions))
			if acquisitions < self.acquisitionsPerPlane:
				return

		self.scanPlaneNumber += 1
		
		# check if scan finished:
		if self.scanPlaneNumber >= self.scanWave.shape[2]:
			
			# call laserScanner.moveAbs to stop the waveform output:
			if self.scanWave.fastLaserScanInformation \
				['parkingRatio'] == 0:
				
				lastPosition = self.fastLaserScanCoordinates[[0, 1], -1]
			else:
				lastPosition = self.scanWave.fastLaserScanInformation \
					['parkingPosition']
			
			self.laserScanner.moveAbs(lastPosition)
			self.laserScanner.waveFormOutput.unsetTrigger()
			
			Wave.waveReset(self.scanWave)
			self.scanWave.fastLaserScanInformation \
				['scopeManagerErrors'] = self.scopeManager.errors
			
			# stop scanning and do postprocessing:
			self.startScan(False)
			self.scopeManager.todoOnce.append(self.postProcessing)
			
			if self.controlWindow:
				self.controlWindow.fastLaserScanButton.SetValue(False)			
			return
		
		# We need to stop data acquisition, in order to be able to
		# start it again, so that the next output waveform generation
		# can be triggered. start() is not explicitely called, but the
		# input task is auto-started by the getData() call.
		self.scopeManager.scopeInput.stop()
		
		stepsPerPlane = N.array(self.scanWave.shape)[[0, 1]].prod()
		nextPiezoPosition = N.array((
			self.positioner.position[0], 
			self.positioner.position[1], 
			self.fastLaserScanCoordinates[2, \
			stepsPerPlane * self.scanPlaneNumber]))
		
		self.positioner.moveAbs(nextPiezoPosition)
		
		start = stepsPerPlane * self.scanPlaneNumber
		stop = stepsPerPlane * (self.scanPlaneNumber + 1)
		planeCoordinates = self.fastLaserScanCoordinates[[0, 1], \
			start : stop]
		planeEmptyCoordinates = self.fastLaserScanEmptyCoordinates[ \
			[0,1], start : stop]
		
		info = self.scanWave.fastLaserScanInformation
		outSampleRate = self.laserScanner.sampleRate
		outputSamplesPerStep = \
			info['stepTime'] * float(outSampleRate)
		parkingSamples = \
			N.round(outputSamplesPerStep * info['parkingRatio'])
		emptySamples = \
			N.round(outputSamplesPerStep * info['emptyRatio'])
		scanSamples = \
			outputSamplesPerStep - parkingSamples - emptySamples
		
		ref = self.scanWave.referenceInformation
		referenceSamples = ref['time'] * outSampleRate
		
		# In the following, very big arrays are created. This may
		# cause a MemoryError. Catching this error makes sure that
		# the big arrays do not stay in memory. This helps to avoid
		# more MemoryErrors lateron.
		try:
			coords = scanCoordinatesToWaveForm(planeCoordinates, \
				scanSamples, planeEmptyCoordinates, emptySamples, \
				info['parkingPosition'], parkingSamples, \
				ref['position'], referenceSamples, ref['period'])
			
			if info['darkTimes'].sum() > 0.0:
				onPower = info['laserPower']
				offPower = self.laserScanner.coordinateRanges[0, 2]
				offSamples = (N.round(info['darkTimes'] * \
											outSampleRate)).astype(int)
					
				p = offSamples[0]
				info['preludeSamples'] = \
					p * self.scopeManager.sampleRate / outSampleRate
				prelude = planeCoordinates[[0,1], 0:1].repeat(p, 1)
				coords = N.hstack((prelude, coords))
				
				power = generatePowerOffAtJumps(coords, onPower, \
					offPower, offSamples)
				coords = N.vstack((coords, power))
			
			# coords needs to be contiguous because the laser scanner
			# output device needs a contiguous array.
			coords = N.asarray(coords, order = 'C')
			self.coords = coords
			self.laserScanner.setWaveForm(coords, inplace = True)
		
		except MemoryError:
			warning('PFMwithLaserScanner: ' + \
				'Memory error, scan region too big')
		
		self.outputSamplesPerPlane = coords.shape[1]
		self.planeStartAcquisitionNumber = \
			self.scopeManager.getAcquisitionNumber() + 1



#	def _acquireFastScanData(self):
#		"""Store fast scan data in self.scanWave.
#		
#		This method is meant to be stored in the 'processScanData'-
#		entry of a todoItems-dictionary of a HardwareManager. It can 
#		processed acquired data that contains more than one scan step,
#		so it has to be used for a
#		L{PFMwithLaserScanner.pfmFastLaserScan}."""
#		
#		acquisitions = self.scopeManager.getAcquisitionNumber() - \
#			self.planeStartAcquisitionNumber + 1
#		acquiredSteps = acquisitions * self.stepsPerAcquisition
###		log('acquiredSteps: ' + repr(acquiredSteps))
#		
#		if (acquiredSteps >= self.stepsPerPlane):
#			# Signalize _fastRectangularLaserScanStep to move to the next
#			# plane:
#			self.newPlane = True
#			
#			# If we reached the last acquisition of the plane, we need to be
#			# careful. There may be more data than remaining steps.
#			stepsToProcess = self.stepsPerAcquisition - \
#				(acquiredSteps - self.stepsPerPlane)		
#		else:
#			stepsToProcess = self.stepsPerAcquisition
#		
#		try:
#			for step in range(stepsToProcess):
#				# The next() call can raise a StopIteration, that will
#				# be handled.
#				self.scanWave.next()
###				log('pos: ' + repr(self.scanWave.nextPosition))
#				
#				self.setScanData(self.scopeManager.data[:, \
#					(step * self.inputSamplesPerStep) : \
#					(step + 1) * self.inputSamplesPerStep - \
#					self.inputParkingSamples])
#		
#		except StopIteration:
#			# The stop of the scan is handled by
#			# _fastRectangularLaserScanStep(), so we do not need to do
#			# anything here.
#			pass
	
	def scan3DPoints(self, points, stepTime, parkingRatio, darkTimes, \
						postProcessing = lambda : None):
		"""Scan the given points on a 3D-trajectory.
		
		This method moves the laserScanner to the given points and holds
		it there for stepTime. The third coordinate is used to control
		the piezo. Every time the piezo is moved, the lateral movement
		is stopped so that the piezo has enough time to settle to the
		new position.
		
		self.scopeManager.streamToWave is used to store the data
		acquired during scanning. The parameters and results are stored
		to self.scan3DSetup.
		
		@param points: The points to scan, (x, y, z)
		@type points: 1D-Wave with three datasets
		
		@param stepTime: The time to spend for each scan point in
		seconds.
		@type stepTime: Float
		
		@param parkingRatio: The part of stepTime that shall be spend
		for parking. The parking position is the position of
		self.laserScanner at the beginning of the scan.
		@type parkingRatio: Float (0..1)
		
		@param darkTimes: The time the laser shall be switched to low
		power before and after each movement; in seconds.
		@type darkTimes: [before, after]
		
		@param postProcessing: A function that will be called after the
		scan is completed. Will be called as a part of the todoOften
		entry 'movePositioner' of the self.scopeManager.
		@type postProcessing: A function without arguments."""
	
		#insert additional scan points at axial jumps:
		acquisitionTime = self.scopeManager.numberOfSamples / \
														self.scopeManager.sampleRate
		axialStepTime = self.positioner.settings.responseTime
		# security of a factor of two:
		tExtent = (2 * acquisitionTime) + axialStepTime
		waitSamples = int(N.ceil(tExtent / stepTime))
		z = Wave.waveGetData(points, 2)[0]
		repeats = N.where((z - N.roll(z,1)) == 0, 1, waitSamples)
		newData = N.repeat(points.data, repeats, axis = 1)
	
		#generate scanner output positions:
		scanCoordinates = newData[[0,1]]
		stepSamples = stepTime * self.laserScanner.sampleRate
		emptyCoordinates = N.zeros_like(scanCoordinates)
		emptySamples = 0
		parkingPosition = self.laserScanner.position[[0,1]]
		parkingSamples = stepSamples * parkingRatio
		scanSamples = stepSamples - parkingSamples
		positionData = scanCoordinatesToWaveForm(scanCoordinates, \
			scanSamples, emptyCoordinates, emptySamples, \
			parkingPosition, parkingSamples)
	
		# find true timing:
		stepSamples = N.floor(scanSamples) + N.floor(parkingSamples)
		stepTime = stepSamples / self.laserScanner.sampleRate
		scanWave = Wave.Wave( \
			newData, ['x', 'y', 'z'], [0], [stepTime], ['t'])
	
		#setup data logging:
		# this is done *before* data output so that
		# start trigger for laserScanner cannot be from
		# non-logged data acquisitions
		self.scopeManager.setTiming(finite = False)
		name = 'scan3DPointsData'
		time = scanCoordinates.shape[1] * stepTime
		self.scopeManager.streamToWave(name, time)
	
		#generate power modulation:
		onPower = self.laserScanner.position[2]
		offPower = self.laserScanner.coordinateRanges[0,2]
		offSamples = [int(N.ceil(t * self.laserScanner.sampleRate)) \
																	for t in darkTimes]
		power = generatePowerOffAtJumps( \
							positionData, onPower, offPower, offSamples)
		scannerData = N.vstack((positionData, power))
	
		#output trajectory:
		device = self.scopeManager.device
		self.laserScanner.waveFormOutput.synchronizeWithInput(device)
		self.laserScanner.setTiming(self.laserScanner.sampleRate, 100, \
											finite = True)
		self.laserScanner.setWaveForm(scannerData, inplace=True)
	
		#setup axial movement:
		def updateAxialPosition():
			t0 = self.scan3DPointsSetup['startTime']
			t = M.getApp().getTime() - t0
			points = self.scan3DPointsSetup['scanWave']
			
			if not self.scopeManager.todoItems['streamToWave'][1]:
				self.scopeManager.switchOnTodoItems( \
														['movePositioner'], False)
				if self.scan3DPointsSetup['parkingRatio'] > 0:
					endPos = self.scan3DPointsSetup['parkingPosition']
				else:
					endPos = points.data[:2, -1]
				self.laserScanner.moveAbs(endPos)
				self.laserScanner.waveFormOutput.unsetTrigger()
				data = \
					self.scopeManager.measurementWaves['scan3DPointsData']
				self.scan3DPointsSetup['data'] = data
				self.scan3DPointsSetup['postProcessing']()
				return
			
			if t < (points.shape[0] - 1) * points.dx[0]:
				currentPosition = \
					Wave.waveSlice(points, 0, t, t + 0.9 * points.dx[0])
				newPosition = self.positioner.position.copy()
				newPosition[2] = currentPosition.data[2,0]
				self.positioner.moveIfNecessary(newPosition)
		
		# we cannot use on=True here, instead we need to call
		# switchOnTodoItems, so that switching on is placed on todoOnce!
		self.scopeManager.setTodoItemFunction( \
										'movePositioner', updateAxialPosition)
		self.scopeManager.switchOnTodoItems(['movePositioner'])
	
		#store persistant data:
		self.scan3DPointsSetup = {
			'scanWave' : scanWave,
			'darkTimes' : darkTimes,
			'parkingRatio' : parkingRatio,
			'parkingPosition' : parkingPosition,
			'postProcessing' : postProcessing}
		def _setTime():
			self.scan3DPointsSetup['startTime'] = M.getApp().getTime()
		self.scopeManager.todoOnce.append(_setTime)
	
	def combined3DScan(self, points, stepTime, parkingStepTime, \
		parkingRatio, parkingDistance, darkTimes, \
		postProcessing = lambda : None):
		"""Scan the given points with and without bead.
		
		This method calls self.scan3DPoints two times with the same
		points to scan. The two results are stored in the self.scanData
		dictionary using the keys 'bead' and 'empty.
		
		Before the first scan the laserScanner is moved slowly to the
		starting position. Between the scans, the laserScanner is moved
		slowly to a parking position. For the second (empty) scan, the
		parkingRatio is used. darkTimes are used for both scans.
		
		@param points: The x, y, z coordinates to scan.
		@type points: 1D-Wave
		
		@param stepTime: The time to spend at each scan point during
		bead scan in seconds.
		@type stepTime: Float
		
		@param parkingStepTime: The time to spend at each scan point
		during empty scan in seconds. This time is the total time that
		includes the parking time and the scanning time.
		@type parkingStepTime: Float
		
		@param parkingRatio: The parkingRatio to use during empty scan.
		@type parkingRatio: Float (0..1)
		
		@param parkingDistance: The distance between the last point of
		the bead scan and the parking position in meters.
		@type parkingDistance: Float
		
		@param darkTimes: The times in seconds to make the laser dark
		before and after every movement.
		@type darkTimes: [before, after]
		
		@param postProcessing: The function to be executed after both
		scans. Is processed in self.scopeManager's 'movePositioner'
		item.
		@type postProcessing: Function without arguments"""
		
		assert self.laserScanner.opened
		
		functionList = FunctionList()
		
		start = points.data[:2, 0]
		self.scopeManager.todoOnce.extend([ \
			# stop data retrievel so that buffer does not overflow during
			# slow movement
			lambda : self.scopeManager.scopeInput.stop(), 
			lambda : self.laserScanner.moveAbsSlow(start),
			lambda : self.scan3DPoints(points, stepTime, 0.0, \
				darkTimes, postProcessing = functionList.next)])
		
		# mean position of scan points is used to find parkingOffset
		meanPos = Wave.waveApplyReduction(points, N.mean, 0).data[:2]
		
		def storeAndEmptyScan():
			# store bead scan data
			self.scanData = {'bead' : self.scan3DPointsSetup}
			# park bead
			parkingOffset = self.laserScanner.position[:2] - meanPos
			parkingOffset /= N.sqrt((parkingOffset ** 2).sum())
			parkingOffset *= parkingDistance
			parkingPosition = \
				self.laserScanner.position[:2] + parkingOffset
			# stop data retrievel so that buffer does not overflow during slow movement
			self.scopeManager.scopeInput.stop()
			self.laserScanner.moveAbsSlow(parkingPosition)
			# empty scan
			# via todoOnce because we are in 'movePositioner' right now
			# and next 'acquireNewData' would start scan output too early.
			self.scopeManager.todoOnce.append(lambda : \
				self.scan3DPoints(points, parkingStepTime, parkingRatio, \
				darkTimes, postProcessing = functionList.next))
		functionList.append(storeAndEmptyScan, 'empty scan')
		
		def storeAndPostProcessing():
			self.scanData['empty'] = self.scan3DPointsSetup
			postProcessing()
		functionList.append(storeAndPostProcessing, 'finalizing')

	def findAverageHeightFromScanData(self, zChannel):
		"""Process data from scan3DPoints to find height profile
		
		This method uses extractRelevantPartFrom3DScanData to process
		self.scanData['bead'] and self.scanData['empty'] for the given
		zChannel. The results are then averaged for each scan point and
		the difference between bead scan and empty scan is found. Using
		self.sensitivity, the approximate height profile is found. The
		z-output of the scan is subtracted. The result is stored in
		self.scanData['height'].
		
		This method can be used to display the results of a profile scan
		during the measurement and to do line-by-line z-feedback.
		
		@param zChannel: The channel to use to find the height profile.
		@type zChannel: Integer"""
		chName = 'ch_' + str(zChannel)
		holdoff = self.laserScanner.settings.responseTime
	
		b = extractRelevantPartFrom3DScanData(self.scanData['bead'], \
														[chName], holdoff)
		b = Wave.waveApplyReduction(b, N.mean, 1)
	
		e = extractRelevantPartFrom3DScanData(self.scanData['empty'], \
														[chName], holdoff)
		e = Wave.waveApplyReduction(e, N.mean, 1)
	
		disp = b.data[3] - e.data[3]
		chNumber = self.scopeManager.getChannelNumber(zChannel)
		disp /= self.sensitivity[chNumber]
		height = disp - Wave.waveGetData(b, 'z_output')[0]
	
		data = N.vstack((b.data[[0,1]], height))
		dataLabels = ['x_output', 'y_output', 'height']
		self.scanData['height'] = Wave.Wave(data, \
			dataLabels, b.x0, b.dx, b.coordinateLabels, copy = False)

	def outputWave(self, wave, periodsToDisplay = 1):
		"""Setup a moving trap and autoset scopeManager timing.
		
		This method will pass the given positions to the associated
		LaserScanner and set it to continuous output. The scopeManager
		will be given a new timing, that	will display the given number
		of periods of the signal.
		
		The current settings of the scopeManager and the position of the
		LaserScanner are stored and will be restored on
		stopWaveFormOutput().
		
		@param positions: The positions for the moving trap. See
		L{Positioners.LaserScanner}. Warning: this array will be
		modified.
		@type positions: numpy-Array of positions (2 x n)
		
		@param periodsToDisplay: The number of periods of the signal to
		display on the screen.
		@type periodsToDisplay: Integer"""
		
		self.laserScanner.outputWave(wave)
		
		if not self.waveFormOutputActive:
			# store settings for restoring on stopWaveFormOutput:
			self.settingsBeforeWaveFormOutput = {
				'sampleRate' : self.scopeManager.sampleRate, 
				'numberOfSamples' : self.scopeManager.numberOfSamples, 
				'finite' : self.scopeManager.finite, 
				'timeToDisplay' : self.scopeManager.timeToDisplay, 
				'downsampling' : self.scopeManager.downsampling, 
				'averaging' : self.scopeManager.displayAveraging,
				'position' : self.laserScanner.position.copy()}
			
			self.waveFormOutputActive = True
				
		numberOfOutputSamples = wave.shape[0]
		periodTime = float(numberOfOutputSamples) * wave.dx[0]
		self.scopeManager.setDisplayParameters(timeToDisplay = \
			periodTime * periodsToDisplay)
		self.scopeManager.setTiming(finite = False, \
			autoAdjustDownsampling = True)
		
	def stopWaveForm(self):
		"""Stop wave form output and restore old settings.
		
		This method will stop the continuous output of the LaserScanner
		and set the scopeManager to the settings that were active before
		waveFormOutput() was called. The LaserScanner is moved to the
		position of that time."""
		if self.waveFormOutputActive:
			before = self.settingsBeforeWaveFormOutput
			self.scopeManager.setTiming(before['sampleRate'], \
				before['numberOfSamples'], before['finite'], \
				autoAdjustDownsampling = False)
			self.scopeManager.setDisplayParameters(\
				before['timeToDisplay'], before['downsampling'], \
				before['averaging'])
			self.laserScanner.moveAbs(before['position'])
			
			self.waveFormOutputActive = False
	
	def calibrateQPD(self, step, frequency, orientation):
		"""Calibrate position of QPD.
		
		This method will generate a rectangular movement of the laser
		scanner in one dimension and adjust the scopeManager so that
		two periods of the movement can be seen with a strong
		averaging applied.
		
		This mode of the PFM can be used to calibrate the position of
		the QPD. The z-signal should be equal at both step directions.
		
		@param step:	The step size in meters to use for the
		rectangular movement of the laser scanner. This is a
		peak-to-peak value.
		@type step:	Float
		
		@param frequency:	The frequency of the generated rectangular
		waveform in Hz.
		@type frequency:	Float
		
		@param orientation:	'x' or 'y' to define the direction of the
		laser scanner movement
		@type orientation:	String"""
		
		numberOfSamples = 10
		sampleRate = numberOfSamples * frequency
		
		indices = N.arange(0, numberOfSamples)
		
		rectangle = N.where(indices < numberOfSamples / 2, \
			-step / 2, step/ 2)
		zeros = N.zeros(numberOfSamples)
		
		if orientation == 'x':
			data = N.vstack((rectangle, zeros))
		elif orientation == 'y':
			data = N.vstack((zeros, rectangle))
		
		wave = Wave.Wave(data, ['x', 'y'], [0], [1 / sampleRate], ['t'])
		
		self.outputWave(wave)
		
		self.scopeManager.setDisplayParameters(averaging = 0.9)
	
	def oszillationCalibration(self, maximumDf, \
		rawOszillationFrequency, xAmplitude, yAmplitude, \
		phase = N.pi / 2, measurementTime = 0.0, name = ''):
		
		rate = self.scopeManager.sampleRate
		
		wave = Theory.generateOszillationCalibrationWave(rate, \
			maximumDf, rawOszillationFrequency, xAmplitude, yAmplitude, \
			phase)
		self.outputWave(wave)
		
		if self.controlWindow:
			w = self.controlWindow
			df = rate / (2 ** N.ceil(N.log2(rate / maximumDf)))
			w.oszillationCalibrationDfLabel.SetLabel(str(df))
			f = rate / wave.shape[0]
			w.oszillationCalibrationFrequencyLabel.SetLabel(str(f))
		
		if measurementTime > 0:
			assert not name == ''
			self.scopeManager.waitTodoOnceEmpty()
			self.scopeManager.startStream(name, measurementTime)
			Utilities.store(wave, name + 'OutputWave')
		
	def moveTrapAccordingToClick(self):
		self.cameraManager.cameraWindow.appendToTodoOnLeftDown( \
			lambda clickPos : self.laserScanner.moveAbs( \
			self.camera.wxIndicesToCoordinates(clickPos)))
	
	def moveTrapAccordingToDrag(self, on = True, updateGUI = True):
		"""
		
		@param on:	Decides if the moveTrapAccordingToDrag mode is
		switched on or off.
		@type on:	Bool
		
		@param parking:	Decides if the trap is moved to a parking
		position when the mouse button is released.
		@type parking:	Bool"""
		
		if on:
			self.cameraManager.cameraWindow.appendToTodoOnDrag( \
				lambda clickPos : self.laserScanner.moveAbs( \
				self.cameraManager.camera.wxIndicesToCoordinates( \
				clickPos)))
		else:
			self.cameraManager.cameraWindow.clearTodoOnDrag()
		self._moveTrapAccordingToDrag = on
		
		if self.controlWindow and updateGUI:
			self.controlWindow.updateDragging(on)

	def lineByLineStep(self, scanWaveName, parkingDistance, \
							postProcessing = lambda : None):
		scanWave = self.laserScanWaves[scanWaveName]
		line1 = Wave.waveIterateLineCoordinates(scanWave)
		line2 = Wave.waveIterateLineCoordinates(scanWave)
		
		data = N.hstack((line1.data, line2.data))
		twoLines = Wave.Wave(data, line1.dataLabels, \
			line1.x0, line1.dx, line1.coordinateLabels, copy = False)
			
		def post():
			filename = scanWaveName
			for i in scanWave.indices[1:]:
				filename += "_%03i" % i
			# remove postprocessing because functions are difficult to pickle:
			for setup in self.scanData.values():
				setup.pop('postProcessing')
			Utilities.store(self.scanData, filename, force = True)
			postProcessing()
	
		info = scanWave.fastLaserScanInformation
		self.combined3DScan(twoLines, info['stepTime'], \
			info['parkingStepTime'], info['parkingRatio'], \
			parkingDistance, info['darkTimes'], post)
	
	def _lineByLineScan(self, scanWaveName, parkingDistance, \
							postProcessing):
		if self.lineByLineScanning in ['off', 'stopping']:
			self.lineByLineScanning = 'off'
		if self.controlWindow:
			self.controlWindow.updateLaserScan3DButton()
		if self.lineByLineScanning == 'off':
			return
		try:
			self.lineByLineStep(scanWaveName, parkingDistance, \
				lambda : self._lineByLineScan( \
					scanWaveName, parkingDistance, postProcessing))
		except StopIteration:
			postProcessing()
			self.lineByLineScanning = 'off'
			if self.controlWindow:
				self.controlWindow.updateLaserScan3DButton()
	def lineByLineScan(self, scanWaveName, parkingDistance, \
							postProcessing):
		assert self.lineByLineScanning == 'off'
		self.lineByLineScanning = 'on'
		self._lineByLineScan(scanWaveName, parkingDistance, \
								postProcessing)
	def stopLineByLineScan(self):
		self.lineByLineScanning = 'stopping'
		if self.controlWindow:
			self.controlWindow.updateLaserScan3DButton()
		
	def setLaserPower(self, power, adjustDAQRanges = False, \
					maxDisplacement = [250e-9, 250e-9, 250e-9, 250e-9] ):
		"""1) set the laser power in mW using laser.setPower method
		2) multiplies the sensitivity by the ratio of the new to the 
		old laser power assuming a linear power behaviour of the sensitivity  
		3) if adjustDAQRanges = True the Ranges of the input Channels are 
		adjusted using pfm.autoSetRanges function.
		"""
		oldPower = self.laser.power
		self.laser.setPower(power)
		if oldPower>0:
			self.sensitivity*= power/oldPower
			for channel in self.scopeManager.channels:
				#ajusting the offset voltage
				if self.scopeManager.offsetChannels[channel] > -1:
					oldOffset = self.scopeManager.offsetVoltage[channel]
					self.scopeManager.setOffsetVoltage(\
							[channel], [oldOffset* power/oldPower])
					
		if adjustDAQRanges:
			self.autoSetRanges(maxDisplacement = maxDisplacement)	
		
