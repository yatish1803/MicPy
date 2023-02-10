#***** DataStructures.py *****

# This file contains the class Wave and functions to manipulate Wave-
# objects. The functions are not implemented as methods of the Wave-
# class in order to make persistance easier. If a Wave-objected is
# saved to disk using pickle and then the class definition is changed,
# using the saved data is difficult. Therefore only as few methods as
# possible are implemented and the rest is placed into functions which
# can be changed without any persistance-problems.

# python libraries:
import numpy as N
import os
import re
import scipy as S
import tables

class Wave:
	"""Class representing numerical data with scaling.
	
	Objects of this class represent structured data where every data
	value belongs to a certain set of coordinates in an n-dimensional
	coordinate system. For example, with n=1 it is possible to store
	time series with equally spaced sampling intervals. With n=2, an
	image with scaling of the pixel widths can be stored. With n=3 it
	is possible to store data on a three dimensional grid. This concept
	is taken from the program Igor from Wavemetrics."""
	
	def __init__(self, data, dataLabels, x0, dx, \
		coordinateLabels, iterationMode = 'straight', \
		copy = True):
		"""Constructor.
		
		data: numpy array of the data to be stored
		dataLabels: list of strings labeling the data
		x0: list of start values of the coordinate axes
		dx: list of delta values of the coordinate axes
		coordinateLabels: list of strings labeling the coordinate axes
		iterationMode: 'straight' or 'meander'
		
		It is possible to store an arbitrary number m of data values for
		every point on the n-dimensional coordinate system. So data has
		to have n+1 dimensions. The first dimension has size m.
		
		dataLabels has to have length m.
		x0, dx, and coordinateLabels have to have lenght n.
		
		iterationMode specifies how Wave.next() works. If 'straight' is
		selected, the iteration runs through rows, columns, etc. jumping
		to the first row after each column, etc. If 'meander' is
		selected, the jumps are avoided by meandering over the
		domain.
		
		If copy is True, the data is copied; if copy is false, the data
		is not copied, but referenced.
		
		It is possible to use negative dx values. When iterating over
		a wave this can make sense. However, it is not garanteed, that
		all functions work with negative dx entries.
		waveConvertToPositiveDx can be used to make a conversion."""
		
		if copy:
			self.data = data.copy()
		else:
			self.data = data
		
		# make sure that we have a label for every data row:
		assert len(data) == len(dataLabels)
		
		self.dataLabels = []
		self.labelDict = {}
		for index in range(len(dataLabels)):
			self.dataLabels.append(dataLabels[index])
			self.labelDict[dataLabels[index]] = index
		
		self.x0 = N.array(x0, dtype = float, ndmin = 1, copy = True)
		self.dx = N.array(dx, dtype = float, ndmin = 1, copy = True)
		self.coordinateLabels = []
		for label in coordinateLabels:
			self.coordinateLabels.append(label)
		
		self.shape = data.shape[1:]
		self.nDims = len(self.shape)
		
		# make sure that the dimension of the data matches
		# the coordinate parameters:
		assert self.nDims == len(self.x0)
		assert self.nDims == len(self.dx)
		assert self.nDims == len(self.coordinateLabels)
		
		waveReset(self)
		
		self.iterationMode = iterationMode

	def __repr__(self):
		"""Generate a nice string representation.
		
		This method is called when the Wave object is printed. It
		returns a string that contains information about the current
		state of the wave."""
		
		coordinateLabels = ''
		for label in self.coordinateLabels:
			coordinateLabels += label + ' '
		
		labels = ''
		for label in self.dataLabels:
			labels += label + ' '
		
		x0String = dxString = ''
		for dim in range(len(self.shape)):
			x0String += '%.3e' % self.x0[dim] + ', '
			dxString += '%.3e' % self.dx[dim] + ', '
		
		contents = ['shape: ' + repr(self.shape), \
			'coordinate labels: ' + coordinateLabels, \
			'x0: ' + x0String, \
			'dx: ' + dxString, \
			'number of data sets: ' + str(len(self.data)), \
			'data labels: \n' + labels, \
			'next position: ' + str(self.nextPosition), \
			'current indices: ' + str(self.indices)]
		
		description = ''
		for item in contents:
			description += item + '\n'
		
		return description
	
	def __add__(self, other):
		data = self.data + other.data
		return Wave(data, self.dataLabels, self.x0, self.dx, \
			self.coordinateLabels, self.iterationMode, copy = False)

	def __iter__(self):
		"""Returns iterator.
		
		This method is necessary to make the following possible:
		
		for coords in wave:
		do something"""
		return self
	
	def next(self):
		"""Return coordinates of current position and move on.
		
		Repeated calls to Wave.next() will move through all the
		coordinates contained in the wave. The ordering depends on the
		iteration mode, given in the constructor.
		
		Use getCurrentData() and setCurrentData(data) to work with data
		of the current position."""
		maxPosition = reduce(lambda x, y: x * y, self.shape) - 1
		if self.nextPosition > maxPosition:
			# prepare for next iteration:
			waveReset(self)
			raise StopIteration
		
		pos = self.nextPosition
		
		# The following switch structure determines the new indices
		# depending on the iterationMode. 
		if pos == 0:
			# The first indices are always zero.
			indices = N.zeros(self.nDims, dtype = int)
			
		elif self.iterationMode == 'straight':
			indices = N.zeros(self.nDims, dtype = int)
			# run through the dimensions from last to first:
			for dim in range(self.nDims - 1, -1, -1):
				# using integer arithmetic:
				modul = reduce( \
					lambda x, y: x * y, \
					self.shape[0 : dim], 1)
				
				index = pos / modul
				indices[dim] = index
				
				pos -= index * modul
			
		elif self.iterationMode == 'meander':
			indices = self.indices.copy()
			for dim in range(self.nDims):
				modul = N.sum(self.indices[dim + 1 : ])
				direction = (-1) ** modul
				indices[dim] += direction
				if indices[dim] >= 0 and indices[dim] < self.shape[dim]:
					break
				else:
					indices[dim] = self.indices[dim]
			
		else:
			raise NotImplementedError
		
		self.indices = indices
		self.nextPosition += 1
		
		coordinates = self.x0 + self.indices * self.dx
		
		return coordinates
	
