#***** Positioners.py *****

from MicroscopyPython import Geometry as Geo, Holograms, Core
from MicroscopyPython.Displays import ShaderCode
from MicroscopyPython.MultiPositioners.MultiPositioner import MultiPositioner
import MicroscopyPython as M
import numpy as N
import threading
import time


def _execCallbackFunc(callbackFunc):
	if callbackFunc != None:
		try:
			callbackFunc()
		except RuntimeError:
			print(RuntimeError)


class PreparationThread(threading.Thread):
	def __init__(self, positioner, startIndex):
		self.positioner = positioner
		self.startIndex = startIndex
		self.toBeStopped = False
		threading.Thread.__init__(self)
	
	def run(self):
		indices = range(self.positioner.trajectory.length())
		#TODO: consider backAndForth
		orderedIndices = indices[self.startIndex:] + indices[:self.startIndex]
		for i in orderedIndices:
			if self.toBeStopped:
				break
			with self.positioner.holoListLockList[i]:
				h = self.positioner._hologram()
				self.positioner._calculateHologram(h, \
					self.positioner.trajectory.positionAtIndex(i))
				self.positioner.holoList[i] = h
				self.positioner.holoListReadyEventList[i].set()
			time.sleep(0.1)
	
	def stop(self):
		self.toBeStopped = True


class PositionerThread(threading.Thread):
	def __init__(self, positioner, trajectory, startIndex = 0, \
		callbackFunc = None):
		threading.Thread.__init__(self)
		self.positioner = positioner
		self.trajectory = trajectory
		self.startIndex = startIndex
		assert self.startIndex <= trajectory.length()
		self.callbackFunc = callbackFunc # executed in each cycle
		self.toBeStopped = False # checked continuously
		self.index = -1 # not started yet
	
	def run(self):
		iterations = 0
		start = self.startIndex
		count = self.trajectory.count
		indices = range(self.trajectory.length())
		if self.trajectory.backAndForth:
			indices.extend(indices[-1::-1])
		while ((iterations < count) or (count < 0)):
			if self.toBeStopped:
				break
			for i in indices[start:]:
				t0 = time.time()
				self.index = i
				if self.toBeStopped:
					break
				self.positioner.holoListReadyEventList[i].wait()
				self.positioner.updateHologramWin(i)
				_execCallbackFunc(self.callbackFunc)
				t = self.trajectory.waitFor - (time.time() - t0)
				if t > 0:
					time.sleep(t)
			iterations += 1
			start = 0
	
	def stop(self, callbackFunc = None):
		self.toBeStopped = True
		_execCallbackFunc(callbackFunc)


