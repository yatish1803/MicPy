#===============================================================================
# Geometry.py
# 
# This file contains geometrical operations on coordinate arrays.
# 
# Coordinates usually should be of shape (3, n, t), where the dimension for t is 
# optional. Each position is described with an array of values for x,y,z for n 
# destinations. The last dimension t is used for sequential changes.
# 
# Methods usually generate coordinate arrays of shape (2,n). If they shall have 
# a temporal dimension, they must be reshaped. E.g. linearSpacedPointsOnLine() 
# with steps=5 generates an array of shape (3,5) which means that we have 5 
# points in space at the same time. If we want 5 transient single points, the 
# array must be reshaped with N.reshape((3,1,-1)) or (3,1,5)).    
# 
# For polar coordinates, notation with theta as inclination angle and phi as 
# azimuth angle should be used 
# (cf. http://en.wikipedia.org/wiki/Spherical_coordinate_system).
#===============================================================================

import numpy as N
import matplotlib.pyplot as P
from mpl_toolkits.mplot3d.axes3d import Axes3D

def vector(tup):
	"""Converts an input to a vector if possible. This method can be used to 
	conveniently convert an default argument, e.g. center=(0,0,0), to shape 
	used in Geometry."""
	if tup==None:
		return N.zeros((3,1), N.float)
	elif N.isscalar(tup):
		return N.ones((3,1), N.float)*tup
	else:
		return N.array(tup, N.float).reshape((3,-1))
	
def length(array):
	"""Returns the length of a vector."""
	vec = vector(array) 
	return N.sqrt(N.sum(vec**2, axis = 0))

def origin():
	return N.zeros((3,1), N.float)

def projection(vector, basis):
	assert vector.shape==basis.shape==(3,1)
	return N.dot(basis.flatten(), vector.flatten())/length(basis)**2 * basis

def getAnglesWithPlanes(vector):
	"""Returns the angles [alpha_yz, alpha_xz, alpha_xy] of a vector with the 
	main planes."""
	assert vector.shape==(3,1)
	alpha_yz = N.arccos(N.dot(vector.flatten(), N.array([1,0,0]))/length(vector))
	alpha_xz = N.arccos(N.dot(vector.flatten(), N.array([0,1,0]))/length(vector))
	alpha_xy = N.arccos(N.dot(vector.flatten(), N.array([0,0,1]))/length(vector))
	return [alpha_yz, alpha_xz, alpha_xy]

def getSphericalCoordinates(point):
	"""Returns the polar coordinates (radius, phi, theta) of a point in space.
	Theta is inclination angle, phi is azimuth angle."""
	assert point.shape==(3,1)
	p = point.flatten()
	r = N.sqrt(N.sum(p**2))
	phi = N.arctan2(p[1], p[0])
	theta = N.arccos(p[2]/r)
	return r, phi, theta

def getSphericalCoordinatesArray(point):
	"""Returns the polar coordinates (radius, phi, theta) of points in space.
	Theta is inclination angle, phi is azimuth angle."""
	assert point.shape[0] == 3
	r = N.sqrt(N.sum(point**2, axis=0))
	phi = N.arctan2(point[1], point[0])
	theta = N.arccos(point[2]/r)
	return r, phi, theta

def shift(array, vector):
	"""Shifts a coordinate array along a vector.
	
	@param vector: NumPy array with pattern [[x],[y],[z]]"""
	assert vector.shape==(3,1)
	shape = array.shape
	retArray = array.reshape((3,-1))
	retArray = retArray + vector
	return retArray.reshape(shape)

def scale(array, factor, center = None):
	"""Scales a coordinate array.
	
	@type factor: Scalar or NumPy array with pattern [[x],[y],[z]]
	@type center: 3-tuple or Numpy array with pattern [[x],[y],[z]]"""
	assert array.shape[0]==3
	if center == None:
		center = (0,0,0)
	center = vector(center)
	shape = array.shape
	retArray = array.reshape((3,-1))
	retArray = shift(retArray, -center)
	retArray = retArray * factor
	retArray = shift(retArray, center)
	return retArray.reshape(shape)