def easyWave(**kwargs):
	"""Waves can be constructed easily in three different ways. 
	1. By opening a file with keyword 'openFile'.
	2. By passing a nested list or NumPy array to the keyword 
	'data'.
	3. By passing the 'shape' of an empty data array. In this case,
	the data array is filled with zeros.
	
	Examples:
	1. w = easyWave(openFile='OldMeasurement')
	2. w = easyWave(data=N.arange(12).reshape(3,4), copy=False)
	3. w = easyWave(shape=(3,10,10), x0=[0.0,0.0], dx=[1.0,1.0], 
		coordinateLabels=['x','y'], dataLabels=['sx','sy','sz'], 
		iterationMode='meander')
	
	@param openFile: If given, Wave data and properties are read from
	a HDF5 file. 
	@type openFile: string
	
	@param data: NumPy array of the data to be stored. 
	It is possible to store an arbitrary number m of data values for
	every point on the n-dimensional coordinate system. So data has
	to have n+1 dimensions. The first dimension has size m.
	@type data: NumPy array
	
	@param dataLabels: List of strings labeling the data.
	dataLabels has to have length m. If not given, default is
	['set00', 'set01', ...].
	@type dataLabels: list of strings
	
	@param x0: List of start values of the coordinate axes.
	x0 must have length n. If not given, default is 0.0 for each 
	dimension.
	@type x0: list or NumPy array
	
	@param dx: List of delta values of the coordinate axes.
	dx must have length n.
	It is possible to use negative dx values. When iterating over
	a wave this can make sense. However, it is not guaranteed, that
	all functions work with negative dx entries. If not given, 
	default is 1.0 for each	dimension.
	@type dx: list or NumPy array
	
	@param oordinateLabels: List of strings labeling the coordinate 
	axes. coordinateLabels must have length n. If not given,
	default is ['coord0', 'coord1', ...].
	@type coordinateLabels: list of strings
	
	@param iterationMode: 'straight' or 'meander'.
	iterationMode specifies how Wave.next() works. If 'straight' is
	selected, the iteration runs through rows, columns, etc. jumping
	to the first row after each column, etc. If 'meander' is
	selected, the jumps are avoided by meandering over the
	domain. If not given, default is 'straight'.
	
	@param copy: If True, data is copied. 
	
	@param shape: Shape of data array. This keyword is only 
	relevant, if no 'data' array is passed.
	@type shape: Tuple"""
	
	# open existing file
	if kwargs.has_key('openFile'):
		fileName = kwargs.pop('openFile')
		if os.path.exists(fileName+'.h5'):
			# format = HDF5
			with tables.openFile(fileName+'.h5', mode='a') as file:
				data = file.root.data.read()
				attrs = file.root.data.attrs
				dataLabels = list(attrs.dataLabels)
				x0 = attrs.x0
				dx = attrs.dx
				coordinateLabels = list(attrs.coordinateLabels)
				iterationMode = str(attrs.iterationMode)
				return Wave(data, dataLabels, x0, dx, \
					coordinateLabels, iterationMode, copy = True)
		else:
			msg = 'Create Wave: File "' + fileName + '" does not exist.'
			raise OSError, msg
	# create new wave
	else:
		# get all necessary wave data and attributes
		if kwargs.has_key('data'):
			if kwargs.has_key('dtype'):
				data = N.array(kwargs.pop('data'), dtype=kwargs.pop('dtype'))
			else:
				data = N.array(kwargs.pop('data'))
		else:
			if not kwargs.has_key('shape'):
				msg = 'Create wave: The dimension of a wave must at least be '+ \
					'specified by a keyword "data" array or "shape".'
				raise OSError, msg
			else:
				data = N.zeros(kwargs.pop('shape'))
		
		if kwargs.has_key('dataLabels'):
			dataLabels = kwargs.pop('dataLabels')
		else:
			dataLabels = []
			for i in xrange(data.shape[0]):
				dataLabels.append('set'+str(i).zfill(2))
		if kwargs.has_key('x0'):
			x0 = N.array(kwargs.pop('x0'), dtype=float, ndmin=1)
		else:
			x0 = N.zeros((len(data.shape)-1))
		if kwargs.has_key('dx'):
			dx = N.array(kwargs.pop('dx'), dtype=float, ndmin=1)
		else:
			dx = N.ones((len(data.shape)-1))
		if kwargs.has_key('coordinateLabels'):
			coordinateLabels = kwargs.pop('coordinateLabels')
		else:
			coordinateLabels = []
			for i in xrange(len(data.shape)-1):
				coordinateLabels.append('coord'+str(i))
		if kwargs.has_key('iterationMode'):
			iterationMode = kwargs.pop('iterationMode')
		else:
			iterationMode = 'straight'
		if kwargs.has_key('copy'):
			copy = kwargs['copy']
		else:
			copy = True
		return Wave(data, dataLabels, x0, dx, \
			coordinateLabels, iterationMode, copy)
	
def waveReset(wave):
	"""Reset the iteration variables of wave.
	
	This function will reset the internal variables used for
	iteration. Calling Wave.next() will start at the beginning
	again."""
	wave.nextPosition = 0
	wave.indices = -N.ones(wave.nDims, dtype = int)

def waveCopy(wave):
	return Wave(wave.data, wave.dataLabels, wave.x0.copy(), \
		wave.dx.copy(), wave.coordinateLabels, wave.iterationMode, copy = True)
	
