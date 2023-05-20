from __future__ import with_statement
from DataStructures import HDF5ImageStack
import copy
import numpy as N
import matplotlib.pyplot as P
import tables
import threading as thr
import time as T
import scipy as Scip
from scipy.special.orthogonal import genlaguerre
from scipy.special import airy
from scipy import misc
from scipy import ndimage
import matplotlib.pyplot as plt

from MicroscopyPython.Core import info, warning	
from MicroscopyPython.Displays.Direct2dWindow import numpyArrayToBitmap

# data arrays of holograms can be of two different types: 
INT = N.uint8 # display values between 0 .. maxLut
RAD = N.float32 # calculations in radians

class Hologram(object):
	"""Hologram class.
	
	Represents an array of phase-shifting elements which is imaged into a 
	Fourier plane and thus creates a defined intensity and phase distribution. 
	Several hologram instances can	be combined by adding or multiplying 
	them. A hologram instance can be assigned to a physical display via a 
	HologramController."""
	
	def __init__(self, size, axisPosition=None, axisAngle=None, maxLUT=256, correctionWavelength=None, correctionLUTDatapath=None):
		"""Hologram. Pixels are stored in property dataArray whose
		values are in radians. The optical axis hits the hologram
		plane at self.axisPosition under self.axisAngle. 
		
		
		:param size:: 			Size of the hologram (height, width)
		:type size:: 			2-tuple int
		:param axisPosition:: 	Indices of hologram, where optical axis is
								located. If None, default is size/2 in x and y direction.
								If (0,0) it is located at the (upper,left) corner
								If (size[0].max(),size[1].max) it is at the (bottom,right) one
		:type axisPosition:: 		2-tuple
		:param axisAngle:: 		Angle between axis of incident and reflected ray in 
								radians. The first entry is the polar angle and the second the azimuth with respect to x. If None, default is (0,0).
		:type axisAngle:: 		2-tuple 
		:param maxLUT:: 		gray value corresponding to a shift of 2pi, depends on wavelength
								NOTE: if your minimal gray value is a, set maxLUT to a+1 
								(e.g. 255 -> 256)!!! 
		:type maxLUT::			int 
		:param correctionWavelength:		name of correction LUT
		:type correctionWavelength:			string
		:param correctionLUTDatapath:		dataPath to wavelength correction Data
		:type correctionLUTDatapath:		string. """
		
								
		self.size = size
		if axisPosition is None:
			self.axisPosition = tuple(i/2 for i in self.size)
		else:
			self.axisPosition = tuple(axisPosition)
			assert len(self.axisPosition) == 2
		if axisAngle is None:
			self.axisAngle = (0., 0.)
		else:
			self.axisAngle = tuple(axisAngle)
			assert len(self.axisAngle) == 2
		
		self.axisAngleCorrectionMode='New'
		#self.axisAngleCorrectionMode='Old'
		
		self.dataArray = N.zeros(size, dtype = RAD)
		self.dataCorr = N.zeros(size, dtype = RAD)
		self.maxLUT = maxLUT
		self.axisShifted = (0, 0) ## Shift of the hologram, for more info see the axisShift module
		self.micPyFlavour='Hologram'
		self.metaInfo = {}
		self.correctionWavelength=correctionWavelength
		try: 
			self.wavelength = self.correctionWavelength
		except:
			self.wavelength = None
		self.correctionLUTDatapath=correctionLUTDatapath
		
		if maxLUT > 256: 
			raise ValueError,"maxLUT is of type uint8, all values are modulo 256 (2**8)" 
		
		if correctionWavelength and not correctionLUTDatapath:
			raise ValueError,"LUTDatapath given but no wavelength!"
		
		if not correctionWavelength and correctionLUTDatapath:
			raise ValueError,"Wavelength given but no LUTDatapath!"
		
		if correctionWavelength and correctionLUTDatapath:
			self.correctionLUT=N.loadtxt(self.correctionLUTDatapath[self.correctionWavelength])
			self.maxLUT=255
			self.correction=True
		else:
			self.correction=False
								
	def __repr__(self):
		return 'Hologram of shape ' + str(self.size) + '\n' + \
			'Meta information: ' + repr(self.metaInfo) + '\n' + \
			repr(self.dataArray) + '\n'
	
	def getType(self):
		return self.dataArray.dtype
	
	def convert(self, newType):
		"""Converts hologram to a another type if necessary. Type can be 
		INT or RAD."""
		assert newType in [INT, RAD]
		if newType == INT:
			self.convertToGreyValues()
		elif newType == RAD:
			self.convertToRadians()
		else:
			raise EnvironmentError, 'Bad dtype'
			
	def convertToGreyValues(self):
		"""Converts the dataArray of the hologram to grey 
		values [0..self.maxLUT] and sets the dtype to uint8."""
		if self.getType() == INT:
			return
		elif self.getType() == RAD:
			self.dataArray = N.asarray(N.mod(self.dataArray, \
				2*N.pi)/(2*N.pi)*self.maxLUT, dtype = INT)
		else:
			raise EnvironmentError, 'Bad dtype'
	
	def convertToRadians(self):
		"""Converts the dataArray of the hologram to 
		radians [0,2pi) and sets the dtype to float32."""
		if self.getType() == RAD: 
			return
		elif self.getType() == INT:
			self.dataArray = N.asarray(self.dataArray, dtype = RAD)\
			*2 *N.pi/self.maxLUT
		else:
			raise EnvironmentError, 'Bad dtype'
		
	def getDataCorr(self):
		
		if self.correction:
			self.convertToRadians()
			self.dataArray= N.mod(self.dataArray, 2*N.pi)
			self.convertToGreyValues()
			
			self.dataCorr = self.correctionLUT[self.dataArray].astype(N.uint8)
			
			return self.dataCorr
		else:
			pass
		
			
	def show(self, slmWindow, checkWindow=None):
		""" Plots the hologram on wx-window of the SLM in a gray scale,
		according to LUT, it can also be shown in a checkWindow,
		the hologram shown here is named check, optional it is
		possible to apply an correction of the nonlinearity of the 
		SLM-LUT by a correction LUT
		
		Parameters
		----------
		slmWindow:	instance
					wx window of the SLM
		slmWindow:	instance
					wx window of the cleckWindow
		
		"""
				
		
		if self.correction:
			data = self.getDataCorr()
		else:
			self.convertToRadians()
			self.dataArray= N.mod(self.dataArray, 2*N.pi)
			self.convertToGreyValues()
		
			data = self.dataArray
		
		if checkWindow:
			checkWindow.displayArray(data)
		slmWindow.displayArray(data)
						
	def plot(self, newWindow=True):
		"""Plots the hologram with matplotlib.
		
		newWindow:	if True a new plot is set in a new window,
					if False, the last window created will be used
		type newWindow: boolean """
		h = self.copy()
		if h.getType() == INT:
			h.convertToRadians()
		
		if newWindow:
			P.figure()
		else:
			P.figure(num="Hologram Plot")

		P.imshow(N.mod(h.dataArray, 2*N.pi), cmap=P.cm.gray) #@UndefinedVariable
		
		if newWindow:
			P.colorbar()
			
	def plotFFT(self, newWindow=True):
		"""Plots the Fourier transform of the hologram.
		
		newWindow:	if True a new plot is set in a new window,
					if False, the last window created will be used
		type newWindow: boolean """
		h = self.copy()
		if h.getType() == INT:
			h.convertToRadians()
			
		if newWindow:
			P.figure()
			
		else:
			P.figure(num="Hologram Plot")
			
				
		P.imshow(N.abs(N.fft.ifftshift(N.fft.fft2(N.exp(1.j*N.fft.fftshift( \
			h.dataArray))))))
		P.colorbar()
		
	
	def saveAs(self, filename, addMetaInfo={}):
		"""Saves hologram in standardised HDF5 format.
	
		@type filename: String"""
		f = tables.openFile(filename+'.h5', mode='w', title='hologram')
		f.createArray(f.root, 'data', self.dataArray, 'data')
		f.setNodeAttr('/', 'MicPyFlavour', "Hologram")
		# store attributes
		meta = self.metaInfo.copy()
		meta.update(addMetaInfo)
		f.root.data.attrs.metaInfo = meta
		f.root.data.attrs.axisPosition = self.axisPosition
		f.root.data.attrs.axisAngle = self.axisAngle
		f.root.data.attrs.maxLUT = self.maxLUT
		f.root.data.attrs.correctionWavelength = self.correctionWavelength 
		f.root.data.attrs.correctionLUTDatapath = self.correctionLUTDatapath 
		f.close()
		
	def setData(self, array):
		"""Sets self.dataArray.
		
		@param data: array to be set.
		@type data: 2D NumPy array"""
		assert tuple(self.size) == tuple(array.shape)
		assert array.dtype == INT or array.dtype == RAD
		self.dataArray = array
	
	def setDataFlex(self, array, center=None):
		"""Sets self.dataArray. If array is smaller than the hologram's 
		dataArray, only those pixels around axisPosition are set.
		
		@param data: array to be set.
		@type data: 2D NumPy array
		@param center: point on SLM where the array will be centered
		@type center: 2-tuple
		"""
		
		if center:
			x0,y0 = center
		else:
			x0,y0 = self.axisPosition
		
		if array.dtype == INT:
			self.convertToGreyValues()
		elif array.dtype == RAD:
			self.convertToRadians()
		else:
			raise AssertionError
		for a, b in zip(list(self.size), list(array.shape)):
			assert a >= b
		ax, ay = array.shape
		xstart = x0 - ax/2
		xend = xstart + ax
		ystart = y0 - ay/2
		yend = ystart + ay
		self.dataArray[xstart:xend, ystart:yend] = array[:]
			
	def copy(self):
		"""Returns a copy of the hologram.
		
		@return: Hologram object"""
		holo = Hologram(self.size, self.axisPosition, self.axisAngle, self.maxLUT,self.correctionWavelength,self.correctionLUTDatapath)
		for i in self.__dict__.keys():
			data = self.__dict__[i]
			if type(data) == type(str()):
				holo.__dict__[i] = "".join(list(data))
			else:
				holo.__dict__[i] = copy.deepcopy(data)
		return holo
	
	def getCoordinateSystem(self, center=None):
		if not center: center = self.axisPosition
				
		x,y = N.indices(self.size, dtype = RAD)
		
		if self.axisAngleCorrectionMode=='Old':
			x = (x-center[0])*N.cos(self.axisAngle[0])
			y = (y-center[1])*N.cos(self.axisAngle[1])
		elif self.axisAngleCorrectionMode=='New': 
			x=(x-center[0])
			y = (y-center[1])
			pol=self.axisAngle[0]
			az=self.axisAngle[1]
			x = -N.sin(az)*(y*N.cos(az)-x*N.sin(az))+N.cos(az)*N.cos(pol)*(x*N.cos(az)+y*N.sin(az))
			y = N.cos(az)*(y*N.cos(az)-x*N.sin(az))+N.sin(az)*N.cos(pol)*(x*N.cos(az)+y*N.sin(az))
				
		return x, y
	
	def getCoordinateSystemKSpace(self):
		center = tuple(i/2 for i in self.size)
				
		kx,ky = N.indices(self.size, dtype = RAD)
		
		if self.axisAngleCorrectionMode=='Old':
			kx = (kx-center[0])/N.cos(self.axisAngle[0])
			ky = (ky-center[1])/N.cos(self.axisAngle[1])
		elif self.axisAngleCorrectionMode=='New': 
			kx=(kx-center[0])
			ky = (ky-center[1])
			pol=self.axisAngle[0]
			az=self.axisAngle[1]
			kx = -N.sin(az)*(ky*N.cos(az)-kx*N.sin(az))+N.cos(az)/N.cos(pol)*(kx*N.cos(az)+ky*N.sin(az))
			ky = N.cos(az)*(ky*N.cos(az)-kx*N.sin(az))+N.sin(az)/N.cos(pol)*(kx*N.cos(az)+ky*N.sin(az))
				
		return kx, ky
	
	def add(self, summand):
		"""Adds the phase values of another hologram.
		
		@param summand: Hologram to be added pixelwise
		@type summand: Hologram"""
		add(self, summand, out=self)
		return self
	
	def __add__(self, summand):
		return add(self, summand)
	
	def multiply(self, factor, weighting=(1.0,1.0)):
		"""Multiplication with another hologram.
		
		The mathematical operation is
			N.angle(weighting[0] * N.exp(1.j * self.dataArray) + \
			weighting[1] * N.exp(1.j * factor2.dataArray))
		
		@type factor: Hologram
		@param weighting: Weighting of holograms
		@type weighting: 2-tuple"""
		multiply(self, factor, weighting, self)
		return self
	
	def __mul__(self, factor):
		return multiply(self, factor)
		
	def invert(self):
		"""inverts all gray values
		"""
		
		self.convertToGreyValues()
		self.dataArray += -self.maxLUT+1
		self.dataArray *=-1 
			
		return self
						
	def randomMaskEncoding(self, hologram, weighting=0.5, out=None):
		"""Random Mask encoding for two holograms.
		
		If more than two holograms are to be encoded, use 
		Holograms.randomMaskEncoding().
		
		Taken from Spalding, Courtial, Di Leonardo - Holographic optical 
		tweezers.
		
		@type hologram: list of Hologram instances
		@param weighting: Weighting of hologram assigned in parameter
		hologram. If e.g. 0.5, 50% of pixels are used for hologram.
		@type weighting: float
		@param out: Optional output hologram. If given, no hologram is returned."""
		assert self.size == hologram.size
		assert self.getType() == hologram.getType()
		mask = N.random.random_sample(self.size)
		phi = N.where(mask > weighting, self.dataArray, hologram.dataArray)
		if out:
			assert out.size == self.size
			out.dataArray = phi
		else:
			retHolo = self.copy()
			retHolo.dataArray = phi
			return retHolo
	
	def setZero(self):
		"""Sets all values of dataArray to zero."""
		self.dataArray = N.zeros(self.size, dtype=RAD)
		
	def setPhase(self,phase):
		'''generates a Hologram with the same phase everywhere
		
		@param phase: the phase set to every pixel 
		@type phase: float
		'''
		self.convertToRadians()
		self.dataArray[:] = phase
		
		return self
		
	def genRNDHologram1(self):
		'''Generates a Hologram with random phases '''
				
		randomArr=N.random.rand(self.size[0],self.size[1]) * 2 * N.pi
		self.dataArray= randomArr.astype(N.float32)
						
		return self
	
	def genRNDHologram2(self, phase= N.pi):
		'''Generates a Hologram with one Phase randomly distributed
		
		@param phase: 	the phase set to Random pixels in RAD
		@type phase: 	float'''
								
		randomArr=N.random.randint(2,size=(self.size[0],self.size[1])) * phase
		
		self.dataArray= randomArr.astype(N.float32)
						
		return self
			
	
	def generateFresnelZonePlate(self, radius, center=None, phase=0.0):
		"""Generates a zone plate phase pattern.
		
		Refer to http://en.wikipedia.org/wiki/Fresnel_zone_plate for more
		information.
		
		@param radius: Radius of the inner zone in pixels.
		@param center: Position of the center of lens in pixels.
		@type center: 2-tuple
		@param phase: Phase shift at center of lens.""" 
		if center:
			x0,y0 = center
		else:
			x0,y0 = self.axisPosition
		self.convertToRadians()
		x,y=self.getCoordinateSystem(center=[x0,y0])
		r = N.sqrt(x**2+y**2)
		phi = N.pi * ((1+N.cos(1.0/radius*r**2))/2 - 1) + phase
		self.dataArray = phi
		return self

	def generateFresnelLens(self, phaseShift, radius, center = None, \
		phaseOffset = 0.0):
		"""Generates a Fresnel lens phase pattern.
		
		@param phaseShift: Phase shift in radians of the lens in the center
		with reference to the shift at its border defined by radius.
		@param radius: Radius of the lens in pixels.
		@param center: Position of the center of lens in pixels.
		@type center: 2-tuple or list of 2-tuples for multiple lenses.
		@param phaseOffset: Phase shift at center of lens.""" 
		if center:
			if (type(center) == type([]) and len(center) == 2) or \
				type(center) == type(()):
					centerIndices = [center]
			else:
				for c in center:
					assert type(c) == type(())
				centerIndices = center
		else:
			centerIndices = [self.axisPosition]
		self.convertToRadians()
		self.dataArray[:] = 0.0
		for x0, y0 in centerIndices:
			x,y=self.getCoordinateSystem(center=[x0,y0])
			r = N.sqrt(x**2 + y**2)
			lens = N.nan_to_num(phaseShift - phaseShift * (r / radius)**2 + \
				phaseOffset)
			self.dataArray += lens
		return self
	
	def generateFresnelLensLS(self, phaseShift, radius, center = None, \
		phaseOffset = 0.0, direction='y'):
		"""Generates a Fresnel lens phase pattern.
		
		@param phaseShift: Phase shift in radians of the lens in the center
		with reference to the shift at its border defined by radius.
		@param radius: Radius of the lens in pixels.
		@param center: Position of the center of lens in pixels.
		@type center: 2-tuple or list of 2-tuples for multiple lenses.
		@param phaseOffset: Phase shift at center of lens.""" 
		if center:
			if (type(center) == type([]) and len(center) == 2) or \
				type(center) == type(()):
					centerIndices = [center]
			else:
				for c in center:
					assert type(c) == type(())
				centerIndices = center
		else:
			centerIndices = [self.axisPosition]
		self.convertToRadians()
		self.dataArray[:] = 0.0
		for x0, y0 in centerIndices:
			x,y=self.getCoordinateSystem(center=[x0,y0])
			if direction=='y':
				r = y
			else:
				r = x
			lens = N.nan_to_num(phaseShift - phaseShift * (r / radius)**2 + \
				phaseOffset)
			self.dataArray += lens
		return self
	
	def generateFresnelLensArray(self, phaseShift, radius, n, m, dn = None, \
		dm = None, phaseOffset = 0):
		"""Generates a Fresnel lens array."""
		self.convertToRadians()
		if dn == None:
			dn = self.size[0] / (n+1)
		if dm == None:
			dm = self.size[1] / (m+1)
		centers = [((a+1)*dn,(b+1)*dm) for a,b in N.ndindex(n, m)]
		self.generateFresnelLens(phaseShift, radius, centers, phaseOffset)
		return self

	def genCylindricalLens(self, phaseLens, tiltAngle=None, \
			lLens=None, wLens=None, center=None):
		''' Generates a cylindrical lens phase pattern
		
		BUG: the center line is modulated a bit to high, so there is a 2Pi shift,
		solution: add a line of surrounding pixels, but how ? 
		
		@param phaseLens: 	Maximum phase difference (in RAD) of the lens. 
							Maximum shift is achieved in center .
		@type phaseLens:	float
		@param tiltAngle: 	if None the curve of the cylindircal lens is along 
							x-axis, to rotate counterclockwise insert angle in degree
		@type tiltAngle:	float 
		@param lLens: 		length of the lens following the curve, 
							if None it symmetrically fits on the SLM
		@param wLens: 		width of the lens perpendicular to the curve, 
							if None it's not cut of
		@param center: 		Position of the center of lens in pixels.
		type center: 		2-tuple
		'''
		
		self.convertToRadians()
				
		if not tiltAngle: tiltAngle = 0
		if not center:	center = self.axisPosition
		if not lLens:	lLens = self.size[0]/2 + min(center[0],self.size[0]-center[0])
		if not wLens:	wLens = self.size[1]
				
		x,y=self.getCoordinateSystem(center=center)
		
		tiltAngle = tiltAngle*N.pi/180
		tiltX = x * N.cos(tiltAngle) - y* N.sin(tiltAngle)
		tiltY = y * N.cos(tiltAngle) + x* N.sin(tiltAngle)
						
		cylLens = phaseLens * (1 - (tiltX / lLens)**2)
				
		self.dataArray = N.where(N.logical_and(abs(wLens)>=abs(tiltY),\
		abs(lLens)>=abs(tiltX)), cylLens,0)
		
		
		
		return self
	
	def genGrating(self, px, py, mirror=False, slope=True, maxPhase= True, phase=0.0):
		"""Generates the same grating as 
		self.generateBlazedGrating,
		or as
		self.genGratingWOSlope
		but uses different variables. 
		In this way the grating in x and y direction can be steered separately.
		
		Warning: Calculation of pGr aGr and is wrong! (x and y direction can not be steered separately!!!!) I didn't change it to avoid manipulation of running microscopes or scripts. 
		See method "genGrating" in class "MiserbHologram" for correct calculation of pGr and aGr!	 
		
		NOTE: 	if slope is True see self.generateBlazedGrating 
				if slope is False see self.genGratingWOSlope
		
		Parameters
		----------
		px :	float
				period of grating in x - direction, in pixels
		py:		float
				period of grating in y - direction, in pixels
		mirror:	boolean
				due to the arctan, the angle of the grating can only be
				
		slope:  boolen	
				if True the grating is generated according to self.generateBlazedGrating
				if False the grating is generated as in self.genGratingWOSlope
		maxPhase, phase: see genGratingWOSlope or generateBlazedGrating depending on slope
				
		Returns
		----------
		self:	N.array
				Array of size self.size which is a blazed grating
		"""
		px=float(px)
		py=float(py)
		
		if px == 0:
			aGr = 90
		else:
			aGr = N.arctan2(py,px)/N.pi*180
			
		
		pGr = N.sqrt(px**2+py**2)/1.0
			
		if slope:
			self.generateBlazedGrating(pGr, aGr, phase)
		else:
			self.genGratingWOSlope(pGr,aGr,maxPhase, phase)
		
		return self
	
	def genGratingWOSlope(self,period,angle=0.0,maxPhase=True, phase=0.0):
		"""Generates the phase pattern of a blazed grating.
		other then genGrating and generateBlazedGrating it does
		not work with "N.mod" and therefore no overall slope
		exists 
		CAUTION: here maxPhase and phase have to be given in grey values 
		
		NOTE: if the angle isn't zero this method takes quite a while 
		Parameters
		----------
				
		period: 	integer
					Period of the grating in pixels
		phase: 		integer
					Phase offset in greyValues
		maxPhase:	integer
					max phase difference within a period
					if True it is set to  self.maxLUT-1
		angle: 		float
					Angle of the grating in degrees, clockwise
		"""
		if maxPhase== True:
			maxPhase = self.maxLUT-1
		self.convertToGreyValues()
		one=list(N.linspace(phase,phase+maxPhase\
			,period,endpoint=False).astype(N.uint8))
		bigSize=int(N.sqrt((self.size[1]**2+self.size[0]**2))+1)
		theRow=one*int((bigSize/period)+1)
		theRow=N.array(theRow)
		
			
		if angle == 90:
			theRow=theRow[0:self.size[0]]
			for i in range(self.size[1]):
				self.dataArray[:,i]=theRow
		
		elif angle != 0. :
			theRow=theRow[0:bigSize]
			bigArray=N.zeros((bigSize,bigSize))
			for i in range(bigSize):
				bigArray[i,:]=theRow
			angle = angle/180.*2*N.pi
			for i in range(self.size[0]):
				for j in  range(self.size[1]):
					self.dataArray[i,j] = \
						bigArray[N.floor(i*N.cos(angle)+j*N.sin(angle)),\
								N.floor(j*N.cos(angle)-i*N.sin(angle))]
		else:
			theRow=theRow[0:self.size[1]]
			for i in range(self.size[0]):
				self.dataArray[i,:]=theRow

			
		return self 
		
	def generateBlazedGrating(self, period, angle=0.0, phase=0.0):
		"""Generates the phase pattern of a blazed grating.
				
		@param period: Period of the grating in pixels.
		@param angle: Angle of the grating in degrees.
		@param phase: Phase shift in degrees
		"""
		self.convertToRadians()
		if period != 0:
			x,y=self.getCoordinateSystem(center=[0,0])
			angle *= N.pi/180.0
			phase *= N.pi/180.0
			phi = 2*N.pi/period*(N.sin(angle)*x + N.cos(angle)*y) + phase
			self.dataArray = RAD(phi)
		else:
			self.dataArray[:] = 0
		return self
	
	def generateAzimuthalPhase(self, phaseshifts=1.0, center=None, phase=0.0):
		"""Generates an azimuthal phase pattern.
		
		@param phaseshifts: Number of phase shifts over 360 degree.
		@param center: Position of the center of lens in pixels.
		@type center: 2-tuple
		@param phase: Phase shift offset.""" 
		if not center:	center = self.axisPosition
		
		self.convertToRadians()
		x,y=self.getCoordinateSystem(center=center)
		theta = N.arctan2(y,x)
		phi = N.angle(N.exp(1.j*phaseshifts*theta)).astype(RAD) + phase
		self.dataArray = phi
		return self
	
	
	
	def phaseStep(self, sec=180, rotate=0, repAng=360, center=None):
		''' generates a pi phase step in the specified section of the hologram
		
		param sec:		size of an interval in degree where the pixel values are set to pi
		param rotate:	angle in degree by which the section is rotated around the center
		param repAng:	angle after which the section repeats (360 means only one section on hologram)
		types:			float
		
		param center: 		Position of the center of axis in pixels.
		type center: 		2-tuple
		'''
		
		if not center: center=self.axisPosition
		
		# generate a  hologram mask with 0 and 1 which represents the areas where the pi shift will be generated
		piStepMask = self.setMasks().sector(sec, rotate+180, repAng, center=center)
		
		self.convertToRadians()
		x,y=self.getCoordinateSystem(center=center)
		phi = N.angle(N.exp(1.j*(piStepMask*N.pi))).astype(RAD)
		self.dataArray = phi
		return self
		
	
	
	def generateSpotsInFourierPlane(self, positions, f, wavelength=1064e-9, \
		pixelSize=8e-6, magnification=1.0, method='SR'):
		"""Generates a spot in the Fourier plane by "superposition of prisms and 
		lenses".
		
		Taken from Spalding, Courtial, Di Leonardo - Holographic optical 
		tweezers.
		
		@param position: position of the spot in the Fourier plane in meters
		@type position: NumPy array of shape (3,n) for n traps
		@param f: focusing length of Fourier-transforming lens
		@param wavelength: wavelength in meters
		@param pixelSize: Pixel size of hologram in meters. Default is 8 um.
		@type pixelSize: float
		@param magnification: Magnification of the SLM pattern into 
		the object plane of the Fourier-transforming lens. Magnification can
		either be a scalar which scales x and y entries of the position vector 
		with reference to the origin, or it can be a transformation matrix of
		shape (3,3). Default is 1.0.
		@type magnification: float or NumPy.matrix
		@param method: 'RM' = random mask encoding, 'S' = superposition, 
		'SR' = random superposition"""
		assert positions.shape[0] == 3
		assert positions.ndim == 2
		pos = positions.copy()
		self.convertToRadians()
		
		if N.isscalar(magnification):
			matrix = N.matrix([[1./magnification,0.,0.], \
				[0.,1./magnification,0.], [0.,0.,1./magnification**2]])
		else:
			assert magnification.shape == (3,3)
			matrix = N.asmatrix(magnification, dtype=RAD)
		posFP = N.asarray((pos.T * matrix).T, dtype=RAD)
		
		x,y=self.getCoordinateSystem(center=self.axisPosition)
		x_holo = x*pixelSize
		y_holo = y*pixelSize
		
		if method == 'RM': # random mask encoding
			holoList = [self.copy() for _ in xrange(posFP.shape[1])]
			for i in xrange(posFP.shape[1]):
				x_spot, y_spot, z_spot = posFP[:,i]
				holoList[i].dataArray = \
					N.pi*z_spot/(wavelength*f**2)*(x_holo**2+y_holo**2)+ \
					2*N.pi/(wavelength*f)*(x_holo*x_spot+ y_holo*y_spot)
			randomMaskEncoding(*holoList, out = self)
		
		if method == 'S': # superposition of prisms and lenses
			out = N.zeros(self.size, dtype=N.complex64)
			for x_spot, y_spot, z_spot in posFP.T:
				delta = N.pi*z_spot/(wavelength*f**2)*(x_holo**2+y_holo**2)+ \
					2*N.pi/(wavelength*f)*(x_holo*x_spot+ y_holo*y_spot)
				N.add(out, N.exp(1.j*delta), out)
			self.dataArray = N.angle(out).astype(RAD)
			
		if method == 'SR': # random superposition
			out = N.zeros(self.size, dtype=N.complex64)
			for x_spot, y_spot, z_spot in posFP.T:
				delta = N.pi*z_spot/(wavelength*f**2)*(x_holo**2+y_holo**2)+ \
					2*N.pi/(wavelength*f)*(x_holo*x_spot+ y_holo*y_spot)
				N.add(out, N.exp(1.j*delta), out)
				N.add(out, N.random.random_sample(), out)
			self.dataArray = N.angle(out).astype(RAD)
		
		return self
	
	def generateGSHologram(self, im, n = 100, useTarget = 1, useDiff = 1, \
			targetEff = 0.85, minDiff = 0.0005, startHolo = None):
		"""Generates a phase hologram using an implementation of the 
		Gerchberg-Saxton algorithm.
		
		Adds a key 'reconstruction' to metaInfo that is the final reconstruction 
			of the image (equal to iFT{e^(i*dataArray)})
			
		Adds a key 'powerEfficiency' to metaInfo that contains a matrix of the 
			calculated efficiency (in arbitrary units) of the hologram for each 
			iteration
			
		powerEfficiency can be used to keep track of the convergence of the 
			algorithm. The GS algorithm has always improved power efficiency w/ 
			exponential decay in tests, but it is possible that power efficiency
			may not increase monotonically, in which case it may not be desirable
			to use minDiff. The function for calculating the efficiency also assumes
			that the image is mostly binary, composed of min and max values.
		
		@param im: the image to be reconstructed by the hologram (should be the
			same size as the hologram) 
		@type im: 2D NumPy array of integers or floats (the array is automatically 
			normalized from 0 to 1 by dividing by the maximum value) 
		@param n: the maximum number of iterations for the algorithm
		@param useTarget: stop the algorithm if the calculated efficiency of the 
			current hologram reaches a certain target
		@param useDiff: stop the algorithm if the calculated efficiency of the 
			hologram does not improve by a certain minimum amount
		@param targetEff: the target efficiency at which the algorithm can be 
			set to stop
		@param minDiff: the minimum improvement in the efficiency at which the 
			algorithm can be set to stop
		@param startHolo: Optional hologram the iteration starts with."""
		
		assert self.size == im.shape
		self.convertToRadians()
		
		# normalize the image for the range 0-1
		image = im.astype(float) / im.max()
		amp = N.fft.fftshift(image)
		if startHolo:
			ph = startHolo.dataArray
		else:
			ph = N.random.rand(amp.shape[0], amp.shape[1])
			ph = (ph - 0.5)*2*N.pi
		current = amp * N.exp(1j*ph)
		
		# keep track of the convergence of the algorithm
		powerFraction = N.zeros(n)
		# The GS algorithm usually improves power efficiency w/ exponential decay	
		
		prevEff = 0
		improvement = 1
		k = 0
		while (k < n and (prevEff < targetEff or not useTarget) and \
			   (improvement > minDiff or not useDiff)):
			# improvement > minDiff can cause problems if the GS does not improve 
			# efficiency with an exponential decay as it has in tests	
			ft = N.fft.fft2(current)
			holo = N.angle(ft)
			ftph = N.exp(1j*holo)
			ift = N.fft.ifft2(ftph)
			ph = N.angle(ift)
			
			mag = N.abs(ift)
			# standard GS coefficient replacement
			current = amp*N.exp(1j*ph)
			
			# calculate power fraction
			powerInImage = N.sum(N.power(mag,2)*amp)
			powerFraction[k] = powerInImage
			improvement = powerInImage - prevEff
			prevEff = powerInImage
			k += 1
			
		self.metaInfo['reconstruction'] = ift
		self.metaInfo['powerEfficiency'] = powerFraction[:k].copy()
		self.dataArray = N.asarray(holo, RAD)
	
	def generateDividedHologram(self,phase):
		"""Generates a Hologram with a phase=0 in lower half 
		and phase=phase in the upper half
		:type phase: 	RAD"""
		
		xDim=self.dataArray.shape[0]
		yDim=self.dataArray.shape[1]
		self.dataArray=N.concatenate((N.ones((1*xDim/2,yDim),RAD),N.zeros((1*xDim/2,yDim),RAD)))*phase
			
	def genAxicon(self, period, rAxicon=None, center=None):
		'''Generates an axicon phase pattern.
		
		param period: 		Pixels per 2pi shift.
		param rAxicon: 		radius of the axicon, if it is None, it is set that 
							the whole axicon exactly fits on the SLM
		param center: 		Position of the center of lens in pixels.
		type center: 		2-tuple
		'''
		if not center: center = self.axisPosition
		if not rAxicon:	
			rmin1 = N.min([self.size[0]-center[0]-5,self.size[1]-center[1]-5]) #distance to upper border
			rmin2 = N.min([center[0]-5,center[1]-5]) # distance to lower border
			rAxicon = N.min([rmin1, rmin2])
		
		self.convertToRadians()
		
		x,y=self.getCoordinateSystem(center=center)
		
		r = N.sqrt(x**2+y**2)
		axicon = N.mod(-r, period) / float(period) * 2*N.pi
		axicon = N.where(r < rAxicon,axicon, 0)
				
		self.dataArray = axicon.astype(N.float32)
		return self
	
