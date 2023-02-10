#***** Controllers.py *****

"""This file contains classes which bring together objects of 
different classes and provide methods to deal with them."""

# python libraries:
from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.Holograms import convertToGreyValues, loadHologram, \
	saveHologramStack
from Utilities import log, applyParallel
from time import sleep
import DataStructures
import MicroscopyPython as M
import Theory
import Utilities
import numpy as N
import os
import pylab as P
import threading

# MicPy imports:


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
			log('TheoryController: Warning, overwriting a wave')
		self.waves[name] = Utilities.load(filename)
		
		if self.controlWindow:
			self.controlWindow.updateWaveList()
	
	def loadWaveHDF5FromFile(self, name, filename):
		if self.waves.has_key(name):
			log('TheoryController: Warning, overwriting a wave')
		self.waves[name] = DataStructures.waveLoadFromHDF5(filename)
		
		if self.controlWindow:
			self.controlWindow.updateWaveList()
	
	def loadMovieFromFile(self, name, filename):
		frames, time = Utilities.waveFromCameraStream(filename)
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

class DisplayThread(threading.Thread):
	def __init__(self, controller, hologramName, waitFor, count, indices, \
		startIndex, callbackFunc):
		threading.Thread.__init__(self)
		self.controller = controller
		self.hologramName = hologramName
		self.waitFor = waitFor
		self.count = count
		self.indices = indices
		self.startIndex = startIndex
		self.callbackFunc = callbackFunc
		self.toBeStopped = False
		self.index = None
	
	def run(self):
		iterations = 0
		start = self.startIndex
		while ((iterations < self.count) or (self.count < 0)):
			if self.toBeStopped:
				break
			for self.index in self.indices[start:]:
				if self.toBeStopped:
					break
				self.controller.displayHologram(self.hologramName, self.index, \
					self.waitFor)
				try:
					if self.callbackFunc != None:
						self.callbackFunc()
				except RuntimeError:
					print(RuntimeError)
			iterations += 1
			start = 0
	
	def stop(self):
		self.toBeStopped = True