def waveGetData(wave, select):
	"""Get all data corresponding to selection.
	
	This function will return a numpy array of dimension wave.nDims.
	The data is selected according to the dataLabels given in the
	constructor of wave. If select is a number, the dataLabels are not
	used, but the given number is used as an idex instead. The final
	data label that is used is also returned.
	
	@param wave:	The wave object to retrieve data from.
	@type wave:	L{Wave} object
	
	@param select:	If it is a string, it is used as a key to
	wave.labelDict and the returned index is used; if it is a number,
	it is used as an index directly.
	@type select:	String or Integer
	
	@return:	Tuple containing the data and the data label.
	@rtype:	(Numpy array, String)"""
	
	# if select is an integer we use it as an index to get the
	# correct data label:
	if type(select) == int:
		dataLabel = wave.dataLabels[select]
	else:
		# assume select is a string and use it as label:
		dataLabel = select
	if hasattr(wave, 'labelDict'):
		return (wave.data[wave.labelDict[dataLabel]], dataLabel)
	else:
		return (wave.data[wave.dataLabels.index(dataLabel)], dataLabel)

def waveGetCoordinates(wave):
	"""Get all coordinates of wave.
	
	This function will return a numpy array that contains all possible
	coordinate combinations. If it is indexed with [a, b, c,...] it
	will give the coordinates of self.data[:, a, b, c, ...]."""
	coords = N.indices(wave.shape, dtype = float)
	
	for dim in range(wave.nDims):
		coords[dim] *= wave.dx[dim]
		coords[dim] += wave.x0[dim]
	
	return coords

def waveGetCurrentData(wave):
	"""Return all data of the current position of wave.
	
	This function works together with Wave.next()."""
	data = wave.data.transpose( \
		N.hstack((N.arange(1, wave.nDims + 1), 0)))
	
	# The array wave.indices has to be casted to a tuple to make
	# sure that every item in the list is used for one dimension.
	return data[tuple(wave.indices)]

def waveSetCurrentData(wave, data, dataLabel = ''):
	"""Set the current data of wave.
	
	This function works together with Wave.next().
	
	If dataLabel is '', then data should be a list of values for all
	data sets in wave. The alternative is to specify a single dataLabel
	and a single data value."""
	if dataLabel == '':
		# assume that data contains values for all data sets
		wave.data.transpose( \
			N.hstack((N.arange(1, wave.nDims + 1), 0))) \
			[tuple(wave.indices)] = data
	else:
		# data is a single value
		wave.data[wave.labelDict[dataLabel]][tuple(wave.indices)] = data

def waveGetOrigin(wave, tolerance = 1e-12):
	"""Returns the indices of the origin.
	
	For each dimension the index where the coordinate axis is zero is
	returned. This is found by computing - x0 / dx. If the index is out
	of bounds or non-integer, NaN is returned. The non-integer check
	uses the given tolerance.
	
	@param tolerance: Defines how much numerical error is allowed, in
	fractions of the dx of the wave.
	@type tolerance: Float
	
	@return: The indices of the data point where the coordinates are
	zeros
	@rtype: Numpy array of Floats. Floats are necessary to have NaN
	available"""
	origin = - wave.x0 / wave.dx
	
	origin[origin < 0] = N.NaN
	origin[origin >= wave.shape] = N.NaN
	origin[N.abs(origin - origin.round()) > tolerance] = N.NaN
	
	return origin.round()

def waveCoordinatesToIndices(wave, dimension, coordinates):
	"""Convert coordinate values to indices of wave.data.
	
	This function converts coordinate values corresponding to the x0
	and dx parameters of the given wave to indices that can be used to
	access wave.data. The function only returns valid indices and also
	removes double indices that follow each other caused by coordintes
	that are too densely spaced.
	
	@param wave: The Wave object to slice.
	@type wave: L{M.Wave}
	
	@param dimension: The dimension to use.
	@type dimension: Integer
	
	@param coordinates: List of coordinate values to convert.
	@type coordinates: List of floats.
	
	@return: List of indices that correspond to the given coordinate
	values.
	@rtype: List of integers"""
	
	coordinates = N.array(coordinates)
	
	indices = (coordinates - wave.x0[dimension]) / wave.dx[dimension]
	indices = N.round(indices).astype(int)
	
	# range check:
	selection = (indices >= 0) & (indices < wave.shape[dimension])
	indices = indices[selection]
	
	if len(indices) is 1:
		return indices
	# else: remove doubles:
	return indices[indices != N.roll(indices, 1)]

def waveGetCornerCoordinates(regionWave):
	"""Converts a region in wave format to a set of nD 
	global coordinates of shape [[x1,x2,...,xn],[y1,y2,...,yn]] of 
	the region's corners.
	
	@param regionWave: region to be converted
	@type regionWave: wave
	"""
	cornerCoords = N.zeros((len(regionWave.x0),2))
	cornerCoords[:,0] = regionWave.x0
	cornerCoords[:,1] = (regionWave.x0 + \
						((N.array(regionWave.shape) - 1) * regionWave.dx))
	return cornerCoords

def waveGetDimensionsFromCoordinateLabels(wave, coordinateLabels):
	dims = []
	for label in coordinateLabels:
		dims.append(wave.coordinateLabels.index(label))
	return N.array(dims)

def waveResample(wave, template):
	"""Interpolate to make the dimensions of wave those of template.
	
	This function uses scipy.ndimage.map_coordinates to evaluate the
	data of the given wave at the coordinates that are defined by the
	wave scaling of the template wave. If the template has more
	dimensions than wave, only the necessary ones, starting from zero,
	are used.
	
	scipy.ndimage.map_coordinates is used with the option
	mode = 'nearest' so that points outside of the region defined by
	wave are set to the nearest point matching.
	
	@param wave: The wave to be resampled
	@type wave: L{DataStructures.Wave}
	
	@template: This wave defines the scaling of the newly generated
	wave.
	@type template: L{DataStructures.Wave}
	
	@return: A wave with the data of the given wave, but with the
	dimensions of template
	@rtype: L{DataStructures.Wave}"""
	coords = N.indices(template.shape[:wave.nDims], dtype = float)
	
	coordinateLabels = []
	
	for dim in range(wave.nDims):
		coords[dim] = \
			((coords[dim] * template.dx[dim]) + template.x0[dim] \
			- wave.x0[dim]) / wave.dx[dim]
		coordinateLabels.append(template.coordinateLabels[dim])

	data = []
	for set in range(len(wave.dataLabels)):
		data.append(S.ndimage.map_coordinates(wave.data[set], coords, \
			mode = 'nearest'))
	data = N.array(data)
	
	return Wave(data, wave.dataLabels, template.x0[:wave.nDims], \
		template.dx[:wave.nDims], coordinateLabels, copy = False)