#	def genBesselMask(self, pAx, pixelPitch, wavelength, refIndex, zLength, zCentre, rLP, magnification, center=None):
#		
#		NA = refIndex*N.sin(N.arctan(wavelength / (pAx * pixelPitch)))
#		NASLM=NA*magnification
#		
#		zLengthSLM=zLength*10**-6/magnification**2
#		
#		zStart=zCentre-zLength/2.0  # in microns
#		zStartSLM = zStart*10**-6/magnification**2  # in meters
#		rin=zStartSLM/(refIndex*pixelPitch/NASLM)
#		# rin=zStart/(1.33*magnification*pixelPitch/NA)
#		if rin < 0:
#			rin=0.0
#			info('Bessel Beam: Beam to long: rin set to 0.')
#		deltaR=zLengthSLM/(refIndex*pixelPitch/NASLM)
#		
#		hologramPosition=[center[0], center[1]]
#		
#		self.hMask = Mask(self.size, self.axisAngle = None, self.axisPosition)
#		self.hMask=self.hMask.circle(rin, deltaR,center=hologramPosition)#/N.sqrt(r)
#		
#		
#		self.hMask=self.setMasks().lowPass(self.hMask, rLP)
#		self.hMask=self.setMasks().random(self.hMask)
#		
#		#store data array
#		self.dataArray=self.hMask
#		
#		return self
			
	def genRectBessel(self, pAx, pixelPitch, rLP, wavelength, refIndex, zLength, zCentre, gaussFilter, magnification, sampleFactor, center=None):
		self.convertToRadians()
		
		kx,ky=self.getCoordinateSystemKSpace()
		dkx=2*N.pi/(self.size[0]*pixelPitch)/sampleFactor
		dky=2*N.pi/(self.size[1]*pixelPitch)/sampleFactor
		kr=N.sqrt((kx*dkx)**2+(ky*dky)**2)
		
		k0=2.0*N.pi/wavelength
		kz=N.sqrt(N.array(k0**2-kr**2,dtype=complex))

		zCentreSLM=zCentre*10**-6/magnification**2
		zLengthSLM=zLength*10**-6/magnification**2
		gaussFilterSLM=gaussFilter*10**-6/magnification**2
		
		NA = refIndex*N.sin(N.arctan((1/magnification)*wavelength / (pAx * pixelPitch)))
		info('NA= '+str(NA))
		#NAMaxSLM=gaussFilter*magnification
		NASLM=refIndex*N.sin(N.arctan(wavelength / (pAx * pixelPitch)))
		
		kz0=k0*N.sqrt((1-NASLM**2))	
		#kzMin=k0*N.sqrt((1-NAMaxSLM**2))		
		self.EFieldFT=(zLengthSLM/kz)*N.sinc(((kz-kz0)*zLengthSLM/2)/N.pi)*N.exp(1j*(kz-kz0)*zCentreSLM)*N.exp(-(kz-kz0)**2*gaussFilterSLM**2/4)
		plt.figure()
		plt.imshow(N.abs(self.EFieldFT))
		#self.hannFilter=0.5*(1+N.cos((kz-kz0)*N.pi/(kzMin-kz0)))*((kz>(kzMin))*1.0)*((kz<(2*kz0-kzMin))*1.0)
		#self.EFieldFT=(zLengthSLM/kz)*N.sinc(((kz-kz0)*zLengthSLM/2)/N.pi)*N.exp(-1j*(kz-kz0)*zSLM)*self.hannFilter
		info('EFieldFT_max= '+str(self.EFieldFT.max()))
		self.EField=N.fft.ifftshift(N.fft.fft2(N.fft.fftshift(self.EFieldFT)))
		
		sizePart0=self.size[0]/sampleFactor
		sizePart1=self.size[1]/sampleFactor
		
		EFieldAbs=N.abs(self.EField[(sampleFactor-1)*sizePart0/2:(sampleFactor+1)*sizePart0/2,(sampleFactor-1)*sizePart1/2:(sampleFactor+1)*sizePart1/2])
		EFieldAbs=EFieldAbs/EFieldAbs.max()

		EFieldAngle=-N.angle(self.EField[(sampleFactor-1)*sizePart0/2:(sampleFactor+1)*sizePart0/2,(sampleFactor-1)*sizePart1/2:(sampleFactor+1)*sizePart1/2])	
				
		EFieldAbs=misc.imresize(EFieldAbs,self.size)
		EFieldAngle=2.0*N.pi*misc.imresize(EFieldAngle,self.size)/255.0
				
	#self.test1=EFieldAbs
	#self.test2=EFieldAngle
				
		hologramPosition=[center[0], center[1]]
		shiftX=N.round(self.size[1]/2-hologramPosition[1])
		shiftY=N.round(self.size[0]/2-hologramPosition[0])
		EFieldAbs=ndimage.interpolation.shift(EFieldAbs,[-shiftY,-shiftX])

		EFieldAngle=ndimage.interpolation.shift(EFieldAngle,[-shiftY,-shiftX])

		self.hMask_rB=(EFieldAbs**0.5)
		plt.figure()
		plt.imshow(self.hMask_rB)
		self.hMask_rB=self.setMasks().random(self.hMask_rB) #create a mask object and then randomize it					
		
				
		self.dataArray=N.array(EFieldAngle,dtype=RAD)  # final thing before further modifications
		
		return self
		
	def generateFromZernikePolynomials(self, coefficients, size=None, order=12):
		"""Generates a hologram from an array of Zernike polynomials weighted 
		with coefficients. 
		"""
		assert coefficients.ndim == 1
		self.convertToRadians()
		if size == None:
			size = self.size
		zp = zernikePolynomials(size, order=order, scale=1.0)
		phase = N.sum(zp * coefficients.reshape((-1,1,1)), axis=0)
		self.setDataFlex(phase.astype(RAD))
		return self
	
	def setMasks(self, size=None, axisAngle=None, axisPosition=None, store=False):
		""" generates an instance of the Mask class 
		
		:param size:: 		size of the mask (height, width), by default same as hologram size
		:type size:: 		2-tuple int
		:param axisAngle:: 	Angle between axis of incident and reflected ray in 
							radians. The first entry is the polar angle and the second the azimuth with respect to x. By default same as hologram axisAngle
		:type axisAngle:: 	2-tuple
		:param axisPosition:: 	Indices of masks, where optical axis is
								located. By default same as hologram axisPosition
		:type axisPosition:: 	2-tuple 
		:param store:: 			if False the instance is NOT stored but only 
								returned, 
								if True it is stored ONLY stored in self.Mask but nothing
								is returned, note that in this case it has to be reinitialized
								for changes in axisPosition and -Angle to come into affect
		:type store::			boolean """
		
		if not size: size = self.size
		if not axisAngle: axisAngle = self.axisAngle
		if not axisPosition: axisPosition = self.axisPosition
		
		mask = Mask(size, axisAngle, axisPosition)
		
		if store:		
			self.Mask = mask
		else:
			return mask
				
	def maskMultiply(self, mask):
		"""Multiplication of the elements of the hologram with
		the elements of mask
		CAUTION:
		The mask isn't being converted here, do this yourself if needed!
		Output type is same as self input type
				
		param mask:  	an array of the same shape as the hologram, or an integer
						that shell be multiplied with the hologram 
		type mask:   	array or integer
		"""
		
		self.convertToRadians()
		
		if not N.isscalar(mask):
			assert mask.shape[0] == self.size[0]
			assert mask.shape[1] == self.size[1]
			
		self.dataArray=N.multiply(N.mod(self.dataArray,2*N.pi),mask).astype(RAD)
				
		return self
		
	def maskedRandom(self, clipHologram, higher=True):
		""" Generates a random pixel distribution density array and compares 
		it with the given hologram, at pixels with random phase higher (or lower)
		than the given one the value is set to clipHologram, elsewhere to not changed 
		CAUTION:
		Nothing is being converted here, do this yourself before using this module!
		output type is same as self input type
		
		param higher: 		if True, the pixel values that are higher than the 
							random ones are set to clipHologram
							if False, the pixel values that are lower than the 
							random ones are set to clipHologram
		type higher:		boolean
		param clipHologram: Hologram for the pixels to be changed
		"""
		
		dataType=self.getType()
				
		if N.isscalar(clipHologram):
			value = clipHologram
			clipHologram = self.copy()
			clipHologram.dataArray[:] = value
		elif type(clipHologram)==N.ndarray:
			assert clipHologram.shape[0] == self.size[0]
			assert clipHologram.shape[1] == self.size[1]
			value = clipHologram
			clipHologram = self.copy()
			clipHologram.dataArray = value
		else:
			assert clipHologram.size == self.size
		if higher:
			a=1
		else:
			a=-1
			
		randomArr=N.random.rand(self.size[0], self.size[1])*2*N.pi
		mask=N.where(a*self.dataArray > a*randomArr)
		self.dataArray[mask]=clipHologram.dataArray[mask].astype(dataType)
		
		return self
						
	def maskedClip(self, clipHologram, mask):
		"""Returns a new hologram with pixel values of clipHolgram
		where mask is True.
		CAUTION:
		The mask isn't being converted here, do this yourself if needed!
		Output type is same as self input type
		
		@param clipHologram: Hologram for the pixels outside a circle of radius.
		@param mask: Boolean array of shape self.size"""
		clipHologram.convert(self.getType())
		if N.isscalar(clipHologram):
			self.dataArray[mask] = clipHologram
		else:
			self.dataArray[mask] = clipHologram.dataArray[mask]
		return self
			
		
	def circularClip(self, clipHologram, radius=None, center=None):
		"""Returns a new hologram with pixels values of clipHolgram
		outside or inside a specified circle. The clipHologram can also be a scalar value in
		RAD. This method can be used to apply an circular aperture to a hologram.
		
		@param clipHologram: Hologram for the pixels in- or outside a circle of radius.,
							can also be a scalar, given in RAD
		@param radius: Radius of the circle in pixels. If radius is negative,
		the inner area of the specified circle will be filled with the clipHologram.
		@param center: Position of the center of circle in pixels, if NONE, axis
		center is used
		@type center: 2-tuple"""
		
		if not center:	center = self.axisPosition
		if not radius:	
			radius = -N.min([self.size[0]-center[0]-5,self.size[1]-center[1]-5])
		
		self.convertToRadians()
		
		if not N.isscalar(clipHologram):
			clipHologram.convertToRadians()	
			assert clipHologram.size == self.size
		
		x,y=self.getCoordinateSystem(center=center)
		
		if radius>=0:
			mask = N.where(x**2+y**2>radius**2)
		else:
			mask = N.where(x**2+y**2<radius**2)
		
		if N.isscalar(clipHologram):
			self.dataArray[mask] = clipHologram
		else:
			self.dataArray[mask] = clipHologram.dataArray[mask]
			assert clipHologram.size == self.size
					
		return self
			
		if N.isscalar(clipHologram):
			self.dataArray[mask] = clipHologram
		else:
			self.dataArray[mask] = clipHologram.dataArray[mask]
			assert clipHologram.size == self.size
		return self
	
	def ringClip(self, clipHologram, radius, width, center=None):
		"""Returns a new hologram with pixels values of clipHolgram
		on a ring specified by its inner radius and width. This method can be 
		used to generate a Bessel beam.
		
		@param clipHologram: Hologram for the pixels on the specified ring. If
		clipHologram is a scalar, this constant value is assigned, done in RAD.
		@param radius: Inner radius of the ring in pixels.
		@param width: Width of the ring in pixels.
		@param center: Position of the center of ring in pixels.
		@type center: 2-tuple""" 
		if not center: 
			center = self.axisPosition
		
		self.convertToRadians()
		
		if N.isscalar(clipHologram):
			value = clipHologram
			clipHologram = self.copy()
			clipHologram.dataArray[:] = value
		else:
			clipHologram.convertToRadians()
			assert clipHologram.size == self.size
		
						
		x,y=self.getCoordinateSystem(center=center)
		
		self.dataArray = N.where(N.logical_and( \
			x**2+y**2>radius**2, \
			x**2+y**2<(radius+width)**2), \
			clipHologram.dataArray, self.dataArray)
		
		return self
	
	def rectangularClip (self,clipHologram, X, Y, \
						center=None, Rad=True, Invert=False):
		"""Returns a new hologram with pixels values of clipHolgram
		within a rectangle at position x to x+dx and y to y+dy and the old values
		outside.
		
		Parameters
		----------
		clipHologram:	numpy array or float
						Hologram for the pixels in the rectangle, if it is a scalar, 
						this constant value is assigned, done in dtype Type.
		X =(x, dx):		2-tuple of integers
						x: position of pixel on x axis where the rectangle begins
						dx: height of rectangle (positive -> under, negative -> over of x)
		Y = (y, dy):	2-tuple of integers
						y: position of pixel on y axis where the rectangle begins
						dy: width the rectangle (positive -> right, negative -> left of y)
		center:	2-tuple
				Position of the center the coordinate system, 
				if NONE, axis center is used
		Rad:	boolean 
				if True, the clipHologram is assumed to be given as radians
				if False, it is assumed to be display values between 0 and maxLUT
		Invert:	if True the clipHologram is placed outside the rectangle and the old Values within"""
				
				
		if not center: 
			center = self.axisPosition
		
		if Rad:
			self.convertToRadians()
		else:
			self.convertToGreyValues()

		
		if N.isscalar(clipHologram):
			value = clipHologram
			clipHologram = self.dataArray.copy()
			clipHologram[:] = value
		else:
			assert list(clipHologram.shape) == self.size
			
		x,y=self.getCoordinateSystem(center=center)
		
		
		if not Invert:
			self.dataArray[X[0]:X[0]+X[1],Y[0]:Y[0]+Y[1]] = clipHologram[X[0]:X[0]+X[1],Y[0]:Y[0]+Y[1]]
		else:
			dataCopy= self.dataArray[X[0]:X[0]+X[1],Y[0]:Y[0]+Y[1]] 
			self.dataArray=clipHologram
			self.dataArray[X[0]:X[0]+X[1],Y[0]:Y[0]+Y[1]] = dataCopy
			
		return self
	
	def phaseClip(self, clipHologram, minPhase=0.0, maxPhase= 2*N.pi):
		"""Returns a new hologram with pixels values of clipHolgram
		where the phase of the input hologram is between minPhase and maxPhase, in
		all other places the phase isn't changed
		
		@param clipHologram: Hologram for the pixels. If clipHologram is a scalar
		(in RAD), its constant value is assigned .
		@param minPhase: minimal phase of pixels not altered. 
		@param maxPhase: maximal phase of pixels not altered. 
		""" 
				
		self.convertToRadians()
		self.dataArray=N.mod(self.dataArray, 2*N.pi)
				
		if N.isscalar(clipHologram):
			value = clipHologram
			clipHologram = self.copy()
			clipHologram.dataArray[:] = value
		else:				
			clipHologram.convertToRadians()
			clipHologram.dataArray=N.mod(clipHologram.dataArray, 2*N.pi)
			assert clipHologram.size == self.size
					
		self.dataArray=N.where(N.logical_and(\
			minPhase < clipHologram.dataArray[:],\
			maxPhase > clipHologram.dataArray[:]),\
			clipHologram.dataArray, self.dataArray)
					
		return self
				
	def phaseShift(self, phase, radius=None, center=None):
		"""Shifts the phase of hologram about a certain value, if a radius 
		is given this is only done in- or outside this radius
		
		Parameters
		----------
		phase: 	float
				phase shift in RAD
		radius: float
				area where phase-shift takes place, if None everywhere,
				if bigger then 0 it's outside the radius, else inside
		center: tuple
				center around the radius for phase shift to take place, if
				none, the center is equivalent with that of the hologram shifted 
		
		"""
		self.convertToRadians()
		
		if not center:	center = self.axisPosition
		if radius:
			x,y=self.getCoordinateSystem(center=center)
		
			if radius>=0:
				mask = N.where(x**2+y**2>radius**2)
			else:
				mask = N.where(x**2+y**2<radius**2)
			
			self.dataArray[mask] += phase 
		
		else:
			self.dataArray[:] += phase			
		
		return self
	
	def axisShift(self, shift):
		'''Moves the hologram a desired step in (x,y) position, 
		and respectively redefines the axis Positions,
		NOTE: dataArray is only shifted, the part that goes out on the one side 
		is placed on the opposite side, the hologram is NOT recalculated at the 
		new center!
				
		param shift 	shifts the hologram, positive values shift to (lower, right) corner
		type shift		tuple'''
		
		self.convertToRadians()
		self.axisShifted = (shift[0] + self.axisShifted[0], shift[1] + self.axisShifted[1])
		self.dataArray = N.roll(N.roll(self.dataArray,shift[0],0),shift[1],1)
		x = self.axisPosition[0] + shift[0]
		y = self.axisPosition[1] + shift[1]
		self.axisPosition=(x,y)
		
		return self
	
	def addNoise(self, amplitude):
		"""Adds statistical noise to a hologram. 
		
		@param amplitude: amplitude of the noise in radians
		@type amplitude: float """
		self.convertToRadians()
		w,h = self.dataArray.shape
		noise = (N.random.rand(w,h) - 0.5) * 2 * amplitude
		self.dataArray += noise
	
	
	def changeCorrectionWavelength(self,wavelength):
		self.correctionWavelength=wavelength
		self.correctionLUT=N.loadtxt(self.correctionLUTDatapath[self.correctionWavelength])
		
		
	# ------ TO BE TESTED: NEW 28.03.2019 LUIS------------------------------------------------------------------------------------		
	def genLattice(self, period, pixelPitch, wavelength, refIndex, PairOfStripes, epsilon, zSLM, sampleFactor, krScaleFactor, rAxicon=None, center=None):
		'''Generates an axicon phase pattern.
		
		param period: 		Pixels per 2pi shift.
		param rAxicon: 		radius of the axicon, if it is None, it is set that 
							the whole axicon exactly fits on the SLM
		param center: 		Position of the center of lens in pixels.
		type center: 		2-tuple
		'''
		if not center: center = self.axisPosition
		if not rAxicon:	
			rmin1 = N.min([self.size[0]-center[0]-5,self.size[1]-center[1]-5]) #distance to upper border
			rmin2 = N.min([center[0]-5,center[1]-5]) # distance to lower border
			rAxicon = N.min([rmin1, rmin2])
		
		self.convertToRadians()
		self.krScaleFactor = krScaleFactor
		
		
		kx,ky=self.getCoordinateSystemKSpace()
		dkx = 2*N.pi/(self.size[0]*pixelPitch)/sampleFactor
		dky = 2*N.pi/(self.size[1]*pixelPitch)/sampleFactor
		kr = N.sqrt((kx*dkx)**2+(ky*dky)**2)
		
		k0 = (2.0*N.pi/wavelength)
		kz = N.sqrt(N.array(k0**2-kr**2,dtype=complex))
		
		krAp = k0*refIndex*N.sin(N.arctan(wavelength / (period * pixelPitch)))
		
				
		# circular mask can be used here instead
		self.EFieldFT = N.zeros(self.size)
		self.EFieldFT[kr < krAp] = 1
		self.EFieldFT[kr < krAp*N.sqrt(epsilon)] = 0
		
		
		halfPt = (self.size[0]) * 1/2
		syStep = int(N.ceil(int(N.floor(krAp*krScaleFactor/dkx))/PairOfStripes))
		
		self.EStripesFT = N.zeros(self.size)
		self.EStripesFT[halfPt,:] = 1#central stripe
		
		if PairOfStripes == 1:
			self.EStripesFT[halfPt+syStep, :] = 1
			self.EStripesFT[halfPt-syStep, :] = 1
		else:
			for locVar in range(0, int(N.floor(krAp*krScaleFactor/dkx)), syStep):
				self.EStripesFT[halfPt+locVar, :] = 1
				self.EStripesFT[halfPt-locVar, :] = 1
		
		# multiply stripes and ring mask
		self.EFieldFT = N.multiply(self.EFieldFT, self.EStripesFT)
		
		# generate start field for holo phase
		self.EField = N.fft.ifftshift(N.fft.fft2(N.fft.fftshift(self.EFieldFT*N.exp(-1j*kz*zSLM))))
		
		sizePart0=self.size[0]/sampleFactor
		sizePart1=self.size[1]/sampleFactor
		
		# extract phase and crop if needed
		self.EFieldAngle = -N.angle(self.EField[(sampleFactor-1)*sizePart0/2:(sampleFactor+1)*sizePart0/2,(sampleFactor-1)*sizePart1/2:(sampleFactor+1)*sizePart1/2]) 
		# interpolation to holo size
		self.EFieldAngle = 2.0*N.pi*misc.imresize(self.EFieldAngle,self.size)/255.0
		
		# shift phase to center of hologram
		self.latticePhase = N.roll(self.EFieldAngle, 206, 1)
		
		#=======================================================================
		# im8b = P.imread('Y:/Shantanu/b4 setup results/15.04.2019/HoloFromSim.tif')
		# imFl= im8b.astype(N.float32)
		# imFlSc1 = imFl*2*N.pi/255
		# imFlSc = N.roll(imFlSc1, 206, 1)
		# self.dataArray = imFlSc
		#=======================================================================

		self.dataArray = self.latticePhase.astype(N.float32)
		return self
	
	
