#===============================================================================
# ImagingSimulation.py is used for simulation of imaging of intensity 
# distributions.
#
# Methods in this file should work on NumPy arrays. Each method shall have a 
# second version with name wave[Method]() which can be applied on a Wave object 
# and which uses the underlying method on its data array.
#===============================================================================

import Physics
import MicroscopyPython.DataStructures.Wave as Wave
import numpy as N
import scipy.special as special

def waveFourier2d(wave, inverse = False, dtype = N.complex128):
	origin = Wave.waveGetOrigin(wave)[0:2]
	# Make sure that both shifts are possible (exclude NaN)
	assert N.isfinite(origin).all()

	if(wave.nDims == 2):
		spacialData = wave.data[:, :, :, N.newaxis]
	else:
		spacialData = wave.data
	
	freqData = N.zeros(spacialData.shape, dtype)
	
	for dataSetIndex in range(spacialData.shape[0]):
		for zIndex in range(spacialData.shape[3]):
			data = Physics.shift(spacialData[dataSetIndex, :, :, zIndex], origin)
			if inverse:
				data = N.fft.ifft2(data)
			else:
				data = N.fft.fft2(data)
			freqData[dataSetIndex, :, :, zIndex] = \
				Physics.shift(data.astype(dtype), -origin)
	
	dk = 2 * N.pi / (wave.shape[0:2] * wave.dx[0:2])
	k0 = - origin * dk
	
	# normalize data to the area of one discretization domain;
	# this makes sure that
	# FT(wave)[kx = 0, ky = 0] = 
	# integrate(wave, [dx, -inf, inf], [dy, -inf, inf])
	if inverse:
		freqData /= dk[0] * dk[1]
	else:
		freqData *= wave.dx[0] * wave.dx[1]
	
	if(wave.nDims == 2):
		result = Wave.Wave(freqData[:, :, :, 0], wave.dataLabels, k0, dk, \
			wave.coordinateLabels)
	else:
		dk = N.hstack((dk, wave.dx[2]))
		k0 = N.hstack((k0, wave.x0[2]))
		result = Wave.Wave(freqData, wave.dataLabels, k0, dk, \
			wave.coordinateLabels, copy = False)
	
	return result

def wavePropagate(field, lamb, z0, dz, nz, propagatorRefresh = 1, \
	dtype = N.complex128):
	
	# build up result array:
	shape = list(field.data.shape)
	shape.append(nz)
	propFieldData = N.zeros(shape, dtype)

	# find the spectrum:
	spectrum = waveFourier2d(field)

	# find kz (respectively kz ** 2):
	(kx, ky) = Wave.waveGetCoordinates(spectrum)
	k0 = 2 * N.pi / lamb
	kzSquare = k0 ** 2 - kx ** 2 - ky ** 2
	
	# do not consider evanescent parts:
	deltaProp = N.where(kzSquare > 0, \
		N.exp(1j * dz * N.sqrt(kzSquare)), 0)
	
	for zIndex in range(nz):
		
		if zIndex % propagatorRefresh == 0:
			# do not consider evanescent parts:
			propagator = N.where(kzSquare > 0, \
				N.exp(1j * (z0 + zIndex * dz) * N.sqrt(kzSquare)), 0)
		else:
			propagator *= deltaProp
		
		propSpectrum = spectrum.data * propagator
		propSpectrumWave = Wave.Wave(propSpectrum, spectrum.dataLabels, \
			spectrum.x0, spectrum.dx, spectrum.coordinateLabels, copy = False)
		
		propField = waveFourier2d(propSpectrumWave, inverse = True, \
			dtype = dtype)
		propFieldData[:, :, :, zIndex] = propField.data

	x0 = N.hstack((field.x0, z0))
	dx = N.hstack((field.dx, dz))
	coordinateLabels = list(field.coordinateLabels)
	coordinateLabels.append('z')
	propFieldWave = Wave.Wave(propFieldData, field.dataLabels, x0, dx, \
		coordinateLabels, copy = False)

	return propFieldWave

def sineConditionApodization(kx, ky, kn):
	"""Find apodisation weights under sine condition.
	
	This function finds sqrt(kn / kz).
	
	@param kx:	Wavenumber coordinate in x-direction (per meter).
	@type kx:	numpy array, same dimensions as ky
	
	@param ky:	Wavenumber coordinate in y-direction (per meter).
	@type ky:	numpy array, same dimensions as kx
	
	@param kn:	Wavenumber, 2 * pi * n / lambda
	@type kn:	Float
	
	@return:	Apodisation weights under sine condition.
	@rtype:	numpy array, same dimensions as kx and ky"""
	kz = N.sqrt(kn ** 2 - kx ** 2 - ky **2)
	return N.sqrt(kn / kz)

