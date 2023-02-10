#***** PVCamera.py *****

# This file contains the definition of the class PVCamera that can be
# used to control cameras with a PVCam driver.

# python libraries:
import numpy as N
import ctypes as C
from time import sleep

# MicPy imports:
from MicroscopyPython import Definitions, Settings
from MicroscopyPython.Core import info, warning
from MicroscopyPython.Cameras import Camera

class PVCamera(Camera):
	"""Class that represents a camera accessed with pvcam32.dll.
	
	Objects of this class can be used to comunicate with a camera
	that uses the pvcam32.dll driver. The methods open() and
	close() have to be called before and after use. The pixel
	data will be located in the member frame. After opening the
	camera for the first time, the chip size can be found in the
	member chipSize."""
	def __init__(self, expTime = 10e-3, region = (0, 1, 0, 1), \
		binning = (1, 1), flipped = (False, False), maxValue = 4095, \
		sequentialMode = True):
		"""Constructor.
		
		@param expTime: exposition time in seconds
		@type expTime: Float
		@param region: region of interest in pixels (x1,y1,x2,y2)
		@type region: 4-tuple of Int
		@param binning: hardware binning in pixels
		@type binning: 2-tuple of Int
		@param flipped: flip the frame with respect to one axis
		@type flipped: 2-tuple of Boolean
		@param sequencial: Defines the mode the camera operates in. 
		If sequentialMode is True, the camera acquires a single sequence 
		of frames on demand. If sequentialMode is False, the camera runs 
		in continious mode and acquires images automatically.
		@type sequentialMode: Boolean
		
		The members chipsize and frame are initialized to
		zero."""
		Camera.__init__(self)
		
		self.expTime = expTime
		self.region = N.asarray(region)
		self.cameraRegion = self.getAllowedCameraRegion(region)
		self.binning = N.asarray(binning)
		self.flipped = flipped
		self.sequentialMode = sequentialMode
		
		self.maxValue = maxValue
		
		self.dll = False
		self.handle = C.c_int16(0)
		self.camName = C.create_string_buffer( \
			Definitions.Cameras.PVCamera.CAM_NAME_LEN)
		
		# Set streamSize to expected value. The real value
		# might be different because pvcam sometimes returns
		# one pixel more than needed. This is accounted for
		# in self.setParams by retrieving streamSize
		# explicitely from pvcam.
		# two bytes per pixel
		self.streamSize = C.c_uint32(2 * \
			(region[1] - region[0] + 1) * \
			(region[3] - region[2] + 1) / \
			(binning[0] * binning[0]))
		
		self._setBuffer()
		

	def open(self):
		"""Open the driver dll and initialize the camera.
		
		This method has to be called before the camera can be
		used to acquire frames."""
		if self.opened:
			warning('PVCamera: Warning, ' + \
				'trying to open an open camera')
			return
		
		constants = Definitions.Cameras.PVCamera
		
		self.dll = C.windll.LoadLibrary( \
			'C:/windows/system32/pvcam32.dll')
		
		# In case we are recovering from a crash, let's close
		# all cameras.
		try:
			self._errCheck(self.dll.pl_pvcam_uninit())
			warning('PVCamera: Warning, ' + \
				'pvcam was already initialized.')
		except EnvironmentError:
			# if uninitializing was not possible,
			# everything is allright
			pass
		
		# initialize pvcam:
		self._errCheck(self.dll.pl_pvcam_init())
		
		# initialize data acquisition functions:
		self._errCheck(self.dll.pl_exp_init_seq())
		
		# get the name of the first (index = 0) camera
		# connected to the system:
		self._errCheck(self.dll.pl_cam_get_name( \
			C.c_int16(0), self.camName))
		
		# open this camera:
		try:
			self._errCheck(self.dll.pl_cam_open( \
				self.camName, C.byref(self.handle), \
				constants.OPEN_EXCLUSIVE))
		except EnvironmentError:
			warning('PVCamera: Warning, ' + \
			'pl_cam_open failed, trying a second ' + \
			'time...')
			self._errCheck(self.dll.pl_cam_open( \
				self.camName, C.byref(self.handle), \
				constants.OPEN_EXCLUSIVE))
		
		# get the chipsize in pixels:
		length = C.c_uint16(0)
		self._errCheck(self.dll.pl_get_param( \
			self.handle, constants.PARAM_PAR_SIZE, \
			constants.ATTR_CURRENT, C.byref(length)))
		self.chipSize[0] = length.value
		self._errCheck(self.dll.pl_get_param( \
			self.handle, constants.PARAM_SER_SIZE, \
			constants.ATTR_CURRENT, C.byref(length)))
		self.chipSize[1] = length.value
		
		# self.opened is set here to true (and not at the end
		# of this method), because if the self.setParams call
		# fails, the camere is opened, anyway. This way it is
		# possible to close() the camera, even if
		# self.setParams fails.
		self.opened = True
		
		self.setParams(self.expTime, self.region, self.binning, \
			self.sequentialMode)

	def close(self):
		"""Close and uninitialize the camera.
		
		This method has to be called before the application
		exits."""
		
		if not self.opened:
			warning('PVCamera: Warning, ' + \
				'trying to close non-open camera')
			return
		
		self._errCheck(self.dll.pl_exp_stop_cont( \
			self.handle, Definitions.Cameras.PVCamera.CCS_HALT))
		self._errCheck(self.dll.pl_cam_close(self.handle))
		self._errCheck(self.dll.pl_exp_uninit_seq())
		self._errCheck(self.dll.pl_pvcam_uninit())
		
		self.dll = 0
		self.opened = False
	
	def getAllowedCameraRegion(self, region):
		"""PVCAMeras need an even number of pixels. If necessary an
		additional line is added. See L{Camera.getAllowedCameraRegion}"""
		cameraRegion = N.asarray(region, dtype = int).copy()
		if (region[1]-region[0]+1)*(region[3]-region[2]+1) % 2 == 1:
			cameraRegion[1] = region[1]+1
		return cameraRegion

	def setParams(self, expTime, region, binning, sequentialMode):
		"""Set acquisition parameters.
		
		In continious mode, acquisition of images is started 
		automatically. Method acquireFrame() must not be called.
		@param expTime: exposition time in seconds
		@type expTime: Float
		@param region: region of interest in pixels
		@type region: 4-tuple Int list or numpy array
		@param binning: hardware binning in pixels
		@type binning: 2-tuple Int list or numpy array
		@param sequentialMode: camera mode
		@type sequentialMode: Boolean"""
		
		if not self.opened:
			warning('PVCamera: Warning, ' + \
				'trying to set parameters of a ' + \
				'non-open camera')
			return
		
		if expTime < 0:
			expTime = 10e-3
			warning('PVCamera: Warning, ' + \
				'expTime set to default value')
		
		self.expTime = expTime
		self.region = N.asarray(region, dtype = int)
		self.cameraRegion = self.getAllowedCameraRegion(region)
		self.binning = N.asarray(binning)
		self.sequentialMode = sequentialMode
		
		# the following rgn array will be passed as a
		# parameter to the pvcam32.dll:
		rgn = N.array((self.cameraRegion[2], self.cameraRegion[3], \
			binning[0], self.cameraRegion[0], self.cameraRegion[1], \
			binning[1]), dtype = N.uint16)
		
		temp = self.buffer
		
		# stops a continuous acquisition if running
		self._errCheck(self.dll.pl_exp_stop_cont( \
			self.handle, Definitions.Cameras.PVCamera.CCS_HALT))
		# setup camera for different modes; self.streamsize is returned
		# by camera; buffer is set accordingly
		if self.sequentialMode:
			self._errCheck(self.dll.pl_exp_setup_seq( \
				self.handle, C.c_uint16(1), C.c_uint16(1), \
				rgn.__array_interface__['data'][0], \
				Definitions.Cameras.PVCamera.TIMED_MODE, \
				C.c_uint32(int(1000 * expTime)), \
				C.byref(self.streamSize)))
			self._setBuffer()
		else:
			self._errCheck(self.dll.pl_exp_setup_cont( \
				self.handle, C.c_uint16(1), \
				rgn.__array_interface__['data'][0], \
				Definitions.Cameras.PVCamera.TIMED_MODE, \
				C.c_uint32(int(1000 * expTime)), \
				C.byref(self.streamSize), \
				Definitions.Cameras.PVCamera.CIRC_OVERWRITE))
			self._setBuffer()
			# continuous acquisition is started automatically
			self._errCheck(self.dll.pl_exp_start_cont( \
				self.handle, \
				self.buffer.__array_interface__['data'][0], \
				C.c_uint32(self.buffer.shape[0]*2)))
		
	def setBitDepth(self, depth):
		"""Changes pixel depth. 
		
		Pixel depth between 6 and 16 possible (default 12). 
		Camera output values are of int16 type in any case.
		
		Seems not to be supported by CoolSnap ES."""
		if depth in range(6,17):
			self._errCheck(self.dll.pl_set_param( \
				self.handle, \
				Definitions.Cameras.PVCamera.PARAM_BIT_DEPTH, \
				C.byref(C.c_int16(depth))))
		info('Camera bit depth: '+str(self.getBitDepth()))
	
	def getBitDepth(self):
		"""Returns current camera pixel depth."""
		bits = C.c_int16(0)
		self._errCheck(self.dll.pl_get_param( \
				self.handle, \
				Definitions.Cameras.PVCamera.PARAM_BIT_DEPTH, \
				Definitions.Cameras.PVCamera.ATTR_CURRENT, \
				C.byref(bits)))
		return bits.value
	
	def acquireFrame(self):
		"""Start acquisition.
		
		This method will start the acquisition of one frame and is meant
		to be used in sequential camera mode. It will return 
		immediately. The user can check with checkAcquisitionReady() 
		if the acquisition is completed."""
		if not self.opened:
			warning('PVCamera: Warning, ' + \
				'trying to acquire frame with a ' + \
				'non-open camera')
			return
		if not self.sequentialMode:
			warning('Camera in continuous mode')
			return
		
		self._errCheck(self.dll.pl_exp_start_seq( \
			self.handle, \
			self.buffer.__array_interface__['data'][0]))
		
	def checkAcquisitionReady(self):
		"""Check if a frame is acquired and read out.
		
		This method will return True if the camera is in the
		'readout_complete'-state."""
		if not self.opened:
			warning('PVCamera: Warning, ' + \
				'trying to get a frame from a ' + \
				'non-open camera')
			sleep(Settings.Managers.standardSleepTime)
			return False
		
		status = C.c_int16(0)
		byte_cnt = C.c_uint32(0)
		buffer_cnt = C.c_uint32(0)
		
		if self.sequentialMode:
			self._errCheck(self.dll.pl_exp_check_status( \
				self.handle, C.byref(status), \
				C.byref(byte_cnt)))
		else:
			self._errCheck(self.dll.pl_exp_check_cont_status( \
				self.handle, C.byref(status), \
				C.byref(byte_cnt), C.byref(buffer_cnt)))
		
		state = Definitions.Cameras.PVCamera.readout_states \
			[status.value]
		
		if state in ['READOUT_NOT_ACTIVE', 'READOUT_FAILED']:
			warning('PVCamera: Warning, ' + \
				'unexpected camera state: ' + state)
		
		return state == 'READOUT_COMPLETE'
	
	def getData(self):
		"""Provides the right part of the buffer as self.frame and 
		returns a copy.
		If camera runs in sequential mode, the buffer holds exactly
		one frame."""
		self.setAcquisitionTime()
		
		dim = self.getFrameSize()
		
		if self.sequentialMode:
			self.frame = self.buffer[0: dim[0] * dim[1]]
		
		else: # continious mode
			buffer_address = C.c_int32(0)
			# get position of youngest frame in buffer
			self._errCheck(self.dll.pl_exp_get_latest_frame( \
				self.handle, C.byref(buffer_address)))
			# determine range within buffer occupied by frame; 2 bytes
			# for each pixel value
			startIndex = (buffer_address.value - \
				self.buffer.__array_interface__['data'][0]) / 2
			self.frame = self.buffer[startIndex : startIndex + \
				dim[0] * dim[1]]
			
		self.frame = self.frame.reshape(dim)
	
		if self.flipped[0]:
			self.frame = self.frame[-1 : : -1]
		if self.flipped[1]:
			self.frame = self.frame[:, -1 : : -1]
		
		return self.frame.copy()
			
	
	def _setBuffer(self):
		"""Set the dimensions of the buffer and the frame.
		
		This method will create a buffer. The pvcam driver
		will write the pixel data to that buffer. The buffer
		is made as long as pvcam wants it to be. When 
		binning is used, this might be longer than one
		expects. For example, when region = (1, 10, 1, 10) and
		binning = (2, 2) the buffer needs to be 2 * 26 long,
		instead of the expected 2 * 25. (two bytes per pixel)
		
		self.frame is a different view to the buffer with the
		right dimensions. The values in self.buffer are not
		copied to self.frame. 
		
		If the camera runs in continious mode,
		a buffer is allocated which can hold several images. 
		self.frame is changed to point to the correct position in the 
		buffer when the image data is requested with method 
		getData()."""
		
		if self.sequentialMode:
			factor = 1
		else:
			factor = 1
		self.buffer = N.zeros(self.streamSize.value / 2 * factor, \
			dtype = N.int16)
				
	def _errCheck(self, returnValue):
		"""Check the return value of a pvcam call.
		
		This method will check the return value of a pvcam
		call and print the appropriate message if there is an
		error."""
		if returnValue != 0:	# no error
			return
		# else:
		errCode = self.dll.pl_error_code()
		errorString = C.create_string_buffer( \
			Definitions.Cameras.PVCamera.ERROR_MSG_LEN)
		self.dll.pl_error_message(errCode, errorString)
		
		raise EnvironmentError, errorString.value