def rotate(array, alpha_x, alpha_y, alpha_z, center=None):
	"""Rotates a coordinate array.
	Angles in degrees!"""
	assert array.shape[0]==3
	shape = array.shape
	mx = N.matrix([[1, 0, 0],
		[0, N.cos(alpha_x), -N.sin(alpha_x)], 
		[0, N.sin(alpha_x), N.cos(alpha_x)]])
	my = N.matrix([[N.cos(alpha_y), 0, N.sin(alpha_y)],
		[0, 1, 0], 
		[-N.sin(alpha_y), 0, N.cos(alpha_y)]])
	mz = N.matrix([[N.cos(alpha_z), -N.sin(alpha_z), 0],
		[N.sin(alpha_z), N.cos(alpha_z), 0], 
		[0, 0, 1]])
	center = vector(center)
	retArray = array.reshape((3,-1))
	retArray = shift(retArray, -center)
	retArray = N.asarray(mx*my*mz*N.matrix(retArray))
	retArray = shift(retArray, center)
	return retArray.reshape(shape)

def mirror(array, axis, center = None):
	"""Mirrors an array at one of its axis.""" 
	assert array.shape[0]==3
	shape = array.shape
	center = vector(center)
	retArray = array.reshape((3,-1))
	retArray = shift(retArray, -center)
	retArray[axis] *= -1
	retArray = shift(retArray, center)
	return retArray.reshape(shape)

def concatenate(arrays, axis = 1):
	assert type(arrays) == type(()) or type(arrays) == type([])
	assert axis == 1 or axis == 2
	return N.concatenate(arrays, axis)

def propagate(array, direction, steps=1, axis=1):
	"""Propagates an array in space (axis=1) or time (axis=2) along a vector 
	'direction'."""
	direction = vector(direction)
	shape = array.shape
	start = array.reshape((3, -1, 1))
	prop = N.arange(steps).reshape((1, 1, -1))
	direction = direction.reshape((3, 1, 1))
	add = (prop * direction).reshape((3, -1, steps))
	out = start + add
	if axis == 1:
		newshape = (shape[0], shape[1] * steps)
	if axis == 2:
		assert array.ndim == 2
		newshape = (shape[0], shape[1], steps)
	reshaped = out.reshape(newshape)
	return reshaped
	
def modulo_range(array, lower, upper):
	"""Performs a modulo operation on an array which maps each value of the 
	array to a value within the range given by lower and upper boundaries."""
	return N.mod(array - lower, upper - lower) + lower

def plotArray(array, *args, **kwargs):
	"""Plots an array in a 3D view.
	
	*args:
		- All args are forwarded to plot()
	**kwargs:
		- size: tuple (x, y) in inches
		- point: coordinates of additional point
		- All other kwargs are forwarded to plot() """
	assert array.shape[0] == 3
	f = P.figure()
	if kwargs.has_key('size'):
		f.set_size_inches(kwargs.pop('size'), forward=True)
	ax = Axes3D(f)
	if kwargs.has_key('point'):
		point = kwargs.pop('point')
		point.reshape((3,-1))
		for p in point.T:
			ax.plot(p[0:1], p[1:2], p[2:3], 'o')
	if array.ndim == 2:
		a = array.reshape((3, 1, -1))
	else:
		a = array.copy()
	for p in N.rollaxis(a, 1):
		ax.plot(p[0], p[1], p[2], *args, **kwargs)
	min, max = N.nanmin(array), N.nanmax(array)
	ax.set_xlim3d(min, max)
	ax.set_ylim3d(min, max)
	ax.set_zlim3d(min, max)
	ax.set_xlabel('x', size='large')
	ax.set_ylabel('y', size='large')
	ax.set_zlabel('z', size='large')

def lineOnSphere(start, steps, center = (0,0,0), plane_normal = (0,0,1), \
	endpoint = False, **kwargs):
	"""Creates a coordinate array with points lying on the intersection
	of a sphere and a plane. By default the x,y plane is used.
	
	@param start: NumPy array of shape (3, 1). Creates a single path.
	@param steps: Number of steps in path.
	
	**kwargs: 
		- angle_phi: Angle in radians. If not given, a closed path with 
		angle_phi = 2*pi is used. A negative angle_phi reverses the direction.
		- offset_phi: Offset angle of path in path plane. If not given,
		offset_phi = 0 is used.
		- modulo_phi: Defines angular range around which the path is wrapped. 
		If not given, (0, 2*N.pi) is used. In most cases, it is not necessary 
		to use a angle_phi larger than the modulo_phi range."""
	if kwargs.has_key('angle_phi'):
		angle_phi= kwargs.pop('angle_phi')
	else:
		angle_phi = 2*N.pi
	if kwargs.has_key('offset_phi'):
		offset_phi= kwargs.pop('offset_phi')
	else:
		offset_phi = 0
	if kwargs.has_key('modulo_phi'):
		modulo_phi = kwargs.pop('modulo_phi')
		assert len(modulo_phi) == 2
	else:
		modulo_phi = (0, 2*N.pi)
