#***** Positioners.py *****

import numpy as N
import time
import threading
import Holograms
import Geometry as Geo
import MicroscopyPython as M

class MultiPositioner:
	"""Superclass for a positioner which can address more than one 
	position.
	
	Positions are of pattern [[x1, x2, ...], [y1, y2, ...], [z1, z2, ...]].
	If a derived MultiPositioner has less than three dimensions, 
	its methods should ignore them and carry zeros in any affected
	entries. [[NaN], [NaN], [NaN]] might be used if no position
	shall be addressed."""
	def __init__(self):
		"""Constructor.
		
		"""
		self.controlWindow = None
		self.opened = False
		self.coordinateRanges = N.array( \
			 [[-1, 1], [-1, 1], [-1, 1]])*300e-6
		
		#self.reset()
		
	def reset(self):
		self.moveAbs(N.array([[N.nan], [N.nan], [N.nan]]))
	
	def __del__(self):
		"""Destructor.
		
		Calls self.close()."""
		self.close()
		
	def open(self):
		"""Open the device.
		
		Updates slider ranges of control window and sets self.opened to
		True"""
		self.opened = True
	
	def close(self):
		self.opened = False
	
	def getPositions(self):
		return self.positions
	
	def moveAbs(self, positions):
		"""Moves to absolute positions.
		
		@param position: Positions are of shape 
		[[x1, x2, ...], [y1, y2, ...], [z1, z2, ...]].
		@type position: 2D NumPy array"""
		self.positions = self._checkPositions(positions)
		pass # each MultiPositioner must do something different here
		
	def _checkPositions(self, positions):
		assert positions.shape[0] == 3
		if positions.ndim == 2: #only one position array
			posArray = positions[:,:,N.newaxis]
		else: # must be a trajectory trajectory
			assert positions.ndim == 3
			posArray = positions
		
		ranges = self.coordinateRanges
		lowMask = posArray > ranges[:, 0:1, N.newaxis]
		highMask = posArray < ranges[:, 1:2, N.newaxis]
		possibleEntries = lowMask.any(axis=0) & highMask.any(axis=0)
		possibleEntries = N.repeat(possibleEntries[N.newaxis], 3, axis=0)
		posArray = N.where(possibleEntries, posArray, N.NaN)
#		if possibleEntries.all() == False:
#			log('All positions out of range!')
#		elif possibleEntries.any() == False:
#			log('One or more positions out of range!')
			
#		posArray = posArray[:, possibleEntries]
#		if N.isnan(posArray).any(axis=0).all():
#			posArray = N.array([[[N.NaN], [N.NaN], [N.NaN]]])
		
		if positions.ndim == 2:
			return posArray[:,:,0]
		else:
			return posArray
		
	def _checkTrajectory(self, trajectory):
		t = trajectory.copy()
		t.coordinates = self._checkPositions(trajectory.coordinates)
		return t
	
	def moveTrajectory(self, trajectory, waitFor=0., count=1, \
		backAndForth=False):
		"""Moves the MultiPostioner along a trajectory.
		
		@param trajectory: list of position arrays
		@param waitFor: Seconds to wait after a position is reached.
		@type waitFor: float
		TODO: waitFor could also be a list of length trajectory with an entry 
		for every position array.
		@param count: How many times the trajectory is walked along.
		@param backAndForth: If True the trajectory is walked back"""
		posList = self._checkPositions(trajectory)
		if backAndForth:
			posList.extend(trajectory[-1::-1])
		for _ in xrange(count):
			for pos in posList:
				self.moveAbs(pos)
				time.sleep(waitFor)
		
def _execCallbackFunc(callbackFunc):
	if callbackFunc != None:
		try:
			callbackFunc()
		except RuntimeError:
			print(RuntimeError)
				
class PreparationThread(threading.Thread):
	def __init__(self, positioner, startIndex):
		self.positioner = positioner
		self.startIndex = startIndex
		self.toBeStopped = False
		threading.Thread.__init__(self)
	
	def run(self):
		indices = range(self.positioner.trajectory.length())
		#TODO: consider backAndForth
		orderedIndices = indices[self.startIndex:] + indices[:self.startIndex]
		for i in orderedIndices:
			if self.toBeStopped:
				break
			with self.positioner.holoListLockList[i]:
				h = self.positioner._hologram()
				self.positioner._calculateHologram(h, \
					self.positioner.trajectory.positionAtIndex(i))
				self.positioner.holoList[i] = h
				self.positioner.holoListReadyEventList[i].set()
			time.sleep(0.1)
	
	def stop(self):
		self.toBeStopped = True