def carthesianCoordinatesToSpherical(coords):
	"""Find r, phi, and theta from x, y, and z.
	
	This function takes coordinates in the form given by
	L{DataStructures.waveGetCoordinates} and returns the associated
	spherical coordinates r, phi, and theta.
	
	@param coords: (x, y, z) coordinates
	@type coords: Numpy array
	
	@return: (r, phi, theta) coordinates
	@rtype: Numpy array"""
	
	x, y, z = coords
	
	r = N.sqrt(x ** 2 + y ** 2 + z ** 2)
	
	rxy = N.sqrt(x ** 2 + y ** 2)
	phi = N.where(y >= 0, N.arccos(x / rxy), \
		2 * N.pi - N.arccos(x / rxy))
	theta = (N.pi / 2) - N.arctan(z / rxy)
	
	return N.array((r, phi, theta))

def waveGenerateSphericalUnitVectors(wave):
	"""Generate vector waves of unit vectors in spherical coordinates.
	
	This function uses L{carthesianCoordinatesToSpherical} and computes
	r, phi, and theta. These values are used to find the normalized
	vectors eR, ePhi, and eTheta. These vectors point in the direction
	that will be reached when r, phi, or theta is changed,
	respectively.
	
	@param wave: A rectangular region of space with carthesian
	coordinates. The coordinates are interpreted as x, y, and z. 
	@type wave: L{DataStructures.Wave}, 3-dimensional
	
	@return: (eR, ePhi, eTheta), three waves containing three datasets
	each. The datasets arer 'xComponent', 'yComponent', and
	'zComponent'.
	@rtype: 3-tupel of L{DataStructures.Wave}"""
	
	coords = Wave.waveGetCoordinates(wave)
	(r, phi, theta) = carthesianCoordinatesToSpherical(coords)

	eR = Wave.Wave(coords / r, \
		['xComponent', 'yComponent', 'zComponent'], \
		wave.x0, wave.dx, wave.coordinateLabels)

	ePhiData = N.array((-N.sin(phi), N.cos(phi), N.zeros_like(phi)))
	ePhi = Wave.Wave(ePhiData, \
		['xComponent', 'yComponent', 'zComponent'], \
		wave.x0, wave.dx, wave.coordinateLabels)

	eThetaData = N.array((r * N.cos(phi) * N.cos(theta), \
		r * N.sin(phi) * N.cos(theta), -r * N.sin(theta)))
	norm = N.sqrt((eThetaData ** 2).sum(0))
	eTheta = Wave.Wave(eThetaData / norm, \
		['xComponent', 'yComponent', 'zComponent'], \
		wave.x0, wave.dx, wave.coordinateLabels)
	
	return (eR, ePhi, eTheta)

def generateSphere(radius, dx):
	"""Generate a 3D wave that has ones inside a spherical region.
	
	This function generates a three dimensional Wave object with one
	dataset. The coordinate ranges are -radius to +radius in every
	dimension. The dataset is filled with ones inside a spherical
	region with the given radius and with zeros everywhere else.
	
	@param radius: The radius of the sphere in meters.
	@type radius: Float
	
	@param dx: The discretization of the wave in meters. Can be one
	single number for all dimensions or three numbers, one for each
	dimension.
	@type dx: Float or List of Floats
	
	@return: The generated wave.
	@rtype: L{M.DataStructures.Wave}"""
	
	dx = N.array(dx)
	sphere = Wave.generateWaveStartStop( \
		-(radius + dx) * N.ones(3), (radius + dx) * N.ones(3), dx, \
		'straight')
	
	x, y, z = Wave.waveGetCoordinates(sphere)
	r = (x ** 2) + (y ** 2) + (z **2)
	
	sphere.data = N.where(r <= radius ** 2, 1.0, 0.0)[N.newaxis]
	Wave.waveChangeDataLabel(sphere, 'dummy', 'value')
	
	return sphere