class HologramController:
	"""The HologramController class combines a dictionary of holograms 
	with a display window.""" 
	
	def __init__(self, slmWindow, cameraManager=None):
		"""Constructor.
		
		@param slmWindow: Window for displaying holograms. It must provide a
		method displayData(array) which can take a 2D NumPy array of uint8 values. 
		It can provide a method displayBitmap() which takes a wx.Bitmap as 
		argument."""
		self.holograms = {}
		self.bitmaps = {}
		self.slmWindow = slmWindow
		self.checkWindow = None
		self.cameraManager = cameraManager
		self.controlWindow = None
		self.updateGUI = False
		self.thread = None
		self.correctionHologram = None
		
		# Formerly, some holograms have been loaded here with 
		# self.loadSavedHolograms(). Users should do this now in their 
		# setup file.
	
	def displayHologram(self, hologramName, index=0, waitFor=0.):
		"""Displays a hologram on the SLM using an appropriate window. If the
		dictionary entry specified by hologramName is a list, the hologram
		at position index is displayed. After displaying, the controller can 
		wait for a certain period of time.
		
		@param hologramName: Name of the hologram that is to be displayed on 
		the SLM.
		@type hologramName: String 
		@param index: Index of the hologram in a hologram list
		@type index: Integer
		@param waitFor: Time in seconds to wait
		@type waitFor: Float"""
		win = self.slmWindow
		
		try:
			win.displayBitmap(self.bitmaps[hologramName][index])
			if self.checkWindow and hasattr(self.checkWindow, \
			  'postDisplayEvent'):
				array = self.holograms[hologramName][index].dataArray
				self.checkWindow.postDisplayEvent(array)
		except:
			windowsWithEvent = []
			if self.checkWindow and hasattr(self.checkWindow, 'postDisplayEvent'):
				windowsWithEvent.append(self.checkWindow)
			array = self.holograms[hologramName][index].dataArray
			if hasattr(win, 'postDisplayEvent'):
				win.postDisplayEvent(array, redirect=windowsWithEvent)
			
			else:
				win.displayArray(array)
		
		sleep(waitFor)
		self.activeHologramName = hologramName
		self.activeHologramIndex = index
		
		self.updateControlWindow('Holograms')
	
	def displayHologramList(self, hologramName, waitFor=0., count=1, \
		backAndForth=False, startIndex=0, callbackFunc=None):
		"""Displays a list of holograms specified by hologramName. The task is
		run in its own thread, which can be stopped manually by calling
		self.thread.stop().
		
		@param hologramName: Name of hologram list in self.holograms.
		@type hologramName: String
		@param waitFor: Delay after each hologram in seconds.
		@type waitFor: Float
		@param count: The whole list is repeated count times. If count < 0, 
		the list is repeated until stopped manually.
		@type count: Integer
		@param backAndForth: If backAndForth is True, the hologram list is 
		iterated in both directions during one count.
		@type backAndForth: Boolean  
		"""
		if self.thread and (self.thread.isAlive()==True):
			self.thread.stop()
			self.thread.join()
		indices = range(len(self.holograms[hologramName]))
		assert startIndex <= len(indices)
		if backAndForth:
			indices.extend(indices[-1::-1])
		self.thread = DisplayThread(self, hologramName, waitFor, count, \
			indices, startIndex, callbackFunc)
		self.thread.start()
	
	def changeDisplayHologramList(self, **kwargs):
		"""Changes parameters for displaying a hologram list. If there is no
		list displayed, nothing is done. Otherwise, the parameter given as
		kwarg is changed.
		
		kwargs: waitFor, count"""
		if self.thread == None:
			return
		if kwargs.has_key('waitFor'):
			waitFor = kwargs.pop('waitFor')
			self.thread.waitFor = waitFor
		if kwargs.has_key('count'):
			count = kwargs.pop('count')
			self.thread.count = count
	
	def quickCheck(self):
		"""Quickly shows the active hologram. This is useful if the SLM
		window is not cloned on a screen.""" 
		P.figure()
		P.imshow(self.holograms[self.activeHologramName] \
			[self.activeHologramIndex].dataArray, cmap=P.cm.gray)
		P.colorbar()
		P.suptitle(self.activeHologramName)
	
	def addHologram(self, hologramName, hologram, calculateBitmap = False, \
	  correction=None, *correction_args):
		"""Adds a hologram to the hologram dictionary.
		
		@param hologramName: name of the hologram that is to be saved
		@type hologramName: string
		@param hologram: list of Hologram objects 
		@param calculateBitmap: Calculates a wxBitmap object and puts it into
		self.bitmaps with key hologramName.
		@type calculateBitmap: Boolean
		@param correction: Uses method on hologram with arguments in 
		correction_args. It must change a hologram in place.
		Warning: hologram gets changed by correction.
		@type correction: Method
		@param correction_args: Arguments passed to method
		@type correction_args: List"""
		if type(hologram) != type([]):
			holosToAdd = [hologram]
		else:
			holosToAdd = hologram
		if correction != None:
			applyParallel(correction, holosToAdd, None, False, *correction_args)
		applyParallel(convertToGreyValues, holosToAdd, None, False)
		self.holograms[hologramName] = holosToAdd
		if calculateBitmap:
			self.bitmaps[hologramName] = [Utilities.numpyArrayToBitmap( \
				holo.dataArray) for holo in holosToAdd]
		
		self.updateControlWindow('Holograms')
	
	def removeHologram(self, hologramName):
		"""removes a hologram from the hologram dictionary
		
		@param hologramName: name of the hologram that is to be 
							 removed
		@type hologramName: string """
		
		del self.holograms[hologramName]
		del self.bitmaps[hologramName]
		
		self.updateControlWindow('Holograms')


	def getActiveHologram(self):
		return self.holograms[self.activeHologramName][self.activeHologramIndex]
	
	def saveHolograms(self, hologramNames, suffix='', complevel=1, metaData={}):
		"""Saves the given holograms in the current working folder. Hologram 
		name + suffix are used for the file names.
		
		@param hologramNames: list containing the names of the holograms that
			are to be saved
		@type hologramNames: list of strings
		@param suffix: Suffix for file names
		@type suffix: String"""
		if type(hologramNames)!=type([]):
			hologramNames = [hologramNames]
		for name in hologramNames:
			filename = name + suffix
			if len(self.holograms[name])==1:
				self.holograms[name][0].saveAs(name, addMetaInfo = metaData)
			else:
				saveHologramStack(filename, self.holograms[name], complevel, \
					metaData)
	
	def loadHolograms(self, hologramNames, path, calculateBitmap = True, \
					  correction = None, *correction_args):
		"""Loads a list of saved holograms from the current folder to 
		the hologram dictionary 
		
		@param hologramList: list of names of the holograms to be loaded
		@type hologramName: list of strings
		
		@param path: absolute path of the folder in which the holograms are
					 stored
		@type path: string"""
		
		for name in hologramNames:
			filename = path + '\\' + name 
			holo = loadHologram(filename)
			self.addHologram(name, holo, calculateBitmap, \
	  				correction, *correction_args)
	
	def loadHologram(self, path, hologramName, calculateBitmap = False, \
	  correction = None, *correction_args):
		holo = loadHologram(path)
		self.addHologram(hologramName, holo, calculateBitmap, \
	  		correction, *correction_args)
			
	def switchOnSumOfPixelValues(self, on=True):
		""" """
		self.cameraManager.switchOnTodoItems(['sumOfPixelValues'],on)
		
	def _sumOfPixelValues(self, region, updateGUI=True):
		if region == None and updateGUI == True:
			sum = self.cameraManager.frame.sum()
		elif updateGUI == True:
			self.cameraManager.acquireRegion(region, \
			 'regionForPixelSum')
			sum = \
			 self.cameraManager.images['regionForPixelSum'].data.sum()
		else:
			pass
	
	def _addCheckWindow(self, size, *args, **kwargs):
		from Displays import WxGlFrame
		a, b = size
		w = WxGlFrame.SimpleWxGlFrame(M.getShell(), (a, b), \
			title='Actual Hologram', *args, **kwargs)
		w.SetClientSize((b/3, a/3))
		self.checkWindow = w
		
	def updateControlWindow(self, *args):
		"""Calls the update function of its GUI-controlWindow.
		
		@param *args: optional; specifies which part of the GUI to update
		@type *args: string -> list of strings"""
		if self.controlWindow and self.updateGUI and \
		  hasattr(self.controlWindow, 'update'):
			self.controlWindow.update(*args)

