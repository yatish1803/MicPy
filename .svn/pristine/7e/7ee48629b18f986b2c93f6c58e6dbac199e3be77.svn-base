from MicroscopyPython.DataStructures import Wave, numpytools
from MicroscopyPython.DataStructures.HDF5ScopeLikeData import HDF5ScopeLikeData
from MicroscopyPython.Displays.Chaco import Wave1dPlotWindow
from MicroscopyPython.Displays.VTKWindows import VTK1dWindow
from MicroscopyPython.HardwareManagers.FunctionList import FuncList
from MicroscopyPython.Microscopes.PhotonicForceMicroscope import \
	PFMwithLaserScanner
from MicroscopyPython.MultiPositioners.AnalogMultiPositioner import \
	PositionerWrapper
from scipy import ndimage
import MicroscopyPython as M
import MicroscopyPython.Geometry as Geo
import numpy as N
import time
import types


logger = M.getLogAssistant()


class Manipulator(PFMwithLaserScanner):
	
	def __init__(self, scopeManager, cameraManager, positioner, laserScanner, \
			slm):
		PFMwithLaserScanner.__init__(self, scopeManager, cameraManager, \
			positioner, laserScanner)
		self.slm = slm
		self.galvoMirrors = PositionerWrapper(laserScanner)
		self.piezoStage = PositionerWrapper(positioner)
		self.laserPositioners = [self.slm, self.galvoMirrors]
		self.environmentPositioners = [self.piezoStage]
		# In the future, a flowPositioner might be added to 
		# environmentPositioiners
		self.multiPositioners = self.laserPositioners + \
			self.environmentPositioners
	
	def getLaserPositions(self, add=True):
		posList = [p.getPositions() for p in self.laserPositioners]
		if add:
			return sum(posList)
		else:
			return posList
	
	def getEnvironmentPositions(self, add=True):
		posList = [p.getPositions() for p in self.environmentPositioners]
		if add:
			return sum(posList)
		else:
			return posList
	
	def getAllPositions(self, add=True):
		posList = [p.getPositions() for p in self.multiPositioners]
		if add:
			return sum(posList)
		else:
			return posList
	
	@property
	def positions(self):
		return self.getLaserPositions(add=True)
	
	def positionsCount(self):
		return self.getLaserPositions(add=True).shape[1]
	
	def complementLaserPositions(self, positions, positioner):
		"""Complements the positions array for a special laser positioner by 
		adding the actual positions of all other laser positioners. 
		
		@param positions: positions arrays
		@param positioner: positioner instance. Must be in self.laserPositioners.
		"""
		retPos = positions[:3].copy()
		for p in self.laserPositioners:
			if p != positioner:
				retPos += p.getPositions()
		return retPos
	
	def complementLaserTrajectory(self, trajectory, positioner):
		"""Complements the coordinates array of a trajectory for a special laser 
		positioner by adding the actual positions of all other laser positioners. 
		
		@param trajectory: Geometry.Trajectory instance
		@param positioner: positioner instance. Must be in self.laserPositioners.
		"""
		t = trajectory.copy()
		for p in t:
			p[:] = self.complementLaserPositions(p, positioner)
		return t
	
	def extractLaserPositions(self, positions, positioner):
		"""Extracts the positions array for a special laser positioner by 
		subtracting the actual positions of all other laser positioners. 
		
		@param positions: positions arrays
		@param positioner: positioner instance. Must be in self.laserPositioners.
		"""
		retPos = positions.copy()
		for p in self.laserPositioners:
			if p != positioner:
				retPos[:3] -= p.getPositions()
		return retPos
	
	def extractLaserTrajectory(self, trajectory, positioner):
		"""Extracts the coordinates array of a trajectory for a special laser 
		positioner by subtracting the actual positions of all other laser 
		positioners. 
		
		@param trajectory: Geometry.Trajectory instance
		@param positioner: positioner instance. Must be in self.laserPositioners.
		"""
		t = trajectory.copy()
		for p in t:
			p[:] = self.extractLaserPositions(p, positioner)
		return t
	
	def draw(self, **kw):
		cam = self.cameraManager.camera
		windows = self.cameraManager.cameraWindowList
		scaling = 0.5e6
		default = 20
		
		color = kw.get('color')
		if color is None:
			color = (1, 0, 0, 0.3)
		
		points = kw.get('points')
		if points is None:
			for win in windows:
				win.showLine('mani_points', False)
		else:
			size = points[2].flatten() * scaling + default
			size = N.maximum(size, 3)
			for win in windows:
				win.generateCross(cam.coordinatesToVtkIndices( \
					points), size, 'mani_points', color)
		
		circle = kw.get('circle')
		radius = kw.get('radius')
		if circle is None:
			for win in windows:
				win.showLine('mani_circle', False)
		elif radius:
			for win in windows:
				win.generateCircle(cam.coordinatesToVtkIndices(circle), \
					radius/cam.getPixelSize()[0], 'mani_circle', \
					segments = 100, color = color)
				
		trajectory = kw.get('trajectory')
		index = kw.get('index')
		if trajectory is None:
			for win in windows:
				win.showLine('mani_trajectory', False)
		elif index:
			coords = trajectory.positionAtIndex(index).copy()
			size = coords[2].flatten() * scaling + default
			for win in windows:
				win.generateCross(cam.coordinatesToVtkIndices( \
					coords), size, 'mani_trajectory', color)
	
	def moveAbs(self, positions, positioner=None):
		if positioner == None:
			positioner = self.slm
		if positioner in self.laserPositioners:
			pos = self.extractLaserPositions(positions, positioner)
		else:
			pos = positions
		callbackFunc = lambda: self.draw(points=self.positions, trajectory=None)
		positioner.moveAbs(pos, callbackFunc)
	
	def moveRel(self, displacement, positioner=None):
		if positioner == None:
			positioner = self.slm
		if type(displacement) == types.TupleType:
			displacement = N.array(displacement).reshape((3,-1))
		newPos = positioner.getPositions() + displacement
		callbackFunc = lambda: self.draw(points=newPos, trajectory=None)
		positioner.moveRel(displacement, callbackFunc)
	
	def moveTrajectory(self, trajectory, startIndex=0, positioner=None, \
			postprocessing=None):
		if positioner == None:
			positioner = self.slm
		if positioner in self.laserPositioners:
			t = self.extractLaserTrajectory(trajectory, positioner)
		else:
			t = trajectory
		callbackFunc = lambda: self.draw(trajectory=trajectory, \
			index=positioner.positionerThread.index, color=(0,1,0,0.3), \
			points=None)
		positioner.moveTrajectory(t, startIndex, callbackFunc, \
			postprocessing)
	
	def stopTrajectory(self, positioner=None):
		if positioner == None:
			positioner = self.slm
		positioner.stopTrajectory()
	
	def continueTrajectory(self, positioner=None):
		if positioner == None:
			positioner = self.slm
		positioner.continueTrajectory()
	
	# should this trajectory be complemented?
	def getCurrentTrajectory(self, positioner=None):
		if positioner == None:
			positioner = self.slm
		return positioner.trajectory
	
	def plot3DTrajectory(self):
		trajectory = self.getCurrentTrajectory()
		trajectory.plot('.-', 'um', point=trajectory.positionAtIndex(0))
	
	# is this method still working?
	def applyMomentum(self, rotation=(0,0), lift=0, update=False):
		radius = self.slm.bfpRadius - lift
		self.slm.setAperture(radius=radius)
		#axis = self.slm.axisPosition
		mask = self.slm.apertureMask.copy()
		roll_x = rotation[0]
		roll_y = rotation[1]
		mask = N.roll(mask, roll_x, axis=0)
		mask = N.roll(mask, roll_y, axis=1)
		N.logical_or(self.slm.apertureMask, mask, mask)
		self.slm.setAperture(mask=mask)
		if update:
			self.slm.moveAbs(self.slm.positions)
	
	def transport(self, n_grid=10, dist_grid=10e-6, direction=(1e-6,0,0), \
		shift=(0,0,0), steps=10, waitFor=0.1):
		"""Generates some kind of conveyor belt."""
		p = Geo.gridNxN(n_grid, dist_grid)
		p = Geo.shift(p, Geo.vector(shift))
		pa = Geo.propagate(p, direction, steps, axis=2)
		t = Geo.Trajectory(pa, waitFor, -1)
		self.moveTrajectory(t)
	
	def moveToOrigin(self, pos=(10e-6,0,0)):
		"""Moves to the center of the camera frame even if the center of the beam 
		path is blocked. This is done by moving the SLM to 'pos' and moving the 
		galvos in the opposite direction."""
		p = Geo.vector(pos)
		self.moveAbs(p, self.slm)
		self.moveAbs(Geo.origin(), self.galvoMirrors)
	
	def rotate(self, start=None, steps=100, center=(0,0,0), \
		plane_normal=(0,0,1), waitFor=0.0, count=-1, backAndForth=False, **kw):
		if start == None:
			start = self.getLaserPositions(add=True)
		path = Geo.linesOnSphere(start, steps=steps,  \
			center=center, plane_normal=plane_normal, **kw)
		trajectory = Geo.Trajectory(path, waitFor, count, backAndForth)
		postprocessing = kw.get('postprocessing')
		self.moveTrajectory(trajectory, postprocessing=postprocessing)
	
	def rotateDistributedPointsOnSphere(self, traps, steps, radius, \
		center=(0,0,0), range_theta=(0,N.pi), \
		range_phi=(0,2*N.pi), plane_normal=(1,0,0), \
		scaling=1.0, waitFor=0.2, **kwargs):
		"""Rotates evenly distributed traps along the surface of a sphere. 
		
		@param traps: Number of traps
		@param steps: Number of steps on each trap's path
		@param radius: Radius of sphere
		@param center: Center coordinates of sphere
		@type center: 3-tuple or NumPy array of shape (3,1)
		@param plane_normal: Normal vector of plane in which to rotate
		@type plane_normal: 3-tuple or NumPy array of shape (3,1)
		"""
		points = Geo.distributedPointsOnSphere(traps, radius, center, \
			range_theta, range_phi)
		self.draw(circle=center, radius=radius)
		coords = Geo.linesOnSphere(points, steps,  \
			center=center, range_theta=range_theta, \
			range_phi=range_phi, plane_normal=plane_normal, \
			scaling=scaling, **kwargs)
		trajectory = Geo.Trajectory(coords, waitFor, -1, False)
		self.moveTrajectory(trajectory)