class MiserbHologram(Hologram):
	"""Subclass of Hologram. In this subclass the holograms for 
	general use, defined in the Hologram class, are used to create 
	new ones needed for Miserb.
	
	NAMES: please start the name with miserb, or the name 
			(that will be) used in MicroscopyPython.Microscopes, or
			the a name of an existing method in the parent class to overwrite it,
			otherwise they are spread all over the general Hologram modules """
	
	def __init__(self, size, axisPosition=None, axisAngle=None, maxLUT=256, correctionWavelength=None, correctionLUTDatapath=None):
		
		Hologram.__init__(self, size, axisPosition, axisAngle, maxLUT, correctionWavelength, correctionLUTDatapath)
		self.micPyFlavour ='MiserbHologram'
	
	def adjustBeam(self, rI,rO, pGr,aGr):
		
		self.generateBlazedGrating(pGr, aGr)
		self.circularClip(0, rI)
		first = self.copy()
		aGr=aGr+90
		self.generateBlazedGrating(pGr, aGr)
		self.circularClip(0, -rI)
		self.circularClip(0, rO)
		second = self.copy()
		aGr=aGr+45
		self.generateBlazedGrating(pGr, aGr)
		self.circularClip(0, -rO)
		self.add(second)
		self.add(first)
		
		return self		
	
	def copy(self):
		"""Returns a copy of the miserb hologram.
		
		@return: Hologram object"""
		holo = MiserbHologram(self.size, self.axisPosition, self.axisAngle, self.maxLUT,self.correctionWavelength,self.correctionLUTDatapath)
		for i in self.__dict__.keys():
			data = self.__dict__[i]
			if type(data) == type(str()):
				holo.__dict__[i] = "".join(list(data))
			else:
				holo.__dict__[i] = copy.deepcopy(data)
		return holo
	
	def saveAs(self, filename, addMetaInfo={}):
		"""Saves hologram in standard HDF5 format.
									
		@type filename: String"""
		f = tables.openFile(filename+'.h5', mode='w', title='hologram')
		f.createArray(f.root, 'data', self.dataArray, 'data')
		f.setNodeAttr('/', 'MicPyFlavour', "MiserbHologram")
		# store attributes
		meta = self.metaInfo.copy()
		meta.update(addMetaInfo)
		f.root.data.attrs.metaInfo = meta
		f.root.data.attrs.axisPosition = self.axisPosition
		f.root.data.attrs.axisAngle = self.axisAngle
		f.root.data.attrs.maxLUT = self.maxLUT
		f.root.data.attrs.correctionWavelength = self.correctionWavelength 
		f.root.data.attrs.correctionLUTDatapath = self.correctionLUTDatapath 
		f.close()

	def miserbCopy(self):
		"""Returns a copy of the miserb hologram.
		
		@return: Hologram object"""
		holo = MiserbHologram(self.size, self.axisPosition, self.axisAngle, self.maxLUT,self.correctionWavelength,self.correctionLUTDatapath)
		for i in self.__dict__.keys():
			data = self.__dict__[i]
			if type(data) == type(str()):
				holo.__dict__[i] = "".join(list(data))
			else:
				holo.__dict__[i] = copy.deepcopy(data)
		return holo
		
	def miserbAxicon(self, p,rI,rO,rLP,px,py,mirror=True,center=None, charge=0):
		''' generates an axicon with a lowPass, circle and random mask and
		an overlaying grating
		
		Parameters
		----------
		p :		float
				pixels per 2pi shift of Axicon
		rI:		float
				inner radius of a circle
		rO: 	float
				outer radius of a circle
		rLP:	float		
				width of exponential decay function in lowPass mask 
		px:		float
				period of grating in x - direction
		py:		float
				period of grating in y - direction
		mirror:	boolean 
				due to the arctangent, the angle of the grating can only be 
				used in two quadrants, to switch to the other two, set to False
		center: 2-tuple
				position of the center of axis in pixels.
		charge: int
				charge (or order of the Bessel beam)
			   
		Returns
		-------
		out : 	numpy array
				axicon, multiplied by a grating, low-pass-filtered at the edges with the possibility
				of correcting an elliptic-gaussian input-beam profile 
		'''
				
		if not center: center=self.axisPosition
		
		width=rO-rI
		hImprove=self.setMasks().random(\
		self.setMasks().lowPass(self.setMasks().circle(rI, width,center=center), rLP))
				
		self.genGrating(px, py, mirror)
		hGrate=self.copy()
		
		self.generateAzimuthalPhase(charge,center=center)
		hCharge=self.copy()
		
		self.genAxicon(p, rAxicon=rO*2, center=center) 
		##probably  r*1.4 is enough but this is safe, 
		##it just has to exceed the radius of hImprove1 (rO)
		self.add(hGrate)
		self.add(hCharge)
		self.maskMultiply(hImprove)
		
		return self
	
	def Bessel(self, pAx, px, py, pixelPitch, wavelength, refIndex, zLength, zCentre, rLP, magnification, mirror=True,center=None):

		if not center: center=self.axisPosition
		
		NA = refIndex*N.sin(N.arctan((1/magnification)*wavelength / (pAx * pixelPitch)))
		info('NA=' + str(NA))