class HologramDataBase():
	def __init__(self, base_path):
		"""File system-based data base for holograms."""
		if base_path == None:
			self.path = os.path.join(os.environ['HOME'], 'HologramDataBase')
		else:
			self.path = base_path
		if not os.path.exists(self.path):
			os.makedirs(self.path)
	
	def absPath(self, *relPath):
		return os.path.join(self.path, *relPath)
	
	def saveHologram(self, hologram, relPath, overwrite=False):
		folder = os.path.split(relPath)[0]
		if not os.path.exists(self.absPath(folder)):
			dir = os.getcwd()
			os.chdir(self.path)
			os.mkdir(folder)
			os.chdir(dir)
		if not os.path.exists(self.absPath(relPath)) or overwrite == True:
			saveHologramStack(self.absPath(relPath), hologram)
	
	def hasHologram(self, relPath):
		return os.path.exists(self.absPath(relPath+'.h5'))
	
	def getHologram(self, relPath):
		holo = loadHologram(self.absPath(relPath))
		return holo

		
class TrajectoryController:
	"""Controls trajectory waves and objects that can use them.
	
	This class manages a list of Waves that represent trajectories.
	These trajectories can be assigned to one or more positioners that
	are listed in self.positioners. These positioners need to provide
	the outputWave method."""
	
	def __init__(self, scopeManager = None, cameraManager = None):
		"""Constructor."""
		self.trajectories = {}
		self.positioners = {}
		self.scopeManager = scopeManager
		self.cameraManager = cameraManager
		
		self.controlWindow = None
	
	def addTrajectory(self, trajectory, name):
		"""Add a new trajectory to self.trajectories.
		
		@param trajectory: A wave object that has one dataset for each 
		dimension of the trajectory.
		@type trajectory: 1d-{DataStructures.Wave}
		
		@param name: The name for the given trajectory.
		@type name: String"""
		self.trajectories[name] = trajectory
		# if a trajectory was overwritten and is currently active, the
		# output has to be refreshed:
		for item in self.positioners.keys():
			positioner, trajectoryName = self.positioners[item]
			if trajectoryName == name:
				positioner.outputWave(trajectory)
		
		if self.controlWindow:
			self.controlWindow.updateTrajectoryList()
	
	def addPositioner(self, positioner, name):
		assignedTrajectory = None
		self.positioners[name] = [positioner, assignedTrajectory]
		
		if self.controlWindow:
			self.controlWindow.updatePositionerList()
	
	def assignTrajectory(self, trajectoryName, positionerName):
		trajectory = self.trajectories[trajectoryName]
		positioner = self.positioners[positionerName][0]
		positioner.outputWave(trajectory)
		self.positioners[positionerName][1] = trajectoryName
		self.displayTrajectory(trajectoryName, True)
		if self.controlWindow:
			self.controlWindow.updateAssignedTrajectories()
	
	def assignTrajectoryAndStream(self, trajectoryName, \
		positionerName, name, time, streamToWave = False, \
		postProcessing = lambda : None):
		"""Starts streaming synchronously with data output."""
		outTask = self.positioners[positionerName][0].waveFormOutput
		self.scopeManager.synchronizedStream(name, time, \
			outTask.device, streamToWave = streamToWave, \
			postProcessing = postProcessing)
		self.scopeManager.todoOnce.append(lambda : \
			self.assignTrajectory(trajectoryName, positionerName))

	def stopTrajectoryOutput(self, positionerName):
		positioner = self.positioners[positionerName][0]
		positioner.stopWaveForm()
		self.displayTrajectory(self.positioners[positionerName][1], False)
		self.positioners[positionerName][1] = None
		if self.controlWindow:
			self.controlWindow.updateAssignedTrajectories()
	
	def displayTrajectory(self, trajectoryName, show=True, color=(0,0.5,0.5,0.5)):
		if self.cameraManager != None:
			self.cameraManager.showWave(self.trajectories[trajectoryName], \
				trajectoryName, 'line', show, color)