# WARNING: This class has not been adapted to changes in MultiPositioner class
# yet.
class SpatialLightModulator(MultiPositioner):
	"""MultiPositioner that uses holograms and WxGlFrames to 
	control several optical traps."""
	def __init__(self, settings):
		self.setting = settings
		self.holoSize = settings.size
		self.axisPosition = settings.axisPosition
		self.axisAngle = settings.axisAngle
		self.waveLength = settings.waveLength
		self.pixelSize = settings.pixelSize
		self.focusingLength = settings.focusingLength
		self.magnification = settings.magnification
		self.hologramName = settings.hologramName
		self.bfpRadius = settings.bfpRadius
		self.firstOrderGratingPeriod = settings.firstOrderGratingPeriod
		self.firstOrderGratingAngle = settings.firstOrderGratingAngle
		self.apertureGratingPeriod = settings.apertureGratingPeriod
		self.apertureGratingAngle = settings.apertureGratingAngle
		self.clearPosition = settings.clearPosition
		self.calculationMethod = settings.calculationMethod
		
		self.holoList = []
		self.preparationThread = None
		
		self.setAperture()
		self.setFirstOrderHologram()
		
		from MicroscopyPython.Displays.WxGlFrame import SimpleWxGlFrame, \
			MinimalWxGlFrame
		import wx
		a, b = settings.size
		self.win = MinimalWxGlFrame(M.getShell(), \
			frameSize = settings.size, 
			pos = settings.displayPosition, title='HoloEye 1080P', \
			style = wx.BORDER_NONE|wx.STAY_ON_TOP)
		self.win.SetClientSize((b, a))
		self.checkWindow = SimpleWxGlFrame(M.getShell(), \
			(a, b), title = 'Actual Hologram')
		self.checkWindow.SetPosition(settings.checkWindowPosition)
		self.checkWindow.SetClientSize((b/3, a/3))
		
		MultiPositioner.__init__(self)
		
		self.reset()
	
	def close(self):
		self.stopTrajectory()
		MultiPositioner.close(self)
	
	def _hologram(self):
		"""Returns a hologram with predefined properties."""
		return Holograms.Hologram(self.holoSize, \
			self.axisPosition, self.axisAngle)
	
	def _calculateHologram(self, hologram, positionArray):
		"""Translates a positions array into a holograms."""
		if not N.isnan(positionArray).any(axis=0).all():
			hologram.generateSpotsInFourierPlane( \
				positionArray, self.focusingLength, self.waveLength, \
				self.pixelSize, self.magnification, self.calculationMethod)
			hologram.add(self.firstOrderHologram)
		hologram.maskedClip(self.apertureHologram, self.apertureMask)
		hologram.convertToGreyValues()
	
	def prepareHolograms(self, startIndex = 0):
		"""Prepares holograms for distinct positions in self.trajectory in a 
		new thread and saves them in self.holoList. Once a hologram for a 
		position is calculated, the corresponding event in 
		self.holoListReadyEventList is set.
		
		@param startIndex: Index of hologram which shall be prepared first."""
		if self.preparationThread and (self.preparationThread.isAlive()):
			self.preparationThread.stop()
			self.preparationThread.join()
		self.holoList = [None for _ in xrange(self.trajectory.length())]
		self.holoListReadyEventList = [threading.Event() for _ in self.holoList]
		self.holoListLockList = [threading.Lock() for _ in self.holoList]
		self.preparationThread = PreparationThread(self, startIndex)
		self.preparationThread.start()
	
	def displayHolograms(self, startIndex = 0, callbackFunc = None):
		"""Starts a thread which displays prepared holograms."""
		self.positionerThread = PositionerThread(self, self.trajectory, \
			startIndex, callbackFunc)
		self.positionerThread.start()
	
	def updateHologramWin(self, index = 0):
		array = self.holoList[index].dataArray
		with self.holoListLockList[index]:
			statusText = ['{0}/{1}'.format(index, len(self.holoList)), \
				'Hologram preparation: {0:.0f}%'.format( \
				self.getPreparationProgress()*100), \
				'Trajectory duration: {0:.1f}s'.format( \
				self.trajectory.waitFor * self.trajectory.length())]
			self.win.postDisplayEvent(array, redirect = [self.checkWindow], \
				statusText = statusText)
	
	def getActualHologram(self):
		"""Returns the hologram which is shown on the hologram window at this
		time."""
		return self.holoList[self.positionerThread.index]
	
	def _moveAbs(self, positions):
		"""Moves to absolute positions.
		
		@param position: Positions are of shape 
		[[x1, x2, ...], [y1, y2, ...], [z1, z2, ...]].
		@type position: 2D NumPy array
		@param callbackFunc: Function to be executed after position is reached."""
		array = self.positions[:,:,N.newaxis]
		t = Geo.Trajectory(array, waitFor = 0, count = 1)
		self.moveTrajectory(t, 0)
	
	def moveTrajectory(self, trajectory, startIndex = 0, callbackFunc = None):
		"""Moves the MultiPostioner along a trajectory (Trajectory class from 
		Geometry module). 
		
		@param trajectory: list of position arrays
		@param startIndex: Position in trajectory to start with.
		@param callbackFunc: Function to be executed after each position of
		trajectory."""
		self.stopTrajectory()
		t = self._checkTrajectory(trajectory)
		self.callbackFunc = callbackFunc
		
		if hasattr(self, 'trajectory') and \
			(sum([h == None for h in self.holoList]) == 0) and \
			self.trajectory.hasSameCoordinates(t):
			self.trajectory.waitFor = t.waitFor
			self.trajectory.count = t.count
			self.trajectory.backAndForth = t.backAndForth
		else:
			self.trajectory = t
			self.prepareHolograms(startIndex)
		self.displayHolograms(startIndex, callbackFunc)
	
	def clear(self, callbackFunc = None):
		"""Does not address any position.
		
		@param callbackFunc: Function to be executed after position is reached."""
		self.moveAbs(self.clearPosition, callbackFunc)
	
	def setAperture(self, center=None, radius=None, mask=None, \
		apertureHologram=None):
		"""Sets properties apertureMask and apertureHologram. Default is a 
		circular aperture with radius self.bfpRadius and a blazed grating 
		with a period of 5 pixels. If mask is given, center and radius are 
		ignored.
		
		@param center: (x,y) tuple in pixels
		@param radius: int in pixels
		@param mask: Boolean array of shape self.holoSize
		@param apertureHologram: Hologram of size self.holoSize"""
		if radius:
			r = radius
		else: 
			r = self.bfpRadius
		if center:
			x0,y0 = center
		else:
			x0,y0 = self.axisPosition
		x,y = N.indices(self.holoSize, dtype = N.float32)
		x = (x-x0)*N.cos(self.axisAngle[0])
		y = (y-y0)*N.cos(self.axisAngle[1])
		if r>=0:
			self.apertureMask = N.greater(x**2+y**2, r**2)
		else:
			self.apertureMask = N.less(x**2+y**2, r**2)
		if mask!=None:
			self.apertureMask = mask
		if apertureHologram:
			self.apertureHologram = apertureHologram
		else:
			self.apertureHologram = \
				self._hologram().generateBlazedGrating( \
				self.apertureGratingPeriod, self.apertureGratingAngle)
	
	def setFirstOrderHologram(self, hologram = None):
		if hologram == None:
			self.firstOrderHologram = self._hologram().generateBlazedGrating( \
				self.firstOrderGratingPeriod, self.firstOrderGratingAngle)
		else:
			self.firstOrderHologram = hologram
	
	def _hologramCorrection(self, hologram):
		hologram.add(self.firstOrderHologram)
		hologram.maskedClip(self.apertureHologram, self.apertureMask)
	
	def calibrate(self, cam, cameraWindow, nanostage, magnification=1.0):
		"""Interactive calibration method for magnification matrix.
		
		@param cam: Camera providing methods to convert coordinates of 
		cameraWindow to global coordinate system.
		@param cameraWindow: Camera Window that provides a method 
		appendToDoOnLeftDown() evaluating click positions.
		@param nanostage: A piezo stage that can be adjusted in its z 
		position to track the z position of the SpatialLightModulator.
		@param magnification: Estimated magnification of positions into back 
		focal plane of transforming lens.
		@type magnification float: """
		# Use a somehow realistic value for the uncalibrated magnification. For
		# example, it can approximated by the focus lengths of used lenses. The
		# created spots must be visible on the camera.   
		self.magnification = 1.0
		m = 4.11/138.4*52.5/200
		# input matrix
		p = N.array([
		    [-20e-6/m,	0,			5e-6/m],
		    [0,			20e-6/m,	-5e-6/m],
		    [10,		10,			30e-6/m**2]])
		# output matrix
		q = N.zeros((3,3), dtype=N.float)
		# magnification <dot> p = q
		# for i = 0,1,2 find spot position generated with p[:,i:i+1] and insert it 
		# into q[:,i:i+1]
		self.moveAbs(N.zeros((3,1)))
		z0 = nanostage.position[2]
		
		def setq(pos, i, *fktList):
			x, y = cam.wxIndicesToCoordinates(pos)
			# the coverslip moves only half the distance to the distance the 
			# spot is created at
			z = (z0 - nanostage.position[2]) * 2
			Core.info(i, x, y, z)
			q[:,i] = [x,y,z]
			for f in fktList:
				f()
		
		def calc():
			# solve the linear equation system
			self.magnification = N.asmatrix(N.linalg.solve(p.T,q.T)).I
			Core.info('slm.magnification:')
			Core.info(self.magnification)
			
		cameraWindow.setCursorToCross()
		cameraWindow.win.todoOnLeftDown = []
		self.moveAbs(p[:,0:1])
		cameraWindow.appendToTodoOnLeftDown(lambda pos: setq(pos, 0, \
			lambda : self.moveAbs(p[:,1:2])))
		cameraWindow.appendToTodoOnLeftDown(lambda pos: setq(pos, 1, \
			lambda : self.moveAbs(p[:,2:3])))
		cameraWindow.appendToTodoOnLeftDown(lambda pos: setq(pos, 2, calc, \
			cameraWindow.setCursorToArrow))
		
		# Do not forget to copy the new matrix into the settings file!
	
	def getPreparationProgress(self):
		return 1. * sum([e.isSet() for e in self.holoListReadyEventList])/ \
			len(self.holoListReadyEventList)


