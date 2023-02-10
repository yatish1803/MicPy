#***** Theory.py *****

"""This file contains classes for theoretical computations. There are
fourier optics algorithms as well as some image processing tools and
other physical formulas."""

# python libraries:
import numpy as N
import pylab as P
from matplotlib.mlab import psd
from scipy import optimize as O
from scipy.ndimage import maximum_position, minimum_position
import scipy.special as special
import scipy.signal as signal
import ctypes as C

# MicPy imports:
import Utilities, DataStructures, Settings
from DataStructures import Wave

import MicroscopyPython as M

Constants = {
	'eps_0' : 8.854e-12,
	'eps_aq' : 80.1,
	'e_charge' : 1.602e-19,
	'c_light' : 2.998e8,
	
	'k_b' : 1.381e-23,
	'N_A' : 6.022e23,
	'eta_aq' : 0.891e-3}

def debyeLength(eps_r, T, I):
	"""This function returns the Debye length in meters.
	
	@param eps_r: relative permitivity
	@type eps_r: Float
	
	@param T: absolute temperature
	@type T: Float
	
	@param I: ionic strength in mol / m^3
	@type I: Float
	
	@return: The Debye length in meters
	@rtype: Float"""
	
	res = Constants['eps_0'] * eps_r * Constants['k_b'] * T
	res /= 2 * Constants['N_A'] * (Constants['e_charge'] ** 2) * I
	return N.sqrt(res)

def vanDerWaalsPotential(type, dlist, hamaker, \
	radius1 = 0, radius2 = 0):
	"""Find the van-der-Waals potential between two surfaces.
	
	The potential is evaluated for the separations in dlist.
	Depending on the type, different formulae are used. Currently
	only 'sphere-surface' is implemented. The hamaker constant
	has to be in joule, all other dimensions in meters.
	
	@param type: geometry type, currently only 'sphere-surface' is
	available.
	@type type: String
	
	@param dlist: List of the separations in meters.
	@type dlist: N.array of floats
	
	@param hamaker: The Hamaker constant in Joule.
	@type hamaker:	Float
	
	@param radius1: The radius of the (first) sphere in meters.
	@type radius1: Float
	
	@param radius2: The radius of the second sphere in meters.
	@type radius2: Float
	
	@return: A list of potential values in Joule.
	@rtype: N.array"""
	
	if type == 'sphere-surface':
		return - hamaker * radius1 / (6 * dlist)
	else:
		raise NotImplementedError

def electrostaticSurfacePotential(dlist, es0, debyeLength):
	"""Find the potential between two charged surfaces.
	
	The potential is evaluated for the separations in dlist. The
	potential is assumed to be exponential, starting at es0 (in
	joule) for d = 0. All other dimensions in meters."""
	return es0 * N.exp(- dlist / debyeLength)

def electrostaticSurfaceForce(distance, es0, debyeLength):
	"""Find the force between two charged surfaces.
	
	distance: distance between the surfaces in meters
	es0: value of the potential at separation 0
	debyeLength: in meters"""
	return (es0 / debyeLength) * N.exp(- distance / debyeLength)

def stokesDrag(eta, radius):
	"""Find the viscous drag for a sphere.
	
	The viscous drag of a sphere depends on the radius of the
	sphere and the viscositiy (eta) of the surrounding fluid."""
	return 6 * N.pi * eta * radius

def scatterForce(intensity, refractiveIndex, \
	pressureEfficiency, radius):
	"""Find the scatter force on a spherical partical.
	
	The scatter force depends on the intensity of the light in 
	watt / m^2, the refractive index of the surrounding medium,
	the pressure efficiency Q_pr, and the radius of the particle
	in meters."""
	return intensity * refractiveIndex * pressureEfficiency * \
		(radius ** 2) * N.pi / Constants['c_light']

def gaussian(height, center_x, center_y, width_x, width_y):
	"""Returns a gaussian function with the given parameters"""
	width_x = float(width_x)
	width_y = float(width_y)
	return lambda x,y: height*N.exp( \
	  -(((center_x-x)/width_x)**2+((center_y-y)/width_y)**2)/2)
	
def gaussianMoments(data):
	"""Returns (height, x, y, width_x, width_y)
	the gaussian parameters of a 2D distribution by calculating its
	moments """
	total = data.sum()
	X, Y = N.indices(data.shape)
	x = (X*data).sum()/total
	y = (Y*data).sum()/total
	col = data[:, int(y)]
	width_x = N.sqrt(N.abs((N.arange(col.size)-y)**2*col).sum()/col.sum())
	row = data[int(x), :]
	width_y = N.sqrt(N.abs((N.arange(row.size)-x)**2*row).sum()/row.sum())
	height = data.max()
	return height, x, y, width_x, width_y

def gaussianFit2D(data, params=None):
	"""Fits a 2D gaussian to data (numpy array). The code, including 
	the two functions above, was found in the scipy cookbook 
	(http://www.scipy.org/Cookbook/FittingData#head-11870c917b101bb0d4b
	34900a0da1b7deb613bf7)
	
	@param data: the 2D data to fit
	@type data: 2D numpy array
	
	@param params: (height, x, y, width_x, width_y)
	@type params: any 1D iterable object with 5 entries
	
	@return: (height, x, y, width_x, width_y), success(1 = successful)
	@rtype: numpy array, integer"""
	if params == None:
		params = gaussianMoments(data)
	errorfunction = lambda p: N.ravel(gaussian(*p)(*N.indices(data.shape)) - \
								data)
	p, success = O.leastsq(errorfunction, params)
	return p, success

def exponential(ks,x):
	"""Find the values of the exponential function.
	the exponential function is given with x and y offset.
	
	@type ks[0]: Float
	@type ks[1]: Float
	@type ks[2]: Float
	
	@param x's: x in whatever
	@type x's: Numpy array

	@return: ks[0] + ks[1] * Exp[-t/ks[2]]
	@rtype: Numpy array, same shape as freqs"""
	return ks[0] + ks[1] * N.exp(-x/ks[2])


def exponentialFit(xValues, yValues, startValues=[]):

	""" Calculates the Fit for a given Dataset.

	This function uses scipy.optimize.leastsq to find the parameters of
	a exponential function that fits best to the given data. 
	@param data: The fitdata to be fit. Can have multiple data
	sets. Every data set is fitted on its own.


	@param startValues: The start values for the optimization
	algorithm. For every data set in fitData, there has to be a list
	of three starting parameters. If the startValues list is empty 
	startValues from the dataset itself will be taken.
	@type startPoints: List of floats

	@return: (inverseTauList,fitKsList)fitKsList
	contains the optimum parameters for each fit. InverseTauList 
	contains directly the factor gamma/kappa.
	@rtype: (List of lists of floats, List of lists of floats)"""

	"""assert len(xValues) == len(yValues)"""

	if startValues == []:
		"""2e-3 = initial guess for standard autocorrelation time"""
		startValues = [0.0, yValues[0],2e-3]

	def errorFunction(ks, xValues, yValues):
		return  yValues - exponential(ks, xValues)

	""" ks_final value of optimal least square value"""
	"""xopt best value of x found"""
	ksFinal, xopt = O.leastsq(errorFunction, startValues, args=(xValues, yValues))
	tau = ksFinal[2]
	
	if (startValues[0]==ksFinal[0] or startValues[1]==ksFinal[1] or startValues[2]==ksFinal[2]):
		print "Please check the Fit maybe it did not work out because of at least one bad initial guesses"
	
	return tau,ksFinal

def lorentz(k0, k1, k2, k3, freqs):
	"""Find the values of the lorentzian function.
	
	@type k0: Float
	@type k1: Float
	@type k2: Float
	@type k3: Float
	
	@param freqs: Frequencies in Hz
	@type freqs: Numpy array
	
	@return: k0 + k1 / ((freqs + k2) ** 2 + k3)
	@rtype: Numpy array, same shape as freqs"""
	return k0 + k1 / ((freqs + k2) ** 2 + k3)

def lorentzFit(spectrum, startPoints, fourParams = False, \
	weights = None, liveFitting = False):
	"""Fit a lorentzian function to the given spectrum.
	
	This function uses scipy.optimize.fmin to find the parameters of
	a lorentz function that fits best to the given spectral data. See
	L{lorentz}.
	
	@param spectrum: The spectrum to be fit. Can have multiple data
	sets. Every data set is fitted on its own.
	@type spectrum: L{DataStructures.Wave}, 1 dimensional
	
	@param startPoints: The start points for the optimization
	algorithm. For every data set in spectrum, there has to be a list
	of starting parameters. Depending on fourParams, two or four
	parameters are required each. They correspond to (k1, k3) for a two
	parameter fit and (k0, k1, k2, k3) for a four parameter fit (see
	L{lorentz}).
	@type startPoints: List of lists of floats
	
	@param fourParams: Decides if a two parameters lorentz function is
	used (amplitude + corner frequency) or a four parameters fit is
	performed. See L{lorentz}. In the case of a two parameters fit,
	k0 = k2 = 0.
	@type fourParams: Bool
	
	@param liveFitting: If set to True, every iteration will be
	plotted, so that fitting performance can be seen.
	@type liveFitting: Bool
	
	@return: (fit, fitParams), fit is a L{DataStructures.Wave} object
	that contains the same number of data sets as spectrum. fitParams
	contains the optimum parameters for each fit.
	@rtype: (L{DataStructures.Wave}, List of lists of floats)"""
	assert len(startPoints) == len(spectrum.dataLabels)
	
	if liveFitting:
		P.figure()
	
	if weights == None:
		weights = N.ones(spectrum.shape[0])
	
	if fourParams:
		raise NotImplementedError
	else:
		# two parameter fit:
		def errorFunction(params, frequencies, values):
			theory = lorentz(0, params[0], 0, params[1], frequencies)
			if liveFitting:
				P.loglog(frequencies, theory)
				M.getApp().eventYield()
			
			error = weights * (values - theory)
			error = (error ** 2).sum()
			if params[0] < 0 or params[1] < 0:
				error += 1000
			return error
	
	fitData = N.zeros_like(spectrum.data)
	fitParamsList = []
	
	numberOfDataSets = len(spectrum.dataLabels)
	for ch in range(numberOfDataSets):
		freqs = DataStructures.waveGetCoordinates(spectrum)[0]
		values, label = DataStructures.waveGetData(spectrum, ch)
		
		if liveFitting:
			P.subplot(numberOfDataSets, 1, ch + 1)
			P.loglog(freqs, values, '.')
		
		fitParams = O.fmin(errorFunction, startPoints[ch], \
			args = [freqs, values], maxiter = 200, disp = 0)
		
		if fourParams:
			raise NotImplementedError
		else:
			fitData[ch] = lorentz(0, fitParams[0], 0, fitParams[1], freqs)
		
		fitParamsList.append(fitParams)
	
	fit = Wave(fitData, spectrum.dataLabels, spectrum.x0, \
		spectrum.dx, spectrum.coordinateLabels)
	
	return (fit, N.array(fitParamsList))

def lorentzDeltaFit(spectrum, startParams, deltaFrequency):
	"""Fit a PSD with at lorentzian and a delta peak.
	
	This function performs a two-parameters lorentz-fit to the given
	spectra with the given deltaFrequency excluded from the fit.
	
	@param spectrum: Power spectral density.
	@type spectrum: 1D-L{DataStructures.Wave}
	
	@param startParams: The start points for the optimization
	algorithm. For every data set in spectrum, there has to be a list
	of starting parameters. Since a two-parameters fit is performed,
	These correspond to (k1, k3) in L{lorentz}.
	@type startPoints: List of lists of floats
	
	@param deltaFrequency: The frequency to exclude from the lorentz
	fit in Hertz.
	@type deltaFrequency: Float
	
	@return: (fit, params, deltaPower), where fit is a
	L{DataStructures.Wave} that contains the spectra resulting from a
	lorentz function with the optimized parameters, params are the
	found parameters and deltaPower is the power at the given
	deltaFrequency with the lorentz-background subtracted.
	@rtype: (L{DataStructures.Wave}, 2D-N.array, 1D-N.array)"""
	
	weights = N.ones(spectrum.shape[0])
	freqIndex = \
	  N.round((deltaFrequency - spectrum.x0[0]) / spectrum.dx[0])
	weights[freqIndex] = 0.0
	
	fit, params = lorentzFit(spectrum, startParams, weights = weights)
	
	baseValues = fit.data[:, freqIndex]
	deltaPower = \
	  (spectrum.data[:, freqIndex] - baseValues) * spectrum.dx[0]
	
	return fit, params, deltaPower

def gamma(temperature, radius):
	"""Returns the viscosity for given temperature and radius of a 
	spherical particle"""
	
	A = 2.414E-5 
	B = 247.8 
	C = 140
	n = A*10**(B/(temperature-C))
	gamma = 6*N.pi*radius*n

	return gamma
	
def sensitivity(gamma, temperature, stds, taus):
	""" Returns the Sensitivities"""

	gammas = N.ones(len(stds))*gamma
	sensitivities = 1/(2*stds/P.sqrt(1.381e-23*temperature*taus/gammas))
	return sensitivities

def findStiffness(cornerFrequencies, gammas):
	"""Find the trap stiffness.
	
	This function can be used to find the stiffness of an optical trap
	given the corner frequency of the brownian motion of a trapped
	particle and the viscous drag gamma of the particle. Use 
	L{lorentzFit} to find the cornerFrequencies of a measured spectrum.
	The method relies on a linear Langevin equation as an appropriate
	model for the particle motion.
	
	@param cornerFrequencies: corner frequencies of spectral response
	of a particle in the trap. Use one entry for each dimension, Hertz
	@type cornerFrequencies: Numpy array
	
	@param gammas: The viscous drag of the trapped particle, one entry
	for each dimension, Newton * Second / Meter. If a single number is
	passed, it is used for all dimensions.
	@type gammas: Numpy array or Float
	
	@return: cornerFrequencies * 2 * N.pi * gammas, stiffness in 
	Newton / Meter.
	@rtype: Numpy array"""
	return cornerFrequencies * 2 * N.pi * gammas

def langevinCalibration(fluctuations, selection, nFFT, gammas, \
	temperature, bins, zChannel, liveFitting = False, \
	maxFrequency = 1e6):
	"""
	@param selection: Selects which channels of the fluctuation data
	is used for calibration. The given gammas have to correspond to
	this list. Can be set to None to select all channels.
	@type selection: List of Strings and Integers"""
	
	if selection == None:
		selection = range(len(fluctuations.dataLabels))
	
	if N.isscalar(gammas):
		gammas = N.ones(len(selection)) * gammas
	
	spectra = wavePsd(fluctuations, nFFT, selection, \
		detrend = P.detrend_linear)
	spectra = DataStructures.waveSlice(spectra, 0, stop = maxFrequency)
	
	startValues = []
	for dim in range(len(selection)):
		data, label = DataStructures.waveGetData(spectra, dim)
		max = data.max()
		f0Index = N.where(data < (max * 0.5), \
			0, N.arange(len(data))).max()
		f0 = DataStructures.waveGetCoordinates(spectra)[0, f0Index]
		k3 = f0 ** 2
		k1 = max * k3
		
		startValues.append([k1, k3])
	
	fit, params = lorentzFit(spectra, startValues, \
		liveFitting = liveFitting)
	
	cornerFrequencies = N.sqrt(params[:, 1])
	
	stiffnesses = findStiffness(cornerFrequencies, gammas)
	
	histograms = []
	potentials = []
	potentialFits = []
	sensitivities = []

	for index in range(len(selection)):
		histogram = waveHistogram(fluctuations, \
			[selection[index]], bins = bins)
		histograms.append(histogram)
		potential, potentialFit, sensitivity = findSensitivity( \
			histogram, stiffnesses[index], temperature)
		potentials.append(potential)
		potentialFits.append(potentialFit)
		sensitivities.append(sensitivity)
	
	stiffnessRatio = stiffnesses / stiffnesses[zChannel]
	
	return {
		'spectrum' : spectra,
		'startValues' : N.array(startValues),
		'spectrumFit' : fit,
		'spectrumFitParameters' : params,
		'cornerFrequency' : cornerFrequencies,
		'stiffness' : stiffnesses,
		'stiffnessRatio' : stiffnessRatio,
		'histogram' : histograms, 
		'potential' : potentials,
		'potentialFit' : potentialFits,
		'sensitivity' : N.array(sensitivities)}

def findSensitivity(histogram, stiffness, temperature):
	"""Find the sensitivity of an detection system.
	
	This function finds a potential from the histogram with the help
	of the equipartition theorem. Then it fits a parabola to the
	potential. From the square coefficient of the fit and the given
	stiffness the sensitivity is found.
	
	@param histogram: A histogram of measured voltages. Use
	L{waveHistogram} to generate one.
	@type histogram: L{DataStructures.Wave}
	
	@param stiffness: stiffness of the trap, Newton / meter
	@type stiffness: Float
	
	@param temperature: Temperature in Kelvin
	@type temperature: Float
	
	@return: (potential, potentialFit, sensitivity), The potential and
	the fit are over voltage values, not position values. The
	sensitivity is in Volt / Meter.
	@rtype: (L{DataStructures.Wave}, L{DataStructures.Wave}, Float)"""
	assert histogram.nDims == 1, "Need 1d-histogram!"
	
	potential = DataStructures.waveApply(histogram, lambda hist: \
		-Constants['k_b'] * temperature * N.log(hist))
	
	voltages = DataStructures.waveGetCoordinates(potential).ravel()
	energies, label = DataStructures.waveGetData(potential, 0)
	
	# exclude those points where the histogram was zero from the fit:
	select = (energies != N.inf)
	trueVoltages = voltages[select]
	trueEnergies = energies[select]
	
	fitParams = N.polyfit(trueVoltages, trueEnergies, 2)
	
	fitData = N.polyval(fitParams, voltages)[N.newaxis]
	potentialFit = Wave(fitData, ['potential fit'], potential.x0,
		potential.dx, potential.coordinateLabels)
	
	sensitivity = N.sqrt(stiffness / (fitParams[0] * 2))
	
	return potential, potentialFit, sensitivity