def waveGetIndicesFromSelection(wave, selection):
	"""Get the dataset indices corresponding to selection.
	
	@param wave: The data object to get the indices for.
	@type wave: L{M.Wave}
	
	@param selection: A list that selects datasets of the wave. Every
	element of the list has to be an integer, defining an index or a
	string, defining the name of a dataset.
	@type selection: List of Integers and Strings
	
	@return: The list of indices to the datasets corresponding to the
	given selection.
	@rtype: List of Integers"""
	indices = []
	for dim in range(len(selection)):
		if type(selection[dim]) == type(0):
			indices.append(selection[dim])
		if type(selection[dim]) in [type('string'), type(u'unicode')]:
			indices.append(wave.labelDict[selection[dim]])
	return indices

def waveChangeDataLabel(wave, selection, newLabel):
	index = waveGetIndicesFromSelection(wave, [selection])[0]
	wave.labelDict.pop(wave.dataLabels[index])
	wave.labelDict[newLabel] = index
	wave.dataLabels[index] = newLabel
	
	
def waveAddDataSet(wave, data, dataLabels, copy = True):
	
		if copy:
			wave.data = N.append(wave.data, data.copy(),axis=0)
		else:
			wave.data = N.append(wave.data, data, axis=0)
		
		# make sure that we have a label for every data row:
		assert len(data) == len(dataLabels)
		
		for index in range(len(dataLabels)):
			wave.dataLabels.append(dataLabels[index])
			wave.labelDict[dataLabels[index]] = index
		
		#Does reset make sense here?? Rather not...
		#waveReset(self)

	

def waveApply(wave, function):
	"""Returns a new Wave with function applyed to the data.
	
	This function will create a new Wave object. The data of the new
	Wave object is data = function(wave.data)."""
	data = function(wave.data)
	
	return Wave(data, wave.dataLabels, wave.x0, wave.dx, \
		wave.coordinateLabels, wave.iterationMode, False)

def waveApplyReduction(wave, func, axis, **kwargs):
	"""Applies the given function to the data in wave.
	
	The function func is applied along the given axis so that the
	number of dimensions of wave is reduced by one.
	
	@param wave: The data the function shall be applied to.
	@type wave: L{DataStructures.Wave}
	
	@param func: This function has to take a nd-array as argument and
	has to have an keyword argument called 'axis'. Examples are N.max
	or scipy.stats.moment.
	@type func: Function
	
	@param axis: This parameter is passed to func as 'axis' parameter.
	It refers to the dimensions of the wave not of wave.data, so the
	additional dimension for the datasets is accounted for.
	@type axis:	Integer
	
	@param **kwargs: Additional parameters for the given function.
	
	@return: A new wave with the new data.
	@rtype: L{DataStructures.Wave}"""
	
	data = func(wave.data, axis = axis + 1, **kwargs)
	
	indices = range(wave.nDims)
	indices.remove(axis)

	coordinateLabels = []
	for i in range(wave.nDims - 1):
		coordinateLabels.append(wave.coordinateLabels[indices[i]])

	return Wave(data, wave.dataLabels, wave.x0[indices], \
		wave.dx[indices], coordinateLabels, wave.iterationMode, False)

def waveScale(wave, selection, scaling, inplace = False):
	"""Multiply the data in the given wave by scaling.
	
	@param wave: This wave will be scaled.
	@type wave: L{M.Wave}
	
	@param selection: Defines which datasets of the given waves are to
	be scaled.
	@type selection: List of Integers and Strings
	
	@param scaling: Scaling factors. The data in the wave to be
	scaled will be multiplied by these values. Has to have the same
	length as selection.
	@type scaling: List of Floats
	
	@return: A new wave with only the scaled datasets.
	@rtype: L{DataStructures.Wave}"""
	
	dataLabels = []
	scaledData = []

	for dim in range(len(selection)):
		data, label = \
			waveGetData(wave, selection[dim])
		if inplace:
			data *= scaling[dim]
		else:
			dataLabels.append(label)
			scaledData.append(data * scaling[dim])
	
	if inplace:
		return wave
	else:
		return Wave(N.array(scaledData), dataLabels, wave.x0,
		wave.dx, wave.coordinateLabels, wave.iterationMode, False)

def waveReduceDimensions(wave):
	"""Eliminates dimensions of size one.
	
	This function will reduce the number of dimensions in the given
	wave. Every dimension that has a shape value of one will be
	eliminated. This way, for example a 3D-wave with shape n x m x 1
	can be converted to a 2D-wave of shape n x m and visualized using
	L{M.waveImagePlot}.
	
	@param wave:	The data to be reduced in dimensions.
	@type wave:	L{Wave}
	
	@return:	The same data as in the given wave, but with the needed
	dimensions only.
	@rtype:	L{Wave}"""
	
	reductionList = N.array(wave.shape) != 1
	
	newCoordinateLabels = []
	newShape = [len(wave.dataLabels)]
	for dim in range(wave.nDims):
		if reductionList[dim]:
			newCoordinateLabels.append(wave.coordinateLabels[dim])
			newShape.append(wave.shape[dim])
	
	newWave = Wave(wave.data.reshape(newShape), wave.dataLabels, \
		wave.x0[reductionList], wave.dx[reductionList], \
		newCoordinateLabels)
	
	return newWave

