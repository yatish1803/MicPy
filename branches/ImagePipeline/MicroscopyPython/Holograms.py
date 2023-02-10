from __future__ import with_statement
import os
import ctypes

import numpy as N
import pylab as P
from MicroscopyPython import getModulePath

def ensureRadians(method):
	"""Decorator to ensure that dataArrays processed by a method contain 
	radians."""
	def decorator(self, *args, **kwargs):
		if self.getType()==N.uint8:
			convList = [self]
		else:
			convList = []
		convList.extend([h for h in args if (isinstance(h, Hologram) and \
			h.getType() == N.uint8)])
		for h in convList:
			h.convertToRadians()
		m = method(self, *args, **kwargs)
		return m
	decorator.__doc__ = method.__doc__
	return decorator

def ensureGreyValues(method):
	"""Decorator to ensure that dataArrays processed by a method contain 
	grey values."""
	def decorator(self, *args, **kwargs):
		if self.getType() == N.float32:
			convList = [self]
		else:
			convList = []
		convList.extend([h for h in args if (isinstance(h, Hologram) and \
			h.getType()==N.float32)])
		for h in convList:
			h.convertToGreyValues()
		m = method(self, *args, **kwargs)
		return m
	decorator.__doc__ = method.__doc__
	return decorator

def ensureSameType(method):
	"""Decorator to ensure that dataArrays processed by a method contain 
	the same type of values."""
	def decorator(self, *args, **kwargs):
		assert isinstance(self, Hologram)
		t = self.getType()
		convList = [h for h in args if (isinstance(h, Hologram) and \
			h.getType() != t)]
		if t == N.uint8:
			for h in convList:
				h.convertToGreyValues()
		elif t == N.float32:
			for h in convList:
				h.convertToRadians()
		else:
			raise EnvironmentError
		m = method(self, *args, **kwargs)
		return m
	decorator.__doc__ = method.__doc__
	return decorator