#		NASLM=NA*magnification
		
#		zLengthSLM=zLength*10**-6/magnification**2
		
		zStart=zCentre-zLength/2.0  # in microns
#		zStartSLM = zStart*10**-6/magnification**2  # in meters
		rIn=zStart*10**-6/(refIndex*magnification*pixelPitch/NA)
		# rin=zStart/(1.33*magnification*pixelPitch/NA)
		if rIn < 0:
			rIn=0.0
			info('Bessel Beam: Beam to long: rIn set to 0.')
		deltaR=zLength*10**-6/(refIndex*magnification*pixelPitch/NA)
#		NA_effective=(refIndex*magnification*pixelPitch*deltaR)/zLength*10**-6
#		info('NA_effective=' + str(NA_effective))
		#=======================================================================
		#rin=zStart/(nImersion*magnification*pixelPitch/NA)
		# if rin < 0:
		#	rin=0.0
		#	info('Bessel Beam: Beam to long: rin set to 0.')
		# deltaR=zLength/(nImersion*magnification*pixelPitch/NA)
		#=======================================================================
		rOut = rIn + deltaR
		besselAnnularMask=self.setMasks().random(\
		self.setMasks().lowPass(self.setMasks().circle(rIn, deltaR, center=center), rLP))

		#generate Phase
		self.genGrating(px, py, mirror)
		hGrate=self.copy()
		
		self.genAxicon(pAx, rAxicon=rOut*2, center=center)
			
		self.add(hGrate)
		self.maskMultiply(besselAnnularMask)	
		
		return self
	
	def rectBessel(self, pAx, rLP, px, py, pixelPitch, wavelength, refIndex, zLength, zCentre, \
						gaussFilter, magnification, sampleFactor, mirror=True,center=None):
		'''
		pAx: 		float
					Pixels per 2*pi shift
		px:			float
					period of grating in x - direction
		py:			float
					period of grating in y - direction
		zCentre:	float 
					Centre of rect bessem beam
		zLength:	float 
					Length of rect bessel beam
		gaussFilter:float
				 	a factor in the damping term (Meinert thesis: eqn.2.11)
		mirror: 	boolean 
					due to the arctangent, the angle of the grating can only be 
					used in two quadrants, to switch to the other two, set to False
		center: 	2-tuple
					position of the center of axis in pixels.
		'''
		if not center: center=self.axisPosition
		
#		width=rO-rI
#		hImprove=self.setMasks().random(\
#		self.setMasks().lowPass(self.setMasks().circle(rI, width,center=center), rLP))
		
		self.genGrating(px, py, mirror)
		hGrate=self.copy()
		
		self.genRectBessel(pAx, pixelPitch, rLP, wavelength, refIndex, zLength, zCentre, gaussFilter, magnification, sampleFactor,center=center)
		##probably  r*1.4 is enough but this is safe, 
		##it just has to exceed the radius of hImprove1 (rO)
		self.add(hGrate)
		self.maskMultiply(self.hMask_rB)
		plt.figure()
		plt.imshow(self.hMask_rB)
		
		return self

		
	def miserbAxiconEllipse(self, p,rI,rO,rLP,px,py,dx,dy,mirror=True,center=None,ae=0):
		''' generates an axicon with a lowPass, circle and random mask and
		an overlaying grating
		
		Parameters
		----------
		p , rI, rO, rLP, px, py, mirror, center: look @ miserbAxicon 
		dx,dy:	float
				semi-minor and semi-major axis respectively
		ae:		float, degree
				angle of the x-axis with respect to vertical axis, clockwise 
					
		Returns
		-------
		out : 	numpy array
				Axicon, multiplied by a grating, low-pass-filtered at the edges with the possibility
				of correcting an elliptic-gaussian input-beam profile 
		'''
				
		if not center: center=self.axisPosition
			
		killEllipse=self.setMasks().killEllipse(dx,dy, ae, rLP*2*N.sqrt(2*N.log(2)))
		
		self.miserbAxicon(p,rI,rO,rLP,px,py,mirror=mirror,center=center, charge=0)
						
		self.maskMultiply(killEllipse)
						
		return self
	
	def miserbAxiconGauss(self, p, rO,rG,px,py,mirror=True,center=None, charge=0):
		''' generates an axicon with a Gauss, circle and random mask and
		an overlaying grating
		
		param p: 		pixels per 2pi shift of Axicon.
		param rO:		outer radius of a circle
		param rG:		width of Gauss function
		param px:		period of grating in x - direction
		param py:		period of grating in y - direction
		types:			all float
		param mirror:	due to the arctan, the angle of the grating can only be 
						used in two quadrants, to switch to the other two, set to False
		type mirror		boolean 		
		param center: 	position of the center of axis in pixels.
		type center: 	2-tuple
		'''
		if not center: center=self.axisPosition
		
		hImprove=self.setMasks().random(\
		self.setMasks().gauss(rG,center=center)*self.setMasks().circle(0,rO,center=center))
		
		self.genGrating(px, py, mirror)
		hGrate=self.copy()
		
		self.generateAzimuthalPhase(charge)
		hCharge=self.copy()
		
		self.genAxicon(p, rAxicon=rO*2, center=center) 
		
		self.add(hGrate)
		self.add(hCharge)
		self.maskMultiply(hImprove)
						
	def miserbAxiconNoGrating(self, p, rI, rO, rLP, center=None, charge=0):
		''' generates an axicon with a lowPass, circle and random mask
		
		param p: 		pixels per 2pi shift of Axicon.
		param rI:		inner radius of a circle
		param rO:		outer radius of a circle
		param rLP:		width of exponential decay function in lowPass mask 
		types:			float
				
		param center: 	position of the center of axis in pixels.
		type center: 	2-tuple
		'''
		
		if not center: center=self.axisPosition
		
		width=rO-rI
		hImprove1=self.setMasks().random(\
		self.setMasks().lowPass(self.setMasks().circle(0, width,center=center), rLP))
		
		self.generateAzimuthalPhase(charge, center = center)
		hCharge=self.copy()
							
		self.genAxicon(p, rAxicon=rO*2, center=center) 
		
		self.add(hCharge)
		self.maskMultiply(hImprove1)
		
		return self
	
	def miserbLens(self, phase, rLens, rMask, rLP, px, py,mirror=True, center=None, charge=0, rI=0):
		''' generates a lens with a lowPass, circle and random mask and
		an overlaying grating
		
		param phase: 	phase shift in radians of the lens in the center
						with reference to the shift at its border defined by rLens
		param rLens:	radius of the lens in pixels			
		param rMask:	outer radius the mask circle
		param rLP:		width of exponential decay function in lowPass mask 
		param px:		period of grating in x - direction
		param py:		period of grating in y - direction
		types:			float
		param mirror:		due to the arctan, the angle of the grating can only be 
							used in two quadrants, to switch to the other two, set to False
		type mirror			boolean 
		param center: 		Position of the center of axis in pixels.
		type center: 		2-tuple
		'''
		
		if not center: center=self.axisPosition
	
		hImprove=self.setMasks().random(self.setMasks().lowPass(self.setMasks().circle(\
			rI, rMask,center=center), rLP)).astype(INT)
				
		self.genGrating(px, py, mirror)
		hGrate=self.copy()
		
		self.generateAzimuthalPhase(charge, center = center)
		hCharge=self.copy()
		
		self.generateFresnelLens(phase, rLens, center=center)
		
		self.add(hGrate)
		self.add(hCharge)
		self.maskMultiply(hImprove)
			
		return self
	
# ------ TO BE TESTED: NEW 10.10.2016 LUIS------------------------------------------------------------------------------------
	def miserbLGLens(self, phase, rLens, rMask, rLP, px, py,mirror=True, center=None, charge=0, order=0, rI=0, step=None):
		''' generates a Laguerre-Gauss lens with a lowPass, circle and random mask and
		an overlaying grating
		
		param phase: 	phase shift in radians of the lens in the center
						with reference to the shift at its border defined by rLens
		param rLens:	radius of the lens in pixels			
		param rMask:	outer radius the mask circle
		param rLP:		width of exponential decay function in lowPass mask 
		param px:		period of grating in x - direction
		param py:		period of grating in y - direction
		types:			float
		param mirror:		due to the arctan, the angle of the grating can only be 
							used in two quadrants, to switch to the other two, set to False
		type mirror			boolean 
		param center: 		Position of the center of axis in pixels.
		type center: 		2-tuple
		'''
		
		if not center: center=self.axisPosition
	
		hImprove=self.setMasks().random(self.setMasks().lowPass(self.setMasks().circle(\
			rI, rMask,center=center), rLP)).astype(INT)
			
	## -- create this mask		
		hLaguerreGaussMask = self.setMasks().random(self.setMasks().laguerreGauss(rMask, order, charge, expDecay=2, center=center )).astype(INT)
				
		self.genGrating(px, py, mirror)
		hGrate=self.copy()
		
		self.generateAzimuthalPhase(charge, center = center)
		hCharge=self.copy()
		
		if step == 'x': #superimposes an additional holo with a pi step between upper and lower part of hologram
			self.phaseStep(center=center, rotate = 90)
			hStep=self.copy()	
		elif step == 'y': #superimposes an additional holo with a pi step between left and right part of hologram
			self.phaseStep(center=center, rotate = 0)
			hStep=self.copy()
		else:
			step = None	
		
		self.generateFresnelLens(phase, rLens, center=center)		
		
		self.add(hGrate)
		self.add(hCharge)
		if step: self.add(hStep)
		if not order==0: self.maskMultiply(hLaguerreGaussMask)
		self.maskMultiply(hImprove)
			
		return self
	
	def miserbGauss(self, phase, rLens, rMask, px, py,mirror=True, center=None, charge=0):
		''' generates a lens with a lowPass, circle and random mask and
		an overlaying grating
		
		param phase: 	phase shift in radians of the lens in the center
						with reference to the shift at its border defined by rLens
		param rLens:	radius of the lens in pixels			
		param rMask:	1/e radius the gausian mask
		param px:		period of grating in x - direction
		param py:		period of grating in y - direction
		types:			float
		param mirror:		due to the arctan, the angle of the grating can only be 
							used in two quadrants, to switch to the other two, set to False
		type mirror			boolean 
		param center: 		Position of the center of axis in pixels.
		type center: 		2-tuple
		'''
		
		if not center: center=self.axisPosition
	
		hImprove=self.setMasks().random(self.setMasks().gauss(rMask, expDecay=2, center=center )).astype(INT)
				
		self.genGrating(px, py, mirror)
		hGrate=self.copy()
		
		self.generateAzimuthalPhase(charge, center = center)
		hCharge=self.copy()
		
		self.generateFresnelLens(phase, rLens, center=center)
		
		self.add(hGrate)
		self.add(hCharge)
		self.maskMultiply(hImprove)
			
		return self
	
	def miserbSectBessel(self, p, r, rLP, px, py, sec, rotate=0.0, mirror=True,center=None, charge=0):
		''' generates an sectioned axicon with a lowPass, circle and random mask and
		an overlaying grating
		
		param p: 		pixels per 2pi shift of Axicon.
		param r:		outer radius of a circle
		param rLP:		width of exponential decay function in lowPass mask 
		param px:		period of grating in x - direction
		param py:		period of grating in y - direction
		param sec:		size of an interval in degree where the pixel values are 0
						starts at -sec/2 and repeats every 180 deg 	
		types:			float
		
		param rotate:	rotates the sections counterclockwise, in degree
		type rotate:	float
		param mirror:		due to the arctan, the angle of the grating can only be 
							used in two quadrants, to switch to the other two, set to False
		type mirror			boolean 
		param center: 		Position of the center of axis in pixels.
		type center: 		2-tuple
		'''
		if not center: center=self.axisPosition
		
		hImprove1=self.setMasks().random(self.setMasks().lowPass(self.setMasks().circle(\
			0, r,center=center), rLP))
		hImprove2=self.setMasks().sector(sec, rotate-sec/2,center=center)* self.setMasks().circle(0, r,center=center)
		
		self.genGrating(px, py, mirror)
		hGrate=self.copy()
		
		self.generateAzimuthalPhase(charge)
		hCharge=self.copy()
		
		self.genAxicon(p,rAxicon=r*2,center=center)
		
		self.add(hGrate)
		self.add(hCharge)
		self.maskMultiply(hImprove1)
		self.maskMultiply(hImprove2)
						
		return self	
	
	def miserbSectBesselLowPass(self, p, r, rLP, px, py, sec, rotate=0.0, mirror=True,center=None, charge=0):
		''' generates an sectioned axicon with a lowPass, circle and random mask and
		an overlaying grating
		
		param p: 		pixels per 2pi shift of Axicon.
		param r:		outer radius of a circle
		param rLP:		width of exponential decay function in lowPass mask 
		param px:		period of grating in x - direction
		param py:		period of grating in y - direction
		param sec:		size of an interval in degree where the pixel values are 0
						starts at -sec/2 and repeats every 180 deg 	
		types:			float
		
		param rotate:	rotates the sections counterclockwise, in degree
		type rotate:	float
		param mirror:		due to the arctan, the angle of the grating can only be 
							used in two quadrants, to switch to the other two, set to False
		type mirror			boolean 
		param center: 		Position of the center of axis in pixels.
		type center: 		2-tuple
		'''
		
		if not center: center=self.axisPosition
		
		hImprove1=self.setMasks().random(self.setMasks().lowPass(self.setMasks().circle(\
			0, r,center=center), rLP))
		hImprove2=self.setMasks().lowPass(self.setMasks().sector(sec, rotate-sec/2,center=center),rLP)
		
		self.genGrating(px, py, mirror)
		hGrate=self.copy()
		
		self.generateAzimuthalPhase(charge)
		hCharge=self.copy()
		
		self.genAxicon(p,rAxicon=r*2,center=center)
		
		self.add(hGrate)
		self.add(hCharge)
		self.maskMultiply(hImprove1)
		self.maskMultiply(hImprove2)
						
		return self	
	
	def miserbSectBesselLP(self, p, rI, rO, rLP, px, py, sec, rotate=0.0, mirror=True, center=None, charge=0, step=None):
		''' generates an sectioned axicon with a lowPass, ring and random mask and
		an overlaying grating (like miserbSectBesselLowPass but with rI)
		
		param p: 		pixels per 2pi shift of Axicon.
		param rI:		inner radius of a circle
		param rO:		outer radius of a circle
		param rLP:		width of exponential decay function in lowPass mask 
		param px:		period of grating in x - direction
		param py:		period of grating in y - direction
		param sec:		size of an interval in degree where the pixel values are 0
						starts at -sec/2 and repeats every 180 deg 	
		types:			float
		
		param rotate:	rotates the sections counterclockwise, in degree
		type rotate:	float
		param mirror:		due to the arctan, the angle of the grating can only be 
							used in two quadrants, to switch to the other two, set to False
		type mirror			boolean 
		param center: 		Position of the center of axis in pixels.
		type center: 		2-tuple
		'''
		
		if not center: center=self.axisPosition
		
		width=rO-rI
		hImprove1=self.setMasks().random(self.setMasks().lowPass(self.setMasks().circle(\
			rI, width,center=center), rLP))
		hImprove2=self.setMasks().lowPass(self.setMasks().sector(sec, rotate-sec/2,center=center),rLP)
		
		self.genGrating(px, py, mirror)
		hGrate=self.copy()
		
		self.generateAzimuthalPhase(charge)
		hCharge=self.copy()
		
		if step == 'x': #superimposes an additional holo with a pi step between upper and lower part of hologram
			self.phaseStep(center=center, rotate = 90)
			hStep=self.copy()	
		elif step == 'y': #superimposes an additional holo with a pi step between left and right part of hologram
			self.phaseStep(center=center, rotate = 0)
			hStep=self.copy()
		else:
			step = None	
		
		self.genAxicon(p,rAxicon=rO*2,center=center)
		
		self.add(hGrate)
		self.add(hCharge)
		if step: self.add(hStep)
		self.maskMultiply(hImprove1)
		self.maskMultiply(hImprove2)
						
		return self	
	
	
# ------ TO BE TESTED: NEW 28.03.2019 LUIS------------------------------------------------------------------------------------	
	def miserbLattice(self, p, rI, rO, rLP, px, py, pixelPitch, wavelength, refIndex, PairOfStripes, epsilon, zSLM, sampleFactor, krScaleFactor, mirror=True, center=None):
		''' generates an sectioned axicon with a lowPass, ring and random mask and
		an overlaying grating (like miserbSectBesselLowPass but with rI)
		
		param p: 		pixels per 2pi shift of Axicon.
		param rI:		inner radius of a circle
		param rO:		outer radius of a circle
		param rLP:		width of exponential decay function in lowPass mask 
		param px:		period of grating in x - direction
		param py:		period of grating in y - direction
		param sec:		size of an interval in degree where the pixel values are 0
						starts at -sec/2 and repeats every 180 deg 	
		types:			float
		
		param rotate:	rotates the sections counterclockwise, in degree
		type rotate:	float
		param mirror:		due to the arctan, the angle of the grating can only be 
							used in two quadrants, to switch to the other two, set to False
		type mirror			boolean 
		param center: 		Position of the center of axis in pixels.
		type center: 		2-tuple
		'''
		
		#=======================================================================
		# pixelPitch = 20E-6
		# wavelength = 491E-9
		# refIndex = 1.33
		# PairOfStripes = 2
		# epsilon = 0.9
		# zSLM = 100.0/97.0**2
		# sampleFactor = 1
		#=======================================================================
		
		
		if not center: center=self.axisPosition
		
		width=rO-rI
		
		hImprove1=self.setMasks().lowPass(self.setMasks().rect(self.size[0], width, value=1, center=center),rLP, expDecay=2)
		
		self.genGrating(px, py, mirror)
		hGrate=self.copy()
		
		
		self.genLattice(p, pixelPitch, wavelength, refIndex, PairOfStripes, epsilon, zSLM, sampleFactor, krScaleFactor, rAxicon=rO*2, center=center)
		
		self.add(hGrate)
		self.maskMultiply(hImprove1)
						
		return self	
	
	
	
	def genGrating(self, px, py, mirror=False, slope=True, maxPhase= True, phase=0.0):
		"""Generates the same grating as 
		self.generateBlazedGrating,
		or as
		self.genGratingWOSlope
		but uses different variables. 
		In this way the grating in x and y direction can be steered separately.
		NOTE: 	if slope is True see self.generateBlazedGrating 
				if slope is False see self.genGratingWOSlope
		
		Parameters
		----------
		px :	float
				period of grating in x - direction, in pixels
		py:		float
				period of grating in y - direction, in pixels
		mirror:	boolean
				due to the arctan, the angle of the grating can only be
				
		slope:  boolen	
				if True the grating is generated according to self.generateBlazedGrating
				if False the grating is generated as in self.genGratingWOSlope
		maxPhase, phase: see genGratingWOSlope or generateBlazedGrating depending on slope
				
		Returns
		----------
		self:	N.array
				Array of size self.size which is a blazed grating
		"""
		px=N.float32(px)
		py=N.float32(py)
			
		if px == 0:
			aGr = 90
		else:
			aGr = N.arctan2(px,py)/N.pi*180
			
		
		pGr = N.sqrt((px**2*py**2)/(px**2+py**2))	
		
		if slope:
			self.generateBlazedGrating(pGr, aGr, phase)
		else:
			self.genGratingWOSlope(pGr,aGr,maxPhase, phase)
		
		return self
	
