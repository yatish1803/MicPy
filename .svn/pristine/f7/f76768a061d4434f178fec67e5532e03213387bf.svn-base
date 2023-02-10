from MicroscopyPython import Settings
from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.DataStructures.Convert.Mayavi_Tvtk import \
	waveToArraySource
import matplotlib.pyplot as P
import numpy as N


def imageScaleRanges(data, factor = 3):
	mean = data.mean()
	std = data.std()
	low = mean - (factor * std)
	high = mean + (factor * std)
	return (low, high)

def infToNan(data):
	"""Convert infinity values to Nan-values.
	
	This function will use numpy.where to convert all entries in data
	that are infinity to nan (not-a-number).
	
	@param data: The data to be converted.
	@type data: numpy array
	
	@return: data with infinity replaced by nan.
	@rtype: numpy array, same dimensions as data"""
	return N.where(data == N.inf, N.nan, data)

def plotAllDatasets(wave, plotFunction, arrangement):
	P.ioff()
	for index in range(len(wave.dataLabels)):
		P.subplot(arrangement[0], arrangement[1], index + 1)
		plotFunction(wave, index)
	P.draw()
	P.ion()

def wave1dPlot(plotWave, select, *args, **kwargs):
	"""Make a line plot of a one dimensional wave.
	
	Possible kwargs are
	
	logX = True / False: Defines if x-axis is logarithmic
	
	logY = True / False: Defines if y-axis is logarithmic
	
	The kwargs of P.plot are also usable, including 'marker', 'color', 
	and 'linestyle'.
	
	@param plotWave: The data to be displayed.
	@type plotWave: 1D-L{Wave.Wave}
	
	@param select: Defines which dataset to plot.
	@type select: String or Integer"""
	if plotWave.nDims > 1 :
		wave = Wave.waveReduceDimensions(plotWave)
	else:
		wave = plotWave
	
	assert wave.nDims == 1
	
	data, dataLabel = Wave.waveGetData(wave, select)
	
	if kwargs.has_key('logX'):
		logX = kwargs.pop('logX')
	else:
		logX = False

	if kwargs.has_key('logY'):
		logY = kwargs.pop('logY')
	else:
		logY = False
	
	# because the wave is 1d, we need to take [0] to get a flat
	# list of the coordinates:
	coords = Wave.waveGetCoordinates(wave)[0]
	
	if logX and logY:
		P.loglog(coords, data, *args, **kwargs)
	
	elif logX:
		P.semilogx(coords, data, *args, **kwargs)
	
	elif logY:
		P.semilogy(coords, data, *args, **kwargs)
	
	else:
		P.plot(coords, data, *args, **kwargs)
	
	P.grid(True)
	P.xlabel(wave.coordinateLabels[0])
	P.ylabel(dataLabel)

def wavePlotXY(plotWave, x, y, *args, **kwargs):
	"""Make a line plot of one dataset against another.
	
	Possible kwargs are
	
	logX = True / False: Defines if x-axis is logarithmic
	
	logY = True / False: Defines if y-axis is logarithmic
	
	The kwargs of P.plot are also usable, including 'marker', 'color', 
	and 'linestyle'.
	
	@param wave: The data to be plotted.
	@type wave: 1d-L{Wave.Wave}
	
	@param x: The dataset to use for the x-axis
	@type x: String or Integer
	
	@param y: The dataset to use for the y-axis
	@type y: String or Integer"""
	
	if plotWave.nDims > 1:
		wave = Wave.waveReduceDimensions(plotWave)
	else:
		wave = plotWave

	assert wave.nDims == 1
	x, xlabel = Wave.waveGetData(wave, x)
	y, ylabel = Wave.waveGetData(wave, y)

	if kwargs.has_key('logX'):
		logX = kwargs.pop('logX')
	else:
		logX = False

	if kwargs.has_key('logY'):
		logY = kwargs.pop('logY')
	else:
		logY = False

	if logX and logY:
		P.loglog(x, y, *args, **kwargs)
	elif logX:
		P.semilogx(x, y, *args, **kwargs)
	elif logY:
		P.semilogy(x, y, *args, **kwargs)
	else:
		P.plot(x, y, *args, **kwargs)

	P.grid(True)
	P.xlabel(xlabel)
	P.ylabel(ylabel)

	