#	if len(kwargs) > 0:
#		raise ValueError('lineOnSphere got an unknown kwarg "{1}"'.format(kwargs))
	
	start = vector(start)
	center = vector(center)
	relStart = shift(start, -center)
	
	# distance of plane to origin Hessian normal form of plane to draw in
	n = vector(plane_normal)
	d = N.dot(n.flatten() / length(n), relStart.flatten()) * length(n)
	
	# rotate start vector to coordinate system of sphere
	_, phi_n, theta_n = getSphericalCoordinates(n)
	relStart = rotate(relStart, 0, -theta_n, -phi_n)
	
	line = N.zeros((3, steps))
	
	radius = length(relStart)
	
	# get azimuthal offset of starting point
	_, phi_rel, _ = getSphericalCoordinates(relStart)
		
	# theta: inclination angle, phi: azimuth angle
	z = N.array(d)
	theta = N.arccos(z / radius)
	phi = N.linspace(0, angle_phi, steps, endpoint) + phi_rel + offset_phi
	phi = modulo_range(phi, modulo_phi[0], modulo_phi[1])
	
	line[0] = radius * N.sin(theta) * N.cos(phi)
	line[1] = radius * N.sin(theta) * N.sin(phi)
	line[2] = z #* N.ones_like(phi)
			
	line2 = rotate(line, 0, theta_n, phi_n) # parallel to plane in argument.
	line3 = shift(line2, center)
	return line3

def linesOnSphere(start, steps, center = (0,0,0), plane_normal = (0,0,1), \
	endpoint = False, **kwargs):
	"""Creates a coordinate array with points lying on the intersection
	of a sphere and a plane. By default the x,y plane is used.
	
	@param start: NumPy array of shape (3, n). Creates n paths.
	@param steps: Number of steps in path.
	
	**kwargs: 
		- angle_phi: Angle in radians. If not given, a closed path with 
		angle_phi = 2*pi is used. A negative angle_phi reverses the direction.
		- offset_phi: Offset angle of path in path plane. If not given,
		offset_phi = 0 is used.
		- modulo_phi: Defines angular range around which the path is wrapped. 
		If not given, (0, 2*N.pi) is used. In most cases, it is not necessary 
		to use a angle_phi larger than the	modulo_phi range."""
	assert start.shape[0] == 3
	assert start.ndim == 2
	lines = N.zeros((start.shape[0], start.shape[1], steps), N.float)
	for i in xrange(start.shape[1]):
		lines[:, i, :] = lineOnSphere(start[:,i], steps, center, \
			plane_normal, endpoint, **kwargs)
	return lines

def arc(radius, steps, center = (0,0,0), **kwargs):
	if kwargs.has_key('phi'):
		phi = kwargs.pop('phi')
	else:
		phi = (0, 2*N.pi)
	if kwargs.has_key('delta_phi'):
		delta_phi = kwargs.pop('delta_phi')
	else:
		delta_phi = (phi[1] - phi[0]) / steps
	phiArray = modulo_range(N.arange(steps) * delta_phi, phi[0], phi[1])
	
	assert not (kwargs.has_key('z') & kwargs.has_key('theta'))
	if kwargs.has_key('z'):
		z = kwargs.pop('z')
		theta = N.arccos(z / radius)
	else:
		z = 0
		theta = N.arccos(z / radius)
	if kwargs.has_key('theta'):
		theta = kwargs.pop('theta')
		z = radius * N.cos(theta)
	
	line = N.zeros((3, steps))	
	line[0] = radius * N.sin(theta) * N.cos(phiArray)
	line[1] = radius * N.sin(theta) * N.sin(phiArray)
	line[2] = z #* N.ones_like(phiArray)
	
	center = vector(center)
	line = shift(line, center)
	
	return line