def findUsableDetectionRegion(wave):
	"""Finds maximum and minimum positions in a detector response wave.
	
	This function iterates over all dimensions in the given wave. It is
	assumed that the i-th dataset is the signal for the i-th dimension.
	The maximum and minimum position for each dataset are found and
	returned for the corresponding dimension.
	
	@param wave: A detector scan, must have at least as many datasets
	as dimensions.
	@type wave: L{DataStructures.Wave}
	
	@return: [[xmin, xmax], [ymin, ymax], ...]
	@rtype: N.array"""
	region = []
	for dim in range(wave.nDims):
		max = waveFindExtremum(wave, dim, 'maximum')[dim]
		min = waveFindExtremum(wave, dim, 'minimum')[dim]
		region.append((max, min))
	return N.array(region)

def maskUsableDetectionRegion(signal):
	"""Generate a wave that is a mask for the given signal.
	
	This function generates a new Wave with the same dimensions as the
	given signal. The wave contains only one dataset that is everywhere
	1.0 where the given signal is usable and 0.0 otherwise (see
	L{findUsableDetectionRegion}).
	
	@param signal: A detector scan, must have at least as many datasets
	as dimensions.
	@type signal: L{DataStructures.Wave}
	
	@return: A mask that can be used to cut out the usable detection
	region.
	@rtype: L{DataStructures.Wave}"""
	
	coords = DataStructures.waveGetCoordinates(signal)

	region = findUsableDetectionRegion(signal)
	center = region.mean(1)
	radius = 0.5 * (region[:, 1] - region[:,0])

	for dim in range(len(coords)):
		coords[dim] = ((coords[dim] - center[dim]) / radius[dim]) ** 2
	
	mask = coords.sum(0)
	mask= N.expand_dims(mask, 0)
	mask = N.where(mask <= 1, 1.0, 0.0)
	
	return Wave(mask, ['mask'], signal.x0, signal.dx, \
	  signal.coordinateLabels, copy = False)

def generateModelDetectorResponse(signal, dimension, center, width, \
   amplitude, offset, mask = None):
	"""Evaluate a model function for a PFM-detector response.
	
	This function evaluates the model function
	os - 2 * A * (x_i) * 
	exp(((x_0 - c_0) / w_0) ** 2 + ((x_1 - c_1) / w_1) ** 2 + ...)
	at the coordinates defined by the given signal. The result is a
	model for the detector response in the given dimension, which is
	used for x_i in the above equation.
	
	If a mask is given, the model function is only evaluated at the
	points where mask is different from 0.
	
	@param signal: The signal response to find a model for. Is only
	used to define the coordinates.
	@type signal: L{DataStructures.Wave}
	
	@param dimension: The dimension to find the model for.
	@type dimension: Integer
	
	@param center: The model param center: [c_0, c_1, ..]
	@type params: Numpy-array
	
	@param width: The model param width: [w_1, w_2, ...]
	
	@param amplitude: The scalar model param amplitude: A
	@type amplitude: float
	
	@param offset: The offset that is added to the model: os
	@type offset: float
	
	@param mask: A mask that restricts evaluation to a certain region.
	See L{maskUsableDetectionRegion}.
	@type mask: L{DataStructures.Wave}
	
	@return: The values of the model function.
	@rtype: L{DataStructures.Wave}"""
	coords = DataStructures.waveGetCoordinates(signal)
	
	if mask == None:
		mask = N.ones_like(coords[0])
	else:
		mask = mask.data[0]
	model = N.zeros_like(coords[0])

	for i in range(len(coords)):
		normalizedCoords = (coords[i] - center[i]) / width[i]
		model += normalizedCoords ** 2
		if i == dimension:
			factor = -2 * amplitude * normalizedCoords / width[i]

	model = N.where(mask != 0, offset + factor * N.exp(-model), 0)

	model = N.expand_dims(model, 0)
	return Wave(model, ['model_' + repr(dimension)], signal.x0, \
	 signal.dx, signal.coordinateLabels, copy = False)

def findDetectorModelParams(signal, dimension):
	"""Find model params for detector signal analytically.
	
	This function finds parameters for the model described in
	L{generateModelDetectorResponse} from the given signal by
	analytic computation (no fit is performed). These results can be
	used as a starting point for a fit.
	
	@param signal: Detector response, needs to have the signals for
	dimensions 0, 1, ... in datasets 0, 1, ...
	@type signal: L{DataStructures.Wave}
	
	@param dimension: The dimension to find the parameters for.
	@type dimension: Integer
	
	@return: ([x0, y0, ..], [wx, wy, ...], amplitude, offset)
	@rtype: nested list of floats"""
	
	region = findUsableDetectionRegion(signal)
	high, low = region.max(1), region.min(1)
	center = (high + low) / 2
	width = N.sqrt(2) * (high - center)

	data = DataStructures.waveGetData(signal, dimension)[0]
	high, low = data.max(), data.min()
	highPos = maximum_position(data)
	lowPos = minimum_position(data)
	sign = N.sign(lowPos[dimension] - highPos[dimension])
	sign *= N.sign(signal.dx[dimension])
	height = high - low
	amplitude = sign * N.sqrt(N.e / 2) * width[dimension] * (height/2)
	offset = (high + low) / 2

	return(center, width, amplitude, offset)

def fitDetectorResponse(signal, dimension, mask = None, \
   fmin = O.fmin):
	"""Fit a model function to the given detector signal.
	
	This function uses L{findDetectorModelParams} to find good starting
	values for the model described in L{generateModelDetectorResponse}
	and then uses scipy.optimize.fmin to fit the model to the given
	data.
	
	@param signal: Detector response, needs to have the signals for
	dimensions 0, 1, ... in datasets 0, 1, ...
	@type signal: L{DataStructures.Wave}
	
	@param dimension: The dimension to fit.
	@type dimension: Integer
	
	@param mask: A mask that is used as weights. The error during
	fitting is multiplied with the mask.data[0] for every optimization
	step. Needs to have the same dimension as signal. If None is
	passed, Ones are used.
	@type mask: L{DataStructures.Wave}
	
	@return: {
		'fit' : result of the model function with the optimized
		parameters.
		'parameters' : optimized parameters, 
		[[[wx, x0],[wy, y0], ...], amplitude, offset]
		'errors' : The list of error values during optimization}
	@rtype: dictionary"""

	center, width, amplitude, offset = \
		findDetectorModelParams(signal, dimension)
	
	x0 = N.hstack((center.ravel(), width.ravel(), amplitude, offset))
	values = DataStructures.waveGetData(signal, dimension)[0]
	
	errors = []
	
	def xToParams(x):
		center = x0[:3] + x0[3:6] * x[:3]
		width = x0[3:6] * x[3:6]
		amplitude = x0[6] * x[6]
		offset = x0[7] + x[7]
		return (center, width, amplitude, offset)

	def errorFunction(x):
		center, width, amplitude, offset = xToParams(x)
		
		model = generateModelDetectorResponse( \
			signal, dimension, center, width, amplitude, offset, mask)
		
		error = ((values - model.data[0]) ** 2)
		if mask != None:
			error *= mask.data[0]
		
		error = error.sum()
		errors.append(error)
		return error

	fit = fmin(errorFunction, x0 = N.array([0.0, 0.0, 0.0, 1.0, 1.0, 1.0, 1.0, 0.0]))
	
	center, width, amplitude, offset = xToParams(fit)

	model = generateModelDetectorResponse( \
		signal, dimension, center, width, amplitude, offset)
	
	return {
		'model' : model, \
		'parameters' : [center, width, amplitude, offset], \
		'errors' : N.array(errors)}

def fitDetectorResponseGlobally(signal, \
	parameterStructure, mask = None, fmin = O.fmin):

	nParams = parameterStructure.max() + 1
	structure = parameterStructure.ravel()
	for i in range(nParams):
		assert i in structure

	# find x0:
	x0 = N.zeros(nParams)
	x0s = []
	x0s_normalized = []
	for dim in range(3):
		center, width, amp, os = findDetectorModelParams(signal, dim)
		x0s.append(N.hstack((center, width, amp, os)))
		x0s_normalized.append(N.array((0, 0, 0, 1, 1, 1, 1, 0)))
	
	x0s = N.array(x0s)
	x0s_normalized = N.array(x0s_normalized).ravel()
	
	for i in range(nParams):
		x0[i] = x0s_normalized[structure == i].mean()
	
	# make sure that no different types are mixed:
	assert (x0 == x0.round()).all()
	
	def xToParams(x, dimension):
		data = x[parameterStructure[dimension]]
		center = x0s[dimension, :3] + x0s[dimension, 3:6] * data[:3]
		width = x0s[dimension, 3:6] * data[3:6]
		amplitude = x0s[dimension, 6] * data[6]
		offset = x0s[dimension, 7] + data[7]
		
		return (center, width, amplitude, offset)
	
	errors = []
	
	def errorFunction(x):
		error = 0
		for dim in range(3):
			center, width, amplitude, offset = xToParams(x, dim)
			model = generateModelDetectorResponse(signal, dim, \
				center, width, amplitude, offset, mask)
			e = (model.data[0] - signal.data[dim]) ** 2
			if mask != None:
				e *= mask.data[0]
			error += e.sum()
		errors.append(error)
		return error
	
	fit = fmin(errorFunction, x0)
	
	model = []
	parameters = []
	for dim in range(3):
		center, width, amplitude, offset = xToParams(fit, dim)
		m = generateModelDetectorResponse(signal, dim, \
				center, width, amplitude, offset, mask = None)
		model.append(m.data[0])
		parameters.append([center, width, amplitude, offset])

	data = N.array(model)
	model = Wave(data, ['s_x', 's_y', 's_z'], signal.x0, signal.dx, \
		signal.coordinateLabels, copy = False)
	
	return {\
		'model' : model, \
		'parameters' : parameters, \
		'errors' : N.array(errors)}

def processScans(scan, scanSelection, empty, emptySelection, \
	sensitivity, inplace = False):
	"""Combine a scan, empty scan, and sensitivities to displacements.
	
	This function takes the difference of the data in scan and empty
	(only the data sets defined by selection). Aftwards these
	differences are scaled with the given sensititivities.
	
	The operation is inplace, that means that the data in scan is
	overwritten. This makes it possible to process big amounts of data
	without making a copy.
	
	@param scan: Scan data, acquired with a bead in the trap.
	@type scan: L{DataStructures.Wave}
	
	@param scanSelection: List of Integers and Strings defining which
	datasets of scan to use. See L{DataStructures.waveGetData}
	@type scanSelection: List of Integers and Strings
	
	@param empty: Scan data, acquired with empty trap.
	@type empty: L{DataStructures.Wave}, same dimensions as scan
	
	@param emptySelection: List of Integers and Strings defining which
	datasets of empty to use. See L{DataStructures.waveGetData}
	@type scanSelection: List of Integers and Strings
	
	@param sensitivity: The sensitivities of the detection system in
	Volt / Meter. The values have to correspond to the given selection.
	@type sensitivity: List of Floats
	
	@param inplace: If True, the original data in scan will be replaced
	with the new data. Use this feature to save memory.
	@type inplace: Bool
	
	@return: Displacements of the probe in the selected dimensions.
	@rtype: L{DataStructures.Wave}"""
	
	assert len(scanSelection) == len(emptySelection)
	assert len(scanSelection) == len(sensitivity)
	
	if not inplace:
		dataLabels = []
		displacementData = []
		shape = list(scan.data.shape)
		shape[0] = len(scanSelection)
		displacementData = N.zeros(shape, dtype = scan.data.dtype)
	
	for dim in range(len(scanSelection)):
		scanData, label = \
			DataStructures.waveGetData(scan, scanSelection[dim])
		emptyData, notUsed = \
			DataStructures.waveGetData(empty, emptySelection[dim])
		
		# in case we have a time dimension in scanData, we use the same
		# value of emptyData for every timestep:
		if emptyData.ndim < scanData.ndim:
			emptyData = N.expand_dims(emptyData, -1)
		
		if inplace:
			scanData[:] = scanData - emptyData
			scanData /= sensitivity[dim]
		else:
			displacementData[dim] = \
				(scanData - emptyData) / sensitivity[dim]
			dataLabels.append(label)
	
	if inplace:
		return scan
	else:
		return Wave(N.array(displacementData), dataLabels, scan.x0, \
		 	scan.dx, scan.coordinateLabels, scan.iterationMode, False)

def reconstructSurface(displacementWave, selection, stiffness,
	radius):
	"""Find surface points from trajectory points.
	
	This function takes center points of a spherical probe with the
	given radius and transforms them to points on the surface that was
	scanned. Therefor it uses the given stiffness to find the trap
	forces that were acting at each scanning point. The contact force
	is antiparallel to the trap force. The contact point is one radius
	length in the direction of the trap force from the trajectory
	point.
	
	@param displacementWave: Displacement data of the probe relative to
	the trap center given in meters. 
	@type displacementWave: L{Wave}
	
	@param selection: Defines which datasets of displacementWave to
	use; has to have length 3.
	@type selection: List of Integers and Strings
	
	@param stiffness: The stiffnesses corresponding to selection in
	Newton per meter.
	@type stiffness: List of floats
	
	@param radius: The radius of the probe in meters.
	@type radius: float
	
	@param return: Three datasets for x, y, and z coordinates of the
	contact points relative to the corresponding scanning position.
	@type return: L{Wave}""" 
	assert len(selection) == 3

	shape = [3]
	shape.extend(displacementWave.shape)
	disp = N.zeros(shape, dtype = float)
	force = N.zeros(shape, dtype = float)

	for dim in range(len(selection)):
		disp[dim], label = \
			DataStructures.waveGetData(displacementWave, selection[dim])
		force[dim] = disp[dim] * stiffness[dim]
	
	correction = radius * force / N.sqrt((force ** 2).sum(0))
	data = disp - correction

	return Wave(data, ['delta_x', 'delta_y', 'delta_z'], \
		displacementWave.x0, displacementWave.dx, \
		displacementWave.coordinateLabels, \
		displacementWave.iterationMode, False)

def waveRelativeToAbsolute(displacementWave, selection, \
		coordinateWave = None, inplace = False):
	"""Convert relative displacement data to absolut position data.
	
	This function takes every coordinate of the coordinateWave and
	displaces it about the given relative displacement data in
	displacementWave. If no coordinateWave is given, the coordinates of
	displacementWave are used.
	
	Values in displacementWave are overwritten. This makes it possible
	to process big amounts of data.
	
	@param displacementWave: Relative position data.
	@type displacementWave: L{Wave}
	
	@param selection: The datasets of displacementWave to use.
	len(selection) has to equal coordinateWave.nDims.
	@type selection: List of Integers and Strings
	(see L{DataStructures.waveGetData})
		
	@param coordinateWave:
	DataStructures.waveGetCoordinates(coordinateWave) is used to get
	absolute coordinates. The relative displacements in
	displacementWave are added to these coordinates. If None,
	displacementWave's coordinates are used.
	@type coordinateWave: L{Wave}
	
	@param inplace: If set to True, the original data in
	displacementWave will be modified. Use this feature to save
	memory.
	@type inplace: Bool
	
	@return: A L{Wave} objects with three data sets that contain the
	coordinates of the underlying mesh, displaced by the given
	displacement.
	@rtype: L{Wave}"""
	if coordinateWave == None:
		coordinateWave = displacementWave
	
	assert len(selection) == coordinateWave.nDims
	datasetIndices = DataStructures.waveGetIndicesFromSelection( \
		displacementWave, selection)
	
	points = DataStructures.waveGetCoordinates(coordinateWave)
		
	if points.ndim < displacementWave.data.ndim:
		points = N.expand_dims(points, -1)
		
	if inplace:
		for i in range(len(selection)):
			displacementWave.data[datasetIndices[i]] += points[i]
		return displacementWave
	
	# else:
	data = displacementWave.data[datasetIndices].copy()
	data += points
	
	dataLabels = []
	
	for i in range(len(selection)):
		dataLabels.append( \
		displacementWave.dataLabels[datasetIndices[i]])

	return Wave(data, dataLabels, displacementWave.x0, \
		displacementWave.dx, displacementWave.coordinateLabels, \
		displacementWave.iterationMode, False)