def convertToGreyValues(holo):
	"""Converts the dataArray of the hologram to grey 
	values 0...self.maxLUT and sets	the dtype to unt8."""
	holo.convertToGreyValues()
	
def loadHologram(filename):
	"""loadHologram(filename)
	
	Loads hologram from HDF5 file.
	
	@type filename: String"""
	with tables.openFile(filename+'.h5', 'r') as f:
		try:
			MicPyFlavour = f.getNodeAttr('/', 'MicPyFlavour')
		except:
			MicPyFlavour = None
		if MicPyFlavour=='Hologram' \
			or MicPyFlavour=='MiserbHologram' \
			or MicPyFlavour==None:
			dataArray = f.root.data.read()
			
			try:
				axisPosition = f.root.data.attrs.axisPosition
			except:
				axisPosition = None
			try:
				axisAngle = f.root.data.attrs.axisAngle
			except:
				axisAngle = None
			try:
				maxLUT = f.root.data.attrs.maxLUT
			except:
				maxLUT = 256
			try:
				correctionWavelength = f.root.data.attrs.correctionWavelength
			except:
				correctionWavelength= None
			try:
				correctionLUTDatapath = f.root.data.attrs.correctionLUTDatapath
			except:
				correctionLUTDatapath = None
			
			if MicPyFlavour=='MiserbHologram' :
				H=MiserbHologram
			else:
				H=Hologram
			
			holo = H(dataArray.shape, axisPosition, axisAngle, maxLUT,correctionWavelength,correctionLUTDatapath)
			holo.setData(dataArray)
			holo.metaInfo = f.root.data.attrs.metaInfo
			holo.getDataCorr()
			return holo
		
		if MicPyFlavour=='HDF5ImageStack':
			imageArrays = [i for i in f.iterNodes('/', classname='EArray')]
			if len(imageArrays)>1:
				print('Warning: loadHologram: more than one array per HDF5 \
					file is not supported yet')
			imageArray = imageArrays[0]
			try:
				axisPosition = imageArray.getAttr('axisPosition')
			except:
				axisPosition = None
			try:
				axisAngle = imageArray.getAttr('axisAngle')
			except:
				axisAngle = None
			try:
				maxLUT = imageArray.getAttr('maxLUT')
			except:
				maxLUT = 256
			try:
				correctionWavelength = imageArray.getAttr('correctionWavelength')
			except:
				correctionWavelength= None
			try:
				correctionLUTDatapath = imageArray.getAttr('correctionLUTDatapath')
			except:
				correctionLUTDatapath = None
			
				
			holoList=[]
			for a in imageArray.iterrows():
				holo = Hologram(a.shape, axisPosition, axisAngle, maxLUT,correctionWavelength,correctionLUTDatapath)
				holo.setData(a)
				holo.getDataCorr()
				holoList.append(holo)
			return holoList

def saveHologramStack(name, holoList, complevel=1, metaData={}):
	"""Saves a list of holograms to an HDF5ImageStack.
	
	@type name: String
	@type holoList: Hologram or list of Holograms
	@param comlevel: Compression level for HDF5 file""" 
	if isinstance(holoList, Hologram):
		l = [holoList]
	else:
		l = holoList
	size = l[0].size
	dtype = l[0].getType()
	meta = l[0].metaInfo.copy()
	meta.update(metaData)
	meta.update({'axisAngle': l[0].axisAngle, \
		'axisPosition': l[0].axisPosition,\
		'maxLUT': l[0].maxLUT,\
		'correctionWavelength': l[0].correctionWavelength,\
		'correctionLUTDatapath': l[0].correctionLUTDatapath})
	stack = HDF5ImageStack.HDF5ImageStack(name, size, dtype=dtype, \
		maxFrames=None, metaData=meta, complevel=complevel)
	for holo in l:
		stack.append(holo.dataArray)
	stack.close()

def saveHologram2(fileName,holoName, holoList, complevel=1, metaData={}):
	"""Saves a (list of) hologram(s) to ONE HDF5ImageStack-file 
		and stores the metadata of all holograms.
	
	Parameters
	---------------
	fileName:	str
				name of the file
	holoName:	str or list of str
				name to add to the hologram metaInfo, same length as holoList	
	holoList:	str or list
				holograms to add to the file
	metaData:	dict
				insert properties in this scheme metaData={"0":metaDataHolo0,"1":metaDataHolo0,...} 
	""" 
	if isinstance(holoList, Hologram):
		l = [holoList]
	else:
		l = holoList
	
	size = l[0].size
	dtype = l[0].getType()
	
	allMeta = {}	
	for iHolo in range(len(l)):
		l[iHolo].convert(dtype)
		meta = l[iHolo].metaInfo
		meta.update({"name":holoName[iHolo],\
					"holoFlavour":l[iHolo].micPyFlavour})
		if metaData.has_key(repr(iHolo)):
			meta.update(metaData[repr(iHolo)])
		if not l[iHolo].wavelength:
			l[iHolo].wavelength = "unknown"
			info("saved %s with unknown wavelength"%(holoName))
		meta.update({'axisAngle': l[iHolo].axisAngle, \
		'axisPosition': l[iHolo].axisPosition,\
		'maxLUT': l[iHolo].maxLUT,\
		'correctionWavelength': l[iHolo].correctionWavelength,\
		'correctionLUTDatapath': l[iHolo].correctionLUTDatapath,\
		'wavelength': l[iHolo].wavelength})
		allMeta["meta_"+repr(iHolo)]=meta		
	stack = HDF5ImageStack.HDF5ImageStack(fileName, size, dtype=dtype, \
		maxFrames=None, metaData=allMeta, complevel=complevel)
	for holo in l:
		stack.append(holo.dataArray)
	stack.close()

def loadHologram2(filename):
	"""load Hologram or Stack  and recover 
	metadata of all Holograms from HDF5 file.
 	
 	Parameters
 	------------
	filename: 	str
				filename of hologram or stack
	
	Returns
	-------------
	Returns a List containing  all holograms as list
	"""
	with tables.openFile(filename+'.h5', 'r') as f:
		try:
			nHolo = f.root.channel0.shape[0]
			holoList=[]
			for iHolo in range(nHolo):
				meta = f.root.channel0.getAttr('meta_'+repr(iHolo))
				axisPosition = meta['axisPosition']
				meta.pop('axisPosition')
				axisAngle = meta['axisAngle']
				meta.pop('axisAngle')
				maxLUT = meta['maxLUT']
				meta.pop('maxLUT')
				correctionWavelength = meta['correctionWavelength']
				meta.pop('correctionWavelength')
				correctionLUTDatapath = meta['correctionLUTDatapath']
				meta.pop('correctionLUTDatapath')
				if meta['holoFlavour'] == 'MiserbHologram':
					holo = MiserbHologram(f.root.channel0.shape[1:],\
										 axisPosition, axisAngle, maxLUT,correctionWavelength,correctionLUTDatapath)
				else:
					holo = Hologram(f.root.channel0.shape[1:],\
								 axisPosition, axisAngle, maxLUT,correctionWavelength,correctionLUTDatapath)
				holo.metaInfo = meta
				if holo.correction:
					_ = holo.getDataCorr()
				holo.setData(f.root.channel0[iHolo])
				holo.wavelength = meta['wavelength']
				holoList.append(holo)			
		except:
			warning("this was not saved with saveHolograms2, can not load")
			return
		
			
	return holoList

def superimpose(holograms, weighting=None, out=None):
	"""Hologram superposition. Works like multiply with more than two factors. 
	
	@param holograms: List or tuple of holograms
	@param weighting: Weighting of holograms
	@type weighting: Tuple
	@param out: Optional output hologram. If given no hologram is returned."""
	holograms = list(holograms)
	if not weighting:
		weighting = [1.0]*len(holograms)
	shape = holograms[0].size
	for holo in holograms:
		assert holo.size == shape
		holo.convertToRadians()
	phi = N.zeros(shape, dtype=N.complex128)
	for i in xrange(len(holograms)):
		phi += weighting[i]*N.exp(1.j*holograms[i].dataArray)
	phi = N.angle(phi)
	if out:
		assert out.size == shape
		out.dataArray = phi.astype(N.float32)
	else:
		retHolo = Hologram(shape)
		retHolo.dataArray = phi.astype(N.float32)
		return retHolo

def randomMaskEncoding(*holograms, **kwargs):
	"""Random Mask encoding for multiple holograms.
	
	If only two holograms are to be encoded, use the object-owned method
	randomMaskEncoding(), which is faster.
	
	Taken from Spalding, Courtial, Di Leonardo - Holographic optical 
	tweezers.
	
	*holograms: Hologram instances
	**kwargs: Optional kwarg out of type Hologram. If not given, a hologram object 
	is returned."""
	if kwargs.has_key('out'):
		out = kwargs.pop('out')
	else: 
		out = None
	holograms = list(holograms)
	first = holograms[0]
	n = len(holograms)
	shape = first.size
	for holo in holograms:
		assert holo.size == shape
		holo.convert(first.GetType())
	phi = N.zeros(shape, dtype=RAD)
	mask = N.random.randint(0, n, shape)
	for index, value in N.ndenumerate(mask):
		phi[index] = holograms[value].dataArray[index]
	if out:
		assert out.size == shape
		out.dataArray = phi
	else:
		retHolo = Hologram(shape)
		retHolo.dataArray = phi
		return retHolo

def add(summand1, summand2, out=None):
	"""Sums two holograms, summand2 also can be a scalar. 
	
	If out is None, the resulting hologram is returned, otherwise the result 
	is written to out."""  
	if out:
		assert summand1.size == out.size
		ret = out
	else:
		ret = summand1.copy()
	
	ret.convertToRadians()
	if N.isscalar(summand2):
		N.add(summand1.dataArray, summand2, ret.dataArray)
	else:
		summand2.convertToRadians()
		N.add(summand1.dataArray, summand2.dataArray, ret.dataArray)
	
	if out:
		return ret

def multiply(factor1, factor2, weighting=(1.0,1.0), out=None):
	"""Multiplies two holograms.
	
	The mathematical operation is
		N.angle(weighting[0] * N.exp(1.j * factor1.dataArray) + \
		weighting[1] * N.exp(1.j * factor2.dataArray))
	
	@type factor1, factor2: Hologram
	@param weighting: Weighting of holograms
	@type weighting: 2-tuple
	@param out: Optional output hologram. If given, no hologram is returned."""
	if out:
		assert factor1.size == out.size
		ret = out
	else:
		ret = factor1.copy()
	ret.convertToRadians()
	factor2.convertToRadians()
	assert len(weighting) == 2
	ret.dataArray = N.angle(weighting[0] * N.exp(1.j * ret.dataArray) + \
		weighting[1] * N.exp(1.j * factor2.dataArray)).astype(RAD)
	if out:
		return ret
	
def circularClip(hologram, clipHologram, radius, center=None, out=None):
	"""Returns a new hologram with pixels values of clipHolgram
	outside a specified circle. The clipHologram can also be a scalar value.
	This method can be used to apply an circular aperture to a hologram. 
	
	@param clipHologram: Hologram for the pixels outside a circle of radius.
	
	@param radius: Radius of the circle in pixels. If radius is negative,
	the inner area of the specified circle will be filled.
	
	@param center: Position of the center of circle in pixels.
	@type center: 2-tuple"""
	
	if out:
		assert isinstance(out, Hologram) or isinstance(out, MiserbHologram)
		assert hologram.size == out.size
		ret = out
	else:
		ret = hologram.copy()
	ret.circularClip(clipHologram, radius, center)
	if not out:
		return ret
	
def maskedClip(hologram, clipHologram, mask, out=None):
	"""Returns a new hologram with pixels values of clipHolgram
	where mask is True
		
	@param clipHologram: Hologram for the pixels outside a circle of radius.
	@param mask: Boolean array of shape self.size""" 
	if out:
		assert isinstance(out, Hologram) or isinstance(out, MiserbHologram)
		assert hologram.size == out.size
		ret = out
	else:
		ret = hologram.copy()
	ret.maskedClip(clipHologram, mask)
	if not out:
		return ret

def zernikePolynomials(shape, order=12, scale=1.):
	"""Returns an array with shape of hologram in dimension 1+2. The first 
	dimension holds 'order' numbers of Zernike polynomials.
	
	The entries of the first dimension are:
		0:	constant
		1:	distortion in x
		2:	distortion in y
		3:	defocus (parabolic part)
		4:	astigmatism in x
		5:	astigmatism in y
		6:	coma in x
		7:	coma in y
		8:	spherical aberration 1st order
		9:	trifoil in x
		10:	trifoil in y
		11	spherical aberration 2nd order
	"""
	# So far, only a fixed set of the first 11 orders are implemented.
	assert order == 12
	a, b = shape
	zernikePoly = N.zeros((order, a, b))
	
	r = N.sqrt((a/2.)**2 + (b/2.)**2)
	xScale = (a/2.)/r * scale
	yScale = (b/2.)/r * scale
	x, y = N.mgrid[-xScale:xScale:N.complex(a), -yScale:yScale:N.complex(b)]

	# Zernike polynoms
	rho = N.sqrt(N.power(x,2) + N.power(y,2))
	phi = N.arctan2(y,x)
	phi = N.where(phi < 0, phi + 2*N.pi, phi)

	zernikePoly[0,:,:] = 1
	zernikePoly[1,:,:] = rho * N.cos(phi)
	zernikePoly[2,:,:] = rho * N.sin(phi)
	zernikePoly[3,:,:] = 2 * N.power(rho,2) - 1
	zernikePoly[4,:,:] = N.power(rho,2) * N.cos(2*phi)
	zernikePoly[5,:,:] = N.power(rho,2) * N.sin(2*phi)
	zernikePoly[6,:,:] = (3*N.power(rho,3) - 2*rho) * N.cos(phi)
	zernikePoly[7,:,:] = (3*N.power(rho,3) - 2*rho) * N.sin(phi)
	zernikePoly[8,:,:] = 6*N.power(rho,4) - 6*N.power(rho,2) + 1
	zernikePoly[9,:,:] = N.power(rho,3) * N.cos(3*phi)
	zernikePoly[10,:,:] = N.power(rho,3) * N.sin(3*phi)
	zernikePoly[11,:,:] = 20*N.power(rho,6) - 30*N.power(rho,4) + 12*N.power(rho,2) - 1
	
	return zernikePoly

class Mask(object):
	def __init__(self, size, axisAngle=None, axisPosition=None ):
		"""
		:param size:: 			Size of the hologram (height, width)
		:type size:: 			2-tuple int
		:param axisAngle:: 		Angle between axis of incident and reflected ray in 
								radians. The first entry is the polar angle and the second the azimuth with respect to x. If None, default is (0,0).
		:type axisAngle:: 		2-tuple
		:param axisPosition:: 	Indices of hologram, where optical axis is
								located. If None, default is size/2 in x and y direction.
								If (0,0) it is located at the (upper,left) corner
								If (size[0].max(),size[1].max) it is at the (bottom,right) one
		:type axisPosition:: 		2-tuple 
		"""
	
		self.size = size
		assert len(self.size) == 2
		
		if axisAngle == None:
			self.axisAngle = (0., 0.)
		else:
			self.axisAngle = tuple(axisAngle)
			assert len(self.axisAngle) == 2
		self.axisAngleCorrectionMode='New'
		#self.axisAngleCorrectionMode='Old'
		if axisPosition == None:
			self.axisPosition = tuple(i/2 for i in self.size)
		else:
			self.axisPosition = tuple(axisPosition)
			assert len(self.axisPosition) == 2
	
	def getCoordinateSystem(self, center=None):
		if not center: center = self.axisPosition
				
		x,y = N.indices(self.size, dtype = RAD)
		
		if self.axisAngleCorrectionMode=='Old':
			x = (x-center[0])*N.cos(self.axisAngle[0])
			y = (y-center[1])*N.cos(self.axisAngle[1])
		elif self.axisAngleCorrectionMode=='New': 
			x=(x-center[0])
			y = (y-center[1])
			pol=self.axisAngle[0]
			az=self.axisAngle[1]
			x = -N.sin(az)*(y*N.cos(az)-x*N.sin(az))+N.cos(az)*N.cos(pol)*(x*N.cos(az)+y*N.sin(az))
			y = N.cos(az)*(y*N.cos(az)-x*N.sin(az))+N.sin(az)*N.cos(pol)*(x*N.cos(az)+y*N.sin(az))
				
		return x, y
	
	def getCoordinateSystemKSpace(self):
		center = tuple(i/2 for i in self.size)
				
		kx,ky = N.indices(self.size, dtype = RAD)
		
		if self.axisAngleCorrectionMode=='Old':
			kx = (kx-center[0])/N.cos(self.axisAngle[0])
			ky = (ky-center[1])/N.cos(self.axisAngle[1])
		elif self.axisAngleCorrectionMode=='New': 
			kx=(kx-center[0])
			ky = (ky-center[1])
			pol=self.axisAngle[0]
			az=self.axisAngle[1]
			kx = -N.sin(az)*(ky*N.cos(az)-kx*N.sin(az))+N.cos(az)/N.cos(pol)*(kx*N.cos(az)+ky*N.sin(az))
			ky = N.cos(az)*(ky*N.cos(az)-kx*N.sin(az))+N.sin(az)/N.cos(pol)*(kx*N.cos(az)+ky*N.sin(az))
				
		return kx, ky
			
	def circle(self, radius, width, value=1, center=None ):
		'''Generates a mask-array with values in an azimuthal symmetric area, 
		and zeros elsewhere, the type of the hologram data is float32
		
		param radius:	inner radius of a circle
		type radius:	float
		param width:	width of the circle, the values are set to value 
						in the width and 0 outside, 
						SET 0 for everywhere outside of radius, 
						SET	negative for everywhere inside of radius+width,
		type width:		float
		param value:	value set within the width
		type value:		float
		'''

		if not center: center = self.axisPosition
		
		x,y=self.getCoordinateSystem(center=center)
		
		r = N.sqrt(x**2+y**2)
	
		self.maskCircleArray = N.where(r >= N.abs(radius), value, 0)
				
		if width > 0:
			self.maskCircleArray *= N.where(r <= (N.abs(radius)+width), 1, 0)
		elif width < 0:
			self.maskCircleArray = N.where(r >= (N.abs(radius)+N.abs(width)), value, 0)

		return self.maskCircleArray.astype(N.float32)
	
	def rect(self, height, width, value=1, center=None ):
		""" Generates a mask-array with values in a rectangular area, 
		and zeros elsewhere, the type of the hologram data is float32
		 	
		param height:	height of the rectangle, for values within set positive,
						negative for outside and 0 for neglecting
		type height:	float
		param width:	width of the rectangle, for values within set positive,
						negative for outside and 0 for neglecting
	 	type width:	float
	 	param value:	value set within the width
	 	type value:	float
	 	param self.size:	self.size of the array
	 	type self.size:	2-tuple
	 	param center:	center of circle, if None = center of array 
	 	type center:	2-tuple		 
		"""

		if not center: center = self.axisPosition
			
		x,y=self.getCoordinateSystem(center=center)
			
		height = height/2
		width = width/2
		if height == 0:
			if width > 0:
				self.maskRectArray = N.where(abs(width) > abs(y), value, 0)
			elif width < 0:
				self.maskRectArray = N.where(abs(width) < abs(y), value, 0)
			else: 
				self.maskRectArray = N.zeros((self.size[0],self.size[1]))
		elif height > 0:
			self.maskRectArray = N.where(abs(height) > abs(x), value, 0)
			if width > 0:
				self.maskRectArray *= N.where(abs(width) > abs(y), 1, 0)
			elif width < 0:
				self.maskRectArray *= N.where(abs(width) < abs(y), 1, 0)
		else:
			self.maskRectArray = N.where(abs(height) < abs(x), value, 0)
			if width > 0:
				self.maskRectArray *= N.where(abs(width) > abs(y), 1, 0)
			elif width < 0:
				self.maskRectArray *= N.where(abs(width) < abs(y), 1, 0)
		
		return self.maskRectArray.astype(N.float32)
			
	def sector(self, zeroAng, startAng, repAng=180, value=1, center=None ):
		""" Generates an array, that consists of sectors with value "value", 
		and
		sectors of size "zeroAng" degree, starting at "startAng",
		repeated every "repAng" degree, rotated clockwise around center
		starting from the x-axis (remember: horizontal = y-axis), 
		whitch are zero 
		the type of	the hologram data is float32
			
		BUG: some angles for repAng just wont work, but everything between zeroAng and
		180 degree works fine !!! -> probably solved by atan2
		NOTE: if you 360 degree isn't a multiple of your angle, not all zero areas 
		have the same size !
				
				
		param zeroAng: 	size of an interval in degree where the pixel values are 0
		param startAng:	angle where the fist zeroAng begins 
		param repAng:	after this angle the next zeroAng interval begins
		param value:	value set outside of "zero areas"
		type value:		float
		
		param center:	center of circle, if None = center of array 
		type center:	2-tuple
		"""
		
		if not center: center = self.axisPosition
			
		x,y=self.getCoordinateSystem(center=center)
					
		#phi = N.arctan(y/x)*180/N.pi   # only defined for 180 degree. Led to errors 
		phi = N.arctan2(y,x)*180/N.pi
			
		self.maskSektorArray = N.where(N.abs(N.mod(phi-startAng,repAng))< zeroAng, 0, value)
			
		return self.maskSektorArray.astype(N.float32)
		
	def gauss(self, sigma, expDecay=2, center=None ):
		""" Returns the multiplied by a rotation-symmetric Gauss-function
		around the center, normed to 2 pi 
			
		param sigma:	Width of exponential decay function 
		type sigma:		int
		param expDecay:	by default the exponential decay 
						is quadratic, change if required 
		type expDecay:	int
		param self.axisAngle:Angle between axis of incident and reflected ray in 
						radians. The first entry is the polar angle and the second the azimuth with respect to x. If None, default is (0,0).
		type self.axisAngle:	2-tuple
		param self.size:	self.size of the array
		type self.size:		2-tuple
		param center:	center of circle, if None = center of array 
		type center:	2-tuple
		"""
			
		if not center: center = self.axisPosition
			
		x,y=self.getCoordinateSystem(center=center)
		
		r = N.sqrt(x**2+y**2)
			
		gauss = N.exp(-(r/sigma)**expDecay)
		self.maskGaussArray=gauss/gauss.max()
		
		return self.maskGaussArray.astype(N.float32)