def waveImagePlot(plotWave, select, ranges = None, **kwargs):
	"""Display a 2D imageplot of the selected dataset in plotWave.
	
	This function uses P.imshow to display an image plot. If the given
	wave has more than two dimensions, 
	L{Wave.waveReduceDimensions} is called to get a 2D wave.
	If this is not possible, an error will occur.
	
	@param plotWave:	The wave to be plotted from. Has to be two
	dimensional or the additional dimensions have to have length one.
	@type plotWave:	L{M.Wave}
	
	@param select:	Controls which dataset to plot. See L{M.waveGetData}
	@type select:	String or Integer"""
	if plotWave.nDims > 2 :
		wave = Wave.waveReduceDimensions(plotWave)
	else:
		wave = plotWave
	
	assert wave.nDims == 2
	
	data, dataLabel = Wave.waveGetData(wave, select)
	
	def borders(dim):
		"""Find minimum and maximum coordinate values.
		
		This function finds the borders of the domain described by
		the two dimensional wave. It returns the corrected values
		that can be used directly with P.imshow(... extent=...)."""
		x0 = wave.x0[dim]
		dx = wave.dx[dim]
		return (x0 - dx / 2, \
			x0 + dx * wave.shape[dim] - dx / 2)
	
	if ranges:
		kwargs['vmin'], kwargs['vmax'] = ranges
	else:
		kwargs['vmin'], kwargs['vmax'] = imageScaleRanges(data)
	
	# ymax and ymin have to be exchanged because imshow works
	# matrixlike:
	(ymax, ymin) = borders(0)
	(xmin, xmax) = borders(1)
	kwargs['extent'] = [xmin, xmax, ymin, ymax]
		
	P.imshow(data, **kwargs)
	
	P.ylabel(wave.coordinateLabels[0])
	P.xlabel(wave.coordinateLabels[1])
	P.title(dataLabel)

def waveContourPlot(wave, selection, numberOfContours, **kwargs):
	"""Display 2d-Contours.
	
	possible keyword arguments are those of matplotlib.contour
	and:
	
	smooth:
	Float
	default 1.0
	Wave is interpolated so that
	resolution is increased by this factor.
	
	@param wave: The data to plot.
	@type wave: L{Wave.Wave}
	
	@param selection: The dataset to use.
	@type selection: String or Integer
	
	@param numberOfContours: The number of equally spaced contour
	lines to plot
	@type numberOfContours: positive Integer
	
	@return: The matplotlib contour object. Can be used for labeling.
	@rtype: matplotlib.contour.ContourSet"""
	wave = Wave.waveReduceDimensions(wave)
	assert wave.nDims == 2
	
	if kwargs.has_key('smooth'):
		smooth = kwargs.pop('smooth')
	else:
		smooth = 1.0
	
	data, dataLabel = Wave.waveGetData(wave, selection)
	wave = Wave.Wave(data[N.newaxis], [dataLabel], wave.x0, wave.dx, \
		wave.coordinateLabels)
	
	start = wave.x0
	stop = start + (N.array(wave.shape) - 1) * wave.dx
	dx = N.abs(wave.dx / smooth)
	interpolated = Wave.generateWaveStartStop(start, stop, \
		dx, 'straight', coordinateLabels=wave.coordinateLabels)
	interpolated = Wave.waveResample(wave, interpolated)
	
	data = Wave.waveGetData(interpolated, selection)[0]
	x, y = Wave.waveGetCoordinates(interpolated)
	contour = P.contour(x, y, data, numberOfContours, **kwargs)
	P.xlabel(wave.coordinateLabels[0])
	P.ylabel(wave.coordinateLabels[1])
	P.title(dataLabel)
	return contour

def waveScalarCut(wave, dataSelect, setOrigin = False):
	
	assert wave.nDims == 3
	# If a dimension has length one, the scalar cut plane will run into
	# a severe error.
	assert (N.array(wave.shape) > 1).all(), \
		"Every dimension needs to have a length > 1"
	
	import enthought.mayavi.tools.pipeline
	
	src = waveToArraySource(wave, dataSelect, setOrigin)
	
	enthought.mayavi.tools.pipeline.scalar_cut_plane(src)