class SpatialLightModulatorOpenGL(MultiPositioner):
	"""MultiPositioner that uses holograms to control several optical traps. 
	Holograms are calculated and displayed on the graphics cards.
	
	self.movesAbs() moves to absolute positions. First three dimensions are 
	used for coordinates, 4th for aperture, and 5th for intensity.
	"""
	def __init__(self, settings):
		self.settings = settings
		self.holoSize = settings.size
		self.axisPosition = settings.axisPosition
		self.axisAngle = settings.axisAngle
		self.waveLength = settings.waveLength
		self.pixelSize = settings.pixelSize
		self.magnification = settings.magnification
		self.focusingLength = settings.focusingLength
		self.bfpRadius = settings.bfpRadius
		self.firstOrderGratingPeriod = settings.firstOrderGratingPeriod
		self.firstOrderGratingAngle = settings.firstOrderGratingAngle
		self.apertureGratingPeriod = settings.apertureGratingPeriod
		self.apertureGratingAngle = settings.apertureGratingAngle
		self.clearPosition = settings.clearPosition
		self.zernikeFactors = settings.zernikeFactors
		
		from MicroscopyPython.Displays.SLMFrame import SLMFrame
		import wx
		a, b = settings.size
		self.frame = SLMFrame(M.getShell(), -1, 'HoloEye 1080P', \
			size=(b, a), pos=settings.displayPosition)
		self.frame.Show()
		self.checkFrame = SLMFrame(M.getShell(), -1, 'Actual Hologram', \
			style=wx.DEFAULT_FRAME_STYLE)
		self.checkFrame.Show()
		self.allFrames = [self.frame, self.checkFrame]
		
		self.loadShaderCode(ShaderCode.spots)
		
		# initial setup
		self.configure(self.pixelSize, self.axisPosition, self.axisAngle)
		self.zernikeCorrection(self.zernikeFactors)
		self.setAperture(radius=self.bfpRadius)
		
		MultiPositioner.__init__(self)
	
	def __del__(self):
		try:
			self.frame.Close()
			self.checkFrame.Close()
		except:
			pass
	
	def loadShaderCode(self, shaderCode):
		for frame in self.allFrames:
			frame.loadShaderCode(shaderCode)
	
	def _postShaderEvent(self, funcStr, *args, **kw):
		for frame in self.allFrames:
			func = frame.__getattribute__(funcStr)
			frame.postShaderEvent(func, *args, **kw)
	
	def _postPaintEvent(self):
		for frame in self.allFrames:
			frame.postPaintEvent()
	
	def _moveAbs(self, positions):
		"""Moves to absolute positions. First three dimensions are used for 
		coordinates, 4th for aperture (optional), and 5th for intensity 
		(optional).
		
		@param position: Positions are of shape 
		[[x1, x2, ...], [y1, y2, ...], [z1, z2, ...]].
		@type position: 2D NumPy array
		"""
		# take out nan entries
		pos = self._removeNans(positions)
		count = pos.shape[1]
		coords = pos[:3]
		props = N.ones((2, count)) # apertures and intensities
		if pos.shape[0] > 3:
			props[0] = pos[3]
		if pos.shape[0] > 4:
			props[1] = pos[4]
		propsVals = props.T.flatten().tolist()
		
		# transform positions from focal plane to Fourier plane of SLM by 
		# vector multiplication with magnification matrix
		trans = N.dot(self.magnification, coords)
		coordVals = trans.T.flatten().tolist()
		
		# generate phase offsets for random superposition
		phaseOffset = N.random.random_sample(count) * 2 * N.pi
		offsetVals = phaseOffset.tolist()
		# post events
		self._postShaderEvent('sendUniform1i', 'n', count)
		self._postShaderEvent('sendUniform1fv', 'offset', count, *offsetVals)
		self._postShaderEvent('sendUniform3fv', 'spots', count, *coordVals)
		self._postShaderEvent('sendUniform2fv', 'props', count, *propsVals)
		self._postPaintEvent()
	
	def clear(self, callbackFunc=None):
		"""Does not address any position.
		
		@param callbackFunc: Function to be executed after position is reached."""
		self.moveAbs(self.clearPosition, callbackFunc)
	
	def configure(self, pixelSize=None, axisPosition=None, axisAngle=None, \
		focusingLength=None):
		"""Sets pixel size, center position, or angle of optical axis.
		"""
		if pixelSize:
			self.pixelSize = pixelSize
			self._postShaderEvent('sendUniform1f', 'pixelSize', pixelSize)
		if axisPosition:
			self.axisPosition = axisPosition
			self._postShaderEvent('sendUniform2f', 'center', \
				axisPosition[0], axisPosition[1])
		if axisAngle:
			self.axisAngle = axisAngle
			self._postShaderEvent('sendUniform2f', 'axisangle', \
				axisAngle[0], axisAngle[1])
		if focusingLength:
			self.focusingLength = focusingLength
			self._postShaderEvent('sendUniform1f', 'f', focusingLength)
	
	def zernikeCorrection(self, zernikePolyFactors):
		"""Adds an additional phase defined by Zernike polynomial factors 
		to each kinoform in order to correct for aberrations.
		"""
		self.zernikeFactors = zernikePolyFactors
		vals = zernikePolyFactors.tolist()
		count = len(vals)
		self._postShaderEvent('sendUniform1fv', 'zernikeCoeff', \
			count, *vals)
	
	def setAperture(self, center=None, radius=None, mask=None, \
		apertureHologram=None):
		"""Sets the total aperture of the SLM.
		
		@param center: (x,y) tuple in pixels
		@param radius: Aperture radius in pixels
		@param mask: Boolean array of shape self.holoSize
		@param apertureHologram: Hologram of size self.holoSize"""
		if radius:
			self.bfpRadius = radius
			self._postShaderEvent('sendUniform1f', 'aperture', radius)
		if center or mask or apertureHologram:
			raise NotImplementedError
	
	def setFirstOrderHologram(self, hologram=None):
		raise NotImplementedError
	
	def interactiveCalibrate(self, cam, cameraWindow, nanostage, \
		distance=20e-6, estimatedMagnification=None):
		"""Interactive calibration method for magnification matrix.
		
		@param cam: Camera providing methods to convert coordinates of 
		cameraWindow to global coordinate system.
		@param cameraWindow: Camera Window that provides a method 
		appendToDoOnLeftDown() evaluating click positions.
		@param nanostage: A piezo stage that can be adjusted in its z 
		position to track the z position of the SpatialLightModulator.
		@param magnification: Estimated magnification of telecentric system 
		from focal plane of objective lens into focal plane of Fourier 
		transforming lens.
		@type magnification: float
		"""
		if estimatedMagnification == None:
			estimatedMagnification = self.settings.estimatedMagnification
		m = estimatedMagnification
		# positions at focal plane of Fourier lens
		p = N.array([
		    [-distance*m,	0,				-distance*m/2],
		    [0,				distance*m,		-distance*m/2],
		    [0,				0,				distance/4*m*m]])
		# positions at focal plane of objective lens
		q = N.zeros((3,3), dtype=N.float)
		# p = magnification <dot> q
		# for i = 0,1,2 find spot position generated with p[:,i:i+1] and insert 
		# it into q[:,i:i+1]
		
		def setq(pos, i, *fktList):
			x, y = cam.wxIndicesToCoordinates(pos)
			# the coverslip moves only half the distance to the distance the 
			# spot is created at
			z = (z0 - nanostage.position[2]) * -2
			Core.info(i, x, y, z)
			q[:,i] = [x,y,z]
			for f in fktList:
				f()
		
		def moveAbs(pos):
			vals = pos.T.flatten().tolist()
			for frame in [self.frame, self.checkFrame]:
				frame.postShaderEvent(frame.sendUniform4fv, 'spots', 1, \
					*vals)
				frame.postPaintEvent()
		
		def calc():
			# solve the linear equation system
			self.magnification = N.linalg.inv(N.linalg.inv(N.linalg.solve( \
				N.linalg.inv(p), N.linalg.inv(q))))
			self.magnification[:2,2] = 0
			Core.info('slm.magnification:')
			Core.info(self.magnification)
			
		z0 = nanostage.position[2]
		cameraWindow.setCursorToCross()
		cameraWindow.win.todoOnLeftDown = []
		moveAbs(p[:,0:1])
		cameraWindow.appendToTodoOnLeftDown(lambda pos: setq(pos, 0, \
			lambda : moveAbs(p[:,1:2])))
		cameraWindow.appendToTodoOnLeftDown(lambda pos: setq(pos, 1, \
			lambda : moveAbs(p[:,2:3])))
		cameraWindow.appendToTodoOnLeftDown(lambda pos: setq(pos, 2, calc, \
			cameraWindow.setCursorToArrow))
		
		# Do not forget to copy the new matrix into the settings file!
