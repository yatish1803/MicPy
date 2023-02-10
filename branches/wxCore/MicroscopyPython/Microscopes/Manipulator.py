import MicroscopyPython.Geometry as Geo
from MicroscopyPython.Microscopes.PhotonicForceMicroscope import \
	PFMwithLaserScanner
from MicroscopyPython.MultiPositioners.AnalogMultiPositioner import \
	PositionerWrapper
import numpy as N

class Manipulator(PFMwithLaserScanner):
	
	def __init__(self, scopeManager, cameraManager, positioner, laserScanner, \
		slm):
		PFMwithLaserScanner.__init__(self, scopeManager, cameraManager, \
			positioner, laserScanner)
		self.slm = slm
		self.galvoMirrors = PositionerWrapper(laserScanner)
		self.piezoStage = PositionerWrapper(positioner)
		self.laserPositioners = [self.slm, self.galvoMirrors]
		self.environmentPositioners = [self.piezoStage]
		# In the future, a flowPositioner might be added to environmentPositioiners
		self.multiPositioners = self.laserPositioners + self.environmentPositioners
	
	def getLaserPositions(self):
		return [p.getPositions() for p in self.laserPositioners]
	
	def getEnvironmentPositions(self):
		return [p.getPositions() for p in self.environmentPositioners]
	
	def getAllPositions(self):
		return [p.getPositions() for p in self.multiPositioners]
	
	def complementLaserPositions(self, positions, positioner):
		"""Complements the positions array for a special laser positioner by 
		adding the actual positions of all other laser positioners. 
		
		@param positions: positions arrays
		@param positioner: positioner instance. Must be in self.laserPositioners."""
		retPos = positions.copy()
		for p in self.laserPositioners:
			if p != positioner:
				retPos += p.getPositions()
		return retPos
	
	def complementLaserTrajectory(self, trajectory, positioner):
		"""Complements the coordinates array of a trajectory for a spectial laser 
		positioner by adding the actual positions of all other laser positioners. 
		
		@param trajectory: Geometry.Trajectory instance
		@param positioner: positioner instance. Must be in self.laserPositioners."""
		t = trajectory.copy()
		for p in t:
			p[:] = self.complementLaserPositions(p, positioner)
		return t
	
	def extractLaserPositions(self, positions, positioner):
		"""Extracts the positions array for a spectial laser positioner by 
		subtracting the actual positions of all other laser positioners. 
		
		@param positions: positions arrays
		@param positioner: positioner instance. Must be in self.laserPositioners."""
		retPos = positions.copy()
		for p in self.laserPositioners:
			if p != positioner:
				retPos -= p.getPositions()
		return retPos
	
	def draw(self, **kwargs):
		cam = self.cameraManager.camera
		windows = self.cameraManager.cameraWindowList
		scaling = 1e6
		default = 15
		if kwargs.has_key('points'):
			points = kwargs.pop('points')
			if points == None:
				for win in windows:
					win.showLine('mani_points', False)
			else:
				if type(points) == type(()):
					p, color = points
				else:
					p = points
					color = (1,0,0,0.3)
				size = p[2].flatten() * scaling + default
				for win in windows:
					win.generateCross(cam.coordinatesToVtkIndices( \
						p), size, 'mani_points', color)
			
		if kwargs.has_key('circle'):
			circle = kwargs.pop('circle')
			if circle == None:
				for win in windows:
					win.showLine('mani_circle', False)
			else:
				assert type(circle) == type(())
				if len(circle) == 3:
					center, radius, color = circle
				elif len(circle) == 2:
					center, radius = circle
					center = Geo.vector(center)
					color = (1,0,0,0.3)
				for win in windows:
					win.generateCircle(list(cam.coordinatesToVtkIndices(center)), \
						radius/cam.getPixelSize()[0], 'mani_circle', \
						segments = 100, color = color)
			
		if kwargs.has_key('trajectory'):
			trajectory = kwargs.pop('trajectory')
			if trajectory == None:
				for win in windows:
					win.showLine('mani_trajectory', False)
			else:
				assert type(trajectory) == type(())
				if len(trajectory) == 3:
					t, index, color = trajectory
				elif len(trajectory) == 2:
					t, index = trajectory
					color = (0,1,0,0.3)
				coords = t.positionAtIndex(index).copy()
				size = coords[2].flatten() * scaling + default
				for win in windows:
					win.generateCross(cam.coordinatesToVtkIndices( \
						coords), size, 'mani_trajectory', color)
		if len(kwargs) > 0:
			raise ValueError('Manipulator.draw() got an unknown kwarg.')
	
	def moveAbs(self, positions, positioner = None):
		if positioner == None:
			positioner = self.slm
		callbackFunc = lambda: self.draw(points = \
			self.complementLaserPositions(positions, positioner), \
			trajectory = None)
		positioner.moveAbs(positions, callbackFunc)
			