class Hologram:
	"""Hologram class.
	
	Represents an array of phase-shifting elements which is imaged into a 
	Fourier plane and thus creates a defined intensity and phase distribution. 
	Several hologram instances can	be combined by adding or multiplying 
	them. A hologram instance can be assigned to a physical display via a 
	HologramController."""
	
	def __init__(self, size, axisPosition=None, axisAngle=None):
		"""Hologram. Pixels are stored in property dataArray whose
		values are in radians. The optical axis hits the hologram
		plane at self.axisPosition under self.axisAngle. 
		
		@param size: Size of the hologram
		@type size: 2-tuple int
		@param axisPosition: Indices of hologram, where optical axis is
		located. If None, default is size/2 in x and y direction.
		@type axisPosition: 2-tuple
		@param axisAngle: Angle between axis of incident and reflected ray in 
		radians. If None, default is (0,0).
		@type axisAngle: 2-tuple """
		
		self.size = size
		if axisPosition == None:
			self.axisPosition = tuple(i/2 for i in self.size)
		else:
			self.axisPosition = tuple(axisPosition)
			assert len(self.axisPosition) == 2
		if axisAngle == None:
			self.axisAngle = (0., 0.)
		else:
			self.axisAngle = tuple(axisAngle)
			assert len(self.axisAngle) == 2
		self.dataArray = N.zeros(size, dtype = N.float32)
		self.metaInfo = {}
	
	def __repr__(self):
		return 'Hologram of shape ' + str(self.size) + '\n' + \
			'Meta information: ' + repr(self.metaInfo) + '\n' + \
			repr(self.dataArray) + '\n'
	
	@property
	def dll(self):
		"""Provides a C dll for fast calculations of holograms."""
		try:
			path = os.path.abspath(getModulePath() +  \
				'\\MicPyC\\build\\lib.win32-2.6\\libHologramCalculation.dll')
			dll = ctypes.CDLL(path)
		except:
			dll = None
		return dll
	
	def getType(self):
		return self.dataArray.dtype
	
	def convertToGreyValues(self):
		"""convertToGreyValues(self)
		
		Converts the dataArray of the hologram to grey values 0..255 and sets
		the dtype to unt8."""
		if self.getType() == N.uint8:
			return
		elif self.getType() == N.float32:
			self.dataArray = N.asarray(N.mod(self.dataArray, \
				2*N.pi)/(2*N.pi)*255, dtype = N.uint8)
		else:
			raise EnvironmentError, 'Bad dtype'
	
	def convertToRadians(self):
		"""convertToRadians(self)
		
		Converts the dataArray of the hologram to radians 0..2pi and sets
		the dtype to float32."""
		if self.getType() == N.float32:
			return
		elif self.getType() == N.uint8:
			self.dataArray = N.asarray(self.dataArray, dtype = N.float32) \
			/255*2*N.pi
		else:
			raise EnvironmentError, 'Bad dtype'

	def plot(self):
		"""plot(self)
		
		"""
		h = self.copy()
		if h.getType() == N.uint8:
			h.convertToRadians()
		P.figure()
		P.imshow(N.mod(h.dataArray, 2*N.pi), cmap=P.cm.gray)
		P.colorbar()
	
	def plotFFT(self):
		"""plotFFT(self)
		
		"""
		h = self.copy()
		if h.getType() == N.uint8:
			h.convertToRadians()
		P.figure()
		P.imshow(N.abs(N.fft.ifftshift(N.fft.fft2(N.exp(1.j*N.fft.fftshift( \
			h.dataArray))))))
		P.colorbar()
		
	def setData(self, array):
		"""setData(self, array)
		
		Sets self.dataArray.
		
		@param data: array to be set.
		@type data: 2D NumPy array"""
		assert self.size == array.shape
		assert array.dtype == N.uint8 or array.dtype==N.float32
		self.dataArray = array
	
	def setZero(self):
		self.dataArray = N.zeros(self.size, N.float32)
	
	def copy(self):
		"""copy(self)
		
		Returns a copy of itself.
		
		@return: Hologram object"""
		holo = Hologram(self.size, self.axisPosition, self.axisAngle)
		holo.dataArray = self.dataArray.copy()
		holo.metaInfo = self.metaInfo.copy()
		return holo
	
	@ensureRadians
	def add(self, summand):
		"""add(self, summand)
		
		@param summand: Hologram to be added pixelwise
		@type summand: Hologram"""
		assert self.size == summand.size
		N.add(self.dataArray, summand.dataArray, self.dataArray)
		return self
	
	@ensureRadians
	def __add__(self, summand):
		assert self.size == summand.size
		returnHolo = self.copy()
		N.add(returnHolo.dataArray, summand.dataArray, returnHolo.dataArray)
		return returnHolo
	
	@ensureRadians
	def multiply(self, factor, weighting=(1.0,1.0)):
		"""multiply(self, factor, weighting=(1.0,1.0))
		
		Hologram multiplication.
		
		@type factor: Hologram
		@param weighting: Weighting of holograms
		@type weighting: 2-tuple
		@param out: Optional output hologram. If given, no hologram is returned."""
		assert self.size == factor.size
		assert len(weighting) == 2
		self.dataArray = N.angle(weighting[0]*N.exp(1.j*self.dataArray) + \
			weighting[1]*N.exp(1.j*factor.dataArray)).astype(N.float32)
		return self
	
	@ensureRadians
	def __mul__(self, factor):
		assert self.size == factor.size
		returnHolo = self.copy()
		returnHolo.dataArray = N.angle(N.exp(1.j*self.dataArray) + \
			N.exp(1.j*factor.dataArray)).astype(N.float32)
		return returnHolo
	
	def randomMaskEncoding(self, hologram, weighting=0.5, out=None):
		"""randomMaskEncoding(self, hologram, weighting=0.5, out=None)
		
		Random Mask encoding for two holograms.
		
		If more than two holograms are to be encoded, use 
		Holograms.randomMaskEncoding().
		
		Taken from Spalding, Courtial, Di Leonardo - Holographic optical 
		tweezers.
		
		@type hologram: list of Hologram instances
		@param weighting: Weighting of hologram assigned in parameter
		hologram. If e.g. 0.5, 50% of pixels are used for hologram.
		@type weighting: float
		@param out: Optional output hologram. If given, no hologram is returned."""
		assert self.size == hologram.size
		assert self.getType() == hologram.getType()
		mask = N.random.random_sample(self.size)
		phi = N.where(mask > weighting, self.dataArray, hologram.dataArray)
		if out:
			assert out.size == self.size
			out.dataArray = phi
		else:
			retHolo = self.copy()
			retHolo.dataArray = phi
			return retHolo
	
	@ensureRadians
	def generateFresnelLens(self, phaseShift, radius, center = None, \
		phaseOffset = 0.0):
		"""generateFresnelLens(self, phaseShift, radius, center = None, \
		phaseOffset = 0.0)
		
		Generates a Fresnel lens phase pattern.
		
		@param phaseShift: Phase shift in radians of the lens in the center
		with reference to the shift at its border defined by radius.
		@param radius: Radius of the lens.
		@param center: Position of the center of lens in pixels.
		@type center: 2-tuple or list of 2-tuples for multiple lenses.
		@param phaseOffset: Phase shift at center of lens.""" 
		if center:
			if (type(center) == type([]) and len(center) == 2) or \
				type(center) == type(()):
					centerIndices = [center]
			else:
				for c in center:
					assert type(c) == type(())
				centerIndices = center
		else:
			centerIndices = [self.axisPosition]
		#N.where(sphLens>0, N.mod(sphLens, 1), 0) * 255
		self.dataArray[:] = 0
		for x0, y0 in centerIndices:
			x, y = N.indices(self.size, dtype = N.float32)
			x = (x - x0) * N.cos(self.axisAngle[0])
			y = (y - y0) * N.cos(self.axisAngle[1])
			r = N.sqrt(x**2 + y**2)
			phi = N.nan_to_num(phaseShift - phaseShift * (r / radius)**2 + \
				phaseOffset)
			self.dataArray += N.where(phi > 0, phi, 0)
		return self
	
	@ensureRadians
	def generateFresnelZonePlate(self, radius, center=None, phase=0.0):
		"""generateFresnelZonePlate(self, radius, center=None, phase=0.0)
		
		Generates a zone plate phase pattern.
		
		Refer to http://en.wikipedia.org/wiki/Fresnel_zone_plate for more
		information.
		
		@param radius: Radius of the inner zone in pixels.
		@param center: Position of the center of lens in pixels.
		@type center: 2-tuple
		@param phase: Phase shift at center of lens.""" 
		if center:
			x0,y0 = center
		else:
			x0,y0 = self.axisPosition
		x,y = N.indices(self.size, dtype = N.float32)
		x = (x-x0)*N.cos(self.axisAngle[0])
		y = (y-y0)*N.cos(self.axisAngle[1])
		r = N.sqrt(x**2+y**2)
		phi = N.pi * ((1+N.cos(1.0/radius*r**2))/2 - 1) + phase
		self.dataArray = phi
		return self
	
	@ensureRadians
	def generateFresnelLensArray(self, phaseShift, radius, n, m, dn = None, \
		dm = None, phaseOffset = 0):
		"""generateFresnelLensArray(self, phaseShift, radius, n, m, dn = None, \
			dm = None, phaseOffset = 0)
		
		"""
		if dn == None:
			dn = self.size[0] / (n+1)
		if dm == None:
			dm = self.size[1] / (m+1)
		centers = [((a+1)*dn,(b+1)*dm) for a,b in N.ndindex(n, m)]
		self.generateFresnelLens(phaseShift, radius, centers, phaseOffset)
		return self
	
	@ensureRadians
	def generateBlazedGrating(self, period, angle=0.0, phase=0.0):
		"""generateBlazedGrating(self, period, angle=0.0, phase=0.0)
		
		Generates the phase pattern of a blazed grating.
				
		@param period: Period of the grating in pixels.
		@param angle: Angle of the grating in degrees.
		@param phase: Phase shift in degrees. 
		"""
		if period != 0:
			x,y = N.indices(self.size, dtype = N.float32)
			x *= N.cos(self.axisAngle[0])
			y *= N.cos(self.axisAngle[1])
			angle *= N.pi/180.0
			phase *= N.pi/180.0
			phi = 2*N.pi/period*(N.sin(angle)*x + N.cos(angle)*y) + phase
			self.dataArray = phi
		else:
			self.dataArray[:] = 0
		return self
	
	@ensureRadians
	def generateAzimuthalPhase(self, phaseshifts=1.0, center=None, phase=0.0):
		"""generateAzimuthalPhase(self, phaseshifts=1.0, center=None, phase=0.0)
		
		Generates an azimuthal phase pattern.
		
		@param phaseshifts: Number of phase shifts over 360 degree.
		@param center: Position of the center of lens in pixels.
		@type center: 2-tuple
		@param phase: Phase shift offset.""" 
		if center:
			x0,y0 = center
		else:
			x0,y0 = self.axisPosition
		x,y = N.indices(self.size, dtype = N.float32)
		x = (x-x0)*N.cos(self.axisAngle[0])
		y = (y-y0)*N.cos(self.axisAngle[1])
		theta = N.arctan2(y,x)
		phi = N.angle(N.exp(1.j*phaseshifts*theta)).astype(N.float32) + phase
		self.dataArray = phi
		return self
	
	@ensureRadians
	def generateSpotsInFourierPlane(self, positions, f, wavelength=1064e-9, \
		pixelSize=8e-6, magnification=1.0, method='SR'):
		"""generateSpotsInFourierPlane(self, positions, f, wavelength=1064e-9, 
		pixelSize=8e-6, magnification=1.0, randomPhaseShift=False)
		
		Generates a spot in the Fourier plane by "superposition of prisms and 
		lenses".
		
		Taken from Spalding, Courtial, Di Leonardo - Holographic optical 
		tweezers.
		
		@param position: position of the spot in the Fourier plane in meters
		@type position: NumPy array of shape (3,n) for n traps
		@param f: focusing length of Fourier-transforming lens
		@param wavelength: wavelength in meters
		@param pixelSize: Pixel size of hologram in meters. Default is 8 um.
		@type pixelSize: float
		@param magnification: Magnification of the SLM pattern into 
		the object plane of the Fourier-transforming lens. Magnification can
		either be a scalar which scales x and y entries of the position vector 
		with reference to the origin, or it can be a transformation matrix of
		shape (3,3). Default is 1.0.
		@type magnification: float or NumPy.matrix
		@param randomPhaseShift: If True, a random phase is added to obtain 
		random superposition (SR)."""
		assert positions.shape[0] == 3
		assert positions.ndim == 2
		pos = positions.copy()
		
		if N.isscalar(magnification):
			matrix = N.matrix([[1./magnification,0.,0.], \
				[0.,1./magnification,0.], [0.,0.,1./magnification**2]])
		else:
			assert magnification.shape == (3,3)
			matrix = N.asmatrix(magnification, dtype=N.float32)
		posFP = N.asarray((pos.T * matrix).T, dtype=N.float32)
		
		x,y = N.indices(self.size, dtype = N.float32)
		x_holo = (x-self.axisPosition[0])*N.cos(self.axisAngle[0])*pixelSize
		y_holo = (y-self.axisPosition[1])*N.cos(self.axisAngle[1])*pixelSize
		
		if method == 'RM': # random mask encoding
			holoList = [self.copy() for _ in xrange(posFP.shape[1])]
			for i in xrange(posFP.shape[1]):
				x_spot, y_spot, z_spot = posFP[:,i]
				holoList[i].dataArray = \
					N.pi*z_spot/(wavelength*f**2)*(x_holo**2+y_holo**2)+ \
					2*N.pi/(wavelength*f)*(x_holo*x_spot+ y_holo*y_spot)
			randomMaskEncoding(*holoList, out = self)
		
		if method == 'S': # superposition of prisms and lenses
			out = N.zeros(self.size, dtype=N.complex64)
			for x_spot, y_spot, z_spot in posFP.T:
				delta = N.pi*z_spot/(wavelength*f**2)*(x_holo**2+y_holo**2)+ \
					2*N.pi/(wavelength*f)*(x_holo*x_spot+ y_holo*y_spot)
				N.add(out, N.exp(1.j*delta), out)
			self.dataArray = N.angle(out).astype(N.float32)
			
		if method == 'SR': # random superposition
			out = N.zeros(self.size, dtype=N.complex64)
			for x_spot, y_spot, z_spot in posFP.T:
				delta = N.pi*z_spot/(wavelength*f**2)*(x_holo**2+y_holo**2)+ \
					2*N.pi/(wavelength*f)*(x_holo*x_spot+ y_holo*y_spot)
				N.add(out, N.exp(1.j*delta), out)
				N.add(out, N.random.random_sample(), out)
			self.dataArray = N.angle(out).astype(N.float32)
		
		return self
	
	@ensureRadians
	def generateGSHologram(self, im, n = 100, useTarget = 1, useDiff = 1, \
			targetEff = 0.85, minDiff = 0.0005, startHolo = None):
		""" Generates a phase hologram using an implementation of the 
		Gerchberg-Saxton algorithm
		
		Adds a key 'reconstruction' to metaInfo that is the final reconstruction 
			of the image (equal to iFT{e^(i*dataArray)})
			
		Adds a key 'powerEfficiency' to metaInfo that contains a matrix of the 
			calculated efficiency (in arbitrary units) of the hologram for each 
			iteration
			
		powerEfficiency can be used to keep track of the convergence of the 
			algorithm. The GS algorithm has always improved power efficiency w/ 
			exponential decay in tests, but it is possible that power efficiency
			may not increase monotonically, in which case it may not be desirable
			to use minDiff. The function for calculating the efficiency also assumes
			that the image is mostly binary, composed of min and max values.
		
		@param im: the image to be reconstructed by the hologram (should be the
			same size as the hologram) 
		@type im: 2D NumPy array of integers or floats (the array is automatically 
			normalized from 0 to 1 by dividing by the maximum value) 
		@param n: the maximum number of iterations for the algorithm
		@param useTarget: stop the algorithm if the calculated efficiency of the 
			current hologram reaches a certain target
		@param useDiff: stop the algorithm if the calculated efficiency of the 
			hologram does not improve by a certain minimum amount
		@param targetEff: the target efficiency at which the algorithm can be 
			set to stop
		@param minDiff: the minimum improvement in the efficiency at which the 
			algorithm can be set to stop
		@param startHolo: Optional hologram the iteration starts with."""
		
		assert self.size == im.shape
		
		# normalize the image for the range 0-1
		image = im.astype(float) / im.max()
		amp = N.fft.fftshift(image)
		if startHolo:
			ph = startHolo.dataArray
		else:
			ph = N.random.rand(amp.shape[0], amp.shape[1])
			ph = (ph - 0.5)*2*N.pi
		current = amp * N.exp(1j*ph)
		
		# keep track of the convergence of the algorithm
		powerFraction = N.zeros(n)
		# The GS algorithm usually improves power efficiency w/ exponential decay	
		
		prevEff = 0
		improvement = 1
		k = 0
		while (k < n and (prevEff < targetEff or not useTarget) and \
			   (improvement > minDiff or not useDiff)):
			# improvement > minDiff can cause problems if the GS does not improve 
			# efficiency with an exponential decay as it has in tests    
			ft = N.fft.fft2(current)
			holo = N.angle(ft)
			ftph = N.exp(1j*holo)
			ift = N.fft.ifft2(ftph)
			ph = N.angle(ift)
			
			mag = N.abs(ift)
			# standard GS coefficient replacement
			current = amp*N.exp(1j*ph)
			
			# calculate power fraction
			powerInImage = N.sum(N.power(mag,2)*amp)
			powerFraction[k] = powerInImage
			improvement = powerInImage - prevEff
			prevEff = powerInImage
			k += 1
			
		self.metaInfo['reconstruction'] = ift
		self.metaInfo['powerEfficiency'] = powerFraction[:k].copy()
		self.dataArray = N.asarray(holo, N.float32)
	
	@ensureRadians
	def generateAxicon(self, period, center=None, phase=0.0):
		"""generateAxicon(self, period, center=None, phase=0.0)
		
		Generates an axicon phase pattern.
		
		@param period: Pixels per 2pi shift.
		@param center: Position of the center of lens in pixels.
		@type center: 2-tuple
		@param phase: Phase shift at center of axicon.""" 
		if center:
			x0,y0 = center
		else:
			x0,y0 = self.axisPosition
		x,y = N.indices(self.size, dtype = N.float32)
		x = (x-x0)*N.cos(self.axisAngle[0])
		y = (y-y0)*N.cos(self.axisAngle[1])
		r = N.sqrt(x**2+y**2)
		phi = 2*N.pi/period * r + phase
		self.dataArray = phi
		return self
	
	@ensureRadians
	def fastGenerateSpotsInFourierPlane(self, positions, f, wavelength=1064e-9, \
		pixelSize=8e-6, magnification=1.0):
		"""fastGenerateSpotsInFourierPlane(self, positions, f, wavelength=1064e-9, \
		pixelSize=8e-6, magnification=1.0)
		
		Generates a spot in Fourier plane.
		
		Taken from Spalding, Courtial, Di Leonardo - Holographic optical 
		tweezers.
		
		@param positions: position of the spot in the Fourier plane in meters
		@type positions: NumPy array of shape (3,) or Python list of length 3
		@param f: focusing length of Fourier-transforming lens
		@param wavelength: wavelength in meters
		@param pixelSize: Pixel size of hologram in meters. Default is 8
		micrometers. pixelSize and magnification are just multiplied, but
		usually both parameters are identified independently.
		@type pixelSize: float
		@param magnification: Magnification of the SLM pattern into 
		the object plane of the Fourier-transforming lens. Magnification can
		either be a scalar which scales x and y entries of the position vector 
		with reference to the origin, or it can be a transformation matrix of
		shape (3,3). Default is 1.0.
		@type magnification: float or NumPy.matrix"""
		pos = N.asarray(positions).reshape((3,-1))
		assert pos.shape[0] == 3
		if N.isscalar(magnification):
			matrix = N.matrix([[1./magnification,0.,0.], \
				[0.,1./magnification,0.], [0.,0.,1./magnification**2]], \
				dtype=N.float32)
		else:
			assert magnification.shape == (3,3)
			matrix = N.asmatrix(magnification, dtype=N.float32)
		posFP = N.asarray((pos.T * matrix).T, dtype=N.float32)
		
		assert 0 == self.dll._fastGenerateSpotInFourierPlane( \
			self.dataArray.ctypes.data, self.dataArray.ctypes.shape, \
			posFP.ctypes.data, posFP.ctypes.shape, \
			ctypes.c_int(self.axisPosition[0]), \
			ctypes.c_int(self.axisPosition[1]), \
			ctypes.c_float(self.axisAngle[0]), \
			ctypes.c_float(self.axisAngle[1]), \
			ctypes.c_float(f), ctypes.c_float(wavelength), \
			ctypes.c_float(pixelSize))
		return self
	
	@ensureSameType
	def maskedClip(self, clipHologram, mask):
		"""maskedClip(self, clipHologram, mask)
		
		Returns a new hologram with pixels values of clipHolgram
		where mask is True
		
		@param clipHologram: Hologram for the pixels outside a circle of radius.
		@param mask: Boolean array of shape self.size""" 
		if N.isscalar(clipHologram):
			self.dataArray[mask] = clipHologram
		else:
			self.dataArray[mask] = clipHologram.dataArray[mask]
		return self
	
	@ensureSameType
	def circularClip(self, clipHologram, radius, center=None):
		"""circularClip(self, clipHologram, radius, center=None)
		
		Returns a new hologram with pixels values of clipHolgram
		outside a specified circle. The clipHologram can also be a scalar value.
		This method can be used to apply an circular aperture to a hologram.
		
		@param clipHologram: Hologram for the pixels outside a circle of radius.
		
		@param radius: Radius of the circle in pixels. If radius is negative,
		the inner area of the specified circle will be filled.
		
		@param center: Position of the center of circle in pixels.
		@type center: 2-tuple"""
		
		if center:
			x0,y0 = center
		else:
			x0,y0 = self.axisPosition
		x,y = N.indices(self.size, dtype = N.float32)
		x = (x-x0)*N.cos(self.axisAngle[0])
		y = (y-y0)*N.cos(self.axisAngle[1])
		if radius>=0:
			mask = N.where(x**2+y**2>radius**2)
		else:
			mask = N.where(x**2+y**2<radius**2)
		if N.isscalar(clipHologram):
			self.dataArray[mask] = clipHologram
		else:
			self.dataArray[mask] = clipHologram.dataArray[mask]
			assert clipHologram.size == self.size
		return self
	
	@ensureSameType
	def ringClip(self, clipHologram, radius, width, center=None):
		"""ringClip(self, clipHologram, radius, width, center=None)
		
		Returns a new hologram with pixels values of clipHolgram
		on a ring specified by its inner radius and width. This method can be 
		used to generate a Bessel beam.
		
		@param clipHologram: Hologram for the pixels on the specified ring. If
		clipHologram is a scalar, this constant value is assigned.
		@param radius: Inner radius of the ring in pixels.
		@param width: Width of the ring in pixels.
		@param center: Position of the center of ring in pixels.
		@type center: 2-tuple""" 
		if N.isscalar(clipHologram):
			value = clipHologram
			clipHologram = self.copy()
			clipHologram.dataArray[:] = value
		assert clipHologram.size == self.size
		if center:
			x0,y0 = center
		else:
			x0,y0 = self.axisPosition
		x,y = N.indices(self.size, dtype = N.float32)
		x = (x-x0)*N.cos(self.axisAngle[0])
		y = (y-y0)*N.cos(self.axisAngle[1])
		self.dataArray = N.where(N.logical_and( \
			x**2+y**2>radius**2, \
			x**2+y**2<(radius+width)**2), \
			clipHologram.dataArray, self.dataArray)
		return self
	
	@ensureRadians
	def phaseShift(self, phase):
		"""phaseShift(self, phase)
		
		Shifts the phase of hologram about a certain value.
		
		@param phase: phase shift in radians
		@type phase: float"""
		self.dataArray[:] += phase
		return self
	
	@ensureRadians
	def addNoise(self, amplitude):
		"""addNoise(self, amplitude)
		
		Adds statistical noise to a hologram. 
		
		@param amplitude: amplitude of the noise in radians
		@type amplitude: float """
		w,h = self.dataArray.shape
		noise = (N.random.rand(w,h) - 0.5) * 2 * amplitude
		self.dataArray += noise
	
	def saveAs(self, filename, addMetaInfo={}):
		"""saveAs(self, filename, addMetaInfo={})
		
		Saves hologram in standardized HDF5 format.
	
		@type filename: String"""
		import tables
		file = tables.openFile(filename+'.h5', mode='w', title='hologram')
		file.createArray(file.root, 'data', self.dataArray, 'data')
		file.setNodeAttr('/', 'MicPyFlavour', 'Hologram')
		# store attributes
		meta = self.metaInfo.copy()
		meta.update(addMetaInfo)
		file.root.data.attrs.metaInfo = meta
		file.root.data.attrs.axisPosition = self.axisPosition
		file.root.data.attrs.axisAngle = self.axisAngle
		file.close()

