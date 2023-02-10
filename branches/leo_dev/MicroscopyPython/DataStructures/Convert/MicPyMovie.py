from MicroscopyPython.Core import info
from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.Utilities import store, getAllFileNames
import numpy as N
import os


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
			Wave.waveGetCornerCoordinates(regionWave)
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

	pixelWave = Wave.Wave(pixelData, ['pixelValues'], x0, dx, \
		['x', 'y', 'index'], copy = False)
	timeWave = Wave.Wave(timeData, ['acquisitionTime'], [0], [1], \
		['index'], copy = False)
	
	streamFile.close()
	
	return (pixelWave, timeWave)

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
			info('Conversion of '+ self.filename + ' terminated.')
			
		def run(self):
			info('Begin conversion of '+ self.filename + ' ...')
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
			if self.numberOfFrames < 0:
				n = allFrames
			else:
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