#	def moveAbs(self, positions):
#		if type(positions) == N.ndarray:
#			positions = [positions]
#		elif type(positions) != type([]):
#			raise ValueError, 'Bad type for parameter positions'
#		assert len(positions) <= len(self.multiPositioners)
#		for pos, laser in itertools.izip(positions, self.laserPositioners):
#			callbackFunc = lambda: self.draw(points = \
#				self.complementLaserPositions(pos, laser), \
#				trajectory = None)
#			laser.moveAbs(pos, callbackFunc)
#		for pos, env in itertools.izip(positions, self.environmentPositioners):
#			pass			
	
	def moveTrajectory(self, trajectory, startIndex = 0, positioner = None):
		if positioner == None:
			positioner = self.slm
		callbackFunc = lambda: self.draw(trajectory = \
			(self.complementLaserTrajectory(trajectory, positioner), \
			positioner.positionerThread.index, (0., 1.0, 0, 0.3)), \
			points = None)
		positioner.moveTrajectory(trajectory, startIndex, callbackFunc)
	
	def stopTrajectory(self, positioner = None):
		if positioner == None:
			positioner = self.slm
		positioner.stopTrajectory()
	
	def continueTrajectory(self, positioner = None):
		if positioner == None:
			positioner = self.slm
		positioner.continueTrajectory()
	
	def plot3DTrajectory(self):
		self.slm.trajectory.plot(point = self.slm.trajectory.positionAtIndex(0))
	
	def applyMomentum(self, rotation=(0,0), lift=0, update=False):
		radius = self.slm.bfpRadius - lift
		self.slm.setAperture(radius=radius)
		#axis = self.slm.axisPosition
		mask = self.slm.apertureMask.copy()
		roll_x = rotation[0]
		roll_y = rotation[1]
		mask = N.roll(mask, roll_x, axis=0)
		mask = N.roll(mask, roll_y, axis=1)
		N.logical_or(self.slm.apertureMask, mask, mask)
		self.slm.setAperture(mask=mask)
		if update:
			self.slm.moveAbs(self.slm.positions)
	
	def transport(self, n_grid=10, dist_grid=10e-6, direction=(1e-6,0,0), \
		shift=(0,0,0), steps=10, waitFor=0.1):
		"""Generates some kind of conveyor belt."""
		p = Geo.gridNxN(n_grid, dist_grid)
		p = Geo.shift(p, Geo.vector(shift))
		pa = Geo.propagate(p, direction, steps, axis=2)
		t = Geo.Trajectory(pa, waitFor, -1)
		self.moveTrajectory(t)
	
	def rotate(self, start=None, steps=100, center=(0,0,0), \
		plane_normal=(0,0,1), waitFor=0.0, **kwargs):
		if start == None:
			start = self.slm.getPositions().copy()
		path = Geo.linesOnSphere(start, steps=steps,  \
			center=center, plane_normal=plane_normal, **kwargs)
		trajectory = Geo.Trajectory(path, waitFor, -1, False)
		self.moveTrajectory(trajectory)
	
	def interactiveRotation(self, steps, center=(0,0,0), plane_normal=(0,0,1), \
		waitFor=0.0, **kwargs):
		"""This method stops movement of a current trajectory, adds another 
		point depending on a click in the camera window, and continuous moving 
		based on the given arguments.""" 
		self.stopTrajectory()
		
		def f(pos):
			newPos = N.zeros(3)
			newPos[:2] = self.camera.wxIndicesToCoordinates(pos)
			newPos = newPos.reshape((3,1))
			points = Geo.concatenate((self.slm.getPositions(), newPos))
			self.rotate(points, steps, center, plane_normal, waitFor, **kwargs)
		
		win = self.cameraManager.getWindow()
		win.appendToTodoOnLeftDown(lambda pos: f(pos))
	
	def rotateTrapPairOnSphere(self, radius, steps, center=(0,0,0), \
		plane_normal=(1,0,0), scaling=1.0, waitFor=0.2, **kwargs):
		center = Geo.vector(center)
		start = N.array([[0,0],[-radius,+radius],[0,0]]) + center
		self.draw(circle = (self.complementLaserPositions(center, self.slm), \
			radius))
		coords = Geo.linesOnSphere(start, steps,  \
			center = center, plane_normal = plane_normal, \
			scaling = scaling, **kwargs)
		trajectory = Geo.Trajectory(coords, waitFor, -1, False)
		self.moveTrajectory(trajectory)
	
	def rotateRandomPointsOnSphere(self, traps, steps, radius, \
		center=(0,0,0), range_theta=(0,N.pi), \
		range_phi=(0,2*N.pi), plane_normal=(1,0,0), \
		scaling=1.0, waitFor=0.2, **kwargs):
		"""rotateRandomPointsOnSphere(self, traps, steps, radius, 
		center=(0,0,0), range_theta=(0,N.pi), 
		range_phi=(0,2*N.pi), plane_normal=(1,0,0), 
		scaling=1.0, waitFor=0.2, suppressMove=False)
		
		@param traps: Number of traps
		@param steps: Number of steps on each trap's path
		@param radius: Radius of sphere
		@param center: Center coordinates of sphere
		@type center: 3-tuple or NumPy array of shape (3,1)
		@param plane_normal: Normal vector of plane in which to rotate
		@type plane_normal: 3-tuple or NumPy array of shape (3,1)
		"""
		center = Geo.vector(center)
		points = Geo.randomPointsOnSphere(traps, radius, center, \
			range_theta, range_phi)
		self.draw(circle = (self.complementLaserPositions(center, self.slm), \
			radius))
		coords = Geo.linesOnSphere(points, steps,  \
			center = center, range_theta = range_theta, \
			range_phi = range_phi, plane_normal = plane_normal, \
			scaling = scaling, **kwargs)
		trajectory = Geo.Trajectory(coords, waitFor, -1, False)
		self.moveTrajectory(trajectory)
	
	def rotateDistributedPointsOnSphere(self, traps, steps, radius, \
		center=(0,0,0), range_theta=(0,N.pi), \
		range_phi=(0,2*N.pi), plane_normal=(1,0,0), \
		scaling=1.0, waitFor=0.2, **kwargs):
		"""rotateRandomPointsOnSphere(self, traps, steps, radius, 
			center=(0,0,0), range_theta=(0,N.pi), 
			range_phi=(0,2*N.pi), plane_normal=(1,0,0), 
			scaling=1.0, waitFor=0.2)
		
		@param traps: Number of traps
		@param steps: Number of steps on each trap's path
		@param radius: Radius of sphere
		@param center: Center coordinates of sphere
		@type center: 3-tuple or NumPy array of shape (3,1)
		@param plane_normal: Normal vector of plane in which to rotate
		@type plane_normal: 3-tuple or NumPy array of shape (3,1)
		"""
		points = Geo.distributedPointsOnSphere(traps, radius, center, \
			range_theta, range_phi)
		self.draw(circle = (self.complementLaserPositions(center, self.slm), \
			radius))
		coords = Geo.linesOnSphere(points, steps,  \
			center = center, range_theta = range_theta, \
			range_phi = range_phi, plane_normal = plane_normal, \
			scaling = scaling, **kwargs)
		trajectory = Geo.Trajectory(coords, waitFor, -1, False)
		self.moveTrajectory(trajectory)


class ManipulatorWithMultiplexer(Manipulator):
	
	def __init__(self, scopeManager, cameraManager, positioner, laserScanner, \
		slm, multiplexer):
		Manipulator.__init__(self, scopeManager, cameraManager, \
			positioner, laserScanner, slm)
		self.multiplexer = multiplexer
	
	def multiplexOnNxNGrid(self, n, distance, sampleRate=1e5, waitFor=10e-3, \
		count=1, backAndForth=False):
		p = Geo.gridNxN(n, distance)
		callbackFunc = lambda: self.draw(points = p, trajectory = None)
		self.multiplexer.multiplexOnNxNGrid(n, distance, sampleRate, waitFor, \
			count, backAndForth, callbackFunc)
	
	def stopMultiplexing(self):
		callbackFunc = lambda: self.draw(points = None)
		self.multiplexer.stopMultiplexing(callbackFunc)


class ManipulatorWithDetection(Manipulator):
	
	def __init__(self, scopeManager, cameraManager, positioner, laserScanner, \
		slm, detectionCameraManager):
		Manipulator.__init__(self, scopeManager, cameraManager, positioner, \
			laserScanner, slm)
		self.detectionCameraManager = detectionCameraManager