def gridNxM(n, m, distance_n, distance_m, meander=True):
	x = N.repeat(N.arange(-n/2+1,n/2+1), m) * distance_n
	y = N.repeat(N.arange(-m/2+1,m/2+1)[N.newaxis], n, 0) * distance_m
	y2 = y.copy()
	if meander:
		y2[1::2,:] = y[1::2, -1::-1]
	y2 = y2.flatten()
	z = N.zeros(n*m)
	return N.vstack((x,y2,z))

def gridNxN(n, distance, meander=True):
	x = N.repeat(N.arange(-n/2+1,n/2+1), n)
	y = N.repeat(N.arange(-n/2+1,n/2+1)[N.newaxis], n, 0)
	y2 = y.copy()
	if meander:
		y2[1::2,:] = y[1::2, -1::-1]
	y2 = y2.flatten()
	z = N.zeros(n*n)
	return N.vstack((x,y2,z)) * distance

def randomPointsOnSphere(n, radius, center=(0,0,0), \
	range_theta=(0, N.pi), range_phi=(0, 2*N.pi)):
	"""See http://mathworld.wolfram.com/SpherePointPicking.html"""
	center = vector(center)
	u = N.random.uniform(N.cos(range_theta[0]), N.cos(range_theta[1]), (1,n))
	phi = N.random.uniform(range_phi[0], range_phi[1], (1,n))
	
	xs = N.sqrt(1 - u**2) * N.cos(phi)
	ys = N.sqrt(1 - u**2) * N.sin(phi)
	zs = u
	array = N.row_stack((xs, ys, zs)) * radius
	array2 = shift(array, center)
	return array2

def distributedPointsOnSphere(n, radius, center=(0, 0, 0), \
	range_theta=(0, N.pi), range_phi=(0, 2*N.pi)):
	"""See http://mathworld.wolfram.com/SpherePointPicking.html"""
	center = N.array(center).reshape((3,1))
	u = N.linspace(N.cos(range_theta[0]), N.cos(range_theta[1]), n, False)
	u2 = N.random.permutation(u)
	phi = N.linspace(range_phi[0], range_phi[1], n, False)
	phi2 = N.random.permutation(phi)
	
	xs = N.sqrt(1 - u2**2) * N.cos(phi2)
	ys = N.sqrt(1 - u2**2) * N.sin(phi2)
	zs = u2
	array = N.row_stack((xs, ys, zs)) * radius
	array2 = shift(array, center)
	return array2

def linearSpacedPointsOnLine(start, stop, steps):
	delta = (stop - start) / steps
	_, i = N.indices((3, int(steps)), N.float)
	return start + i*delta

def distributedPointsOnRectangle(p1, p2, p3, steps):
	p4 = p2 + p3 - p1
	d = (2*(p2-p1)+2*(p3-p1))/steps
	return N.hstack(( \
		linearSpacedPointsOnLine(p1, p2, length(p2-p1)/length(d)), \
		linearSpacedPointsOnLine(p2, p4, length(p3-p1)/length(d)), \
		linearSpacedPointsOnLine(p4, p3, length(p2-p1)/length(d)), \
		linearSpacedPointsOnLine(p3, p1, length(p3-p1)/length(d))))

def equallySpacedPointsOnSphere(n, radius, center=(0, 0, 0), \
	range_theta=(0, N.pi), range_phi=(0, 2*N.pi)):
	"""See http://mathworld.wolfram.com/SpherePointPicking.html"""
	center = N.array(center).reshape((3,1))
	u = N.linspace(N.cos(range_theta[0]), N.cos(range_theta[1]), n, True)
	phi = N.linspace(range_phi[0], range_phi[1], n, True)
	u_ = u.copy()
	phi_ = phi.copy()
	u[0::2] = u_[::-1][0::2]
	phi[0::2] = phi_[::-1][0::2]
	
	xs = N.sqrt(1 - u**2) * N.cos(phi)
	ys = N.sqrt(1 - u**2) * N.sin(phi)
	zs = u
	array = N.row_stack((xs, ys, zs)) * radius
	array = shift(array, center)
	return array

