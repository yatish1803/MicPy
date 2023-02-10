from MicroscopyPython import Utilities
from MicroscopyPython.Core import warning
from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.DataStructures.Convert.MicPyMovie import \
	waveFromCameraStream
import MicroscopyPython as M
import Theory


class TheoryController:
	def __init__(self, name = 'theory', pfm = None, stats = None):
		"""Constructor.
		
		@param name: The name of the theory controller in the shell.
		This parameter is used to pass waves controlled by the theory
		controller to the shell using self.waveToShell().
		@type name: String"""
		
		self.name = name
		self.pfm = pfm
		self.stats = stats
		
		self.controlWindow = None
		
		self.waves = {}
		self.externalWaves = {}
	
	def loadWaveFromFile(self, name, filename):
		if self.waves.has_key(name):
			warning('TheoryController: Warning, overwriting a wave')
		self.waves[name] = Utilities.load(filename)
		
		if self.controlWindow:
			self.controlWindow.updateWaveList()
	
	def loadWaveHDF5FromFile(self, name, filename):
		if self.waves.has_key(name):
			warning('TheoryController: Warning, overwriting a wave')
		self.waves[name] = Wave.waveLoadFromHDF5(filename)
		
		if self.controlWindow:
			self.controlWindow.updateWaveList()
	
	def loadMovieFromFile(self, name, filename):
		frames, time = waveFromCameraStream(filename)
		self.addWave(frames, name + '_frames')
		self.addWave(time, name + '_time')
	
	def loadAllWaves(self):
		fileList = Utilities.getAllFileNames('.pkl')
		for file in fileList:
			self.loadWaveFromFile(file, file)
	
	def importWaves(self):
		if self.scopeManager:
			for name in self.scopeManager.measurementWaves.keys():
				self.externalWaves[name] = \
					self.scopeManager.measurementWaves[name]
		
		if self.statisticsManager:
			setups = self.statisticsManager.histogramSetups2d
			for name in setups.keys():
				if setups[name].has_key('histogram'):
					self.externalWaves[name] = setups[name]['histogram']
		
		if self.controlWindow:
			self.controlWindow.updateExternalWaveList()
	
	def addWave(self, wave, name):
		self.waves[name] = wave
		
		if self.controlWindow:
			self.controlWindow.updateWaveList()		
	
	def delWave(self, name):
		self.waves.pop(name)
		
		if self.controlWindow:
			self.controlWindow.updateWaveList()
	
	def clearWaveList(self):
		self.waves.clear()
		
		if self.controlWindow:
			self.controlWindow.updateWaveList()
	
	def waveToShell(self, waveName, shellName):
		command = \
		 shellName + ' = ' + self.name + '.waves["' + waveName + '"]'
		M.getShell().shell.Execute(command)
	
	def langevinCalibration(self, waveName, selection, nFFT, gammas, \
		temperature, bins, zChannel, maxFrequency):
		fluctuations = self.waves[waveName]
		self.calibrationData = Theory.langevinCalibration( \
				fluctuations, selection, nFFT, gammas, temperature, \
				bins, zChannel, maxFrequency = maxFrequency)
		
		if self.controlWindow:
			self.controlWindow.updateCalibrationDisplay()