def waveIterativeConvolution(wave, kernel, kernelSelection, \
	tolerance = 0.5):
	"""Convolve the data in wave with the data in kernel.
	
	This function iterates over all coordinates of the kernel and sums
	up shifted versions of the data in wave, each weighted with the
	value of the kernel at the current coordinates. This way a
	convolution with wrapped borders is computed. This algorithm is
	efficient when the kernel is small.
	
	The function openes a L{GUIElements.GaugeWindow} to display the
	progress. When cancel is pressed, still a result is returned, but
	it is not valid, because it only contains an incomplete summation.
	
	@param wave: data to be convolved, all datasets are used
	@type wave: L{DataStructures.Wave}
	
	@param kernel: kernel of convolution, only the given dataset is
	used
	@type kernel: L{DataStructures.Wave}
	
	@param kernelSelection: defines the dataset of the kernel to use
	for the convolution operation
	@type kernelSelection: Integer or String
	
	@param tolerance: defince how exactly the origin of the kernel
	needs to be found. See L{DataStructures.waveGetOrigin}
	@type tolerance: Float 
	
	@return: A new Wave object that contains the convolution result.
	The result wave has the same shape as the given wave.
	@return: L{DataStructures.Wave}"""
	kernelDataIndex = DataStructures.waveGetIndicesFromSelection( \
		kernel, [kernelSelection])
	assert N.allclose(wave.dx, kernel.dx, atol = 1e-10)

	resultData = N.zeros_like(wave.data)

	DataStructures.waveReset(kernel)
	center = DataStructures.waveGetOrigin(kernel, tolerance)
	assert N.isfinite(center).all()
	center = center.astype(int)
	kernelPoints = N.prod(kernel.shape)
	M.getApp().initGauging('convolution')
	
	try:
		for coords in kernel:
			kernelValue = \
				DataStructures.waveGetCurrentData(kernel)[kernelDataIndex]
			if kernelValue != 0:
				M.getApp().gauge(float(kernel.nextPosition) / kernelPoints)
				data = wave.data
				for dim in range(kernel.nDims):
					data = N.roll(data, kernel.indices[dim] - center[dim], dim + 1)
				resultData += kernelValue * data
	except StopIteration:
		print 'convolution result not valid due to user cancellation'	

	M.getApp().endGauging()
	return Wave(resultData, wave.dataLabels, wave.x0, wave.dx, wave.coordinateLabels, copy = False)

def probeConvolution(histogram, radius, mode = 'hollow'):
	"""Convolve a histogram with a spherical probe.
	
	This function generates a sphere with the given radius and uses
	L{Theory.waveIterativeConvolution} to convolve it with the given
	histogram. The discretization of the histogram is used.
	
	@param histogram: The position histogram to be convolved.
	@type histogram: 3D-L{DataStructures.Wave}
	
	@param radius: The radius of the probe in meters.
	@type radius: Float
	
	@param mode: Defines which kind of kernel to use.
	'full': a complete sphere
	'hollow': a hollow sphere, uses less computation time
	@type mode: String
	
	@return: The convolution of the histogram and the spherical probe
	@rtype: 3D-L{DataStructures.Wave}"""
	dx = histogram.dx
	
	if mode == 'hollow':
		probe = generateHollowSphere(radius, dx)
	elif mode == 'full':
		probe = generateSphere(radius, dx)
	else:
		raise NotImplementedError, 'mode must be "hollow" or "full"'
	return waveIterativeConvolution(histogram, probe, 0)

def probeConvolutionFFT(wave, select, radius):
	probe = generateSphere(radius, wave.dx)

	expandedProbe = N.zeros(wave.shape)
	offset = N.array(wave.shape) / 2
	offset -= N.array(probe.shape) / 2
	indices = N.indices(probe.shape)
	for i in range(len(indices)):
		indices[i] += offset[i]
	expandedProbe[tuple(indices)] = probe.data[0]

	expandedProbe = N.fft.ifftshift(expandedProbe)
	expandedProbe = expandedProbe.astype(N.complex128)

	data, label = DataStructures.waveGetData(wave, select)
	data = data.astype(N.complex128)

	inplaceFFT3(data)
	inplaceFFT3(expandedProbe)

	data *= expandedProbe
	del expandedProbe
	inplaceFFT3(data, inverse = True)
	data = N.real(data)

	return Wave(data[N.newaxis], [label + 'Conv'], wave.x0, \
		wave.dx, wave.coordinateLabels, copy = False)


def fftConvolution(array1, array2):
	"""Find the convolution of two arrays.
	
	This function will find the fourier transforms of the two
	arrays, multiply them, and return the inverse fourier-
	transform of the product. This is a fast way to find the
	convolution of the two arrays. Compared to a direct
	computation in the space domain, this method is fast but less
	accurate.
	
	The two arrays need to have the same dimension."""
	spec = N.fft.fftn(array1)
	spec2 = N.fft.fftn(array2)
	
	# inplace to save memory:
	spec *= spec2
	del spec2
	
	return N.fft.ifftn(spec)

def inplaceFFT3(data, inverse = False):
	"""Find 3D fourier transform with low memory need.
	
	This function finds the 3D fourier transform of the given data and
	stores the result in the same array. The input data is overwritten.
	This way, less memory is used compared to N.fft.fftn.
	
	@param data: The data to transform. Must have dtype complex128.
	@type data: 3d numpy array
	
	@param inverse: If True, the inverse fourier transform is applied.
	@type inverse: Bool"""
	
	assert data.ndim == 3
	assert data.dtype == N.dtype('complex128')

	M.getApp().initGauging('inplaceFFT3')

	for dim in range(3):

		remainingDims = range(3)
		remainingDims.remove(dim)
		
		index = [[],[],[]]
		index[dim] = range(data.shape[dim])
		
		progress1 = dim / 3.0
		
		for i in range(data.shape[remainingDims[0]]):
			index[remainingDims[0]] = i
			
			progress2 = i / (3.0 * data.shape[remainingDims[0]])
			M.getApp().gauge(progress1 + progress2)
			
			for j in range(data.shape[remainingDims[1]]):
				index[remainingDims[1]] = j
				indexTuple = tuple(index)
				slice = data[indexTuple]
				if inverse:
					data[indexTuple] = N.fft.ifft(slice)
				else:
					data[indexTuple] = N.fft.fft(slice)
		
	M.getApp().endGauging()

def fftCorrelation2d(array1, array2):
	"""Find the correlation of two 2d-arrays.
	
	This function uses fftConvolution2d to find the correlation
	of the two given arrays. It is fast but less accurate than a
	direct computation.
	
	The two arrays need to have the same dimension."""
	
	# mirror the second array to make a correlation instead of a
	# convolution:
	array2 = array2[-1 : : -1, -1 : : -1]
	res = fftConvolution(array1, array2)
	# the result is mirrored again:
	return res[-1 : : -1, -1 : : -1]

def findDisplacement(frame1, frame2):
	"""Find the displacement from frame1 to frame2 in pixels.
	
	This function will perform a correlation of the two frames
	and find the correlation peak. It returns the absolute values
	of the correlation array and the peak position. The peak
	position is given in positive or negative values depending on
	the direction of the displacement."""
	corr = N.absolute(fftCorrelation2d(frame1, frame2))
	
	peak = N.asarray(maximum_position(corr))
	# modify peak values so that they are around zero:
	shape = N.asarray(frame1.shape)
	peak = ((peak + shape / 2) % shape) - shape / 2
	
	return corr, peak

def shift(array, offset):
	shifted = N.concatenate( \
		(array[:, offset[1] : ], array[:, : offset[1]]), 1)
	shifted = N.concatenate( \
		(shifted[offset[0] : ], shifted[: offset[0]]))
	return shifted

def absGradient(array):
	"""Find abs(grad(array)) of a 2d scalar field array.
	
	"""
	grad0 = (shift(array, [-1, 0]) - shift(array, [1, 0])) / 2
	grad1 = (shift(array, [0, -1]) - shift(array, [0, 1])) / 2
	return N.sqrt(grad0 ** 2 + grad1 ** 2)

def inplaceDot(matrix, vectors, chunksize = 1000):
	"""Perform dot product with low memory need.
	
	This function will multiply all given column vectors with the
	given matrix. The data in vectors is overwritten with the results.
	This way, very big lists of vectors can be processed without using
	two times the memory.
	
	@param matrix: The matrix to multiply with all vectors.
	@type matrix: N.matrix, shape(n, n)
	
	@param vectors: The vectors to be multiplied with the matrix.
	@type vecotrs: N.array, shape(n, m)
	
	@param chunksize: The vectors are processed in chunks of the
	given size. Small chunksizes makes the function slow. Large values
	will cause a bigger memory use.
	@type chunksize: Integer"""
	
	length = vectors.shape[1]
	for i in range(int(N.ceil(float(length) / chunksize))):
		indices = range(i * chunksize, min(length, (i + 1) * chunksize))
		vectors[:, indices] = N.dot(matrix, vectors[:, indices])


def wavePsd(wave, nFFT, selection, keepZeroFrequency = False,
	rectWindow = False, oldMethod = False, detrend = None):
	"""Power spectral density.
	
	This function will use matplotlib.mlab.psd to find the power
	spectral density of a given 1d L{DataStructures.Wave}. It will use
	an overlap of nFFT / 2.
	
	@param wave: The data to be transformed. Must be 1 dimensional.
	@type wave: L{DataStructures.Wave}
	
	@param nFFT: The nFFT parameter of the power spectral density
	algorithm. Use higher values to get a higher frequency resolution
	at cost of more noise. Must be a power of two.
	@type nFFT: Integer
	
	@param selection: Decides which data sets of the given wave shall
	be used. See L{DataStructures.waveGetData}.
	@type selection: List of Integers and Strings
	
	@param keepZeroFrequency: Decides if the spectrum should contain
	the value for f = 0.
	@type keepZeroFrequency: Bool
	
	@param rectWindow: If True, a rectangular windowing is used,
	default is hanning.
	@type rectWindow: Bool
	
	@param oldMethod: Since matplotlib version 0.98.4 the amplitude of
	the PSD is scaled to match MatLab. In general, this makes sense. 
	If comparison to measurements before Jan 2009 are necessary, one 
	can use the old method by passing True.
	@param oldMethod: Boolean
	
	@param detrend: This param is passed as the detrend parameter to
	pylab.matplotlib.mlab.psd. Detrending functions can be used to
	suppress low frequency drifts.
	@type detrend: None or function
	
	@return: For every item in the given selection, the returned wave
	contains a spectrum.
	@rtype: L{DataStructures.Wave}"""
	sampleRate = 1 / wave.dx[0]
	
	numberOfChannels = len(selection)
	
	spectra = N.empty((numberOfChannels, nFFT / 2 + 1), \
		dtype = float)
	
	dataLabels = []
	
	if rectWindow:
		window = N.ones(nFFT)
	else:
		window = N.hanning(nFFT)
	
	if detrend == None:
		detrend = P.detrend_none
	
	for index in range(numberOfChannels):
		data, label = DataStructures.waveGetData(wave, selection[index])
		data = P.detrend_linear(data)
		spectrum, freqs = psd(data, NFFT = nFFT, Fs = sampleRate, \
			noverlap = nFFT / 2, window = window, detrend = detrend, \
			scale_by_freq = not oldMethod)
		spectra[index] = spectrum.ravel()
		dataLabels.append('PSD_' + label)
	
	deltaF = freqs[1] - freqs[0]
	
	if oldMethod:
		spectra *= 4.0 / (nFFT * deltaF)
	
	if keepZeroFrequency:
		return Wave(spectra, dataLabels, [0], [deltaF], ['f(Hz)'], \
			copy = False)
	else:
		return Wave(spectra[:, 1:], dataLabels, [deltaF], [deltaF], \
			['f(Hz)'], copy = False)

def waveLogarithmicBinning(wave, selection, numberOfBins):
	"""Rebin the given wave to logarithmical spaced coordinates.
	
	This function takes the coordinates of the given 1d-Wave and
	generates new coordinates of the same range but with a
	logarithmic spacing. The number of the new coordinates is
	given by numberOfBins. Then, the data of the given wave is
	restructured. For every coordinate in the linear scale, the
	closest coordinate in the logarithmic scale is chosen and the
	data at that point is assigned to the corresponding point in
	the logarithmic scaling. This way, some of the new data
	points get multiple data, in this case the average is
	computed. Other points of the new data stay empty. These are
	removed from the result.
	
	@param wave: The data to be rebinned.
	@type wave: 1d-L{DataStructures.Wave}
	
	@param selection: The datasets to use.
	@type selection: List of Integers or Strings.
	
	@param numberOfBins: The number of coordinates the new data
	should have.
	@type numberOfBins: Integer
	
	@result: The logarithmic coordinates and the restructured
	data. The coordinate of the return wave is just an index
	since the Wave class only supports equally spaced
	coordinates.
	@rtype: 1d-L{DataStructures.Wave}"""
	
	assert wave.nDims == 1
	indices = DataStructures.waveGetIndicesFromSelection( \
		wave, selection)
	dataLinear = wave.data[indices]
	coordsLinear = DataStructures.waveGetCoordinates(wave)[0]
	
	lowExp = N.log10(wave.x0[0])
	highExp = N.log10(wave.x0[0] + (wave.shape[0] - 1) * wave.dx[0])
	exponents = N.linspace(lowExp, highExp, numberOfBins, \
		endpoint = True)
	coordsLog = 10**exponents
	delta = exponents[1] - exponents[0]
	borders = N.logspace(exponents[0] - (delta / 2), 
		exponents[-1] + (delta / 2), numberOfBins + 1, endpoint = True)
	
	dataLog = N.zeros((len(selection), len(coordsLog)))
	counts = N.zeros_like(coordsLog)
	
	for i in range(numberOfBins):
		mask = N.logical_and(coordsLinear > borders[i], coordsLinear < borders[i+1])
		dataLog[:, i] = dataLinear[:, mask].mean(1)
	
	mask = N.isfinite(dataLog).all(0)
	dataLog = dataLog[:, mask]
	coordsLog = coordsLog[mask]
	
	data = N.vstack((coordsLog, dataLog))
	
	dataLabels = [wave.coordinateLabels[0]]
	for i in indices:
		dataLabels.append(wave.dataLabels[i])
	
	return Wave(data, dataLabels, [0], [1], ['index'])


def waveHistogram(fluctuations, selection, bins, ranges = None):
	"""Generate a histogram from a wave.
	
	This function uses numpy.histogramdd to generate a histogram. The
	input data fluctuations has to have only one dimension
	(e. g. time). The number of datasets in selection determines the
	dimension of the histogram. The returned histogram will not be
	normalized.
	
	@param fluctuations: Data to be histogramed. Use selection
	parameter to define which datasets to use.
	@type fluctuations: L{Wave}, 1D
	
	@param selection: Defines which datasets of fluctuations to use
	for the histogram. See also L{DataStructures.waveGetData}
	@type selection: List of Strings or integers
	
	@param bins: Can be a single number to define the number of bins
	in all dimensions; for more options see numpy.histogramdd.
	Warning: If non-equidistant binning is used, the scaling of the
	returned wave will be wrong.
	@type bins: Integer, see numpy.histogramdd
	
	@param ranges: range specification for the histogram according to
	N.histogramdd, defaults to maximum and minimum values of the given
	data
	@type ranges: List of 2-elements-lists of upper and lower ranges
	
	@return: Histogram of the given data.
	@rtype: L{Wave}"""
	
	indices = DataStructures.waveGetIndicesFromSelection( \
		fluctuations, selection)
	data = fluctuations.data[indices].transpose()
	
	dataLabel = 'histogram'
	labels = []
	for index in range(len(selection)):
		label = fluctuations.dataLabels[indices[index]]
		dataLabel += '_' + label
		labels.append(label)
	
	hist, edges = N.histogramdd(data, bins = bins, range = ranges, \
		normed = False)
	
	x0 = []
	dx = []
	for i in range(len(selection)):
		edge = edges[i]
		delta = edge[1] - edge[0]
		x0.append(edge[0] + (delta / 2))
		dx.append(delta)

	return Wave(hist[N.newaxis], [dataLabel], \
		x0, dx, coordinateLabels = labels, copy = False)

def waveEquallySpacedHistogram(wave, selection, spacing, extent, \
																		anchor = None):
	assert spacing >= 0
	
	try:
		from MicroscopyPython import MicPyC
	except ImportError:
		Utilities.rebuildMicPyC()
		from MicroscopyPython import MicPyC
	
	indices = DataStructures.waveGetIndicesFromSelection( \
		wave, selection)
	data = wave.data[indices]
	
	if not wave.data.dtype == N.float32:
		data = data.astype(N.float32)
	
	lower = data.min(1) - extent
	upper = data.max(1) + extent
	
	if anchor != None:
		lower = N.floor((lower - anchor) / spacing) * spacing
		lower = lower.astype(N.float32)
		upper = N.ceil((upper - anchor) / spacing) * spacing
		upper = upper.astype(N.float32)
	
	label = 'hist'
	coordinateLabels = []
	for i in indices:
		l = wave.dataLabels[i]
		label += '_' + l
		coordinateLabels.append(l)
	
	dx = spacing * N.ones(len(selection))
	hist = MicPyC.equallySpacedHistogram(data, lower, upper, spacing)
	return Wave(hist[N.newaxis], [label], lower, dx, coordinateLabels)