def helix(pitch, amplitude, deltaAmplitude, length, chirality, samplesPerPitch, \
		start = N.array([0,0,0])):
	"""Generates a helix whose axis is along the x-axis.
	
	@param pitch: pitch of the helix
	@type pitch: float
	
	@param amplitude: amplitude of the helix (=radius)
	@type amplitude: float
	
	@param deltaAmplitude: how much the amplitude should change along the length
				of the helix. Positive values mean an increase in amplitude.
	@tpye deltaAmplitude: float
	
	@param length: length of the helix
	@type length: float
	
	@param chirality: chirality of the helix, 1 right handed, -1 left handed
	@type chirality: signed int
	
	@param samplesPerPitch: number of sampling points per pitch
	@type samplesPerPitch: int
	
	@param start: starting point of helix axis (x,y,z)
	@type start:  1d-numpy-array"""
	nrSamples = N.round(float(length - start[0])/pitch * samplesPerPitch)
	x = N.mgrid[start[0]:start[0]+length:complex(nrSamples)]
	
	def amp(x):
		return amplitude + deltaAmplitude * (x/length)
	
	indices = N.empty((3,nrSamples), dtype = N.float32)
	for i in xrange(x.shape[0]):
		indices[0,i] = x[i]
		indices[1,i] = chirality * amp(x[i]) * N.sin(2 * N.pi/pitch * x[i]) + \
			start[1]
		indices[2,i] = amp(x[i]) * N.cos(2 * N.pi/pitch * x[i]) + start[2]
		
	return indices

def isClose(array, reference, tolerance):
	"""Checks which points in array lie within a distance shorter than 
	tolerance to a location reference."""
	dist = array - reference
	mask = (N.abs(dist) < N.abs(tolerance)).all(axis=0)
	return mask
	
def pickClose(array, reference, tolerance):
	"""Picks those points in array which lie within a distance smaller than 
	tolerance to a reference point."""
	mask = isClose(array, reference, tolerance)
	return array[:,mask]