class ManipulatorWithMultiplexer(Manipulator):
	
	def __init__(self, scopeManager, cameraManager, positioner, laserScanner, \
		slm, multiplexer):
		Manipulator.__init__(self, scopeManager, cameraManager, \
			positioner, laserScanner, slm)
		self.multiplexer = multiplexer
	
	def multiplexOnNxNGrid(self, n, distance, sampleRate=1e5, waitFor=10e-3, \
		count=1, backAndForth=False):
		p = Geo.gridNxN(n, distance)
		callbackFunc = lambda: self.draw(points=p, trajectory=None)
		self.multiplexer.multiplexOnNxNGrid(n, distance, sampleRate, waitFor, \
			count, backAndForth, callbackFunc)
	
	def stopMultiplexing(self):
		callbackFunc = lambda: self.draw(points=None)
		self.multiplexer.stopMultiplexing(callbackFunc)


class ManipulatorWithDetection(Manipulator):
	
	def __init__(self, scopeManager, cameraManager, positioner, laserScanner, \
		slm, detectionCameraManager):
		Manipulator.__init__(self, scopeManager, cameraManager, positioner, \
			laserScanner, slm)
		self.detectionCameraManager = detectionCameraManager
		
		self.signalPlots = []
		
		self.createSignalRecord(n=100)
		self.detectionRadiusFactor = 40. / 10e-6
		self.detectionRadiusMin = 20
		self.detectionRadiusMax = 30
		self.scanHold = False
		self.scanIsHolding = False
		
		self._modifyDetectionManager()
	
	def _modifyDetectionManager(self):
		dm = self.detectionCameraManager
		dm.insertTodoItem('extractSignals', 4, self._extractSignals, force=True)
		dm.insertTodoItem('streamSignals', 5, self._streamSignals, force=True)
		dm.insertTodoItem('plotSignals', 6, self._plotSignals, force=True)
		dm.insertTodoItem('nextScanPosition', 7, self._nextScanPosition, \
			force=True)
	
	def _extractSignals(self):
		positions = self.getLaserPositions(add=True)
		if positions.shape[1] > 0:
			# Rotation of coordinate system should be implemented in detection 
			# camera. But for now, we do it here:
			mat = N.array([[0.0, 1, 0], [1, 0, 0], [0, 0, -1]])
			pos = N.dot(mat, positions)
			
			dm = self.detectionCameraManager
			cam = dm.camera
			win = dm.getWindow()
			indices = cam.coordinatesToFrameIndices(pos)
			frame = dm.frame
			x, y = N.indices(frame.shape)
			labels = N.zeros_like(frame, N.int)
			traps = indices.shape[1]
			# radius is calculated from positions
			radii = N.abs(positions[2]) * self.detectionRadiusFactor
			N.maximum(radii, self.detectionRadiusMin, out=radii)
			N.minimum(radii, self.detectionRadiusMax, out=radii)
			win.generateCircle(cam.frameIndicesToVtkIndices( \
				indices), radii, 'detection labels')
			for i in xrange(traps):
				x0, y0 = indices[:,i]
				labels[N.sqrt((x - x0) ** 2 + (y - y0) ** 2) < radii[i]] = i + 1
			# index tuple not necessary in newer versions of scipy
			index = range(1, traps + 1)
			centers = ndimage.center_of_mass(frame, labels=labels, index=index)
			centers -= indices.T
			intensities = ndimage.sum(frame, labels=labels, index=index) / \
				N.pi / radii ** 2
			# The cameras coordinate system must be transformed back
			# Because of the telescope x and y should be inverted. This is 
			# done during post processing so far.
			self.detectionSignal = N.array([(y, x, -z) for (x, y), z in \
				zip(centers, intensities)]).T
		else:
			self.detectionSignal = N.array([[N.nan],[N.nan],[N.nan]])
		
		for signalItem in self.detectionSignal.T:
			s = self.signalRecordIterator.next()
			s[:] = signalItem[:]
	
	def _streamSignals(self):
		if not self.scanIsHolding:
			pos = self.getLaserPositions(add=True)
			aper = N.ones((1, pos.shape[1])) * 1.0
			sig = self.detectionSignal
			t = N.ones((1, pos.shape[1])) * time.time()
			data = N.vstack((pos, aper, sig, t)) 
			self.streamDetectionSignalFile.appendData(data)
	
	def _plotSignals(self):
		if self.signalPlotMode == '2D':
			for sp in self.signalPlots:
				sp.update()
				if self.doAutoScaleSignalPlot:
					self.autoscaleSignalPlot()
		elif self.signalPlotMode == '1D':
			for sp in self.signalPlots:
				s = self.signalRecord - self.signalRecordOffset
				s /= self.signalRecordOffset
				sp.setYValues(s)
				sp.render()
	
	def _moveToNextScanPosition(self):
		self.scanPositionIndex, coords = self.scanTrajectoryIter.next()
		n = coords.shape[1]
		pos = N.vstack((coords, N.ones((2,n))))
		pos[3, self.scanTrapIndices] = self.scanAperture
		pos[4, self.scanTrapIndices] = self.scanIntensity
		self.moveAbs(pos, self.scanPositioner)
		time.sleep(self.scanTrajectory.waitFor)
	
	def _nextScanPosition(self):
		if self.scanHold and not self.scanIsHolding:
			self.moveAbs(self.positionBeforeScan, self.scanPositioner)
			time.sleep(self.scanTrajectory.waitFor)
			self.scanIsHolding = True
		else:
			self.scanIsHolding = False
			try:
				i = range(len(self.scanTrapIndices))
				j = self.scanPositionIndex
				k = self.scanTrapIndices
				self.scanSignals[:,i,j] = self.detectionSignal[:,k]
				self._moveToNextScanPosition()
			except StopIteration:
				dm = self.detectionCameraManager
				dm.switchOnTodoItems(['nextScanPosition'], on=False)
				self.cameraManager.getWindow().showLine('scanTrajectory', \
					show=False)
				self.streamDetectionFull(False)
				self.moveAbs(self.positionBeforeScan, self.scanPositioner)
				self._scanPostprocessingFunc()
	
	def _createSignalPlot(self, mode):
		for sp in self.signalPlots:
			sp.Close()
		self.signalPlotMode = mode
		
		if mode == '2D':
			self.signalPlots = xy, xz, yz = [Wave1dPlotWindow( \
				size=(300,300), title=t) for t in \
					['sx vs. sy', 'sx vs. sz', 'sy vs. sz']]
			self.doAutoScaleSignalPlot = False
			self.signalRecordWave = Wave.Wave( \
				self.signalRecord, ['sx', 'sy', 'sz'], [0], [1], ['t'], \
				copy = False)
			for sp in self.signalPlots:
				sp.setPlotStyle('scatter', 'red')
				sp.plot.plots['plot0'][0].marker = 'dot'
				sp.plot.plots['plot0'][0].marker_size = 1
			a, b = self.detectionCameraManager.frame.shape
			xy.setWave(self.signalRecordWave, 'sx')
			xy.setSelection('sy')
			xy.setXRange(0, a)
			xy.setYRange(0, b)
			xz.setWave(self.signalRecordWave, 'sx')
			xz.setSelection('sz')
			xz.setXRange(0, a)
			xz.setYRange('auto', 'auto')
			yz.setWave(self.signalRecordWave, 'sy')
			yz.setSelection('sz')
			yz.setXRange(0, b)
			yz.setYRange('auto', 'auto')
		
		if mode == '1D':
			self.signalPlots = [VTK1dWindow(3, 'time', ['sx', 'sy', 'sz'], \
				size=(400, 400), name='Detection Signals')]
			for p in self.signalPlots:
				n = self.signalRecord.shape[1]
				fr = self.detectionCameraManager.getFrameRate()
				p.setXValues(N.arange(n, dtype=N.float32) / fr)
				p.setXRange([0, n / fr])
				p.setFontFactor(1.3)
	
	def createSignalRecord(self, n=100):
		"""Creates an array self.signalRecord which is used to store detected 
		signal values for plotting or detection scans.
		"""
		self.signalRecord = N.zeros((3,n), N.float32)
		self.signalRecordOffset = N.zeros((3,1), N.float32)
		self.signalRecordIterator = numpytools.cycleIter( \
			self.signalRecord, axis=1)
	
	def extractSignals(self, enable=True):
		self.detectionCameraManager.switchOnTodoItems( \
			['extractSignals'], on=enable)
		win = self.detectionCameraManager.getWindow()
		if win.lines.get('detection labels'):
			win.showLine('detection labels', enable)
	
	def streamDetectionSignal(self, enable=True, filename=None):
		"""Streams the detection signals to a HDF5ScopeLikeData file.
		
		If enable is False, streaming is stopped.
		"""
		if enable and filename:
			# channels: x, y, z position, aperture, x, y, z signal in pixels, 
			# time
			channels = ['x', 'y', 'z', 'aperture', 'sx', 'sy', 'sz', 'time']
			self.streamDetectionSignalFile = HDF5ScopeLikeData( \
				filename, len(channels), N.dtype(N.float))
			f = self.streamDetectionSignalFile
			f.setMetaData('labels', channels)
			f.setMetaData('numberOfTraps', self.positions.shape[1])
			for key, value in \
					self.detectionCameraManager.camera.getAllParams().items():
				f.setMetaData(key, value)
			self.detectionCameraManager.switchOnTodoItems( \
				['extractSignals','streamSignals'], on=enable)
		if not enable:
			self.detectionCameraManager.switchOnTodoItems( \
				['streamSignals'], on=enable)
			if hasattr(self, 'streamDetectionSignalFile'):
				self.detectionCameraManager.appendTodoOnceItem( \
					self.streamDetectionSignalFile.close)
	
	def plotDetectionSignal(self, enable=True, mode='2D'):
		"""Online plots of the detection signals extracted from detection 
		camera.
		"""
		if len(self.signalPlots) == 0:
			self._createSignalPlot(mode)
		dm = self.detectionCameraManager
		if enable:
			dm.switchOnTodoItems(['extractSignals'], on=True)
			dm.appendTodoOnceItem(self.autoscaleSignalPlot)
		for sp in self.signalPlots:
			sp.Show(enable)
		dm.switchOnTodoItems(['plotSignals'], on=enable)
	
	def autoscaleSignalPlot(self):
		if self.signalPlotMode == '2D':
			r = self.signalRecord.max(axis=1) - self.signalRecord.min(axis=1)
			r *= 1.5 / 2
			m = self.signalRecord.mean(axis=1)
			self.signalPlots[0].setXRange(m[0] - r[0], m[0] + r[0])
			self.signalPlots[0].setYRange(m[1] - r[1], m[1] + r[1])
			self.signalPlots[1].setXRange(m[0] - r[0], m[0] + r[0])
			self.signalPlots[1].setYRange(m[2] - r[2], m[2] + r[2])
			self.signalPlots[2].setXRange(m[1] - r[1], m[1] + r[1])
			self.signalPlots[2].setYRange(m[2] - r[2], m[2] + r[2])