def waveSlice(wave, dimension, start = None, stop = None, \
	step = None, width = 1):
	"""Slice the given wave in one direction
	
	This function will generate a new Wave with the same dimensions but
	with less entries in the given dimension. Only the values that
	correspond to certain coordinates in the given dimension are used.
	The coordinates are generated by N.arange(start, stop, step).
	
	@param wave: The Wave object to be sliced.
	@type wave: L{M.Wave}
	
	@param dimension: The dimension the slicing operation shall be
	applied to.
	@type dimension: Integer
	
	@param start: Start coordinate of slicing operation; if None,
	wave.x0[dimension] is used.
	@type start: Float
	
	@param stop: Stop coordinate of slicing operation; if None,
	wave.x0[dimension] + (wave.shape[dimension] * wave.dx[dimension])
	is used.
	@type stop: Float
	
	@param step: Step value of slicing operation; if None,
	wave.dx[dimension] is used.
	@type step: Float
	
	@param width: Can be used for averaging. When > 1, every slice is
	the average of width slices around the given slice position.
	@type width: positive Integer
	
	@return: A new Wave object with less data.
	@rtype: L{M.Wave}"""
	
	if start == None:
		start = wave.x0[dimension]
	if stop == None:
		stop = wave.x0[dimension] + \
			(wave.shape[dimension] * wave.dx[dimension])
	if step == None:
		step = wave.dx[dimension]
	
	coordinates = N.arange(start, stop, step)
	indices = waveCoordinatesToIndices(wave, dimension, coordinates)
	
	shape = list(wave.data.shape)
	shape[dimension + 1] = len(indices)
	
	if width == 1:
		sliceData = N.take(wave.data, indices, dimension + 1)
	else:
		sliceData = N.zeros(shape, wave.data.dtype)
		for i in range(width):
			sliceData += N.take( \
				wave.data, indices + i - int(width / 2), dimension + 1)
		sliceData /= width
		
	
	x0, dx, coordinateLabels = [], [], []
	
	for dim in range(wave.nDims):
		if dim == dimension:
			x0.append(wave.x0[dim] + (wave.dx[dim] * indices[0]))
			if len(indices) is 1:
				dx.append(step)
			else:
				dx.append(wave.dx[dim] * (indices[1] - indices[0]))
		else:
			x0.append(wave.x0[dim])
			dx.append(wave.dx[dim])
		coordinateLabels.append(wave.coordinateLabels[dim])
	
	return Wave(sliceData, wave.dataLabels, x0, dx, \
		wave.coordinateLabels, copy = False, \
		iterationMode = wave.iterationMode)

def waveMakeShapeEven(wave, dimension):
	"""Shorten the shape in the given dimension to an even value.
	
	This function checks the shape of the given wave in the given
	dimension. If the shape is odd, it is reduced by one, using
	waveSlice.
	
	@param wave: The wave to slice.
	@type wave: L{DataStructures.Wave}
	
	@param dimension: The dimension to check.
	@type dimension: Integer
	
	@return: The data with even shape. If the shape is reduced, data is lost.
	@rtype: L{DataStructures.Wave}"""
	
	evenShape = 2 * (wave.shape[dimension] / 2)
	return waveSlice(wave, dimension, \
		stop = wave.x0[dimension] + evenShape * wave.dx[dimension])

def waveLineProfilesAtPoint(wave, point):
	"""Slice the given wave to linescans through the given point.
	
	This function uses L{waveSlice} to generate linescans through the
	wave that all contain the given point.
	
	The implementation is not speed optimized. Could be faster, if
	slices are reused. For example, for a 3d-Wave, a 2d-Slice can be
	used for two linescans.
	
	@param wave: The data to be sliced.
	@type wave: L{Wave}
	
	@param point: The point to slice through; needs to have length
	wave.nDims.
	@type point: List of floats
	
	@return: wave.nDims-length list of Linescans
	@rtype: List of L{Wave} objects"""
	
	lines = []
	for dimension in range(wave.nDims):
		line = wave
		for d in range(wave.nDims):
			if d != dimension:
				line = waveSlice(line, \
					d, point[d], point[d] + 0.5 * wave.dx[d])
		lines.append(waveReduceDimensions(line))
	
	return lines

def wave2dSlices(wave, point):
   """Slice the given wave to images through the given point.
   
   This function uses L{waveSlice} to generate 2d-Waves that are
   slices that contain the given point.
   
   @param wave: The data to be sliced, needs to be 3D.
   @type wave: L{Wave}
   
   @param point: The point to slice through; needs to have length
   wave.nDims.
   @type point: List of floats
   
   @return: wave.nDims-length list of 2d-Waves
   @rtype: List of L{Wave} objects"""
   
   assert wave.nDims == 3
   
   slices = []
   for d in range(3):
   	slice = waveSlice(wave, d, \
		 point[d], point[d] + 0.5 * wave.dx[d])
   	
   	slices.append(waveReduceDimensions(slice))
   
   return slices

def waveExtractDatasets(wave, selection):
	"""Select datasets from the given wave.
	
	@param wave: The data to select from.
	@type wave: L{DataStructures.Wave}
	
	@param selection: The datasets to be extracted.
	@type selection: List of Integers or Strings
	
	@return: A new Wave object with only the selected datasets.
	@rtype: L{DataStructures.Wave}"""
	
	indices = waveGetIndicesFromSelection(wave, selection)
	data = wave.data[indices]
	dataLabels = []
	for i in indices:
		dataLabels.append(wave.dataLabels[i])
	return Wave(data, dataLabels, wave.x0, wave.dx, \
		wave.coordinateLabels)

