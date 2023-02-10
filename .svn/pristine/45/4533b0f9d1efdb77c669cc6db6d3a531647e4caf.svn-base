'''
Created on 15.02.2013

@author: Matze
'''
from MicroscopyPython import Geometry as Geo
from MicroscopyPython import Core
from MicroscopyPython import NIDAQmx
import numpy as N
from MicroscopyPython import Definitions as Defs
import copy
from MicroscopyPython.DataStructures.HDF5ScopeLikeData import HDF5ScopeLikeData
from MicroscopyPython.Displays.VTKWindows import VTK1dWindow
import MicroscopyPython as M
from Theory import Math

class NIDAQmxPositioner():
	def __init__(self, settings, scopeManager = None, cameraManager = None, \
		dummyMode = False, scopeWindows = False):
		
		self.settings = settings
		self.definitions = settings.definitions
		self.scopeManager = scopeManager
		self.cameraManager = cameraManager

		self.tasks = []
		self.sampleRates = []
		self.numberOfSamples = []
		self.numberOfChannels = []
		self.channelLabels = []
		self.scopeWindows = []
		
#		self.todoOften = [ \
#			'updateScopeWindows']
		
#		self.todoItems = { \
#			'updateScopeWindows' : [self._updateScopeWindows, False]}
		
		for dev, i in zip(settings.devices, range(len(settings.devices))):
			nameSuffix = str(dev)
			self.channels = []
			channelLabels = []
			ranges = None
			nChan = 0
			
			for pos, j in zip(settings.channels[i], range(len(settings.channels[i]))):
				for ch in pos:
					nameSuffix += '_' + str(ch) 
					self.channels.append(ch)
				try:
					ranges = N.concatenate((ranges, settings.voltageRanges[i][j]), axis = 1)
				except:
					ranges = settings.voltageRanges[i][j]
				nChan += len(pos)
				for k in range(len(settings.channels[i][j])):
					channelLabels.append(settings.channelLabels[i][j][k])
					
			self.numberOfChannels.append(nChan)
			self.channelLabels.append(channelLabels)
			
			win = scopeWindows
			if scopeWindows:
				win = VTK1dWindow(self.numberOfChannels[i], xlabel = 't(s)', \
					ylabels = channelLabels, size = (500, self.numberOfChannels[i] * 200))
				win.SetTitle('NIDAQ device' + str(settings.devices[i]))
				
			self.scopeWindows.append(win)
			self.showScopeWindows(False)
			
			if dummyMode:
				self.tasks.append(NIDAQmx.DummyTask('DummyOutPut' + nameSuffix, \
					channels = self.channels, sampleRate = settings.maxSampleRates[i]))
			else:
				self.tasks.append(NIDAQmx.NIDAQmxOutputTask( \
					'NIDAQmxPositioner' + nameSuffix, dev, tuple(self.channels), \
					N.asarray(ranges).T, settings.maxSampleRates[i], 100, finite = False, \
					scopeWindow = self.scopeWindows[i]))

			self.sampleRates.append(self.tasks[i].getSampleRate())
			self.numberOfSamples.append(100)

		if scopeManager:
			self.setReferenceClock(scopeManager.scopeInput)
		
