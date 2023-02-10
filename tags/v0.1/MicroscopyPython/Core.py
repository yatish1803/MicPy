import MicroscopyPython
import os
import pickle
import re
import sys
import time

class MicPyApplication:
	def __init__(self):
		self.timeOffset = 0.0
		self.loadPreferences()
		self.debugging = False
		self.logAssistant = None
	
	def loadPreferences(self):
		try:
			filename = getPreferencesFileName()
			preferences = load(filename)
		except IOError:
			return
		
		try:
			os.chdir(preferences['workingDirectory'])
		except OSError:
			pass
	
	def storePreferences(self):
		preferences = {
			'workingDirectory' : os.getcwd()}
		store(preferences, getPreferencesFileName())
	
	def initGauging(self, title):
		print 'title'
	
	def gauge(self, level):
		print '%i %%' % (100 * level)
	
	def endGauging(self):
		pass
	
	def info(self, message):
		print str(message)
	
	def log(self, message):
		print message
	
	def debug(self, message):
		if self.debugging:
			self.log(message)
	
	def getTime(self):
		"""time.time() is used intentionally! It has less precision than
		time.clock() but is an absolute time (if timeOffset == 0)."""
		return time.time() - self.timeOffset
	
	def getClock(self):
		return time.clock()
	
	def getShell(self):
		return None
	
	def setTimeToZero(self):
		self.timeOffset = time.time()
	
	def eventYield(self):
		pass
	
	def openExisting(self, file, mode):
		"""Like open() in standard Python, but returns None if file is 
		None."""
		if file:
			return open(file, mode)
		else:
			return None
	
	def checkFileOverwrite(self, file):
		if not os.path.exists(file):
			return file
		else:
			return None
	
	def openCheckOverwrite(self, file, mode, force = False):
		"""Opens a file and checks whether is shall be overwritten. If force is 
		True, it is overwritten without asking. This method can be overwritten 
		from an application object with GUI interface."""
		if force:
			return open(file, mode)
		else:
			return self.openExisting(self.checkFileOverwrite(file), mode)
	
	def getLogAssistant(self):
		if self.logAssistant == None:
			self.logAssistant = LogAssistant()
		return self.logAssistant
	
def getPreferencesFileName():
	if sys.platform=='win32':
		path = os.environ['APPDATA']
		return path + '\\MicroscopyPythonPreferences'
	else:
		path = os.environ['HOME']
		return path + '/.MicroscopyPythonPreferences'

def load(filename):
	inFile = open(filename + '.pkl', 'rb')
	data = pickle.load(inFile)
	inFile.close()
	return data

def store(data, filename):
	outFile = open(filename + '.pkl', 'wb')
	# use modern binary protocol 2, to make files small:
	pickle.dump(data, outFile, protocol = 2)
	outFile.close()