def convertToGreyValues(holo):
	"""convertToGreyValues(holo)
	
	Converts the dataArray of the hologram to grey values 0..255 and sets
	the dtype to unt8."""
	if holo.getType() == N.uint8:
		return holo
	elif holo.getType() == N.float32:
		holo.dataArray = N.asarray(N.mod(holo.dataArray, \
			2*N.pi)/(2*N.pi)*255, dtype = N.uint8)
		return holo
	else:
		raise EnvironmentError, 'Bad dtype'
	
def loadHologram(filename):
	"""loadHologram(filename)
	
	Loads hologram from HDF5 file.
	
	@type filename: String"""
	import tables
	with tables.openFile(filename+'.h5', 'r') as file:
		try:
			MicPyFlavour = file.getNodeAttr('/', 'MicPyFlavour')
		except:
			MicPyFlavour = None
		if MicPyFlavour=='Hologram' or MicPyFlavour==None:
			dataArray = file.root.data.read()
			try:
				axisPosition = file.root.data.attrs.axisPosition
				axisAngle = file.root.data.attrs.axisAngle
			except:
				axisPosition = None
				axisAngle = None
			holo = Hologram(dataArray.shape, axisPosition, axisAngle)
			holo.setData(dataArray)
			holo.metaInfo = file.root.data.attrs.metaInfo
			return holo
		if MicPyFlavour=='HDF5ImageStack':
			imageArrays = [i for i in file.iterNodes('/', classname='EArray')]
			if len(imageArrays)>1:
				print('Warning: loadHologram: more than one array per HDF5 \
					file is not supported yet')
			imageArray = imageArrays[0]
			try:
				axisPosition = imageArray.getAttr('axisPosition')
			except:
				axisPosition = None
			try:
				axisAngle = imageArray.getAttr('axisAngle')
			except:
				axisAngle = None
			holoList=[]
			for a in imageArray.iterrows():
				holo = Hologram(a.shape, axisPosition, axisAngle)
				holo.setData(a)
				holoList.append(holo)
			return holoList

