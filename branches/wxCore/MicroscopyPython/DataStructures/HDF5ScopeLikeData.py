import numpy as N
import tables


class HDF5ScopeLikeData:
	def __init__(self, name, nChannels, dtype, maxFileSize = None):
		""" HDF5 container for for scope like data, i.e. 1 to N channels
		with an arbitrary number of data in each channel. Especially for
		scopeData or spectrometerData.
		
		@param file: file without ending
		@type file: string
		
		@param nChannels: number of channels to write/read
		@type nChannels: int
		
		@param dtype: Numpy dtype
		@type dtype: Numpy dtype
		
		@param maxFileSize: maximum file size (in MB) after which the file is split,
				i.e. a new file with increased file number is started.
		@type maxFileSize: int."""
				
		self.name = name
		fileName = name
		self.maxFileSize = maxFileSize
		if maxFileSize:
			fileName += str(1).zfill(3)
			self.maxFileSize *= 10e6
		self.fileNumber = 1
		
		self.dataSets = []
		self.metaData = []	
		
		self.file = tables.openFile(fileName + '.h5', mode = 'w')
		self.createDataSet('data', dtype, (nChannels, 0))
		self.file.setNodeAttr('/', 'MicPyFlavour', 'HDF5ScopeLikeData')
		self.closed = False
	
	def _initNewFile(self, fileName):
		dataSets = N.copy(self.dataSets).tolist()
		metaData = N.copy(self.metaData).tolist()
		self.dataSets = []
		self.metaData = []
		
		self.file = tables.openFile(fileName + '.h5', mode = 'w')
		
		for dS, mD in zip(dataSets, metaData):
			self.createDataSet(dS.name, dS.atom, (dS.shape[0], 0))
			for key, value in mD:
				self.setMetaData(key, value, dataSets.index(dS))
		
	def createDataSet(self, name, dtype, shape):
		dataSet = self.file.createEArray(self.file.root, name, \
			tables.Atom.from_dtype(dtype), shape)
		self.dataSets.append(dataSet)
		self.metaData.append([])
	
	def getIndexOfDataSet(self, dataSet):
		return self.dataSets.index(dataSet)
	
	def _startNewFile(self, filename = None):
		self.close()
		self.fileNumber += 1
		if filename:
			fileName = filename
		else:
			fileName = self.name + str(self.fileNumber).zfill(3)
		self._initNewFile(fileName)
		for key, value in self.metaData:
			self._setMetaData(key, value)
	
	def setMetaData(self, key, value, index = 0):
		self.metaData[index].append([key, value])
		self._setMetaData(key, value, index = index)
	
	def _setMetaData(self, key, value, index = 0):
		self.dataSets[index].setAttr(key, value)
		
	def getSize(self):
		"""Returns the size of the file in Byte."""
		size = 0
		for dS in self.dataSets:
			size += dS[:].nybtes
		return size
	
	def appendData(self, data, index = 0):
		if self.maxFileSize and self.getSize() > self.maxFileSize:
			self._startNewFile()
		
		self.dataSets[index].append(data)
		self.dataSets[index].flush()
		
	def close(self):
		self.file.close()
		self.closed = True