class LogAssistant(object):
	"""Assistant for logging important information during a measurement to a 
	log file.
	
	Example for usage in CameraManager:
		
		import MicroscopyPython as M
		...
		def setBinning(self, binning):
			...
			M.getLogAssistant().log('CameraManager.setBinning(', binning, ')'
		...
	
	So far, nothing is logged. But once 	
		
		M.getLogAssistant().newMeasurement(1, 'measurement) 
				
	is called, e.g. in your setup file, 
		'cameraManager.setBinning( (2,2) )'
	is written to file '01 measurement.log' in the actual working directory. 
	When newMeasurement() is called again, a new log file is generated. Of 
	course, you can put M.getLogAssistant() as a permanent property of a class 
	like CameraManager or use	
		
		import MicroscopyPython as M
		logAssistant = M.getLogAssistant()	
			
	on top of a file.
	
	The easiest way for logging the call of a class method is to use the 
	autoLog decorator
		
		from MicroscopyPython.Core import autoLog
		...
		@autoLog
		def setBinning(self, binning):
			...
	
	This will result in 
		'CameraManager.setBinning((2,2))'
	in your log file without any further code!
	
	Please note, that property name can be used for storing other files like 
	movies with the same name as the measurement log, e.g. by calling 
		cameraManager.startStream(cm.getregionfromfullFrame(), 
			M.getLogAssistant().name).
	"""
	def __init__(self):
		self.measurementNumber = 0
		self.measurementName = 'measurement'
		self.file = None
	
	def __del__(self):
		self.closeMeasurement()
	
	def newMeasurement(self, measurementNumber = None, \
		measurementName = 'measurement'):
		"""Starts a new log file for a new measurement. If measurementNumber is 
		None, the actual measurement number is increased."""
		self.closeMeasurement()
		if measurementNumber == None:
			self.measurementNumber += 1
		else:
			self.measurementNumber = measurementNumber
		self.measurementName = measurementName
		self.fileName = str(self.measurementNumber).zfill(2) + ' ' + \
			measurementName + '.log'
		self.file = MicroscopyPython.getApp().openCheckOverwrite( \
			self.fileName, mode = 'w')
		self.log('--- New measurement ---')
	
	@property
	def name(self):
		"""Returns measurement number and name in a proper String, e.g. 
		'01 measurement'. If no measurement was started, None is returned."""
		if self.file:
			return str(self.measurementNumber).zfill(2) + ' ' + \
				str(self.measurementName)
		else:
			return None
	
	def flush(self):
		if self.file:
			self.file.flush()
	
	def closeMeasurement(self):
		if self.file:
			self.file.close()
			self.file = None
	
	def nextMeasurement(self):
		self.newMeasurement(None, self.measurementName)
	
	def log(self, *args):
		"""Writes all items in args to a new line of log file by converting 
		each of them to a String with str(). The actual time is put at the 
		beginning of the line. If there is no open file, because 
		self.newMeasement() was not called or self.closeMeasurement() was 
		called last, nothing happens."""
		if self.file:
			text = time.strftime("%a, %d %b %Y %H:%M:%S", time.localtime())
			text += ' -> '
			for i in args:
				text += str(i) + ' '
			text += '\n'
			self.file.write(text)
	
	def logAttributes(self, object):
		"""Logs all attributes of an object. This can especially be useful 
		if parameters are set in a static parameter class like in a 
		settings file."""
		for key, value in object.__dict__.iteritems():
			if key[0] != '_':
				self.log(key, '=', value)
	
	def logDict(self, dict, prefix = ''):
		"""Logs all entries of a dictionary. This can especially be useful if 
		parameters are set in a dictionary like returned from 
		Camera.getAllParams()."""
		assert type(dict) == type({})
		if prefix != '':
			prefix = str(prefix) + '.'
		for key, value in dict.iteritems():
			if key[0] != '_':
				self.log('{0}{1} = {2}'.format(prefix, key, value)) 
	
	def logBasics(self):
		"""Logs some basic information."""
		self.log(get_svn_revision())

def toStr(obj):
	try: 
		return repr(obj)
	except:
		return str(type(obj))

def toShortStr(obj, max=20):
	s = repr(obj)
	if len(s) > max:
		return str(type(obj))
	return s

def autoLog(fn, *args, **kw):
	def _decorator(self, *args, **kw):
		result = fn(self, *args, **kw)
		# format args and kw into comma-separated list
		arglist = ', '.join(map(toStr, args))
		if kw: 
			arglist += ', '
			arglist += ', '.join(map(lambda k: '%s=%s' % (k, toStr(kw[k])), kw.keys()))
		text = "%s.%s(%s)" % (self.__class__.__name__, fn.__name__, arglist)
		MicroscopyPython.getLogAssistant().log(text)
		return result
	_decorator.__doc__ = fn.__doc__
	_decorator.__name__ = fn.__name__
	_decorator.__module__ = fn.__module__
	return _decorator

def get_svn_revision(path=None):
	"""Returns a string with SVN revision number if available."""
	# code taken from django
	rev = None
	if path is None:
		path = MicroscopyPython.__path__[0]
	entries_path = '%s/.svn/entries' % path

	if os.path.exists(entries_path):
		entries = open(entries_path, 'r').read()
		# Versions >= 7 of the entries file are flat text.  The first line is
		# the version number. The next set of digits after 'dir' is the revision.
		if re.match('(\d+)', entries):
			rev_match = re.search('\d+\s+dir\s+(\d+)', entries)
			if rev_match:
				rev = rev_match.groups()[0]
		# Older XML versions of the file specify revision as an attribute of
		# the first entries node.
		else:
			from xml.dom import minidom
			dom = minidom.parse(entries_path)
			rev = dom.getElementsByTagName('entry')[0].getAttribute('revision')

	if rev:
		return u'SVN-%s' % rev
	return u'SVN-unknown'
