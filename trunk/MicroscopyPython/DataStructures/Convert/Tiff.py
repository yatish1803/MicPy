from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.DataStructures.TiffStack import TIFFStackWriter
from MicroscopyPython.Utilities import getAllFileNames, load, store
import numpy as N
import os


def waveToTIFs(wave, dirName):
	"""Writes tif images from 3D wave.
	
	This function will generate tif files for every data set and every
	z coordinate (dimension# 2) in the given wave. The function
	generates a new directory dirName, where it puts the files.
	
	@param wave:	The data to be written.
	@type wave:	A 2D or 3D L{Wave.Wave} object
	
	@param dirName: name of directory to be generated
	@type dirName: String"""
	
	os.mkdir(dirName)
	os.chdir(dirName)
	
	for label in wave.dataLabels:
		data, label = Wave.waveGetData(wave, label)
		if len(data.shape) == 2:
			data = data[:, :, N.newaxis]
		for zIndex in range(data.shape[2]):
			store(data[:, :, zIndex], label + '_' + \
				repr(zIndex).rjust(5, '0'), \
				format = 'TIFF')
	
	os.chdir('..')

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
	
	return Wave.Wave(data, ['pixelValues'], x0, dx, ['x', 'y', 'index'])

def waveToTIFFStack(wave, select, filename):
	select = Wave.waveGetIndicesFromSelection(wave, [select])[0]
	writer = TIFFStackWriter(filename, wave.shape[:2], wave.dx[:2], N.uint16)
	if wave.nDims == 2:
		writer.addFrame(wave.data[select].astype(N.uint16))
	else:
		for i in range(wave.shape[2]):
			data = wave.data[select, :, :, i]
			writer.addFrame(data.astype(N.uint16))
	writer.close()
	
def frameToTIFF(frame, filename):
	writer = TIFFStackWriter(filename, frame.shape[:2], 0, N.uint16)
	writer.addFrame(frame.astype(N.uint16))
	writer.close()

def frameToTIFFStack(frame, num_frames, filename):
	writer = TIFFStackWriter(filename, frame.shape[:2], 0, N.uint16)
	for i in range(num_frames):
#		data = wave.data[select, :, :, i]
		writer.addFrame(data.astype(N.uint16))
	writer.close()