def waveSecondOrderHistogram(waveA, selectionA, waveB, selectionB, \
	bins, ranges = None):
	"""Find means of waveB orderd as a histogram of waveA.
	
	This function iterates over every item in waveA resp. waveB.
	According to the data in waveA, a histogram bin is chosen. The data
	that is written to histogram, however, is not the number of counts,
	but the average of the data in waveB that correspond to the current
	positions.
	
	@param waveA: Data used to sort. The data from this wave is
	histogramed. The resulting histogram is used as the basis for the
	averaging of waveB.
	@type waveA: 1D-L{DataStructures.Wave}
	
	@param selectionA: The data sets of waveA to use.
	@type selectionA: List of Integers and Strings
	
	@param waveB: The data to average at the positions given in the
	histogram of waveA. Has to have the same length as waveA.
	@type waveB: 1D-L{DataStructures.Wave}
	
	@param selectionB: The data sets of waveB to use. This defines the
	datasets of the returned Wave.
	@type selectionB: List of Integers and Strings
	
	@param bins: The number of bins to use in every dimension
	@type bins: Integer
	
	@param ranges: The ranges to use for the histogram. If None,
	automatic ranges are chosen.
	@type ranges: List of two element lists of Floats
	
	@return: The means of waveB, ordered according to a histogram of
	waveA.
	@rtype: L{DataStructures.Wave}"""
	
	histA = waveHistogram(waveA, selectionA, bins, ranges)
	shape = N.hstack((len(selectionB), histA.shape))
	data = N.zeros(shape)
	
	indicesB = DataStructures.waveGetIndicesFromSelection( \
		waveB, selectionB)
	dataLabels = []
	for i in indicesB:
		dataLabels.append(waveB.dataLabels[i])

	histB = Wave(data, dataLabels, histA.x0, histA.dx, histA.coordinateLabels, \
		iterationMode = 'straight', copy = False)
	
	indicesA = DataStructures.waveGetIndicesFromSelection( \
		waveA, selectionA)

	sorting = (waveA.data[indicesA] - histB.x0[:, N.newaxis]) / histB.dx[:, N.newaxis]
	sorting = N.round(sorting)
	for i in range(len(sorting)):
		sorting[i] = N.where(sorting[i] == -1, 0, sorting[i])
		sorting[i] = N.where(sorting[i] == histB.shape[i], histB.shape[i] - 1, sorting[i])

	count = N.ones(histB.shape)

	M.getApp().initGauging('second order histogram')

	for i in range(sorting.shape[1]):
		pos = [range(len(histB.data))]
		pos.extend(sorting[:, i])
		histB.data[tuple(pos)] += waveB.data[indicesB, i]
		count[tuple(sorting[:,i])] += 1
		try:
			if N.mod(i, 100) == 0:
				M.getApp().gauge(float(i) / sorting.shape[1])
		except StopIteration:
			print 'second order histogram not valid!!'
			break
	M.getApp().endGauging()
		
	histB.data /= count[N.newaxis]
	
	return histB

def waveMsd(wave, selection, time, dimension = 0):
	"""Find mean square displacement.
	
	This function finds an approximation for the MSD function for given
	data. It finds the MSD values for coordinates starting from
	wave.dx[dimension] up to the given time. The statistics of the
	lower values are better than for bigger times.
	
	@param wave: The data to process.
	@type wave: L{DataStructures.Wave}
	
	@param selection: The datasets to use.
	@type selection: List of Integers or Strings
	
	@param time: The maximum time the MSD shall be found for in
	seconds.
	@type time: Float
	
	@param dimension: The dimension to apply the MSD algorithm to.
	@type dimension: Integer"""
	try:
		from MicroscopyPython import MicPyC
	except ImportError:
		Utilities.rebuildMicPyC()
		from MicroscopyPython import MicPyC
	
	indices = \
		DataStructures.waveGetIndicesFromSelection(wave, selection)
	steps = int(N.round(time / wave.dx[dimension]))
	
	shape = [len(selection)]
	shape.extend(wave.shape)
	shape[dimension + 1] = steps
	result = N.zeros(shape, dtype = N.float32)
	
	trans = range(len(shape))
	trans.remove(dimension + 1)
	trans.insert(1, dimension + 1)
	result = result.transpose(trans)
	
	trans = range(wave.nDims)
	trans.remove(dimension)
	trans.insert(0, dimension)
	for datasetNumber in range(len(selection)):
		data = wave.data[indices[datasetNumber]].transpose(trans)
		data = N.expand_dims(data, 1)
		for step in range(steps):
			msd = MicPyC.meanSquareDisplacement(data, step + 1)
			result[datasetNumber, step] = msd[0]
	
	back = [0]
	back.extend(range(2, result.ndim))
	back.insert(dimension + 1, 1)
	result = result.transpose(back)
	
	labels = [wave.dataLabels[i] + '_msd' for i in indices]
	x0 = wave.x0.copy()
	x0[dimension] = wave.dx[dimension]
	return Wave(result, labels, x0, wave.dx, wave.coordinateLabels, \
				copy = False)

def waveQuantile(wave, selection, dimension, p):
	"""Find the quantile along a dimension.
	
	This function applies scipy.stats.scoreatpercentile to the data in
	the given wave along the selected dimension. The operation is
	equivalent to 
	1) Select the data along the given dimension of every
	point in the wave
	2) Find a histogram of the data
	3) Integrate the histogram to get a cumulative distribution (0..1)
	4) Find the value in data space, where the cummulative distribution
	reaches p.
	
	@param wave: input data
	@type wave: L{DataStructures.Wave}
	
	@param selection: Datasets to use.
	@type selection: List of Integers and Strings
	
	@param dimension: The dimension to find the quantile in.
	@type dimension: Integer
	
	@param p: The value of the quantile.
	@type p: 0 <= p <= 1
	
	@return: The quantiles.
	@rtype: L{DataStructures.Wave}, one dimension less than the given
	wave"""
	from scipy.stats import scoreatpercentile
	indices = \
		DataStructures.waveGetIndicesFromSelection(wave, selection)
	data = wave.data[indices]

	trans = range(data.ndim)
	trans.remove(dimension + 1)
	trans.insert(0,dimension + 1)
	data = data.transpose(trans)

	quantile = scoreatpercentile(data, p * 100)

	dLabels = [wave.dataLabels[i] + 'q%i' % (p * 100) for i in indices]
	ind = range(wave.nDims)
	ind.remove(dimension)
	cLabels = [wave.coordinateLabels[i] for i in ind]
	return Wave(quantile, dLabels, wave.x0[ind], wave.dx[ind], cLabels)


def waveDifferentiate(wave, dimension, selection):
	"""Find numerical derivative of the data in wave.
	
	This function rolls the data in wave by one index step and takes
	the difference to the un-rolled data. The result is divided by the
	dx value of the given dimension. This way, a numerical
	approximation of the derivative is found. The x0 value of the
	result wave is adjusted because the computed derivates are
	*between* two samples of the original wave.  
	
	@param wave: The data to be differentiated
	@type wave: L{DataStructures.Wave}
	
	@param dimension: The dimension to differentiate along.
	@type dimension: Integer
	
	@param selection: The datasets to use.
	@type selection: List of Integers and Strings."""
	
	indices = DataStructures.waveGetIndicesFromSelection( \
		wave, selection)
	data = wave.data[indices]
	diffData = data - N.roll(data, 1, dimension + 1)
	diffData /= wave.dx[dimension]
	diffData = N.delete(diffData, 0, dimension + 1)

	dataLabels = []
	for i in indices:
		dataLabels.append(wave.dataLabels[i] + 'Diff')

	x0 = wave.x0.copy()
	x0[dimension] -= 0.5 * wave.dx[dimension]
	return Wave(diffData, dataLabels, x0, wave.dx, \
		wave.coordinateLabels, copy = False)

def waveSubtractOffset(wave, selection, dimension, \
	mode = 'center'):
	"""Subtract a slice of the wave from all data.
	
	This function takes one slice of the given wave in the given
	dimension and subtracts this data from all data in the given
	selection. A new wave containing only the difference is returned.
	
	@param wave: The data to process
	@type wave: L{DataStructures.Wave}
	
	@param selection: The datasets to use.
	@type selection: List of Integers and Strings
	
	@param dimension: The dimension to slice in.
	@type dimension: Integer
	
	@param mode: Defines the slicing position. 'center' takes the
	center of the given dimension as background. 'beginning' uses index
	zero for slicing.
	@type mode: String"""
	if mode == 'center':
		position = wave.shape[dimension] / 2
	else:
		position = 0
	
	data = []
	dataLabels = []
	for select in selection:
		d, label = DataStructures.waveGetData(wave, select)
		offset = d.take([position], dimension)
		data.append(d - offset)
		dataLabels.append(label)
	data = N.array(data)
	return Wave(data, dataLabels, wave.x0, wave.dx, wave.coordinateLabels, copy = False)


def waveContour(wave, value, dimension, inverted = False):
	"""Find the contour where the data in wave reaches the given value.
	
	This function applies a threshold to the data in wave. Then, the
	thresholded data is differentiated in the given direction. The
	points where this derivative is positive are marked with one, all
	other points are marked with zero.
	
	@param wave: The data to be processed.
	@type wave: L{DataStructures.Wave}
	
	@param value: The threshold value
	@type value: Float
	
	@param dimension: The dimension to perform the differentiation in
	@type dimension: Integer
	
	@param inverted: If True, the points where the derivative is 
	negative are marked with one and all other points are marked with
	zero.
	@type inverted: Bool
	
	@return: A new wave object with the same shape as the given wave
	with the contour marked.
	@rtype: L{DataStructures.Wave}"""
	result = Wave(wave.data, wave.dataLabels, wave.x0, wave.dx, \
		wave.coordinateLabels, copy = True)
	result.data = N.where(result.data > value, 1.0, 0.0)
	result.data -= N.roll(result.data, 1, N.abs(dimension) + 1)

	if inverted:
		result.data *= -1

	result.data = N.where(result.data == 1.0, 1.0, 0)
	return result

def contourPosition(wave, value, dimension, inverted = False):
	"""Find the position where the data in wave reaches value.
	
	This function looks for positions where the data in wave is above
	the given threshold value. Then, the coordinate (of the given
	dimension) is found, where this threshold value is reached *first*.
	This coordinte is returned in a new Wave that has one dimension
	less.
	
	@param wave: Multidimensional data.
	@type wave: L{DataStructures.Wave}
	
	@param value: Threshold value.
	@type value: Float
	
	@param dimension: The dimension to perform the reduction along.
	@type dimension: Integer
	
	@param inverted: If True, not the lower, but the upper border is
	found.
	@type inverted: Bool
	
	@return: The position where the threshold value is reached first
	(last, if inverted).
	@rtype: L{DataStructures.Wave}"""
	
	coordinates = N.arange(wave.shape[dimension], dtype = float)
	coordinates *= wave.dx[dimension]
	coordinates += wave.x0[dimension]
	shape = N.ones_like(wave.data.shape)
	shape[dimension + 1] = len(coordinates)
	coordinates = coordinates.reshape(shape)
	result = Wave(wave.data, wave.dataLabels, wave.x0, wave.dx, \
		wave.coordinateLabels, copy = True)
	if inverted:
		func = N.max
		background = coordinates.min()
	else:
		func = N.min
		background = coordinates.max()
	result.data = N.where(result.data > value, coordinates, background)

	return DataStructures.waveApplyReduction(result, func, dimension)

def waveSlidingAverage(wave, selection, n):
	"""Find a sliding average for one dimensional wave.
	
	@param wave: The data to average.
	@type wave: 1d-L{DataStructures.Wave}
	
	@param selection: The datasets to use.
	@type selection: List of Integers or Strings
	
	@param n: The number of items to average.
	@type n: Integer
	
	@return: A new wave object that contains the averaged data.
	@rtype: L{DataStructures.Wave}"""	
	data = []
	dataLabels = []

	for i in selection:
		d, label = DataStructures.waveGetData(wave, i)
		d = d[:n * (len(d) / n)].reshape(-1, n)
		filtered = d.mean(1)
		data.append(filtered)
		dataLabels.append(label)

	data = N.array(data)

	return Wave(data, dataLabels, wave.x0, n * wave.dx, \
		wave.coordinateLabels, copy = False)

def waveDecimate1dStream(filename, channelNumbers, downSampling,\
						 filterOrder = None, filterType ='iir'):
	"""Load MicPyVoltage and downsample with low pass.
	
	This function loads data from the given file, which needs to
	be a .MicPyVoltage file. The data from the given channel numbers
	is read channel by channel. The data of each channel is low pass
	filtered and down sampled so that the amount of data is reduced.
	The filtered data is returned as a new L{DataStructures.Wave}.
	
	@param filename: The file to read from, without '.MicPyVoltage'
	extension
	@type filename: String
	
	@param channelNumbers: The channel numbers to process.
	@type channelNumbers: List of Integers
	
	@param downSampling: Defines by which factor the data is
	downsampled. The data is low pass filtered with a cuttoff frequency
	of 0.5 / downSampling.
	@type downSampling: Integer
	
	@param filterOrder: the order of the filter (1 less than the length for 'fir')
	@type filterOrder: int or None
	
	@param filterType: the type of the lowpass filter
	@type filterType: {'iir' or 'fir'}
	  
	
	@return: The decimated data.
	@rtype: 1d-L{DataStructures.Wave}"""
	
	resData = []
	dataLabels = []
	
	for ch in channelNumbers:
		stream = \
			Utilities.waveFrom1dStreamSelectedChannels(filename, [ch])
		data = stream.data[0]
		#resData.append(downSample(data, downSampling))
		resData.append(signal.decimate(data, downSampling,\
									n=filterOrder , ftype=filterType))
		dataLabels.append(stream.dataLabels[0] + 'Dec')

	dx = stream.dx[0] * downSampling

	return Wave(N.array(resData), dataLabels, stream.x0, [dx], \
		stream.coordinateLabels, copy = False)
	
def downSample(data, downSampling):
	""" This function is obsolete
	use scipy.signal.decimate instead !!
	"""
	# use a corner frequency a little below the theoretical possible:
	b, a = signal.butter(5, 0.95 / (downSampling))
	# choose initial conditions so that no transient response due
	# to filtering is generated:
	const = N.ones(5) * data[0]
	zi = signal.lfiltic(b, a, const, const)
	filtered = signal.lfilter(b, a, data, zi = zi)[0]
	return filtered[::downSampling]

def waveStandardDeviation(wave):
	"""calculates the standardDeviation for all dataSets of a wave"""

	stds = N.ones(len(wave.dataLabels))
	for i in range(len(wave.dataLabels)):
		dataArray = wave.data[i,:]
		stds[i] *=dataArray.std()
		
	return stds

def waveCenterOfMass(wave, dimension):
	"""Find the center of mass in the given dimension.
	
	This function multiplies the data in the given wave by the
	corresponding coordinate values in the selected dimension. Then,
	L{DataStructures.waveApplyReduction} is used to find the sum in this dimension.
	The result is divided by the sum of the raw data in this dimension.
	Thus, a '1D-center-of-mass' is found.
	
	@param wave: The data to be processed.
	@type wave: L{DataStructures.Wave}
	
	@param dimension: The dimension to use.
	@type dimension: Integer
	
	@return: A new wave object with one dimension less than the given
	wave.
	@rtype: L{DataStructures.Wave}"""
	
	coordinates = N.arange(wave.shape[dimension], dtype = float)
	coordinates *= wave.dx[dimension]
	coordinates += wave.x0[dimension]
	shape = N.ones_like(wave.data.shape)
	shape[dimension + 1] = len(coordinates)
	coordinates = coordinates.reshape(shape)
	
	result = Wave(wave.data, wave.dataLabels, wave.x0, wave.dx, \
		wave.coordinateLabels, copy = True)
	result.data *= coordinates
	result = \
		DataStructures.waveApplyReduction(result, N.sum, dimension)
	result.data /= DataStructures.waveApplyReduction(wave, \
		N.sum, dimension).data
	return result

def separateQuadrants(wave, dimensions = [0, 1]):
	"""Separate the given wave to four quadrants.
	
	This function finds the center of the rectangular region defined by
	the wave in the given dimensions. The wave is then separated into
	four equally sized quadrants with respect to this center.
	
	waveMakeShapeEven is used. If the shape in the given dimensions is
	not even, data is lost.
	
	@param wave: The data to cut into four quadrants.
	@type wave: L{DataStructures.Wave}
	
	@param dimensions: The dimensions to use as axes for the quadrants.
	@type dimension: 2-element list of Integers.
	
	@return: (q1, q2, q3, q4)
	@rtype: 4-tuple of L{DataStructures.Wave}"""
	
	assert len(dimensions) == 2
	
	for d in dimensions:
		wave = DataStructures.waveMakeShapeEven(wave, d)

	center = []
	for d in dimensions:
		center.append(wave.x0[d] + (wave.dx[d] * wave.shape[d] / 2))

	q1 = DataStructures.waveSlice(wave, dimensions[0], stop = center[0])
	q1 = DataStructures.waveSlice(q1, dimensions[1], stop = center[1])

	q2 = DataStructures.waveSlice(wave, dimensions[0], stop = center[0])
	q2 = DataStructures.waveSlice(q2, dimensions[1], start = center[1])

	q3 = DataStructures.waveSlice(wave, dimensions[0], start = center[0])
	q3 = DataStructures.waveSlice(q3, dimensions[1], stop = center[1])

	q4 = DataStructures.waveSlice(wave, dimensions[0], start = center[0])
	q4 = DataStructures.waveSlice(q4, dimensions[1], start = center[1])

	return (q1, q2, q3, q4)

