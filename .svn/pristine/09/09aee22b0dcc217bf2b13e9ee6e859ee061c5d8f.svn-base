#===============================================================================
# ***** DummyCamera.py *****
# 
# This file contains the definition of the DummyCamera that can be
# used to generate frames for test purposes.
#===============================================================================

from MicroscopyPython import Core
from MicroscopyPython.Cameras import Camera
from MicroscopyPython.DataStructures.HDF5ImageStack import openHDF5ImageStack
from MicroscopyPython.DataStructures.TiffFolder import TiffFolder
from time import sleep
import itertools
import numpy as N



class DummyCamera(Camera):
	
	def __init__(self, chipSize=(200,300), magnification=(0.1e-6,0.1e-6)):
		Camera.__init__(self)
		self.magnification = N.array(magnification)
		self.chipSize = N.array(chipSize, dtype = int)
		self.frame = N.zeros(self.chipSize, dtype = N.int16)
		
		self.opened = False
		
		self.displayDot()
	
	def displayDot(self):
		self.imageIterator = None
		self.frame = N.zeros(self.chipSize, dtype = N.int16)
		region = [0, self.frame.shape[0] - 1, 0, self.frame.shape[1] - 1]
		self.setParams(self.expTime, region, self.binning, \
			 self.sequentialMode)
	
	def displaySource(self, source, cycle=False):
		"""Displays images from an image source. Sources can be HDF5ImageStack 
		or TiffFolder objects. If cycle is True, images are repeated. 
		
		Warning: Images are kept in memory, if cycle is True.
		"""
		try:
			imageStack = openHDF5ImageStack(source)
			self.source = imageStack
			firstFrame = imageStack[0]
			self.chipSize = N.array(firstFrame.shape)
			self.imageIterator = imageStack.iterImages()
			try:
				self.frameRate = imageStack.getMetaData('frameRate')
			except:
				pass
			Core.info('Displaying HDF5ImageStack "{0}"...'.format(source))
		except:
			imageFolder = TiffFolder(source)
			self.source = imageFolder
			firstFrame = imageFolder[0]
			self.chipSize = N.array(firstFrame.shape)
			self.imageIterator = imageFolder.iterTiffs()
			Core.info('Displaying TiffFolder "{0}"...'.format(source))
		if cycle:
			self.imageIterator = itertools.cycle(self.imageIterator)
		region = [0, firstFrame.shape[0] - 1, 0, firstFrame.shape[1] - 1]
		self.setParams(self.expTime, region, self.binning, \
			 self.sequentialMode)
			
	def open(self):
		self.opened = True
	
	def close(self):
		self.opened = False
	
	def acquireFrame(self):
		Camera.acquireFrame(self)
		if self.imageIterator == None:
			maxValue = 2 ** 12 - 1
			self.frame[0, 0] = (self.frame[0, 0] + 1) % maxValue
			row = self.frame[0, 0]
			size = len(self.frame)
			self.frame[row % size, 10] = maxValue
			self.frame[(row - 1) % size, 10] = 0
		else:
			try:
				frame = self.imageIterator.next()
				displayFrame = frame[self.region[0]:self.region[1]:self.binning[0], \
					self.region[2]:self.region[3]:self.binning[1]]
				self.frame = displayFrame.astype(N.int16)
			except StopIteration:
				self.source.close()
			
	def checkAcquisitionReady(self):
		sleep(self.expTime)
		return True
	
	def getFrameRate(self):
		if hasattr(self, 'frameRate'):
			return self.frameRate
		else:
			Camera.getFrameRate(self)
	
	def getData(self):
		self.setAcquisitionTime()
		return self.frame
	
	def getAllowedCameraRegion(self, region):
		return region
	
	def setParams(self, expTime, region, binning, sequentialMode):
		self.expTime = expTime
		self.region = N.asarray(region)
		self.cameraRegion = self.getAllowedCameraRegion(region)
		self.binning = N.asarray(binning)
		self.sequentialMode = sequentialMode
		
	def turnSensorCoolerOn(self):
		pass #Do nothing
	
	def setOutputTrigger(self, source, polarity='POSITIVE', delay=0.0, period=0.0001, kind='PROGRAMABLE', preHsyncCount=0, portNum=1):
		pass #Do nothing
	
	def getBitDepth(self):
		self.bitDepth = 16 
		return self.bitDepth 