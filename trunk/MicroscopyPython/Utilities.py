#===============================================================================
# Utilities.py
# 
# This file contains some classes and functions that are neither
# used for controlling hardware, graphical user interfacing, nor
# theoretical computations, but are nevertheless useful and necessary
# for MicroscopyPython. This includes functions for writing and reading
# data to and from harddisk. The storing and saving functions are
# organized as follows.
# 
# store and load are used for writing and reading raw numpy arrays. No
# additional information is saved. The only exception is the 'python'
# format that can be used to save *any* python object to a file using
# the pickle library.
#===============================================================================

# With pickle it is possible to save / read python objects easily
# to / from files.
from Core import info, debug, warning
from MicroscopyPython.DataStructures import Wave
try:
	from PIL import Image
	Image.Image.tostring = Image.Image.tobytes  #Bad Hack from Yatish (all because of new pillow version)
except ImportError:
	import Image
import MicroscopyPython
import numpy as N
import os
import pickle
import pylab as P # used for ASCI-IO
import re
import subprocess
import time as T


def log(message):
	"""General logging method.
	
	log() can be imported and called from other MicPy modules."""
	raise DeprecationWarning('Utiliites.log() deprecated. Use Core.info() instead.')
	timestamp = T.ctime()[11:19]
	info(timestamp + ' ' + message)

def debug(message):
	"""General debugging method.
	
	debug() can be imported and called from other MicPy modules."""
	raise DeprecationWarning('Utiliites.debug() deprecated. Use Core.debug() instead.')
	debug(message)

def findHarddiskWriteRate():
	"""Find the writing rate of the harddisk.
	
	This function writes 100MB of data to a file named 'temp' and
	takes the time.
	
	@return: The rate in MB / s.
	@rtype: Float"""
	
	# generate 100MB of zeros:
	d=N.zeros(100 * (2**20 / 8), dtype = N.float64)

	t1 = T.time()
	d.tofile('temp')
	t2 = T.time()
	
	return 100.0 / (t2 - t1)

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
		warning('Cannot overwrite MicPyC.pyd')
	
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
		if data.dtype != N.dtype('int16') and data.dtype != N.dtype('uint16'):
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
					raise NotImplementedError, 'Trying to save wrong ' + \
						'dimensioned data to TIFFStack'
			from MicroscopyPython.DataStructures.TiffStack import \
				TIFFStackWriter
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
				   'piezoscan-log', 'TIFF', 'TIFF8bit', 'TIFFstack', 
				   'AFM-ascii', 'HDF5ImageStack', 'txt' """
	
	if 'python' == format:
		try:
			inFile = open(filename + '.pkl', 'rb')
			data = pickle.load(inFile)
			inFile.close()
		# if Wave object was saved in an older MicPy file structure, 
		# the pickle file must be modified	
		except TypeError:
			f1 = open(filename + '.pkl', 'rb')
			s = f1.read()
			f1.close()
			ss = re.sub('MicroscopyPython.DataStructures', \
				'MicroscopyPython.DataStructures.Wave', s, count=0)
			f2 = open(filename + '_temp.pkl', 'wb')
			f2.write(ss)
			f2.close()
			with open(filename + '_temp.pkl', 'rb') as f:
				data = pickle.load(f)
	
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
		
		data = Wave.Wave(d, dataLabels, [0], [1/sampleRate], ['t'])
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
		data = N.frombuffer(im.tostring(), dtype = N.uint8) #was fromstring
		data = data.reshape(im.size[1], im.size[0])
	
	if 'TIFFstack' == format:
		from External.tifffile import TIFFfile
		try:
			data = TIFFfile(filename + '.tif').asarray()
		except:
			data = TIFFfile(filename + '.tiff').asarray()
	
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
	
	if 'txt' == format:
		f = open(filename,'r')
		rawData=f.readlines()
		data=[]
		for i in range(len(rawData)):
			string=rawData[i]
			data.append(string[:-1])
		
	return data

def generateWorkingDirectoryByDate(parentPath):
	"""Set the Working Directory to a folder named with the 
	current date. If this folder does not exist such a folder
	is created.

	@param parentPath: directory where the folder should be created
	/parent Path of existing Folder	
	@type parentPath: String"""
	
	year =str(T.localtime()[0])
	month = str(T.localtime()[1]).rjust(2, '0')
	day = str(T.localtime()[2]).rjust(2, '0')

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
	@rtype: (L{Wave.Wave}, String)"""
	
	file, _, path = filename[-1::-1].partition('\\')
	file = file[-1::-1]
	path = path[-1::-1]
		
	os.chdir(path)
	if file[-4:] == '.pkl':
		name = file[:-4]
		wave = load(name)
	elif file[-11:] == '.MicPyMovie':
		from MicroscopyPython.DataStructures.Convert.MicPyMovie import \
			waveFromCameraStream
		name = file[:-11]
		wave = waveFromCameraStream(name)[0]
	elif file[-13:] == '.MicPyVoltage':
		from MicroscopyPython.DataStructures.Convert.MicPyVoltage \
			import waveFrom1dStream
		name = file[:-13]
		wave = waveFrom1dStream(name)
	elif file[-3:] == '.h5':
		name = file[:-3]
		wave = Wave.waveLoadFromHDF5(name)
	else:
		raise IOError
	return wave, name

