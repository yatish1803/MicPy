from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.DataStructures.MicPyVoltage import \
	generateMicPyVoltageHeader
import MicroscopyPython
import numpy as N
import os


def waveFrom1dStream(filename, noData = False):
	"""Read data from a .bin file.
	
	This function will read the data in the given file and sort it to
	a L{Wave} object. It is assumed that the data type is float64 and
	the different datasets are interleaved.
	
	@param filename: The .MicPyVoltage file that contains the data. Do
	not add the .MicPyVoltage extension.
	@type filename: String
	
	@return: A 1D-L{Wave} object containing the data.
	@rtype: 1D-L{Wave}"""
	streamFile = file(filename + '.MicPyVoltage', 'rb')

	versionString = streamFile.read(30)
	
	(nChannels, sampleRate, t0) = N.fromfile(streamFile, count = 3, \
		dtype = float)
	
	if versionString == 'MicPyVoltage, vers. 2008-05-05':
		dtype = N.float64
		scaled = True
	elif versionString == 'MicPyVoltage, vers. 2008-07-16':
		dtype = N.float32
		scaled = True
	elif versionString in [\
		'MicPyVoltage, vers. 2008-12-16', 
		'MicPyVoltage, vers. 2011-05-10']:
		scaled = N.fromfile(streamFile, count = 1, dtype = float)[0]
		if scaled:
			dtype = N.float32
		else:
			dtype = N.int16
	else:
		print 'Wrong version'
	
	loadOffset = (versionString == 'MicPyVoltage, vers. 2011-05-10')
		
	dataLabels = []
	ranges = []
	offsetVoltage = []
	for _ in range(int(nChannels)):
		dataLabels.append(streamFile.read(100).rstrip())
		ranges.append(N.fromfile(streamFile, count = 2, dtype = float))
		if loadOffset:
			offsetVoltage.append(N.fromfile(streamFile, count = 1, dtype = float))
		else:
			offsetVoltage.append(N.NaN)
	ranges = N.array(ranges)
	offsetVoltage = N.array(offsetVoltage)
	
	if noData:
		data = N.zeros((nChannels, 1), dtype = dtype)
	else:
		data = N.fromfile(streamFile, dtype = dtype)
		streamFile.close()
		data = data.reshape(-1, len(dataLabels))
		data = data.transpose()
		
		if not scaled:
			maxValue = ranges.max(1)
			#scaling = maxValue / (2 ** 16 - 1)
			scaling = maxValue / (2 ** 11 - 1)
			data = data * scaling[:, N.newaxis]
		
	result = Wave.Wave(data, dataLabels, x0 = [t0], \
		dx = [1 / sampleRate], coordinateLabels = ['t'], copy = False)
	
	if noData:
		return (result, streamFile, scaled, ranges, offsetVoltage)
	else:
		return result

def waveFrom1dStreamSelectedChannels(filename, channelNumbers):
	wave, file, _, _, _ = waveFrom1dStream(filename, noData = True)

	dtype = wave.data.dtype
	totalChannels = len(wave.dataLabels)

	size = os.stat(filename + '.MicPyVoltage')[6]
	current = file.tell()
	dataBytes = size - current
	numbers = dataBytes / dtype.itemsize
	shape = [len(channelNumbers)]
	shape.append(numbers / totalChannels)

	data = N.zeros(shape, dtype = dtype)

	pos = 0
	while pos < shape[1] - 1:
		rawData = N.fromfile(file, dtype = dtype, count = totalChannels * 100000)
		rawData = rawData.reshape(-1, len(wave.dataLabels)).transpose()
		data[:, pos: pos + rawData.shape[1]] = rawData[channelNumbers]
		pos += rawData.shape[1]
	file.close()
		
	dataLabels = [wave.dataLabels[c] for c in channelNumbers]
	return Wave.Wave(data, dataLabels, wave.x0, wave.dx, \
		wave.coordinateLabels, copy = False)

def waveTo1dStream(wave, selection, filename):
	"""Export a 1d Wave to a .MicPyVoltage file.
	
	This function generates a .MicPyVoltage file and writes the
	data given in wave to that file according to the current
	format. Since a Wave does not support range information, the
	fields for the range information in the .MicPyVoltage file
	are filled with NaN.
	
	@param wave: The data to be exported.
	@type wave: 1d-L{Wave.Wave}
	
	@param selection: The datasets of the wave that are written.
	@type selection: List of Integers or Strings
	
	@param filename: The name of the output file, without the 
	'.MicPyVoltage' extension.
	@type filename: String"""
	
	assert wave.nDims == 1

	indices = Wave.waveGetIndicesFromSelection( \
		wave, selection)

	header = generateMicPyVoltageHeader( \
		sampleRate = 1.0 / wave.dx[0], \
		x0 = wave.x0[0], \
		scaled = True, \
		ranges = N.NaN * N.ones((len(selection), 2)), \
		offsetVoltage = N.NaN * N.ones((len(selection), 1)),
		labels = [wave.dataLabels[i] for i in indices])
	
	outData = wave.data[indices].transpose().astype(N.float32)
	
	file = MicroscopyPython.getApp().openCheckOverwrite( \
		filename + '.MicPyVoltage', 'wb')
	file.write(header)
	outData.tofile(file)
	file.close()
