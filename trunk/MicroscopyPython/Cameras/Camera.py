#***** Camera.py *****

# This file contains the definition of the Camera super class. The
# classes for different cameras subclass Camera. 

# Camera frames are always accessed as matrices; that is row, column.
# Origin is in the top left corner.

from MicroscopyPython.Core import warning, info
from time import sleep, clock
import MicroscopyPython as M
import ctypes as C
import numpy as N
import threading

class Camera:
	"""Superclass for cameras.
	
	"""
	def __init__(self):
		# meter per pixel for rows and columns:
		self.magnification = N.array((0.1e-6, 0.1e-6))
		self.region = (0, 1, 0, 1)
		self.binning = (1, 1)
		self.cameraRegion = self.region
		self.expTime = 10e-3
		self.chipSize = N.zeros(2, dtype = int)
		self.flipped = (False, False)
		self.sequentialMode = True
		# self.shift can be used, if a setup uses more than one camera but 
		# the same global coordinate system. It is used in methods for 
		# conversion of coordinates.
		# Shift of camera chip in pixels.
		self.shift = N.zeros(2)
		
		self.acquisitionClock = []
		self.acquisitionStartClock = clock()
		self.acquisitionStartEvent = threading.Event()
		self.acquisitionReadyEvent = threading.Event()
		self.acquisitionFailed = False
		self.opened = False
		
		self.settings = None
		self.maxValue = 4096
		
		self.readoutTime = 0.1
		self.readoutTimePerPixel = 1e-6
	
	def __del__(self):
		self.close()
	
	def _opendll(self, dllpath):
		try:
			self.dll = C.windll.LoadLibrary(dllpath)
		except OSError:
			self.dll = None
			warning('Camera: dll could not be opened')
	
	def close(self):
		raise NotImplementedError
		
	def acquireFrame(self):
		self.acquisitionStartEvent.set()
		self.acquisitionStartClock = clock()
		self.acquisitionStartEvent.clear()
	
	def waitForAcquisition(self):
		"""Wait for frame acquisition with timeout.
		
		This method will call 
		self.checkAcquisitionReady() repeatedly in an extra thread until
		it returns True. A reasonable sleep time is set. This
		sleep time is 1.5 times the expected time. The expected
		time is the sum of the exposition time and the
		readout time. The readout time is estimated to 2e-6
		times the number of pixels.
		
		If a camera can execute a callback function after acquisition, it can
		call 
			self.acquisitionReadyEvent.set()
		and waitForAcquisition(self) can be overwritten with
			self.acquisitionReadyEvent.wait()
			self.acquisitionReadyEvent.clear()
		for a more efficient acquisition checking. Refer to AxioCam class as 
		an example."""
		self.waitForAcquisitionThread = WaitForAcquisitionThread(self)
		self.waitForAcquisitionThread.start()
		self.acquisitionReadyEvent.wait()
		self.acquisitionReadyEvent.clear()
	
	def checkAcquisitionReady(self):
		raise NotImplementedError
	
	def getChipSize(self):
		return self.chipSize
	
	def getCenterQuadrantSize(self):
		return self.getChipSize() / 3
	
	def getData(self):
		""" calls _getData from camera subClass. Flips the frame if \
		self.flipped > (0,0) (if one entry is true).
		_getData has to be present in the camera subclass! For the flipping
		to work there must not be a getData in the subclass!"""
		
		self.setAcquisitionTime()
		
		if self.flipped[0]:
			if self.flipped[1]:
				return self._getData()[::-1,::-1].copy()
			else:
				return self._getData()[::-1,::].copy()
		elif self.flipped[1]:
			return self._getData()[::,::-1].copy()
		else:
			return self._getData().copy()

	def getDataOhneTime(self, timeout):
		""" calls _getData from camera subClass. Flips the frame if \
		self.flipped > (0,0) (if one entry is true).
		_getData has to be present in the camera subclass! For the flipping
		to work there must not be a getData in the subclass!"""
		
		info('in getDataOhneTime')
		if self.flipped[0]:
			if self.flipped[1]:
				return self._getData(timeout)[::-1,::-1].copy()
			else:
				return self._getData(timeout)[::-1,::].copy()
		elif self.flipped[1]:
			return self._getData(timeout)[::,::-1].copy()
		else:
			return self._getData(timeout).copy()
				
	def getMagnification(self):
		"""Returns self.magnification by default. If a camera has a 
		dictionary self.objectives, the magnification of the objective 
		is returned whose key is stored in self.activeObjective.
		
		@return: Magnification of shape N.array((m_x, m_y))
		@rtype: numpy array"""
		if hasattr(self, 'objectives'):
			return self.objectives[self.activeObjectiveKey]
		else:
			return self.magnification
	
	def getPixelSize(self):
		"""Returns the actual size of a pixel in frame by multiplying 
		magnification with binning."""
		return self.magnification * self.binning
	
	def changeObjective(self, objectiveKey):
		"""If a camera works together with different objectives, what 
		must be set in settings, this method can change the objective
		and hence the magnification."""
		if hasattr(self, 'objectives'):
			if self.objectives.has_key(objectiveKey):
				self.activeObjectiveKey = objectiveKey
				self.magnification = self.objectives[objectiveKey]

	def frameIndicesToCoordinates(self, indices):
		"""Convert indices on the camera frame to global coordinates. 
		The indices have to be a list [x,y] or a numpy array of shape
		[[x1,x1,...],[y1,y2,...]]. The list is mainly meant to be used 
		for the position argument of a wxWindow event. 
		
		@param indices: camera frame indices to be converted
		@type indices: either a built-in list of to values or a 2D 
		numpy array
		
		Warning: self.flipped is not considered."""
		size = N.array(self.getFrameSize(), dtype = float)
		numpyIndices = N.array(indices, dtype = float)
		
		if numpyIndices.ndim == 1:
			# built-in list
			return (size / 2 + self.shift - numpyIndices) * self.binning * \
				self.magnification
			
		elif numpyIndices.ndim == 2:
			# numpy array
			return (size.reshape((2,1)) / 2 + self.shift.reshape((2,1)) \
				- numpyIndices) * \
				self.magnification.reshape((2,1)) * \
				self.binning.reshape((2,1))
				
	def frameIndicesToChipIndices(self, indices):
		"""Converts the indices of a region from the coordinate system 
		of the current frame to the coordinate system of the whole 
		chip. 
		
		@param indices: indices in the current camera frame that are to
		               be converted
		               [row, column] or
		               [[row0, row1, ...], [column0, column1, ...]]
		@type coords: 2D Numpy array or built in list.
		
		@return: The corresponding indices of the chip.
			[[row0, row1, ...], [column0, column1, ...]]
		@rtype: 2D Numpy array."""
		
		indices = N.array(indices).reshape(2, -1)
		frameCorner = self.cameraRegion[[0, 2]].reshape(2,1)
		binning = N.array(self.binning).reshape(2,1)
		return (indices * binning) + frameCorner
		
	def coordinatesToFrameIndices(self, coords):
		"""Convert global coordinates to frame indices.
		
		@param coords: global coordinates to be converted
		@type coords: either a built-in list of two 
		float values or 2D numpy array.
		
		Warning: self.flipped is not considered"""
		size = N.array(self.getFrameSize(), dtype = float)
		binning = N.array(self.binning)
		numpyCoords = N.array(coords, dtype = float)
		
		if numpyCoords.ndim == 1:
			# built-in list [x,y]
			return (size / 2 + self.shift - \
				numpyCoords / self.magnification / \
				binning ).round().astype(N.int)
		
		if numpyCoords.ndim == 2:
			# numpy array [[x1,x2,...],[y1,y2,...]]
			return (size.reshape((2,1)) / 2 + self.shift.reshape((2,1)) - \
				numpyCoords[0:2] / \
				self.magnification.reshape([2,1]) / \
				binning.reshape((2,1))).round().astype(N.int)
	
	def vtkIndicesToFrameIndices(self, vtkIndices):
		"""
		WARNING: Deprecated
		 - Does not support dynamic rescaling of camera window -
		Use corresponding function in CoordinateTransforms.py
		
		Kept for backward compatibility.
		"""
		sizeVertical = self.getFrameSize()[0]
		numpyIndices = N.array(vtkIndices)
		if len(numpyIndices.shape) == 1:
			return N.array([ \
				sizeVertical - numpyIndices[1], numpyIndices[0]])
		elif len(numpyIndices.shape) == 2:
			temp = N.roll(numpyIndices, 1, 0)
			temp[0,:] = sizeVertical - temp[0,:]
			return temp
	
	def frameIndicesToVtkIndices(self, frameIndices):
		"""
		WARNING: Deprecated
		 - Does not support dynamic rescaling of camera window -
		Use corresponding function in CoordinateTransforms.py
		
		Kept for backward compatibility.
		"""
		sizeVertical = self.getFrameSize()[0]
		numpyIndices = N.array(frameIndices)[:2]
		if len(numpyIndices.shape) == 1:
			return N.array([ \
				numpyIndices[1], sizeVertical - numpyIndices[0]])
		elif len(numpyIndices.shape) == 2:
			temp = N.roll(numpyIndices, 1, 0)
			temp[1,:] = sizeVertical - temp[1,:]
			return temp
	
	def wxIndicesToFrameIndices(self, wxIndices):
		"""
		WARNING: Deprecated
		 - Does not support dynamic rescaling of camera window -
		Use corresponding function in CoordinateTransforms.py
		
		Kept for backward compatibility.
		"""
		numpyArray = N.array(wxIndices)
		if len(numpyArray.shape) == 1:
			return N.roll(numpyArray, 1)
		elif len(numpyArray.shape) == 2:
			return N.roll(numpyArray, 1, 0)
	
	def frameIndicesToWxIndices(self, frameIndices):
		"""
		WARNING: Deprecated
		 - Does not support dynamic rescaling of camera window -
		Use corresponding function in CoordinateTransforms.py
		
		Kept for backward compatibility.
		"""
		numpyArray = N.array(frameIndices)
		if len(numpyArray.shape) == 1:
			return N.roll(numpyArray, 1)
		elif len(numpyArray.shape) == 2:
			return N.roll(numpyArray, 1, 0)
		
	def vtkIndicesToCoordinates(self, indices):
		"""
		WARNING: Deprecated
		 - Does not support dynamic rescaling of camera window -
		Use corresponding function in CoordinateTransforms.py
		
		Kept for backward compatibility.
		----------------------------------------------------------------
		Convert indices from vtk to global coordinates. The 
		indices have to be a list [x,y] or a numpy array of shape
		[[x1,x1,...],[y1,y2,...]]. The list is mainly meant to be used 
		for the position argument of a wxWindow event. 
		
		@param indices: wxWindow indices to be converted
		@type indices: either a built-in list of two values or a 2D 
		numpy array
		
		Warning: self.flipped is not considered."""
		return self.frameIndicesToCoordinates( \
			self.vtkIndicesToFrameIndices(indices))
	
	def coordinatesToVtkIndices(self, coords):
		"""
		WARNING: Deprecated
		 - Does not support dynamic rescaling of camera window -
		Use corresponding function in CoordinateTransforms.py
		
		Kept for backward compatibility.
		----------------------------------------------------------------
		Convert global coordinates to vtk indices.
		
		@param coords: global coordinates to be converted
		@type coords: either a built-in list of two 
		float values or 2D numpy array.
		
		Warning: self.flipped is not considered"""
		return  self.frameIndicesToVtkIndices( \
			self.coordinatesToFrameIndices(coords))
	
	def wxIndicesToCoordinates(self, indices):
		"""
		WARNING: Deprecated
		 - Does not support dynamic rescaling of camera window -
		Use corresponding function in CoordinateTransforms.py
		
		Kept for backward compatibility.
		----------------------------------------------------------------
		Convert indices from wxWindow to global coordinates. The 
		indices have to be a list [x,y] or a numpy array of shape
		[[x1,x1,...],[y1,y2,...]]. The list is mainly meant to be used 
		for the position argument of a wxWindow event. 
		
		@param indices: wxWindow indices to be converted
		@type indices: either a built-in list of to values or a 2D 
		numpy array
		
		Warning: self.flipped is not considered."""
		return self.frameIndicesToCoordinates( \
			self.wxIndicesToFrameIndices(indices))
	
	def coordinatesToWxIndices(self, coords):
		"""
		WARNING: Deprecated
		 - Does not support dynamic rescaling of camera window -
		Use corresponding function in CoordinateTransforms.py
		
		Kept for backward compatibility.
		----------------------------------------------------------------
		Convert global coordinates to wxWindow indices.
		
		@param coordinates: global coordinates to be converted
		@type coordinates: either a built-in list of two 
		float values or 2D numpy array.
		
		Warning: self.flipped is not considered"""
		return  self.frameIndicesToWxIndices( \
			self.coordinatesToFrameIndices(coords))

	def getFrameSize(self):
		reg = self.getAllowedCameraRegion(self.region)
		return N.array([(reg[1] - reg[0] + 1) / self.binning[0], \
			(reg[3] - reg[2] + 1) / self.binning[1]])
		
	def getReadoutTime(self):
		""" Calculates the current readout time of the camera
		and saves it to self.readOutTime (in seconds!)."""
		numberOfPixels = self.getFrameSize().prod()
		timePerPixel = 1e-6
		self.readoutTime = numberOfPixels * timePerPixel
		
	def setAcquisitionTime(self):
		if len(self.acquisitionClock) > 20: self.acquisitionClock.pop(0)
		self.acquisitionClock.append(clock())
		self.acquisitionTime = M.getApp().getTime()
	
	def getLastAcquisitionTime(self):
		return self.acquisitionTime
	
	def getLastAcquisitionClock(self):
		return self.acquisitionClock[-1]
	
	def getLastAcquisitionStartClock(self):
		return self.acquisitionStartClock
	
	def getFrameRate(self):
		"""Returns the camera frame rate averaged over the last 10 frames."""
		return 1./N.mean(N.diff(N.array(self.acquisitionClock)))
	
	def getLastFrameRate(self):
		return 1./(self.acquisitionClock[1] - self.acquisitionClock[0])
	
	def getAllowedCameraRegion(self, region):
		"""This method is essential if a camera needs a region of a
		certain shape. It can be overwritten for different camera 
		classes."""
		return N.asarray(region, dtype = int)
	
	def abortCurrentAcquisition(self):
		"""Aborts the current image acquisition. Should be called 
		when checkAcquisitionReady takes too long due to some error.
		"""
		pass
	
	def getAllParams(self):
		"""Returns a dictionary of all the parameters of the camera. 
		This can be added to the meta data of a HDF5 image stack (movie). """
		params = {
			'AOI' : self.cameraRegion,
			'binning' : self.binning,
			'expTime' : self.expTime,
			'frameRate' : self.getFrameRate(),
			'magnification' : self.getMagnification(),
			'pixelSize' : self.getPixelSize()}
		return params

class WaitForAcquisitionThread(threading.Thread):
	def __init__(self, camera, timeout = 10):
		threading.Thread.__init__(self)
		self.camera = camera
		self.timeout = timeout
	
	def run(self):
		numberOfPixels = self.camera.getFrameSize().prod()			
		#timePerPixel = 1e-6
		readoutTime = numberOfPixels * self.camera.readoutTimePerPixel
		expectedTime = self.camera.expTime + readoutTime
		#limit lowest timeout to 50 ms:
		sleepTime = max(expectedTime, 0.5)/100 
		
		acquisitionFailed = True
		start = clock()
		while clock() < start + self.timeout:
			if self.camera.checkAcquisitionReady():
				self.camera.acquisitionReadyEvent.set()
				acquisitionFailed = False
				break
			sleep(sleepTime)
		if acquisitionFailed:
			self.camera.abortCurrentAcquisition()
			info('Camera: Acquisition is aborted...')
		self.camera.acquisitionFailed = acquisitionFailed
		