class MultiTrap:
	def __init__(self, sampleRate, power2, trajectoryName = 'MultiTrap', \
		trajectoryController = None, cameraManager = None):
		"""Constructor.
		
		@param sampleRate:
		@type sampleRate: Float"""
		
		self.sampleRate = sampleRate
		self.trajectoryName = trajectoryName
		self.trajectoryController = trajectoryController
		self.cameraManager = cameraManager
		self.coords = N.array([[],[]])
		self.times = N.array([])
		self.intensities = N.array([])
		self.power2 = power2
		
	def updateTrajectory(self):
		self.clearCrosses()
		self.trajectory = generateMultiTrap(self.coords, self.times, \
			self.intensities, self.sampleRate, self.power2)
		self.generateCrosses()
		if self.trajectoryController != None:
			self.trajectoryController.addTrajectory( \
				self.trajectory, self.trajectoryName)
			
	def cloneTrajectory(self):
		clone = self.trajectory
		if self.trajectoryController != None:
			self.trajectoryController.addTrajectory( \
				clone, self.trajectoryName + 'Clone')
			
	def changePower2(self, newPower2):
		self.power2 = newPower2
		self.updateTrajectory()		
		
	def addPoint(self, coords, intensity, time = 20e-6):
		"""
		@param coords: [x, y]
		@type coords: 2-element list of Float"""
		
		coords = N.array(coords).reshape(2, 1)
		self.coords = N.hstack((self.coords, coords))
		self.times = N.append(self.times, time)
		self.intensities = N.append(self.intensities,intensity)
		self.updateTrajectory()
		
	def changePoint(self, index, newCoords, newPower):
		self.coords[:, index] = newCoords
		self.intensities[index] = newPower
		self.updateTrajectory()

	def addPointByClick(self, time = 20e-6, intensity = 0.1):
		self.stopChangePointByDrag()
		self.cameraManager.cameraWindow.appendToTodoOnLeftDown( \
		lambda clickPos : self.addPoint( \
			self.cameraManager.camera.wxIndicesToCoordinates(clickPos), \
			intensity, time))

	def changePointByDrag(self, index):
		self.stopChangePointByDrag()
		self.cameraManager.cameraWindow.appendToTodoOnDrag( \
			lambda clickPos : self.changePoint(index, \
			self.cameraManager.camera.wxIndicesToCoordinates(clickPos),\
			self.intensities[index]))

	def stopChangePointByDrag(self):
		self.cameraManager.cameraWindow.clearTodoOnDrag()

	def selectPointByCtrlLeftDown(self, clickPos):
		pos = self.cameraManager.camera.wxIndicesToCoordinates(clickPos)
		dist = N.sqrt( (pos[0] - self.coords[0])**2 + \
        	(pos[1] - self.coords[1])**2 )
		self.changePointByDrag(dist.argmin(0))
		self.activateSelectPointByCtrlLeftDown()
		
	def activateSelectPointByCtrlLeftDown(self):
		self.cameraManager.cameraWindow.appendToTodoOnCtrlLeftDown( \
			self.selectPointByCtrlLeftDown)
	
	def changeTiming(self, time):
		"""
		@param time: Time to stay at each trap.
		@type time: Float"""
		self.times[:] = time
		self.updateTrajectory()
	
	def generate3x3Grid(self, distance, time, intensity):
		coords = [[0.0,1.0,1.0,0.0,-1.0,-1.0,-1.0,0.0,1.0],\
			[0.0,0.0,-1.0,-1.0,-1.0,0.0,1.0,1.0,1.0]]	
		coords = N.array(coords).reshape(2, 9)
		coords *= distance
		iLookUp = [N.array([0.197, 0.1765, 0.166, 0.1785, 0.1755, 0.199,\
								 0.2, 0.1985, 0.1825]),
					  N.array([0.191, 0.192, 0.1945, 0.1915, 0.189, 0.187, \
											0.1805, 0.182, 0.1795]),
					  N.array([0.187, 0.1795, 0.1715, 0.1765, 0.1785, \
								0.1925, 0.198, 0.2, 0.192]),
					  N.array([0.187, 0.182, 0.174, 0.179, 0.181, \
									0.193, 0.2, 0.1985, 0.192]),
					  N.array([0.1895, 0.1845, 0.1785, 0.1825, 0.184, \
									0.1915, 0.1985, 0.195, 0.191]),
					  N.array([0.1925, 0.1895, 0.1865, 0.1885, 0.1905, \
									0.1975, 0.2, 0.1985, 0.1965]),
					  N.array([0.1945, 0.194, 0.1895, 0.192, 0.1935, \
								0.1965, 0.2, 0.199, 0.196])]
		
		if distance == 10e-6:
			self.intensities = iLookUp[0]
			
		elif distance == 5e-6:
			self.intensities = iLookUp[1]

		
		elif distance == 4e-6:
			self.intensities = iLookUp[2]


		elif distance == 3e-6:
			self.intensities = iLookUp[3]


		elif distance == 2e-6:
			self.intensities = iLookUp[4]


		elif distance == 1.5e-6:
			self.intensities = iLookUp[5]

			
		elif distance == 1e-6:
			self.intensities = iLookUp[6]

		else:
			self.intensities = N.repeat([intensity],9)
			
		self.coords = coords
		self.times = N.repeat([time],9)
		self.updateTrajectory()

	def clearMultiTrap(self, positionerName):
		"""MultiTrap class now knows his positioner"""
		self.trajectoryController.stopTrajectoryOutput(positionerName)
		self.clearCrosses()
		del(self.trajectory)
		self.coords = N.zeros((2, 0))
		self.times = N.zeros((1,0))
		self.intensities = N.zeros((1,0))
		
	def generateCrosses(self):
		"""Generates Crosses at each MultiTrap Point and moves them"""	
		for i in range(self.coords.shape[1]):
			self.cameraManager.cameraWindow.generateCross \
			(self.cameraManager.camera.coordinatesToVtkIndices\
			(self.coords[:,i].reshape((2,1))),10,"Cross_"+str(i))
			
	def clearCrosses(self):
		for item in self.cameraManager.cameraWindow.lines.keys():
			if 'Cross' in item:
				self.cameraManager.cameraWindow.showLine(item,False)
				self.cameraManager.cameraWindow.lines.pop(item)
				