def generateHollowSphere(radius, dx):
	"""Generate a Wave representing a hollow sphere.
	
	This function uses L{DataStructures.generateWaveStartStop} to make
	a new Wave object with the given discretization and an extent
	equalling 2 * (radius + dx). The Wave contains one dataset named
	'value' and this is zero except on a thin region of thickness
	2 * dx on the conical shell of the given radius.
	
	@param radius: The radius of the sphere to generate in meters. Can
	be one single number for all dimensions or three numbers, one for
	each dimension.
	@type radius: Float
	
	@param dx: The discretization step of the Wave in meters.
	@type dx: Float or list of Floats
	
	@return: A 3D Wave object representing a hollow sphere.
	@rtype: L{DataStructures.Wave}"""
	
	dx = N.array(dx)
	sphere = Wave.generateWaveStartStop( \
		-(radius + dx) * N.ones(3), (radius + dx) * N.ones(3), dx, \
		'straight')

	x, y, z = Wave.waveGetCoordinates(sphere)
	r = (x ** 2) + (y ** 2) + (z ** 2)
	sphere.data = N.where( \
		(r <= radius ** 2) & (r > (radius - (2 * dx.max())) ** 2), \
		1, 0)[N.newaxis]

	Wave.waveChangeDataLabel(sphere, 'dummy', 'value')

	return sphere

def mieCoefficients(x, m, maximumOrder):
	"""Find Mie coefficients a and b.
	
	This function finds the Mie scattering coefficients a and b up to
	the given maximumOrder for the size parameters x and relative index
	m.
	
	The function uses a recursive algorithm that does not need any
	special function like Bessel functions. 
	
	@param x: Size parameters, 2 * pi * nMedium * rParticle / lambda
	@type x: Numpy array of floats
	
	@param m: Relative refractive index, nParticle / nMedium
	@type m: Float
	
	@param maximumOrder: The coefficients are computed for orders
	1..maximumOrder (included).
	@type maximumOrder: positive Integer
	
	@return: (orders, a, b), the arrays a and b have the shape
	(maximumOrder, len(x)).
	@rtype: (1D-N.array, 2D-N.array, 2D-N.array)"""
	#m = N.real(m) - 1j * N.imag(m)
	#m2 = N.abs(m) ** 2
	y = m * x
	y2 = (N.abs(m) * x) ** 2
	
	Rx0 = N.cos(x)
	Rx1 = N.sin(x)
	Ry0  = N.cos(y)
	Ry1 = N.sin(y)
	X0 = -N.sin(x)
	X1 = N.cos(x)
	
	a = N.zeros((maximumOrder, len(x)), dtype = complex)
	b = a.copy()
	orders = N.arange(1, maximumOrder + 1)
	for j in orders:
		(Rx0, Rx1) = (Rx1, (2 * j - 1) * (Rx1 / x) - Rx0)
		yR = Ry1 * y.conj()
		(Ry0, Ry1) = (Ry1, ((2 * j - 1) / y2 * yR) - Ry0)
		(X0, X1) = (X1, (2 * j - 1) * X1 / x - X0)
	
		dRx = -j * Rx1 / x + Rx0
		ydR = Ry1 * y.conj()
		dRy = -j / y2 * ydR + Ry0
		dX = -j * X1 / x + X0
	
		mR = m * Ry1
		L1 = dRy * Rx1 - mR * dRx
		L2 = dRy * (Rx1 + 1.0j * X1) - mR * (dRx + 1.0j * dX)
		a[j - 1] = L1 / L2

		mdR = m * dRy
		L3 = mdR * Rx1 - Ry1 * dRx
		L4 = mdR * (Rx1 + 1.0j * X1) - Ry1 * (dRx + 1.0j * dX)
		b[j - 1] = L3 / L4

	return (orders, a, b)

def miePiTau(theta, maximumOrder):
	"""Find the angle dependant functions pi and tau for scattering.
	
	This function finds pi and tau by recursion.
	See Bohren, Huffman, p. 95
	
	@param theta: The angles at which pi and tau shall be found, in
	radians.
	@type theta: Numpy array of Floats
	
	@param maximumOrder: The maximum order n up to which pi and tau
	shall be computed.
	@type maximumOrder: Integer > 1
	
	@return: (orders, pi, tau), where orders contains the orders for
	which pi and tau were computed. pi and tau have a shape of
	(n, len(theta)).
	@rtype: (1D-N.array, 2D-N.array, 2D-N.array)"""
	
	# need to start at zero for recursion:
	orders = N.arange(0, maximumOrder + 1)
	pi = N.zeros((len(orders), len(theta)), dtype = float)
	tau = N.zeros_like(pi)

	mu = N.cos(theta)
	pi[1] = 1
	tau[1] = mu

	for n in orders[2:]:
		c1 = (2 * n - 1) * mu * pi[n - 1]
		c2 = n * pi[n - 2] 
		pi[n] = (c1 - c2) / (n - 1)
		tau[n] = n * mu * pi[n] - (n + 1) * pi[n - 1]

	return (orders[1:], pi[1:], tau[1:])

