#***** DummyCamera.py *****

# This file contains the definition of the DummyCamera that can be
# used to generate frames for test purposes.

from MicroscopyPython.Cameras import Camera
from MicroscopyPython.DataStructures import openHDF5ImageStack
from MicroscopyPython.Utilities import TiffFolder
from time import sleep
import itertools
import numpy as N



class DummyCamera(Camera):
	def __init__(self, expTime = 100e-3, region = (0, 1, 0, 1), \
		binning = (1, 1), flipped = (False, False), \
		sequentialMode = True):
		
		Camera.__init__(self)
		
		self.expTime = expTime
		self.region = N.asarray(region)
		self.cameraRegion = self.getAllowedCameraRegion(region)
		self.binning = N.asarray(binning)
		self.flipped = flipped
		self.sequentialMode = sequentialMode
		
		self.chipSize = N.array((200, 300), dtype = int)
		self.frame = N.zeros(self.chipSize, dtype = N.int16)
		
		self.opened = False
		
		self.displayDot()
		
		region = [0, self.frame.shape[0] - 1, 0, self.frame.shape[1] - 1]
		self.setParams(self.expTime, region, self.binning, \
			 self.sequentialMode)
	
	def displayDot(self):
		self.imageIterator = None
		self.frame = N.zeros(self.chipSize, dtype = N.int16)
	
	def displaySource(self, source):
		try:
			imageFolder = TiffFolder(source)
			firstFrame = imageFolder[0]
			self.chipSize = N.array(firstFrame.shape)
			self.imageIterator = itertools.cycle(imageFolder.iterTiffs())
		except:
			imageStack = openHDF5ImageStack(source)
			firstFrame = imageStack[0]
			self.chipSize = N.array(firstFrame.shape)
			self.imageIterator = itertools.cycle(imageStack.__iter__())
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
			frame = self.imageIterator.next()
			displayFrame = frame[self.region[0]:self.region[1]:self.binning[0], \
				self.region[2]:self.region[3]:self.binning[1]]
			self.frame = displayFrame.astype(N.int16)
			
	def checkAcquisitionReady(self):
		sleep(self.expTime)
		return True
	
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