def plotLangevinCalibrationResults(results, \
	stiffness = True, sensitivity = True):
	
	numberOfDimensions = len(results['spectrum'].dataLabels)
	P.ioff()
	
	settings = Settings.Display
	if stiffness:
		P.figure( \
			settings.FigureNumbers.stiffnessCalibration, \
			figsize = settings.FigureParameters.longFigureSize)
		P.clf()
		
		for dim in range(numberOfDimensions):
			P.subplot(numberOfDimensions, 1, dim + 1)
			wave1dPlot(results['spectrum'], dim, \
				marker = '.', logX = True, logY = True)
			data, _ = \
				Wave.waveGetData(results['spectrum'], dim)
			wave1dPlot(results['spectrumFit'], dim, \
				logX = True, logY = True)
			P.ylim(data.min(), data.max())
			description = 'f0: ' + repr(N.round( \
				results['cornerFrequency'][dim], decimals = 5))[:6] + \
				' Hz\n'
			description += 'k: ' + repr(N.round( \
				1e6 * results['stiffness'][dim], decimals = 2))[:5] + \
				' pN/um'
			P.text(0.1, 0.1, description, transform = P.gca().transAxes)
			
		summary = 'stiffness ratio:\n'
		for value in results['stiffnessRatio']:
			summary += repr(N.round(value, 2))[:4] + ', '
		P.text(0.1, 0.02, summary[:-2], transform = P.gcf().transFigure)
		
	if sensitivity:
		P.figure(\
			settings.FigureNumbers.sensitivityCalibration, \
			figsize = settings.FigureParameters.longFigureSize)
		P.clf()
		
		for dim in range(numberOfDimensions):
			P.subplot(numberOfDimensions, 1, dim + 1)
			potential = Wave.waveApply( \
				results['potential'][dim], infToNan)
			wave1dPlot(potential, 0, marker = '.')
			wave1dPlot(results['potentialFit'][dim], 0)
			description = 'sensitivity: ' + repr(N.round( \
				results['sensitivity'][dim]))[:10] + ' V/m'
			P.text(0.5, 0.8, description, \
				transform = P.gca().transAxes, ha = 'center')
	P.ion()
	P.show()
	
def plotContrastResults(results, selection):
	P.ioff()
	P.clf()
	P.subplot(3,1,1)
	l = results['layer']
	waveImagePlot(l, selection, (l.data.min(), l.data.max()))
	P.colorbar()
	P.subplot(3,1,2)
	wave1dPlot(results['line1'], selection)
	P.subplot(3,1,3)
	wave1dPlot(results['line2'], selection)
	description = 'contrast: \n' + repr(results['contrast'])
	P.text(0.1, 0.01, description, transform = P.gcf().transFigure)
	P.ion()
	P.show()

def plotApproachEvaluation(langevinCalibration, analyzedApproach):
	size = Settings.Display.FigureParameters.longFigureSize
	P.figure(figsize = size)

	P.subplot(3,1,1)
	wave1dPlot(langevinCalibration['spectrum'], 0, \
				logX=True, logY=True, marker = '.')
	wave1dPlot(langevinCalibration['spectrumFit'], 0, \
				logX=True, logY=True)

	P.subplot(3,1,2)
	wave1dPlot(langevinCalibration['potential'][0], 0, marker = '.')
	wave1dPlot(langevinCalibration['potentialFit'][0], 0)

	P.subplot(3,1,3)
	for l in analyzedApproach['stats'].dataLabels:
		if l.find('Fit') >= 0:
			wave1dPlot(analyzedApproach['stats'], l)
		else:
			wave1dPlot(analyzedApproach['stats'], l, marker = '.')

	sens = langevinCalibration['sensitivity'][0]
	ratio1 = analyzedApproach['meanSensitivity'] / sens
	ratio2 = analyzedApproach['quantileSensitivity'] / sens
	ratioText = 'mean ratio: %.3f\n' % ratio1
	ratioText += 'quantile ratio: %.3f' % ratio2
	P.text(0.1, 0.1, ratioText, transform = P.gcf().transFigure)