def computeQPDSignals(quadrants, selection, dimensions = [0, 1]):
	"""Find differntial and sum signals from four quadrant signals.
	
	This function integrates (N.mean) the intensity in the quadrants
	in the given dimensions and then finds the signals
	
	sx = (q1 + q2) - (q3 + q4)
	sy = (q1 + q3) - (q2 + q4)
	sz = q1 + q2 + q3 + q4
	
	@param quadrants: Data of four quadrants (q1, q2, q3, q4)
	@type quadrants: List of L{DataStructures.Wave}
	
	@param selection: The dataset to use.
	@type selection: Integer or String
	
	@param dimension: The dimensions to integrate over.
	@type dimension: 2-element list of Integers
	
	@return: A Wave with the three QPD signals.
	@rtype: L{DataStructures.Wave}"""
	
	transposition = range(quadrants[0].nDims)
	for d in dimensions:
		transposition.remove(d)
		transposition.insert(0, d)

	integrals = []
	for q in quadrants:
		q_ = DataStructures.waveExtractDatasets(q, [selection])
		q_ = DataStructures.waveTranspose(q_, transposition)
		q_ = DataStructures.waveApplyReduction(q_, N.mean, 0)
		integrals.append(DataStructures.waveApplyReduction(q_ , \
																		N.mean, 0))

	sx = (integrals[0].data + integrals[1].data) - \
		(integrals[2].data + integrals[3].data)
	sy = (integrals[0].data + integrals[2].data) - \
		(integrals[1].data + integrals[3].data)
	sz = integrals[0].data + integrals[1].data + \
		integrals[2].data + integrals[3].data
	
	data = N.vstack((sx, sy, sz))
	dataLabels = \
		[signal + q_.dataLabels[0] for signal in ['sx_', 'sy_', 'sz_']]

	return Wave(data, dataLabels, integrals[0].x0, integrals[0].dx, \
		integrals[0].coordinateLabels, copy = False)

def waveSubtractBackground(wave, selection, n):
	DataStructures.waveReset(wave)
	
	indices = DataStructures.waveGetIndicesFromSelection( \
		wave, selection)

	background = []
	for i in range(n):
		wave.next()
		background.append( \
			DataStructures.waveGetCurrentData(wave)[indices])

	background = N.array(background)
	
	newData = wave.data.copy()
	for dim in range(len(selection)):
		newData[indices[dim]] -= background.mean(0)[dim]
	
	return Wave(newData, wave.dataLabels, wave.x0, wave.dx, \
		wave.coordinateLabels, wave.iterationMode, False)

def waveGenerateBackground(wave, selection, dimension):
	"""Generate a background signal by linear interpolation.
	
	This function takes slices of the data in wave at the first
	position in the given dimension (start) and the last position
	(stop). From this border-data a new Wave object is constructed,
	that has the same shape and dimensions as the given wave. The
	values that are not at the border are linearly interpolated between
	start and stop.
	
	@param wave: The data to extract the background from. At least 2D.
	@type wave: L{DataStructures.Wave}
	
	@param selection: The datasets to process
	@type selection: List of Integers and Strings
	
	@param dimension: The dimension to perform the linear interpolation
	along.
	@type dimension: Integer
	
	@return: Interpolated data.
	@rtype: L{DataStructures.Wave}, same shape as wave"""
	
	width = 0.9 * wave.dx[dimension]
	startPos = wave.x0[dimension]
	stopPos = wave.x0[dimension] + \
		(wave.shape[dimension] - 1) * wave.dx[dimension]
	start = DataStructures.waveSlice(wave, dimension, \
		start = startPos, stop = startPos + width)
	stop = DataStructures.waveSlice(wave, dimension, \
		start = stopPos, stop = stopPos + width)

	dataIndices = DataStructures.waveGetIndicesFromSelection( \
		wave, selection)
	startData = start.data[dataIndices]
	stopData = stop.data[dataIndices]

	slope = (stopData - startData) / wave.shape[dimension]
	indices = N.arange(wave.shape[dimension])
	shape = N.ones_like(startData.shape)
	shape[dimension + 1] = len(indices)
	indices = indices.reshape(shape)

	backgroundData = startData + indices * slope

	dataLabels = []
	for i in dataIndices:
		dataLabels.append(wave.dataLabels[i] + 'BG')
	
	return Wave(backgroundData, dataLabels, wave.x0, wave.dx, \
		wave.coordinateLabels, copy = False)

def waveFindExtremum(wave, selection, mode = 'maximum'):
	"""Find the extremum position in the data of wave.
	
	This function uses scipy.ndimage.maximum_position or
	scipy.ndimage.minimum_position to find the indices of the given
	dataset at which the value is maximized or minimized. The indices
	are converted to coordinates using the wave's x0 and dx fields.
	
	@param wave: The data to be examined.
	@type wave: L{DataStructures.Wave}
	
	@param selection: The dataset to be used.
	@type selection: Integer or String
	
	@param mode: 'maximum' or 'minimum'
	@type mode: String""" 
	index = DataStructures.waveGetIndicesFromSelection( \
		wave, [selection])[0]

	if mode == 'maximum':
		position = maximum_position(wave.data[index])
	elif mode == 'minimum':
		position = minimum_position(wave.data[index])
	
	position = N.array(position)
	return wave.x0 + (position * wave.dx)

def waveSliceAtExtremum(wave, selection, dimension, \
	mode = 'maximum', width = 1):
	"""Slice a n-dimensional wave object at the extremum position.
	
	This function finds the maximum or minimum position in the selected
	dataset of the given wave. It then uses L{DataStructures.waveSlice} to generate
	a new wave of one dimension less. The slicing is performed in the
	given dimension.
	
	@param wave: The data to be sliced.
	@type wave: L{DataStructures.Wave}
	
	@param selection: The data set to be used to find the extremum.
	@type selection: Integer or String.
	
	@param dimension: The dimension that will be removed by the
	slicing operation.
	@param dimension: Integer
	
	@param mode: Determines, wether the maximum or minimum should be
	found. 'maximum' or 'minimum'
	@type mode: String
	
	@param width: The averaging width of the slicing operation, see
	L{DataStructures.waveSlice}
	@type width: Integer
	
	@return: A new wave object that contains the sliced data.
	@rtype: L{DataStructures.Wave}"""

	index = DataStructures.waveGetIndicesFromSelection( \
		wave, [selection])[0]
	
	if mode == 'maximum':
		slicePosition = maximum_position(wave.data[index])
	elif mode == 'minimum':
		slicePosition = minimum_position(wave.data[index])
	
	start = wave.x0[dimension] + \
		slicePosition[dimension] * wave.dx[dimension]
	stop = start + 0.9 * wave.dx[dimension]
	result = DataStructures.waveSlice(wave, dimension, \
		start, stop, width = width)
	
	result = DataStructures.waveReduceDimensions(result)
	for label in result.dataLabels:
		DataStructures.waveChangeDataLabel( \
			result, label, label + repr(start))
	
	return result

def waveContrastEvaluation(wave, selection, dimension, \
	mode = 'maximum', linewidth = 1):
	"""Process a 3D stack to evaluate the contrast.
	
	This function will slice the given wave in the given dimension at
	its extremum position according to the mode. The resulting layer
	is then sliced again to obtain two linescans. The contrast is
	found using the formula abs(extremValue - mean) / mean.
	
	@param wave: The data to process. The function is supposed to be
	used with 3D waves, but it will also work with higher dimensional
	waves.
	@type wave: L{DataStructures.Wave}
	
	@param selection: The dataset to use for finding the extremum.
	@type selection: Integer or String
	
	@param dimension: The dimension for the first slicing operation. The
	following slicing operations for the linescans are performed in the
	remaining dimensions 0 and 1.
	@type dimension: Integer
	
	@param mode: Defines wether the maximum or minimum position is
	used for slicing and contrast evaluation. 'maximum' or 'minimum'
	@type mode: String
	
	@param linewidth: The slicing averaging parameter for the slicing
	operations after the first slicing. The first slicing is always
	done with width = 1.
	@type linewidth: Integer
	
	@return: A dictionary consisting of the contrast, the layer
	resulting from the first slicing, and the two lines resulting from
	the following slicing operations.
	{'contrast': Float, 'layer': Wave, 'line1': Wave, 'line2': Wave}
	@rtype: dictionary"""
	
	data = DataStructures.waveGetData(wave, selection)[0]
	mean = data.mean()
	if mode == 'minimum':
		contrast = (mean - data.min()) / mean
	elif mode == 'maximum':
		contrast = (data.max() - mean) / mean
	
	# We need to use the index instead of selection because the name
	# of the dataset changes.
	
	index = DataStructures.waveGetIndicesFromSelection( \
		wave, [selection])[0]
	
	layer = waveSliceAtExtremum(wave, index, dimension, mode)
	line1 = waveSliceAtExtremum(layer, index, 0, mode, \
										width = linewidth)
	line2 = waveSliceAtExtremum(layer, index, 1, mode, \
										width = linewidth)
	
	return {
		'contrast' : contrast,
		'layer': layer,
		'line1': line1,
		'line2': line2}

def waveVectorLength(wave, selection):
	"""Compute the pythagorean sum of the selected datasets.
	
	This function combines the selected datasets to a new wave with
	the same scaling as the given one. The data of the new wave is the
	square root of the sum of the squared data given in wave.
	
	@param wave: The wave to use the data of.
	@type wave: L{DataStructures.Wave}
	
	@param selection: The datasets to use.
	@type selection: List of Integers and Strings,
	see L{DataStructures.waveGetIndicesFromSelection}
	
	@return: A new wave with the computed data.
	@rtype: L{DataStructures.Wave}""" 
	indices = DataStructures.waveGetIndicesFromSelection( \
		wave, selection)
	
	data = wave.data[indices].copy()
	data = data ** 2
	data = data.sum(0)
	data = N.sqrt(data)
	data = data[N.newaxis]
		
	label = 'abs_'
	for i in indices:
		label += wave.dataLabels[i] + '_'
		
	label = label[:-1]
	
	return Wave(data, [label], wave.x0, wave.dx,
		wave.coordinateLabels, wave.iterationMode, False)
		
def generateCube(size, step, centered = False):
	"""Returns a wave that contains a cube-shaped trajectory.
	
	This function will generate x-, y-, and z-coordinates of a
	trajectory that follows a cube of side length size. Each side is
	subdivided with a stepsize of step. If size is not divisible by
	step, the stepsize is adjusted.
	
	The algorithm is not perfect, since some of the corners are visited
	only once, while others are visited more often. However, every
	edge is visited only once, which means that jumps are necessary."""
	
	n = round(size / step)
	correctedStep = size / n
	
	up = N.arange(0, size, correctedStep)
	down = up[-1 : : -1] + correctedStep
	low = N.zeros(n)
	high = N.ones(n) * size
	
	x = N.hstack(( \
		down, low, up, high, high, down, \
		low, up, high, low, low, high))
	
	y = N.hstack(( \
		low, up, high, down, low, low, \
		up, high, down, low, high, high))
	
	z = N.hstack(( \
		high, high, high, high, down, low, \
		low, low, low, up, down, up))
	
	if centered:
		x -= size / 2
		y -= size / 2
		z -= size / 2
	
	data = N.vstack((x, y, z))
	
	return Wave(data, dataLabels = ['x', 'y', 'z'], x0 = [0], \
		dx = [1], coordinateLabels = ['index'])

def generateEllipse(center, d1, d2, phi, frequency, sampleRate, \
	laserPower, clockwise = False):
	"""Generate an elliptical trajectory.
	
	@param center: The center of the ellipse in meters
	@type center: [Float, Float]
	
	@param d1: first diameter
	@type d1: Float
	
	@param d2: second diameter
	@type d2: Float
	
	@param phi: Rotation in radians. If zero, d1 is in x-direction.
	@type phi: Float
	
	@param frequency: Frequency of rotation, in Hertz.
	@type frequency: Float
	
	@param sampleRate: Defines the discretization of the trajectory.
	@type sampleRate: Float
	
	@param clockwise: Defines, in which direction the rotation is
	done.
	@type clockwise: Bool
	
	@param laserPower: constant laser power in milli Watt.
	@type laserPower: Float
	
	@return: A L{DataStructures.Wave} object that represents an
	elliptical trajectory.
	@rtype: 1D-Wave"""
	
	assert len(center) == 2
	nPoints = float(sampleRate) / frequency
	angle = N.linspace(0, 2 * N.pi, nPoints, endpoint = False)
	power = laserPower*N.ones_like(angle)
	
	x = d1 * 0.5 * N.cos(angle)
	y = d2 * 0.5 * N.sin(angle)
	if clockwise:
		y = -y
	
	points = N.matrix(N.vstack((x, y)))
	rotation = N.matrix( \
	 ((N.cos(phi), -N.sin(phi)), \
	 (N.sin(phi), N.cos(phi))))
	points = rotation * points
	points = N.array(points)
	
	center = N.expand_dims(N.array(center), 1)
	points = points + center
	points = N.vstack((points,power))
	
	return Wave(points, ['x', 'y', 'I'], [0], \
	 [1/float(sampleRate)], ['t'], copy = False)
	
def generateLine(center, length, phi, frequency, sampleRate, \
	laserPowerMax, mode = 'constant', gaussianWidth = 1e-6):
	"""Generate a line trajectory.

	@param center: Center of the line in meters.
	@type center: [Float, Float]

	@param length: Length of the line in meters.
	@type length: Float

	@param phi: Rotation in rad (counter clockwise).
	@type phi: Float

	@param frequency: Frequency for linescan in Hz - (end 1 -> end 2 -> end1)/sec.
	Connected with sampleRate and points per line (ppl): ppl = samplerRate/2*frequency.
	@type frequency: Float

	@param sampleRate: Points per second that define/discretize the trajectory.
	Connected with frequency and points per line (ppl): ppl = samplerRate/2*frequency.
	@type sampleRate: Float

	@return: A L{DataStructures.Wave} object that represents a line trajectory.
	@rtype: 1D-Wave"""

	assert len(center) == 2
	nPoints = (float(sampleRate) / frequency / 2.0)
	
	x = N.append(N.linspace(-length/2.0, length/2.0, nPoints, \
		endpoint = True), N.linspace(length/2.0, -length/2.0, nPoints, \
		endpoint = True))
	y = N.append(N.linspace(0, 0, nPoints, endpoint = True),\
	 N.linspace(0, 0, nPoints, endpoint = True))

	# The following part is only good for a 500Hz line trap with Galvos.
	# Ask Matthias for details and
	#
	# 		DON'T DELETE
	#
	# it!

#	xa = N.linspace(-length/2.0, length/2.0, nPoints, \
#		endpoint = True)
#	xb = N.linspace(length/2.0, -length/2.0, nPoints, \
#		endpoint = True)
#	x = N.append(xa, xb)
#	c1 = length*0.3e-3*N.sin(xa/length*10)/(xa/length)*(1+(xa/length*2)**2)
#	c1 = N.roll(c1, N.int(nPoints/65))
#	c2 = -length*0.3e-3*N.sin(xa/length*10)/(xa/length)*(1+(xa/length*2)**2)
#	c2 = N.roll(c2, -N.int(nPoints/65))
#	corr = N.append(c1, c2)
#	y += corr	
	
	# power modulation has to be shifted by x0 for galvos at PFM-EMBL. 
	x0 = 0.095*frequency*2/360*nPoints
	
	if mode == 'constant':
		power = laserPowerMax * N.ones_like(x)
	elif mode == 'GALVO-gaussian':
		powers = laserPowerMax*N.exp(-(x**2)/(2*gaussianWidth**2))
		power = N.roll(powers, N.int(x0))
	elif mode == 'GALVO-invertedGaussian':
		powers = laserPowerMax*N.exp(-(x**2)/(2*gaussianWidth**2))
		power = N.roll(powers, N.int(x0 + nPoints/2.0))	
	elif mode == 'GALVO-hanningBox':
		z = N.append(N.linspace(0, 0, nPoints, endpoint = True),\
	 N.linspace(0, 0, nPoints, endpoint = True))
		h = N.append(N.linspace(0, 0, nPoints, endpoint = True),\
	 N.linspace(0, 0, nPoints, endpoint = True))
		ratio = gaussianWidth/length
		hanningWidth = 2.0/10.0	
		z[(1 - ratio)*nPoints/2:(1 + ratio)*nPoints/2] = 1
		z[(3 - ratio)*nPoints/2:(3 + ratio)*nPoints/2] = 1
		h[(1.0 - hanningWidth/2.0)*nPoints:(1.0 + hanningWidth/2.0)*nPoints] =\
		N.hanning(hanningWidth*nPoints)/(hanningWidth*nPoints/2)
		power = laserPowerMax*N.convolve(h ,z)
		power = N.delete(power, N.s_[N.int(3*nPoints):N.int(4*nPoints)])
		power = N.delete(power, N.s_[0:N.int(nPoints)])
		power = N.roll(power, N.int(x0))
	elif mode == 'AOD-triangle':
		power = laserPowerMax*(-1)*N.abs(x)/(length/2.0)+laserPowerMax
	elif mode == 'AOD-gaussian':
		power = laserPowerMax*N.exp(-(x**2)/(2*gaussianWidth**2))
#		power = N.roll(power, N.int(-0.105*frequency*2/360*nPoints))
	elif mode == 'AOD-hanningBox':
		z = N.append(N.linspace(0, 0, nPoints, endpoint = True),\
	 N.linspace(0, 0, nPoints, endpoint = True))
		h = N.append(N.linspace(0, 0, nPoints, endpoint = True),\
	 N.linspace(0, 0, nPoints, endpoint = True))
		ratio = gaussianWidth/length
		hanningWidth = 2.0/10.0	
		z[(1 - ratio)*nPoints/2:(1 + ratio)*nPoints/2] = 1
		z[(3 - ratio)*nPoints/2:(3 + ratio)*nPoints/2] = 1
		h[(1.0 - hanningWidth/2.0)*nPoints:(1.0 + hanningWidth/2.0)*nPoints] =\
		N.hanning(hanningWidth*nPoints)/(hanningWidth*nPoints/2)
		power = laserPowerMax*N.convolve(h ,z)
		power = N.delete(power, N.s_[N.int(3*nPoints):N.int(4*nPoints)])
		power = N.delete(power, N.s_[0:N.int(nPoints)])
		
	else:
		raise NotImplementedError

	points = N.matrix(N.vstack((x, y)))
	rotation = N.matrix( \
	 ((N.cos(phi), -N.sin(phi)), \
	 (N.sin(phi), N.cos(phi))))
	points = rotation * points
	points = N.array(points)

	center = N.expand_dims(N.array(center), 1)
	points = points + center
	points = N.vstack((points,power))
	
	return Wave(points, ['x', 'y', 'I'], [0], \
	 [1/float(sampleRate)], ['t'], copy = False)
	