# ------ TO BE TESTED: NEW 10.10.2016 LUIS------------------------------------------------------------------------------------
	def laguerreGauss(self, sigma, order, charge, expDecay=2, center=None ):
		""" Returns a mask which can be multiplied as aperture function to generate Laguerre-Gauss beams 
		param sigma:	Width of exponential decay function 
		type sigma:		int
		param order:	Order of the generalized Laguerre-Gauss polynomial
		type order:		int
		param charge:	charge, i.e. azimuthal phase number of LG beam
		type charge:	int
		param expDecay:	by default the exponential decay 
						is quadratic, change if required 
		type expDecay:	int
		param center:	center of circle, if None = center of array 
		type center:	2-tuple
		"""	
		if not center: center = self.axisPosition
			
		x,y=self.getCoordinateSystem(center=center)
		
		r = N.sqrt(x**2+y**2)

		L = genlaguerre(order,charge)(2*(r/sigma)**2)
		laguerreGauss = (N.sqrt(2)*(r/sigma))**charge * N.exp(-(r/sigma)**expDecay) * L   
		
		self.maskLGArray=laguerreGauss/laguerreGauss.max()
		
		return self.maskLGArray.astype(N.float32)
	
			
	def gaussLS(self, sigma, lsWidth, expDecay=2, center=None ,direction='y', phaseShift = False):
		""" Returns the multiplied by a rotation-symmetric Gauss-function around the center, normed to 2 pi 
		param sigma:	Width of exponential decay function 
		type sigma:		int
		param expDecay:	by default the exponential decay 
						is quadratic, change if required 
		type expDecay:	int
		param self.axisAngle:Angle between axis of incident and reflected ray in 
						radians. The first entry is the polar angle and the second the azimuth with respect to x. If None, default is (0,0).
		type self.axisAngle:	2-tuple
		param self.size:	self.size of the array
		type self.size:		2-tuple
		param center:	center of circle, if None = center of array 
		type center:	2-tuple
		param direction:	Light Sheet orientation
		param lsWidth:		Light Sheet width
		param phaseShift:	Phase shift of the beam (for interferometry)
		"""
			
		if not center: center = self.axisPosition
			
		x,y=self.getCoordinateSystem(center=center)
		
		if direction=='y':
			gauss = N.exp(-(y/sigma)**expDecay)*N.exp(-(x/lsWidth)**expDecay)
		else:
			gauss = N.exp(-(x/sigma)**expDecay)*N.exp(-(y/lsWidth)**expDecay)
		
			
		
		self.maskGaussArray=gauss/gauss.max()
		
		return self.maskGaussArray.astype(N.float32)
			
			
	def lowPassRect(self, array, sigma, expDecay=2, rot = None):
		""" Returns a RECTANGULAR low pass filtered hologram, only works
		for rectangularly masked holograms, decay function:
		exp(-(x/sigma)^expDecay) which is convoluted with the "array",
		the type of the hologram data is float32
		
		param array:		the array you want to perform an LowPass mask/filter on
		type array:			numpy.ndarray of self.size "self.size"
		param sigma:		Width of exponential decay function 
		type sigma:			int
		param expDecay:		by default the exponential decay is quadratic, change if required 
		type expDecay:		int
		"""
		
		if sigma==0:
			return array
		
		center = N.asarray(array.shape)/2
		
		# for the lowpass filter we don't need the coordinate system of our hologramm
		# as we use it only as a kernel in our fft-convolution
		# QUITE CONTRARY: it is important to make sure that the kernel (later variable lp)
		# is not shifted in any way on our pixel grid before performing the fft2
		# i.e. the center of our guassian filter must be the pixel (0,0)
		# else the low pass mask will be shifted from its original center position
		# after low pass filtering  
	#	if rot == False:		# if mask is short axis
		x,y = N.indices(self.size)
	#	elif rot == True:		# if mask is long axis
	#		y,x = N.indices(self.size)
	#	elif rot == None: 		# default
	#		x,y = N.indices(self.size)
			
		x = (x-center[0])
		y = (y-center[1])
		
		lp = N.exp(-(x/sigma)**expDecay)
		
		
		maskLP = N.abs(N.fft.ifft2(N.fft.fft2(array) * N.fft.fft2(N.fft.fftshift(lp))))
		self.maskLowPassArray = maskLP.astype(RAD)/maskLP.max()
		
		return self.maskLowPassArray


	def lowPass(self, array, sigma, expDecay=2):
		""" Returns the the low pass filtered hologram, only works
		for radially symmetric holograms, decay function:
		exp(-(r/sigma)^expDecay) which is convoluted with the "array",
		the type of the hologram data is float32
		
		param array:		the array you want to perform an LowPass mask/filter
							on
		type array:			numpy.ndarray of self.size "self.size"
		param sigma:		Width of exponential decay function 
		type sigma:			int
		param expDecay:		by default the exponential decay 
								is quadratic, change if required 
		type expDecay:		int
		"""
		
		if sigma==0:
			return array
		
		center = N.asarray(array.shape)/2
			
		
		# for the lowpass filter we don't need the coordinate system of our hologramm
		# as we use it only as a kernel in our fft-convolution
		# QUITE CONTRARY: it is important to make sure that the kernel (later variable lp)
		# is not shifted in any way on our pixel grid before performing the fft2
		# i.e. the center of our guassian filter must be the pixel (0,0)
		# else the low pass mask will be shifted from its original center position
		# after low pass filtering  
		x,y = N.indices(self.size)
		x = (x-center[0])
		y = (y-center[1])
		r = N.sqrt(x**2+y**2)
				
		lp = N.exp(-(r/sigma)**expDecay)
		
		
		maskLP = N.abs(N.fft.ifft2(N.fft.fft2(array) * N.fft.fft2(N.fft.fftshift(lp))))
		self.maskLowPassArray = maskLP.astype(RAD)/maskLP.max()
		
		return self.maskLowPassArray
	
	def random(self, array, mask=1, higher=True):
		""" Generate a random pixel distribution density array 
		(with values from 0 to array.max) and compares 
		it with the given "array", at pixels with random values higher (or lower)
		than "array" the value is set to "mask", elsewhere to 0 
			
		param higher: 		if True, the pixel values of "array" that are 
							higher than the	random spots are set to "mask"
							if False, the pixel values of "array" 
							that are lower than the	random ones are set to "mask"
							all other pixel values are set to 0
		type higher:		boolean
		param mask: 		array of the same size as "array" or a scalar, which
							values shell be set where "array" is changed 
		"""
			
		if N.isscalar(mask):
			value = mask
			mask = N.copy(array)
			mask[:] = value
		elif type(mask)==N.ndarray:
			assert mask.size == array.size
							
		if higher:
			a=1
		else:
			a=-1
			
		randomArr=N.random.rand(array.shape[0], array.shape[1])* array.max()
		spots=N.where(a*array > a*randomArr)
		#self.maskRandomArray = array
		self.maskRandomArray = N.zeros(array.shape)
		self.maskRandomArray[spots]=mask[spots]
	
		return self.maskRandomArray
	
	def killEllipse(self, dx,dy,rot,rG,gauss=True,center=None):
		""" Use for correting an elliptic beam profile of the laser.
		Generates an array with spots set to 1 where a random array [0,1)
		is bigger then a normalized ellipse.
		The intensity of the Ellipse can be ~r or have an gaussian slope
		
		Parameters
		----------
		dx,dy:	float
				semi-minor and semi-major axis respectively
		rot:	float, degree
				rotation axis of ellipse, if 0 major axis is horizontal, clockwise
		rG:		float
				width of gaussion decay, if gauss = False, negtect
		gauss:	boolean
				if true the decay of circle and ellipse is gaussian, 
				if false ~r
		center:	2-tuple
				Position of the center of circle and ellipse
		"""
		if not center: center=[self.axisPosition[0],self.axisPosition[1]]
		
		x,y=self.getCoordinateSystem(center=center)
		
		x1=x*N.cos(rot*N.pi/180)-y*N.sin(rot*N.pi/180)
		y=x*N.sin(rot*N.pi/180)+y*N.cos(rot*N.pi/180)
		x=x1
		
		r = N.sqrt(x**2+y**2) 					# radius
		ell=N.sqrt((x/dx)**2+(y/dy)**2) 		# ellipse with linear decay
		
		if gauss:
			ell = N.exp((ell/rG)**2) 			# ellipse with gaussian decay
			r = N.exp((r/rG)**2) 				#radial symmetric gauss
	
		ell=ell/ell.max()
		
		randomArr=N.random.rand(ell.shape[0], ell.shape[1])
		self.maskKillEllipse=1-N.where(randomArr < ell,1,0)
		return self.maskKillEllipse

class Beam(MiserbHologram):

	def __init__(self, wavelength, correctionWavelength, settings, slmWindow, AU=None):
			
		MiserbHologram.__init__(self, settings.dimensions, None, axisAngle=settings.angleRad, maxLUT=settings.maxLUT[correctionWavelength], correctionWavelength=correctionWavelength, correctionLUTDatapath=settings.correctionLUTDatapath)
		
		self.AU=AU
					
		self.settings=settings
		self.slmWindow=slmWindow
		
		self.center=self.settings.center
		
		self.wavelength=wavelength
			
		self.bfpImage=N.array([1])
			
		self.beamInfo={}	
		self.beamInfo['transmission']=1
		self.beamInfo['wavelength']=self.wavelength
		self.beamInfo['correctionWavelength']=correctionWavelength
		self.beamInfo['dataSet']=False
		
		self.beamInfo['dataGenerated']=False
		self.beamInfo['updated']=False
		
		self.loadSLMIntensity()
		
		self.statusEvents = {
		'update' : thr.Event(),
		'updated' : thr.Event(),
		'show' : thr.Event(),
		'showen' : thr.Event(),
		'showModified' : thr.Event(),
		'showenModified' : thr.Event(),
		'storeUnscatBFP' : thr.Event(),
		'unscatBFPStored': thr.Event(),
		'running' : thr.Event()}
		self.statusEvents['update'].clear()
		self.statusEvents['updated'].set()
		self.statusEvents['show'].clear()
		self.statusEvents['showen'].set()
		self.statusEvents['showModified'].clear()
		self.statusEvents['showenModified'].set()
		self.statusEvents['storeUnscatBFP'].clear()
		self.statusEvents['unscatBFPStored'].set()
		self.statusEvents['running'].set()
				
		self.updateThread = thr.Thread(target = self.updateThreadFunc, name='update')
		self.updateThread.start()	
		self.showThread = thr.Thread(target = self.showThreadFunc, name='show')
		self.showThread.start()	
		self.showModifiedThread = thr.Thread(target = self.showModifiedThreadFunc, name='show')
		self.showModifiedThread.start()	
		self.storeBFPImageThread = thr.Thread(target = self.storeBFPImageThreadFunc, name='show')
		self.storeBFPImageThread.start()	
	
	def loadSLMIntensity(self):
		if self.settings.slmIntensityDatapath.has_key(self.beamInfo['correctionWavelength']):  
			self.intensity=N.load(self.settings.slmIntensityDatapath[self.beamInfo['correctionWavelength']])		
			self.intensityCorrection=(self.intensity/(self.intensity**2+self.settings.slmIntensityCorrectionCoeficient))
			self.doIntensityCorrection=True
		else:
			self.doIntensityCorrection=False
			
	def changeWavelength(self,wavelength):
		self.wavelength=wavelength
		self.beamInfo['wavelength']=self.wavelength
	
	def changeCorrectionWavelength(self,wavelength):
		self.correctionWavelength=wavelength
		self.correctionLUT=N.loadtxt(self.correctionLUTDatapath[self.correctionWavelength])
		self.beamInfo['correctionWavelength']=self.correctionWavelength
		self.loadSLMIntensity()
	
	def setTransmission(self, trans):
		self.beamInfo['transmission']=trans
		
	def copy(self):
		"""Returns a copy of the beam.
		
		@return: Hologram object"""
		holo = Hologram(self.size, self.axisPosition, self.axisAngle, self.maxLUT,self.correctionWavelength,self.correctionLUTDatapath)
		holo.dataArray=self.dataArray.copy()
		
		return holo
	
	def update(self, prepareShow=True, doTiltPositionCorrection=True):
		self.prepareShow=prepareShow
		self.doTiltPositionCorrection=doTiltPositionCorrection
		self.statusEvents['updated'].clear()
		self.statusEvents['update'].set()
		
	def updateThreadFunc(self):
		while self.statusEvents['running'].isSet(): 
			self.statusEvents['update'].wait()
			self._update(prepareShow=self.prepareShow,doTiltPositionCorrection=self.doTiltPositionCorrection)
			self.beamInfo['updated']=True
			self.statusEvents['update'].clear()
			self.statusEvents['updated'].set()
						
	def _prepareShow(self):
		self._calculateSLMBitmap()
		self.beamInfo['dataGenerated'] = True
	
	def _calculateSLMBitmap(self):	
	
		self.convertToRadians()
		#self.dataArray= N.mod(self.dataArray, 2*N.pi)
		self.convertToGreyValues()
		
		if self.correction:
			self.dataCorr = self.correctionLUT[self.dataArray].copy()
		else:
			self.dataCorr = self.dataArray.copy()
		
		if self.beamInfo['transmission'] != 1:
			ran=N.random.rand(self.dataArray.shape[0],self.dataArray.shape[1])
			filt=ran<(self.beamInfo['transmission']**0.25)
			self.dataCorr=self.dataCorr*filt
			
		self.SLMBitmap=numpyArrayToBitmap(self.dataCorr)	
	
	def show(self):
		self.statusEvents['showen'].clear()
		self.statusEvents['show'].set()
	
	def showThreadFunc(self):
		while self.statusEvents['running'].isSet(): 
			self.statusEvents['show'].wait()
			self.statusEvents['updated'].wait()
			if self.beamInfo['dataGenerated']:
				self.slmWindow.displayBitmap(self.SLMBitmap)
			else:
				warning('No Data to show!')
			self.statusEvents['show'].clear()
			self.statusEvents['showen'].set()
	
	def showModified(self, phaseShift, pixel, phaseCorrection=None, mode='onPhasePattern'):
		'''
		Shows a modified version of the hologram. "pixel" is a array boolean of the size of the SLM.
		For each True in the "pixel" the corresponding pixel is shifted by "phaseShift".
		
		Modes:
		'onPhasePattern': The phase of the real phase pattern is shifted
		'onPhaseTotal': The phase of phase plus grating and mask is shifted
		
		phaseCorrection: an additional phase correction can be added. 
		phaseCorrection has to be of the diemensions of the SLM and in RAD  
		'''
		self.phaseShift=phaseShift
		self.pixel=pixel
		self.mode=mode
		self.phaseCorrection=phaseCorrection
		self.statusEvents['showenModified'].clear()
		self.statusEvents['showModified'].set()
				
	def showModifiedThreadFunc(self):
		while self.statusEvents['running'].isSet(): 
			self.statusEvents['showModified'].wait()
			self.statusEvents['updated'].wait()
			if self.beamInfo['updated']:
				
				if self.mode=='onPhaseTotal':
					self.convertToRadians()
					
					self.dataArrayModified=self.dataArray.copy()+self.pixel*self.phaseShift
					
					if self.phaseCorrection!=None:
						self.dataArrayModified=self.dataArrayModified+self.phaseCorrection
									
				elif self.mode=='onPhasePattern':
					self.convertToRadians()
					
					self.dataArrayModified=self.hPhasePattern.dataArray.copy()+self.pixel*self.phaseShift
					
					if self.phaseCorrection!=None:
						self.dataArrayModified=self.dataArrayModified+self.phaseCorrection
					
					self.dataArrayModified=self.dataArrayModified+self.hGrate.dataArray
					self.dataArrayModified=N.multiply(N.mod(self.dataArrayModified,2*N.pi),self.hMask).astype(RAD)
					
				self.dataArrayModified = N.asarray(N.mod(self.dataArrayModified, 2*N.pi)/(2*N.pi)*self.maxLUT, dtype = INT)
				
				if self.correction:
					self.dataCorrModified = self.correctionLUT[self.dataArrayModified].copy()
				else:
					self.dataCorrModified = self.dataArrayModified.copy()
								
				self.SLMBitmapModified=numpyArrayToBitmap(self.dataCorrModified)
				
				self.slmWindow.displayBitmap(self.SLMBitmapModified)
				
			else:
				warning('Beam not updated!')
			self.statusEvents['showModified'].clear()
			self.statusEvents['showenModified'].set()
				
	def waitTillShowen(self):
		self.statusEvents['showen'].wait()
		T.sleep(0.1)
	
	def waitTillUpdated(self):
		self.statusEvents['updated'].wait()
	
	def storeBFPImage(self, cameraManager, average=10):
		
		self.cameraManagerStoreUnscatBFP=cameraManager
		self.averageStoreUnscatBFP=average
		self.statusEvents['unscatBFPStored'].clear()
		self.statusEvents['storeUnscatBFP'].set()
				
	def storeBFPImageThreadFunc(self):
		while self.statusEvents['running'].isSet():
			
			if self.statusEvents['storeUnscatBFP'].isSet():
				cameraManager=self.cameraManagerStoreUnscatBFP
				average=self.averageStoreUnscatBFP
		
				cameraManager.startStreamToWave(cameraManager.getRegionFromFullFrame(), 'streamToAverage', average)
				T.sleep(average*1.5/cameraManager.getFrameRate())
				streamToAverage=cameraManager.movies['streamToAverage']
				data=streamToAverage.data
				self.bfpImage=data[0,:,:,:].mean(axis=2)
				self.statusEvents['unscatBFPStored'].set()
				self.statusEvents['storeUnscatBFP'].clear()
				info('Beam Controller: BFP image stored')
	
				