def saveHologramStack(name, holoList, complevel=1, metaData={}):
	"""saveHologramStack(name, holoList, complevel=1)
	
	@type name: String
	@type holoList: Hologram or list of Holograms
	@param comlevel: Compression level for HDF5 file""" 
	if isinstance(holoList, Hologram):
		list = [holoList]
	else:
		list = holoList
	from DataStructures import HDF5ImageStack
	size = list[0].size
	dtype = list[0].getType()
	meta = list[0].metaInfo.copy()
	meta.update(metaData)
	meta.update({'axisAngle': list[0].axisAngle, \
		'axisPosition': list[0].axisPosition})
	stack = HDF5ImageStack(name, size, dtype=dtype, \
		maxFrames=None, metaData=meta, complevel=complevel)
	for holo in list:
		stack.append(holo.dataArray)
	stack.close()

@ensureRadians
def superimpose(holograms, weighting=None, out=None):
	"""superimpose(holograms, weighting=None, out=None)
	
	Hologram superposition. Works like multiply with more than two factors. 
	
	@param holograms: List or tuple of holograms
	@param weighting: Weighting of holograms
	@type weighting: Tuple
	@param out: Optional output hologram. If given no hologram is returned."""
	holograms = list(holograms)
	if not weighting:
		weighting = [1.0]*len(holograms)
	shape = holograms[0].size
	for holo in holograms:
		assert holo.size == shape
	phi = N.zeros(shape, dtype=N.complex128)
	for i in xrange(len(holograms)):
		phi += weighting[i]*N.exp(1.j*holograms[i].dataArray)
	phi = N.angle(phi)
	if out:
		assert out.size == shape
		out.dataArray = phi
	else:
		retHolo = Hologram(shape)
		retHolo.dataArray = phi
		return retHolo