def generateCircularMultiTrap(center, length, times, sampleRate, clockwise = False):

	"""Generate a polygon with n - edges based on a circel.

	@param center: Center of the circel respectively the polygon 
	in meters.
	@type center: [Float, Float]
	
	@param length: Side length of the n - edge polygon in meters.
	@type length: Float

	@param times: Times is an array and defines the duration in seconds
	at ever point(i) of the n - edge polygon. The array has the 
	dimension n.
	@type time: Array[1,2,3,...,n-1,n]
		
	@param clockwise: defines the orientation of the n - edges polygon. 
	The n - points keep their times.
	@type clockwise: Bool
	
	@param sampleRate: Defines the discretization of the trajectory. 
	Points per second.
	@type sampleRate: Float
	
	@return: A L{DataStructures.Wave} object that represents a 
	triangle trajectory.
	@rtype: 2D-Wave"""		

	radius = length / (2 * N.sin(N.pi / len(times)))

	if len(times) == 4:
			phase = N.pi/4
	else:
			phase = N.pi/2


	angles = N.linspace(0 + phase,  2 *  N.pi + phase, len(times), endpoint = False)
	times = N.array(times)
	if clockwise:
		angles = angles[::-1]
		times = times[::-1]
		
	p = radius * N.array((N.cos(angles), N.sin(angles)))

	nPoints = N.round(times * sampleRate).astype(N.int)

	points = N.repeat(p, nPoints, 1)
	
	return  Wave(points, ['x', 'y'], [0], [1.0/sampleRate], ['t(s)'])
	