def mieSizeParameter(nMedium, radius, lamb):
	"""Find the size parameter x for Mie calculations.
	
	This function finds x = 2 * N.pi * nMedium * radius / lambda.
	
	@param nMedium: The refractive index of the medium.
	@type nMedium: Float or Complex
	
	@param radius: The radius of the particle in meters.
	@type radius: Numpy.array of Floats
	
	@param lamb: The wavelength in meters
	@type lamb: Float
	
	@return: The size parameter x
	@rtype: Numpy.array of Floats"""
	x = 2 * N.pi * nMedium * radius / lamb
	return x

def mieRelativeRefractiveIndex(nParticle, nMedium):
	"""Find the relative refractive index for Mie calculations.
	
	@param nParticle: refractive index of the particle
	@type nParticle: Complex
	
	@param nMedium: The refractive index of the medium.
	@type nMedium: Float or Complex
	
	@return: The relative refractive index m = nParticle / nMedium.
	@rtype: Complex"""
	m = nParticle / nMedium
	return m

def mieQsca(orders, a, b, x):
	"""Find the scattering efficiency from Mie coefficients.
	
	This function finds Q_sca from the given Mie coefficients a and b.
	The coefficient parameters are 2D-arrays with one dimension for
	the order and the other for arbitrary different particles where the
	number of different particles is n.
	
	@param orders: The orders of the given coefficients.
	@type orders: Numpy.array of positive Integers
	
	@param a: Mie coefficients a, shape: (len(orders), n)
	@type a: 2D-Numpy.array of Complex
	
	@param b: Mie coefficients b, shape: (len(orders), n)
	@type a: 2D-Numpy.array of Complex
	
	@param x: The size parameter
	x = x = 2 * N.pi * nMedium * radius / lambda, len(x) = n
	@type x: Numpy array of Complex
	
	@return: Q_sca = (2 * orders + 1) * Sum(|a|**2 + |b|**2)
	@rtype: Numpy:array of Floats"""
	sumAB =  (N.abs(a) ** 2) + (N.abs(b) ** 2)
	qSca = ((2 * orders + 1)[:, N.newaxis] * sumAB).sum(0)
	qSca = qSca * 2 / (x ** 2)
	return qSca

def mieQext(orders, a, b, x):
	"""Find the extinction efficiency from Mie coefficients.
	
	This function finds Q_ext from the given Mie coefficients a and b.
	The coefficient parameters are 2D-arrays with one dimension for
	the order and the other for arbitrary different particles where the
	number of different particles is n.
	
	@param orders: The orders of the given coefficients.
	@type orders: Numpy.array of positive Integers
	
	@param a: Mie coefficients a, shape: (len(orders), n)
	@type a: 2D-Numpy.array of Complex
	
	@param b: Mie coefficients b, shape: (len(orders), n)
	@type a: 2D-Numpy.array of Complex
	
	@param x: The size parameter
	x = x = 2 * N.pi * nMedium * radius / lambda, len(x) = n
	@type x: Numpy array of Complex
	
	@return: Q_ext = (2 * orders + 1) * Sum(real(a) + real(b))
	@rtype: Numpy:array of Floats"""
	sumAB = N.real(a) + N.real(b)
	qExt = ((2*orders + 1)[:, N.newaxis] * sumAB).sum(0)
	qExt = qExt * 2 / (x ** 2)
	return qExt

def mieCsca(orders, a, b, lamb, nMedium):
	sumAB =  (N.abs(a) ** 2) + (N.abs(b) ** 2)
	cSca = ((2 * orders + 1)[:, N.newaxis] * sumAB).sum(0)
	cSca = cSca * ((lamb / nMedium) ** 2) / (2 * N.pi) 
	return cSca

def mieScatteringCoefficients(a, b, theta, maximumOrder):
	(orders, pi, tau) = miePiTau(theta, maximumOrder)
	s1 = N.zeros((len(a[0]), len(theta)), complex)
	s2 = N.zeros_like(s1)
	for n in orders:
		n = float(n)
		factor = ((2 * n) + 1) / (n * (n + 1))
		s1 += factor * (N.outer(a[n - 1], pi[n - 1]) + N.outer(b[n - 1], tau[n - 1]))
		s2 += factor * (N.outer(a[n - 1], tau[n - 1]) + N.outer(b[n - 1], pi[n - 1]))
	return (orders, s1, s2)