@ensureSameType
def randomMaskEncoding(*holograms, **kwargs):
	"""randomMaskEncoding(*holograms, **kwargs)
	
	Random Mask encoding for multiple holograms.
	
	If only two holograms are to be encoded, use the object-owned method
	randomMaskEncoding(), which is faster.
	
	Taken from Spalding, Courtial, Di Leonardo - Holographic optical 
	tweezers.
	
	*holograms: Hologram instances
	**kwargs: Optional kwarg out of type Hologram. If not given, a hologram object 
	is returned."""
	if kwargs.has_key('out'):
		out = kwargs.pop('out')
	else: 
		out = None
	holograms = list(holograms)
	n = len(holograms)
	shape = holograms[0].size
	for holo in holograms:
		assert holo.size == shape
	phi = N.zeros(shape, dtype=N.float32)
	mask = N.random.randint(0, n, shape)
	for index, value in N.ndenumerate(mask):
		phi[index] = holograms[value].dataArray[index]
	if out:
		assert out.size == shape
		out.dataArray = phi
	else:
		retHolo = Hologram(shape)
		retHolo.dataArray = phi
		return retHolo

@ensureRadians
def add(summand1, summand2, out=None):
	"""add(summand1, summand2, out=None)
	
	Sums up two holograms. If out is None, the resulting hologram is 
	returned, otherwise the result is written to out."""  
	if out:
		assert isinstance(out, Hologram)
		assert summand1.size == out.size
		ret = out
	else:
		ret = summand1.copy()
	ret.add(summand2)
	if not out:
		return ret