class DisplayThread(threading.Thread):
	def __init__(self, positioner, trajectory, startIndex = 0, \
		callbackFunc = None):
		threading.Thread.__init__(self)
		self.positioner = positioner
		self.trajectory = trajectory
		self.startIndex = startIndex
		assert self.startIndex <= trajectory.length()
		self.callbackFunc = callbackFunc # executed in each cycle
		self.toBeStopped = False # checked continuously
		self.index = -1 # not started yet
	
	def run(self):
		iterations = 0
		start = self.startIndex
		count = self.trajectory.count
		indices = range(self.trajectory.length())
		if self.trajectory.backAndForth:
			indices.extend(indices[-1::-1])
		while ((iterations < count) or (count < 0)):
			if self.toBeStopped:
				break
			for i in indices[start:]:
				t0 = time.time()
				self.index = i
				if self.toBeStopped:
					break
				self.positioner.holoListReadyEventList[i].wait()
				self.positioner.updateHologramWin(i)
				_execCallbackFunc(self.callbackFunc)
				t = self.trajectory.waitFor - (time.time() - t0)
				if t > 0:
					time.sleep(t)
			iterations += 1
			start = 0
	
	def stop(self, callbackFunc = None):
		self.toBeStopped = True
		_execCallbackFunc(callbackFunc)