def generateMultiTrap(coords, times, intensities, sampleRate, power2):
	x, y = coords
	Is22 = N.ones(shape = intensities.shape)
	Is22[:] = power2
	nPoints = sampleRate * times
	xs = []
	ys = []
	Is = []
	Is2 = [] 
	
	for i in range(0, len(times), 1):
		xs = N.append(xs, N.repeat(float(x[i]), int(nPoints[i])))
		ys = N.append(ys, N.repeat(float(y[i]), int(nPoints[i])))
		Is = N.append(Is, N.repeat(float(intensities[i]), int(nPoints[i])))
		Is2 = N.append(Is2, N.repeat(float(Is22[i]), int(nPoints[i])))

	points = N.vstack((xs,ys))
	pointsWithPower = N.vstack((points,Is)) 
	pointsAll = N.vstack((pointsWithPower,Is2))   
	
	return Wave(pointsAll, ['x', 'y', 'I', 'Uavg'], [0], [1/float(sampleRate)], \
		['t'], copy = False)

class onLineEval:
	"""Online evaluation for MultiTrap."""
	def __init__(self, numberOfTraps = 9, \
							radius = 311.5e-6,	temperature = 298, \
								timePerTrap = 20e-6, pntsToFit = 10):
				
		self.multiTrapSetup = {'numberOfSamples' : 10,'numberOfTraps' :\
									 numberOfTraps, 'selection': [],
   						'radius' : radius, 'temperature': temperature,\
	 				 'timePerTrap': timePerTrap, 'pntsToFit': pntsToFit}
		
		
	def generateMultitrapCorrelations(self, recentData):   
		
		self.multiTrapResults ={'Tau': []}
		self.trajectories = self.arrangeData(recentData)
		self.xValues = DataStructures.waveGetCoordinates\
			(self.trajectories)[0,:self.multiTrapSetup['pntsToFit'],0]
		self.trajectories_corr = DataStructures.easyWave\
			(shape=self.trajectories.data.shape, x0=self.trajectories.x0,\
				 dx=self.trajectories.dx ,coordinateLabels=self.\
				 	trajectories.coordinateLabels, \
				 		dataLabels=self.trajectories.dataLabels, copy=True)
		self.trajectories_corr_fit = DataStructures.easyWave\
			(shape=self.trajectories.data.shape, x0=self.trajectories.x0,\
				 dx=self.trajectories.dx ,coordinateLabels=self.\
				 	trajectories.coordinateLabels, \
				 		dataLabels=self.trajectories.dataLabels, copy=True)
		for i in range(len(self.multiTrapSetup['selection'])):
			for j in range(self.multiTrapSetup['numberOfTraps']): 
				self.trajectories_corr.data[i,:-1,j] = \
						self.autoCorrelation(self.trajectories.data[i,:,j])
				taus, fitValues = M.Theory.exponentialFit\
					(self.xValues,self.trajectories_corr.data\
									[i,:self.multiTrapSetup['pntsToFit'],j],\
										 startValues = [0.0, 1,1e-3])   
				self.trajectories_corr_fit.data[i,:self.multiTrapSetup\
					['pntsToFit'],j] = M.Theory.exponential\
													(fitValues, self.xValues)			
				self.multiTrapResults['Tau'].append(taus)


	def autoCorrelation(self, array):
		"""A fast way to calculate the autoCorrelation of real-valued
		 data"""
		array_mean = array - P.mean(array)
		array_corr = N.fft.rfft(array_mean)
		array_corr = N.abs(array_corr)
		array_corr *= array_corr
		result = N.fft.irfft(array_corr).real\
										/N.fft.irfft(array_corr).real[0]   
		return result 
	
	def arrangeData(self, tempWave):
			#~ Cuts temp_Wave at the end that its numberOfSamples 
			#~ fits to an integer multiple of numberOfPeriods and constructs an array
			#~ with 3Dimensions ['periodNumber', 'trapNumber', 't']
			# take care, that the chanel name is ch0. ch_0 is also possible
		selection = []
		if ("ch0" in tempWave.dataLabels):
			selection.append(tempWave.dataLabels.index("ch0"))
		if ("ch1" in tempWave.dataLabels):
			selection.append(tempWave.dataLabels.index("ch1"))
		if ("ch2" in tempWave.dataLabels):
			selection.append(tempWave.dataLabels.index("ch2"))
		self.multiTrapSetup["selection"] = selection
		dx = self.multiTrapSetup['numberOfTraps']*self.multiTrapSetup['timePerTrap']
		
		tempWave.x0[0] = 0
		samplesPerTrap = N.round(self.multiTrapSetup['timePerTrap']\
																	 / tempWave.dx[0])
		samplesPerPeriod = self.multiTrapSetup['numberOfTraps'] \
																	* samplesPerTrap
			#~ 8 Punkte kommen aus dem konstanten Offset von 8us zwischen AOD SIGNAL und
			# Trajektorie bei 
		"""Die Wave faengt bei Punkt 8 an und wird auf ein Vielfache der Periode pntsPerPeriod gekuerzt"""

		dataToKill = N.round((tempWave.data.shape[1]-8) % \
					(self.multiTrapSetup["numberOfTraps"]*samplesPerTrap))
		tempWave2 = tempWave.data[:,8:tempWave.data.shape[1]-dataToKill]
		
		"""Die wave Information wird verfolstaendigt"""
		
		"""Zerstueckeln der Wave in Haeppchen zur Mittelwertbildung
   		shape = (a,b,c,d)
   		 mit a = 3 fuer x,y,z
				  b = wavepnts/9/20
	   		 c = numberOfTraps
				 d = pnts per Trap"""
		shape = (tempWave.data.shape[0],int(tempWave2.shape[1]/self.multiTrapSetup["numberOfTraps"]/samplesPerTrap),self.multiTrapSetup["numberOfTraps"],samplesPerTrap)
		tempWave2 = tempWave2.reshape(shape)

		""" Wie mit Mittelwertbildung machen"""
		value = samplesPerTrap/2
		tempData = tempWave2[:,:,:,value] 

		trajectories = M.DataStructures.easyWave(data=tempData,\
			x0=[0.0,0.0],dx=[dx,dx],coordinateLabels = \
						["t","#bead"],dataLabels = tempWave.dataLabels )
		return trajectories

	def chacoIt(self):
		from MicroscopyPython.Displays.Wave1dContainerWindow \
												import Wave1dContainerWindow 
		dx = self.trajectories.dx[0]										
		xValues = N.arange(start = 0, stop = self\
						.multiTrapSetup['pntsToFit']*dx ,step = dx)
		
		if (0 in self.multiTrapSetup['selection']):
		
			self.win0 = Wave1dContainerWindow((0,0),(900,900),"ch0")
			self.win0.setContainer(3,3)
			

			for i in range(self.multiTrapSetup['numberOfTraps']):
				self.win0.setDataLabels("time (s)", "normalized corr-data", i)
				self.win0.setData(xValues, self.trajectories_corr\
								.data[0,:self.multiTrapSetup['pntsToFit'],i])
				self.win0.addTrace("scatter", "red", [i,0])  
				self.win0.setData(self.xValues, self.trajectories_corr_fit\
								.data[0,:self.multiTrapSetup['pntsToFit'],i])
				self.win0.addTrace("line", "black",(i,1))
				self.win0.addTextToPlot(str(self.multiTrapResults['Tau']\
											[i]*1e3)[:4]+"ms", i, align = "ur")
				
		if (1 in self.multiTrapSetup['selection']):
			self.win1 = Wave1dContainerWindow((0,0),(900,900),"ch1")
			self.win1.setContainer(3,3)
			for i in range(self.multiTrapSetup['numberOfTraps']):
				self.win1.setDataLabels("time (s)", "normalized corr-data", i)
				self.win1.setData(xValues, self.trajectories_corr\
								.data[0,:self.multiTrapSetup['pntsToFit'],i])
				self.win1.addTrace("scatter", "red", [i,0])
				self.win1.setData(self.xValues, self.trajectories_corr_fit\
								.data[0,:self.multiTrapSetup['pntsToFit'],i])
				self.win1.addTrace("line", "black",(i,1))
				self.win1.addTextToPlot(str(self.multiTrapResults['Tau']\
											[9+i]*1e3)[:4]+"ms", i, align = "ur")

		if (2 in self.multiTrapSetup['selection']):		
			self.win2 = Wave1dContainerWindow((0,0),(900,900),"ch2")
			self.win2.setContainer(3,3)
			for i in range(self.multiTrapSetup['numberOfTraps']):
				self.win2.setDataLabels("time (s)", "normalized corr-data", i)
				self.win2.setData(xValues, self.trajectories_corr\
								.data[0,:self.multiTrapSetup['pntsToFit'],i])
				self.win2.addTrace("scatter", "red", [i,0])  
				self.win2.setData(self.xValues, self.trajectories_corr_fit\
								.data[0,:self.multiTrapSetup['pntsToFit'],i])
				self.win2.addTrace("line", "black",(i,1))
				self.win2.addTextToPlot(str(self.multiTrapResults['Tau']\
										[18+i]*1e3)[:4]+"ms", i, align = "ur")
		
	def chacoUpdateIt(self):
		
		if (0 in self.multiTrapSetup['selection']):
			for i in range(self.multiTrapSetup['numberOfTraps']):
				self.win0.fastDataUpdate(self.trajectories_corr.data[0,\
					:self.multiTrapSetup['pntsToFit'],i], "scatter", [i,0])
				self.win0.fastDataUpdate(self.trajectories_corr_fit.data[0,\
						:self.multiTrapSetup['pntsToFit'],i], "line", [i,1])
				help = self.win0.subContainerList[i].components[0].overlays[0]
				help.text = str(self.multiTrapResults['Tau']\
							[i]*1e3)[:4]+"ms"
		
		if (1 in self.multiTrapSetup['selection']):
			for i in range(self.multiTrapSetup['numberOfTraps']):
				self.win1.fastDataUpdate(self.trajectories_corr.data[1,\
					:self.multiTrapSetup['pntsToFit'],i], "scatter", [i,0])
				self.win1.fastDataUpdate(self.trajectories_corr_fit.data[1,\
						:self.multiTrapSetup['pntsToFit'],i], "line", [i,1])
				help = self.win1.subContainerList[i].components[0].overlays[0]
				help.text = str(self.multiTrapResults['Tau']\
							[i+9]*1e3)[:4]+"ms"
		
		if (2 in self.multiTrapSetup['selection']):
			for i in range(self.multiTrapSetup['numberOfTraps']):
				self.win2.fastDataUpdate(self.trajectories_corr.data[2,\
					:self.multiTrapSetup['pntsToFit'],i], "scatter", [i,0])
				self.win2.fastDataUpdate(self.trajectories_corr_fit.data[2,\
						:self.multiTrapSetup['pntsToFit'],i], "line", [i,1])
				help = self.win2.subContainerList[i].components[0].overlays[0]
				help.text = str(self.multiTrapResults['Tau']\
							[i+18]*1e3)[:4]+"ms"
				
	def showACs(self):
		from MicroscopyPython.Displays.Wave1dContainerWindow \
												import Wave1dContainerWindow 
		
		dataTau = N.array(self.multiTrapResults["Tau"])
		nubs = len(self.multiTrapSetup['selection'])	
		try: 
			self.win4
			
			for i in range(nubs):
				if(i==0):
					self.win4.fastDataUpdate(dataTau[:9], "scatter", [i,0])
				if(i==1):
					self.win4.fastDataUpdate(dataTau[9:18], "scatter", [i,0])			
				if(i==2):
					self.win4.fastDataUpdate(dataTau[18:27], "scatter", [i,0])
		except:	
			self.win4 = Wave1dContainerWindow((80,0),(300,300*nubs),"AC's")
			self.win4.setContainer(nubs,1)
			xValues = N.arange(start = 1, stop = self\
					.multiTrapSetup['numberOfTraps']+1 ,step = 1)
			for i in range(nubs):
				if(i == 0):
					self.win4.setData(xValues, dataTau[:self\
					.multiTrapSetup['numberOfTraps']])
					self.win4.addTrace("scatter", "red", [i,0])
				if(i==1):
					self.win4.setData(xValues, dataTau[self\
					.multiTrapSetup['numberOfTraps']:2*self\
					.multiTrapSetup['numberOfTraps']])
					self.win4.addTrace("scatter", "red", [i,0])
				if(i==2):
					self.win4.setData(xValues, dataTau[2*self\
					.multiTrapSetup['numberOfTraps']:3*self\
					.multiTrapSetup['numberOfTraps']])
					self.win4.addTrace("scatter", "red", [i,0])
