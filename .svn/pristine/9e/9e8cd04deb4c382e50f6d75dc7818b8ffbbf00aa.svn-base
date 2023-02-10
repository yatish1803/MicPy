#***** Utilities.py *****

"""This file contains some classes and functions that are neither
used for controlling hardware, graphical user interfacing, nor
theoretical computations, but are nevertheless useful and necessary
for MicroscopyPython. This includes functions for writing and reading
data to and from harddisk. The storing and saving functions are
organized as follows.

store and load are used for writing and reading raw numpy arrays. No
additional information is saved. The only exception is the 'python'
format that can be used to save *any* python object to a file using
the pickle library.

Functions that are used for exporting complete L{M.Wave} objects have
the name pattern waveToXY where XY is the name of the target format.

Functions that are used for importing data to a L{M.Wave} object are
called waveFromXY where XY is the name of the imported format."""

# python libraries:

# With pickle it is possible to save / read python objects easily
# to / from files.
import pickle

# Pylab is used for ASCI-IO
import pylab as P

# Sockets are used for inter process communication (IPC), that makes
# it possible to execute a python script (*.pys) from an editor in
# the GUIShell (see GUIShell and FileExecuter classes in GUI.py)
import socket as S

import numpy as N
import os
import Image
import time

import wx
import cStringIO, zlib

import subprocess

#used for exception handling:
import sys, traceback
import glob, re

# MicPy imports:
import DataStructures, Settings, Theory
from DataStructures import Wave
import MicroscopyPython
import Definitions

def log(message):
	"""General logging method.
	
	log() can be imported and called from other MicPy modules."""
	timestamp = time.ctime()[11:19]
	MicroscopyPython.application.log(timestamp + ' ' + message)

def debug(message):
	"""General debugging method.
	
	debug() can be imported and called from other MicPy modules."""
	MicroscopyPython.application.debug(message)

def logError():
	errorInfo = sys.exc_info()
	log(str(errorInfo[0]))
	log(str(errorInfo[1]))
	trace = traceback.extract_tb(errorInfo[2])
	for element in trace:
		log(str(element))

def beep(freq, time):
	if sys.platform=='win32':
		import winsound
		winsound.Beep(freq, time)

def findHarddiskWriteRate():
	"""Find the writing rate of the harddisk.
	
	This function writes 100MB of data to a file named 'temp' and
	takes the time.
	
	@return: The rate in MB / s.
	@rtype: Float"""
	
	# generate 100MB of zeros:
	d=N.zeros(100 * (2**20 / 8), dtype = N.float64)

	t1 = time.time()
	d.tofile('temp')
	t2 = time.time()
	
	return 100.0 / (t2 - t1)

def waveFromTIFs(dirName, x0 = [0,0,0], dx = [1,1,1]):
	"""Load several TIF files to a 3D-L{Wave}.
	
	This function will load all TIF files in the given directory and
	return a L{Wave} object that contains all the data.
	
	@param dirName: Name of a directory in the current path. The
	function will load all TIF files in this directory.
	@type dirName: String
	
	@param x0: The x0 value of the wave to be generated. See
	L{Wave.__init__}.
	@type x0: Three element list of floats
	
	@param dx: The dx value of the wave to be generated. See
	L{Wave.__init__}.
	@type dx: Three element list of floats
	
	@return: The data in the TIF files. There will be one dataset
	called 'pixelValues'.
	@rtype: L{Wave}"""
	
	os.chdir(dirName)
	filenames = getAllFileNames('.tif') + getAllFileNames('.tiff')
	
	data = load(filenames[0], 'TIFF')
	shape = N.hstack((1, N.array(data.shape), len(filenames)))
	data = N.zeros(shape, dtype = N.uint16)
	
	for index in range(len(filenames)):
		data[0, :, :, index] = load(filenames[index], 'TIFF')
	
	os.chdir('..')
	
	return Wave(data, ['pixelValues'], x0, dx, ['x', 'y', 'index'])

def waveFromAfmAscii(filename, dataLabels):
	"""Load AFM measurement results to a 2D-L{Wave}.
	
	This function will use L{load} with the parameter 'afm-ascii' to
	load the data in the given file. The '\Scan size:' information in
	the header is used to find the correct dx value of the returned
	L{Wave}. A square scan region with equal dx in both dimensions is
	assumed.
	
	@param filename: Name of the ascii file that contains the AFM data
	@type filename: String
	
	@param dataLabels: The labels of the different datasets in the
	ascii file. See L{Wave.__init__}
	@type dataLabels: List of Strings
	
	@return: The data in the ascii file is scaled with 1e-9 if the
	exported units are 'nm'. All other units are left unscaled.
	@rtype: 2D-L{Wave}"""
	
	data = load(filename, 'AFM-ascii')
	data = data[:, -1::-1]
	
	infile = file(filename + '.asc')
	
	for line in infile:
		if line[:11] == '\Scan size:':
			scanSize = 1e-9 * float(line[12:-3])
			break
	
	dx = scanSize / (data.shape[1] - 1)

	return Wave(data, dataLabels, [0.0, 0.0], [dx, dx], ['x', 'y'])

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
	for ch in range(int(nChannels)):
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
		
	result = Wave(data, dataLabels, x0 = [t0], \
		dx = [1 / sampleRate], coordinateLabels = ['t'], copy = False)
	
	if noData:
		return (result, streamFile, scaled, ranges, offsetVoltage)
	else:
		return result

def waveFrom1dStreamSelectedChannels(filename, channelNumbers):
	wave, file, scaled, ranges ,offsetVoltage= \
		waveFrom1dStream(filename, noData = True)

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
	return Wave(data, dataLabels, wave.x0, wave.dx, \
		wave.coordinateLabels, copy = False)

def generateMicPyVoltageHeader(sampleRate, x0, scaled, ranges, \
	offsetVoltage, labels):
	"""Generate a String to be used as a header in MicPyVoltage files.
	
	This function returns a 
	@param sampleRate: The sampleRate to store, in Herz.
	@type sampleRate: Float
	
	@param x0: The coordinate of the first value, in seconds.
	@type x0: Float
	
	@param scaled: Defines wether the values are scaled in volts or are
	raw data.
	@type scaled: Bool
	
	@param ranges: The ranges of data acquisition that were active
	during acquisition, in volts.
	@type ranges: [[low, high], [low, high], ...]
	
	@param offsetVoltage: An offset of the signals in volts which is
	added before digitalization
	@type ranges: Float array
	
	@param labels: The names of the channels. Only 100 characters are
	stored per channel.
	@type labels: List of Stings
	
	@return: A String that shall be written to a file. Aftwards the
	data can be written to the same file. The file is then a
	.MicPyVoltage file.
	@rtype: String"""
	n = len(ranges)
	assert n == len(labels)
	
	header = 'MicPyVoltage, vers. 2011-05-10'
	
	generalInformation = N.array( \
		(n, sampleRate, x0, scaled), \
		dtype = float)
	header += generalInformation.tostring()
	
	for i in range(n):
		header += labels[i].ljust(100)[:100]
		header += N.array(ranges[i], dtype = float).tostring()
		header += N.array(offsetVoltage[i], dtype = float).tostring()
	
	return header