class SpatialLightModulator(MultiPositioner):
	"""MultiPositioner that interacts with a HologramController to 
	control several optical traps."""
	def __init__(self, settings):
		self.setting = settings
		self.holoSize = settings.size
		self.axisPosition = settings.axisPosition
		self.axisAngle = settings.axisAngle
		self.waveLength = settings.waveLength
		self.pixelSize = settings.pixelSize
		self.focusingLength = settings.focusingLength
		self.magnification = settings.magnification
		self.hologramName = settings.hologramName
		self.bfpRadius = settings.bfpRadius
		self.firstOrderGratingPeriod = settings.firstOrderGratingPeriod
		self.firstOrderGratingAngle = settings.firstOrderGratingAngle
		self.apertureGratingPeriod = settings.apertureGratingPeriod
		self.apertureGratingAngle = settings.apertureGratingAngle
		self.clearPosition = settings.clearPosition
		self.calculationMethod = settings.calculationMethod
		
		self.holoList = []
		self.preparationThread = None
		self.displayThread = None
		
		self.setAperture()
		self.setFirstOrderHologram()
		
		from Displays.WxGlFrame import SimpleWxGlFrame, MinimalWxGlFrame
		import wx
		a, b = settings.size
		self.win = MinimalWxGlFrame(M.getShell(), \
			frameSize = settings.size, 
			pos = settings.displayPosition, title='HoloEye 1080P', \
			style = wx.BORDER_NONE|wx.STAY_ON_TOP)
		self.win.SetClientSize((b, a))
		self.checkWindow = SimpleWxGlFrame(M.getShell(), \
			(a, b), title = 'Actual Hologram')
		self.checkWindow.SetPosition(settings.checkWindowPosition)
		self.checkWindow.SetClientSize((b/3, a/3))
		
		MultiPositioner.__init__(self)
		
		self.reset()
	
	def close(self):
		self.stopTrajectory()
		MultiPositioner.close(self)
	
	def _hologram(self):
		"""Returns a hologram with predefined properties."""
		return Holograms.Hologram(self.holoSize, \
			self.axisPosition, self.axisAngle)
	
	def _calculateHologram(self, hologram, positionArray):
		"""Translates a positions array into a holograms."""
		if not N.isnan(positionArray).any(axis=0).all():
			hologram.generateSpotsInFourierPlane( \
				positionArray, self.focusingLength, self.waveLength, \
				self.pixelSize, self.magnification, self.calculationMethod)
			hologram.add(self.firstOrderHologram)
		hologram.maskedClip(self.apertureHologram, self.apertureMask)
		hologram.convertToGreyValues()
	
	def prepareHolograms(self, startIndex = 0):
		"""Prepares holograms for distinct positions in self.trajectory in a 
		new thread and saves them in self.holoList. Once a hologram for a 
		position is calculated, the corresponding event in 
		self.holoListReadyEventList is set.
		
		@param startIndex: Index of hologram which shall be prepared first."""
		if self.preparationThread and (self.preparationThread.isAlive()):
			self.preparationThread.stop()
			self.preparationThread.join()
		self.holoList = [None for _ in xrange(self.trajectory.length())]
		self.holoListReadyEventList = [threading.Event() for _ in self.holoList]
		self.holoListLockList = [threading.Lock() for _ in self.holoList]
		self.preparationThread = PreparationThread(self, startIndex)
		self.preparationThread.start()
	
	def displayHolograms(self, startIndex = 0, callbackFunc = None):
		"""Starts a thread which displays prepared holograms."""
		self.displayThread = DisplayThread(self, self.trajectory, \
			startIndex, callbackFunc)
		self.displayThread.start()
	
	def updateHologramWin(self, index = 0):
		array = self.holoList[index].dataArray
		with self.holoListLockList[index]:
			statusText = ['{0}/{1}'.format(index, len(self.holoList)), \
				'Hologram preparation: {0:.0f}%'.format( \
				self.getPreparationProgress()*100), \
				'Trajectory duration: {0:.1f}s'.format( \
				self.trajectory.waitFor * self.trajectory.length())]
			self.win.postDisplayEvent(array, redirect = [self.checkWindow], \
				statusText = statusText)
	
	def getActualHologram(self):
		"""Returns the hologram which is shown on the hologram window at this
		time."""
		return self.holoList[self.displayThread.index]
	
	def moveAbs(self, positions, callbackFunc = None):
		"""Moves to absolute positions.
		
		@param position: Positions are of shape 
		[[x1, x2, ...], [y1, y2, ...], [z1, z2, ...]].
		@type position: 2D NumPy array
		@param callbackFunc: Function to be executed after position is reached."""
		self.stopTrajectory()
		MultiPositioner.moveAbs(self, positions)
		array = self.positions[:,:,N.newaxis]
		t = Geo.Trajectory(array, waitFor = 0, count = 1)
		self.moveTrajectory(t, 0, callbackFunc)
	
	def moveTrajectory(self, trajectory, startIndex = 0, callbackFunc = None):
		"""Moves the MultiPostioner along a trajectory (Trajectory class from 
		Geometry module). 
		
		@param trajectory: list of position arrays
		@param startIndex: Position in trajectory to start with.
		@param callbackFunc: Function to be executed after each position of
		trajectory."""
		self.stopTrajectory()
		t = self._checkTrajectory(trajectory)
		self.callbackFunc = callbackFunc
		
		if hasattr(self, 'trajectory') and \
			(sum([h == None for h in self.holoList]) == 0) and \
			self.trajectory.hasSameCoordinates(t):
			self.trajectory.waitFor = t.waitFor
			self.trajectory.count = t.count
			self.trajectory.backAndForth = t.backAndForth
		else:
			self.trajectory = t
			self.prepareHolograms(startIndex)
		self.displayHolograms(startIndex, callbackFunc)
	
	def stopTrajectory(self, callbackFunc = None):
		if self.displayThread and self.displayThread.isAlive():
			self.displayThread.stop(callbackFunc)
			self.displayThread.join()
	
	def continueTrajectory(self):
		if self.trajectory and self.displayThread:
			self.stopTrajectory()
			self.displayHolograms(self.displayThread.index, self.callbackFunc)
	
	def clear(self, callbackFunc = None):
		"""Does not address any position.
		
		@param callbackFunc: Function to be executed after position is reached."""
		self.moveAbs(self.clearPosition, callbackFunc)
	
	def setAperture(self, center=None, radius=None, mask=None, \
		apertureHologram=None):
		"""Sets properties apertureMask and apertureHologram. Default is a 
		circular aperture with radius self.bfpRadius and a blazed grating 
		with a period of 5 pixels. If mask is given, center and radius are 
		ignored.
		
		@param center: (x,y) tuple in pixels
		@param radius: int in pixels
		@param mask: Boolean array of shape self.holoSize
		@param apertureHologram: Hologram of size self.holoSize"""
		if radius:
			r = radius
		else: 
			r = self.bfpRadius
		if center:
			x0,y0 = center
		else:
			x0,y0 = self.axisPosition
		x,y = N.indices(self.holoSize, dtype = N.float32)
		x = (x-x0)*N.cos(self.axisAngle[0])
		y = (y-y0)*N.cos(self.axisAngle[1])
		if r>=0:
			self.apertureMask = N.greater(x**2+y**2, r**2)
		else:
			self.apertureMask = N.less(x**2+y**2, r**2)
		if mask!=None:
			self.apertureMask = mask
		if apertureHologram:
			self.apertureHologram = apertureHologram
		else:
			self.apertureHologram = \
				self._hologram().generateBlazedGrating( \
				self.apertureGratingPeriod, self.apertureGratingAngle)
	
	def setFirstOrderHologram(self, hologram = None):
		if hologram == None:
			self.firstOrderHologram = self._hologram().generateBlazedGrating( \
				self.firstOrderGratingPeriod, self.firstOrderGratingAngle)
		else:
			self.firstOrderHologram = hologram
	
	def _hologramCorrection(self, hologram):
		hologram.add(self.firstOrderHologram)
		hologram.maskedClip(self.apertureHologram, self.apertureMask)
	
	def calibrate(self, cam, camWin, nanostage):
		"""Interactive calibration method for magnification matrix.
		
		@param cam: Camera providing methods to convert coordinates of 
		cameraWindow to global coordinate system.
		@param camWin: Camera Window that provides a method 
		appendToDoOnLeftDown() evaluating click positions.
		@param nanostage: A piezo stage that can be adjusted in its z 
		position to track the z position of the SpatialLightModulator."""
		# Use a somehow realistic value for the uncalibrated magnification. For
		# example, it can approximated by the focus lengths of used lenses. The
		# created spots must be visible on the camera.   
		self.magnification = 1.0
		m = 4.11/138.4*52.5/200
		# input matrix
		p = N.array([
		    [-20e-6/m,	0,			5e-6/m],
		    [0,			20e-6/m,	-5e-6/m],
		    [0,			0,			30e-6/m**2]])
		# output matrix
		q = N.zeros((3,3), dtype=N.float)
		# magnification <dot> p = q
		# for i = 0,1,2 find spot position generated with p[:,i:i+1] and insert it 
		# into q[:,i:i+1]
		self.moveAbs(N.zeros((3,1)))
		z0 = nanostage.position[2]
		
		def setq(pos, i, *fktList):
			x, y = cam.wxIndicesToCoordinates(pos)
			# the coverslip moves only half the distance to the distance the 
			# spot is created at
			z = (z0 - nanostage.position[2]) * 2
			print(i, x, y, z)
			q[:,i] = [x,y,z]
			for f in fktList:
				f()
		
		def calc():
			# solve the linear equation system
			self.magnification = N.asmatrix(N.linalg.solve(p.T,q.T)).I
			print('slm.magnification:')
			print(self.magnification)
			
		camWin.win.todoOnLeftDown = []
		self.moveAbs(p[:,0:1])
		camWin.appendToTodoOnLeftDown(lambda pos: setq(pos, 0, \
			lambda : self.moveAbs(p[:,1:2])))
		camWin.appendToTodoOnLeftDown(lambda pos: setq(pos, 1, \
			lambda : self.moveAbs(p[:,2:3])))
		camWin.appendToTodoOnLeftDown(lambda pos: setq(pos, 2, calc))
		
		# Do not forget to copy the new matrix into the settings file!
	
	def getPreparationProgress(self):
		return 1. * sum([e.isSet() for e in self.holoListReadyEventList])/ \
			len(self.holoListReadyEventList)

