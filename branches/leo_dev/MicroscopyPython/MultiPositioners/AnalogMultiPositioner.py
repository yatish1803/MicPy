from MicroscopyPython import Geometry as Geo, NIDAQmx
from MicroscopyPython.MultiPositioners.MultiPositioner import MultiPositioner, \
	_execCallbackFunc
import numpy as N


class MultiplexedAnalogPositioner(MultiPositioner):
	"""MultiPositioner that assigns a trajectory to an 
	AnalogPositioner via a TrajectoryController."""
	def __init__(self, settings, trajectoryController):
		MultiPositioner.__init__(self)
		self.trajectoryController = trajectoryController
		self.trajectoryName = settings.trajectoryName
	
	def multiplex2PointTrap(self, distance, shift=(0, 0, 0),\
		phi=0, sampleRate=1e5, waitFor=1e-3, \
		count=1, backAndForth=False, callbackFunc=None):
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
		
	def multiplexOnNxMGrid(self, n, m, distance_n, distance_m , shift=(0,0,0),\
		phi=0, sampleRate=1e5, waitFor=1e-3, \
		count=1, backAndForth=False, callbackFunc=None):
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
		p = Geo.shift(p, center)
		t = Geo.Trajectory(p, waitFor, count, backAndForth)
		self.trajectoryController.addTrajectory(t.toWave(sampleRate), \
			self.trajectoryName)
		self.trajectoryController.assignTrajectory(self.trajectoryName, \
			'LaserScanner')
		_execCallbackFunc(callbackFunc)
	
	def multiplexOnNxNGrid(self, n, distance, sampleRate=1e5, waitFor=1e-3, \
		count=1, backAndForth=False, callbackFunc=None):
		p = Geo.gridNxN(n, distance)
		t = Geo.Trajectory(p, waitFor, count, backAndForth)
		self.trajectoryController.addTrajectory(t.toWave(sampleRate), \
			self.trajectoryName)
		self.trajectoryController.assignTrajectory(self.trajectoryName, \
			'LaserScanner')
		_execCallbackFunc(callbackFunc)
	
	def stopMultiplexing(self, callbackFunc=None):
		self.trajectoryController.stopTrajectoryOutput('LaserScanner')
		_execCallbackFunc(callbackFunc)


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
	
	def getPositions(self):	
		p = N.zeros((3))
		p[:self.dims] = self.positioner.position
		return p.reshape((3,1))
	
	@property
	def positions(self):
		return self.getPositions()
	
	def convert(self, positions):
		"""Convert accepts position array of shape (3,1) or array of shape 
		(3,n) where all entries in direction n are almost equal. 
		"""
		assert N.allclose(positions, positions[:,0:1], rtol=1e-07, atol=1e-07)
		return positions[:self.dims,0].tolist()
	
	def _moveAbs(self, positions):
		self.positioner.moveAbs(self.convert(self.positions))