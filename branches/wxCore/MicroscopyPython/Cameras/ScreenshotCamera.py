#***** ScreenshotCamera.py *****

# This file contains the definition of the ScreenshotCamera class that
# provides a camera-like way to take screenshots.

# python libraries:
import numpy as N

# MicPy imports:
from MicroscopyPython.Cameras import Camera

class ScreenshotCamera(Camera):
	"""Returns a defined area of the screen as camera image.
	
	This class implements the abstract Camera class. It uses
	ImageGrab.grab to make a screenshot of the current display. The
	region defines, which area of the screen is captured and afterwards
	available with getData()"""
	def __init__(self, expTime = 10e-3, region = (0, 100, 0, 100), \
		binning = (1, 1), flipped = (False, False), \
		sequentialMode = True):
		"""Constructor.
		
		See L{Camera.__init__}
		
		expTime, binning, and sequentialMode are not used."""
		
		Camera.__init__(self)
		
		import ImageGrab
		self.imageGrab = ImageGrab
		
		self.expTime = expTime
		self.binning = binning
		self.flipped = flipped
		self.sequentialMode = sequentialMode
		self.region = region
		
		self.maxValue = 3 * 255
		
		i = self.imageGrab.grab()
		self.chipSize = N.array([i.size[1], i.size[0]])
		
	def open(self):
		pass
	
	def close(self):
		pass

	def acquireFrame(self):
		"""Acquires data from the screen.
		
		This method acquires the rgb data from the current display.
		For each pixel, the sum of the r, g, and b value is
		generated."""
		
		r = self.region
		i = self.imageGrab.grab([r[2], r[0], r[3] + 1, r[1] + 1])
		data = N.fromstring(i.tostring(), N.ubyte)
		data = data.reshape(i.size[1], i.size[0], 3)
		data = data.sum(2)
		self.frame = data.astype(N.int16)
		
	def checkAcquisitionReady(self):
		return True
	
	def getData(self):
		self.setAcquisitionTime()
		return self.frame.copy()

	def setParams(self, expTime, region, binning, sequentialMode):
		"""Set the parameters of the camera.
		
		See L{Camera.setParams}
		
		expTime, binning, and sequentialMode are not used."""
		self.region = region
