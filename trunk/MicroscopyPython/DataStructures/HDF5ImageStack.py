import numpy as N
import os
import re
import tables
import warnings
from MicroscopyPython.Core import info

class _HDF5ImageStack(object):
	def __init__(self):
		self.closedFiles = []
		
		# dictionary to store dataSets (in addition to imageArray and timeArray defined in subclass)
		self.dataSets = {}
		
		
	def __getitem__(self, index):
		return self.imageArray[index]
	
	def __iter__(self):
		return self.imageArray.__iter__()
	
	def iterImages(self):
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
		
	def delMetaData(self, key):
		return self.imageArray.delAttr(key)
		
	def createNewDataSet(self, name, shape, dtype = None):
		"""
		Creates a new dataSet intended to store really large metaData that cannot
		be stored as HDF5 attribute
		"""
		if dtype == None:
			dtype = N.dtype(N.float32)
		else:
			dtype = N.dtype(dtype)
		atom = tables.Atom.from_dtype(dtype)
		
		self.dataSets[name] = self.file.createEArray('/', name, atom, shape, \
							name, tables.Filters(complevel=self.complevel), \
							expectedrows=self.expectedrows)
				
	def addToDataSet(self, name, data):
		"""
		add data to additional dataset
		"""
		self.dataSets[name].append(data)

			
	def append(self, frame, time=None):
		
		if len(frame.shape) < 2 or len(frame.shape) > 3:
			info("HDF5ImageStack error: Wrong frame dimension, D=2 (1 image) or D=3 (stack) supported -> frame not added")
			return
		
		if self.maxFrames and (self.numberOfFrames >= self.maxFrames):
			self._startNewFile()
			
		if len(frame.shape) == 2:	# add only 1 image
			self.imageArray.append(frame.reshape(self.appendSize)) # 8 bit ???
		elif len(frame.shape) == 3:	# add stack of images
			self.imageArray.append(frame) # 8 bit ???			
		
		if time is not None:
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
			self.name, tables.Filters(complevel=self.complevel), \
			expectedrows=self.expectedrows)
		self.timeArray = self.file.createEArray('/', 'time0', \
			tables.Float32Atom(), (0,) , \
			self.name, tables.Filters(complevel=self.complevel), \
			expectedrows=self.expectedrows)
		self.numberOfFrames = 0
	
	def close(self):
		self.file.close()
	
	def __del__(self):
		self.close()

class HDF5ImageStack(_HDF5ImageStack):
	def __init__(self, name, frameSize, dtype=None, maxFrames=None, metaData={}, \
		complevel=1, expectedrows=None):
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
		"""
		_HDF5ImageStack.__init__(self)
		
		self.frameSize = frameSize
		shape = (0, frameSize[0], frameSize[1])
		if dtype == None:
			dtype = N.dtype(N.int16)
		else:
			dtype = N.dtype(dtype)
			
		atom = tables.Atom.from_dtype(dtype)
		
		self.expectedrows = expectedrows
		
		self.name = name
		self.file = tables.openFile(name+'.h5', mode = "w")
		warnings.filterwarnings("ignore", category=tables.NaturalNameWarning)
		# Create the group if it doesn't exist
		group = self.file.createGroup('/', 't00000')
		group = self.file.createGroup('/t00000/', 's00')
		group = self.file.createGroup('/t00000/s00/', '0')
#		group = self.file.create_group('/t00000', 's00')
#		group = self.file.create_group('/t00000/s00', '0')		
#		# channel0 is used by the Ronneberger group
#		self.imageArray = self.file.createEArray('/', 'channel0', atom, shape, \
#			name, tables.Filters(complevel=complevel), expectedrows=self.expectedrows)
		# change as /t00000/s00/0/cells
		self.imageArray = self.file.createEArray('/t00000/s00/0/', 'cells', atom, shape, \
			name, tables.Filters(complevel=complevel), expectedrows=self.expectedrows)		
		self.timeArray = self.file.createEArray('/', 'time0', \
			tables.Float32Atom(), (0,) , \
			name, tables.Filters(complevel=complevel), \
			expectedrows=self.expectedrows)
		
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

def getFrameRateFromHdf5ImageStack(filename):
	with tables.openFile(filename+'.h5', mode='r') as file:
		return 1./file.root.channel0.attrs.element_size_um[0]

def getHdf5MicPyFlavour(filename):
	with tables.openFile(filename+'.h5', mode='r') as file:
		try:
			flavour = file.getNodeAttr('/', 'MicPyFlavour')
		except tables.exceptions.FlavorWarning:
			flavour = None
		return flavour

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
	size in megabytes one single part has after decompression."""
	import threading
	def _splitHDF5ImageStack():
		info('Splitting {0}.h5...'.format(filename))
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
		info('Splitting finished.')
	th = threading.Thread(target = _splitHDF5ImageStack)
	th.start()