def generateRaceTrack(center, dx, dy, phi, frequency, sampleRate,\
		laserPowerMin, laserPowerMax, clockWise = False, mode = 'constant'):
	nPoints = float(sampleRate/frequency)
	angle = N.linspace(0, N.pi, nPoints * N.pi * dy / 2.0 /\
		(N.pi*dy + 2*dx), endpoint = False)
	rotation = N.matrix( \
		((N.cos(phi), -N.sin(phi)), \
   		(N.sin(phi), N.cos(phi))))

	x1 = 0.5 * (dy * (- N.sin(angle)) - (dx - dy))
	y1 = -0.5 * dy * N.cos(angle)
	x2 = N.linspace(-0.5 * (dx - dy), 0.5 * (dx - dy),\
		N.ceil(nPoints * dx / (N.pi*dy + 2*dx)), endpoint = False)
	y2 = N.linspace(0.5 * dy, 0.5 * dy, N.ceil(nPoints * dx /\
		(N.pi*dy + 2*dx)), endpoint = False)
	x3 = 0.5 * (dy * N.sin(angle) + (dx - dy))
	y3 = 0.5 * dy * N.cos(angle)
	x4 = N.linspace(0.5 * (dx - dy), -0.5 * (dx - dy),\
		N.ceil(nPoints * dx / (N.pi*dy + 2*dx)), endpoint = False)
	y4 = N.linspace(-0.5 * dy, -0.5 * dy, N.ceil(nPoints * dx /\
		(N.pi*dy + 2*dx)), endpoint = False)
	xa = N.append(x1, x2)
	xb = N.append(x3, x4)
	x = N.append(xa, xb)
	ya = N.append(y1, y2)
	yb = N.append(y3, y4)
	y = N.append(ya, yb)
	
	if clockWise:
		y = -y

	points = N.matrix(N.vstack((x, y )))
	points = rotation*points
	points = N.array(points)

	center = N.expand_dims(N.array(center), 1)
	points = points + center

	if mode == 'constant':
		power = laserPowerMax * N.ones_like(x)
	elif mode == 'rampToPosX':
		p1 = laserPowerMin * N.ones_like(x1)
		if clockWise:
			p2 = laserPowerMin * N.ones_like(x2)
			p3 = laserPowerMin * N.ones_like(x3)
			p4 = N.linspace(laserPowerMax, laserPowerMin,\
				N.ceil(nPoints * dx / (N.pi*dy + 2*dx)), endpoint = False)
		else:
			p2 = N.linspace(laserPowerMin, laserPowerMax,\
				N.ceil(nPoints * dx / (N.pi*dy + 2*dx)), endpoint = False)
			p3 = laserPowerMin * N.ones_like(x3)
			p4 = laserPowerMin * N.ones_like(x4)
		pa = N.append(p1, p2)
		pb = N.append(p3, p4)
		power = N.append(pa, pb)
	elif mode == 'rampToNegX':
		p1 = laserPowerMin * N.ones_like(x1)
		if clockWise:
			p2 = laserPowerMin * N.ones_like(x2)
			p3 = laserPowerMin * N.ones_like(x3)
			p4 = N.linspace(laserPowerMin, laserPowerMax,\
				N.ceil(nPoints * dx / (N.pi*dy + 2*dx)), endpoint = False)
		else:
			p2 = N.linspace(laserPowerMax, laserPowerMin,\
				N.ceil(nPoints * dx / (N.pi*dy + 2*dx)), endpoint = False)
			p3 = laserPowerMin * N.ones_like(x3)
			p4 = laserPowerMin * N.ones_like(x4)
		pa = N.append(p1, p2)
		pb = N.append(p3, p4)
		power = N.append(pa, pb)
	else:
		raise NotImplementedError
	
	points = N.vstack((points,power))
	
	return Wave(points, ['x', 'y', 'I'], [0], \
	 [1/float(sampleRate)], ['t'], copy = False)

def generateStairCase(baseLevel, max, steps, timeStep, sampleRate):
	"""Generates a power trajectory in the form of a stair case.
	
	This function creates a trajectory with one dataset. The data
	makes jumps between the baseLevel and levels between baseLevel and
	max. This can be used to calibrate a power feedback system.
	
	@param baseLevel: The minimum level from which the jumps are taken.
	@type baseLevel: Float
	
	@param max: The maximum jump level.
	@type max: Float
	
	@param steps: The number of steps the stair case should have. The
	range between baseLevel in max is subdivided into the given number
	of jumps. Since the power is set to baseLevel between every two
	levels, the whole length of the trajectory is 2*steps*timeStep.
	@param steps: Positive Integer
	
	@param timeStep: Defines how long the trajectory shall be constant
	at every level. (Seconds)
	@type timeStep: Float
	
	@param sampleRate: The sample rate of the returned trajectory.
	(Hertz)
	@type sampleRate: Float
	
	@return: A 1D-Wave with one dataset.
	@rtype: 1D-Wave"""
	levels = N.linspace(baseLevel, max, steps + 1)[1:]
	data = N.vstack((N.ones_like(levels) * baseLevel, levels)).T
	samplesPerStep = timeStep * sampleRate
	data = N.repeat(data.ravel(), samplesPerStep)
	return Wave(data[N.newaxis], ['I'], [0], [1/float(sampleRate)], \
		['t'], copy = False)
			
def generateOszillationCalibrationWave(sampleRate, maximumDf, \
	rawOszillationFrequency, xAmplitude, yAmplitude, phase = N.pi / 2):
	"""Generate sinusoidal oszillations that fit to sample rate.
	
	This function generates sinusoidal patterns in x and y with the
	given amplitude and phase. The frequency is chosen according to the
	given sample rate and the desired spectral resolution.
	
	The main aspect of this function is the sampling. For calibration,
	is desirable that the oszillation leads to only *one* peak in the
	power spectrum. Therefor, the oszillation frequency cannot be
	chosen arbitrarily, but the sampleRate and the frequency resolution
	of the spectrum have to be taken into account.
	
	@param sampleRate: The sample rate for input and output (Hertz)
	@type sampleRate: Float
	
	@param maximumDf: The maximum limit for the frequency resolution
	of the spectrum. The chosen frequency resolution (df) will be
	smaller or equal to this value. (Hertz)
	@type maximumDf: Float
	
	@param rawOszillationFrequency: The desired oszillation frequency
	for calibration. The used oszillation frequency will be an
	approximation to this value. (Hertz)
	@type rawOszillation Frequency: Float
	
	@param xAmplitude: The amplitude of the oszillation in x (meter).
	@type xAmplitude: Float
	
	@param yAmplitude: The amplitude of the oszillation in y (meter).
	@type yAmplitude: Float
	
	@param phase: The phase difference of y with respect to x
	(radians).
	@type phase: Float
	
	@return: A Wave objects with two datasets (x, y) that contains the
	desired oszillation pattern.
	@rtype: 1D-L{DataStructures.Wave}"""
	sampleRate = float(sampleRate)
	
	# The number of points in the spectrum must be a power of two:
	nFFT = 2 ** N.ceil(N.log2(sampleRate / maximumDf))

	# This leads to df as frequency resolution:
	df = sampleRate / nFFT

	# choose which frequency point in the spectrum to use.
	specIndex = rawOszillationFrequency / df

	# round to closest power of two,
	# because nFFT has to be divided by it
	# and an integer is necessary for numberOfSamples:
	numberOfSamples = nFFT /  (2 ** N.round(N.log2(specIndex)))

	angle = N.linspace(0, 2 * N.pi, numberOfSamples, endpoint = False)
	x = xAmplitude * N.sin(angle)
	y = yAmplitude * N.sin(angle + phase)
	
	data = N.vstack((x, y))
	return Wave(data, ['x', 'y'], [0], [1 / sampleRate], ['t'])

def sortStreamWave(streamWave, selection, scanWave):
	if hasattr(scanWave, 'referenceInformation'):
		completeScanWave, referenceWave = \
			sortStreamWaveWithReference(streamWave, selection, scanWave)
	else:
		completeScanWave = \
			sortStreamWaveOld(streamWave, selection, scanWave)
		referenceWave = None
	return completeScanWave, referenceWave

def sortStreamWaveWithReference(streamWave, selection, scanWave):
	if scanWave.fastLaserScanInformation.has_key('preludeSamples'):
		prelude = scanWave.fastLaserScanInformation['preludeSamples']
	else:
		prelude = 0
	# ***** generate empty completeScanWave *****
	stepTime = scanWave.fastLaserScanInformation['stepTime']
	samplesPerStep = int(N.round(stepTime / streamWave.dx[0]))
	shape = N.hstack((len(selection), \
		scanWave.shape, samplesPerStep))
	data = N.zeros(shape, dtype = streamWave.data.dtype)
	dataIndices = DataStructures.waveGetIndicesFromSelection( \
		streamWave, selection)
	dataLabels = []
	for i in dataIndices:
		dataLabels.append(streamWave.dataLabels[i])
	x0 = N.hstack((scanWave.x0, 0))
	dx = N.hstack((scanWave.dx, streamWave.dx))
	coordinateLabels = []
	for label in scanWave.coordinateLabels:
		coordinateLabels.append(label)
	coordinateLabels.append('t')
	completeScanWave = Wave(data, dataLabels, x0, dx, \
		coordinateLabels, copy = False, \
		iterationMode = scanWave.iterationMode)

	# ***** generate empty referenceWave *****
	pointsPerPlane = N.array(scanWave.shape)[[0,1]].prod()
	referencePointsPerPlane = pointsPerPlane / scanWave.referenceInformation['period']
	referenceSamples = round(scanWave.referenceInformation['time'] / streamWave.dx[0])
	reference = referenceSamples != 0
	shape = (len(selection) + scanWave.nDims, referencePointsPerPlane, scanWave.shape[2], referenceSamples)
	data = N.zeros(shape, dtype = streamWave.data.dtype)
	dataLabels.extend(scanWave.coordinateLabels)
	referenceWave = Wave(data, dataLabels, [0, scanWave.x0[2], 0], [1, scanWave.dx[2], \
		streamWave.dx[0]], ['index', scanWave.coordinateLabels[2], 't'], copy = False, \
		iterationMode = scanWave.iterationMode)

	stepsPerPlane = N.array(scanWave.shape[:2]).prod()
	referencePointsPerPlane = stepsPerPlane / scanWave.referenceInformation['period']
	samplesPerPlane = stepsPerPlane * samplesPerStep
	samplesPerPlane += referencePointsPerPlane * referenceSamples
	samplesPerPlane += prelude
	numberOfSamples = scanWave.fastLaserScanInformation['samplesPerAcquisition']
	samplesPerPlane = numberOfSamples * N.ceil(samplesPerPlane / numberOfSamples)

	coords = completeScanWave.next()[:-1]
	if reference:
		referenceWave.next()
	index = prelude
	step = 0

	sourceData = streamWave.data[dataIndices]

	while completeScanWave.indices[-1] < 1:
		if step < stepsPerPlane:
			if reference and (step % scanWave.referenceInformation['period'] == 0):
				sink = [range(len(selection))]
				sink.extend(referenceWave.indices[:2])
				sink = tuple(sink)
				source = int(index) + N.arange(referenceSamples, dtype = int)
				referenceWave.data[sink] = sourceData[:, source]
				
				sink = [list(len(selection) + N.arange(len(coords)))]
				sink.extend(referenceWave.indices[:2])
				sink = tuple(sink)
				referenceWave.data[sink] = N.expand_dims(coords, 1)
				
				referenceWave.next()
				index += referenceSamples
					
			sink = [range(len(selection))]
			sink.extend(completeScanWave.indices[:3])
			sink = tuple(sink)
						
			source = int(index) + \
				N.arange(samplesPerStep, dtype = int)
			completeScanWave.data[sink] = sourceData[:, source]
			
			coords = completeScanWave.next()[:-1]
			step += 1
			index += samplesPerStep
		
		else:
			step = 0
			index = completeScanWave.indices[2] * samplesPerPlane
			index += prelude
	
	return completeScanWave, referenceWave

def sortStreamWaveOld(streamWave, selection, scanWave, \
	stepsPerAcquisition = None, stepTime = None):
	
	if stepsPerAcquisition == None:
		stepsPerAcquisition = \
			scanWave.fastLaserScanInformation['stepsPerAcquisition']
	
	if stepTime == None:
		stepTime = scanWave.fastLaserScanInformation['stepTime']
	
	samplesPerStep = int(N.round(stepTime / streamWave.dx[0]))
	shape = N.hstack((len(selection), \
		scanWave.shape, samplesPerStep))
	
	data = N.zeros(shape, dtype = streamWave.data.dtype)
	dataIndices = DataStructures.waveGetIndicesFromSelection( \
		streamWave, selection)
	dataLabels = []
	for i in dataIndices:
		dataLabels.append(streamWave.dataLabels[i])
	x0 = N.hstack((scanWave.x0, 0))
	dx = N.hstack((scanWave.dx, streamWave.dx))
	coordinateLabels = []
	for label in scanWave.coordinateLabels:
		coordinateLabels.append(label)
	coordinateLabels.append('t')
	
	completeScanWave = Wave(data, dataLabels, x0, dx, \
		coordinateLabels, copy = False, \
		iterationMode = scanWave.iterationMode)
	
	stepsPerPlane = shape[1:3].prod()
	samplesPerPlane = samplesPerStep * stepsPerAcquisition * \
		N.ceil(float(stepsPerPlane) / stepsPerAcquisition)
	
#	coords = completeScanWave.next()
	completeScanWave.next()
	step = 0
	
	sourceData = streamWave.data[dataIndices]
	
	while completeScanWave.indices[-1] < 1:
		if step < stepsPerPlane:
			
			sink = [range(len(selection))]
			sink.extend(completeScanWave.indices[:3])
			sink = tuple(sink)
						
			source = int(completeScanWave.indices[2] * \
				samplesPerPlane) + int(step * samplesPerStep) \
				+ N.arange(samplesPerStep, dtype = int)
			
			completeScanWave.data[sink] = sourceData[:, source]
			
			completeScanWave.next()
			step += 1
		
		else:
			if step < stepsPerAcquisition * \
				N.ceil(float(stepsPerPlane) / stepsPerAcquisition):
				step += 1
			else:
				step = 0
	
	return completeScanWave

def sortStreamWaveInChunks(streamName, scanWave, \
	stepsPerAcquisition = None, stepTime = None):
	"""Read acquired voltage data and sort it corresponding to a scan.
	
	@param streamName: The filename of the streamed voltage data. Do
	not add the .MicPyVoltage extension.
	@type streamName: String
	
	@param scanWave: The wave object that has the shape of the scan.
	Typically this is an object originating from a
	L{Microscopes.PFMWithLaserScanner}-laserScanWaves-list.
	@type scanWave: L{DataStructures.Wave}
	
	@param stepsPerAcquisition: The number of scan steps that were
	taken during one scopeManager acquisition. If None is passed, the 
	value is taken from scanWave.fastLaserScanInformation.
	@type stepsPerAcquisition: Integer
	
	@param stepTime: The time for one step in seconds. If None is
	passed, the value is taken from scanWave.fastLaserScanInformation.
	@type stepTime: Float
	
	@return: A wave object that contains the complete scan. It has the
	datasets from the voltage stream, three spatial and one temporal
	dimension. The temporal dimension is use to designate the time at
	each scan point.
	@rtype: 4D-L{DataStructures.Wave}"""

	if stepsPerAcquisition == None:
		stepsPerAcquisition = \
			scanWave.fastLaserScanInformation['stepsPerAcquisition']
	if stepTime == None:
		stepTime = scanWave.fastLaserScanInformation['stepTime']

	streamWave, streamFile = Utilities.waveFrom1dStream( \
		streamName, noData = True)

	samplesPerStep = int(N.round(stepTime / streamWave.dx[0]))
	shape = N.hstack((len(streamWave.dataLabels), \
		scanWave.shape, samplesPerStep))
	
	data = N.zeros(shape, dtype = streamWave.data.dtype)
	dataLabels = streamWave.dataLabels
	x0 = N.hstack((scanWave.x0, 0))
	dx = N.hstack((scanWave.dx, streamWave.dx))
	coordinateLabels = []
	for label in scanWave.coordinateLabels:
		coordinateLabels.append(label)
	coordinateLabels.append('t')
	
	completeScanWave = Wave(data, dataLabels, x0, dx, \
		coordinateLabels, copy = False, \
		iterationMode = scanWave.iterationMode)
	
	stepsPerPlane = shape[1:3].prod()
	samplesPerPlane = samplesPerStep * stepsPerAcquisition * \
		N.ceil(float(stepsPerPlane) / stepsPerAcquisition)
	
	completeScanWave.next()
	step = 0
	chunksize = 10000
	nCh = len(streamWave.dataLabels)
	data = N.zeros((nCh, 0))
	offset = 0

	M.getApp().initGauging('sortStreamWaveInChunks')
	end = samplesPerStep * N.prod(scanWave.shape)

	while completeScanWave.indices[-1] < 1:
		if step < stepsPerPlane:
			sink = [range(len(completeScanWave.dataLabels))]
			sink.extend(completeScanWave.indices[:3])
			sink = tuple(sink)
					
			source = int(completeScanWave.indices[2] * \
				samplesPerPlane) + int(step * samplesPerStep) \
				+ N.arange(samplesPerStep, dtype = int) - offset

			if source[-1] >= data.shape[1]:
				newData = N.fromfile(streamFile, count = chunksize).reshape(-1, nCh)
				newData = newData.transpose()
				data = N.hstack((data, newData))
		
			completeScanWave.data[sink] = data[:, source]
		
			data = data[:, source[-1] + 1:].copy()
			offset += source[-1] + 1
			try:
				M.getApp().gauge(float(offset) / end)
			except StopIteration:
				M.getApp().endGauging()
				del completeScanWave
				raise StopIteration
	
			completeScanWave.next()
			step += 1		
		else:
			if step < stepsPerAcquisition * \
				N.ceil(float(stepsPerPlane) / stepsPerAcquisition):
				step += 1
			else:
				step = 0
	M.getApp().endGauging()
	return completeScanWave