def mieStokesCoefficients(s1, s2):
	s11 = 0.5 * (N.abs(s1) ** 2 + N.abs(s2) ** 2)
	s12 = 0.5 * (N.abs(s2) ** 2 - N.abs(s1) ** 2)
	s33 = 0.5 * (s2.conj() * s1 + s2 * s1.conj())
	s34 = 0.5j * (s1 * s2.conj() - s2 * s1.conj())
	
	return(s11, s12, s33, s34)

def spherical_jn(n, rho):
	"""Spherical besselfunction j_n, order n.
	
	This function computes N.sqrt(N.pi / (2 * rho)) * jv(n + 0.5, rho).
	In contrast to scipy.special.sph_jn, numpy arrays can be passed for
	x. The NaN at the origin is removed using sph_jn for this special
	point.
	
	@param n: order of the spherical bessel function
	@type n: Integer
	
	@param rho: Arguments to the bessel function
	@type rho: numpy array
	
	@return: The values of the spherical bessel function at the given
	rho coordinates.
	@rtype: Numpy array, same shape as rho"""
	
	values = N.sqrt(N.pi / (2 * rho)) * special.jv(n+0.5, rho)
	values[rho == 0.0] = special.sph_jn(n, 0.0)[0][n]
	return values

def spherical_yn(n, rho):
	values = N.sqrt(N.pi / (2 * rho)) * special.yv(n+0.5, rho)
	values[rho == 0.0] = special.sph_yn(n, 0.0)[0][n]
	return values

def polarizationFunction(kx, ky, kn):
	"""Find polarization weights for x polarized light.
	
	This function finds the weights for the x, y and z polarization for
	a high NA-lens.
	
	@param kx:	Wavenumber coordinate in x-direction (per meter).
	@type kx:	numpy array, same dimensions as ky (n,m)
	
	@param ky:	Wavenumber coordinate in y-direction (per meter).
	@type ky:	numpy array, same dimensions as kx (n,m)
	
	@param kn:	Wavenumber, 2 * pi * n / lambda
	@type kn:	Float
	
	@return:	px, py and pz in a numpy array
	@rtype:	numpy array, shape = (3, n, m)"""
	kPerp = N.sqrt(kx ** 2 + ky ** 2)
	kz = N.sqrt(kn ** 2 - kx ** 2 - ky **2)
	px = N.where((kx == 0) * (ky == 0), 1.0, (((kx ** 2) * kz / kn) +ky ** 2) / (kPerp ** 2))
	py = N.where((kx == 0) * (ky == 0), 0.0, - kx * ky * (1.0 -(kz / kn)) / (kPerp ** 2))
	# must the following be negative?
	pz = kx / kn
	
	return N.array((px, py, pz))

def generalizedAperture(n, lamb, sinAlpha, E0, transmission = None, \
	apodisation = None):
	"""Generate a L{Wave} that represents a generalized aperture.
	
	This function works for air only. It finds the spectrum of the
	focal distribution of the light in a high NA-lense.
	
	@param n:	number of discretization steps in each dimension
	@type n:	Integer
	
	@param lamb:	wavelength (meters)
	@type lamb:	Float
	
	@param sinAlpha:	The sine of the acceptance angle of the lense.
	@type sinAlpha:	Float
	
	@param E0:	Amplitude of the incident light
	@type E0:	Float"""
	k0 = 2 * N.pi / lamb
	
	# use a five-fold oversampling:
	kMax = 5 * k0 * sinAlpha
	
	dk = kMax / (n / 2)
	
	data = E0 * N.ones((3, n, n), dtype = N.complex128)
	aperture = Wave.Wave(data, ['Ex', 'Ey', 'Ez'], [-kMax, -kMax], [dk, dk], ['kx', 'ky'])
	
	(kx, ky) = Wave.waveGetCoordinates(aperture)
	kx3 = N.repeat(kx[N.newaxis], 3, 0)
	ky3 = N.repeat(ky[N.newaxis], 3, 0)
	
	if transmission:
		aperture.data *= transmission(kx3, ky3, k0)
	
	if apodisation:
		aperture.data *= apodisation(kx3, ky3, k0)
	
	aperture.data *= polarizationFunction(kx, ky, k0)
	
	aperture.data = N.where(N.sqrt(kx3 ** 2 + ky3 ** 2) < k0 * sinAlpha, aperture.data, 0)
	
	return aperture

def getIntensity(field):
	intensity = Wave.waveApply(field, lambda E : N.abs(E) ** 2)
	return intensity