def waveMake1D(wave, selection, dim, useHarddisk = False, \
 makeCopy = True):
	"""Flatten the given wave.
	
	@param wave: The data to be flattened.
	@type wave: L{M.Wave}
	
	@param selection: The datasets to be used.
	@type selection: List of Integers and Strings
	(see L{M.waveGetData}).
	
	@param dim:	The dimension to keep.
	@type dim: Integer
	
	@param useHarddisk: If this is True, the data is written to
	harddisk. Then the original data is erased and the data is read
	from harddisk again. This way, only very little memory is needed.
	
	@return: A Wave object that contains the same data but in only one
	dimension.
	@rtype: L{M.Wave}"""
	if useHarddisk:
		filename = 'temp'
		outfile = file(filename, 'wb')
		indices = waveGetIndicesFromSelection(wave, selection)
		
		transposition = range(wave.nDims)
		transposition.pop(dim)
		transposition.insert(0, dim)
		
		for i in indices:
			data = wave.data[i]
			data = data.transpose(transposition)
			data = data.reshape(data.shape[0], -1)
			for j in range(data.shape[1]):
				data[:, j].tofile(outfile)
		
		outfile.close()
		
		dtype = wave.data.dtype
		
		# free memory:
		del data
		wave.data = 0
		
		wave.data = N.fromfile(filename, dtype = dtype)
		
		os.remove(filename)
		
		wave.data = wave.data.reshape(len(selection), -1)
		wave.x0 = [wave.x0[dim]]
		wave.dx = [wave.dx[dim]]
		wave.coordinateLabels = [wave.coordinateLabels[dim]]
		
		dataLabels = []
		labelDict = {}
		for i in indices: 
			label = wave.dataLabels[i]
			dataLabels.append(label)
			labelDict[label] = i
		
		wave.dataLabels = dataLabels
		wave.labeDict = labelDict
		wave.nDims = 1
		wave.shape = (wave.data.shape[1],)
		waveReset(wave)
		return wave
		
	else:
		datasetIndices = waveGetIndicesFromSelection(wave, selection)
	
		data = wave.data[datasetIndices]
		transposition = range(wave.nDims + 1)
		transposition.pop(dim + 1)
		transposition.append(dim + 1)
		
		data = data.transpose(transposition)
		data = data.reshape(len(datasetIndices), -1)
	
		dataLabels = []
		for i in datasetIndices:
			dataLabels.append(wave.dataLabels[i])
	
		dx = wave.dx[dim]
		coordinateLabel = wave.coordinateLabels[dim]
		
		return Wave(data, dataLabels, [0], [dx], [coordinateLabel], \
			copy = makeCopy)

def generateWaveStartStop(start, stop, dx, iterationMode, \
	dataLabels = ['dummy'], coordinateLabels = None):
	"""Builds a wave ranging from point start to point stop.
	
	This function returns a M.Wave object initialized with one dummy
	dataset full of zeros. Its x0 will be defined by start. The size
	of the wave and its dx are defined by stop and dx. This may result
	in negative dx-values for the wave.
	
	If iterationMode is 'meander', it may happen that iteration
	over the wave does not stop at stop. However, the direction of
	iteration is given by stop nevertheless."""
	
	dx = N.array(dx)
	assert N.all(dx > 0)
	
	shape = [len(dataLabels)]
	
	x0 = N.asarray(start)
	stop = N.asarray(stop)
	
	shape.extend(N.abs((stop - x0) / dx) + 1)
	dx = N.where(stop - x0 < 0, -dx, dx)
	
	data = N.zeros(N.round(shape), dtype = float)
	
	if coordinateLabels == None:
		if len(dx) < 4:
			coordinateLabels = \
				[['x', 'y', 'z'][dim] for dim in range(len(dx))]
		else:
			coordinateLabels = \
				['x' + repr(dim) for dim in range(len(dx))]
	
	wave = Wave(data, dataLabels, x0, dx, \
		coordinateLabels, iterationMode, copy = False)
	
	return wave

def waveGetAllScanCoordinates(wave):
	coords = waveGetCoordinates(wave)

	backwards = range(coords.ndim - 1, -1, -1)
	coords = coords.transpose(backwards)

	while coords.ndim > 2:
		if wave.iterationMode == 'meander':
			selection = range(1, coords.shape[0], 2)
			coords[selection] = coords[selection, -1 : : -1]
		
		prod = coords.shape[0] * coords.shape[1]
		newShape = N.array(coords.shape)[1 : ]
		newShape[0] = prod
		coords = coords.reshape(newShape)
	
	return coords.transpose()

def waveIterateLineCoordinates(wave):
	"""Get coordinates of the next line.
	
	This function calls wave.next() and then uses wave.indices to
	generate a list of coordinates that represent a line in the first
	dimension of the wave. The coordinates of all dimensions are
	collected to a new Wave object with the index as coordinate and the
	coordinates as datasets.
	
	The function works correctly with 'straight' and 'meander' waves.
	
	@param wave: The wave to get the next line from.
	@type wave: Wave
	
	@return: All coordinates of the next line in n datasets, where n
	is wave.nDims.
	@rtype: Wave"""
	
	coords = wave.next()
	c0 = wave.dx[0] * N.arange(wave.shape[0])
	wave.nextPosition += len(c0) - 1

	coords = coords[:, N.newaxis].repeat(len(c0), 1)
	if wave.indices[0] == 0:
		coords[0] = c0
		wave.indices[0] = len(c0) - 1
	else:
		coords[0] = c0[::-1]
		wave.indices[0] = 0
	return Wave(coords, wave.coordinateLabels, [0], [1], ['index'])

def waveTranspose(wave, transposition):
	# do not include data set dimension (0) in transposition:
	dataTransposition = 1 + N.hstack((-1, transposition))
	data = wave.data.transpose(dataTransposition)
	
	x0 = wave.x0[transposition]
	dx = wave.dx[transposition]
	
	newLabels = []
	for dim in transposition:
		newLabels.append(wave.coordinateLabels[dim])
	
	newWave = Wave(data, wave.dataLabels, x0, dx, newLabels, \
		copy = True, iterationMode = wave.iterationMode)
	
	if hasattr(wave, 'fastLaserScanInformation'):
		newWave.fastLaserScanInformation = \
		 wave.fastLaserScanInformation.copy()
		 
	return newWave