class BesselBeam(Beam):
	
	def __init__(self, wavelength, correctionWavelength, settings, slmWindow, AU=None):
			
		Beam.__init__(self, wavelength, correctionWavelength, settings, slmWindow, AU=AU)
		self.beamInfo['beamType']='bessel'
				
	def defineBeam(self, NA, x, y, xTilt, yTilt, z, zLength, gaussFilter, sec=0, secRotate=0.0):
		
		#store beam Info
		self.beamInfo['NA']=NA
		self.beamInfo['x']=x
		self.beamInfo['y']=y
		self.beamInfo['xTilt']=xTilt
		self.beamInfo['yTilt']=yTilt
		self.beamInfo['z']=z
		self.beamInfo['zLength']=zLength
		self.beamInfo['gaussFilter']=gaussFilter
		self.beamInfo['dataSet']=True
		self.beamInfo['section']=sec
		self.beamInfo['sectionRotate']=secRotate
		
	def _update(self, prepareShow=True, doTiltPositionCorrection=True):
		
		if self.beamInfo['dataSet'] == False:
			info('BesselBeam: No Values Set!')
			return
			
		NA=self.beamInfo['NA']
		x=self.beamInfo['x']
		if self.AU and self.AU.YPos.has_key(format(self.wavelength, "g")):
			y=self.beamInfo['y']-self.AU.YPos[format(self.wavelength, "g")]
		else:
			y=self.beamInfo['y']
		yTilt=self.beamInfo['yTilt']
		xTilt=self.beamInfo['xTilt']
		z=self.beamInfo['z']
		zLength=self.beamInfo['zLength']
		gaussFilter=self.beamInfo['gaussFilter']
		
		magnification=self.settings.magnification
		nImersion=self.settings.nImersion
		pixelPitch=self.settings.pixelPitch
		px0Norm=self.settings.px0Norm	
		py0Norm=self.settings.py0Norm	
						
		#calculate pixel values from input values
		p=(1.0/magnification)*(self.wavelength*10**-9)/NA/pixelPitch
		if doTiltPositionCorrection==True:
			xTiltCor=-z*N.tan(xTilt)
			yTiltCor=-z*N.tan(yTilt)
		else:
			xTiltCor=0.0
			yTiltCor=0.0
		dxp=(x+xTiltCor)/(magnification*pixelPitch)
		dyp=(y+yTiltCor)/(magnification*pixelPitch)
		
		if self.AU and self.AU.YZAngle.has_key(format(self.wavelength, "g")):
			yTilt=self.beamInfo['yTilt']+self.AU.YZAngle[format(self.wavelength, "g")]
		else:
			yTilt=self.beamInfo['yTilt']
		if self.AU and self.AU.XZAngle.has_key(format(self.wavelength, "g")):
			xTilt=self.beamInfo['xTilt']+self.AU.XZAngle[format(self.wavelength, "g")]
		else:
			xTilt=self.beamInfo['xTilt']
		px=1.0/(N.sin(-xTilt)*(magnification*nImersion*pixelPitch/(self.wavelength*10**-9))+(1.0/(px0Norm*self.wavelength)))
		py=1.0/(N.sin(-yTilt)*(magnification*nImersion*pixelPitch/(self.wavelength*10**-9))+(1.0/(py0Norm*self.wavelength)))
		
				
		zStart=z-zLength/2.0
		rin=zStart/(nImersion*magnification*pixelPitch/NA)
		if rin < 0:
			rin=0.0
			info('Bessel Beam: Beam to long: rin set to 0.')
		deltaR=zLength/(nImersion*magnification*pixelPitch/NA)
							
		#generate Hologram
		hologramPosition=(self.center[0]-dyp, self.center[1]-dxp)	

		
		#x,y=self.getCoordinateSystem(center=hologramPosition)
		#r = N.sqrt(x**2+y**2)
			
		self.hMask = Mask(self.size, self.axisAngle, self.axisPosition)
		self.hMask=self.hMask.circle(rin, deltaR,center=hologramPosition)#/N.sqrt(r)
		
		
		if (self.beamInfo['section']!=None) and (self.beamInfo['sectionRotate']!=None): 
			sec=self.beamInfo['section']
			secRotate=self.beamInfo['sectionRotate']
			sector = Mask(self.size, self.axisAngle, self.axisPosition)
			sector=sector.sector(sec, secRotate-sec/2,center=hologramPosition)
			self.hMask=self.hMask*sector
		
		self.hMask=self.setMasks().lowPass(self.hMask, gaussFilter)
		if self.doIntensityCorrection==True:
			self.hMask=(self.hMask*self.intensityCorrection)
		self.hMask=self.setMasks().random(self.hMask)
		
		#generate Phase
		self.genGrating(px, py, True)
		self.hGrate=self.copy()
							
		self.genAxicon(p, rAxicon=self.size[0], center=hologramPosition)
		self.hPhasePattern=self.copy() 
			
		hPhaseTotal=self.hPhasePattern.copy().add(self.hGrate).copy()	
					
		#store data array
		self.dataArray=hPhaseTotal.maskMultiply(self.hMask).dataArray.copy()
						
		if prepareShow == True:
			self._prepareShow()

class PlaneWave(Beam):
	
	def __init__(self, wavelength, correctionWavelength, settings, slmWindow, AU=None):
			
		Beam.__init__(self, wavelength, correctionWavelength, settings, slmWindow, AU=AU)
		self.beamInfo['beamType']='plane'
				
	def defineBeam(self, xTilt, yTilt):
		
		#store beam Info
		self.beamInfo['xTilt']=xTilt
		self.beamInfo['yTilt']=yTilt
		self.beamInfo['dataSet']=True
				
	def _update(self, prepareShow=True, doTiltPositionCorrection=True):
		
		if self.beamInfo['dataSet'] == False:
			info('PlaneWave: No Values Set!')
			return
							
		magnification=self.settings.magnification
		nImersion=self.settings.nImersion
		pixelPitch=self.settings.pixelPitch
		px0Norm=self.settings.px0Norm	
		py0Norm=self.settings.py0Norm	
						
		#calculate pixel values from input values
		if self.AU and self.AU.YZAngle.has_key(format(self.wavelength, "g")):
			yTilt=self.beamInfo['yTilt']+self.AU.YZAngle[format(self.wavelength, "g")]
		else:
			yTilt=self.beamInfo['yTilt']
		if self.AU and self.AU.XZAngle.has_key(format(self.wavelength, "g")):
			xTilt=self.beamInfo['xTilt']+self.AU.XZAngle[format(self.wavelength, "g")]
		else:
			xTilt=self.beamInfo['xTilt']
		px=1.0/(N.sin(-xTilt)*(magnification*nImersion*pixelPitch/(self.wavelength*10**-9))+(1.0/(px0Norm*self.wavelength)))
		py=1.0/(N.sin(-yTilt)*(magnification*nImersion*pixelPitch/(self.wavelength*10**-9))+(1.0/(py0Norm*self.wavelength)))
				
		self.hMask=N.ones(self.size)
				
		#generate Phase
		self.genGrating(px, py, True)
		
		self.hPhasePattern=self.copy() 
			
											
		if prepareShow == True:
			self._prepareShow()

class MultiBesselBeam(BesselBeam):
	
	
	def __init__(self, wavelength, correctionWavelength, settings, slmWindow, AU=None):
		
		self.statusEventsMB = {
		'updateAll' : thr.Event(),
		'updatedAll' : thr.Event(),
		'showAll' : thr.Event(),
		'showenAll' : thr.Event()}
		self.statusEventsMB['updateAll'].clear()
		self.statusEventsMB['updatedAll'].set()
		self.statusEventsMB['showAll'].clear()
		self.statusEventsMB['showenAll'].set()
				
		BesselBeam.__init__(self, wavelength, correctionWavelength, settings, slmWindow, AU)
		
		self.beamInfo['beamType']='multiBesselBeam'
		
		self.beamElementList={}   # list of elements. Each elemten represent one beam. 
		self.dataArrayList={}
		
		self.globalMaskSet=False
										
		self.updateAllThread = thr.Thread(target = self.updateAllThreadFunc, name='updateAll')
		self.updateAllThread.start()	
		self.showThread = thr.Thread(target = self.showThreadFunc, name='show')
		self.showThread.start()	
		
	def addBeamElement(self, name, NA, x, y, xTilt, yTilt, z, zLength, gaussFilter, active = True):
		
		#get beam information
		self.defineBeam(NA, x, y, xTilt, yTilt, z, zLength, gaussFilter)
		
		#store beam information
		self.beamInfo['active']=active
		self.beamInfo['updated']=False
		self.beamElementList[name]=self.beamInfo.copy()
		

	def removeBeamElement(self, name):
			
		if not self.beamElementList.has_key(name):
			info("Beam Element not existing")
		else:
			del self.beamElementList[name]
			del self.dataArrayList[name]
	
	def turnElementOn(self, name):
		
		if not self.beamElementList.has_key(name):
			info("Beam Element not existing")
		else:
			if self.beamElementList[name]['active']==False: 
				self.beamElementList[name]['active']=True
			else:
				info("Beam Element allredy active")
	
	def turnElementOff(self, name):
		
		if not self.beamElementList.has_key(name):
			info("Beam Element not existing")
		else:
			if self.beamElementList[name]['active']==True: 
				self.beamElementList[name]['active']=False
			else:
				info("Beam Element allredy not active")
	
	def setGlobalMask(self, NA, z, zLength, gaussFilter, x=0, y=0, xTilt=0, yTilt=0):
		
		
		if self.AU:
			y=y+self.AU.YPos[format(self.wavelength, "g")]
		else:
			y=y
		if self.AU:
			xTilt=xTilt+self.AU.XZAngle[format(self.wavelength, "g")]
			yTilt=yTilt+self.AU.YZAngle[format(self.wavelength, "g")]
		else:
			xTilt=xTilt
			yTilt=yTilt
				
		magnification=self.settings.magnification
		nImersion=self.settings.nImersion
		pixelPitch=self.settings.pixelPitch
		px0Norm=self.settings.px0Norm	
		py0Norm=self.settings.py0Norm	
						
		#calculate pixel values from input values
		px=1.0/(N.sin(-xTilt)*(magnification*nImersion*pixelPitch/(self.wavelength*10**-9))+(1.0/(px0Norm*self.wavelength)))
		py=1.0/(N.sin(-yTilt)*(magnification*nImersion*pixelPitch/(self.wavelength*10**-9))+(1.0/(py0Norm*self.wavelength)))
		p=(1.0/magnification)*(self.wavelength*10**-9)/NA/pixelPitch
		xTiltCor=-z*N.tan(xTilt)
		yTiltCor=-z*N.tan(yTilt)
		dxp=(x+xTiltCor)/(magnification*pixelPitch)
		dyp=(y+yTiltCor)/(magnification*pixelPitch)
				
		zStart=z-zLength/2.0
		rin=zStart/(nImersion*magnification*pixelPitch/NA)
		if rin < 0:
			rin=0.0
			info('Multi Bessel Beam: Beam to long: rin set to 0.')
		deltaR=zLength/(nImersion*magnification*pixelPitch/NA)
							
	
		hologramPosition=(self.center[0]-dyp, self.center[1]-dxp)	
				
		#generateMask	
		self.globalMask=self.setMasks().lowPass(self.setMasks().circle(rin, deltaR,center=hologramPosition), gaussFilter)
		if self.doIntensityCorrection==True:
			self.globalMask=self.globalMask*self.intensityCorrection
		self.globalMask=self.setMasks().random(self.globalMask)
		
		self.globalMaskSet=True
	
	def disbaleGlobalMask(self):
		
		self.globalMaskSet=False
		
	def updateAllElements(self, onlyUpdateChangedElements=False):
		self.onlyUpdateChangedElements=onlyUpdateChangedElements
		self.statusEventsMB['updatedAll'].clear()
		self.statusEventsMB['updateAll'].set()
			
	def updateAllThreadFunc(self):
		while self.statusEvents['running'].isSet(): 
			self.statusEventsMB['updateAll'].wait()
			self._updateAllElements(onlyUpdateChangedElements=self.onlyUpdateChangedElements)
			self.statusEventsMB['updateAll'].clear()
			self.statusEventsMB['updatedAll'].set()
	
	def _updateAllElements(self, onlyUpdateChangedElements=False):		
			
		elementNames=self.beamElementList.keys()
		
		for i in range(len(elementNames)):
			if self.beamElementList[elementNames[i]]['updated']==False or onlyUpdateChangedElements == False:
				NA=self.beamElementList[elementNames[i]]['NA']
				x=self.beamElementList[elementNames[i]]['x']
				y=self.beamElementList[elementNames[i]]['y']
				xTilt=self.beamElementList[elementNames[i]]['xTilt']
				yTilt=self.beamElementList[elementNames[i]]['yTilt']
				z=self.beamElementList[elementNames[i]]['z']
				zLength=self.beamElementList[elementNames[i]]['zLength']
				gaussFilter=self.beamElementList[elementNames[i]]['gaussFilter']
				active=self.beamElementList[elementNames[i]]['active']
														
				#get data array
				self.defineBeam(NA, x, y, xTilt, yTilt, z, zLength, gaussFilter)
				self.update(False, False)
				self.statusEvents['updated'].wait()		
							
				#store data array
				self.dataArrayList[elementNames[i]]=self.dataArray.copy()
				
				self.beamElementList[elementNames[i]]['updated']=True
					
		#prepare Data to show on SLM
		self._prepareShow()
	
	def _prepareShow(self):
		
		self.setZero()	
		
		elementNames=self.beamElementList.keys()
		
		for i in range(len(elementNames)):
			if self.beamElementList[elementNames[i]] ['active']==True:
				self.dataArray=self.dataArray+self.dataArrayList[elementNames[i]]
		
		if self.globalMaskSet == True:
			self.maskMultiply(self.globalMask)
		
		self._calculateSLMBitmap()
		self.beamInfo['dataGenerated'] = True
	
	def show(self):
		self.statusEventsMB['showenAll'].clear()
		self.statusEventsMB['showAll'].set()
	
	def showThreadFunc(self):
		while self.statusEvents['running'].isSet(): 
			self.statusEventsMB['showAll'].wait()
			self.statusEventsMB['updatedAll'].wait()
			if self.beamInfo['dataGenerated']:
				self.slmWindow.displayBitmap(self.SLMBitmap)
			else:
				warning('No Data to show!')
			self.statusEventsMB['showAll'].clear()
			self.statusEventsMB['showenAll'].set()
	
	def waitTillShowen(self):
		self.statusEventsMB['showenAll'].wait()
	
	def waitTillUpdatedAll(self):
		self.statusEventsMB['updatedAll'].wait()
	
	def showModified(self, phaseShift, pixel):
		info('MultiBesselBeam: showModiefied is not implemented for MultiBesselBeam')
		return
	
	def showModifiedThreadFunc(self):
		info('MultiBesselBeam: showModiefied is not implemented for MultiBesselBeam')
		return