#		if scopeWindows:
#			self.switchOnTodoItems('updateScopeWindows', True)
			
		# set trigger of all devices to start of last device
		
		if not dummyMode:
			for t in self.tasks[:-1]:
				t.synchronize(settings.devices[-1], 'output')
		
		self.traps = []
		
		self.showMarkers = False
		self.trapDragging = False
		self.activeTrap = 0
		self.setMultiplexing()
		
		self.setMouseWheelStepSize()

		Core.atExit(self.close)

	def showScopeWindows(self, show = True):
		for win in self.scopeWindows:
			win.Show(show)

	def setMultiplexing(self, trapMultiplexing = True):
		"""	Sets the multiplexing mode, i.e. the way differnet traps at the same
			output channels are put together.
			
			when trapMultiplexing = True, different traps are concatenated consecutively,
			i.e. (x0 t1, x1 t1, ...., xn t1, x0 t2, ....).
			
			when trapMultipelxing = False (timeMultiplexing), traps are concatenated
			block wise, where the length of every block is categorized by the traps
			StayTime and the sampleRate of the device.
			This mode is especially usefull for slowly changeing traps (e.g. a
			"line trap" with f = 1Hz) together with one or more point traps, i.e.
			(x0 t1, x1 t1, x0 t2, x1 t2, x2 t1, x3 t1, x2 t2, x3 t2, ...)"""
			
		self.trapMultiplexing = trapMultiplexing

	def updateScopeWindows(self):
		self._updateScopeWindows()

	def _updateScopeWindows(self):
		for win in self.scopeWindows:
			win.render()

	def _setTimimg(self, taskNr, sampleRate, numberOfSamples, finite = False):
		""" Sets the timing of the output task. Method is not intended
		to be used by the user. It is only used when new data is set for
		output. Maybe one can reconsider this."""
		
		self.tasks[taskNr].setTiming(sampleRate, numberOfSamples, finite)
		self.numberOfSamples[taskNr] = numberOfSamples
		self.sampleRates[taskNr] = self.task[taskNr].getSampleRate()
		
	def generatePositions(self):
		for t in self.traps:
			if t[0].getEffectiveSampleRate() > self.settings.maxSampleRates[ \
				self.settings.devices.index(t[1])]:
				Core.warning('NIDAQmxPositioner: effectiveSampleRate higher than \
					maximum sampleRate of NIDAQ device. \
				\
				Interrupted operation.')
				return None
		
		# Sort traps by device and channels (pos)
		## perhaps one can replace this with a method that places a new trap
		## via self.add() already at the correct position.
		
		self.trapsData = []
		for i in range(len(self.settings.devices)):
			for j in range(len(self.settings.channels[i])):
				for t in self.traps:
					if t[1] == self.settings.devices[i] and t[2] == j:
						self.trapsData.append(t)
			
		self.positions = []
		self.devPos = []
		
		for t, i in zip(self.trapsData, range(len(self.trapsData))):
			chPos = []		
			
			# generate data for every trap
			kwargs = t[0].parameters
			kwargs['sampleRate'] = self.sampleRates[self.settings.devices.index(t[1])]
			self.positions.append(self._generatePositions(t[0]._type, **kwargs))
			
			# only take neccessary channels
			
			chDict = {'x' : 0, 'y' : 1, 'z' : 2, 'I' : 3}
			ch = self.settings.channelLabels[self.settings.devices.index(t[1])][t[2]]
			for c in ch:
				chPos.append(self.positions[i][chDict[c]])
			self.devPos.append([chPos, t[1], t[2]])

		######### TRAP MULTIPLEXING
		
		# test for different traps at same device/channels.
		self.devPos2 = []
		temp = []
		tmp = []
		#tmp = N.asarray([False])
		ch = -1
		dev = -1
		if self.trapMultiplexing:
			for t in self.devPos:
				if not t[2] == ch and not ch == -1 or t[2] == ch and not t[1] == dev and not dev == -1:
					# traps at different channels	AND NOT		inital state	OR
					# traps at different devices	AND NOT		initial state
					self.devPos2.append([N.asarray(temp), dev, ch])
					temp = t[0]
				elif N.asarray(temp).shape[0] > 0:
					temp = N.concatenate((temp, t[0]), axis = 1)
				else:
					temp = t[0]
				ch = t[2]
				dev = t[1]
			self.devPos2.append([N.asarray(temp), dev, ch])
		else:
			for i in range(len(self.trapsData)):
				t = self.devPos[i]
				if not t[2] == ch and not ch == -1 or t[2] == ch and not t[1] == dev and not dev == -1:
					# traps at different channels	AND NOT		inital state	OR
					# traps at different devices	AND NOT		initial state
					self._timeMultiplexPositions(tmp, self.devPos[i - 1], dev, ch)
					tmp = [[t[0], self.trapsData[i][0].parameters['StayTime']]]
					if i == len(self.devPos) - 1:	# last element
						self.devPos2.append([N.asarray(tmp[0][0]), t[1], t[2]])
				elif N.asarray(tmp).shape[0] > 0:				
					tmp.append([t[0], self.trapsData[i][0].parameters['StayTime']])
					if i == len(self.devPos) - 1:	# last element
						self._timeMultiplexPositions(tmp, t, dev, ch)
				else:
					tmp = [[t[0], self.trapsData[i][0].parameters['StayTime']]]
					if i == len(self.devPos) - 1:	# last element
						self.devPos2.append([N.asarray(tmp[0][0]), t[1], t[2]])
				ch = t[2]
				dev = t[1]

		# redimension data from number of traps to number of devices.
		data = []
		for dev in self.settings.devices:
			d = []
			for i in N.arange(N.size(self.devPos2) / 3):
				if self.devPos2[i][1] == dev:
					d.append((self.devPos2[i][0]))
			data.append(d)
		
		# data has dimensions (number of devices, number of positions at device)
		return data

	def _generatePositions(self, _type, **kwargs):
		types = {'pointTrap' : lambda : self.generatePointTrap(**kwargs), \
			'lineTrap' : lambda : self.generateLineTrap(**kwargs), \
			'circTrap' : lambda : self.generateCircTrap(**kwargs), \
			'meanderTrap' : lambda : self.generateMeanderTrap(**kwargs)}
		tmp = types[_type]()
		
		if kwargs['Repeats'] > 1:
			shape = tmp.shape
			tmp = tmp.repeat(kwargs['Repeats'], axis = 0)
			tmp = tmp.reshape((shape[0], -1))
		
		return tmp
	
	def _timeMultiplexPositions(self, tmp, t, dev, ch):
		if len(tmp) > 1:
			nBlocks = []
			for j in tmp:
				j[0] = N.asarray(j[0])
				nPoints = self.sampleRates[ \
					self.settings.devices.index(t[1])] * j[1]
				shape = j[0].shape
				j[0] = j[0].reshape((shape[0], -1, nPoints))
				nBlocks.append(j[0].shape[1])
			k = Math.kgV(nBlocks)
			for j in tmp:
				j[0] = j[0].repeat(k / j[0].shape[1], axis = 1)
			while len(tmp) > 1:
				tmp[0][0] = N.concatenate((tmp[0][0], tmp.pop(1)[0]), axis = 2)
			tmp[0][0] = tmp[0][0].reshape((tmp[0][0].shape[0], -1))
			
		self.devPos2.append([N.asarray(tmp[0][0]), dev, ch])
	
	def setData(self, positions):
		if not positions:
			return
		sets = self.settings
		mapping = self.settings.positionsToVoltageMapping
		positions = N.asarray(self._checkPositions(positions))
		self.data = positions.copy()
		tmp = []

		for i in range(len(sets.devices)):
			for j in range(N.asarray(self.settings.channels[i]).shape[0]):
				self.data[i][j] = N.dot(mapping[i][j], (positions[i][j] + \
					N.array(sets.positionsOffset[i][j]))) + N.array(sets.voltageOffset[i][j])
			
				lowMask = (self.data[i][j] < N.array(sets.voltageRanges[i][j][0])[:, N.newaxis]).any()
				highMask = (self.data[i][j] > N.array(sets.voltageRanges[i][j][1])[:, N.newaxis]).any()
				
				if (lowMask or highMask):
					Core.warning('NIDAQmxPositioner: Warning, range exceeded.')
					
				self.data[i][j] = self.data[i][j].clip( \
					N.array(sets.voltageRanges[i][j][0])[:, N.newaxis], \
					N.array(sets.voltageRanges[i][j][1])[:, N.newaxis])
			
			self.data[i] = N.asarray(self.data[i])
			temp = self.data[i][0].copy()
			for j in range(len(sets.channels[i]))[1:]:
				temp = N.concatenate((temp, self.data[i][j]), axis = 0)
			tmp.append(temp)
		
		self.data = N.asarray(tmp)
			#self.data[i] = temp.copy()
			
		self._setData()
	
	def _setData(self):
		for t in self.tasks:
			t.stop()
			t.setData(self.data[self.tasks.index(t)])
		if N.asarray(self.scopeWindows).any():
			for w, i in zip(self.scopeWindows, range(len(self.scopeWindows))):
				w.setXRange((0, self.data[i].shape[1] / self.sampleRates[i]))
				w.render()

	def _checkPositions(self, positions):
		if not positions:
			Core.warning('NIDAQmxPositioner: no data to assign.')
			return None
		
		# Check if there is at least one dataset for every channel to assign
		pos = copy.deepcopy(positions)
		
		for i in range(N.size(self.settings.devices)):
			if N.size(pos[i]) == 0: # no data for whole device
				temp = []
				for j in range(N.asarray(self.settings.channels[i]).shape[0]):
					temp.append(N.zeros(N.size(self.settings.channels[i][j]))[:, N.newaxis])
				pos[i] = temp
			else: # at least some data -> check every channel
				try:
					for j in range(N.asarray(self.settings.channels[i]).shape[0]):
						if N.size(pos[i][j]) == 0:
							pos[i][j] = N.zeros(N.size( \
								self.settings.channels[i][j]))[:, N.newaxis]
				except:
					a = []
					for _ in self.traps:
						if not _[2] in a and _[1] == self.settings.devices[i]:
							a.append(_[2])
							
					for _ in range(N.asarray(self.settings.channels[i]).shape[0]):
						if not _ in a:
							pos[i].insert(_, N.zeros(N.size( \
								self.settings.channels[i][_]))[:, N.newaxis])
		
		# Check for same number of points at every channel of one device.
		#self.test = copy.deepcopy(pos)
		
		for i in range(N.size(self.settings.devices)):
			nPoints = []
			for j in range(N.asarray(self.settings.channels[i]).shape[0]):
				nPoints.append(pos[i][j].shape[1])
			k = Math.kgV(nPoints)
			for j in range(N.asarray(self.settings.channels[i]).shape[0]):
				pos[i][j] = pos[i][j].repeat(k / nPoints[j], axis = 1)

		return pos

	def savePositions(self, positions, filename):
		positions = N.asarray(self._checkPositions(positions))

		self.streamFile = M.getApp().openCheckOverwrite(filename + '.h5', \
			mode = 'w', force = False, returnClass = HDF5ScopeLikeData, \
			nChannels = self.numberOfChannels[0], dtype = positions[0][0].dtype)
		if self.streamFile:
			name = self.streamFile.name
		
		for i in N.arange(len(self.settings.devices)):
			temp = positions[i][0].copy()
			for j in range(len(self.settings.channels[i]))[1:]:
				temp = N.concatenate((temp, positions[i][j]), axis = 0)
			positions[i] = temp.copy()
		
			if i > 0:
				self.streamFile.createDataSet('data' + str(i), positions[i].dtype, \
					(positions[i].shape[0], 0))
					
			self.streamFile.setMetaData('sampleRate', self.sampleRates[i], index = i)
			self.streamFile.setMetaData('x0', 0, index = i)
			self.streamFile.setMetaData('dataLabels', \
				N.asarray(self.settings.channelLabels[i]).flatten(), index = i)
		
			self.streamFile.appendData(positions[i], index = i)

		self.streamFile.close()

	def clearTasks(self):
		for t in self.tasks:
			t.clear()

	def stopTasks(self):
		for t in self.tasks:
			t.stop()
			t.taskControl(Defs.NIDAQ.DAQmx_Val_Task_Unreserve)
	
	def setReferenceClock(self, referenceTask):
		self.stopTasks()
		
		if hasattr(self.scopeManager.definitions, 'masterTimebaseCapability'):
			for t in self.tasks:
				t.setReferenceClockSource(referenceTask.getMasterTimebaseSource())
				t.setReferenceClockRate(referenceTask.getMasterTimebaseRate())

	def generateCircTrap(self, Center = (0, 0, 0), Dx = 10e-6, Dy = 10e-6, \
		Frequency = 100, Phi = 0, dx = 100e-9, LaserPower = 100e-3, \
		LaserPowerShape = 'constant', LaserPowerWidth = 1e-6, **kwargs):
		
		a = Dx / 2
		b = Dy / 2
		c = (a - b) / (a + b)
		u = N.pi * (a + b) * (1 + 3 * c**2 / (10 + N.sqrt(4 - 3 * c**2)))	# See http://de.wikipedia.org/wiki/Ellipse#Umfang
		
		nRepeats = N.round((kwargs['sampleRate'] / Frequency) / (2 * u / dx))
		angle = Geo.linearSpacedPointsOnLine(0, 2 * N.pi, u / dx)[0]
		xCoords = Dx / 2 * N.cos(angle)
		yCoords = Dy / 2 * N.sin(angle)
		zCoords = N.zeros_like(angle)
		coords = N.matrix(N.vstack((xCoords, yCoords, zCoords)))
		
		if nRepeats > 0:
			coords = N.repeat(coords, nRepeats, axis = 1)
		else:
			Core.info('generateLineTrap: dx too small, take sampleRate of device instead')
			
		coords = Geo.rotate(coords, 0, 0, Phi / 180. * N.pi)
		coords = Geo.shift(coords, Geo.vector(Center))
		
		if not LaserPowerShape == 'constant':
			Core.warning('NIDAQmxPositioner: LaserPowerShape not supported. Using constant.')
		
		intensity = LaserPower * N.ones(coords.shape[1])
		
		return N.vstack((coords, intensity))		

	def generateMeanderTrap(self, Center = (0,0,0), Dx = 10e-6, Dy = 10e-6, 
			dx = 0.1e-6, dy = 0.1e-6, Frequency = 100, Phi = 0, Repeats = 1, \
			StayTime = 20e-6, LaserPower = 100e-3, LaserPowerShape = 'constant', \
			LaserPowerWidth = 1e-6, **kwargs):
		
		nRepeats = N.round((kwargs['sampleRate'] / Frequency) / (Dy / dy))
		n = N.int(N.round(Dx / dx))
		m = N.int(N.round(Dy / dy))
		meander = Geo.gridNxM(n, m, dx, dy)
		
		if nRepeats > 0:
			meander = N.repeat(meander, nRepeats, axis = 1)
		else:
			Core.info('generateMeanderTrap: dx too small, take sampleRate of device instead')
		
		meander = Geo.rotate(meander, 0, 0, Phi/ 180.0 * N.pi)
		meander = Geo.shift(meander, Geo.vector(Center))
		
		#if LaserPowerShape == 'constant':
		intensity = LaserPower * N.ones(meander.shape[1])
		
		return N.vstack((meander, intensity))

	def generateLineTrap(self, Center = (0, 0, 0), Length = 10e-6, Frequency = 100, \
			Phi = 0, dx = 100e-9, LaserPower = 100e-3, LaserPowerShape = 'constant', \
			LaserPowerWidth = 1e-6, **kwargs):
		"""phi in degrees, not radians"""
		
		#Maybe it's better taking only length and frequency to calculate number of points.
		#Taking dx leads to some problems when using time multiplexing mode.
		
		nRepeats = N.round((kwargs['sampleRate'] / Frequency) / (2 * Length / dx))
		lin = Geo.linearSpacedPointsOnLine(-Length / 2, Length / 2, Length / dx)
		lin[1:] = 0
		
		if nRepeats > 0:
			lin = N.repeat(lin, nRepeats, axis = 1)
		else:
			Core.info('generateLineTrap: dx too small, take sampleRate of device instead')
		_x = lin[0]
		lin = Geo.concatenate(((lin, lin[:, -1::-1])))
		lin = Geo.rotate(lin, 0, 0, Phi/ 180.0 * N.pi)
		lin = Geo.shift(lin, Geo.vector(Center))
		
		#if intensityModulation == 'constant':
		if LaserPowerShape == 'constant':
			intensity = LaserPower * N.ones(lin.shape[1])
		#elif intensityModulation == 'Gauss':
		elif LaserPowerShape == 'Gauss':
			intensity = LaserPower * N.exp(- _x**2 / (2 * LaserPowerWidth)**2)
			if hasattr(self.settings, 'intensityShift'):
				# this works at least for PFM-EMBL (LAB B3) Galvos.
				x0 = self.settings.intensityShift * Frequency * lin.shape[1] / 180
				intensity = N.roll(intensity, N.int(x0))
			intensity = Geo.concatenate(((intensity, intensity[-1::-1])))
		
		return N.vstack((lin, intensity))

	def generatePointTrap(self, Center = (0, 0, 0), StayTime = 20e-6, LaserPower = 100e-3, **kwargs):
		nPoints = N.int(N.round(StayTime * kwargs['sampleRate']))
		
		p = Geo.gridNxN(1, 0, meander = False)
		p = Geo.shift(p, Geo.vector(Center))
		p = N.repeat(p, N.round(nPoints), axis = 1)		
		
		# perhaps implement an intensityModulation similar to lineTrap case to get a blinking trap.
		intensity = LaserPower * N.ones(p.shape[1])
		
		return N.vstack((p, intensity))
		
	def __del__(self):
		"""Destructor.
		
		Calls self.close()."""
		self.close()
		
	def open(self):
		"""Open the device.
		
		Updates slider ranges of control window and sets self.opened to
		True"""
		self.opened = True
	
	def close(self):
		#self.stopTrajectory()
		self.clearTasks()
		self.opened = False
		self.stopChangeTrapByDrag()
		self.stopChangeTrapByMouseWheel()
		self.deactivateSelectTrapByCtrlLeftDown()
	
	# delete index?
	def addTrap(self, _type = 'pointTrap', index = 0, device = 2, pos = 0, **kwargs):
		""" @param index: number of trap in self.traps
			@type index: int
			@param dev: Device in settings.devices the trap should
			be assigned to.
			@type dev: int
			
			@param pos: index of positioner at device. See Settings.
			@type pos: int
		"""
		self.traps.append((Trap(_type, index, **kwargs), device, pos))
	
	def changeTrap(self, index = None, **kwargs):
		""" Change properties of a trap. Afterwards, self.updateData has to be called.
		
		@param index: index of trap in self.traps
		@type index: int
		@param kwargs: allowed kwargs for trap type. See Trap class for further details."""

		if not index:
			index = self.activeTrap
			
		for arg in kwargs:
			# onyl x- and y- value given for center.
			if arg == 'Center' and len(kwargs[arg]) == 2:
				c = [p for p in kwargs[arg]]
				c.append(0.)
				kwargs[arg] = c
			self.traps[index][0].parameters[arg] = kwargs[arg]
			
	def _changeTrap(self, **kwargs):
		""" Meant to be placed in todo-lists of cameraWindow."""
		self.changeTrap(**kwargs)
		self.updateData()
	
	def removeTrap(self, index):
		""" Remove a trap.
		
		@param index: index of trap in self.traps
		@type index: int"""
		
		self.traps.pop(index)
		
	def addTrapByClick(self, _type = 'pointTrap', index = 0, device = 2, pos = 0, **kwargs):
		if not self.cameraManager:
			Core.warning('NIDAQmxPositioner: no cameraManager assigned')
			return
		
		trapDragging = self.trapDragging
		self.stopChangeTrapByDrag()
		
		self.cameraManager.cameraWindow.appendToTodoOnLeftDown( \
			lambda clickPos : self._addTrapByClick(clickPos, trapDragging, \
			_type = 'pointTrap', index = 0, device = 2, pos = 0, **kwargs))
	
	def _addTrapByClick(self, clickPos, trapDragging, _type = 'pointTrap', \
			index = 0, device = 2, pos = 0, **kwargs):
		clickPos = self.cameraManager.camera.wxIndicesToCoordinates(clickPos)
		settings = kwargs
		if settings.has_key('Center'):
			settings['Center'] = (clickPos[0], clickPos[1], settings['Center'][2])
		else:
			settings['Center'] = (clickPos[0], clickPos[1], 0)

		if self.trapControlWindow:
			nb = self.trapControlWindow._getSelectedNotebook()
			self.trapControlWindow._onNewTrap(nb, _type, **settings)
		else:
			self.traps.append((Trap(_type, index, **settings), device, pos))

		if trapDragging:
			self.changeTrapByDrag()
	
	def setMouseWheelStepSize(self, phi = 1):
		self.mouseWheelStepSize = phi
	
	def changeTrapByMouseWheel(self):
		
		index = self.activeTrap
		self.stopChangeTrapByMouseWheel()
		if self.traps[index][0]._type == 'lineTrap':
			#alpha = self.traps[index][0].parameters['Phi']
			self.cameraManager.cameraWindow.appendToTodoOnCtrlWheel( \
				lambda rotation, clickPos : self._changeTrap( \
				Phi = self.traps[index][0].parameters['Phi'] + \
					N.sign(rotation) * self.mouseWheelStepSize, rotation = rotation,
					clickPos = clickPos))
	
	def stopChangeTrapByMouseWheel(self):
		self.cameraManager.cameraWindow.clearTodoOnCtrlWheel()
	
	def changeTrapByDrag(self, index = None):
		if not index:
			index = self.activeTrap
		self.stopChangeTrapByDrag()
		self.trapDragging = True
		self.cameraManager.cameraWindow.appendToTodoOnDrag( \
			lambda clickPos : self._changeTrap(clickPos = clickPos, \
			Center = self.cameraManager.camera.wxIndicesToCoordinates(clickPos)))

	def stopChangeTrapByDrag(self):
		self.cameraManager.cameraWindow.clearTodoOnDrag()
		self.trapDragging = False
	
	def _selectTrapByCtrlLeftDown(self, clickPos):
		"""Meant to be placed in todoOnCtrlLeftDown of camera window.
		Use activateSelectTrapByCtrlLeftDown() instead."""
		
		clickPos = self.cameraManager.camera.wxIndicesToCoordinates(clickPos)
		dist = []
		
		for t, i in zip(self.traps, range(len(self.traps))):
			ch = self.settings.channelLabels[self.settings.devices.index(t[1])][t[2]]
			if 'x' in ch and 'y' in ch:
				pos = t[0].parameters['Center'][:2]
				dist.append((N.sqrt( (pos[0] - clickPos[0])**2 + \
					(pos[1] - clickPos[1])**2 ), i))
			
		dist.sort()
		self.activeTrap = dist[0][1]
		
		if self.trapControlWindow:
			t = self.trapControlWindow
			t.liveTrap = [t.liveTrap[0], self.activeTrap]
			self.trapControlWindow.liveTraps[t.liveTrap[0]] = self.activeTrap
			t._liveTrapButtons[t.liveTrap[0]][self.activeTrap].SetValue(True)
			t.settingsWindow.setTextCtrls(t.trapSets[t.liveTrap[0]][t.liveTrap[1]][0])
			t.settingsWindow.setSliderRanges()
			t.settingsWindow.setSliders()
			
		self.activateSelectTrapByCtrlLeftDown()
		self.changeTrapByDrag()
		self.changeTrapByMouseWheel()
	
	def activateSelectTrapByCtrlLeftDown(self):
		"""Also activates changeTrapByDrag() and changeTrapByMouseWheel()."""
		
		if not self.cameraManager:
			Core.warning('NIDAQmxPositioner: no cameraManager assigned')
			return
		
		self.cameraManager.cameraWindow.appendToTodoOnCtrlLeftDown( \
			self._selectTrapByCtrlLeftDown)
			
	def deactivateSelectTrapByCtrlLeftDown(self):
		self.cameraManager.cameraWindow.win.todoOnCtrlLeftDown = []
		
	def showTrapMarkers(self):
		""" Shows a marker for every trap in self.traps if it is passed thru the NIDAQ device
		at least with x and y coordinates. See settings.channelLabels.
		
		Traps at different devices are shown in different colors.
		
		Point traps are displayed as crosses, line traps as lines.		
		"""
		
		# Maybe add a color oppacity to indicate an intensity if present.
		
		if not self.cameraManager:
			Core.warning('NIDAQmxPositioner: no cameraManager assigned')
			return
		
		colorDict = {0 : (1, 0, 0), 1 : (0, 1, 0), 2 : (0, 0, 1)}
			
		for t, i in zip(self.traps, range(len(self.traps))):
			color = colorDict[self.settings.devices.index(t[1])]
			ch = self.settings.channelLabels[self.settings.devices.index(t[1])][t[2]]
			if 'x' in ch and 'y' in ch:
				if t[0]._type == 'pointTrap':
					coords = N.asarray(t[0].parameters['Center'][:2]).reshape(2,1)
					self.cameraManager.cameraWindow.generateCross( \
						self.cameraManager.camera.coordinatesToVtkIndices( \
						coords), 10, "Trap_" + str(i), color)

				elif t[0]._type == 'lineTrap':
					length = t[0].parameters['Length']
					phi = t[0].parameters['Phi'] / 180. * N.pi
					center = t[0].parameters['Center']
					coords = Geo.linearSpacedPointsOnLine(-length/2, length/2, 2)
					coords[1:] = 0
					coords = Geo.rotate(coords, 0, 0, phi)
					coords = Geo.shift(coords, Geo.vector(center))[:2]
					self.cameraManager.cameraWindow.generateLine( \
						self.cameraManager.camera.coordinatesToVtkIndices( \
						coords), "Trap_" + str(i), color)
				
				elif t[0]._type == 'circTrap':
					angle = Geo.linearSpacedPointsOnLine(0, 2 * N.pi, 100)[0]
					xCoords = t[0].parameters['Dx'] / 2 * N.cos(angle)
					yCoords = t[0].parameters['Dy'] / 2 * N.sin(angle)
					zCoords = N.zeros_like(angle)
					
					coords = N.matrix(N.vstack((xCoords, yCoords, zCoords)))
					coords = Geo.rotate(coords, 0, 0, t[0].parameters['Phi'] / 180. * N.pi)
					coords = Geo.shift(coords, Geo.vector(t[0].parameters['Center']))[:2]
					
					self.cameraManager.cameraWindow.generateLine( \
						self.cameraManager.camera.coordinatesToVtkIndices( \
						coords), "Trap_" + str(i), color)		
		
		self.showMarkers = True
	
	def markActiveTrap(self):
		pass
	
	def hideTrapMarkers(self):
		if not self.cameraManager:
			Core.warning('NIDAQmxPositioner: no cameraManager assigned')
			return
			
		for item in self.cameraManager.cameraWindow.lines.keys():
			if 'Trap' in item:
				self.cameraManager.cameraWindow.showLine(item, False)
				self.cameraManager.cameraWindow.lines.pop(item)
		
		self.showMarkers = False
	
	def updateData(self):
		self.setData(self.generatePositions())
		
		for i in range(len(self.settings.devices)):
			self.sampleRates[i] = self.tasks[i].sampleRate
			self.numberOfSamples[i] = self.tasks[i].numberOfSamples
		
		if self.showMarkers:
			self.showTrapMarkers()
		if self.trapControlWindow:
			t = self.trapControlWindow
			for i in range(len(self.traps)):
				# Does not take care if the trap order has changed!
				t.trapSets[t.liveTrap[0]][i][0] = self.traps[i][0]
			t._updateTrapParameterTexts(t.liveTrap[0], t.liveTrap[1])
			if not t.settingsWindow.thumbTrack:
				t.settingsWindow.setTextCtrls(t.trapSets[t.liveTrap[0]][t.liveTrap[1]][0])
				t.settingsWindow.setSliders()
		
	def getOptimalScopeTimings(self):
		""" Prints the optimal timings for scopeManager, i.e. sampleRate,
			numberOFSamples and timeToDisplay in order to get a standing input signal.
			
			Output is a list of dictionaries for every device"""
		out = []
		for t in self.tasks:
			sampleRate = self.sampleRates[self.tasks.index(t)]
			numberOfSamples = t.data.shape[1]
			timeToDisplay = numberOfSamples / sampleRate
			out.append({'sampleRate' : sampleRate, 'numberOfSamples' : numberOfSamples, \
				'timeToDisplay' : timeToDisplay})
		
		return out
	def startOutputAndStream(self, fileName, mTime, streamToWave = False, \
		postProcessing = lambda : None):
		"""Starts streaming synchronously with data output."""
		
		outTask = self.tasks[0]
		self.scopeManager.synchronizedStream(fileName, mTime, \
			outTask.device, streamToWave = streamToWave, \
			postProcessing = postProcessing)
		self.scopeManager.todoOnce.append(lambda : self._setData())
	