def waveDimensionToDatasets(wave, selection, dimension):
	"""Select one dimension and make entries to datasets.
	
	This function selects one dataset of the given wave and makes a new
	wave from it. The new wave has one dimension less and has as many
	datasets as there were entries in the given wave in the given 
	dimension.
	
	@param wave: The Wave object to be transformed.
	@type wave: L{M.Wave}
	
	@param selection: The dataset to use.
	@type selection: Integer or String, see L{M.waveGetData}
	
	@param dimension: The dimension to be transformede to datasets.
	@type dimension: Integer
	
	@return: A new Wave object with only the data of the given dataset
	and one dimension less.
	@rtype: L{M.Wave}"""
	
	data, label = waveGetData(wave, selection)
	transposition = range(len(data.shape))
	transposition.pop(dimension)
	transposition.insert(0, dimension)

	data = data.transpose(transposition)

	dataLabels = []
	for set in range(len(data)):
		position = (wave.x0[dimension] + (wave.dx[dimension] * set))
		positionString = '%.4g' % position
		dataLabels.append(label + '_' + \
			wave.coordinateLabels[dimension] + '_' + positionString)

	x0, dx, coordinateLabels = [], [], []
	for dim in range(wave.nDims):
		if dim != dimension:
			x0.append(wave.x0[dim])
			dx.append(wave.dx[dim])
			coordinateLabels.append(wave.coordinateLabels[dim])

	return Wave(data, dataLabels, x0, dx, coordinateLabels, \
		copy = True)

def waveConvertToPositiveDx(wave):
	"""Returns a wave describing the same, but with dx > 0.
	
	This function checks for every dimension of the given wave, if the
	dx is positive. If this is not the case, the corresponding
	dimension is reverted, the x0 is set to the lowest coordinate
	value, and dx is made positive. Thus, the resulting wave contains
	the same information, but has positive dx values for all
	dimensions.
	
	@param wave: The object to be converted
	@type wave: L{Wave}"""
	data = wave.data.copy()
	x0 = wave.x0.copy()
	
	for dim in range(wave.nDims):
		if wave.dx[dim] < 0:
			data = data.swapaxes(0, dim + 1)[-1::-1].swapaxes(0, dim + 1)
			x0[dim] = x0[dim] + (wave.shape[dim] - 1) * wave.dx[dim]
	
	return Wave(data, wave.dataLabels, x0, N.abs(wave.dx), \
		wave.coordinateLabels, copy = False, \
		iterationMode = wave.iterationMode)

def waveSaveAsHDF5(wave, filename):
	"""Saves a wave in 	standardized HDF5 format. It can be opened in
	Igor with its built-in HDF5 package."""
	file = tables.openFile(filename+'.h5', mode='w', title='wave')
	file.createArray(file.root, 'data', wave.data, 'data')
	dataLabels = ['']*len(wave.dataLabels)
	for item in wave.dataLabels:
		dataLabels[wave.labelDict[item]] = item
	# store attributes
	file.root.data.attrs.dataLabels = N.array(dataLabels)
	file.root.data.attrs.coordinateLabels = N.array(wave.coordinateLabels)
	file.root.data.attrs.x0 = wave.x0
	file.root.data.attrs.dx = wave.dx
	file.root.data.attrs.iterationMode = wave.iterationMode
	file.setNodeAttr('/', 'MicPyFlavour', 'Wave')
	file.close()

def waveLoadFromHDF5(filename, mode = 'r'):
	with tables.openFile(filename+'.h5', mode) as file:
		try:
			MicPyFlavour = file.getNodeAttr('/', 'MicPyFlavour')
		except:
			MicPyFlavour = None
		
		if MicPyFlavour=='Wave' or MicPyFlavour==None:
			data = file.root.data.read()
			attrs = file.root.data.attrs
			dataLabels = attrs.dataLabels
			x0 = attrs.x0
			dx = attrs.dx
			coordinateLabels = attrs.coordinateLabels
			iterationMode = attrs.iterationMode
		
		elif MicPyFlavour=='HDF5ImageStack':
			imageArrays = [i for i in file.iterNodes('/', classname='EArray')]
			if len(imageArrays)>1:
				print('Warning: waveLoadFromHDF5: more than one array per HDF5 \
				file is not supported yet')
			imageArray = imageArrays[0]
			try:
				x0 = N.array(imageArray.getAttr('x0'))
			except:
				x0 = N.array([0.0]*len(imageArray.shape))
			try:
				dx = N.array(imageArray.getAttr('dx'))
			except:
				dx = N.array([1.0]*len(imageArray.shape))
			data = imageArray.read()[N.newaxis]
			# for reshaping to traditional MixPy style use
			# data = N.rollaxis(imageArray.read(),0,3)[N.newaxis]
			dataLabels = [imageArray.name]
			try:
				firstDim = imageArray.getAttr('first_dimension')
			except:
				firstDim = 'z'
			coordinateLabels = [firstDim, 'x','y']
			iterationMode = 'straight'
					
	return Wave(data = data, \
	 dataLabels = dataLabels, \
	 x0 = x0.copy(), \
	 dx = dx.copy(), \
	 coordinateLabels = coordinateLabels, \
	 iterationMode = iterationMode)