class MultiplexedAnalogPositioner(MultiPositioner):
	"""MultiPositioner that assigns a trajectory to an 
	AnalogPositioner via a TrajectoryController."""
	def __init__(self, settings, trajectoryController):
		MultiPositioner.__init__(self)
		self.trajectoryController = trajectoryController
		self.trajectoryName = settings.trajectoryName
	
	def multiplex2PointTrap(self, distance, shift=(0, 0, 0),\
		phi=0, sampleRate=1e5, waitFor=1e-3, \
		count=1, backAndForth=False, callbackFunc = None):
		"""
		@param distance: distance in meters
		@type distance: float
		@param shift: shift of 2PointTrap in meters (x,y,z=0)
		@param shift: float
		@param phi: angle in image plane in radians
		@type phi: float"""
		shift = Geo.vector(shift)
		p = Geo.gridNxM(2, 1, distance, 0)
		p = Geo.rotate(p, 0, 0,phi)
		p = Geo.shift(p, shift)
		t = Geo.Trajectory(p, waitFor, count, backAndForth)
		self.trajectoryController.addTrajectory(t.toWave(sampleRate), \
			self.trajectoryName)
		self.trajectoryController.assignTrajectory(self.trajectoryName, \
			'LaserScanner')
		_execCallbackFunc(callbackFunc)
		
	def multiplexOnNxMGrid(self, n, m, distance_n,  distance_m , shift=(0,0,0),\
		phi=0, sampleRate=1e5, waitFor=1e-3, \
		count=1, backAndForth=False, callbackFunc = None):
		"""
		@param n: nb of grid row points
		@param m: nb of grid column points
		@type n: integer (same for m)
		@param distance_n: distance in meters
		@type distance_n: float (same for distance_m)
		@param shift: shift of grid in meters (x,y,z=0)
		@param shift: float
		@param phi: angle in image plane in radians
		@type phi: float"""
		center = Geo.vector(shift)
		p = Geo.gridNxM(n, m, distance_n, distance_m)
		p = Geo.rotate(p, 0, 0,phi)
		p = Geo.shift(p, shift)
		t = Geo.Trajectory(p, waitFor, count, backAndForth)
		self.trajectoryController.addTrajectory(t.toWave(sampleRate), \
			self.trajectoryName)
		self.trajectoryController.assignTrajectory(self.trajectoryName, \
			'LaserScanner')
		_execCallbackFunc(callbackFunc)
	
	def multiplexOnNxNGrid(self, n, distance, sampleRate=1e5, waitFor=1e-3, \
		count=1, backAndForth=False, callbackFunc = None):
		p = Geo.gridNxN(n, distance)
		t = Geo.Trajectory(p, waitFor, count, backAndForth)
		self.trajectoryController.addTrajectory(t.toWave(sampleRate), \
			self.trajectoryName)
		self.trajectoryController.assignTrajectory(self.trajectoryName, \
			'LaserScanner')
		_execCallbackFunc(callbackFunc)
	
	def stopMultiplexing(self, callbackFunc = None):
		self.trajectoryController.stopTrajectoryOutput('LaserScanner')
		_execCallbackFunc(callbackFunc)