class Trap:
	
	# Idee: ordner jeder Trap auch ein device + channel zu. Macht Code obne evtl. einfacher.
	
	def __init__(self, _type, index, **kwargs):
		types = {'pointTrap' : lambda : self.pointTrap(index, **kwargs), \
				'lineTrap' : lambda : self.lineTrap(index, **kwargs), \
				'circTrap' : lambda : self.circTrap(index, **kwargs), \
				'meanderTrap' : lambda : self.meanderTrap(index, **kwargs)}
		types[_type]()
	
	def meanderTrap(self, index, Center = (0,0,0), Dx = 10e-6, Dy = 10e-6, 
			dx = 0.1e-6, dy = 0.1e-6, Frequency = 100, Phi = 0, Repeats = 1, \
			StayTime = 20e-6, LaserPower = 100e-3, LaserPowerShape = 'constant', \
			LaserPowerWidth = 1e-6, **kwargs):
		""" Allowed parameters for intensityModulation: 'constant'.
			See also NIDAQmxPositioner.generatemeanderTrap()."""
			
		self._type = 'meanderTrap'
		self.parameters = \
			{'index' : index,
			'Center' : Center, \
			'Dx' : Dx, \
			'Dy' : Dy, \
			'dx' : dx, \
			'dy' : dy, \
			'Frequency' : Frequency, \
			'Phi' : Phi, \
			'Repeats' : Repeats, \
			'StayTime' : StayTime, \
			'LaserPower' : LaserPower, \
			'LaserPowerShape' : LaserPowerShape, \
			'LaserPowerWidth' : LaserPowerWidth}
			
		for arg in kwargs:
			if arg in self.parameters:
				self.parameters[arg] = kwargs[arg]	
		
	def lineTrap(self, index, Center = (0,0,0), Length = 10e-6, Frequency = 100, \
			Phi = 0, dx = 100e-9, Repeats = 1, StayTime = 20e-6, LaserPower = 100e-3, \
			LaserPowerShape = 'constant', LaserPowerWidth = 1e-6, **kwargs):
		""" Allowed parameters for intensityModulation: 'constant', 'Gauss'.
			See also NIDAQmxPositioner.generateLineTrap()."""
		
		self._type = 'lineTrap'
		self.parameters = \
			{'index' : index,
			'Center' : Center, \
			'Length' : Length, \
			'Frequency' : Frequency, \
			'Phi' : Phi, \
			'dx' : dx, \
			'Repeats' : Repeats, \
			'StayTime' : StayTime, \
			'LaserPower' : LaserPower, \
			'LaserPowerShape' : LaserPowerShape, \
			'LaserPowerWidth' : LaserPowerWidth}
		for arg in kwargs:
			if arg in self.parameters:
				self.parameters[arg] = kwargs[arg]
	
	def circTrap(self, index, Center = (0,0,0), Dx = 10e-6, Dy = 10e-6, Frequency = 100, \
		Phi = 0, dx = 100e-9, Repeats = 1, StayTime = 20e-6, LaserPower = 100e-3, \
		LaserPowerShape = 'constant', LaserPowerWidth = 1e-6, **kwargs):
		
		self._type = 'circTrap'
		self.parameters = \
			{'index' : index,
			'Center' : Center, \
			'Dx' : Dx, \
			'Dy' : Dy, \
			'Frequency' : Frequency, \
			'Phi' : Phi, \
			'dx' : dx, \
			'Repeats' : Repeats, \
			'StayTime' : StayTime, \
			'LaserPower' : LaserPower, \
			'LaserPowerShape' : LaserPowerShape, \
			'LaserPowerWidth' : LaserPowerWidth}
		for arg in kwargs:
			if arg in self.parameters:
				self.parameters[arg] = kwargs[arg]
	
	def pointTrap(self, index, Center = (0, 0, 0), StayTime = 20e-6, Repeats = 1, \
		LaserPower = 100e-3, LaserPowerShape = 'constant', **kwargs):
		self._type = 'pointTrap'
		self.parameters = \
			{'index' : index,
			'Center' : Center, \
			'StayTime' : StayTime, \
			'Repeats' : Repeats, \
			'LaserPower' : LaserPower, \
			'LaserPowerShape' : LaserPowerShape}
		for arg in kwargs:
			if arg in self.parameters:
				self.parameters[arg] = kwargs[arg]
	
	def getEffectiveSampleRate(self):
		params = self.parameters
		if self._type == 'pointTrap':
			return 1 / params['StayTime']
		elif self._type == 'lineTrap':
			return params['Length'] / params['dx'] * params['Frequency']
		elif self._type == 'circTrap':
			a = params['Dx'] / 2
			b = params['Dy'] / 2
			c = (a - b) / (a + b)
			u = N.pi * (a + b) * (1 + 3 * c**2 / (10 + N.sqrt(4 - 3 * c**2)))	# See http://de.wikipedia.org/wiki/Ellipse#Umfang
			return u / params['dx'] * params['Frequency']
	
	def drawPathWithMouse(self):
		pass
		