def loadTiffsAs2dNumpyInList(tiffList=0, folder="."):
	""" returns the images in tiffList as a list filled with
	2d-numpy-arrays.
	
	tiffList: 	a list of names of the tiff-files, when zero, all Images
				are loaded and returned
	folder:		folder where the files are stored"""
	
	if tiffList == 0:
		tiffList=getAllFileNames(".tif",folder)
	List =[]
	tiffRange = range(len(tiffList))
	for i in tiffRange:
		List.append(load(folder + "\\" + tiffList[i], "TIFF"))
		
	return List

def loadTiffsAs2dNumpyInDict(tiffDict=0, folder="."):
	""" returns the images in tiffList as a list filled with
	2d-numpy-arrays.
	
	tiffDict: 	a list of names of the tiff-files, when zero, all Images
				are loaded and returned
	folder:		folder where the files are stored"""
	
	if tiffDict == 0:
		tiffDict=getAllFileNames(".tif",folder)
	Dict ={}
	tiffRange = range(len(tiffDict))
	for i in tiffRange:
		Dict[tiffDict[i]]=load(folder + "\\" + tiffDict[i], "TIFF")
		
	return Dict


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

def outputAssistant(output, fn, Print,Save,Log,\
	folder='cwd',fileType='txt',time=False,gui=None):
	'''Can print, log some string and save it to the file at folder\fn.type
	
	If Log is set to 1, gui has to be set to the WxCore.MicPyWxApplication()
	used in the LabFile.
	
	If Save is set to 1 folder and fn are used.
	
	param output:  			the text that shell be written
	type output:  			str
	param fn:		   		file name for saving data
	type fn:				str
	param Print,Save,Log:	0 or 1, operation is done if set to 1
	type Print,Save,Log:	int
	param folder:	   		folder for saving data
	type folder:			str
	param time:				If True the time of creation will be added to filename, otherwise
							it adds the text to the last file without time in filename.
	type time:				boolean
	param gui:				instance of WxCore.MicPyWxApplication() and 
							gui.logWindow = WxCore.LogWindow(pos,Size) 
							has to have been set for logging
	gui:					instance
	'''
		
	if Print == 1: 	
		print output
		
	if Save == 1:
		fn="Log_"+fn	
		if not folder=='cwd': fn = folder + '/' + fn 
		if time: fn=fn+str(T.clock)
		_file=open(fn + '.' + fileType,'a')
		_file.write('\n'+output)
		_file.close()
		
	if Log == 1: 
		try:
			gui.logWindow
		except:
			raise ValueError, 'gui.logWindow has to be set as\
			an instance of WxCore.LogWindow'
		gui.logWindow.log('\n'+ output)

def parseLogFile(fileName, parameter):
	"""If file is a log file containing a line like
		Fri, 19 Aug 2011 15:19:29 -> laserCurrent = 2.0
	a parameter 'laserCurrent' would return a list with all occurencies of it, 
	in this case
		['2.0']
	"""
	with open(fileName) as f:
		return re.findall(r'{0} = (.+)'.format(parameter), f.read())

def getDate():
	"""Returns a string with the actual date in ISO 8601 format, e.g. 
	'2012-02-16'."""
	return T.strftime('%Y-%m-%d', T.localtime())