class PositionerThread(threading.Thread):
	def __init__(self, positioner, trajectory, startIndex = 0, \
		callbackFunc = None):
		threading.Thread.__init__(self)
		self.positioner = positioner
		self.trajectory = trajectory
		self.startIndex = startIndex
		assert self.startIndex <= trajectory.length()
		self.callbackFunc = callbackFunc # executed in each cycle
		self.toBeStopped = False # checked continuously
		self.index = -1 # not started yet
	
	def run(self):
		iterations = 0
		start = self.startIndex
		count = self.trajectory.count
		indices = range(self.trajectory.length())
		#self.holoListIterator = itertools.cycle(indices)
		if self.trajectory.backAndForth:
			indices.extend(indices[-1::-1])
		while ((iterations < count) or (count < 0)):
			if self.toBeStopped:
				break
			for i in indices[start:]:
				t0 = time.time()
				self.index = i
				if self.toBeStopped:
					_execCallbackFunc(self.callbackFunc)
					break
				self.positioner.moveAbs(self.trajectory.positionAtIndex(i))
				_execCallbackFunc(self.callbackFunc)
				t = self.trajectory.waitFor - (time.time() - t0)
				if t > 0:
					time.sleep(t)
			iterations += 1
			start = 0
	
	def stop(self, callbackFunc = None):
		self.callbackFunc = callbackFunc
		self.toBeStopped = True

class PositionerWrapper(MultiPositioner):
	
	def __init__(self, positioner):
		"""This class provides a MultiPositioner object and translates 
		commands to those expected by the underlying Positioners.Positioner 
		instance.
		
		@param positioner: Positioners.Positioner instance"""
		self.positioner = positioner
		MultiPositioner.__init__(self)
		self.coordinateRanges = N.zeros((3,2))
		
		coordRanges = self.positioner.coordinateRanges.T
		self.dims, _ = coordRanges.shape
		self.coordinateRanges[:self.dims,:] = coordRanges
		self.coordinateRanges[self.dims:,:] = 0
		
		self.positionerThread = None
	
	def getPositions(self):	
		p = N.zeros((3))
		p[:self.dims] = self.positioner.position
		return p.reshape((3,1))
	
	def convert(self, positions):
		assert positions.shape[1] == 1
		return positions[:self.dims,0].tolist()
	
	def moveAbs(self, positions, callbackFunc = None):
		MultiPositioner.moveAbs(self, positions)
		self.positioner.moveAbs(self.convert(positions))
		_execCallbackFunc(callbackFunc)
	
	def moveTrajectory(self, trajectory, startIndex = 0, callbackFunc = None):
		"""Moves the MultiPostioner along a trajectory (Trajectory class from 
		Geometry module). 
		
		@param trajectory: list of position arrays
		@param startIndex: Position in trajectory to start with.
		@param callbackFunc: Function to be executed after each position of
		trajectory."""
		self.stopTrajectory()
		self.trajectory = self._checkTrajectory(trajectory)
		self.callbackFunc = callbackFunc
		
		self.positionerThread = PositionerThread(self, trajectory, startIndex, \
			callbackFunc)
		self.positionerThread.start()
	
	def stopTrajectory(self, callbackFunc = None):
		if self.positionerThread and self.positionerThread.isAlive():
			self.positionerThread.stop(callbackFunc)
			self.positionerThread.join()