from ConfigParser import ConfigParser
import MicroscopyPython
import atexit
import os
import pickle
import re
import shutil
import sys
import time
import traceback

class MicPyApplication:
	def __init__(self):
		self.timeOffset = 0.0
		self.debugging = False
		self.logAssistant = None
		self.config = ConfigParser()
		self.atExit(self.saveConfig)
	
	def atExit(self, function, *args, **kw):
		"""Executes a function when the shell window is closed.""" 
		atexit.register(function, *args, **kw)
	
	def atExitList(self, listOfFunctions):
		"""Executes a list functions when the shell window is closed.
		@param listOfFunctions: [[func1, *args1, **kw1], [func2, *args2, **kw2], ...]""" 
		for item in listOfFunctions:
			self.atExit(*item)
	
	def getConfigFile(self):
		if sys.platform=='win32':
			path =  os.path.join(os.environ['APPDATA'], \
				'MicroscopyPython\\MicroscopyPython.cfg')
		else:
			path = os.environ['HOME'] + '/.MicroscopyPythonPreferences'
		folder = os.path.dirname(path)
		if not os.path.exists(folder):
			os.makedirs(folder)
		return path 
	
	def saveConfig(self):
		"""Saves user-specific configurations to a MicroscopyPython.cfg file."""
		config = self.config
		config.add_section('Core')
		config.set('Core', 'working_directory', os.getcwd())
		with open(self.getConfigFile(), 'wb') as configfile:
			config.write(configfile)
	
	def loadConfig(self):
		"""Loads user-specific configurations from MicroscopyPython.cfg file."""
		self.config.read(self.getConfigFile())
		dir = self.config.get('Core', 'working_directory')
		os.chdir(dir)
	
	def initGauging(self, title):
		print 'title'
	
	def gauge(self, level):
		print '%i %%' % (100 * level)
	
	def endGauging(self):
		pass
	
	def info(self, *message):
		for m in message:
			print str(m)
	
	def warning(self, *message):
		for m in message:
			print str(m)
	
	def debug(self, *message):
		if self.debugging:
			for m in message:
				print str(m)
	
	def error(self, *message):
		for m in message:
			print str(m)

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
	
	def bindEvent(self, event, func, win=None):
		pass
	
	def postEvent(self, event, win = None):
		pass
	
	def eventYield(self):
		pass
	
	def checkFileOverwrite(self, file, force = False):
		if not os.path.exists(file) or force:
			return file
		else:
			return None
	
	def openCheckOverwrite(self, file, mode, force = False, \
			returnClass = None, *args, **kwargs):
		"""Opens a file and checks whether is shall be overwritten. If force is 
		True, it is overwritten without asking. This method can be overwritten 
		from an application object with GUI interface."""
		f = self.checkFileOverwrite(file, force)
		
		if f:
			if returnClass == None:
				return open(f, mode)
			else:
				fname = f.rsplit('.', 1)[0]
				return returnClass(fname, *args, **kwargs)
		else:
			return None
	
	def getLogAssistant(self):
		if self.logAssistant == None:
			self.logAssistant = LogAssistant()
		return self.logAssistant
	
	def mainloop(self):
		self.loadConfig()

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
		
		self.easyLogVars = []
		self.easyLogScripts = []
	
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
		self.logBasics()
	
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
		self.log(__file__)
	
	def saveScript(self, filename):
		"""Saves a copy of a script file with log name as suffix."""
		if self.file:
			shutil.copy(filename + '.pys', self.name + ' ' + filename + '.pys')
	
	def easyLog(self, **kw):
		"""Helper method for easy logging. 
		
		Example:
			logger.(scripts=['test'], vars=[('state =', cameraManager.state)])
			
			This causes script 'test.pys' to be copied under a name with current 
			measurement and the state of the camera manager to be logged into 
			the current log file ('Fri, 09 Dec 2011 16:08:50 -> state = on'). 
			From now on logger.easyLog() without keywords logs those items 
			defined in the last call containing a keyword."""
		if kw.has_key('vars'):
			vars = kw.pop('vars')
			if type(vars) != type([]):
				vars = [vars]
			self.easyLogVars = vars
		if kw.has_key('scripts'):
			scripts = kw.pop('scripts')
			if type(scripts) != type([]):
				scripts = [scripts]
			self.easyLogScripts = scripts
		for v in self.easyLogVars:
			if type(v) == type(()):
				self.log(*v)
			else:
				self.log(v)
		for s in self.easyLogScripts:
			self.saveScript(s)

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

def info(*message):
	MicroscopyPython.getApp().info(*message)

def warning(*message):
	MicroscopyPython.getApp().warning(*message)

def debug(*message):
	MicroscopyPython.getApp().debug(*message)

def error(*message):
	MicroscopyPython.getApp().error(*message)

def logError():
	errorInfo = sys.exc_info()
	error(str(errorInfo[0]))
	error(str(errorInfo[1]))
	trace = traceback.extract_tb(errorInfo[2])
	for element in trace:
		error(str(element))

def beep(freq, time):
	if sys.platform=='win32':
		import winsound
		winsound.Beep(freq, time)

def atExit(function, *args, **kw):
	MicroscopyPython.getApp().atExit(function, *args, **kw)

def atExitList(self, listOfFunctions):
	for item in listOfFunctions:
		MicroscopyPython.getApp().atExit(*item)

def bindEvent(event, func, win=None):
	MicroscopyPython.getApp().bindEvent(event, func, win)

def postEvent(event, win=None):
	MicroscopyPython.getApp().postEvent(event, win)

def processEvent(event, win):
	MicroscopyPython.getApp().processEvent(event, win)