def sortMultiplexedEmptyScan(wave, shift):
	DataStructures.waveReset(wave)
	data = wave.data.copy()
	i = 0
	for coords in wave:
		if wave.indices[-1] > 0:
			DataStructures.waveReset(wave)
			break
		elif wave.indices[0] == 0:
			source = [range(wave.shape[0])]
			source.extend(wave.indices[1:-1])
			source = tuple(source)
			for ch in range(len(wave.dataLabels)):
				roll = -((-1) ** i) * shift
				data[ch][source] = N.roll(data[ch][source], roll, 0)
			i += 1
	
	return Wave(data, wave.dataLabels, wave.x0, wave.dx, \
		wave.coordinateLabels, copy = False)

def sortSurfaceApproach(scan, data):
	"""Sort the data generated during a PFM.approachSurface.
	
	This function reads scan.indices to find out at which scan position
	the surface was reached. Only th data before this event is used.
	It is the reshaped to reflect the movement of the positioner during
	the surface approach. 
	
	@param scan: The scan wave of the surface approach.
	@type scan: L{DataStructures.Wave}
	
	@param data: The streaming data acquired during the surface 
	approach.
	@type data: L{DataStructures.Wave}
	
	@return: The relevant data sorted according to the movements of the
	positioner.
	@rtype: L{DataStructures.Wave}"""
	
	x0 = [scan.x0[2], 0]
	dx = [scan.dx[2], data.dx[0]]
	coordinateLabels = [scan.coordinateLabels[2], data.coordinateLabels[0]]

	nPositions = scan.indices[2]
	samplesPerPosition = scan.scopeManagerSettings['numberOfSamples']
	d = data.data[:, :nPositions * samplesPerPosition]
	d = d.reshape([len(data.dataLabels), nPositions, samplesPerPosition])

	return Wave(d, data.dataLabels, x0, dx, coordinateLabels)

def analyzeSurfaceApproach(approachData, select, p):
	"""Perform statistic analysis of surface approach data.
	
	This function finds the min, mean, and max of the approach data
	along dimension 1 in the given dataset. Additionally the p-quantile
	is computed.
	
	Then two linear fits are performed. The first one according to the
	mean values, the second according to the quantile values.
	
	@param approachData: Sorted surface approach fluctuation data as
	received from sortSurfaceApproach.
	@type approachData: L{DataStructures.Wave}
	
	@param select: The dataset to use.
	@type select: Integer or String
	
	@param p: The value of the quantile to compute.
	@type p: Float 0 < p < 1
	
	@return:
	'stats' : Wave with statistics of the approach data and
	linear fits to the average and the quantile
	'meanSensitivity' : slope of the mean fit
	'quantileSensitivity' : slope of the quantile fit"""
	
	data = DataStructures.waveExtractDatasets(approachData, [select])

	minData = data.data[0].min(1)
	meanData = data.data[0].mean(1)
	maxData = data.data[0].max(1)

	quantile = waveQuantile(data, [0], 1, p)

	x = DataStructures.waveGetCoordinates(quantile)[0]
	paramsMean = N.polyfit(x, meanData, 1)
	paramsQuantile = N.polyfit(x, quantile.data[0], 1)
	meanFit = N.polyval(paramsMean, x)
	quantileFit = N.polyval(paramsQuantile, x)

	resultData = N.vstack([
		minData,
		meanData,
		maxData,
		quantile.data[0],
		meanFit,
		quantileFit])
		
	l = data.dataLabels[0] + '_'
	dataLabels = [
		l + 'min', 
		l + 'mean',
		l + 'max', 
		quantile.dataLabels[0], 
		l + 'meanFit',
		l + 'quantileFit']

	stats = Wave(resultData, dataLabels, [approachData.x0[0]], \
		[approachData.dx[0]], [approachData.coordinateLabels[0]])

	return {
		'stats' : stats,
		'meanSensitivity' : paramsMean[0],
		'quantileSensitivity' : paramsQuantile[0]}