class Trajectory(object):
	def __init__(self, coordinates, waitFor = 0., count = 1, backAndForth = False):
		"""Trajectory object. Coordinates are stored in self.coordinates. 
		coordinates has shape (3, n, t). Each position in the trajectory 
		is described with an array of values for x,y,z for n destinations.
		The last dimension t is used for the sequential change within the 
		trajectory. 
		
		@param coordinates: position array of shape (3, n, t)
		@type coordinates: NumPy array
		@param waitFor: Seconds to wait after a position is reached.
		@type waitFor: float
		TODO: waitFor could also be a list of length trajectory with an entry 
		for every position array.
		@param count: How many times the trajectory is walked along. If 
		count < 0, the trajectory is repeated until stopped manually.
		@param backAndForth: If True the trajectory is walked back."""
		assert coordinates.shape[0] == 3
		if coordinates.ndim == 2:
			self.coordinates = coordinates[:,:,N.newaxis]
		else:
			assert coordinates.ndim == 3
			self.coordinates = coordinates
		self.waitFor = waitFor
		self.count = count
		self.backAndForth = backAndForth
	
	def length(self):
		return self.coordinates.shape[2]
	
	def positionAtIndex(self, index):
		return self.coordinates[:,:,index]
	
	def copy(self):
		return Trajectory(self.coordinates.copy(), self.waitFor, self.count, \
			self.backAndForth)
	
	def plot(self, *args, **kwargs):
		plotArray(self.coordinates, *args, **kwargs)
		P.suptitle('Trajectory', size='large')
		
	def __iter__(self):
		"""Iterates through the temporal dimension of Trajectory."""
		for c in self.coordinates.T:
			yield c.T
	
	def hasSameCoordinates(self, other):
		"""Checks whether the Trajectory has the same coordinate array as 
		Trajectory other.
		
		@param other: Trajectory instance."""
		if self.coordinates.shape != other.coordinates.shape:
			return False
		else:
			return (self.coordinates == other.coordinates).all()
	
	def __eq__(self, other):
		return self.hasSameCoordinates(other) and \
			(self.waitFor == other.waitFor) and \
			(self.count == other.count) and \
			(self.backAndForth == other.backAndForth)
	
	def shift(self, vec):
		"""Shifts trajectory along vector.
		
		@param vec: NumPy array with pattern [[x],[y],[z]]"""
		v = vector(vec)
		self.coordinates += v[:,:,N.newaxis]
		return self
	
	def scale(self, factor, center = None):
		"""Scales the trajectory.
	
		@type factor: Scalar or NumPy array with pattern [[x],[y],[z]]
		@type center: 3-tuple of Numpy array with pattern [[x],[y],[z]]"""
		calc = scale(self.coordinates, factor, center)
		self.coordinates = calc
		return self
	
	def rotate(self, alpha_x, alpha_y, alpha_z, center=None, concatenate = True):
		"""Rotates trajectory around x, y, and z axis. Angles in radians."""
		calc = rotate(self.coordinates , alpha_x, alpha_y, alpha_z, center)
		if concatenate:
			t2 = self.copy()
			t2.coordinates = calc
			return self.concatenate(t2)
		else:
			self.coordinates = calc
			return self
	
	def mirror(self, axis, center = None, concatenate = True):
		calc = mirror(self.coordinates, axis, center)
		if concatenate:
			t2 = self.copy()
			t2.coordinates = calc
			return self.concatenate(t2)
		else:
			self.coordinates = calc
			return self
	
	def pointReflection(self, point = None, concatenate = True):
		"""Reflects a trajectory at point. If point is None, origin is taken.
		The number of destinations per position array along trajectory is 
		doubled.
		
		@param point: NumPy array with pattern [[x],[y],[z]]
		@param concatenate: If True, the reflected paths are added to the 
		trajectory."""
		if concatenate:
			t2 = self.copy()
			t2.scale(-1, point)
			calc = t2.coordinates[:, -1::-1, :]
			t2.coordinates = calc
			return self.concatenate(t2)
		else:
			self.scale(-1, point)
			calc = self.coordinates[:, -1::-1, :]
			self.coordinates = calc
			return self
	
	def getMaxDistanceBetweenPoints(self):
		"""Returns the maximal distance between two points within each path of a
		trajectory."""
		return N.max(N.sqrt(N.sum(N.diff(self.coordinates, axis=2)**2, \
			axis=0)), axis=1)
	
	def getMeanDistanceBetweenPoints(self):
		"""Returns the mean distance between two points within each path of a
		trajectory."""
		return N.mean(N.sqrt(N.sum(N.diff(self.coordinates, axis=2)**2, \
			axis=0)), axis=1)
	
	def getVelocity(self):
		"""Returns to velocity for each each entry of coordinate array."""
		return N.diff(self.coordinates, n=1, axis=2) / self.waitFor
	
	def getMeanVelocity(self):
		"""Returns the mean velocity within each path of a trajectory."""
		return N.mean(self.getVelocity(), axis=2)
	
	def concatenate(self, *args):
		"""Combines all paths of the trajectories to a new trajectory.
		
		@param *args: Trajectories or coordinate arrays."""
		list = []
		for item in args:
			if isinstance(item, Trajectory):
				list.append(item.coordinates)
			else:
				list.append(item)
		for item in list:
			assert self.coordinates.shape[1] == item.shape[1]
			assert self.coordinates.shape[2] == item.shape[2]
		list.insert(0, self.coordinates)
		self.coordinates = N.concatenate(tuple(list), axis = 1)
		return self
	
	def toWave(self, sampleRate, intensity=1.0, Uavg=1.0):
		"""Converts trajectory with single path to a Wave object that can be 
		added to a TrajectoryController. Only 2D Waves can be handled. If 
		intensity=None, the	z dimension can be used to control the intensity."""
		assert self.coordinates.shape[2] == 1
		from DataStructures import Wave
		positions = self.coordinates.shape[1]
		samplesPerPosition = sampleRate * self.waitFor # only single value so far
		array = N.zeros((4, positions * samplesPerPosition))
		for p in xrange(positions):
			coords = self.coordinates[:,p:p+1,0]
			array[0:3,p*samplesPerPosition:(p+1)*samplesPerPosition] = coords
		if intensity != None:
			array[2,:] = intensity
		array[3,:] = Uavg
		return Wave.Wave(array, ['x', 'y', 'I', 'Uavg'], [0], \
			[1/float(sampleRate)], ['t'], copy = False)