#		elif self.signalPlotMode == '1D':
#			for i in xrange(3):
#				self.signalPlots[0].autoScale(i)
	
	def plotDetectionSignal3D(self, *args, **kw):
		Geo.plotArray(self.signalRecord, *args, **kw)
	
	def genScanTrajectory(self, trapIndices, n, distance, waitFor=0.0, \
		center=(0,0,0), parallel=False):
		"""Generates a Trajectory objects for a scan around the current 
		positions of traps.
		""" 
		pos = self.getLaserPositions(add=True)
		coords = N.repeat(pos.reshape((3,-1,1)), n ** 2, axis=2)
		if parallel:
			grid = Geo.gridNxN(n, distance, meander=True, center=center)
			for i in trapIndices:
				coords[:,i,:] += grid 
		else:
			for i in trapIndices:
				point = Geo.vector(pos[:,i])
				grid = Geo.orbitalGridAtPoint(n, distance, point, center=center)
				coords[:,i,:] = grid 
		t = Geo.Trajectory(coords, waitFor)
		return t
	
	def streamDetectionCamera(self, enable=True, filename=None):
		"""Streams the detection camera to a HDF5ImageStack.
		
		If enable is False, streaming is stopped.
		"""
		if enable and filename:
			region = self.detectionCameraManager.getRegionFromFullFrame()
			self.detectionCameraManager.startStream(region, filename, \
				streamAcquisitionTime='expTime', format='HDF5ImageStack')
		else:
			self.detectionCameraManager.stopStream()
	
	def streamBrightFieldCamera(self, enable=True, filename=None):
		"""Streams the bright field camera to a HDF5ImageStack.
		
		If enable is False, streaming is stopped.
		"""
		if enable and filename:
			region = self.cameraManager.getRegionFromFullFrame()
			self.cameraManager.startStream(region, filename, \
				format='CopyScreen')
		else:
			self.cameraManager.stopStream()
	
	def streamDetectionFull(self, enable=True, filename=None, streamItems=None):
		"""Enables or disables the different possibilities for streaming.
		
		Parameter streamItem can be a list of one ore more of the following:
			'detection camera' or 'dc' 
			'detection signals' or 'ds'
			'BF camera' or 'cam'
			'BF screenshot'
		If streamItem is None, all streams are enabled.
		""" 
		if enable and filename:
			if streamItems is None or ('detection camera' in streamItems or \
					'dc' in streamItems):
				self.streamDetectionCamera(enable, \
					filename + ' detection camera')
			if streamItems is None or ('detection signals' in streamItems or \
					'ds' in streamItems):
				self.streamDetectionSignal(enable, \
					filename + ' detection signals')
			if streamItems is None or ('BF camera' in streamItems or \
					'cam' in streamItems):
				self.streamBrightFieldCamera(enable, filename + ' BF camera')
			if streamItems is None or ('BF screenshot' in streamItems):
				self.cameraManager.getWindow().vtkSceneToFile( \
					filename + ' BF screenshot.tif', format='tiff')
		else:
			self.streamDetectionCamera(enable)
			self.streamDetectionSignal(enable)
			self.streamBrightFieldCamera(enable)
		
	def detectionScanTrajectory(self, trapIndices, trajectory, \
		positioner=None, aperture=1.0, intensity=1.0, postprocessing=None, \
		streamFilename=None, hold=False, **kw):
		"""Moves a trap on a trajectory and detects the signals. They are 
		written to self.scanSignals. 
		Reactions on this scan can be triggered by passing a function or 
		FuncList to parameter postprocessing. 
		If streamFile is a String, self.streamDetectionFull() is called for 
		this detection scan.
		If hold is True, scanning traps move back to positions before scanning 
		after each scan step. Detection signals of these holding positions 
		will not be recorded.
		Keywords are passed to self.streamDetectionFull().
		"""
		if type(trapIndices) == types.IntType:
			trapIndices = [trapIndices]
		if positioner == None:
			positioner = self.slm
			
		if len(trapIndices) > 0:
			self.stopTrajectory()
			if positioner in self.laserPositioners:
				self.positionBeforeScan = self.getLaserPositions().copy()
			else:
				self.positionBeforeScan = positioner.getPositions().copy()
			self.scanTrapIndices = trapIndices
			self.scanTrajectory = trajectory
			self.scanTrajectoryIter = self.scanTrajectory.iterate(indexed=True)
			self.scanPositioner = positioner
			self.scanAperture = aperture
			self.scanIntensity = intensity
			self.scanHold = hold
			self.scanIsHolding = False
			self.scanSignals = N.zeros((3, len(trapIndices), \
				trajectory.length()))
			
			cm = self.cameraManager
			cm.getWindow().generateLine( \
				cm.camera.coordinatesToVtkIndices( \
					self.scanTrajectory.coordinates[:2,trapIndices].reshape( \
					(2,-1))), 'scanTrajectory', color=(1, 0.6, 0, 0.6))
			
			dm = self.detectionCameraManager
			dm.appendTodoOnceItem(self._moveToNextScanPosition)
			dm.switchOnTodoItems( \
				['extractSignals', 'nextScanPosition'], on=True)
			self._scanPostprocessingFunc = FuncList(postprocessing)
			
			if streamFilename:
				streamItems = kw.get('streamItems')
				self.streamDetectionFull(True, streamFilename, streamItems)
	
	def detectionScan(self, trapIndices, n, distance, waitFor=0.2, \
		center=(0,0,0), positioner=None, aperture=1.0, intensity=1.0, \
		postprocessing=None, streamFilename=None, hold=False, **kw):
		"""Moves a trap on a grid in space to detect the signal distribution 
		around the trap's position. Signals are written to self.scanSignals. 
		Reactions on this scan can be triggered by passing a function or 
		FuncList to parameter postprocessing. 
		If streamFile is a String, self.streamDetectionFull() is called for 
		this detection scan.
		If keyword 'parallel' is True, the scan trajectory is a meander in the 
		xy-plane and all traps move in parallel. This way, the scan can be 
		performed with galvo mirrors.
		If hold is True, scanning traps move back to positions before scanning 
		after each scan step. Detection signals of these holding positions 
		will not be recorded.
		All remaining keywords are passed to self.streamDetectionFull().
		"""
		if type(trapIndices) == types.IntType:
			trapIndices = [trapIndices]
		parallel = kw.get('parallel')
		if positioner == self.galvoMirrors:
			parallel = True
		
		trajectory = self.genScanTrajectory(trapIndices, n, distance, waitFor, \
			center, parallel)
		self.detectionScanTrajectory(trapIndices, trajectory, positioner, \
			aperture, intensity, postprocessing, streamFilename, hold, **kw)
	
	def detectionScanAbort(self):
		"""Aborts a detection scan.
		
		Traps are moved to positions before scan and all streaming is stopped.
		"""
		dm = self.detectionCameraManager
		dm.switchOnTodoItems(['nextScanPosition'], on=False)
		self.streamDetectionFull(False)
		self.cameraManager.getWindow().showLine('scanTrajectory', show=False)
		dm.appendTodoOnceItem(self.moveAbs, self.positionBeforeScan, \
			self.scanPositioner)
	
	def _moveAfterScan(self):
		i = self.scanTrapIndices
		j = range(len(self.scanTrapIndices))
		sx, sy, _ = self.scanSignals[:, j]
		# search for longest signal vector
		abssig = sx ** 2 + sy** 2
		maxindex = N.argmax(abssig, axis=1)
		trapPositions = self.scanTrajectory.positionAtIndex(maxindex)
		# calling positionAtIndex() with a list returns an array with more
		# than one entry in the temporal dimension
		# trapPositions has shape (3, numberOfTraps, numberOfScanTraps)
		newPosition = self.positionBeforeScan.copy()
		newPosition[:,i] = trapPositions[:,i,j]
		logger.log('ManipulatorWithDetection._moveAfterScan() to', newPosition)
		self.moveAbs(newPosition)
		
		# VTK could be used here for complex calculations in 3D. E.g.
		#   pts = mlab.pipeline.scalar_scatter(x, y, z, sx, figure=False)
		#   mesh = mlab.pipeline.delaunay3d(pts, figure=None)
		#   ...
		#   newPosition = mlab.pipeline.probe_data(mesh, ...)
		# Gradients or other filters can also be used.
		# To speed it up, a structured grid can be used to avoid interpolation 
		# with delauney3d().
	
	def detectionScanMove(self, trapIndices, n, distance, waitFor=0.2, \
		center=(0,0,0), positioner=None, aperture=1.0, intensity=1.0, \
		postprocessing=None, streamFilename=None, hold=False, **kw):
		"""Calls detectionScan() for a trap and moves this trap to the position 
		determined by _moveAfterScan().
		"""
		post = FuncList(self._moveAfterScan)
		post.append(postprocessing)
		self.detectionScan(trapIndices, n, distance, waitFor, center, \
			positioner, aperture, intensity, post, streamFilename, hold, **kw)
	
	def readjustAllTraps(self, n, distance, waitFor=0.2, \
		center=(0,0,0), positioner=None, aperture=1.0, intensity=1.0, \
		postprocessing=None, streamFilename=None, hold=False, **kw):
		"""Calls detectionScanMove() for all traps sequentially.
		
		If keyword condition is given, it must be a function returning a list 
		of Booleans with a length of actual trap positions. If an entry is 
		False for a trap, it is not re-adjusted.
		"""
		trapIndices = range(self.positionsCount())
		
		if kw.has_key('condition'):
			cond = kw.pop('condition')
			trapIndices = [i for i in trapIndices if cond()[i]]
		
		count = len(trapIndices)
		
		def recursive(i):
			if streamFilename:
				filename = streamFilename + ' trap' + str(i).zfill(2)
			else:
				filename = None
			if i + 1 < count:
				# call this function again for the next trap
				post = FuncList(lambda: recursive(i + 1))
			else:
				# this is the last trap
				post = FuncList(postprocessing)
			self.detectionScanMove(trapIndices[i], n, distance, waitFor, \
				center, positioner, aperture, intensity, postprocessing=post, \
				streamFilename=filename, hold=hold, **kw)
		
		if count > 0:
			recursive(0)
	
	def rotateReadjustAllTraps(self, start=None, steps=100, center=(0,0,0), \
		plane_normal=(0,0,1), rotWaitFor=0.1, count=1, backAndForth=False, \
		n=10, distance=1e-6, scanWaitFor=0.2, scanPositioner=None, \
		aperture=1.0, intensity=1.0, postprocessing=None, streamFilename=None, \
		hold=False, **kw):
		"""Rotates traps as given by parameters and re-adjusts all traps, if 
		count > -1. Keywords 'angle_phi', 'streamItems', and 'condition' might 
		be useful.
		"""
		postRot = FuncList(lambda: self.readjustAllTraps(n, distance, \
			scanWaitFor, center, scanPositioner, aperture, intensity, \
			postprocessing, streamFilename, hold, **kw))
		self.rotate(start, steps, center, plane_normal, rotWaitFor, count, \
			backAndForth, postprocessing=postRot, **kw)