@ensureSameType
def circularClip(hologram, clipHologram, radius, center=None, out=None):
	"""circularClip(hologram, clipHologram, radius, center=None, out=None)
	
	Returns a new hologram with pixels values of clipHolgram
	outside a specified circle. The clipHologram can also be a scalar value.
	This method can be used to apply an circular aperture to a hologram. 
	
	@param clipHologram: Hologram for the pixels outside a circle of radius.
	
	@param radius: Radius of the circle in pixels. If radius is negative,
	the inner area of the specified circle will be filled.
	
	@param center: Position of the center of circle in pixels.
	@type center: 2-tuple"""
	
	if out:
		assert isinstance(out, Hologram)
		assert hologram.size == out.size
		ret = out
	else:
		ret = hologram.copy()
	ret.circularClip(clipHologram, radius, center)
	if not out:
		return ret
	
@ensureSameType
def maskedClip(hologram, clipHologram, mask, out=None):
	"""maskedClip(hologram, clipHologram, mask, out=None)
	
	Returns a new hologram with pixels values of clipHolgram
	where mask is True
		
	@param clipHologram: Hologram for the pixels outside a circle of radius.
	@param mask: Boolean array of shape self.size""" 
	if out:
		assert isinstance(out, Hologram)
		assert hologram.size == out.size
		ret = out
	else:
		ret = hologram.copy()
	ret.maskedClip(clipHologram, mask)
	if not out:
		return ret