class RectangleBesselBeam(Beam):
	
	def __init__(self, wavelength, correctionWavelength, settings, slmWindow, AU=None):
			
		Beam.__init__(self, wavelength, correctionWavelength, settings, slmWindow, AU=AU)
		self.beamInfo['beamType']='rectBessel'
			
	def defineBeam(self, NA, x, y, xTilt, yTilt, z, zLength, gaussFilter, sec=0, secRotate=0.0):
		
		#store beam Info
		self.beamInfo['NA']=NA
		self.beamInfo['x']=x
		self.beamInfo['y']=y
		self.beamInfo['xTilt']=xTilt
		self.beamInfo['yTilt']=yTilt
		self.beamInfo['z']=z
		self.beamInfo['zLength']=zLength
		self.beamInfo['gaussFilter']=gaussFilter
		self.beamInfo['dataSet']=True
		self.beamInfo['section']=sec
		self.beamInfo['sectionRotate']=secRotate
	
	def getIntFactor(self):
		if self.beamInfo['dataSet'] == False:
			info('BesselBeam: No Values Set!')
			return
			
		zLength=self.beamInfo['zLength']
		
		magnification=self.settings.magnification
			
	
		zLengthSLM=zLength/magnification**2

		EFieldFT=zLengthSLM
		
		return N.abs(EFieldFT.max())
		
		
	def _update(self, prepareShow=True, doTiltPositionCorrection=True):
		
		if self.beamInfo['dataSet'] == False:
			info('BesselBeam: No Values Set!')
			return
			
		NA=self.beamInfo['NA']
		x=self.beamInfo['x']
		if self.AU and self.AU.YPos.has_key(format(self.wavelength, "g")):
			y=self.beamInfo['y']-self.AU.YPos[format(self.wavelength, "g")]
		else:
			y=self.beamInfo['y']
		yTilt=self.beamInfo['yTilt']
		xTilt=self.beamInfo['xTilt']
		z=-self.beamInfo['z']#-self.beamInfo['zLength']/2
		zLength=self.beamInfo['zLength']
		gaussFilter=self.beamInfo['gaussFilter']
		
		magnification=self.settings.magnification
		nImersion=self.settings.nImersion
		pixelPitch=self.settings.pixelPitch
		px0Norm=self.settings.px0Norm	
		py0Norm=self.settings.py0Norm	
						
		#calculate pixel values from input values
		if doTiltPositionCorrection==True:
			xTiltCor=z*N.tan(xTilt)
			yTiltCor=z*N.tan(yTilt)
		else:
			xTiltCor=0.0
			yTiltCor=0.0
		dxp=(x+xTiltCor)/(magnification*pixelPitch)
		dyp=(y+yTiltCor)/(magnification*pixelPitch)
		
		if self.AU and self.AU.YZAngle.has_key(format(self.wavelength, "g")):
			yTilt=self.beamInfo['yTilt']+self.AU.YZAngle[format(self.wavelength, "g")]
		else:
			yTilt=self.beamInfo['yTilt']
		if self.AU and self.AU.XZAngle.has_key(format(self.wavelength, "g")):
			xTilt=self.beamInfo['xTilt']+self.AU.XZAngle[format(self.wavelength, "g")]
		else:
			xTilt=self.beamInfo['xTilt']
		px=1.0/(N.sin(-xTilt)*(magnification*nImersion*pixelPitch/(self.wavelength*10**-9))+(1.0/(px0Norm*self.wavelength)))
		py=1.0/(N.sin(-yTilt)*(magnification*nImersion*pixelPitch/(self.wavelength*10**-9))+(1.0/(py0Norm*self.wavelength)))
		
		sampleFactor=1#4
		
		kx,ky=self.getCoordinateSystemKSpace()
		dkx=2*N.pi/(self.size[0]*pixelPitch)/sampleFactor
		dky=2*N.pi/(self.size[1]*pixelPitch)/sampleFactor
		kr=N.sqrt((kx*dkx)**2+(ky*dky)**2)
		
		k0=(2.0*N.pi/(self.wavelength*10**-9))
		kz=N.sqrt(N.array(k0**2-kr**2,dtype=complex))
		
		zSLM=z/magnification**2
		zLengthSLM=zLength/magnification**2
		gaussFilterSLM=gaussFilter*10**-6/magnification**2
		#NAMaxSLM=gaussFilter*magnification
		NASLM=NA*magnification
		
		kz0=k0*N.sqrt((1-NASLM**2))	
		#kzMin=k0*N.sqrt((1-NAMaxSLM**2))		
		self.EFieldFT=(zLengthSLM/kz)*N.sinc(((kz-kz0)*zLengthSLM/2)/N.pi)*N.exp(-1j*(kz-kz0)*zSLM)*N.exp(-(kz-kz0)**2*gaussFilterSLM**2/4)
		#self.hannFilter=0.5*(1+N.cos((kz-kz0)*N.pi/(kzMin-kz0)))*((kz>(kzMin))*1.0)*((kz<(2*kz0-kzMin))*1.0)
		#self.EFieldFT=(zLengthSLM/kz)*N.sinc(((kz-kz0)*zLengthSLM/2)/N.pi)*N.exp(-1j*(kz-kz0)*zSLM)*self.hannFilter
				
		self.EField=N.fft.ifftshift(N.fft.fft2(N.fft.fftshift(self.EFieldFT)))
		
		sizePart0=self.size[0]/sampleFactor
		sizePart1=self.size[1]/sampleFactor
		
		EFieldAbs=N.abs(self.EField[(sampleFactor-1)*sizePart0/2:(sampleFactor+1)*sizePart0/2,(sampleFactor-1)*sizePart1/2:(sampleFactor+1)*sizePart1/2])
		EFieldAbs=EFieldAbs/EFieldAbs.max()
		EFieldAngle=-N.angle(self.EField[(sampleFactor-1)*sizePart0/2:(sampleFactor+1)*sizePart0/2,(sampleFactor-1)*sizePart1/2:(sampleFactor+1)*sizePart1/2])	
				
		EFieldAbs=Scip.misc.imresize(EFieldAbs,self.size)
		EFieldAngle=2.0*N.pi*Scip.misc.imresize(EFieldAngle,self.size)/255.0
				
		self.test1=EFieldAbs
		self.test2=EFieldAngle
				
		hologramPosition=[self.center[0]-dyp, self.center[1]-dxp]
		shiftX=N.round(self.size[1]/2-hologramPosition[1])
		shiftY=N.round(self.size[0]/2-hologramPosition[0])
		EFieldAbs=Scip.ndimage.interpolation.shift(EFieldAbs,[-shiftY,-shiftX])
		EFieldAngle=Scip.ndimage.interpolation.shift(EFieldAngle,[-shiftY,-shiftX])

		
		if self.doIntensityCorrection==True:
			#self.hMask=((EFieldAbs)*(self.intensityCorrection**2))
			self.hMask=((EFieldAbs**0.5)*(self.intensityCorrection))
		else:
			self.hMask=(EFieldAbs**0.5)
		self.hMask=self.setMasks().random(self.hMask)						
		
				
		self.dataArray=N.array(EFieldAngle,dtype=RAD)
						
		#p=(1.0/magnification)*(self.wavelength*10**-9)/NA/pixelPitch
		#self.genAxicon(p, rAxicon=self.size[0], center=hologramPosition)
				
		self.hPhasePattern=self.copy() 
		
		self.genGrating(px, py, True)
		self.hGrate=self.copy()
		
		hPhaseTotal=self.hPhasePattern.copy().add(self.hGrate.copy()).copy()
				
		self.dataArray=hPhaseTotal.maskMultiply(self.hMask).dataArray.copy()
		
								
		if prepareShow == True:
			self._prepareShow()
				
class GaussBeam(Beam):	
	
	def __init__(self, wavelength, correctionWavelength, settings, slmWindow, AU=None):
			
		Beam.__init__(self, wavelength, correctionWavelength, settings, slmWindow, AU)
		self.beamInfo['beamType']='gauss'
				
	def defineBeam(self, NA, x, y, xTilt, yTilt, z):
		
		#store beam Info
		self.beamInfo['NA']=NA
		self.beamInfo['x']=x
		self.beamInfo['y']=y
		self.beamInfo['xTilt']=xTilt
		self.beamInfo['yTilt']=yTilt
		self.beamInfo['z']=z
		self.beamInfo['dataSet']=True

				
	def _update(self, prepareShow=True, doTiltPositionCorrection=True):
		
		if self.beamInfo['dataSet'] == False:
			info('GaussBeam: No Values Set!')
			return
		
		NA=self.beamInfo['NA']
		x=self.beamInfo['x']
		if self.AU and self.AU.YPos.has_key(format(self.wavelength, "g")):
			y=self.beamInfo['y']-self.AU.YPos[format(self.wavelength, "g")]
		else:
			y=self.beamInfo['y']
		yTilt=self.beamInfo['yTilt']
		xTilt=self.beamInfo['xTilt']
		z=self.beamInfo['z']
		#asymmetryParam =self.beamInfo['asymmetryParam']
				
		magnification=self.settings.magnification
		nImersion=self.settings.nImersion
		pixelPitch=self.settings.pixelPitch
		px0Norm=self.settings.px0Norm	
		py0Norm=self.settings.py0Norm	
						
		#calculate pixel values from input values
		p=(1.0/magnification)*(self.wavelength*10**-9)/NA/pixelPitch
		if doTiltPositionCorrection==True:
			xTiltCor=-z*N.tan(xTilt)
			yTiltCor=-z*N.tan(yTilt)
		else:
			xTiltCor=0.0
			yTiltCor=0.0
		dxp=(x+xTiltCor)/(magnification*pixelPitch)
		dyp=(y+yTiltCor)/(magnification*pixelPitch)
				
		if self.AU and self.AU.YZAngle.has_key(format(self.wavelength, "g")):
			yTilt=self.beamInfo['yTilt']+self.AU.YZAngle[format(self.wavelength, "g")]
		else:
			yTilt=self.beamInfo['yTilt']
		if self.AU and self.AU.XZAngle.has_key(format(self.wavelength, "g")):
			xTilt=self.beamInfo['xTilt']+self.AU.XZAngle[format(self.wavelength, "g")]
		else:
			xTilt=self.beamInfo['xTilt']
		px=1.0/(N.sin(-xTilt)*(magnification*nImersion*pixelPitch/(self.wavelength*10**-9))+(1.0/(px0Norm*self.wavelength)))
		py=1.0/(N.sin(-yTilt)*(magnification*nImersion*pixelPitch/(self.wavelength*10**-9))+(1.0/(py0Norm*self.wavelength)))
		
				
		zSLM=z/magnification**2
		NASLM=NA*magnification
		w0=self.wavelength*10**-9/(N.sqrt(2)*N.pi*NASLM)
		z0=w0**2*N.pi/(self.wavelength*10**-9)
		R=zSLM*(1+z0**2/zSLM**2)
		#rLens=(N.sqrt(2)*R*self.wavelength*10**-9)**0.5/pixelPitch
		rLens=(2*R*self.wavelength*10**-9)**0.5/pixelPitch
		#rMask=(N.sqrt(N.sqrt(2))*w0*(1+zSLM**2/z0**2)**0.5)/pixelPitch
		rMask=(1.0/N.sqrt(2)*w0*(1+zSLM**2/z0**2)**0.5)/pixelPitch
							
		#generate Hologram
		hologramPosition=(self.center[0]-dyp, self.center[1]-dxp)	
	
		#self.hMask=self.setMasks().gaussAsymmetric(rMask, expDecay=2, center=hologramPosition, asyFactor=asymmetryParam)
		self.hMask=self.setMasks().gauss(rMask, expDecay=2, center=hologramPosition)
		
		if self.doIntensityCorrection==True:
			self.hMask=self.hMask*self.intensityCorrection
		self.hMask=self.setMasks().random(self.hMask).astype(INT)
				
		self.genGrating(N.float32(px), N.float32(py), True)
		self.hGrate=self.copy()
				
		#self.generateFresnelLensAsymmetric(2.0*N.pi, rLens, center=hologramPosition, asyFactor=asymmetryParam)
		self.generateFresnelLens(2.0*N.pi, rLens, center=hologramPosition)
		self.hPhasePattern=self.copy() 
			
		hPhaseTotal=self.hPhasePattern.add(self.hGrate).copy()	
					
		#store data array
		self.dataArray=hPhaseTotal.maskMultiply(self.hMask).dataArray.copy()
						
		
		self.metaInfo={"px":px,"py":py}
				
		if prepareShow == True:
			self._prepareShow()	


			
class GaussLS(Beam):	
	
	def __init__(self, wavelength, correctionWavelength, settings, slmWindow, AU=None):
			
		Beam.__init__(self, wavelength, correctionWavelength, settings, slmWindow, AU)
		self.beamInfo['beamType']='gaussLS'
		self.beamInfo['direction']='y'
		self.beamInfo['lsWidth']=45
		self.beamInfo['phaseShift']=False
		
		
				
	def defineBeam(self, NA, x, y, xTilt, yTilt, z):
		
		#store beam Info
		self.beamInfo['NA']=NA
		self.beamInfo['x']=x
		self.beamInfo['y']=y
		self.beamInfo['xTilt']=xTilt
		self.beamInfo['yTilt']=yTilt
		self.beamInfo['z']=z
		self.beamInfo['dataSet']=True
		
				
	def _update(self, prepareShow=True, doTiltPositionCorrection=True):
		
		if self.beamInfo['dataSet'] == False:
			info('GaussBeam: No Values Set!')
			return
		
		NA=self.beamInfo['NA']
		x=self.beamInfo['x']
		if self.AU and self.AU.YPos.has_key(format(self.wavelength, "g")):
			y=self.beamInfo['y']-self.AU.YPos[format(self.wavelength, "g")]
		else:
			y=self.beamInfo['y']
		yTilt=self.beamInfo['yTilt']
		xTilt=self.beamInfo['xTilt']
		z=self.beamInfo['z']
		direction =self.beamInfo['direction']
		lsWidth = self.beamInfo['lsWidth']*10**-6/(self.settings.magnification*self.settings.pixelPitch)
				
		magnification=self.settings.magnification
		nImersion=self.settings.nImersion
		pixelPitch=self.settings.pixelPitch
		px0Norm=self.settings.px0Norm	
		py0Norm=self.settings.py0Norm	
						
		#calculate pixel values from input values
		p=(1.0/magnification)*(self.wavelength*10**-9)/NA/pixelPitch
		if doTiltPositionCorrection==True:
			xTiltCor=-z*N.tan(xTilt)
			yTiltCor=-z*N.tan(yTilt)
		else:
			xTiltCor=0.0
			yTiltCor=0.0
		dxp=(x+xTiltCor)/(magnification*pixelPitch)
		dyp=(y+yTiltCor)/(magnification*pixelPitch)
				
		if self.AU and self.AU.YZAngle.has_key(format(self.wavelength, "g")):
			yTilt=self.beamInfo['yTilt']+self.AU.YZAngle[format(self.wavelength, "g")]
		else:
			yTilt=self.beamInfo['yTilt']
		if self.AU and self.AU.XZAngle.has_key(format(self.wavelength, "g")):
			xTilt=self.beamInfo['xTilt']+self.AU.XZAngle[format(self.wavelength, "g")]
		else:
			xTilt=self.beamInfo['xTilt']
		px=1.0/(N.sin(-xTilt)*(magnification*nImersion*pixelPitch/(self.wavelength*10**-9))+(1.0/(px0Norm*self.wavelength)))
		py=1.0/(N.sin(-yTilt)*(magnification*nImersion*pixelPitch/(self.wavelength*10**-9))+(1.0/(py0Norm*self.wavelength)))
		
				
		zSLM=z/magnification**2
		NASLM=NA*magnification
		w0=self.wavelength*10**-9/(N.sqrt(2)*N.pi*NASLM)
		z0=w0**2*N.pi/(self.wavelength*10**-9)
		R=zSLM*(1+z0**2/zSLM**2)
		#rLens=(N.sqrt(2)*R*self.wavelength*10**-9)**0.5/pixelPitch
		rLens=(2*R*self.wavelength*10**-9)**0.5/pixelPitch
		#rMask=(N.sqrt(N.sqrt(2))*w0*(1+zSLM**2/z0**2)**0.5)/pixelPitch
		rMask=(1.0/N.sqrt(2)*w0*(1+zSLM**2/z0**2)**0.5)/pixelPitch
							
		#generate Hologram
		hologramPosition=(self.center[0]-dyp, self.center[1]-dxp)	
	
		self.hMask=self.setMasks().gaussLS(rMask, lsWidth= lsWidth, expDecay=2, center=hologramPosition, direction=direction)
		
		if self.doIntensityCorrection==True:
			self.hMask=self.hMask*self.intensityCorrection
		self.hMask=self.setMasks().random(self.hMask).astype(INT)
				
		self.genGrating(N.float32(px), N.float32(py), True)
		self.hGrate=self.copy()
				
		self.generateFresnelLensLS(2.0*N.pi, rLens, center=hologramPosition, direction=direction)
		self.hPhasePattern=self.copy()
		
		#if self.beamInfo['phaseShift'] == 'True':
	#		if self.hPhasePattern.getType()==INT:
	#			self.hPhasePattern += self.maxLUT/2
	#		elif self.hPhasePatttern.getType()==RAD:
	#			self.hPhasePattern += N.pi 				
			
		hPhaseTotal=self.hPhasePattern.add(self.hGrate).copy()	
					
		#store data array
		self.dataArray=hPhaseTotal.maskMultiply(self.hMask).dataArray.copy()
						
		
		self.metaInfo={"px":px,"py":py}
				
		if prepareShow == True:
			self._prepareShow()
			
			
	def updateWithAddPhaseShift(self, phaseShift, prepareShow=True):
		self.beamInfo['phaseShift']=phaseShift				
		info('Entering Phase Shift Function')
		if self.beamInfo['phaseShift'] == True:
			info('Inside first if clause')
			if self.hPhasePattern.getType()==INT:
				info('Inside INT if clause')
				self.hPhasePattern += self.maxLUT/2
			elif self.hPhasePattern.getType()==RAD:
				info('Inside RAD if clause')
				info('hPhasePattern before adding pi')
				info(self.hPhasePattern)
				self.hPhasePattern.dataArray += N.pi
				info('hPhasePattern after adding pi')
				info(self.hPhasePattern)
		
		hPhaseTotal=self.hPhasePattern.copy()
		#This was greyed out. If it breaks it's Anjan's fault.
		#hPhaseTotal=self.hPhasePattern.add(self.hGrate).copy()	
					
		#store data array
		self.dataArray=hPhaseTotal.maskMultiply(self.hMask).dataArray.copy()
		if prepareShow == True:
			self._prepareShow()
		
		#self.update()
		#self.waitTillUpdated()
					

	def updateWithStepPhaseShift(self, phaseShift, prepareShow=True):
		self.beamInfo['phaseShift']=phaseShift				
		info('Entering Phase Shift Function')
		if self.beamInfo['phaseShift'] == True:
			info('Inside first if clause')
			if self.hPhasePattern.getType()==INT:
				info('Inside INT if clause')
				self.hPhasePattern += self.maxLUT/2
			elif self.hPhasePattern.getType()==RAD:
				info('Inside RAD if clause')
				info('hPhasePattern before adding pi')
				info(self.hPhasePattern)
				self.hPhasePattern.dataArray += 2*N.pi/5
				info('hPhasePattern after adding pi')
				info(self.hPhasePattern)
		
		hPhaseTotal=self.hPhasePattern.copy()
		#This was greyed out. If it breaks it's Anjan's fault.
		#hPhaseTotal=self.hPhasePattern.add(self.hGrate).copy()	
					
		#store data array
		self.dataArray=hPhaseTotal.maskMultiply(self.hMask).dataArray.copy()
		if prepareShow == True:
			self._prepareShow()
			
		
#class GerchbergSaxtonAlgorithm(Hologram):
#	def __init__(self,liveImg,goal,iterations,minEff=0.85,minDiff=0., startHolo=None):
#		"""Iteravely generates a hologram using an implementation of the 
#		Gerchberg-Saxton algorithm to correcty account for a deformation of the
#		beam or the SLM
#		
#		Parameters
#		----------
#		liveImg:	live image source of camera used for this Algorithm
#		goal :		2D NumPy array of integers or floats 
#					the image the SLM would display generate in the BFP if there where
#					no deformations (HAS TO BE THE SAME SIZE AS THE HOLOGRAM)
#		iterations:	integer
#					the maximum number of iterations for the algorithm
#		minEff:		float		
#					the algorithm stops if the calculated efficiency of the 
#					current hologram reaches the given the target efficiency 
#		minDiff: 	float
#					the algorithm stops if the calculated efficiency of the 
#					hologram improves less then minDiff
#		startHolo: 	Optional hologram the iteration starts with.
#		
#		Returns
#		----------
#		A list of two things:
#		0. The actual Hologram for correcting the SLM
#		1. The 'powerEfficiency' that contains a matrix of the calculated efficiency (in arbitrary units) 
#			of the hologram for each iteration
#				
#		powerEfficiency can be used to keep track of the convergence of the 
#			algorithm. The GS algorithm has always improved power efficiency w/ 
#			exponential decay in tests, but it is possible that power efficiency
#			may not increase monotonically, in which case it may not be desirable
#			to use minDiff. The function for calculating the efficiency also assumes
#			that the image is mostly binary, composed of min and max values."""
#	
#		assert self.size == goal.shape
#		self.convertToRadians()
#				
#		# normalize the image for the range 0-1
#		goal = goal.astype(N.float32)/goal.max()
#		
#		img = N.fft.fftshift(goal) 
#		
#		if startHolo:
#			ph = startHolo.dataArray
#		else:
#			ph = N.random.rand(self.size[0], self.size[1]).astype(N.float32) * 2* N.pi()
#			#ph = (ph - 0.5)*2*N.pi
#		
#		newImg = img * N.exp(1j*ph)
#		
#		# keep track of the convergence of the algorithm
#		powerFraction = N.zeros(n)
#		# The GS algorithm usually improves power efficiency w/ exponential decay	
#		
#		prevEff = 0
#		improvement = 1
#		k = 0
#		while (k < n and (prevEff < minEff ) and  (improvement > minDiff)):
#
#			
#			# improvement > minDiff can cause problems if the GS does not improve 
#			# efficiency with an exponential decay, as it has in tests
#			
#			# fourier transform image
#			ft = N.fft.fft2(newImg)
#			holo = N.angle(ft)
#			ftph = N.exp(1j*holo)
#			ift = N.fft.ifft2(ftph)
#			# new phase
#			ph = N.angle(ift)
#		
#			# standard GS coefficient replacement
#			newImg = img*N.exp(1j*ph)
#			
#			# calculate power fraction
#			powerInImage = N.sum(N.power(N.abs(ift),2)*img)
#			
#			powerFraction[k] = powerInImage
#			improvement = powerInImage - prevEff
#			prevEff = powerInImage
#			k += 1
#			
#		self.metaInfo['reconstruction'] = ift
#		self.metaInfo['powerEfficiency'] = powerFraction[:k].copy()
#		self.dataArray = N.asarray(holo, RAD)