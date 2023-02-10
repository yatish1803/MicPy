#***** Positioners.py *****

from MicroscopyPython import Core
import MicroscopyPython.Geometry as Geo
from MicroscopyPython.HardwareManagers.FunctionList import FuncList
import numpy as N
import threading
import time


def _execCallbackFunc(callbackFunc):
	if callbackFunc != None:
		try:
			callbackFunc()
		except RuntimeError:
			print(RuntimeError)
				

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
			 [[-1, 1], [-1, 1], [-1, 1]]) * 300e-6
		
		self.positionerThread = None
		
		self.positions = N.array([[N.nan], [N.nan], [N.nan]])
		self.trajectory = None
		
		Core.atExit(self.close)
		
	def reset(self):
		self.moveAbs(N.array([[N.nan], [N.nan], [N.nan]]))
	
	def __del__(self):
		"""Destructor.
		
		Calls self.close()."""
		self.close()
		
	def open(self): #@ReservedAssignment
		"""Open the device.
		
		Updates slider ranges of control window and sets self.opened to
		True"""
		self.opened = True
	
	def close(self):
		self.stopTrajectory()
		self.opened = False
	
	def getPositions(self):
		return self.positions
	
	def getNumberOfPositions(self):
		p = self.getPositions()
		return p.shape[1]
	
	def moveAbs(self, positions, callbackFunc=None, stopTrajectory=True):
		"""Moves to absolute positions.
		
		Positions get check by _checkPositions(). Valid 3D positions are stored 
		in slef.positions. The original positions array is passed to _moveAbs() 
		as an argument. This way, invalid entries or higher dimensions, e.g. 
		for intensity, can be processed.  
		
		@param position: Positions are of shape 
		[[x1, x2, ...], [y1, y2, ...], [z1, z2, ...]].
		@type position: 2D NumPy array
		@param callbackFunc: Function to be executed after position is reached.
		@param stopTrajectory: If True, stopTrajectory is called before 
		moving.
		"""
		self.positions = self._checkPositions(positions)
		if stopTrajectory:
			self.stopTrajectory(callbackFunc)
		self._moveAbs(positions)
		_execCallbackFunc(callbackFunc)
	
	def _moveAbs(self, positions):
		"""This method can be overwritten by subclasses.
		"""
		pass # each MultiPositioner must do something different here
		
	def _checkPositions(self, pos):
		positions = pos[:3]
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
		
		if positions.ndim == 2:
			return posArray[:,:,0]
		else:
			return posArray
		
	def _checkTrajectory(self, trajectory):
		t = trajectory.copy()
		t.coordinates = self._checkPositions(trajectory.coordinates)
		return t
	
	def _removeNans(self, positions):
		"""Removes N.nan values from positions array."""
		dim = positions.shape[0]
		return positions[N.logical_not(N.isnan(positions))].reshape((dim,-1))
	
	def moveTrajectory(self, trajectory, startIndex=0, callbackFunc=None, \
		postprocessing=None):
		"""Moves the MultiPostioner along a trajectory (Trajectory class from 
		Geometry module). 
		
		@param trajectory: list of position arrays
		@param startIndex: Position in trajectory to start with.
		@param callbackFunc: Function to be executed after each position of
		trajectory.
		@param postprocessing: FuncList to be executed after last position of 
		trajectory.
		"""
		self.stopTrajectory()
		self.trajectory = self._checkTrajectory(trajectory)
		self.callbackFunc = callbackFunc
		self._moveTrajectory(startIndex, callbackFunc, postprocessing)
		
	def _moveTrajectory(self, startIndex, callbackFunc, postprocessing):
		"""This method can be overwritten by subclasses.
		"""
		self.positionerThread = PositionerThread(self, self.trajectory, \
			startIndex, callbackFunc, postprocessing)
		self.positionerThread.start()
	
	def stopTrajectory(self, callbackFunc=None):
		if self.positionerThread and self.positionerThread.isAlive():
			self.positionerThread.stop(callbackFunc)
			try:
				self.positionerThread.join()
			except RuntimeError:
				# for the case that stopTrajectory() is called in 
				# postprocessing of PositionerThread
				pass
	
	def continueTrajectory(self):
		if self.trajectory and self.positionerThread:
			self.stopTrajectory()
			self.moveTrajectory(self.trajectory, self.positionerThread.index, \
				self.callbackFunc)
	
	def moveRel(self, displacement, callbackFunc=None, stopTrajectory=True):
		"""Moves relative to actual position. Actual position and displacement 
		must be broadcastable.
		
		@param position: Positions are of shape 
		[[x1, x2, ...], [y1, y2, ...], [z1, z2, ...]].
		@type position: 2D NumPy array
		@param callbackFunc: Function to be executed after position is reached.
		@param stopTrajectory: If True, stopTrajectory is called before 
		moving.
		"""
		new = self.positions + displacement
		self.moveAbs(new, callbackFunc, stopTrajectory)
	
	def morph(self, dest, steps=2, waitFor=0.1, count=1, backAndForth=False, \
			callbackFunc=None, postprocessing=None):
		"""Moves in linear steps to destination positions.
		"""
		start = self.getPositions()
		trajectory = Geo.morph(start, dest, steps, waitFor, count, backAndForth)
		self.moveTrajectory(trajectory, 0, callbackFunc, postprocessing)
		

class PositionerThread(threading.Thread):
	def __init__(self, positioner, trajectory, startIndex=0, \
		callbackFunc=None, postprocessing=None):
		threading.Thread.__init__(self)
		self.positioner = positioner
		self.trajectory = trajectory
		self.startIndex = startIndex
		assert self.startIndex <= trajectory.length()
		self.callbackFunc = callbackFunc # executed in each cycle
		if postprocessing:
			assert trajectory.count >= 0
		self.postprocessing = FuncList(postprocessing) # executed after cycle
		self.toBeStopped = False # checked continuously
		self.index = -1 # not started yet
		# TODO: DataStructure.numpytools.indexedCycleIter could be used here
		# to simplify the while loop
	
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
				self.positioner.moveAbs(self.trajectory.positionAtIndex(i), \
					self.callbackFunc, False)
				t = self.trajectory.waitFor - (time.time() - t0)
				if t > 0:
					time.sleep(t)
			iterations += 1
			start = 0
		if not self.toBeStopped:
			self.postprocessing()
	
	def stop(self, callbackFunc=None):
		self.callbackFunc = callbackFunc
		self.toBeStopped = True