def waveFourier2d(wave, inverse = False, dtype = N.complex128):
	origin = DataStructures.waveGetOrigin(wave)[0:2]
	# Make sure that both shifts are possible (exclude NaN)
	assert N.isfinite(origin).all()

	if(wave.nDims == 2):
		spacialData = wave.data[:, :, :, N.newaxis]
	else:
		spacialData = wave.data
	
	freqData = N.zeros(spacialData.shape, dtype)
	
	for dataSetIndex in range(spacialData.shape[0]):
		for zIndex in range(spacialData.shape[3]):
			data = shift(spacialData[dataSetIndex, :, :, zIndex], origin)
			if inverse:
				data = N.fft.ifft2(data)
			else:
				data = N.fft.fft2(data)
			freqData[dataSetIndex, :, :, zIndex] = \
				shift(data.astype(dtype), -origin)
	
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
		result = Wave(freqData[:, :, :, 0], wave.dataLabels, k0, dk, \
			wave.coordinateLabels)
	else:
		dk = N.hstack((dk, wave.dx[2]))
		k0 = N.hstack((k0, wave.x0[2]))
		result = Wave(freqData, wave.dataLabels, k0, dk, \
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
	(kx, ky) = DataStructures.waveGetCoordinates(spectrum)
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
		propSpectrumWave = Wave(propSpectrum, spectrum.dataLabels, \
			spectrum.x0, spectrum.dx, spectrum.coordinateLabels, copy = False)
		
		propField = waveFourier2d(propSpectrumWave, inverse = True, \
			dtype = dtype)
		propFieldData[:, :, :, zIndex] = propField.data

	x0 = N.hstack((field.x0, z0))
	dx = N.hstack((field.dx, dz))
	coordinateLabels = list(field.coordinateLabels)
	coordinateLabels.append('z')
	propFieldWave = Wave(propFieldData, field.dataLabels, x0, dx, \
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
	
	coords = DataStructures.waveGetCoordinates(wave)
	(r, phi, theta) = carthesianCoordinatesToSpherical(coords)

	eR = Wave(coords / r, \
		['xComponent', 'yComponent', 'zComponent'], \
		wave.x0, wave.dx, wave.coordinateLabels)

	ePhiData = N.array((-N.sin(phi), N.cos(phi), N.zeros_like(phi)))
	ePhi = Wave(ePhiData, \
		['xComponent', 'yComponent', 'zComponent'], \
		wave.x0, wave.dx, wave.coordinateLabels)

	eThetaData = N.array((r * N.cos(phi) * N.cos(theta), \
		r * N.sin(phi) * N.cos(theta), -r * N.sin(theta)))
	norm = N.sqrt((eThetaData ** 2).sum(0))
	eTheta = Wave(eThetaData / norm, \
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
	sphere = DataStructures.generateWaveStartStop( \
		-(radius + dx) * N.ones(3), (radius + dx) * N.ones(3), dx, \
		'straight')
	
	x, y, z = DataStructures.waveGetCoordinates(sphere)
	r = (x ** 2) + (y ** 2) + (z **2)
	
	sphere.data = N.where(r <= radius ** 2, 1.0, 0.0)[N.newaxis]
	DataStructures.waveChangeDataLabel(sphere, 'dummy', 'value')
	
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
	sphere = DataStructures.generateWaveStartStop( \
		-(radius + dx) * N.ones(3), (radius + dx) * N.ones(3), dx, \
		'straight')

	x, y, z = DataStructures.waveGetCoordinates(sphere)
	r = (x ** 2) + (y ** 2) + (z ** 2)
	sphere.data = N.where( \
		(r <= radius ** 2) & (r > (radius - (2 * dx.max())) ** 2), \
		1, 0)[N.newaxis]

	DataStructures.waveChangeDataLabel(sphere, 'dummy', 'value')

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
	m2 = N.abs(m) ** 2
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
	aperture = Wave(data, ['Ex', 'Ey', 'Ez'], [-kMax, -kMax], [dk, dk], ['kx', 'ky'])
	
	(kx, ky) = DataStructures.waveGetCoordinates(aperture)
	kx3 = N.repeat(kx[N.newaxis], 3, 0)
	ky3 = N.repeat(ky[N.newaxis], 3, 0)
	
	if transmission:
		aperture.data *= transmission(kx3, ky3, kn)
	
	if apodisation:
		aperture.data *= apodisation(kx3, ky3, k0)
	
	aperture.data *= polarizationFunction(kx, ky, k0)
	
	aperture.data = N.where(N.sqrt(kx3 ** 2 + ky3 ** 2) < k0 * sinAlpha, aperture.data, 0)
	
	return aperture

class FFTW:
	"""
		
	"""
	def __init__(self,dataPoints):
		
		self.fftw3f = C.cdll.LoadLibrary("libfftw3f-3.dll")
		#erstellung des Arrays
		self.dataPoints = dataPoints
		ff_array_model = C.c_float*2
		ff_array_model = ff_array_model*dataPoints
		self.ff_array_X = ff_array_model()
		self.ff_array_K = ff_array_model()
		self.createPlan1D(self.ff_array_X, self.ff_array_K, dataPoints)
		
	def createPlan1D(self, Xraum, Kraum, dataPoints):
		plan_model = C.c_int32*2
		self.plan = plan_model()
		self.plan[1] = self.fftw3f.fftwf_plan_dft_3d(1,1,dataPoints,\
						Kraum,Xraum,1,0) # backward = 1 , fftwf_measure = 0U
		self.plan[0] = self.fftw3f.fftwf_plan_dft_3d(1,1,dataPoints\
												,Xraum,Kraum,-1,0)# forward = -1
	
	def NumpyToComplex(self, nump):
		
		assert nump.shape[0] == self.dataPoints
		for i in range(0,self.dataPoints):
			self.ff_array_X[i][0] = C.c_float(nump[i])
			self.ff_array_X[i][1] = 0
	
	def X_ComplexToNumpy(self):
		nump_real   = N.zeros(self.dataPoints,dtype = float)
		nump_img	= N.zeros(self.dataPoints,dtype = float)
		for i in range(0,self.dataPoints):
			nump_real[i]	= self.ff_array_X[i][0]
			nump_img[i]	 = self.ff_array_X[i][1]
		return nump_real,nump_img
	
	def K_ComplexToNumpy(self):
		nump_real   = N.zeros(self.dataPoints,dtype = float)
		nump_img	= N.zeros(self.dataPoints,dtype = float)
		for i in range(0,self.dataPoints):
			nump_real[i]	= self.ff_array_K[i][0]
			nump_img[i]	 = self.ff_array_K[i][1]
		return nump_real,nump_img
	
	def AutoCorr(self,numpArray):
		self.NumpyToComplex(numpArray)
		self.fftw3f.fftwf_execute(self.plan[0])
		#return self.K_ComplexToNumpy()
		
		
		
		for i in range(0, self.dataPoints):
			buffer = self.ff_array_K[i][0]
			self.ff_array_K[i][0] = self.ff_array_K[i][0]*\
				self.ff_array_K[i][0] + self.ff_array_K[i][1]\
					*self.ff_array_K[i][1] 
			self.ff_array_K[i][1] = 0
			"""buffer*self.ff_array_K[i][1]*2"""
		
		self.fftw3f.fftwf_execute(self.plan[1])
		
		return self.X_ComplexToNumpy()	

class Axicon:
	"""Class that represents a phase axicon.
	
	Use this class to compute and display cone shaped phases to an
	SLM window."""
	# This class should be implemented as a method of class Hologram
	def __init__(self, slmWindow, dimensions = (1024, 768), \
		rPeriod = 10, center = (0, 0)):
		"""
		@param slmWindow: The window to display this axicon in.
		@type slmWindow: L{Display.VTK2dWindow}
		
		@param dimensions: The size of the pattern in columns / rows.
		@type dimensions: 2-element list of Integers
		
		@param rPeriod: See L{computePattern}
		@type rPeriod: Float
		
		@param center: See L{computePattern}
		@type center: 2-element list of Integers"""
		
		self.slmWindow = slmWindow
		self.dimensions = N.array(dimensions)
		
		x, y = N.meshgrid(range(dimensions[0]), range(dimensions[1]))
		
		self.x = x - (dimensions[0] / 2)
		self.y = y - (dimensions[1] / 2)
		self.r = N.sqrt(self.x**2 + self.y **2)
		
		self.computePattern(center, rPeriod)
	
	def computePattern(self, center, rPeriod):
		"""Compute the axicon pattern with the given parameters.
		
		This method will assign self.rawAxicon, self.modAxicon and
		self.data with the shifted cone axicon, blazed axicon, and
		scaled axicon (0..255), respectively.
		
		@param center: Shifts the center of the axicon relative to the
		center of dimensions. x/y
		@type center: 2-element list of Integers
		
		@param rPeriod: The two-pi period of the axicon. The structure
		will have a periodicity of rPeriod. During one period the
		value will rise from zero to 255. Set rPeriod to
		max(dimensions) in order to have no modulus effect.
		@type rPeriod: Float"""
		rmax=N.sqrt(((self.dimensions / 2)**2).sum())
		rnorm=self.r / rmax
		
		axiconMaxPhase = rPeriod/rmax
		self.rawAxicon = N.roll(N.roll(rnorm, center[0], 1), center[1], 0)
		self.modAxicon = N.mod(self.rawAxicon, axiconMaxPhase) / axiconMaxPhase * 255
		self.data = self.modAxicon.astype(N.uint16)
	
	def show(self):
		"""Shows the axicon in the associated window.
		
		This method will pass self.data to the VTK2dWindow that was
		specified in the constructor."""
		self.slmWindow.setData(self.data)
		self.slmWindow.render()

class Hologram:
	"""Hologram superclass.
	
	"""
	
	def __init__(self, size):
		"""Constructor.
		
		@param size: Size of the hologram
		@type size: 2-tuple int"""
		
		self.size = size
		self.dataArray = N.ones(size, dtype=N.uint16)

class MiSerBHologramMgr:
	"""class to use the MiSerBHologram to create Holograms and store its settings!"""	
	def __init__(self,miserbHologram):
		self.holograms 	= {}
		self.hologram	= miserbHologram
		self._countAxicon			= 0
		self._countSphericalLens	= 0
		
	def createAxiconHologram(self,gratingPeriod,gratingAngle,AxiconPeriod, lutMax,\
							name = None,
							maskType = 0, r1 = 0,r2 =384, lp = 0, waveLength = None, store = False):
		"""
		@param maskType: 	0 : circularMask
							1 : random Circular Mask 
		"""
		#create a new dictionary entry as a dictionary with
		#the settings of the hologram
		
		self.hologram.compGrating(gratingPeriod,gratingAngle)
		self.hologram.lutMax		= lutMax
		self.hologram.genAxicon(AxiconPeriod)
		
		
		if maskType == 0:
			self.hologram.compCircMask(r1,r2)
			mask =  self.hologram.mask.copy() 
			
	
		elif maskType == 1:
			self.hologram.compRndCircMask(r1,r2,lp)
			mask = self.hologram.maskRnd.copy()
		
		self.hologram.genHologramWMask(mask, self.hologram.grating)
		self.hologram.show(lutMax = self.hologram.lutMax)
		
		if store == True:		
			if name == None:
				name = "Axicon" + str(self._countAxicon) 
				self._countAxicon += 1
				
			self.holograms[name] 		= {}
			
			hEntry = self.holograms[name]
			hEntry['name'] 				= name
			hEntry['type'] 				= 'axicon'
			hEntry['lutMax']			= self.hologram.lutMax
			hEntry['Axicon Period']		= AxiconPeriod
			hEntry['grating Period'] 	= gratingPeriod
			hEntry['grating Angle'] 	= gratingAngle
			hEntry['grating'] 			= self.hologram.grating.copy()
			
			if maskType == 0:
				hEntry["mask Type"]		="Circular Mask"
				hEntry["mask r1"]		= r1
				hEntry["mask r2"]		= r2
				hEntry["mask data"]		= mask
				
		
			elif maskType == 1:
				hEntry["mask Type"]		="Random Circular Mask"
				hEntry["mask r1"]		= r1
				hEntry["mask r2"]		= r2
				hEntry["mask lp"]		= lp
				hEntry["mask data"]		= mask
				hEntry["wavelength"] 	= waveLength
			
			#self.hologram.genHologramWMask(hEntry["mask"]["data"], hEntry['grating'])
			hEntry["hologram"]			= self.hologram.hologram.copy()
	
	def createSphericalLensHologram(self,gratingPeriod,gratingAngle,\
								Phase_SphericalLens,\
							lutMax, name = None,rMax_SphericalLens = 512,\
							maskType = 0, r1 = 0,r2 =384, lp = 0, waveLength = None,store = False):
		"""
		@param maskType: 	0 : circularMask
							1 : random Circular Mask 
		"""
		#create a new dictionary entry as a dictionary with
		#the settings of the hologram
		
		self.hologram.compGrating(gratingPeriod,gratingAngle)
		self.hologram.lutMax		= lutMax
		#self.hologram.genAxicon(AxiconPeriod)
		self.hologram.genSphericalLens(Phase_SphericalLens, rMax_SphericalLens)
				
		
		if maskType == 0:
			self.hologram.compCircMask(r1,r2)
			mask =  self.hologram.mask.copy() 
			
	
		elif maskType == 1:
			self.hologram.compRndCircMask(r1,r2,lp)
			mask = self.hologram.maskRnd.copy()
		
		self.hologram.genHologramWMask(mask, self.hologram.grating)
		self.hologram.show(lutMax = self.hologram.lutMax)
		
		
		if store == True:
			if name == None:
				name = "SphericalLens" + str(self._countSphericalLens) 
				self._countSphericalLens += 1
				
			self.holograms[name] 		= {}
			
			hEntry = self.holograms[name]
			hEntry['name'] 				= name
			hEntry['type'] 				= 'Spherical Lens'
			hEntry['lutMax']			= self.hologram.lutMax
			hEntry['phase Spherical Lens']	= Phase_SphericalLens
			hEntry['rMax Spherical Lens']	= rMax_SphericalLens
			
			hEntry['grating Period'] 	= gratingPeriod
			hEntry['grating Angle'] 	= gratingAngle
			hEntry['grating'] 			= self.hologram.grating.copy()
			
			if maskType == 0:
				hEntry["mask Type"]		="Circular Mask"
				hEntry["mask r1"]		= r1
				hEntry["mask r2"]		= r2
				hEntry["mask data"]		= mask
				
		
			elif maskType == 1:
				hEntry["mask Type"]		="Random Circular Mask"
				hEntry["mask r1"]		= r1
				hEntry["mask r2"]		= r2
				hEntry["mask lp"]		= lp
				hEntry["mask data"]		= mask
			if waveLength:
				hEntry["wavelength"] 	= waveLength
			
			#self.hologram.genHologramWMask(hEntry["mask"]["data"], hEntry['grating'])
			hEntry["hologram"]			= self.hologram.hologram.copy()
			
class MiSerBHologram(Hologram):
	"""Hologram generation for use in MiSerB. """
	
	def __init__(self, slmWindow, \
					size = Settings.Devices.SLM.LCR2500.dimensions, \
					centre = (0,0)):
		"""Constructor
		
		@param size: set by default to the size of our SLM
		@param centre: centre (row/column) of the holograms on the SLM 
		positive x/y-Values shift down/rightwards"""
		
		
		Hologram.__init__(self, size)
		
		self.slmWindow = slmWindow
		self.compCartCoordSys(centre)
		self.compCircCoordSys()
		
		####2010-09-22 PhilippS
		self.CoordSys 			= {}	#coordSystem type and settings
		self.grating			= {}	#grating 
		self.mask				= {}	#masktype and settings
		self.lens				= {}	#type of hologram
		
	
	def getHoloInformation(self):
		"""returns info about the hologram as a dictionary"""
		info = {}
		for key in self.CoordSys.keys():
			info[key] = self.CoordSys[key]
			
		for key in self.grating.keys():
			info[key] = self.grating[key]
		
		for key in self.mask.keys():
			info[key] = self.mask[key]
			
		for key in self.lens.keys():
			info[key] = self.lens[key]
		
		return info
		
	def compCartCoordSys(self, centre=(0,0), angles=(0,3)):
		""" Computes a cartesian coordinate System
		 
		@param centre: Shifts the center of the axicon relative to the
		center of dimensions. row/column (y/x)
		@type center: 2-tuple 	
		@param angle: To scale the coordinate system in order to 
		compensate for illumination of the slm under the given angles 
		in degrees in the vertical and horizontal
		@type center: 2-tuple """	
		
		self.centre = centre
		self.angles = angles
		
		x, y = N.meshgrid(range(self.size[1]),	range(self.size[0]))
		
		self.cx = (self.size[1] / 2.0) - self.centre[1]
		self.cy = (self.size[0] / 2.0) - self.centre[0]
		
		self.x = (x - self.cx) * (1 + N.sin(angles[1] / 180. * N.pi))
		self.y = (y - self.cy) * (1 + N.sin(angles[0] / 180. * N.pi))
		
		self.rMaxSym = min(self.cx, self.cy, \
								self.size[1] - self.cx, \
								self.size[0] - self.cy)
		
	def compCircCoordSys(self):
		""" Computes a circular coordinate System 

		@param centre: Shifts the center of the axicon relative to the
		center of dimensions. row/column
		@type center: 2-tuple """
		
		self.r = N.sqrt(self.x**2 + self.y **2)
		self.rMax = N.min(self.size) / 2
		phi = N.arctan((self.y+0.5)/(-self.x-0.5)) \
			+ N.where(self.x>=0,N.pi,0) + N.pi/2.0
		self.phi = phi / (2.0*N.pi) * 360
	
	def compTiltCoordSys(self, angle):
		""" Computes a cartesian coordinate system titled by angle (deg)
		anti-clockwise relative to the vertical axis (row/x) 	
		 
		@param centre: Shifts the center of the axicon relative to the
		center of dimensions. row/column
		@type center: 2-tuple """
		radAng = angle / 180.0 * N.pi
		
		self.tiltX = self.x * N.cos(radAng) - self.y * N.sin(radAng)
		self.tiltY = self.x * N.sin(radAng) + self.y * N.cos(radAng)

		self.tiltAngleRad = radAng
		self.tiltAngle = angle
	
	def compGrating(self, period, angle):
		""" Creates self.grating with given period and angle 
		Uses self.x, self.y and turned by given angle
		"""
		
		radAng = (angle - 90.0) / 180.0 * N.pi
		self.grating = N.mod(self.x * N.cos(radAng) - self.y * \
			N.sin(radAng), period) / float(period) * 255.0

	def compCircMask(self, r1, r2):
		""" Generates a ring mask
		Stores it in self.mask
		The ring aperture is 1 in between r1 and r2
		"""
		circAp = N.where(self.r > r1, 1, 0) * N.where(self.r < r2, 1, 0)
		self.mask = circAp
	
	def compRectMask(self, width, height):
		""" Generates a slit mask
		Stores it in self.mask
		width give the lateral dimension (x)
		"""
		m1 = N.where(N.abs(self.tiltX) < width/2, 1, 0)
		m2 = N.where(N.abs(self.tiltY) < height/2, 1, 0)
		self.mask = m1*m2

	def compSektorMask(self, interval=22, angle=0, \
			grPeriod=4.0, grAngle=90):
		""" Generates a Sector Amplitude Mask
		Stores it in self.mask
		@param interval: interval in degrees (0 to +180)
			Examples: NA=0.5 -> a = 22 deg -> interval = 44deg
		"""
		phi=self.phi
		
		sectorAp = N.where( \
			N.abs(N.mod(phi+angle,180) - 90) < 90 - interval, 0, 1)
		
		self.mask = sectorAp

	def compRndRectMask(self, width, height, lp):
		""" Generate a random pixel distribution density rect mask
		"""
		self.compRectMask(width, height)
		self.compLPMask(self.mask, lp)
		self.compRNDMask(self.maskLP)
	
	def compRndCircMask(self, r1, r2, lp):
		""" Generate a random pixel distribution density circ mask
		"""
		self.compCircMask(r1, r2)
		self.compLPMask(self.mask, lp)
		self.compRNDMask(self.maskLP)

	def compLPMask(self, mask, w):
		""" Generate a low passed mask
		"""
		x=self.x
		y=self.y
		r=self.r
		self.compCartCoordSys((0,0),(0,0))
		self.compCircCoordSys()
		lp = N.exp(-(self.r/w)**2)
		self.x=x
		self.y=y
		self.r=r
		maskLP = N.fft.fftshift( \
			N.abs(N.fft.ifft2(N.fft.fft2(mask) * N.fft.fft2(lp))))
		self.maskLP = maskLP / maskLP.max()

	def compRNDMask(self, mask):
		""" Generate a random pixel distribution density mask
		"""
		wx = self.x.shape[0]
		wy = self.x.shape[1]
		randomArr=N.random.rand(wx, wy)
		self.maskRnd=N.where(mask > randomArr,1,0)
		
	def genAxicon(self, period):
		"""Compute the axicon pattern with the given parameters.
		
		The Axicon uses self.r as coordinate system
		
		@param period: The two-pi period of the axicon. The structure
		will have a periodicity of period. During one period the
		value will rise from zero to 255. Set period to
		max(dimensions) in order to have no modulus effect.
		@type period: Float"""
		
		#axicon = (period - N.mod(self.r, period)) / float(period) * 255.0
		axicon = N.mod(-self.r, period) / float(period) * 255.
				
		self.dataArray = axicon.astype(N.uint16)
	
	def genAxiconWithLens(self, period, phase, rMax):
		""" Generate an Axikon hologram and superposes with
	   a spherical convex lens phase
		"""
		
		axicon = N.mod(self.r, period) / float(period) * 255.0
		sphLens = phase - phase * (self.r/rMax)**2
		sphLens = N.where(sphLens>0, 1-N.mod(sphLens, 1), 0) * -255.0
		axWLens = N.mod(axicon + sphLens, 255)
		self.dataArray = axWLens.astype(N.uint16)
		
	def genAxiconBinary(self, period, invert=False, minPhase=0,):
		"""Computes a binary axicon pattern with periodicity given
		by beriod. The phase shift is 256/2=128 gray levels. The smaller
		phase shift is given by minPhase"""
		
		binAxicon = N.where( \
			N.mod(self.r, period) > period/2.0, \
			0 , 1)
		if invert:
			binAxicon *= -1
			binAxicon += 1
		
		binAxicon *= 128
		binAxicon += minPhase
		
		binAxicon[0,0] = 255
		binAxicon[1,0] = 0 # asserts correct grey-scale representation
		
		self.dataArray = binAxicon.astype(N.uint16)
	
	def genSphericalLens(self, phase, rMax):
		""" Generates a spherical lens phase pattern
		
		@param phase: Maximum phase (multiples of 2Pi) of the lens. 
		Phase difference between the border and the center of 
		the pattern
		@type phase: Float""" 
		
		
		# old approach
		#minR = self.rMax
		#s = (minR**2 - phase**2) / 2.0 / phase
		#rLens = phase + s
		#dataArray = N.sqrt(rLens**2 - self.r**2) - s
		self.rSphLens = rMax
		self.phSphLens = phase
		
		sphLens = phase - phase * (self.r / float(rMax))**2
		
		self.dataArray = N.where(sphLens>0, N.mod(sphLens, 1), 0) * 255
	
	def genCylindricalLens(self, phase, rMax):
		""" Generates a cylindrical lens phase pattern
		
		@param phase: Maximum phase (multiples of 2Pi) of the lens. 
		Phase difference between the nearest border and the center of 
		the pattern
		@type phase: Float""" 
		
		#s = (minR**2 - phase**2) / (2*phase)
		#rLens = phase + s
		#cylLens = N.sqrt(rLens**2 - self.tiltX**2) - s
		#cylLens = N.where(cylLens>0, cylLens, 0)
			
		#self.wCylLens = rMax*2
		#self.phyCylLens = phase 
		
		cylLens = phase - phase * (self.tiltX / (float(rMax)))**2
		
		self.dataArray = (1 - N.where(cylLens > 0, N.mod(cylLens, 1), \
										0)) * 255
	
	def genHologramWMask(self, mask, grating):
		""" Shows the hologram with grating and multiplied with a mask 
		"""
		
		self.hologram = mask * N.mod(self.dataArray + grating, 255.0)
				
	def applyRingApertureWGrating(self, r1, r2, period=4.0, angle=90):
		""" Applies a ring aperture and a grating to self.dataArray
		The ring aperture is 1 in between r1 and r2
		It is multiplied with the hologram's dataArray
		The inverse ring aperture is multiplied with a grating with 
		period and angle given and added to the hologram's dataArray 
		"""
		radAng = (angle - 90.0) / 180.0 * N.pi
		circAp = N.where(self.r > r1, 1, 0) * N.where(self.r < r2, 1, 0)
		grating = N.mod(self.x*N.cos(radAng)-self.y*N.sin(radAng),\
			period) / float(period) * 255.0
		newDataArray = circAp * self.dataArray + (1 - circAp) * grating
		self.dataArray = newDataArray

	def applyCircApertureWGrating(self, radius, period=4.0, angle=90):
		"""Generates a circular Aperture and overlays it with the 
		existing hologram data
		@param period: periodicity of the grating in pixels - 
		higher values increas distance of the spot from the optical axis 
		lower values increase diffraction efficiency  
		@type period: Float """
		
		radAng = (angle - 90.0) / 180.0 * N.pi
		circAp = N.where(self.r > radius, 0, 1)
		
		grating = N.mod(self.x*N.cos(radAng)-self.y*N.sin(radAng), \
							period) / float(period) * 255.0
		
		newDataArray = circAp * self.dataArray + (1 - circAp) * grating
						
		self.dataArray = newDataArray
										
	def applyRectApertureWGrating(self, (xWidth, yWidth)=(0,0), \
										grPeriod=4.0, grAngle=90):
		"""Generates a circular Aperture and overlays it with the 
		existing hologram data
		@param period: periodicity of the grating in pixels - 
		higher values increas distance of the spot from the optical axis 
		lower values increase diffraction efficiency  
		@type period: Float """
		
		if (xWidth==0):
			xWidth=self.rMaxSym * 2
			
		if (yWidth==0):
			yWidth=self.rMaxSym * 2
		
		self.yWidthRectAp = yWidth
		self.xWidthRectAp = xWidth
		
		radAng = (grAngle - 90.0) / 180.0 * N.pi
		rectAp = N.where(N.abs(self.tiltX) > xWidth / 2, 0, 1) \
							* N.where(N.abs(self.tiltY) > yWidth / 2, 0, 1) 
		
		grating = N.mod(self.x * N.cos(radAng) - self.y * \
							N.sin(radAng),	grPeriod) \
							/ float(grPeriod) * 255.0
		
		newDataArray = rectAp * self.dataArray + (1 - rectAp) * grating
						
		self.dataArray = newDataArray

	def applySectorApertureWGrating(self, interval=22, angle=0, \
			grPeriod=4.0, grAngle=90):
		"""Generates a sectorAperture
		@param interval: interval in degrees (0 to +180)
			Examples: NA=0.5 -> a = 22 deg -> interval = 44deg
		"""
		phi=self.phi
		
		self.sectorAp = N.where( \
			N.abs(N.mod(phi+angle,180) - 90) < 90 - interval, 0, 1)
			
		self.genGrating(grPeriod, grAngle)
		
		newDataArray = (1-self.sectorAp) * self.dataArray \
			+ self.sectorAp * self.grating
		
		self.dataArray = newDataArray
		
	def applyAngularPhase(self, charge):
			""" Adds phase to the hologram that depends on the
			angle. Added Phase: (0,...,charge * 2 * pi)
			"""
			holo = N.mod(self.dataArray + \
					self.phi * 255 / 360.0 * charge, 255)
			self.dataArray = holo
	
	def genGratingSuperpos(self, period=5, angle=90):
		""" mod 2pi adds a grating with given specifications """
		radAng = (angle - 90.0) / 180.0 * N.pi
		grating = N.mod(self.x * N.cos(radAng) - \
			self.y * N.sin(radAng), period) / float(period) * 255.0
		self.DataArray=N.mod(self.dataArray+grating,255)
	
	def applyNormalisation(self, lutMax):
		""" Normalises the Hologram to the maximum grey value,
		which is  given by lutMax and ideally corresponds to a
		phase shift of 2pi
		  
		"""
		
		nf = lutMax/255.0
		self.dataArray *= nf
	
	def applyBinarisation(self):
		""" Transforms the hologram into a binary form with only
		phase-shift 0 and Pi """
		
		self.dataArray=N.where(self.dataArray>128,0,128)
		
	def show(self, lutMax=255):
		"""Shows the axicon in the associated window.
		
		This method will pass self.data to the VTK2dWindow that was
		specified in the constructor."""
		
		#self.slmWindow.setData(self.hologram*lutMax/255.0)
		self.slmWindow.displayArray(self.hologram*lutMax/255.0)
	def showWGrating(self, lutMax=255., period=0, angle=90):
		""" Displays the hologram 
		Applies some changes only to the displayed image, not to
		the hologram data
		lutMax allows to specify the maximum gray value
		The hologram is superposed with a grating with given 
		period and angle e.g. to place the holograms diffraction
		image in between 0th and 1st diffraction order caused by
		the SLM's pixellation
		"""
		data=self.dataArray
		radAng = (angle - 90.0) / 180.0 * N.pi
		grating = N.mod(self.x*N.cos(radAng)-self.y*N.sin(radAng), \
			period) / float(period) * 255.0
		showData = N.mod(data+grating,255)
		self.slmWindow.setData(showData*lutMax/255.0)