def waveTo1dStream(wave, selection, filename):
	"""Export a 1d Wave to a .MicPyVoltage file.
	
	This function generates a .MicPyVoltage file and writes the
	data given in wave to that file according to the current
	format. Since a Wave does not support range information, the
	fields for the range information in the .MicPyVoltage file
	are filled with NaN.
	
	@param wave: The data to be exported.
	@type wave: 1d-L{DataStructures.Wave}
	
	@param selection: The datasets of the wave that are written.
	@type selection: List of Integers or Strings
	
	@param filename: The name of the output file, without the 
	'.MicPyVoltage' extension.
	@type filename: String"""
	
	assert wave.nDims == 1

	indices = DataStructures.waveGetIndicesFromSelection( \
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
	
def decomposeMPV(inputMPV, points):
	"""Function loads the MicPyVoltage (MPV) inputMPV and saves a new
	MPV file for each dataLabel in inputMPV.
	
	@param inputMPV: file name of the MPV file (without '.MicPyVoltage' !)
	@type inputMPV: string

	@param points: maximum number of points in one the MPV file. If length of
	the waves inputMPV are larger, they are split. 
	@type points: integer
	
	@return: New MicPyVoltage files, named like 'inputMPV + _ + dataLabel[0]', ..."""
	w, file, scaled, ranges, offset = waveFrom1dStream(inputMPV, noData = True)
	file.close()		
		
		
	for i in range(len(w.dataLabels)):
		data = waveFrom1dStreamSelectedChannels(inputMPV, [i])	
		
		length = data.data.shape[1]
		num = N.int(N.floor(length / points))
		endPoints = length - (num * points)
		for j in range(num):
			data1 = N.zeros([1,points])
			data1[0,0:points] = data.data[0,j*points:(j+1)*points]
			data.data = data1
			data.shape = (data1.shape[1],)
			data1 = 0
			waveTo1dStream(data, [0], inputMPV + '_' + w.dataLabels[i] + '_' + str(j))
			data = 0
			data = waveFrom1dStreamSelectedChannels(inputMPV, [i])
		if (endPoints > 0):
			j += 1
			data1 = N.zeros([1,endPoints])
			data1[0,0:endPoints] = data.data[0,j*points:(j*points + endPoints)]
			data.data = data1
			data.shape = (data1.shape[1],)
			data1 = 0
			waveTo1dStream(data, [0], inputMPV + '_' + w.dataLabels[i] + '_' + str(j))
			data = 0
			data = waveFrom1dStreamSelectedChannels(inputMPV, [i])
		
		data = 0

def waveToWav(wave, selection, name):
	import wave as wavModule
	assert len(selection) == 2
	i = DataStructures.waveGetIndicesFromSelection(wave, selection)
	data = []
	outputRate = 44100
	for j in i:
		d =wave.data[j]
		if 1/wave.dx[0] > outputRate:
			downSampling = N.ceil(1/(wave.dx[0] * outputRate))
			outputRate = 1 / (wave.dx[0] * downSampling)
			d = Theory.downSample(d, downSampling)
		else:
			outputRate = 1/wave.dx[0]
		d -= d.mean()
		scaling = 2**15/N.max([d.max(), N.abs(d.min())])
		data.append(d * scaling)
	
	data = N.array(data).transpose()
	data = data.astype(N.int16)
	file = wavModule.open(name + '.wav', 'wb')
	file.setnchannels(2)
	file.setsampwidth(2)
	file.setframerate(outputRate)
	file.writeframes(data.tostring())
	file.close()

def waveFromBin(filename, channelNames, dt):
	"""Legacy function to read deprecated .bin files.
	
	Reads a .bin file in interleaved format with the number of
	channels according to channelNames.
	
	@return: The data in a correctly scaled wave.
	@rtype: L{DataStructures.Wave}"""
	
	data = N.fromfile(filename + '.bin', dtype = N.float64)
	
	data = data.reshape(-1, len(channelNames))
	data = data.transpose()
	
	return Wave(data, channelNames, x0 = [0], dx = [dt], \
		coordinateLabels = ['t'], copy = False)

def waveFromCameraStream(filename, regionWave = None, nth = 1):
	"""Loads a MicPyMovie and returns a tuple of waves with 
	pixel values and a time line.
	
	@param filename: Name of the streaming file
	@type filename: String
	
	@param regionWave: the region of the camera stream that should get
		converted to a wave
	@type regionWave: region wave 
	
	@param nth: time-lapse factor. Loads every n-th image. Must be >=1 
	@type nth: integer 
	
	@return: Pixel wave, time wave
	@rtype: 2-tuple""" 
	nth = int(nth) 
	streamFile = open(filename + '.MicPyMovie', 'rb')

	startIndices = N.fromfile(streamFile, dtype = N.int16, count = 2)
	stopIndices = N.fromfile(streamFile, dtype = N.int16, count = 2)
	x0 = N.fromfile(streamFile, dtype = N.float64, count = 3)
	x0[2] = 0
	dx = N.fromfile(streamFile, dtype = N.float64, count = 3)
	dx[2] = 1

	numberOfRows = stopIndices[0] - startIndices[0]
	numberOfCols = stopIndices[1] - startIndices[1]

	numberOfPixels = int(numberOfRows) * int(numberOfCols)
	bytesPerFrame = (numberOfPixels * 2) + 8

	filesize = os.stat(filename + '.MicPyMovie')[6]
	numberOfFrames = (filesize - 56) / bytesPerFrame
	waveNumberOfFrames = N.ceil(numberOfFrames / float(nth))
	
	if regionWave == None:
		pixelData = N.zeros( \
			(1, numberOfRows, numberOfCols, waveNumberOfFrames), \
			dtype = N.int16)
		timeData = N.zeros((1, waveNumberOfFrames), dtype = N.float64)
	
		for f in range(numberOfFrames):
			i = (f % nth)
			if i==0:
				timeData[0, f/nth] = \
				  N.fromfile(streamFile, dtype = N.float64, count = 1)
				d = N.fromfile(streamFile, \
				  dtype = N.int16, count = numberOfPixels)
				pixelData[0, :, :, f/nth] = d.reshape(numberOfRows, \
															  numberOfCols)
			else:
				N.fromfile(streamFile, dtype = N.float64, count = 1)
				N.fromfile(streamFile, dtype = N.int16, \
				 count = numberOfPixels)
	else:
		regionCornerCoords = \
		 DataStructures.waveGetCornerCoordinates(regionWave)
		regionCornerCoordsSorted = N.sort(regionCornerCoords, axis=1)
		
		frameCornerCoords = N.zeros((2,2)) # shape [[x1,x2],[y1,y2]]
		frameCornerCoords[:,0] = x0[:2]
		frameCornerCoords[0,1] = x0[0] + ((numberOfRows - 1) * dx[0])
		frameCornerCoords[1,1] = x0[1] + ((numberOfCols - 1) * dx[1])
		frameCornerCoordsSorted = N.sort(frameCornerCoords, axis=1)
		
		for i in [0,1]:
			if (regionCornerCoordsSorted[i,0] < frameCornerCoordsSorted[i,0]) or \
				(regionCornerCoordsSorted[i,1] > frameCornerCoordsSorted[i,1]):
				print 'invalid region'
				return
		
		regionStartIndices = (startIndices[0] + \
		   N.round((frameCornerCoordsSorted[0,1] - \
		   regionCornerCoordsSorted[0,1])/N.abs(dx[0])),
		 startIndices[1] + N.round((frameCornerCoordsSorted[1,1] - \
			regionCornerCoordsSorted[1,1])/N.abs(dx[1])))
		regionStopIndices = (stopIndices[0] - \
			N.round((regionCornerCoordsSorted[0,0] - \
		   frameCornerCoordsSorted[0,0])/N.abs(dx[0])),
		   stopIndices[1] - N.round((regionCornerCoordsSorted[1,0] - \
			frameCornerCoordsSorted[1,0])/N.abs(dx[1])))
		
		numberOfRowsRegion = regionStopIndices[0] - regionStartIndices[0]
		numberOfColsRegion = regionStopIndices[1] - regionStartIndices[1]
		
		pixelData = N.zeros((1, numberOfRowsRegion, numberOfColsRegion,\
						 waveNumberOfFrames), dtype = N.uint16)
		timeData = N.zeros((1, waveNumberOfFrames), dtype = N.float64)
		
		for f in range(numberOfFrames):
			i = (f % nth)
			if i==0:
				timeData[0,f/nth] = N.fromfile(streamFile, \
					dtype = N.float64, count = 1)
				d = N.fromfile(streamFile, dtype = N.int16, \
					count = numberOfPixels)
				d = N.reshape(d, (numberOfRows, numberOfCols))
				pixelData[0,:,:,f/nth] = \
				 d[regionStartIndices[0]-startIndices[0]: \
				 regionStopIndices[0]-stopIndices[0], \
			  regionStartIndices[1]-startIndices[1]: \
			  regionStopIndices[1]-stopIndices[1]]
			else:
				N.fromfile(streamFile, dtype = N.float64, count = 1)
				N.fromfile(streamFile, dtype = N.int16, \
				 count = numberOfPixels)
			
		for i in (0,1):
			if dx[i] < 0:
				x0[i] = regionCornerCoordsSorted[i,1]

	pixelWave = Wave(pixelData, ['pixelValues'], x0, dx, \
		['x', 'y', 'index'], copy = False)
	timeWave = Wave(timeData, ['acquisitionTime'], [0], [1], \
		['index'], copy = False)
	
	streamFile.close()
	
	return (pixelWave, timeWave)

def waveToTIFs(wave, dirName):
	"""Writes tif images from 3D wave.
	
	This function will generate tif files for every data set and every
	z coordinate (dimension# 2) in the given wave. The function
	generates a new directory dirName, where it puts the files.
	
	@param wave:	The data to be written.
	@type wave:	A 2D or 3D L{DataStructures.Wave} object
	
	@param dirName: name of directory to be generated
	@type dirName: String"""
	
	os.mkdir(dirName)
	os.chdir(dirName)
	
	for label in wave.dataLabels:
		data, label = DataStructures.waveGetData(wave, label)
		if len(data.shape) == 2:
			data = data[:, :, N.newaxis]
		for zIndex in range(data.shape[2]):
			store(data[:, :, zIndex], label + '_' + \
				repr(zIndex).rjust(5, '0'), \
				format = 'TIFF')
	
	os.chdir('..')

def rebuildMicPyC():
	"""Compiles the MicPy C-Extension.
	
	This function generates a subprocess that compiles the MicPyC
	extension. The output file 'MicPyC.pyd' is moved to the
	MicroscopyPython directory and can then be imported using
	'from MicroscopyPython import MicPyC'.
	
	This function raises an error if MicPyC is already imported, since
	the .pyd file cannot be overwritten in this case."""
	originalPath = os.getcwd()
	
	micPyCPath = MicroscopyPython.__path__[0] + '\MicPyC'
	os.chdir(micPyCPath)

	subprocess.call([ \
			'python', 'setup.py', 'build', '--compiler=mingw32'])

	source = "build\lib.win32-2.6\MicPyC.pyd"
	dest = "..\MicPyC.pyd"
	try:
		os.remove(dest)
	except OSError:
		pass
	
	try:
		os.rename(source, dest)
	except OSError:
		log('Cannot overwrite MicPyC.pyd')
	
	os.chdir(originalPath)
	
def loadMicPyCModule():
	"""Loads the MicPy-C module and makes it available using 
	MicroscopyPython.MicPyC."""
	try:
		from MicroscopyPython import MicPyC
	except ImportError:
		rebuildMicPyC()
		from MicroscopyPython import MicPyC
	MicroscopyPython.MicPyC = MicPyC

def imageJopen(filename):
	"""Generates open command for ImageJ scripts.
	
	@param filename: The filename to open.
	@type filename: String
	
	@return: A command that can be used in an ImageJ script.
	@rtype: String"""
	
	return 'open("' + filename + '");\n'

def imageJWriteReadyFile():
	command = 'newImage("Untitled", "8-bit White", 400, 400, 1);\n'
	command += 'run("Save", "save=' + os.getcwd() + '\\ready.tif");\n'
	return command.replace('\\', '\\\\')

def imageJPoll():
	while not os.access('ready.tif', os.F_OK):
		time.sleep(0.5)

def imageJLoadImageSequence(filename, n):
	command = 'run("Image Sequence...", "open='
	command += os.getcwd() + '\\'
	command += filename
	command = command.replace('\\', '\\\\')
	command += ' number=' + repr(n)
	command += ' starting=1 increment=1 scale=100'
	command += ' file=[] or=[] sort");\n'
	return command

def imageJConvertImagesToStack():
	"""Generates a command for ImageJ scripts.
	
	The command will convert the open images to a stack.
	
	@return: The command string.
	@rtype: String"""
	
	return 'run("Convert Images to Stack");\n'

def imageJSave(filename):
	"""Generates save command for ImageJ scripts.
	
	The save command will save in the TIF format.
	
	@param filename: The filename to save to.
	@type filename: String"""
	
	command = 'saveAs("Tiff", "' + os.getcwd() + '\\' + filename
	command = command.replace('\\', '\\\\')
	return command + '");\n'
	

def imageJSaveAsAvi(filename, quality = 90, frameRate = 10):
	"""Generates a save-to-avi command for ImageJ scripts.
	
	The command will save the current stack in a running ImageJ
	application to a jpeg-compressed avi file.
	
	@param filename: The file to save to without .avi extension.
	@type filename: String
	
	@param quality: compression quality 0..100
	@type quality: Integer
	
	@param frameRate: The frame rate in frames per second.
	@type frameRate: Integer"""
	
	assert quality in range(101)
	assert frameRate in range(100)
	
	command = 'run("AVI... ", "compression=JPEG '
	command += 'jpeg=' + repr(quality) + ' '
	command += 'frame=' + repr(frameRate) + ' '
	command += 'save=' + os.getcwd() + '\\' + filename + '.avi'
	command = command.replace('\\', '\\\\')
	command += '");\n'
	return command

def convertTIFsToStack(filenames, outputName):
	"""Reads TIF files and writes one TIF file containing a stack.
	
	This function generates an ImageJ script that opens the given
	filenames, converts them to a stack, and saves the stack under the
	given outputName. The script is then called.
	
	@param filenames: List of filenames without '.tif' ending.
	@type filename: List of Strings
	
	@param outputName: Name of the file that contains the stack. '.tif'
	is added automatically.
	@type outputName: String""" 
	script = ''
	for name in filenames:
		script += imageJopen(name + '.tif')
	script += imageJConvertImagesToStack()
	script += imageJSave(outputName + '.tif')
	imageJRunScript(script)
	
def imageJRunScript(script, macro = False):
	"""Run an ImageJ script.
	
	This function writes the given script to the file 'script.txt' in
	the current directory. If the file already exists, it is
	overwritten. Then, ImageJ is called with a commandline option that
	causes the script to be executed.
	
	@param script: The script commands to run.
	@type script: String
	
	@param macro: Defines, if the script is run in macro or batch mode.
	If macro == True, the ImageJ program will stay open after the macro
	was performed.
	@type macro: Bool"""
	
	if macro:
		mode = '-macro'
	else:
		mode = '-batch'
	
	imageJ = Settings.Theory.imageJpath
	
	s = open('script.txt', 'w')
	s.write(script)
	s.close()
	
	subprocess.call([imageJ, mode, 'script.txt'])

def waveToAvi(wave, filename, quality = 90, frameRate = 10):
	"""Save a 3d Wave to a avi movie.
	
	This function uses L{waveToTIFs} to convert the given Wave to tif
	files in a 'temp' directory. Then ImageJ is used to open these
	files and save them using L{imageJSaveAsAvi}. The tif files and the
	'temp' directory are removed afterwards.
	
	@param wave: The data to save.
	@type wave: L{DataStructures.Wave}
	
	@param filename: The output filename without .avi extension.
	@type filename: String
	
	@param quality: The compression quality (0..100)
	@type quality: Integer
	
	@param frameRate: The frame rate in frames per second.
	@type frameRate: Integer"""
	waveToTIFs(wave, 'temp')
	os.chdir('temp')
	names = getAllFileNames('.tif')
	script = ''
	script += imageJLoadImageSequence(names[0] + '.tif', len(names))
	script += imageJSaveAsAvi('../' + filename, quality, frameRate)
	script += imageJWriteReadyFile()
	
	imageJRunScript(script)
	
	imageJPoll()
	
	for name in names:
		os.remove(name + '.tif')
	os.remove('script.txt')
	os.remove('ready.tif')
	os.chdir('..')
	os.rmdir('temp')


def waveToIgorText(wave, filename, force = False):
	"""Export wave to IGOR text file.
	
	This function will write the data given in wave to the file given
	in filename. The format of the file is the IGOR text file format so
	that dragging and dropping the generated file to IGOR is possible.
	An IGOR-wave for every data set in the MicroscopyPython-wave is
	generated. The name of the dataset is used as the wave name in
	IGOR. '.' is replaced with '_' and '-' is replaced with 'neg' to
	generate proper names. Additionally, the length of the name is
	confined to 30 characters. If the dataset label is longer, it is
	shortened from the beginning. The file also contains information on
	scaling so that the data scaling in IGOR will be the same as in
	MicroscopyPython.
	
	If the file already exists, its contents will be overwritten.
	
	@param wave: The data to be saved.
	@type wave: L{DataStructures.Wave}
	
	@param filename: filename without extension
	@type filename: String"""
	
	outFile = MicroscopyPython.getApp().openCheckOverwrite( \
		filename + '.itx', 'w', force)
	outFile.write('IGOR\n')

	igorTypeDict = {
		N.dtype(N.float32).name : 'S',
		N.dtype(N.float64).name : 'D',
		N.dtype(N.int32).name : 'I',
		N.dtype(N.int16).name : 'W',
		N.dtype(N.uint16).name : 'W/U'}
	
	for label in wave.dataLabels:
		igorLabel = label.replace('-', 'neg').replace('.', '_')
		igorLabel = igorLabel.replace('(', '_').replace(')', '_')
		if igorLabel in ['x', 'y', 'z', 't']:
			igorLabel += '_'
		igorLabel = igorLabel[-30:]
		
		outFile.write('WAVES/' + igorTypeDict[wave.data.dtype.name])
		outFile.write('/N = (')
		for dim in range(len(wave.shape)):
			outFile.write(repr(wave.shape[dim]))
			if not dim == len(wave.shape) - 1:
				outFile.write(', ')
		outFile.write(') ' + igorLabel + '\n')
		outFile.write('BEGIN\n')
		
		data, lab = DataStructures.waveGetData(wave, label)
		data = data.transpose(N.roll(range(wave.nDims), -2))
		
		for slice in data:
			text = repr(slice.ravel().tolist())
			text = text[1: -1].replace(', ', '\t')
			outFile.write(text + '\n')
		
		outFile.write('END\n')
		
		dims = ['x', 'y', 'z', 't']
		
		for dimIndex in range(wave.nDims):
			outFile.write('X ' + generateIgorSetScaleString(igorLabel, \
				dimIndex, wave.x0[dimIndex], wave.dx[dimIndex], \
				wave.coordinateLabels[dimIndex]) + '\n')
	
	outFile.close()

def waveToHDF5(wave, filename, force=False):
	if not force and os.path.exists(filename):
		log('wavetoHDF5: file already exists')
	else:
		DataStructures.waveSaveAsHDF5(wave, filename)

def waveToArraySource(wave, dataSelect, setOrigin):
	import enthought.mayavi.sources.array_source
	
	if setOrigin:
		origin = 1e6 * wave.x0
	else:
		origin = N.zeros(3)
	
	source = enthought.mayavi.sources.array_source.ArraySource( \
		spacing = 1e6 * wave.dx, origin = origin)
	
	source.scalar_data, label = \
		DataStructures.waveGetData(wave, dataSelect)
	return source

def waveToVectorArraySource(wave, setOrigin):
	import enthought.mayavi.sources.array_source
	
	if setOrigin:
		origin = 1e6 * wave.x0
	else:
		origin = N.zeros(3)
	
	source = enthought.mayavi.sources.array_source.ArraySource( \
			spacing = 1e6 * wave.dx, origin = origin)
	
	source.vector_data = wave.data.transpose(1, 2, 3, 0)
	return source

def waveToScalarVTKFile(wave, dataSelect, filename, \
	setOrigin = False):
	src = waveToArraySource(wave, dataSelect, setOrigin)
	
	from enthought.tvtk.api import tvtk
	writer = tvtk.XMLImageDataWriter(input = src.image_data, \
		file_name = filename + '.vti', data_mode = 'binary')
	
	writer.write()

def waveToVectorVTKFile(wave, filename, setOrigin = False):
	src = waveToVectorArraySource(wave, setOrigin)
	
	from enthought.tvtk.api import tvtk
	writer = tvtk.XMLImageDataWriter(input = src.image_data, \
		file_name = filename + '.vti', data_mode = 'binary')
	
	writer.write()

def writeIgorMacro(filename, macroName, commandStrings):
	outFile = file(filename + '.ipf', 'w')
	outFile.write('macro ' + macroName + '()\n')
	
	for command in commandStrings:
		outFile.write('   ' + command + '\n')
	
	outFile.write('end\n')
	outFile.close()
	
def generateIgorGBLoadWaveString(filename, numberOfDataSets, \
	baseName, dtypePython, dtypeIgor = N.float64, skip = 0):
	"""Generate a string that loads binary file in IGOR.
	
	@param filename:	The filename of the binary file to be loaded. The
	.MicPyVoltage extension is added automatically.
	@type filename:	String
	"""
	
	string = 'GBLoadWave/O/B/V/N = ' + baseName

	# define types:
	typeDict = {
	N.dtype(N.int16).name : '16',
	N.dtype(N.float32).name : '2',
	N.dtype(N.float64).name : '4'}
	
	string += '/S=' + repr(skip)
	
	string += '/T={' + typeDict[N.dtype(dtypePython).name] + ', '
	string += typeDict[N.dtype(dtypeIgor).name] + '}'
	
	string += '/W = ' + repr(numberOfDataSets) + ' '
	
	string += '"' + filename + '.MicPyVoltage"'
	
	return string

def generateIgorSetScaleString(waveName, dimensionIndex, x0, dx, \
	coordinateLabel):
	
	dims = ['x', 'y', 'z', 't']
	
	string = 'SetScale/P ' + dims[dimensionIndex] + ' '
	string += repr(x0) + ', '
	string += repr(dx) + ', "'
	string += coordinateLabel + '", '
	string += waveName
	
	return string

def generateIgorSetVariableString(variableName, value):
	return 'variable/G ' + variableName + ' = ' + repr(value)

def generateIgorScaleString(waveName, scaling):
	return waveName + ' *= ' + repr(scaling)

def writeIPFAccordingTo1dStream(filename):
	streamFile = MicroscopyPython.getApp().openCheckOverwrite( \
		filename + '.MicPyVoltage', 'rb')

	versionString = streamFile.read(30)
	
	(nChannels, sampleRate, t0) = N.fromfile(streamFile, count = 3, \
		dtype = float)
	
	if versionString == 'MicPyVoltage, vers. 2008-05-05':
		dtype = N.float64
		skip = 54 + (nChannels * 116)
		scaled = True
	elif versionString == 'MicPyVoltage, vers. 2008-07-16':
		dtype = N.float32
		skip = 54 + (nChannels * 116)
		scaled = True
	elif versionString == 'MicPyVoltage, vers. 2008-12-16':
		skip = 62 + (nChannels * 116)
		scaled = N.fromfile(streamFile, count = 1, dtype = float)[0]
		if scaled:
			dtype = N.float32
		else:
			dtype = N.int16
	
	else:
		print 'Wrong version'

	dataLabels = []
	ranges = []
	for ch in range(int(nChannels)):
		dataLabels.append(streamFile.read(100).rstrip())
		ranges.append(N.fromfile(streamFile, count = 2, dtype = float))
	ranges = N.array(ranges)
	
	if not scaled:
		scaling = 2 * ranges.max(1) / (2 ** 16 - 1)
	
	streamFile.close()

	baseName = 'signal'

	commands = [generateIgorGBLoadWaveString( \
		filename, numberOfDataSets = nChannels, baseName = baseName, \
		dtypePython = dtype, skip = skip)]
	for ch in range(nChannels):
		waveName = baseName + repr(ch)
		if not scaled:
			commands.append(\
				generateIgorScaleString(waveName, scaling[ch]))
		commands.append(generateIgorSetScaleString( \
			waveName, dimensionIndex = 0, \
			x0 = t0, dx = 1/sampleRate, coordinateLabel = 't'))

	writeIgorMacro(filename, 'read_' + filename, commands)

def store(data, filename, format = 'python', force = False):
	"""Save some data to a file.
	
	@param data: data to be saved
	@type data: Void
	@param filename: name of diskfile without extension
	@type filename: String
	@param format: currently the following formats are supported:
	'python': save in python/pickle format, extension: .pkl;
	'TIFF': save as TIFF image, extension: .tif
	'TIFFStack': save as TIFFstack image, extension: .tiff
		(only takes numpy-arrays)
	@type format: String"""
	if filename == None:
		return
	if 'python' == format:
		outFile = MicroscopyPython.getApp().openCheckOverwrite( \
			filename + '.pkl', 'wb', force)
		# use modern binary protocol 2, to make files small:
		pickle.dump(data, outFile, protocol = 2)
		outFile.close()
	elif 'TIFF' == format:
		outFile = MicroscopyPython.getApp().openCheckOverwrite( \
			filename + '.tif', 'wb', force)
		if data.dtype != N.dtype('int16'):
			data = data.astype(N.int16)
		im = Image.fromstring('I;16', \
			(data.shape[1], data.shape[0]), data.tostring())
		im.save(outFile, format = 'TIFF')
		outFile.close()
	elif 'TIFFStack' == format:
		if (type(data) == N.ndarray):
			dx = 1
			if data.ndim != 3:
				if data.ndim == 2:
					data.shape = (1, data.shape[0], data.shape[1])
				elif data.ndim == 1:
					data.shape = (1,1,data.shape[0])
				else:
					raise NotImplementedError, 'Trying to save wrong dimensioned data to TIFFStack'
			
			tuff = TIFFStackWriter(filename, data[0].shape, dx, data.dtype.type)
			for i in range (0,data.shape[0]):
				tuff.addFrame(data[i])
			tuff.close()
	else:
		raise NotImplementedError, 'File format not supported'

def load(filename, format = 'python'):
	"""Load data from a file.
	
	This function will return the loaded data.
	@param format: 'python', 'autoscan-log', 'piezoscan-bin', 
				   'piezoscan-log', 'TIFF', 'TIFF8bit', 'AFM-ascii', 
				   'HDF5ImageStack' """
	
	if 'python' == format:
		inFile = open(filename + '.pkl', 'rb')
		data = pickle.load(inFile)
		inFile.close()
	
	if 'autoscan-log' == format:
		inFile = open(filename + '.log', 'r')
		temp = open('temp.log', 'w')
		
		for line in inFile:
			if line[0:3] == 'END':
				break
			temp.write(line)
		
		temp.close()
		
		data = P.load('temp.log', skiprows = 3, unpack = True)
		
		os.remove('temp.log')
		inFile.close()
	
	if 'piezoscan-bin' == format:
		inFile = open(filename + '.BIN', 'rb')
		
		string = inFile.read()
		
		rawdata = P.fromstring(string[38:], P.int16)
		
		numberOfChannels = 4
		length = rawdata.size / numberOfChannels
		data = N.empty((numberOfChannels, length))
		for i in range(numberOfChannels):
			data[i] = rawdata[i:4 * length:4] * 10.0 / (2 ** 11)
		inFile.close()
	
	if 'piezoscan-log' == format:
		d = load(filename, 'piezoscan-bin')
		
		inFile = open(filename + '.ipf', 'r')
		
		string = inFile.read()
		
		setscale = string[string.find('setscale') :]
		setscale = setscale[:setscale.find('\n')]
		setscale = setscale.split(',')
		
		sampleRate = float(setscale[1][3:-1])
		
		dataLabels = setscale[3:]
		
		data = Wave(d, dataLabels, [0], [1/sampleRate], ['t'])
		inFile.close()
	
	if 'TIFF' == format:
		try:
			name = filename + '.tif'
			inFile = open(name, 'r')
		except IOError:
			name = filename + '.tiff'
			inFile = open(name, 'r')
		if 'MM' == inFile.read(2):
			# big endian:
			type = N.dtype('>u2')
		else:
			# little endian:
			type = N.dtype('<u2')
		inFile.close()
		
		im = Image.open(name)
		data = N.fromstring(im.tostring(), dtype = type)
		data = data.reshape(im.size[1], im.size[0])
	
	if 'TIFF8bit' == format:
		try:
			im = Image.open(filename + '.tif')
		except IOError:
			im = Image.open(filename + '.tiff')
		data = N.fromstring(im.tostring(), dtype = N.uint8)
		data = data.reshape(im.size[1], im.size[0])
	
	if 'AFM-ascii' == format:
		infile = file(filename + '.asc')
		
		temp = None
		index = -1
		dataFlag = False
		scaling = []
		
		for line in infile:
			if len(line) == 1:
				dataFlag = False
			if dataFlag == True:
				temp.write(line)
			if line[:21] == '\Exported image units':
				dataFlag = True
				index += 1
				if temp:
					temp.close()
				temp = open('temp' + repr(index) + '.asc', 'w')
				if line[-3:-1] == 'nm':
					scaling.append(1e-9)
				else:
					scaling.append(1.0)
				
		if temp:
			temp.close()
		infile.close()
		
		data = []
		for dataset in range(index + 1):
			filename = 'temp' + repr(dataset) + '.asc'
			data.append(scaling[dataset] * P.load(filename)[N.newaxis])
			os.remove(filename)
		
		data = N.vstack(data)
		
	if 'HDF5ImageStack' == format:
		import tables
		
		file = tables.openFile(filename + '.h5')
		assert file.getNodeAttr('/','MicPyFlavour') == format
		imageData = file.root.channel0.read()
		attr = file.root.channel0.attrs
		file.close()
		
		# data is a tuple (numpy.ndarray, tables.attributeset.AttributeSet)
		data = (imageData, attr)
		
	return data

def generateWorkingDirectoryByDate(parentPath):
	"""Set the Working Directory to a folder named with the 
	current date. If this folder does not exist such a folder
	is created.

	@param parentPath: directory where the folder should be created
	/parent Path of existing Folder	
	@type parentPath: String"""
	
	year =str(time.localtime()[0])
	month = str(time.localtime()[1]).rjust(2, '0')
	day = str(time.localtime()[2]).rjust(2, '0')

	path=parentPath + '/' +year + '.' +month + '.' + day

	if not os.path.isdir(path):
		os.mkdir(path)
	os.chdir(path)

def autoLoad(filename):
	"""Imports data depending on the filename suffix.
	
	This function checks the suffix of the given filename and choses an
	appropriate loading function to import the data. So far it can
	handle:
	.pkl -> load()
	.MicPyMovie -> waveFromCameraStream()
	.MicPyVoltage -> waveFrom1dStream()
	
	The current working directiory is changed to the path of the given
	file.
	MicPyVoltage files contain a timeline which is not loaded with this
	function.
	
	@param filename: The file to load with complete path information
	and suffix.
	@type filename: String
	
	@return: (wave, name)
	the data that was loaded
	the name of the file without path information and suffix
	@rtype: (L{DataStructures.Wave}, String)"""
	
	file, notUsed, path = filename[-1::-1].partition('\\')
	file = file[-1::-1]
	path = path[-1::-1]
		
	os.chdir(path)
	if file[-4:] == '.pkl':
		name = file[:-4]
		wave = load(name)
	elif file[-11:] == '.MicPyMovie':
		name = file[:-11]
		wave = waveFromCameraStream(name)[0]
	elif file[-13:] == '.MicPyVoltage':
		name = file[:-13]
		wave = waveFrom1dStream(name)
	elif file[-3:] == '.h5':
		name = file[:-3]
		wave = DataStructures.waveLoadFromHDF5(name)
	else:
		raise IOError
	return wave, name

def getAllFileNames(extension, folder = '.'):
	"""Get all filenames with extension in the current directory. 
	
	This function uses os.listdir() to get a list of the files in
	directory 'folder'. The list is filtered, so that only files
	with the given extension are kept. The resulting list of filenames
	is returned. 
	
	@param folder: folder containing files
	@type folder: String 
	@return: List of the filenames with the given extension. The
	extension is omitted in the list.
	@rtype: List of Strings"""
	
	filenames = os.listdir(folder)
	extFiles = []
	for name in filenames:
		if name[-len(extension):] == extension:
			extFiles.append(name[: -len(extension)])
	
	return extFiles

def sendSocket(msg, port):
	"""Send a message to a port.
	
	This function will send the string in msg to port of the
	loopback device 127.0.0.1. This function can be used for
	inter process communication (IPC)."""
	maxLength = Settings.ScriptInterface.socketMsgMaxLength
	assert len(msg) <= maxLength
	# fill up with blanks:
	msg = msg.ljust(maxLength)	
	
	sock = S.socket(S.AF_INET, S.SOCK_STREAM)
	sock.connect(('127.0.0.1', port))
	
	totalsent = 0
	while totalsent < maxLength:
		# try to send complete message:
		sent = sock.send(msg[totalsent:])
		if sent == 0:
			raise RuntimeError, \
				"socket connection broken"
		totalsent += sent

class SocketServer:
	"""Server waiting for connections.
	
	A SocketServer waits for connections made by sendSocket().
	The messages can be received by read(). Use this class for
	inter process communication (IPC)."""
	def __init__(self, port):
		"""Constructor.
		
		Listen to port on the loopback device 127.0.0.1."""
		self.sock = S.socket(S.AF_INET, S.SOCK_STREAM)
		self.sock.setsockopt(S.SOL_SOCKET, S.SO_REUSEADDR, 1)
		self.sock.settimeout(1.0)
		self.sock.bind(('127.0.0.1', port))
		self.sock.listen(1)	# allow a maximum of one connection
	
	def read(self):
		"""Wait for and receive messages.
		
		This function will return when a message is received."""
		try:
			(client, addr) = self.sock.accept()
		except S.timeout:
			return ''
		
		msg = ''
		maxLength = Settings.ScriptInterface.socketMsgMaxLength
		while len(msg) < maxLength:
			# try to read complete message:
			try:
				chunk = client.recv(maxLength - len(msg))
				msg += chunk
			except:
				pass
					
		return unicode(msg, 'iso-8859-1')

def getUncheckBitmap():
	"""Provides an wxBitmap object for an unchecked checkbox in a 
	wx window."""
	data = zlib.decompress(
"x\xda\xeb\x0c\xf0s\xe7\xe5\x92\xe2b``\xe0\xf5\xf4p\t\x02\xd2\x02 \xcc\xc1\
\x06$\xe5?\xffO\x04R,\xc5N\x9e!\x1c@P\xc3\x91\xd2\x01\xe4\xbb{\xba8\x86X\xf4\
&\xa7\xa4$\xa5-`1\x08\\2\xbb\xb1\xb1\x91\xf5\xd8\x84o\xeb\xff\xfaw\x1d[.=[2\
\x90'\x01\x08v\xec]\xd3\xa3qvU`l\x81\xd9\xd18\t\xd3\x84+\x0cll[\xa6t\xcc9\
\xd4\xc1\xda\xc3<O\x9a1\xc3\x88\xc3j\xfa\x86_\xee@#\x19<]\xfd\\\xd69%4\x01\
\x00\xdc\x80-\x05" )
	return wx.BitmapFromImage(wx.ImageFromStream( \
		cStringIO.StringIO(data)))

def getCheckBitmap():
	"""Provides an wxBitmap object for a checked checkbox in a 
	wx window."""
	data = zlib.decompress(
'x\xda\xeb\x0c\xf0s\xe7\xe5\x92\xe2b``\xe0\xf5\xf4p\t\x02\xd2\x02 \xcc\xc1\
\x06$\xe5?\xffO\x04R,\xc5N\x9e!\x1c@P\xc3\x91\xd2\x01\xe47{\xba8\x86X\xf4&\
\xa7\xa4$\xa5-`1\x08\\2\xbb\xb1\xb1\x91\xf5\xd8\x84o\xeb\xff\xfaw\x1d[.=[2\
\x90\'\x01\x08v\xec\\2C\xe3\xec+\xc3\xbd\x05fG\xe3\x14n1\xcc5\xad\x8a8\x1a\
\xb9\xa1\xeb\xd1\x853-\xaa\xc76\xecb\xb8i\x16c&\\\xc2\xb8\xe9Xvbx\xa1T\xc3U\
\xd6p\'\xbd\x85\x19\xff\xbe\xbf\xd7\xe7R\xcb`\xd8\xa5\xf8\x83\xe1^\xc4\x0e\
\xa1"\xce\xc3n\x93x\x14\xd8\x16\xb0(\x15q)\x8b\x19\xf0U\xe4\xb10\x08V\xa8\
\x99\xf3\xdd\xde\xad\x06t\x0e\x83\xa7\xab\x9f\xcb:\xa7\x84&\x00\xe0HE\xab' )
	return wx.BitmapFromImage(wx.ImageFromStream( \
		cStringIO.StringIO(data)))

def numpyArrayToBitmap(array):
	"""Converts a 2D NumPy array to a wx.Bitmap. dtype must be 
	N.uint8! Otherwise it will be converted and you will have to 
	accept the consequences.
	
	@param array: The NumPy array that is to be converted
	@type array: 2D NumPy array  """
	
	size = array.shape	
	if not array.dtype==N.uint8:
		array = N.asarray(array, dtype=N.uint8)
	pixeldata = array[:,:,N.newaxis].repeat(3, 2)
	revpixels = pixeldata.tostring()
	return wx.BitmapFromBuffer(size[1],size[0],revpixels)

class TIFFStackWriter:
	
	def __init__(self, filename, shape, dx, dtype = N.uint16):
		"""Constructor.
		
		@param shape:
		@type shape: (nx, ny)

		@param dx: discretization
		@type dx: (dx, dy)
		
		@type dtype: N.uint16, N.uint32, N.int16, N.int32, N.float32
		"""
		
		
		self.shape = N.array(shape)
		self.dataAdress = 0
		# initPart is needed only once per file
		defs = Definitions.TIFF
		initPart = N.int8(defs.LittleEndian).tostring()
		initPart += N.int8(defs.LittleEndian).tostring()
		initPart += N.uint16(42).tostring()
		#address of first header
		initPart += N.int32(8).tostring()
		self.initPart = initPart

		# constantPart is the same for every frame
		hE = self.generateTIFFHeaderElement
		#number of elements in the header:
		constantPart =  N.uint16(9).tostring()	  
		constantPart += hE(defs.ImageWidth, shape[1])	   #E1
		constantPart += hE(defs.ImageLength, shape[0])	  #E2
		if hasattr(N, 'float96'):
			bitsPerSample = {N.uint16 :16,N.uint32 : 32, N.int16 : 16, N.int32 : 32,  N.float32 :32,\
						N.float64 : 64, N.float96 : 96}[dtype]
		else:
			bitsPerSample = {N.uint16 :16,N.uint32 : 32, N.int16 : 16, N.int32 : 32,  N.float32 :32,\
						N.float64 : 64}[dtype]
		constantPart += hE(defs.BitsPerSample, bitsPerSample)#E3
		# 0 for white image, 1 for black image :
		constantPart += hE(defs.PhotometricInterpretation, 1)   #E4
		constantPart += hE(defs.RowsPerStrip, shape[0])				#E5
		bytes = shape[0] * shape[1] * bitsPerSample / 8
		constantPart += hE(defs.StripByteCounts, bytes)		 #E6
		self.bytesPerFrame = bytes
		constantPart += hE(defs.SamplesPerPixel, 1)			 #E7
		
		#1 for unsigned Integer, 2 for signed Integer, 3 for floating Point Numbers	
		if hasattr(N, 'float96'):
			SampleFormat = {N.uint16 :1,N.uint32 : 1, N.int16 : 2, N.int32 : 2, N.float32 :3,\
					 N.float64 :3, N.float96 :3}[dtype]
		else:
			SampleFormat = {N.uint16 :1,N.uint32 : 1, N.int16 : 2, N.int32 : 2, N.float32 :3,\
					 N.float64 :3}[dtype]
		constantPart += hE(defs.SampleFormat, SampleFormat)#E8
		self.constantPart = constantPart
		
		self.outfile = MicroscopyPython.getApp().openCheckOverwrite( \
			filename + '.tif', 'wb')
		self.outfile.write(initPart)
		self.dataAdress += len(self.initPart)
		self.numberOfFrames = 0
		# The buffer is used to ensure that the nextHeaderAddress
		# of the last header can be set to zero.
		self.buffer = ['', '']
			
	def addFrame(self, data):
		assert (N.array(data.shape) == self.shape).all()
		
		self.outfile.write(self.buffer[0])
		self.outfile.write(self.buffer[1])
		# write the data from the last frame:
		# for element in self.buffer:
		#	self.outfile.write(element)
		
		
		#freeing the allocated memory:
		del self.buffer
		
		self.buffer = ['', '']
		
		# write the part of the header that is constant
		# for every frame:
		self.outfile.write(self.constantPart)
		
		# generate the part of the header that is
		# different for every frame:		
		hE = self.generateTIFFHeaderElement
		defs = Definitions.TIFF
		self.dataAdress += len(self.constantPart)
		# framePart has 12 bytes for dataAddress + 
		# 4 bytes for next header address:
		self.dataAdress += 12 + 4
		self.outfile.write(hE(defs.StripOffset, self.dataAdress))	  #E9
		
		
		nextHeaderAdress = self.dataAdress + self.bytesPerFrame
		self.dataAdress += self.bytesPerFrame
		
		self.buffer[0] = N.uint32(nextHeaderAdress).tostring()
		self.buffer[1] = data.tostring()
		
		self.numberOfFrames += 1
		
	def generateTIFFHeaderElement(self, code, data):
		code = N.short(code)
		maxShort = 2**15 - 1
		if data > maxShort:
			typeCode = N.short(4)
			data = N.int32(data).tostring()
		else:
			typeCode = N.short(3)
			data = N.short(data).tostring()
			data += N.short(0).tostring()
		length = N.int32(1)

		output = ''
		for d in (code, typeCode, length):
			output += d.tostring()
		return output + data

	def close(self):
		self.outfile.write(N.uint32(0).tostring())
		self.outfile.write(self.buffer[1])
		self.outfile.close()

class TiffFolder(object):
	"""Images in a folder can be accessed as numpy arrays e.g. by
		
		folder = TiffFolder('.\\movie01')
		
		P.imshow(folder[0])
		
		for image in folfer.iterTiffs():
			P.imshow(image)
	"""
	def __init__(self, path='.'):
		self.path = path
		if not os.path.exists(path):
			os.mkdir(path)
		self.filenames = glob.glob(path+'\\*.tif*')
	
	def __getitem__(self, index):
		return load(self.filenames[index].rsplit('.',1)[0], 'TIFF')
	
	@property
	def name(self):
		"""Returns the name of the folder."""
		return os.path.split(self.path)[-1]
	
	def updateFilenames(self):
		"""Updates property filenames by reading all files in the folder again."""
		self.filenames = glob.glob(self.path+'\\*.tif*')
	
	def iterTiffs(self):
		"""Returns an iterator object which returns Numpy arrays for all tifs 
		in TiffFolder."""
		for f in self.filenames:
			yield load(f.rsplit('.',1)[0], 'TIFF')
	
	def append(self, filename, array):
		"""Appends a image NumPy array as a Tiff file to Tifffolder."""
		with open(os.path.join(self.path, filename + '.tif'), 'wb') as file:
			if array.dtype == N.dtype('int16'):
				pilFormat = 'I;16'
			elif array.dtype == N.dtype('int8'):
				pilFormat = 'I;8'
			im = Image.fromstring(pilFormat, \
				(array.shape[1], array.shape[0]), array.tostring())
			im.save(file, format = 'TIFF')

def tiffFolderToHDF5ImageStack(folder, name=None):
	if name==None:
		name = folder
	folderGen = TiffFolder(folder)
	firstImage = load(folderGen.filenames[0].rsplit('.',1)[0], 'TIFF')
	shape = firstImage.shape
	h = DataStructures.HDF5ImageStack(name, shape)
	for im in folderGen.iterTiffs():
		h.append(im)
	h.close()
	
def waveToTIFFStack(wave, select, filename):
	select = DataStructures.waveGetIndicesFromSelection(wave, [select])[0]
	writer = TIFFStackWriter(filename, wave.shape[:2], wave.dx[:2], N.uint16)
	if wave.nDims == 2:
		writer.addFrame(wave.data[select].astype(N.uint16))
	else:
		for i in range(wave.shape[2]):
			data = wave.data[select, :, :, i]
			writer.addFrame(data.astype(N.uint16))
	writer.close()

def cameraStreamFileToTiffSequence(filename, numberOfFrames = N.inf, \
	suffix = '-tifs'):
	import threading
	class ConvertThread(threading.Thread):
		def __init__(self, filename, numberOfFrames):
			threading.Thread.__init__(self)
			self.filename = filename
			self.numberOfFrames = numberOfFrames
			self.suffix = suffix
		
		def __del__(self):
			log('Conversion of '+ self.filename + ' terminated.')
			
		def run(self):
			log('Begin conversion of '+ self.filename + ' ...')
			streamFile = open(self.filename + '.MicPyMovie', 'rb')
		
			startIndices = N.fromfile(streamFile, dtype = N.int16, count = 2)
			stopIndices = N.fromfile(streamFile, dtype = N.int16, count = 2)
			x0 = N.fromfile(streamFile, dtype = N.float64, count = 3)
			x0[2] = 0
			dx = N.fromfile(streamFile, dtype = N.float64, count = 3)
			dx[2] = 1
			numberOfRows = stopIndices[0] - startIndices[0]
			numberOfCols = stopIndices[1] - startIndices[1]
			numberOfPixels = int(numberOfRows) * int(numberOfCols)
			bytesPerFrame = (numberOfPixels * 2) + 8
			filesize = os.stat(self.filename + '.MicPyMovie')[6]
			allFrames = (filesize - 56) / bytesPerFrame
			n = min(allFrames, self.numberOfFrames)
			
			folder = self.filename + self.suffix
			os.mkdir(folder)
			
			for f in range(n):
				N.fromfile(streamFile, dtype = N.float64, count = 1)
				d = N.fromfile(streamFile, \
					dtype = N.uint16, count = numberOfPixels)
				store(d.reshape(numberOfRows, numberOfCols), \
					folder+'/'+self.filename+'_'+repr(f).rjust(5, '0'), \
					format = 'TIFF')
				
			streamFile.close()
	
	thread = ConvertThread(filename, numberOfFrames)
	thread.start()

def allCameraStreamFilesToTiffSequence(folder = '.', suffix = '-tifs'):
	"""Converts all files with suffix MicPyMovie in a folder to
	tif files."""
	files = [f for f in getAllFileNames('.MicPyMovie', folder) if not \
		os.path.exists(f+suffix)]
	for f in files:
		cameraStreamFileToTiffSequence(f, suffix=suffix)

def tiffDirToAvi(directory, aviFilename, quality = 90, frameRate = 10, \
	deleteDir = False):
	"""Converts a directory with tif files to an avi file."""
	os.chdir(directory)
	names = getAllFileNames('.tif')
	script = ''
	script += imageJLoadImageSequence(names[0] + '.tif', len(names))
	script += imageJSaveAsAvi('../' + aviFilename, quality, frameRate)
	script += imageJWriteReadyFile()
	
	imageJRunScript(script)
	
	imageJPoll()
	
	for name in names:
		os.remove(name + '.tif')
	os.remove('script.txt')
	os.remove('ready.tif')
	os.chdir('..')
	if deleteDir:
		os.rmdir(directory)

def cameraStreamFileToAvi(filename, quality = 90, \
	frameRate = 10, numberOfFrames = N.inf, deleteTempTiffs = True):
	folderSuffix = '-tifs'
	cameraStreamFileToTiffSequence(filename, numberOfFrames, folderSuffix)
	tiffDirToAvi(filename + folderSuffix, filename, quality, frameRate, \
	deleteDir = deleteTempTiffs)

def allCameraStreamFilesToAvi(folder = '.', quality = 90, \
	frameRate = 10, numberOfFrames = N.inf, deleteTempTiffs = True):
	files = getAllFileNames('.MicPyMovie', folder)
	for f in files:
		cameraStreamFileToAvi(f, quality, frameRate, numberOfFrames, \
			deleteTempTiffs)

def getFrameRateFromCameraStreamFile(filename):
	streamFile = open(filename + '.MicPyMovie', 'rb')
	startIndices = N.fromfile(streamFile, dtype = N.int16, count = 2)
	stopIndices = N.fromfile(streamFile, dtype = N.int16, count = 2)
	x0 = N.fromfile(streamFile, dtype = N.float64, count = 3)
	x0[2] = 0
	dx = N.fromfile(streamFile, dtype = N.float64, count = 3)
	dx[2] = 1
	numberOfRows = stopIndices[0] - startIndices[0]
	numberOfCols = stopIndices[1] - startIndices[1]
	numberOfPixels = int(numberOfRows) * int(numberOfCols)
	t = []
	for _ in range(10):
		t.append(N.fromfile(streamFile, dtype = N.float64, count = 1)[0])
		N.fromfile(streamFile, \
			dtype = N.uint16, count = numberOfPixels)
	delta_t = N.mean(N.diff(N.array(t)))
	streamFile.close()
	return 1/delta_t

def hdf5ImageStacktoTiffSequence(filename, numberOfFrames = -1, \
	suffix = '-tifs'):
	import tables
	import threading
	def _hdf5ImageStacktoTiffSequence():
		folder = filename + suffix
		log('Starting conversion of {0}.h5 to folder {1}...'.format(filename, \
			folder))
		file = tables.openFile(filename+'.h5', mode='r')
		os.mkdir(folder)
		n = 0
		for image in file.root.channel0.iterrows():
			name = filename + ' ' + str(n).zfill(5)
			store(image, os.path.join('.', folder, name), format = 'TIFF')
			n += 1
		file.close()
		log('Conversion finished.')
	th = threading.Thread(target = _hdf5ImageStacktoTiffSequence)
	th.start()

def getFrameRateFromHdf5ImageStack(filename):
	import tables
	with tables.openFile(filename+'.h5', mode='r') as file:
		return 1./file.root.channel0.attrs.element_size_um[0]

def getHdf5MicPyFlavour(filename):
	import tables
	with tables.openFile(filename+'.h5', mode='r') as file:
		try:
			flavour = file.getNodeAttr('/', 'MicPyFlavour')
		except tables.exceptions.FlavorWarning:
			flavour = None
		return flavour

class SharedValue:
	"""Value that can be shared between threads."""
	def __init__(self):
		import threading
		self.evt = threading.Event()
		self._val = None
	def __repr__(self):
		return 'Shared value:\n'+repr(self._val)
	def set(self,value):
		# called from producer thread
		self._val = value
		self.evt.set()
	def is_new_value_waiting(self):
		return self.evt.isSet()
	def get(self,*args,**kwargs):
		# called from consumer thread
		self.evt.wait(*args,**kwargs)
		val = self._val
		self.evt.clear()
		return val
	def get_nowait(self):
		# XXX TODO this is not atomic and is thus dangerous.
		# (The value could get read, then another thread could set it,
		# and only then might it get flagged as clear by this thread,
		# even though a new value is waiting.)
		val = self._val
		self.evt.clear()
		return val
	
def removeOutliers(image, size, threshold, mode = 'hot'):
	"""Replaces a pixel by the median of the pixels in the surrounding if it 
	deviates from the median by more than a certain value (the threshold). 
	
	@param image: the input image to remove the outliers from
	@type image: numpy array
	
	@param size: size in pixels of the area to calculate the median from. E.g. 
				 size = 3 means a 3x3 array for a 2d image.
	@type size: integer
	
	@param threshold: determinates by how much the pixel must deviate from the 
	 				  median to get replaced, in raw (uncalibrated) units
	 				  
	@param mode: whether 'hot' or 'dark' pixels should be removed
	@type mode: string"""
	import scipy.ndimage as nd
	intermImage = nd.filters.median_filter(image, size = size)
	if mode == 'hot':
		finalImage = N.where(image >= (intermImage + threshold), intermImage, \
							image)
	elif mode == 'dark':
		finalImage = N.where(image <= (intermImage - threshold), intermImage, \
							image)
	else:
		print 'unknown mode'
	return finalImage

def getContrast(image):
	"""Calculates the contrast of an image. More precise but slower than 
	'getContrastFast'
	
	@param image: input image
	@type image: 2d numpy array  """

	roll1 = N.roll(image, 1, axis=0)
	roll2 = N.roll(image, 1, axis=1)
	roll3 = N.roll(N.roll(image, 1, axis=0), 1, axis = 1)
	roll4 = N.roll(N.roll(image, 1, axis=0), -1, axis = 1)

	diff1 = (image - roll1)**2
	diff2 = (image - roll2)**2
	diff3 = (image - roll3)**2
	diff4 = (image - roll4)**2

	sharpness = diff1[1:-1,1:-1].sum() + diff2[1:-1,1:-1].sum() + \
				diff3[1:-1,1:-1].sum() + diff4[1:-1,1:-1].sum()
	
	return sharpness

def getContrastFast(image):
	"""Simple calculation of the contrast of an image
	
	@param image: input image
	@type image: 2d numpy array """
	# This currently needs 13 ms for a 1024 x 1344 pixel image (in my script).
	# In the camera manager it seems to take much more time.....
	#  
	# A more elaborate version would also calculate the derivatives along two 
	# diagonals and would not omit any data points. But it would be even slower.
	
	diff0 = N.diff(image, 1, 0)
	diff1 = N.diff(image, 1, 1)
	
	sharpness = (diff0[::5,::5]**2).sum() + (diff1[::5,::5]**2).sum()
	
	return sharpness
	
def applyParallel(f, l, threads = None, return_ = False, *args_f):
	"""Apply function f to each element of list l in parallel.
	
	Based on Code from http://www.scipy.org/Cookbook/Multithreading."""
	import threading
	from itertools import izip, count
	
	if threads == None:
		threads = 5
	if threads>1:
		iteratorlock = threading.Lock()
		exceptions = []
		if return_:
			n = 0
			d = {}
			i = izip(count(), l.__iter__())
		else:
			i = l.__iter__()


		def runall():
			while True:
				iteratorlock.acquire()
				try:
					try:
						if exceptions:
							return
						v = i.next()
					finally:
						iteratorlock.release()
				except StopIteration:
					return
				try:
					if return_:
						n, x = v
						d[n] = f(x, *args_f)
					else:
						f(v, *args_f)
				except:
					e = sys.exc_info()
					iteratorlock.acquire()
					try:
						exceptions.append(e)
					finally:
						iteratorlock.release()
		
		threadlist = [threading.Thread(target=runall) for _ in xrange(threads)]
		for t in threadlist:
			t.start()
		for t in threadlist:
			t.join()
		if exceptions:
			a, b, c = exceptions[0]
			raise a, b, c
		if return_:
			r = d.items()
			r.sort()
			return [v for (n,v) in r]
	else:
		if return_:
			return [f(v, *args_f) for v in l]
		else:
			for v in l:
				f(v, *args_f)
			return

def parseLogFile(file, parameter):
	"""If file is a log file containing a line like
		Fri, 19 Aug 2011 15:19:29 -> laserCurrent = 2.0
	a parameter 'laserCurrent' would return a list with all occurencies of it, 
	in this case
		['2.0']
	"""
	with open(file) as f:
		return re.findall(r'{0} = (.+)'.format(parameter), f.read())