class _HDF5ImageStack(object):
	def __init__(self):
		self.closedFiles = []
		
	def __getitem__(self, index):
		return self.imageArray[index]
	
	def __iter__(self):
		for image in self.imageArray:
			yield image 
	
	# __enter__() and __exit__() enable usage of with statement
	def __enter__(self):
		return self
	
	def __exit__(self, type, value, traceback):
		self.close()
		return True
	
	@property
	def metaData(self):
		d = {}
		for name in self.imageArray.attrs._v_attrnamesuser:
			d[name] = self.imageArray.getAttr(name)
		return d
	
	def getMetaData(self, key):
		return self.imageArray.getAttr(key)
	
	def setMetaData(self, key, value):
		self.imageArray.setAttr(key, value)
			
	def append(self, frame, time=None):
		if self.maxFrames and (self.numberOfFrames >= self.maxFrames):
			self._startNewFile()
		self.imageArray.append(frame.reshape(self.appendSize)) # 8 bit ???
		if time:
			self.timeArray.append(time)
		self.numberOfFrames += 1
	
	def _startNewFile(self, filename = None):
		self.file.close()
		self.closedFiles.append(self.file)
		if filename:
			newname = filename
		else:
			r = re.search(r"(.*\D)(\d+$)", self.name)
			if r:
				name, number = r.groups()
				i = int(number)
			else:
				name = self.name
				i = 0
			while os.path.exists(name+str(i).zfill(2)+'.h5'):
				i += 1
			newname = name+str(i).zfill(2)
		shape = (0, self.frameSize[0], self.frameSize[1])
		atom = tables.Int16Atom()
		self.file = tables.openFile(newname+'.h5', mode = "w")
		self.imageArray = self.file.createEArray('/', 'channel0', atom, shape, \
			self.name, tables.Filters(complevel=self.complevel))
		self.numberOfFrames = 0
	
	def close(self):
		self.file.close()
	
	def __del__(self):
		self.close()

class HDF5ImageStack(_HDF5ImageStack):
	def __init__(self, name, frameSize, dtype=None, maxFrames=None, metaData={}, \
		complevel=1, streamAcqTime='start'):
		"""HDF5 container for image stacks or sequences. It can be used to for
		storage of recording of movies. Additional information, such as pixel
		size or frame rate, can be stored in metaData. HDF5ImageStack files
		can directly be opened in ImageJ with a suitable plug-in.
		
		@param name: filename
		@type name: String
		
		@param frameSize: Size of the frames. It must be the same for all images.
		@type frameSize: 2-Int-Tuple
		
		@param maxFrames: Number of frames after which a new HDF5 file is 
		created. Even though HDF5 files can be very large, other software might
		get problems to open files if they do not fit into memory.
		@type maxFrames: Int
		
		@param metaData: Additional information
		@type metaData: Dict'
		
		@param complevel: zlib compression level. Use default of 1 for movies.
		
		@param streamAcqTime: If 'start', start clock of image 
			acquisition is streamed to time-array. If 'end', the end of 
			acquisition is streamed. If None, the array for time will not be 
			initialised. 
		"""
		_HDF5ImageStack.__init__(self)
		self.frameSize = frameSize
		shape = (0, frameSize[0], frameSize[1])
		if dtype == None:
			dtype = N.dtype(N.int16)
		else:
			dtype = N.dtype(dtype)
		atom = tables.Atom.from_dtype(dtype)
		self.name = name
		self.file = tables.openFile(name+'.h5', mode = "w")
		# channel0 is used by the Ronneberger group
		self.imageArray = self.file.createEArray('/', 'channel0', atom, shape, \
			name, tables.Filters(complevel=complevel))
		self.streamAcqTime = streamAcqTime
		if self.streamAcqTime in ['start', 'end']:
			self.timeArray = self.file.createEArray('/', 'time0', \
				tables.Float32Atom(), (0,) , \
				name, tables.Filters(complevel=complevel))
		self.complevel = complevel
		self.appendSize = (1, frameSize[0], frameSize[1])
		self.numberOfFrames = 0
		self.maxFrames = maxFrames
		self.file.setNodeAttr('/', 'MicPyFlavour', 'HDF5ImageStack')
		# self.metaData is set in the property below
		self.setMetaData('first_dimension', 'z')
		for key, value in metaData.iteritems():
			self.setMetaData(key, value)

def openHDF5ImageStack(filename, mode = 'r'):
	"""Opens a HDF5 file with a Hdf5ImageStack.
	
	@param mode: 'r' for read-only, 'a' for being appendable."""
	#TODO: Consider several files
	imageStack = _HDF5ImageStack()
	imageStack.file = file = tables.openFile(filename + '.h5', mode)
	imageStack.imageArray = array = file.root.channel0
	if hasattr(file.root, 'time0'):
		imageStack.timeArray = file.root.time0
	imageStack.frameSize = (array.shape[1], array.shape[2])
	imageStack.name = filename
	imageStack.complevel = array.filters.complevel
	imageStack.appendSize = (1, array.shape[1], array.shape[2])
	imageStack.numberOfFrames = array.shape[0]
	imageStack.maxFrames = None
	return imageStack

def extractBackgroundFromHDF5ImageStack(filename, frames=slice(10)):
	"""Reads those frames given by parameter 'frame' and detects for each pixel 
	in which frame changes to the next one are minimal. Returns a background 
	array composed of all minimal pixels.
	
	@type frame: slice object
	@return: NumPy array with extracted background
	"""
	h = openHDF5ImageStack(filename, mode='r')
	a = h.imageArray[frames]
	d = N.abs(N.diff(a, n=1, axis=0))
	m = N.argmin(d, axis = 0)
	b = N.choose(m, a)
	return b

def splitHDF5ImageStack(filename, megabytes = None, numberOfImages = None, \
	suffix = 'split00'):
	"""Splits an HDF5ImageStack with filename either by numberOfImages or by
	size in megabytes on part has after decompression."""
	import threading
	import MicroscopyPython as M
	def _splitHDF5ImageStack():
		M.getApp().info('Splitting {0}.h5...'.format(filename))
		input = openHDF5ImageStack(filename, mode = 'r')
		numberOfFrames = input.imageArray.shape[0]
		if numberOfImages:
			numberOfFrames = min(numberOfFrames, numberOfImages)
		if megabytes:
			numberOfFrames = min(numberOfFrames, \
				megabytes * 1000000 / input.imageArray[0].nbytes)
		output = HDF5ImageStack(filename + ' ' + suffix, \
			input.imageArray[0].shape, maxFrames = numberOfFrames)
		for frame in input:
			output.append(frame)
		output.close()
		M.getApp().info('Splitting finished.')
	th = threading.Thread(target = _splitHDF5ImageStack)
	th.start()