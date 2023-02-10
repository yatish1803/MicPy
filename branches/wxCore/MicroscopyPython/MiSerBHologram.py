#===============================================================================
# This file is unused at the moment.
#===============================================================================

#***** formerly: Theory.py *****
import numpy as N
import Settings
from MicroscopyPython.DataStructures.TiffStack import TIFFStackWriter

class Axicon:
	"""Class that represents a phase axicon.
	
	Use this class to compute and display cone shaped phases to an
	SLM window."""
	# This class should be implemented as a method of class Hologram
	def __init__(self, slmWindow, dimensions = (1024, 768), \
		rPeriod = 10, center = (0, 0)):
		"""
		@param slmWindow: The window to display this axicon in.
		@type slmWindow: L{Display.VTK2dWindow}
		
		@param dimensions: The size of the pattern in columns / rows.
		@type dimensions: 2-element list of Integers
		
		@param rPeriod: See L{computePattern}
		@type rPeriod: Float
		
		@param center: See L{computePattern}
		@type center: 2-element list of Integers"""
		
		self.slmWindow = slmWindow
		self.dimensions = N.array(dimensions)
		
		x, y = N.meshgrid(range(dimensions[0]), range(dimensions[1]))
		
		self.x = x - (dimensions[0] / 2)
		self.y = y - (dimensions[1] / 2)
		self.r = N.sqrt(self.x**2 + self.y **2)
		
		self.computePattern(center, rPeriod)
	
	def computePattern(self, center, rPeriod):
		"""Compute the axicon pattern with the given parameters.
		
		This method will assign self.rawAxicon, self.modAxicon and
		self.data with the shifted cone axicon, blazed axicon, and
		scaled axicon (0..255), respectively.
		
		@param center: Shifts the center of the axicon relative to the
		center of dimensions. x/y
		@type center: 2-element list of Integers
		
		@param rPeriod: The two-pi period of the axicon. The structure
		will have a periodicity of rPeriod. During one period the
		value will rise from zero to 255. Set rPeriod to
		max(dimensions) in order to have no modulus effect.
		@type rPeriod: Float"""
		rmax=N.sqrt(((self.dimensions / 2)**2).sum())
		rnorm=self.r / rmax
		
		axiconMaxPhase = rPeriod/rmax
		self.rawAxicon = N.roll(N.roll(rnorm, center[0], 1), center[1], 0)
		self.modAxicon = N.mod(self.rawAxicon, axiconMaxPhase) / axiconMaxPhase * 255
		self.data = self.modAxicon.astype(N.uint16)
	
	def show(self):
		"""Shows the axicon in the associated window.
		
		This method will pass self.data to the VTK2dWindow that was
		specified in the constructor."""
		self.slmWindow.setData(self.data)
		self.slmWindow.render()

class Hologram:
	"""Hologram superclass.
	
	"""
	
	def __init__(self, size):
		"""Constructor.
		
		@param size: Size of the hologram
		@type size: 2-tuple int"""
		
		self.size = size
		self.dataArray = N.ones(size, dtype=N.uint16)

class MiSerBHologramMgr:
	"""class to use the MiSerBHologram to create Holograms and store its settings!"""	
	def __init__(self,miserbHologram):
		self.holograms 	= {}
		self.hologram	= miserbHologram
		self._countAxicon			= 0
		self._countSphericalLens	= 0
		
	def createAxiconHologram(self,gratingPeriod,gratingAngle,AxiconPeriod, lutMax,\
							name = None,
							maskType = 0, r1 = 0,r2 =384, lp = 0, waveLength = None, store = False):
		"""
		@param maskType: 	0 : circularMask
							1 : random Circular Mask 
		"""
		#create a new dictionary entry as a dictionary with
		#the settings of the hologram
		
		self.hologram.compGrating(gratingPeriod,gratingAngle)
		self.hologram.lutMax		= lutMax
		self.hologram.genAxicon(AxiconPeriod)
		
		
		if maskType == 0:
			self.hologram.compCircMask(r1,r2)
			mask =  self.hologram.mask.copy() 
			
	
		elif maskType == 1:
			self.hologram.compRndCircMask(r1,r2,lp)
			mask = self.hologram.maskRnd.copy()
		
		self.hologram.genHologramWMask(mask, self.hologram.grating)
		self.hologram.show(lutMax = self.hologram.lutMax)
		
		if store == True:		
			if name == None:
				name = "Axicon" + str(self._countAxicon) 
				self._countAxicon += 1
				
			self.holograms[name] 		= {}
			
			hEntry = self.holograms[name]
			hEntry['name'] 				= name
			hEntry['type'] 				= 'axicon'
			hEntry['lutMax']			= self.hologram.lutMax
			hEntry['Axicon Period']		= AxiconPeriod
			hEntry['grating Period'] 	= gratingPeriod
			hEntry['grating Angle'] 	= gratingAngle
			hEntry['grating'] 			= self.hologram.grating.copy()
			
			if maskType == 0:
				hEntry["mask Type"]		="Circular Mask"
				hEntry["mask r1"]		= r1
				hEntry["mask r2"]		= r2
				hEntry["mask data"]		= mask
				
		
			elif maskType == 1:
				hEntry["mask Type"]		="Random Circular Mask"
				hEntry["mask r1"]		= r1
				hEntry["mask r2"]		= r2
				hEntry["mask lp"]		= lp
				hEntry["mask data"]		= mask
				hEntry["wavelength"] 	= waveLength
			
			#self.hologram.genHologramWMask(hEntry["mask"]["data"], hEntry['grating'])
			hEntry["hologram"]			= self.hologram.hologram.copy()
	
	def createSphericalLensHologram(self,gratingPeriod,gratingAngle,\
								Phase_SphericalLens,\
							lutMax, name = None,rMax_SphericalLens = 512,\
							maskType = 0, r1 = 0,r2 =384, lp = 0, waveLength = None,store = False):
		"""
		@param maskType: 	0 : circularMask
							1 : random Circular Mask 
		"""
		#create a new dictionary entry as a dictionary with
		#the settings of the hologram
		
		self.hologram.compGrating(gratingPeriod,gratingAngle)
		self.hologram.lutMax		= lutMax
		#self.hologram.genAxicon(AxiconPeriod)
		self.hologram.genSphericalLens(Phase_SphericalLens, rMax_SphericalLens)
				
		
		if maskType == 0:
			self.hologram.compCircMask(r1,r2)
			mask =  self.hologram.mask.copy() 
			
	
		elif maskType == 1:
			self.hologram.compRndCircMask(r1,r2,lp)
			mask = self.hologram.maskRnd.copy()
		
		self.hologram.genHologramWMask(mask, self.hologram.grating)
		self.hologram.show(lutMax = self.hologram.lutMax)
		
		
		if store == True:
			if name == None:
				name = "SphericalLens" + str(self._countSphericalLens) 
				self._countSphericalLens += 1
				
			self.holograms[name] 		= {}
			
			hEntry = self.holograms[name]
			hEntry['name'] 				= name
			hEntry['type'] 				= 'Spherical Lens'
			hEntry['lutMax']			= self.hologram.lutMax
			hEntry['phase Spherical Lens']	= Phase_SphericalLens
			hEntry['rMax Spherical Lens']	= rMax_SphericalLens
			
			hEntry['grating Period'] 	= gratingPeriod
			hEntry['grating Angle'] 	= gratingAngle
			hEntry['grating'] 			= self.hologram.grating.copy()
			
			if maskType == 0:
				hEntry["mask Type"]		="Circular Mask"
				hEntry["mask r1"]		= r1
				hEntry["mask r2"]		= r2
				hEntry["mask data"]		= mask
				
		
			elif maskType == 1:
				hEntry["mask Type"]		="Random Circular Mask"
				hEntry["mask r1"]		= r1
				hEntry["mask r2"]		= r2
				hEntry["mask lp"]		= lp
				hEntry["mask data"]		= mask
			if waveLength:
				hEntry["wavelength"] 	= waveLength
			
			#self.hologram.genHologramWMask(hEntry["mask"]["data"], hEntry['grating'])
			hEntry["hologram"]			= self.hologram.hologram.copy()
			
class MiSerBHologram(Hologram):
	"""Hologram generation for use in MiSerB. """
	
	def __init__(self, slmWindow, \
					size = Settings.Devices.SLM.LCR2500.dimensions, \
					centre = (0,0)):
		"""Constructor
		
		@param size: set by default to the size of our SLM
		@param centre: centre (row/column) of the holograms on the SLM 
		positive x/y-Values shift down/rightwards"""
		
		
		Hologram.__init__(self, size)
		
		self.slmWindow = slmWindow
		self.compCartCoordSys(centre)
		self.compCircCoordSys()
		
		####2010-09-22 PhilippS
		self.CoordSys 			= {}	#coordSystem type and settings
		self.grating			= {}	#grating 
		self.mask				= {}	#masktype and settings
		self.lens				= {}	#type of hologram
		
	
	def getHoloInformation(self):
		"""returns info about the hologram as a dictionary"""
		info = {}
		for key in self.CoordSys.keys():
			info[key] = self.CoordSys[key]
			
		for key in self.grating.keys():
			info[key] = self.grating[key]
		
		for key in self.mask.keys():
			info[key] = self.mask[key]
			
		for key in self.lens.keys():
			info[key] = self.lens[key]
		
		return info
		
	def compCartCoordSys(self, centre=(0,0), angles=(0,3)):
		""" Computes a cartesian coordinate System
		 
		@param centre: Shifts the center of the axicon relative to the
		center of dimensions. row/column (y/x)
		@type center: 2-tuple 	
		@param angle: To scale the coordinate system in order to 
		compensate for illumination of the slm under the given angles 
		in degrees in the vertical and horizontal
		@type center: 2-tuple """	
		
		self.centre = centre
		self.angles = angles
		
		x, y = N.meshgrid(range(self.size[1]),	range(self.size[0]))
		
		self.cx = (self.size[1] / 2.0) - self.centre[1]
		self.cy = (self.size[0] / 2.0) - self.centre[0]
		
		self.x = (x - self.cx) * (1 + N.sin(angles[1] / 180. * N.pi))
		self.y = (y - self.cy) * (1 + N.sin(angles[0] / 180. * N.pi))
		
		self.rMaxSym = min(self.cx, self.cy, \
								self.size[1] - self.cx, \
								self.size[0] - self.cy)
		
	def compCircCoordSys(self):
		""" Computes a circular coordinate System 

		@param centre: Shifts the center of the axicon relative to the
		center of dimensions. row/column
		@type center: 2-tuple """
		
		self.r = N.sqrt(self.x**2 + self.y **2)
		self.rMax = N.min(self.size) / 2
		phi = N.arctan((self.y+0.5)/(-self.x-0.5)) \
			+ N.where(self.x>=0,N.pi,0) + N.pi/2.0
		self.phi = phi / (2.0*N.pi) * 360
	
	def compTiltCoordSys(self, angle):
		""" Computes a cartesian coordinate system titled by angle (deg)
		anti-clockwise relative to the vertical axis (row/x) 	
		 
		@param centre: Shifts the center of the axicon relative to the
		center of dimensions. row/column
		@type center: 2-tuple """
		radAng = angle / 180.0 * N.pi
		
		self.tiltX = self.x * N.cos(radAng) - self.y * N.sin(radAng)
		self.tiltY = self.x * N.sin(radAng) + self.y * N.cos(radAng)

		self.tiltAngleRad = radAng
		self.tiltAngle = angle
	
	def compGrating(self, period, angle):
		""" Creates self.grating with given period and angle 
		Uses self.x, self.y and turned by given angle
		"""
		
		radAng = (angle - 90.0) / 180.0 * N.pi
		self.grating = N.mod(self.x * N.cos(radAng) - self.y * \
			N.sin(radAng), period) / float(period) * 255.0

	def compCircMask(self, r1, r2):
		""" Generates a ring mask
		Stores it in self.mask
		The ring aperture is 1 in between r1 and r2
		"""
		circAp = N.where(self.r > r1, 1, 0) * N.where(self.r < r2, 1, 0)
		self.mask = circAp
	
	def compRectMask(self, width, height):
		""" Generates a slit mask
		Stores it in self.mask
		width give the lateral dimension (x)
		"""
		m1 = N.where(N.abs(self.tiltX) < width/2, 1, 0)
		m2 = N.where(N.abs(self.tiltY) < height/2, 1, 0)
		self.mask = m1*m2

	def compSektorMask(self, interval=22, angle=0, \
			grPeriod=4.0, grAngle=90):
		""" Generates a Sector Amplitude Mask
		Stores it in self.mask
		@param interval: interval in degrees (0 to +180)
			Examples: NA=0.5 -> a = 22 deg -> interval = 44deg
		"""
		phi=self.phi
		
		sectorAp = N.where( \
			N.abs(N.mod(phi+angle,180) - 90) < 90 - interval, 0, 1)
		
		self.mask = sectorAp

	def compRndRectMask(self, width, height, lp):
		""" Generate a random pixel distribution density rect mask
		"""
		self.compRectMask(width, height)
		self.compLPMask(self.mask, lp)
		self.compRNDMask(self.maskLP)
	
	def compRndCircMask(self, r1, r2, lp):
		""" Generate a random pixel distribution density circ mask
		"""
		self.compCircMask(r1, r2)
		self.compLPMask(self.mask, lp)
		self.compRNDMask(self.maskLP)

	def compLPMask(self, mask, w):
		""" Generate a low passed mask
		"""
		x=self.x
		y=self.y
		r=self.r
		self.compCartCoordSys((0,0),(0,0))
		self.compCircCoordSys()
		lp = N.exp(-(self.r/w)**2)
		self.x=x
		self.y=y
		self.r=r
		maskLP = N.fft.fftshift( \
			N.abs(N.fft.ifft2(N.fft.fft2(mask) * N.fft.fft2(lp))))
		self.maskLP = maskLP / maskLP.max()

	def compRNDMask(self, mask):
		""" Generate a random pixel distribution density mask
		"""
		wx = self.x.shape[0]
		wy = self.x.shape[1]
		randomArr=N.random.rand(wx, wy)
		self.maskRnd=N.where(mask > randomArr,1,0)
		
	def genAxicon(self, period):
		"""Compute the axicon pattern with the given parameters.
		
		The Axicon uses self.r as coordinate system
		
		@param period: The two-pi period of the axicon. The structure
		will have a periodicity of period. During one period the
		value will rise from zero to 255. Set period to
		max(dimensions) in order to have no modulus effect.
		@type period: Float"""
		
		#axicon = (period - N.mod(self.r, period)) / float(period) * 255.0
		axicon = N.mod(-self.r, period) / float(period) * 255.
				
		self.dataArray = axicon.astype(N.uint16)
	
	def genAxiconWithLens(self, period, phase, rMax):
		""" Generate an Axikon hologram and superposes with
	   a spherical convex lens phase
		"""
		
		axicon = N.mod(self.r, period) / float(period) * 255.0
		sphLens = phase - phase * (self.r/rMax)**2
		sphLens = N.where(sphLens>0, 1-N.mod(sphLens, 1), 0) * -255.0
		axWLens = N.mod(axicon + sphLens, 255)
		self.dataArray = axWLens.astype(N.uint16)
		
	def genAxiconBinary(self, period, invert=False, minPhase=0,):
		"""Computes a binary axicon pattern with periodicity given
		by beriod. The phase shift is 256/2=128 gray levels. The smaller
		phase shift is given by minPhase"""
		
		binAxicon = N.where( \
			N.mod(self.r, period) > period/2.0, \
			0 , 1)
		if invert:
			binAxicon *= -1
			binAxicon += 1
		
		binAxicon *= 128
		binAxicon += minPhase
		
		binAxicon[0,0] = 255
		binAxicon[1,0] = 0 # asserts correct grey-scale representation
		
		self.dataArray = binAxicon.astype(N.uint16)
	
	def genSphericalLens(self, phase, rMax):
		""" Generates a spherical lens phase pattern
		
		@param phase: Maximum phase (multiples of 2Pi) of the lens. 
		Phase difference between the border and the center of 
		the pattern
		@type phase: Float""" 
		
		
		# old approach
		#minR = self.rMax
		#s = (minR**2 - phase**2) / 2.0 / phase
		#rLens = phase + s
		#dataArray = N.sqrt(rLens**2 - self.r**2) - s
		self.rSphLens = rMax
		self.phSphLens = phase
		
		sphLens = phase - phase * (self.r / float(rMax))**2
		
		self.dataArray = N.where(sphLens>0, N.mod(sphLens, 1), 0) * 255
	
	def genCylindricalLens(self, phase, rMax):
		""" Generates a cylindrical lens phase pattern
		
		@param phase: Maximum phase (multiples of 2Pi) of the lens. 
		Phase difference between the nearest border and the center of 
		the pattern
		@type phase: Float""" 
		
		#s = (minR**2 - phase**2) / (2*phase)
		#rLens = phase + s
		#cylLens = N.sqrt(rLens**2 - self.tiltX**2) - s
		#cylLens = N.where(cylLens>0, cylLens, 0)
			
		#self.wCylLens = rMax*2
		#self.phyCylLens = phase 
		
		cylLens = phase - phase * (self.tiltX / (float(rMax)))**2
		
		self.dataArray = (1 - N.where(cylLens > 0, N.mod(cylLens, 1), \
										0)) * 255
	
	def genHologramWMask(self, mask, grating):
		""" Shows the hologram with grating and multiplied with a mask 
		"""
		
		self.hologram = mask * N.mod(self.dataArray + grating, 255.0)
				
	def applyRingApertureWGrating(self, r1, r2, period=4.0, angle=90):
		""" Applies a ring aperture and a grating to self.dataArray
		The ring aperture is 1 in between r1 and r2
		It is multiplied with the hologram's dataArray
		The inverse ring aperture is multiplied with a grating with 
		period and angle given and added to the hologram's dataArray 
		"""
		radAng = (angle - 90.0) / 180.0 * N.pi
		circAp = N.where(self.r > r1, 1, 0) * N.where(self.r < r2, 1, 0)
		grating = N.mod(self.x*N.cos(radAng)-self.y*N.sin(radAng),\
			period) / float(period) * 255.0
		newDataArray = circAp * self.dataArray + (1 - circAp) * grating
		self.dataArray = newDataArray

	def applyCircApertureWGrating(self, radius, period=4.0, angle=90):
		"""Generates a circular Aperture and overlays it with the 
		existing hologram data
		@param period: periodicity of the grating in pixels - 
		higher values increas distance of the spot from the optical axis 
		lower values increase diffraction efficiency  
		@type period: Float """
		
		radAng = (angle - 90.0) / 180.0 * N.pi
		circAp = N.where(self.r > radius, 0, 1)
		
		grating = N.mod(self.x*N.cos(radAng)-self.y*N.sin(radAng), \
							period) / float(period) * 255.0
		
		newDataArray = circAp * self.dataArray + (1 - circAp) * grating
						
		self.dataArray = newDataArray
										
	def applyRectApertureWGrating(self, (xWidth, yWidth)=(0,0), \
										grPeriod=4.0, grAngle=90):
		"""Generates a circular Aperture and overlays it with the 
		existing hologram data
		@param period: periodicity of the grating in pixels - 
		higher values increas distance of the spot from the optical axis 
		lower values increase diffraction efficiency  
		@type period: Float """
		
		if (xWidth==0):
			xWidth=self.rMaxSym * 2
			
		if (yWidth==0):
			yWidth=self.rMaxSym * 2
		
		self.yWidthRectAp = yWidth
		self.xWidthRectAp = xWidth
		
		radAng = (grAngle - 90.0) / 180.0 * N.pi
		rectAp = N.where(N.abs(self.tiltX) > xWidth / 2, 0, 1) \
							* N.where(N.abs(self.tiltY) > yWidth / 2, 0, 1) 
		
		grating = N.mod(self.x * N.cos(radAng) - self.y * \
							N.sin(radAng),	grPeriod) \
							/ float(grPeriod) * 255.0
		
		newDataArray = rectAp * self.dataArray + (1 - rectAp) * grating
						
		self.dataArray = newDataArray

	def applySectorApertureWGrating(self, interval=22, angle=0, \
			grPeriod=4.0, grAngle=90):
		"""Generates a sectorAperture
		@param interval: interval in degrees (0 to +180)
			Examples: NA=0.5 -> a = 22 deg -> interval = 44deg
		"""
		phi=self.phi
		
		self.sectorAp = N.where( \
			N.abs(N.mod(phi+angle,180) - 90) < 90 - interval, 0, 1)
			
		self.genGrating(grPeriod, grAngle)
		
		newDataArray = (1-self.sectorAp) * self.dataArray \
			+ self.sectorAp * self.grating
		
		self.dataArray = newDataArray
		
	def applyAngularPhase(self, charge):
			""" Adds phase to the hologram that depends on the
			angle. Added Phase: (0,...,charge * 2 * pi)
			"""
			holo = N.mod(self.dataArray + \
					self.phi * 255 / 360.0 * charge, 255)
			self.dataArray = holo
	
	def genGratingSuperpos(self, period=5, angle=90):
		""" mod 2pi adds a grating with given specifications """
		radAng = (angle - 90.0) / 180.0 * N.pi
		grating = N.mod(self.x * N.cos(radAng) - \
			self.y * N.sin(radAng), period) / float(period) * 255.0
		self.DataArray=N.mod(self.dataArray+grating,255)
	
	def applyNormalisation(self, lutMax):
		""" Normalises the Hologram to the maximum grey value,
		which is  given by lutMax and ideally corresponds to a
		phase shift of 2pi
		  
		"""
		
		nf = lutMax/255.0
		self.dataArray *= nf
	
	def applyBinarisation(self):
		""" Transforms the hologram into a binary form with only
		phase-shift 0 and Pi """
		
		self.dataArray=N.where(self.dataArray>128,0,128)
		
	def show(self, lutMax=255):
		"""Shows the axicon in the associated window.
		
		This method will pass self.data to the VTK2dWindow that was
		specified in the constructor."""
		
		#self.slmWindow.setData(self.hologram*lutMax/255.0)
		self.slmWindow.displayArray(self.hologram*lutMax/255.0)
	def showWGrating(self, lutMax=255., period=0, angle=90):
		""" Displays the hologram 
		Applies some changes only to the displayed image, not to
		the hologram data
		lutMax allows to specify the maximum gray value
		The hologram is superposed with a grating with given 
		period and angle e.g. to place the holograms diffraction
		image in between 0th and 1st diffraction order caused by
		the SLM's pixellation
		"""
		data=self.dataArray
		radAng = (angle - 90.0) / 180.0 * N.pi
		grating = N.mod(self.x*N.cos(radAng)-self.y*N.sin(radAng), \
			period) / float(period) * 255.0
		showData = N.mod(data+grating,255)
		self.slmWindow.setData(showData*lutMax/255.0)
		
# -*- coding:utf-8 -*-
"""
Created on Nov 18, 2010

@author: psim
"""



#***** formerly: Imaging.py *****

# This file contains Classes and Functions for Imaging, 


from MicroscopyPython import Utilities, DataStructures
from pylab import plot, figure

import os
import Image

import pylab as P



class ConfocalMiserbPP():
	"""
	PostProcessing class based on the Scripts of F.Fahrbach from the 30.09.2010
	Up to now it relies on loading the ConfocalPP script first
	"""
	def __init__(self, folder, recursive = False, DataFolder = "", filename = "", frames=[]):
		""" Constructor
		@param folder: Folder containing the data to process or the subfolders to browse for the data to process
		@type folder: string
		
		@param recursive: look for data in each subfolder of folder?
		@type recursive: boolean
		
		@param DataFolder: List of folders containing the actual data to process. Only necessary when recursive == True
		@type DataFolder: List of Strings
		
		@param filename: String the filenames in the Datafolder must begin with to be postprecessed
		@param filename: List
		
		@param frames: List of Frames that shall be evaluated
		@type frames: List of NumPy arrays
		"""
		
		self.StartFolder = folder
		
		self.recursive = recursive 
		self.DataFolder = DataFolder

		self.filename = filename
		
		self.folder = ""	#the actual folder containing the PP data
		
		if not self.recursive:
			self.folder = self.StartFolder
		
		
		self.frames = frames
		
		
		self.numPlanes = 0
		self.numPos = 0
		self.numHolos = 0
		self.numBeams = 0
		
		self.planes = []
		self.positions = []
		self.holos = []
		
		self.fileNameList = []
		self.fileIndexArr = []
		self.numFiles = 0

		
		#Parameters of Measurement
		self.imgSize=[1040,1392] # in pixel
		self.scanDir="up" # "down" - beams move from top to bottom of image or vice versa
		
		self.x0= 0 # in pixel - first guess of start position
		self.dx= 0 # in pixel - first guess of Confocal StepWidth
		
		self.confWidth = 0 # dx*1.5 # in pixel - 1/e of Gaussian mask

		self.xPosStartVals = N.array([]) # List containing an estimation of the beam positions in the first image
		
		#Memory considerations
		self.memLimit = 700	# Limit of files to be loaded simultaneously into RAM, size in MB
		self.dBeamPos = 1	# Use every dBeamPos beam out of the beamPosition array to determine the beam positions
							# Evtl. necessary in order not to break the mem limit 
				
		#Flags what to do exactly with the data
		self.LoadImgsFromHD = True
		
		self.doSaveConf = True
		self.doCalcAvgProj = True #True #False
		self.doCalcConfProj = True #False #True
		
		self.doPlots = True		
		
		self.RefineFitToBeamPos = True  #gives the user the chance to refine the fit to the beam positions
										#after the autmatic fit has been performed
		
		#How to estimate the beam positions
		self.zProjType='avg' # 'max'
		self.yProjType='max' # 'avg'
		
		#Output folders of resulting data
		self.confFolder = "conf"
		self.avgFolder="avg"
		
		#Some results...
		self.stackXPosYProjZProj = [] # List containing the lines along x for each hologram, after y and z-projection 
		self.maxPositions = [] # List containing the estimated maxPositions
		
		self.mask = []
		
		#if recursively evaluating multiple folders with the same parameters, 
		#the fit parameters for each data should be stored and somehow returned
		self.KeyList = []
		self.X0List = []
		self.DxList = []
		
		
		
		
	def init_PP(self, imgSize, numPlanes, numPos, numHolos, numBeams, scanDir, \
			xPosStartVals, x0, dx, confWidth):
		
		self.imgSize = imgSize
		
		self.numPlanes = numPlanes
		self.numPos = numPos
		self.numHolos = numHolos
		self.numBeams = numBeams
		
		self.numFiles = numPos*numHolos*numPlanes
		
		if scanDir=="up" or scanDir=="down":
			self.scanDir = scanDir
		else:
			print "Choose scanDir to be 'up' or 'down'. Abort!!"
		
		assert scanDir=="up" or scanDir=="down"
		
		self.x0 = x0
		self.dx = dx
		
		self.xPosStartVals = xPosStartVals
		assert len(self.xPosStartVals) == self.numBeams
		
		self.confWidth=confWidth
		
		self.LimitBeamPosMemory()
		
		
	def StartPP(self):
		
		self.LoadImgsFromHD = True
		
		if not self.recursive:
			# Standard evaluation of one folder
			self.folder = self.StartFolder
			
			self.CreateFileNamelist(self.folder)
			self.EstimateBeamPositionsYProj()
			
			if not self.RefineFitToBeamPos:
				self.ComputeMaskIndividually()
				self.FinishPP()
			
		else:
			"""
			Evaluate folders recursively. Start at self.StartFolder and evaluate the contents
			of the subfolders containing the name self.DataFolder
			Make sure the folders contain only Data acquired in confocal mode
			Refining the fit to the beam positions is not supported so far...
			""" 
			
			for root, dirs, files in os.walk(self.StartFolder):
				print "Search for ", self.DataFolder, " in : ", root
				
				if self.DataFolder in dirs:
					print "  ", self.DataFolder, " found. Process..."
					
					self.KeyList.append( os.path.basename(root) )
					
					self.folder = os.path.join(root, self.DataFolder)
					
					self.CreateFileNamelist(self.folder)
					self.EstimateBeamPositionsYProj()
					self.ComputeMaskIndividually()
					self.FinishPP()
					
					
					
	def StartPPFrames(self):
		"""
			Start the PostProcessing in case we don't have to read in our confocal images
			Take them out of the list self.frames
			
			So far we don't go all the way to save the the confocal images to HD
			Only used to evaluate the data from the calibration of the postprocessing data 
			
			Adapt FinishPP in order to go all the way to the end
			(eliminate the loadImagesToArray - command there...)
		""" 
		
		self.LoadImgsFromHD = False
		
		self.CreateFileIndexArray()
		self.EstimateBeamPositionsYProj()
		
					
		
	def ResumePP(self):
		"""
		Resume Measurement after manually refining the fit parameters to the beam position
		"""
		self.ComputeMaskIndividually()
		self.FinishPP()


	def LimitBeamPosMemory(self, memLimit=0):
						
		if memLimit:
			self.memLimit = memLimit
			print "memLimit set to " + str(memLimit)
						
		#Limit evaluated beam positions to a number that can fit into the memory
		ImgSizeMB = (self.imgSize[0]*self.imgSize[1]*2) / 1024.0**2
		#Estimated out of the maximal memory consumption of self.imgsYProj()
		maxNumBeamPos = (self.memLimit - self.numPlanes*ImgSizeMB) / (self.numHolos*ImgSizeMB)
		
		self.dBeamPos = int(N.ceil(self.numPos / maxNumBeamPos))
		
		if self.dBeamPos <= 1:
			self.dBeamPos = 1
		else: 
			print"ImageStack too big (MemLimit: " + str(self.memLimit) +  "MB)!"
			print "  Estimate beam position out of every " + str(self.dBeamPos) + " beams."
	

	def CreateFileNamelist(self, streamFolder):
		""" Step 2 in Flo's Scripts
		"""
	
	
		print "Holos: ", self.numHolos, " Planes:", self.numPlanes, " Positions:", self.numPos
		print "numFiles:", self.numFiles
	
		self.planes=N.arange(self.numPlanes)
		self.positions=N.arange(self.numPos)
		self.holos=N.arange(self.numHolos)
		
		os.chdir(streamFolder)
		self.fileNameList = Utilities.getAllFileNames('.tif')
		
		#fileNameListI = os.listdir(streamFolder)
		#fileNameList=checkFileNameDir(filename,fileNameListI)
		
		if self.scanDir=="up":
			self.fileNameList.reverse()
		
		
		self.CreateFileIndexArray()
					
		if not os.path.isdir(os.path.join(streamFolder, self.confFolder)):
			os.mkdir(os.path.join(streamFolder, self.confFolder))
			
		os.chdir(os.path.join(streamFolder, self.confFolder))
		
		
	def CreateFileIndexArray(self):
		"""
		Create the FileIndexArray which can be used for reading in the files in case we have to load the
		images from hard disk, but which can also be used to adress the images in the self.frames
		(for on-the-fly calibration of PostProcessing Data )		
		"""
		
		# Array: (holo, plane, pos)
		self.fileIndexArr=N.zeros((self.numHolos,self.numPlanes,self.numPos),dtype=N.uint16)
	
		for h in self.holos:
			for y in self.planes:
				for x in self.positions:
					self.fileIndexArr[h,y,x] = round(y*self.numHolos*self.numPos+h*self.numPos+x)
					
					

	def EstimateBeamPositionsYProj(self):
		""" Step 3 (whaToDo = step3yProj) in Flo's scripts
			Estimate beam positions by doing first a y-projection, followed by a z-projection
			for each hologram used
		"""
		
		#compute y-Projection of the image Stack for each beam Position
		stackXPosYProj = self.imgsYProj(self.holos, self.positions[::self.dBeamPos])
		print "stackXPosYProj.shape = " + str(stackXPosYProj.shape)
		
		#compute z-Projection of the y-Projection for each beam Position
		if self.zProjType=='max':
			self.stackXPosYProjZProj=stackXPosYProj.max(3)
		elif self.zProjType=='avg':
			self.stackXPosYProjZProj=stackXPosYProj.mean(3)
		del stackXPosYProj
		
		if self.doPlots:
			for h in self.holos:
				P.figure(33+h)
				P.clf()
				P.imshow(self.stackXPosYProjZProj[h])
		
		
		dx = self.dx
		
		self.findMaxPositions(dx)
		
			
	def EstimateBeamPositionsYProjLarge(self):
		""" Step 3 (whaToDo = step3yProjLarge) in Flo's scripts
			Same as EstimateBeamPositionsYProj only with some more saving and output...
			
			Estimate beam positions by doing first a y-projection, followed by a z-projection
			for each hologram individually
		"""
			
		#compute y-Projection of the image Stack for each beam Position
		self.stackXPosYProjZProj = N.zeros([self.numHolos, len(self.positions[::self.dBeamPos]), self.imgSize[0]],dtype=N.float32)
		print "stackXPosYProjZProj: size = 4Byte x ", self.numHolos, " x ", self.numPos, " x ", \
			self.imgSize[0], " = ", self.stackXPosYProjZProj.size * 4.0 / 1024.0 / 1024.0, "MByte"
		
		for h in self.holos:
			
			print "Holo:", h
			fName=self.filename+"-h"+str(h)+"-yProj_"+self.yProjType
			print fName
			
			stackXPosYProj = self.imgsYProj(N.array([h]), self.positions[::self.dBeamPos])
			print "stackXPosYProj: size = ", stackXPosYProj.size * 4 / 1024**2, "MByte"
			
			Utilities.store(stackXPosYProj[0], fName, "TIFFStack")
			
			#compute z-Projection of the y-Projection for each beam Position
			stackXPosYProjZProjMax = stackXPosYProj.max(3)
			#stackXPosYProjZProjMean = stackXPosYProj.astype(N.float32).mean(3)
			stackXPosYProjZProjMean = stackXPosYProj.mean(3)
			
			Utilities.store(stackXPosYProjZProjMax[0], fName+"-zProj_max", "TIFF")
			Utilities.store(stackXPosYProjZProjMean[0], fName+"-zProj_avg", "TIFF")
			
			if self.zProjType=='max':
				self.stackXPosYProjZProj[h] = stackXPosYProjZProjMax
			elif self.zProjType=='avg':
				self.stackXPosYProjZProj[h]= stackXPosYProjZProjMean 
				
			del stackXPosYProjZProjMax
			del stackXPosYProjZProjMean
			
			if self.doPlots:
				P.figure(33+h)
				P.clf()
				P.imshow(self.stackXPosYProjZProj[h])
			
			
		del stackXPosYProj
			
		self.findMaxPositions(self.dx)
	
	
	def ComputeMaskSingle(self):
		""" Step 4 in Flo's Scripts		
		"""
		
		self.maxPositions *= 0.0
	
		for h in range(self.numHolos):
			for b in range(self.numBeams):
				self.maxPositions[h,:,b] = N.arange(self.numPos) * self.dx + self.x0 + self.numPos * self.dx * b
		
		xMin = max(self.maxPositions[0,0, 0],0)
		xMax = min(self.maxPositions[0,-1, -1], self.imgSize[0])
		print "x-Positions:", xMin, " - ", xMax
		
		self.compMaskStack(self.confWidth)
	
	
	def ComputeMaskIndividually(self):
		""" Step 4 in Flo's Scripts - with some adapations!
			Difference to Flo's script: Re-evaluation for every hologram and every beam position individually!!
		"""

		#In case we didn't provide the fit parameters for every hologram and beam position individually
		#use a single mask for every beam
		if self.x0.ndim == 1 or self.dx.ndim == 1:
			self.ComputeMaskSingle()
			return

		#fuer 2 strahlen
	#	xMid=304
	#	dx=3.03
		#maxPositions = N.array([N.arange(numPos)*dx+xMid-dx*numPos, N.arange(numPos)*dx+xMid]).transpose()
		
		#re-evaluate beam positions, just in case we had to adapt them manually!! 
		self.maxPositions *= 0.0
	
		for h in range(self.numHolos):
			for b in range(self.numBeams):
				self.maxPositions[h,:,b] = N.arange(self.numPos) * self.dx[h,b] + self.x0[h,b] + self.numPos * self.dx[h,b] * b
		
			xMin = max(self.maxPositions[0, 0],0)
			xMax = min(self.maxPositions[-1, -1], self.imgSize[0])
			print "x-Positions for Hologram ",h, ": ", xMin, " - ", xMax
		
		#Compute mask
		self.compMaskStack(self.confWidth)
	
	
	def FinishPP(self):
		#outFolder = self.folder + self.confFolder + "/w" + str(round(self.confWidth,2)) + "-x0" + str(self.x0.round(2)) + "dx" + str(self.dx.round(2)) + "/"
		outFolder = os.path.join(self.folder, self.confFolder, "w" + str(round(self.confWidth,3)) + "-x0" + str(self.x0.round(3)) + "dx" + str(self.dx.round(3))) 
		outAvgFolder = os.path.join(self.folder, self.avgFolder)
		
		if not os.path.isdir(outFolder):
			os.makedirs(outFolder)
		
		if not os.path.isdir(outAvgFolder):
			os.makedirs(outAvgFolder)
	
		#!!!!!! 
		
		
		
		if self.doCalcConfProj:
			
			corrFact = self.CompensateGaussMaskSummation()
			
			confImage = N.zeros([self.imgSize[0], self.imgSize[1]])
			stackImgConf = N.zeros((self.numPlanes, self.imgSize[0], self.imgSize[1]), dtype=N.float32)
			print "create StackImgConf - shape:", stackImgConf.shape, " - size:", 4*stackImgConf.size/1024**2,"MB"
		if self.doCalcAvgProj:
			stackImgAvg = N.zeros((self.numPlanes, self.imgSize[0], self.imgSize[1]), dtype=N.float32)
			print "create StackImgAvg - shape:" , stackImgAvg.shape, " - size:", 4*stackImgAvg.size/1024**2,"MB"
			imgAvg = N.zeros((self.imgSize[0], self.imgSize[1]), dtype=N.uint32)
		
		for h in self.holos:
			print "Holo:", h
			
			xMin = max(self.maxPositions[h,0, 0],0)
			xMax = min(self.maxPositions[h,-1, -1], self.imgSize[0])
		
			bFolder = os.path.join(outFolder, "h" + str(h))
			bFName = self.filename + "-h"+str(h)+"-conf_x0"+str(self.x0.round(2))+"_dx"+str(self.dx.round(2))+"_w"+str(round(self.confWidth))
			avgFolder = os.path.join(outAvgFolder, "h" + str(h))
			avgFName = self.filename + "-h"+str(h)+"-avg"
			
			if self.doCalcConfProj:
				if not os.path.isdir(bFolder):
					os.mkdir(bFolder)
				if not os.path.isdir(os.path.join(bFolder,"full")):
					os.mkdir(os.path.join(bFolder,"full"))
				stackImgConf *= 0.0
			
			if self.doCalcAvgProj:
				if not os.path.isdir(avgFolder):
					os.mkdir(avgFolder)
				if not os.path.isdir(os.path.join(avgFolder,"full")):
					os.mkdir(os.path.join(avgFolder,"full"))
				stackImgAvg *= 0.0
				
			for y in self.planes:
				print "Plane: ", y
				fNameList = self.createSubFileNameList(self.fileIndexArr[h,y])
				
				if self.doCalcConfProj:
					confImage *= 0.0
				
				if self.doCalcAvgProj:
					imgAvg *= 0.0
				
				for x in self.positions:
					rawImg = self.loadImagesToArray([fNameList[x]], self.folder) 
					
					#print "Load next " + str(len(rawImg)) + " images" 
					
					if self.doCalcAvgProj:
						imgAvg += rawImg[0] / self.numPos # like that we don't have to create float64 arrays for saving our images
					if self.doCalcConfProj:
						confSlice = rawImg[0] * N.array([self.mask[h,x]]).transpose()
						confImage += confSlice
			
				if self.doCalcAvgProj:
					avgFullSliceName = os.path.join(avgFolder, "full", bFName)
					stackImgAvg[y] = imgAvg
					avgSliceFName = os.path.join(avgFolder, avgFName + "-y" + str(y))
					Utilities.store(stackImgAvg[y], avgSliceFName, "TIFF")
					Utilities.store(stackImgAvg[y,xMin:xMax], avgSliceFName+"-crop", "TIFF")
				if self.doCalcConfProj:
					#imgConf = rawImgsConf.sum(0)
					confImage /= corrFact #Correct for summation over multiple neighbouring Gauss peaks
					stackImgConf[y] = confImage
					confSliceFName = os.path.join(bFolder, bFName + "-y" + str(y))
					confFullSliceFName = os.path.join(bFolder, "full", bFName + "-y" + str(y))
					Utilities.store(confImage, confFullSliceFName, "TIFF")
					Utilities.store(confImage[xMin:xMax], confSliceFName+"-crop", "TIFF")
				
			if self.doCalcConfProj:
				fNameConfStack = os.path.join(outFolder, bFName + "-stack-crop")
				Utilities.store(stackImgConf[:,xMin:xMax], fNameConfStack, "TIFFStack")
			if self.doCalcAvgProj:
				fNameAvgStack = os.path.join(outAvgFolder, avgFName + "-stack-crop")
				Utilities.store(stackImgAvg[:,xMin:xMax], fNameAvgStack, "TIFFStack")
		
		
	def EvalRecursive(self):
		"""
			Plots the slope and offset of the BeamPositions acquired by fitLinXPos
			during recursive evaluation of self.StartFolder
			
			Also converts the corresponding datasets to a wave and pickles it to disk 
		"""
		
		os.chdir(self.StartFolder)

		if self.recursive:
		
			for i in range(self.numHolos): 
			
				if self.doPlots:
					P.figure(100+10*i + 1)
					P.plot(N.array(self.DxList)[:,i,:])
					P.xticks(range(len(self.DxList)), self.KeyList, rotation='vertical')
					P.grid()
					P.ylabel('Slope dx [px] for each beam')
					
					
					P.figure(100+10*i + 2)
					P.plot(N.array(self.X0List)[:,i,:])
					P.xticks(range(len(self.DxList)), self.KeyList, rotation='vertical')
					P.grid()
					P.ylabel('Offset X0 [px] for each beam')
				
				saveme = N.asarray(self.KeyList).reshape(1,-1)
				saveme = N.append(saveme, N.asarray(self.DxList).reshape(1,-1), axis = 0)
				saveme = N.append(saveme, N.asarray(self.X0List).reshape(1,-1), axis = 0)
				SaveMeWave = DataStructures.Wave(saveme, ['Keys', 'dX', 'X0'], \
					[0], [1], ['TimeLine'])
					
				Utilities.store(SaveMeWave, self.filename + 'TimeLine_BeamPositions_Holo' + str(i))
				
			else:
				print "Recursive Evaluation off. Nothing to evaluate..."
	
	
	def AutoRefineFit(self):
	
		tol = 2 #tolerance of found max position for deviations from fitted beam position
	
		for i in range(self.numHolos):
			for j in range(self.numBeams):
				xCo = N.arange(len(self.stackXPosYProjZProjMax[i,:,j])) # x-Coordinaten fuer Fit
				
				xList = []
				maxList = []
				
				self.maxPositions[i,:,j] #Fitted max Positions
				self.stackXPosYProjZProjMax[i,:,j] #computed max positions
				
				for k in range(len(xCo)):
					if N.abs(self.maxPositions[i,k*self.dBeamPos,j] - self.stackXPosYProjZProjMax[i,k,j]) < tol*self.dx[i,j]:
						xList.append(k)
						maxList.append(self.stackXPosYProjZProjMax[i,k,j])
						
				
				m, x0 = N.polyfit(N.asarray(xList),N.asarray(maxList),1)
				m = m / float(self.dBeamPos)
				print "Autorefine for Holo " + str(i) + " Beam " + str(j) +": x="+str(round(x0,2))+"+"+str(round(m,2))+"*i"
				self.maxPositions[i,:,j] = N.polyval([m, x0],self.positions)
				
				self.dx[i,j] = m
				self.x0[i,j] = x0
				
		
		self.PlotNewFit()
				
		"""
		#From fitlinxpos
		xDim = xPosArr.shape[0]
		bNum = xPosArr.shape[1]
		
		xCo = N.arange(xDim) # fuer Fit
		
		linFitXPosArr=N.zeros([self.numPos, self.numBeams])
		m = N.zeros([self.numBeams])
		x0 = N.zeros([self.numBeams])
		
		#Mache Fit noch mit reduzierter Strahl-Anzahl
		#Gebe aber die Auswertung der gefitteten Geraden an allen Strahlpositionen zurueck!!
		for b in range(bNum):
			(m[b], x0[b]) = N.polyfit(xCo,xPosArr[:,b],1)
			m[b] = m[b]/float(self.dBeamPos)	#take into account that we evaluated only every dBeamPos BeamPosition
			#print "x="+str(round(x0))+"+"+str(round(m*100.)/100.)+"*i"
			print "x="+str(round(x0[b],2))+"+"+str(round(m[b],2))+"*i"
			linFitXPosArr[:,b] = N.polyval([m[b], x0[b]],self.positions)
			
		return linFitXPosArr, x0, m
		"""
	
	def CompOffsetFromSlope(self,dx):
		"""
			 @param dx: Slope for which offset should be computed 
		"""
		
		"""
			 @param dx: Slope for which offset should be computed 
		"""
		
		tol = 2
				
		for i in range(self.numHolos):
			for j in range(self.numBeams):
				xCo = N.arange(len(self.stackXPosYProjZProjMax[i,:,j])) # x-Coordinaten fuer Fit
				
				self.stackXPosYProjZProjMax[i,:,j] #computed max positions
				
				Offset = self.stackXPosYProjZProjMax[i,:,j] - dx*self.dBeamPos * xCo
				
				meanOffset = N.mean(Offset) 
				
				if self.doPlots:
					P.figure(150+10*i+1*j)
					P.plot(Offset)
					P.grid()
				
				print "Offset with slope " + str(dx) + ": " + str(meanOffset)
				
				
				
				xList = []
				maxList = []
				counter = 0
				#eilimanate Ausreisser 
				for k in range(len(xCo)):
					if N.abs( meanOffset+dx*self.dBeamPos * k - self.stackXPosYProjZProjMax[i,k,j]) < tol*self.dx[i,j]:
						xList.append(k)
						maxList.append(self.stackXPosYProjZProjMax[i,k,j])
					else:
						counter += 1
				
				
				Offset = N.asarray(maxList) - dx*self.dBeamPos * N.asarray(xList)
				
				meanOffset = N.mean(Offset) 
				
				
				
				"""
				OffsetList = []
				for k in range(len(Offset)):
				    if abs(Offset[k] - meanOffset) < 0.1*meanOffset:
					OffsetList.append(Offset[k])
				    else:
					counter += 1
				"""


				print "Disregard " + str(counter) + " offsets out of " + str(len(Offset))
				
				self.x0[i,j] = meanOffset
				self.dx[i,j] = dx
				
				if self.doPlots:
					P.figure(170+10*i+1*j)
					P.plot(Offset)
					P.grid()
				
				print "Offset with slope " + str(dx) + " after refinement: " + str(self.x0[i,j])
		
		"""
		for i in range(self.numHolos):
			for j in range(self.numBeams):
				xCo = N.arange(len(self.stackXPosYProjZProjMax[i,:,j])) # x-Coordinaten fuer Fit
				
				self.stackXPosYProjZProjMax[i,:,j] #computed max positions
				
				Offset = self.stackXPosYProjZProjMax[i,:,j] - dx*self.dBeamPos *xCo
				
				self.x0[i][j] = N.mean(Offset) 
				
				print "Offset with slope " + str(dx) + ": " + str(self.x0[i][j])
		"""
		
	
	def compMaskStack(self, mW=0):
		"""
		Adapted for Compatibility with Flo's and Cris ComputeMask - Function
		"""
		
		xCoord=N.arange(self.imgSize[0])
		print "XCoord:", xCoord.shape	
		
		self.mask = N.zeros((self.numHolos, self.numPos, self.imgSize[0]), dtype=N.float)
		print "MaskStack:", self.mask.shape
		
		
		if mW==0:
			mW=N.abs(self.maxPositions[0,self.numPos-1,0]-self.maxPositions[0,0,0])/float(self.numPos)
		
		print "1/e-Width", mW
		
		for h in range(self.numHolos):
			for x in range(self.numPos):
				for b in range(self.numBeams):
					self.mask[h,x] += N.exp(-((xCoord-self.maxPositions[h,x,b])/mW)**2)
				
	
	
	def findMaxPositions(self, dx = 0):
		
		#find maximum in the z-Projection
		self.stackXPosYProjZProjMax = self.findMaxStackProj(self.stackXPosYProjZProj, dx)
	
		#fit a line to the maximum Positions stackXPosYProjZProj
		self.maxPositions=N.zeros([self.numHolos, self.numPos, self.numBeams])
		self.x0 = N.zeros([self.numHolos, self.numBeams])
		self.dx = N.zeros([self.numHolos, self.numBeams])
		
		for i in range(self.numHolos):
			self.maxPositions[i], self.x0[i], self.dx[i] =self.fitLinXPos(self.stackXPosYProjZProjMax[i])
			
		if self.recursive:
			self.DxList.append(self.dx)
			self.X0List.append(self.x0)
	
	
		if self.doPlots:
			#if self.RefineFitToBeamPos:
			for i in range(self.numHolos):
				"""
				P.figure(55)
				P.plot(self.stackXPosYProjZProjMax[i], label = "Beam Positions")
				P.xlabel("Beam No.")
				P.ylabel("Beam Positions [px]")
				P.legend()
				P.grid()
				if self.recursive:
					P.savefig(self.filename + "_Meas_BP.png", format="png")
				"""
				
				P.figure(56+i)
				P.clf()
				P.plot(self.stackXPosYProjZProjMax[i], label = "Beam Positions")
				P.plot(self.maxPositions[i,::self.dBeamPos], label = "Fit to Beam Positions")
				P.xlabel("Beam No.")
				P.ylabel("Beam Positions [px]")
				P.legend()
				P.grid()
				if self.recursive:
					P.savefig(self.filename + "_Fit_and_Meas_BP.png", format="png")
				
				P.figure(77+i)
				P.clf()
				P.plot(self.maxPositions[i,::self.dBeamPos]-self.stackXPosYProjZProjMax[i], label="Fit to Beam Pos. - Measured Beam Pos.")
				P.xlabel("Beam No.")
				P.ylabel("Fit - Measured Beam Positions [px]")
				P.legend()
				P.grid()
				if self.recursive:
					P.savefig(self.filename + "_Diff_Fit-Meas_BP.png", format="png")
					
			
			
				
	
	def PlotNewFit(self):
		for i in range(self.numHolos):
			x = N.arange(self.numPos)
			NewMax = N.polyval([self.dx[i][0], self.x0[i][0]], x)
			
			P.figure(56+i)
			P.plot(NewMax[::self.dBeamPos])
			
			P.figure(77+i)
			P.plot(NewMax[::self.dBeamPos]-self.stackXPosYProjZProjMax[i,:,0])
	
	
	def PlotMaxPosInProj(self):
		stackXPosYProjZProjMaxPos = self.stackXPosYProjZProj.copy()
		for hInd in range(self.numHolos):
			maxVal=stackXPosYProjZProjMaxPos[hInd].max()
			for pInd in range(self.numPos):
				for bInd in range(self.numBeams):
					if self.maxPositions[hInd,pInd,bInd]<stackXPosYProjZProjMaxPos.shape[2]  and self.maxPositions[hInd,pInd,bInd]>0:
						stackXPosYProjZProjMaxPos[hInd,pInd,self.maxPositions[hInd,pInd,bInd]] = maxVal*1.1
						
			P.figure(90+hInd)
			P.imshow(stackXPosYProjZProjMaxPos[hInd])
			P.xlabel("x [px]")
			P.ylabel("Beam No.")
			
			fName=self.filename+"-h"+str(hInd)+"-yProj_"+self.yProjType+"-zProj_"+self.zProjType+"-x0"+str(self.x0)+"dx"+str(self.dx)
			Utilities.store(stackXPosYProjZProjMaxPos[hInd], fName+"-maxPos", "TIFF")
	
	def CompensateGaussMaskSummation(self):
		a = 0
		
		for i in range(11):		
			a += N.exp( - ( ((i-5)*self.dx ) / self.confWidth)**2 )
		
		return a
		
		
	def imgsYProj(self, holoList, xPosList):
		# loads image-yStacks for each beamPosition
		# and projects them along the y-axis according to projType given
		# returns the projections in an array [holo, xPos, imgXDim, imgZDim]
		
		"""Memory Intensive!! Limit evaluated beam positions in order to decrease memory load
			e.g. with 1 holo & 100 y-planes: 133 beamPos (1 BeamPerImage), fullframe is ok 
				-> sizeof(stackXPosProj): 133*2.8MB =  370MB)
			 	-> max. Memory Consumption in this func: 100*2.8 + 133*2.8 = 652MB
			 	-> ok"""
		stackXPosProj=N.zeros((len(holoList), len(xPosList), self.imgSize[0], self.imgSize[1]), dtype=N.uint16)
		print "StackXPosProj:", stackXPosProj.shape
		
		
		hIndex=-1
		for h in holoList:
			hIndex += 1
			xIndex=-1
			for x in xPosList:
				xIndex += 1
				stackXPos = self.loadStackXPos(h,x)
				if self.yProjType=='max':
					xPosYProj = stackXPos.max(0)
				elif self.yProjType=='avg':
					xPosYProj = stackXPos.astype(N.float32).mean(0)
				elif self.yProjType=='sum':
					xPosYProj = stackXPos.astype(N.float32).sum(0)
				#print stackXPos.shape, ":", xPosYProj.shape
				stackXPosProj[hIndex,xIndex] = xPosYProj
		return stackXPosProj
	
	
	def findMaxStackProj(self, lineScanArray, dxBeam=0):
		# somehow estimating starting values for beamPositions would be helpful
		# finds the beam positions when given an 
		# Array (holos, xPositions, x-dimension)
		# beamXPos (xPos1, xPos2, ...) approx x-Position of the beams in the first image
		
		holoNum=lineScanArray.shape[0]
		xPosNum=lineScanArray.shape[1]
		
		beamPosNum=len(self.xPosStartVals)
		if self.xPosStartVals.shape[0]>1:
			print str(self.xPosStartVals.shape[0]) + "beam positions"
			d = self.xPosStartVals[1]-self.xPosStartVals[0] # lateral beam distance estimate
			if dxBeam==0:
				dxBeam = d * self.dBeamPos / float(xPosNum)	#estimate confocal step width
		else:
			print "one beam position"
			d=lineScanArray.shape[2]/2
			if dxBeam==0:
				dxBeam = lineScanArray.shape[2] * self.dBeamPos / float(xPosNum)	#estimate confocal step width
		
		print holoNum, "holos,", xPosNum, "beam positions and", beamPosNum, "beams per image"
		
		holos = range(holoNum)
		xPos = range(xPosNum)
		
		imgStackXPos = N.zeros((holoNum, xPosNum, beamPosNum),dtype=N.float)
		print "ImgStackXPos - shape:", imgStackXPos.shape
		for hInd in holos:
			for xInd in xPos:
				lineScan = N.array(lineScanArray[hInd,xInd].copy())
				print "LineScanShape:", lineScan.shape
				print "Holo", hInd, " xPos", xInd
				imgStackXPos[hInd, xInd] = self.findMaxLine(lineScan, N.array(self.xPosStartVals) + dxBeam * xInd * self.dBeamPos, d)
		
		imgStackXPos.tofile( os.path.join(self.folder,"beamPosMaxProjArr_"+str(imgStackXPos.dtype)+".bin") )
		
		print "Shape:", imgStackXPos.shape
		
		return imgStackXPos
	
	def findMaxLine(self, lS, beamXPos, d=0):
		# finds maxima in a 1D-profile
		# beamXPos is a list containing the approximate positions of the maxima
		# searches in a range of 1/4 of the distance of the given maxima positions
		beamPosNum = len(beamXPos) # number of beams in image
		bPos = N.zeros(beamPosNum) # array for beam positions
		
		if d==0:
			if beamXPos.shape[0]>1:
				d = beamXPos[1]-beamXPos[0] # lateral beam distance estimate
			else:
				print "only one beam position and no width of area to look for maximum given"
				return
		
		for i in range(beamPosNum):
			sPos = max(beamXPos[i]-d/4, 0)
			ePos = min(beamXPos[i]+d/4, len(lS))
			lineScanExt = lS[sPos:ePos]
			bPos[i] = sPos+N.argmax(lineScanExt)
			print "Max in range:", sPos, "-", ePos, "located @ x=", bPos[i]
		return bPos
	
	def fitLinXPos(self, xPosArr):	
		xDim = xPosArr.shape[0]
		bNum = xPosArr.shape[1]
		
		xCo = N.arange(xDim) # fuer Fit
		
		linFitXPosArr=N.zeros([self.numPos, self.numBeams])
		m = N.zeros([self.numBeams])
		x0 = N.zeros([self.numBeams])
		
		#Mache Fit noch mit reduzierter Strahl-Anzahl
		#Gebe aber die Auswertung der gefitteten Geraden an allen Strahlpositionen zurueck!!
		for b in range(bNum):
			(m[b], x0[b]) = N.polyfit(xCo,xPosArr[:,b],1)
			m[b] = m[b]/float(self.dBeamPos)	#take into account that we evaluated only every dBeamPos BeamPosition
			#print "x="+str(round(x0))+"+"+str(round(m*100.)/100.)+"*i"
			print "x="+str(round(x0[b],2))+"+"+str(round(m[b],2))+"*i"
			linFitXPosArr[:,b] = N.polyval([m[b], x0[b]],self.positions)
			
		return linFitXPosArr, x0, m
	
	
	def loadStackXPos(self, holo, xPos):
		if self.LoadImgsFromHD:
			sFNList=self.createSubFileNameList(self.fileIndexArr[holo,:,xPos])
			return self.loadImagesToArray(sFNList, self.folder)
		else:
			imgs=N.zeros((len(self.fileIndexArr[holo,:,xPos]),self.imgSize[0],self.imgSize[1]),dtype=N.uint16)
			i = 0
			for n in self.fileIndexArr[holo,:,xPos]:
				imgs[i] = self.frames[n].copy() # Attention: potential memory blower!!!
				i += 1
			return imgs
			
	
	def createSubFileNameList(self, fileNumList):
		# The function creates a list of filenames from the filelist
		# using the 1D-List of indices given
		subFileNameList=list()
		for n in fileNumList:
			subFileNameList.append(self.fileNameList[n])
		return subFileNameList

	def loadImagesToArray(self, fNList, folder):
		imgs=N.zeros((len(fNList),self.imgSize[0],self.imgSize[1]),dtype=N.uint16)
		i=0
		for fN in fNList:
			#imgs[i] = loadTiff(folder+fN, imgSize)
			imgs[i] = Utilities.load(os.path.join(folder, fN), "TIFF")
			i+=1
		return imgs

	def loadTiff(self, filename, size):
		"""
		Load tiffs out of a filenamelist where the files end with the extension '.tif'
		Kept for compatibility with Flo's scripts
		"""
		#print filename
		return Utilities.load(filename[:-4], "TIFF")









class ConfocalPPClass():
	def __init__(self,PPD = 0,avg = True,cWidth = 1,numMax=1, numImgPlane=1,\
		deltaBeam=100, numHolos = 1, numZPlanes = 1, tiffStack = False,\
		plot = False,picPer = 1):
		"""
			@type PPD: PostProcessData
			@param avg: save also a AVG-Projection
			@param cWidth: controls the width of of the mask (the aperture)
			@param numMax: number of beams in one picture!
			@param numImgPlane: Number of Images in one Plane
			@param deltaBeam: distance between the Beams in Pixel
			@type deltaBeam: Pixel
			@param numHolos: number of Holograms
			@param numZPlanes: number of PiezoPositions
			@param tiffStack: if True, the rawImages are sorted and stored by
				type of Hologram and stored in stacks    
			@param picPer: take every picPer picture for calculation...
		"""
		
		self._memType = ""        

		self._PPD = PPD
		self._avg = avg
		self._cWidth = cWidth
		self._numMax = numMax
		self._numImgPlane = numImgPlane
		self._numHolos = numHolos
		self._numZPlanes = numZPlanes
		self._tiffStack = tiffStack
		self._plot = plot
		self._picPer = picPer        
		self._deltaBeam = deltaBeam

		
		
	def setNewPostProcessData(self, PPD):
		self.PPD = PPD
	
	def konfkPostProcess(self, plane = [0], holoIndx = [0],outFolder = ""):
		if outFolder == "":
			outFolder = self._PPD._folder 
		planeNum = N.array(plane).shape[0]
		holoNum = N.array(holoIndx).shape[0]
		#beamPositions: [plane,holo,pos,strahl]
		self.beamPositions = N.zeros((planeNum,holoNum,self._numImgPlane,\
			self._numHolos))
		print "beampositions.shape", self.beamPositions.shape
		
		"""start post-processing for each plane and each hologram.
			It is fierst triedto load the data as a numpy-array, if this doesn't
			work it is tried to load it as a list."""
		p=-1
		for pl in plane:
			p+=1
			q=-1
			for hI in holoIndx:
				q+=1
				bufferfirstImgNr = (hI + self._numHolos*pl)*self._numImgPlane
				_picRange = range(bufferfirstImgNr,bufferfirstImgNr +\
					self._numImgPlane) 
				"""get the position and the value of the maximas in the planes
				"""
				try:
					data = self._PPD.getTiffsAs3dNumpy(picRange = _picRange)
					self._memType = "3dNumpy"
				except:
					data = self._PPD.getTiffsAs2dNumpyInList(picRange = _picRange)
					self._memType = "List"
				
				"""calculate with a fitted polynom an array with the 
					beam-positions of each image in the data-stack
				 """
				if self._memType == "3dNumpy":
					imgStackProjMaxPos, imgStackProjMax =\
						self._get3dTiffImgStackMaxAndPos(data,self._numMax,\
						self._numImgPlane,self._deltaBeam)
			
				if self._memType == "List":
					imgStackProjMaxPos, imgStackProjMax =\
						self._get2dTiffImgListMaxAndPos(data,self._numMax,\
						self._numImgPlane,self._deltaBeam)
						
				"""calculate with a fitted polynom an array with the 
					beam-positions of each image in the data-stack
				"""	
				PosPolyArr = self._getPosPolyArrFromMaxArr(self._getMaxArr(\
					imgStackProjMax,imgStackProjMaxPos,self._numMax),\
					Plot=self._plot)
				
				# save Positions of the beams: [plane,holo,pos,strahl]
				self.PosPolyArr=PosPolyArr #FF 13.09.2010
				self.beamPositions[p,q]=PosPolyArr
				
				#new Picture with same size as raw-data-picture
				imgStackBeamOnlyProj=N.zeros(data[0].shape) 
				
				imgStackProj=N.zeros(data[0].shape,N.int32)
				
				mask = N.zeros((self._numImgPlane,data[0].shape[0]),N.float96)
				maskNorm = N.zeros(data[0].shape[0],N.float96)

				#####################anderen Namen Waehlen!!!###############
				#nameAttach = "_Holo" + str(hI) + "_ZPlane" + str(pl)
				nameAttach = ""
				
				for i in range(0,self._numImgPlane, self._picPer):
					x = 0
					for j in range(self._numMax-1):
						xmax = (PosPolyArr[i,j+1] +  PosPolyArr[i,j])*0.5
						while (x < xmax):
							mask[i,x] = N.exp(-((x-PosPolyArr[i,j])/\
								self._cWidth)**2)
							x+=1
					while (x < data[0].shape[0]):
						mask[i,x] = N.exp(-((x-PosPolyArr[i,self._numMax-1])/\
								self._cWidth)**2)
						x+=1
					maskNorm += mask[i]
				
				for i in range(self._numImgPlane):
					imgStackBeamOnlyProj += data[i]*mask[i].reshape(\
						(data[0].shape[0],1))
					imgStackProj += data[i]
				
				#imgStackBeamOnlyProj /= maskNorm.reshape((data[0].shape[0],1))
				for ix in range(imgStackBeamOnlyProj.shape[0]):
					if maskNorm[ix] != 0:
						imgStackBeamOnlyProj[ix] /= maskNorm[ix]
					else:
						imgStackBeamOnlyProj[ix] *= 0   
						
				Utilities.store(imgStackBeamOnlyProj, outFolder  + "\\" + "y" +\
					str(pl) + "-h" + str(hI) + '-w' + str(\
					self._cWidth) + nameAttach, 'TIFF')
				
				
				if imgStackProj.max() >65536.0: 
					imgStackProjNorm = ((65536.0/imgStackProj.max())*imgStackProj).astype(N.uint16)
				
				
					Utilities.store(imgStackProjNorm, outFolder  + "\\" + "y" +\
								str(pl) + "-h" + str(hI) + '-sumNorm' + nameAttach, 'TIFF')
				else:
					Utilities.store(imgStackProj.astype(N.uint16), outFolder  + "\\" + "y" +\
								str(pl) + "-h" + str(hI) + '-sum' + nameAttach, 'TIFF')
				del data
			#if (LSbreite == 1):
				#Utilities.store(imgStackBeamOnlyProj, imgStackFileName+nameAttach+'_proj' ,'TIFF')
			#else:

	def konfkPostProcessMinMax(self, plane = [0], holoIndx = [0],outFolder = ""):
		if outFolder == "":
			outFolder = self._PPD._folder 
		for pl in plane:
			for hI in holoIndx:
				bufferfirstImgNr = (hI + self._numHolos*pl)*self._numImgPlane
				_picRange = range(bufferfirstImgNr,bufferfirstImgNr +\
					self._numImgPlane) 
				try:
					data = self._PPD.getTiffsAs3dNumpy(picRange = _picRange)
					self._memType = "3dNumpy"
				except:
					data = self._PPD.getTiffsAs2dNumpyInList(picRange =\
						_picRange)
					self._memType = "List"
				
				#new Picture with same size as raw-data-picture
				imgStackMinMaxProj  =N.zeros(data[0].shape)
				imgStackMinProj     =data[0].copy()
				imgStackMaxProj     =data[0].copy()
				
				for i in range(self._numImgPlane):
					imgStackMinProj		= N.min(\
							N.array([imgStackMinProj,data[i]]), axis = 0)
					imgStackMaxProj		= N.max(\
							N.array([imgStackMaxProj,data[i]]), axis = 0)
				
				imgStackMinMaxProj = imgStackMaxProj - imgStackMinProj
				
		

				Utilities.store(imgStackMinMaxProj, \
					outFolder  + "\\" + "plane" + str(pl) + "holo" + str(hI) +\
					'_MinMaxproj' + "_FakW - " + str(self._cWidth) +\
					"_Picper - " + str(self._picPer),'TIFF')
				
				Utilities.store(imgStackMinProj, \
					outFolder  + "\\" + "plane" + str(pl) + "holo" + str(hI) +\
					'_Minproj' + "_Picper - " + str(self._picPer),'TIFF')
				
				Utilities.store(imgStackMaxProj, outFolder  + "\\" + "plane" +\
					str(pl) + "holo" + str(hI) +'_Maxproj' + "_Picper - " +\
					 str(self._picPer),'TIFF')

				del data

	def konfkPostProcessSquareMode(self,\
		plane = [0], holoIndx = [0], outFolder = ""):
		if outFolder == "":
			outFolder = self._PPD._folder
		for pl in plane:
			for hI in holoIndx:
				bufferfirstImgNr = (hI + self._numHolos*pl)*self._numImgPlane
				_picRange = range(bufferfirstImgNr,bufferfirstImgNr +\
					 self._numImgPlane) 
				try:
					data = self._PPD.getTiffsAs3dNumpy(picRange = _picRange)
					self._memType = "3dNumpy"
				except:
					data = self._PPD.getTiffsAs2dNumpyInList(\
						picRange = _picRange)
					self._memType = "List"
				
				if self._memType == "3dNumpy":
					imgStackProjMaxPos, imgStackProjMax =\
						self._get3dTiffImgStackMaxAndPos(data,self._numMax,\
						self._numImgPlane,self._deltaBeam)
			
				if self._memType == "List":
					imgStackProjMaxPos, imgStackProjMax =\
						self._get2dTiffImgListMaxAndPos(data,self._numMax,\
						self._numImgPlane,self._deltaBeam)
					
				PosPolyArr = self._getPosPolyArrFromMaxArr(self._getMaxArr\
						(imgStackProjMax,imgStackProjMaxPos,self._numMax),\
						Plot=self._plot)
				
				#new Picture with same size as raw-data-picture
				imgStackBeamOnlyProj=N.zeros(data[0].shape)
				
				mask = N.zeros((self._numImgPlane,data[0].shape[0]),N.uint16)
				
				maskNorm = N.zeros(data[0].shape[0],N.float96)
				
				
				#####################anderen Namen Waehlen!!!###############
				nameAttach = "Debug_Holo" + str(hI) + "_ZPlane" + str(pl)
				
				for i in range(0,self._numImgPlane, self._picPer):
					x = 0
					for j in range(self._numMax-1):
						xmax = (PosPolyArr[i,j+1] +  PosPolyArr[i,j])*0.5
						while (x < xmax):
							mask[i,x] = N.uint(N.round(N.power(2.0,-N.abs(\
								N.float(x - PosPolyArr[i,j]))/\
								self._cWidth)))
							x+=1
					while (x < data[0].shape[0]):
						
						mask[i,x]  = N.uint(N.round(N.power(2.0,-N.abs(\
							N.float(x - PosPolyArr[i,self._numMax-1]))/\
							self._cWidth)))
					
						x+=1
					
					maskNorm += mask[i]

				for i in range(self._numImgPlane):
					imgBeamOnlyProj = data[i]*mask[i].reshape(\
						(data[0].shape[0],1))
					imgStackBeamOnlyProj += imgBeamOnlyProj
					
					
				for ix in range(imgStackBeamOnlyProj.shape[0]):
					if maskNorm[ix] != 0:
						imgStackBeamOnlyProj[ix] /= maskNorm[ix]
					else:
						imgStackBeamOnlyProj[ix] *= 0   
			
				Utilities.store(imgStackBeamOnlyProj, outFolder + "\\" +\
					"debug_" + "plane" + str(pl) + "holo" + str(hI) +'_proj' +\
					"_FakW - " + str(self._cWidth) +"_Picper - " +\
					str(self._picPer) + nameAttach ,'TIFF')
				
	def konfkPostProcessDebugMode(self, plane = [0], holoIndx = [0],\
									outFolder = ""):
		
		self.beamPosArr = []
		if outFolder == "":
			outFolder = self._PPD._folder
		"""start post-processing for each plane and each hologram.
			It is fierst triedto load the data as a numpy-array, if this doesn't
			work it is tried to load it as a list."""
		for pl in plane:
			for hI in holoIndx:
				bufferfirstImgNr = (hI + self._numHolos*pl)*self._numImgPlane
				_picRange = range(bufferfirstImgNr,bufferfirstImgNr +\
								self._numImgPlane) 
				try:
					data = self._PPD.getTiffsAs3dNumpy(picRange = _picRange)
					self._memType = "3dNumpy"
				except:
					data = self._PPD.getTiffsAs2dNumpyInList(\
						picRange = _picRange)
					self._memType = "List"       
				
				"""get the position and the value of the maximas in the planes
				"""
				if self._memType == "3dNumpy":
					imgStackProjMaxPos, imgStackProjMax =\
						self._get3dTiffImgStackMaxAndPos(data,self._numMax,\
						self._numImgPlane,self._deltaBeam)
			
				if self._memType == "List":
					imgStackProjMaxPos, imgStackProjMax =\
						self._get2dTiffImgListMaxAndPos(data,self._numMax,\
						self._numImgPlane,self._deltaBeam)
				"""calculate with a fitted polynom an array with the 
					beam-positions of each image in the data-stack
				"""
				PosPolyArr = self._getPosPolyArrFromMaxArr(self._getMaxArr(\
					imgStackProjMax,imgStackProjMaxPos,self._numMax),\
					Plot=self._plot)
				
				# FF 2010-09-13
				self.beamPosArr.append(PosPolyArr)
				
				
				TiffStackSingleImageWidthMask = TIFFStackWriter(\
					outFolder + "\\WidthMask_Holo" + str(hI) + "plane" +\
					str(pl), data[0].shape, 0.5, dtype=N.uint16)
				TiffStackSingleImage = TIFFStackWriter(outFolder +\
					"\\Holo" + str(hI) + "plane" + str(pl), data[0].shape,\
					0.5, dtype=N.uint16)
				#new Picture with same size as raw-data-picture
				imgStackBeamOnlyProj=N.zeros(data[0].shape)
				
				mask = N.zeros((self._numImgPlane,data[0].shape[0]),N.uint16)
				
				maskNorm = N.zeros(data[0].shape[0],N.float96)
				
				
				#####################anderen Namen Waehlen!!!###############
				nameAttach = "Debug_Holo" + str(hI) + "_ZPlane" + str(pl)
				# i = 0 ... anzahl Positionen pro Strahl pro Ebene
				# j = anzahl der Strahlen pro Bild
				for i in range(0,self._numImgPlane, self._picPer):
					x = 0
					# print PosPolyArr[i]	## ff 19.09.2010
					# mehr als ein Strahl im Bildfeld???
					for j in range(self._numMax-1):
						# xmax = mitte zwischen den strahlen
						# notwendig damit bei Strahlabstand < 2*1/e-Breite der 
						# Gaussmaske nicht doppelt gerechnet wird 
						xmax = (PosPolyArr[i,j+1] +  PosPolyArr[i,j])*0.5
						while (x < xmax):
							mask[i,x] = N.uint(N.round(N.power(2.0,-N.abs(\
								N.float(x - PosPolyArr[i,j]))/\
								self._cWidth)))
							x+=1
					
					# liegt einer der Strahlen ausserhalb des Bildfeldes?
					# auch noch andere Ursachen ???
					# auch noch den letzen Strahl mitnehmen: j=_numMax
					while (x < data[0].shape[0]):
						mask[i,x]  = N.uint(N.round(N.power(2.0,-N.abs(\
							N.float(x - PosPolyArr[i,self._numMax-1]))/\
							self._cWidth)))
					
						x+=1
						
					maskNorm += mask[i]
	
				for i in range(self._numImgPlane):
					imgBeamOnlyProj = data[i]*mask[i].reshape(\
						(data[0].shape[0],1))
					imgStackBeamOnlyProj += imgBeamOnlyProj
					
					
					TiffStackSingleImageWidthMask.addFrame(imgBeamOnlyProj)
					TiffStackSingleImage.addFrame(data[i])
					
					
					
				for ix in range(imgStackBeamOnlyProj.shape[0]):
					if maskNorm[ix] != 0:
						imgStackBeamOnlyProj[ix] /= maskNorm[ix]
					else:
						imgStackBeamOnlyProj[ix] *= 0   

				Utilities.store(imgStackBeamOnlyProj, outFolder + "\\" +\
					"debug_" + "plane" + str(pl) + "holo" + str(hI) +'_proj' +\
					"_FakW - " + str(self._cWidth) +"_Picper - " +\
					str(self._picPer) + nameAttach ,'TIFF')
				TiffStackSingleImageWidthMask.close()
				TiffStackSingleImage.close()
			
	def _get3dTiffImgStackMaxAndPos(self, Data, numMax, numImgPlane, deltaBeam):
		"""divides the images in areas, defined by deltaBeam and numMax, 
			calculates the maximas in that zone and gives its position and the
			maximum Value in each zone back!"""
		imgStackProj = N.sum(Data,2)
		Areas            = imgStackProj[0].shape[0]/deltaBeam
		imgStackProjMaxPos  = N.zeros((numImgPlane,Areas+2))
		imgStackProjMax     = N.zeros((numImgPlane,Areas+2))
		posRadius           = deltaBeam/numMax
		for j in range(0, numImgPlane):
			max0                = imgStackProj[j].argmax()
			relMaxPos           = max0%deltaBeam
			MaxAreaLeft         = relMaxPos - posRadius
			MaxAreaRight        = relMaxPos + posRadius
			area = 0
			if (MaxAreaLeft < 0):
				imgStackProjMaxPos[j,0]   = imgStackProj[j,0:MaxAreaRight:].\
																	argmax()
				imgStackProjMax[j,0]      = imgStackProj[j,0:MaxAreaRight:].\
																	max()
				area = 1
							
				MaxAreaLeft    = MaxAreaLeft + deltaBeam
				MaxAreaRight   = MaxAreaRight + deltaBeam
			#while area < Areas-1:
			while MaxAreaRight <= imgStackProj[0].shape[0]:    
				imgStackProjMaxPos[j,area]	=\
					imgStackProj[j,MaxAreaLeft:MaxAreaRight:].argmax() +\
					MaxAreaLeft
				imgStackProjMax[j,area]		=\
					imgStackProj[j,MaxAreaLeft:MaxAreaRight:].max() 
				area +=1
				MaxAreaLeft    = MaxAreaLeft + deltaBeam
				MaxAreaRight   = MaxAreaRight + deltaBeam
			
			if (MaxAreaLeft <imgStackProj[0].shape[0]):
				imgStackProjMaxPos[j,area]	= imgStackProj[j,MaxAreaLeft::].\
												argmax() + MaxAreaLeft
				imgStackProjMax[j,area]		= imgStackProj[j,MaxAreaLeft::].\
												max()
			
		return imgStackProjMaxPos, imgStackProjMax
	
	
	def _get2dTiffImgListMaxAndPos(self, Data, numMax, numImgPlane, deltaBeam):
		"""divides the images in areas, defined by deltaBeam and numMax, 
			calculates the maximas in that zone and gives its position and the
			maximum Value in each zone back!"""
		imgStackProj = self._2dNpyInListSum(Data,2)
		Areas            = imgStackProj[0].shape[0]/deltaBeam
		imgStackProjMaxPos  = N.zeros((numImgPlane,Areas+2))
		imgStackProjMax     = N.zeros((numImgPlane,Areas+2))
		posRadius           = deltaBeam/numMax
		for j in range(0, numImgPlane):
			max0                = imgStackProj[j].argmax()
			relMaxPos           = max0%deltaBeam
			MaxAreaLeft         = relMaxPos - posRadius
			MaxAreaRight        = relMaxPos + posRadius
			area = 0
			if (MaxAreaLeft < 0):
				imgStackProjMaxPos[j,0]   = imgStackProj[j,0:MaxAreaRight:].\
																		argmax()
				imgStackProjMax[j,0]      = imgStackProj[j,0:MaxAreaRight:]\
																		.max()
				area = 1
							
				MaxAreaLeft    = MaxAreaLeft + deltaBeam
				MaxAreaRight   = MaxAreaRight + deltaBeam
			#while area < Areas-1:
			while MaxAreaRight <= imgStackProj[0].shape[0]:    
				imgStackProjMaxPos[j,area]   =\
					imgStackProj[j,MaxAreaLeft:MaxAreaRight:].argmax() +\
															MaxAreaLeft
				imgStackProjMax[j,area]      =\
						imgStackProj[j,MaxAreaLeft:MaxAreaRight:].max() 
				area +=1
				MaxAreaLeft    = MaxAreaLeft + deltaBeam
				MaxAreaRight   = MaxAreaRight + deltaBeam
			
			if (MaxAreaLeft <imgStackProj[0].shape[0]):
				imgStackProjMaxPos[j,area]   = imgStackProj[j,MaxAreaLeft::].\
														argmax() + MaxAreaLeft
				imgStackProjMax[j,area]      = imgStackProj[j,MaxAreaLeft::].\
																		max()
			
		return imgStackProjMaxPos, imgStackProjMax
	
	def _getPosPolyArrFromMaxArr(self, _MaxArr,Plot = False):
		_MaxArrFlat = _MaxArr.flatten('F')
		_Poly1d = self._getPolyFromArray(_MaxArrFlat)
		_Poly1dFlat = _Poly1d(N.arange(_MaxArr.size))
		print _Poly1d
		if (Plot):
			figure()
			plot(_MaxArrFlat)
			plot(_Poly1dFlat)    
		return N.reshape(_Poly1dFlat,_MaxArr.shape,order = 'F')
	
	def _getPolyFromArray(self, _data):
		_Poly = N.polyfit(N.arange(_data.shape[0]),_data,1)
		return N.poly1d(_Poly)
	
	def _getMaxArr(self, _data, _dataPos,_numMaxProLine):
		_MaxArr = N.zeros((_data.shape[0],_numMaxProLine))
		for i in range(0,_data.shape[0]):

			_MaxArr[i] = _dataPos[i,self._getBrightestLine(\
											_data[i],_numMaxProLine)]
		return _MaxArr
		
	def _getBrightestLine(self, _data,_num):
		_brightest = 0
		_buffer = 0
		for i in range(0,_data.shape[0]-_num+1):
			if (_buffer <= N.sum(_data[i:i+_num:])):
				_buffer = N.sum(_data[i:i+_num:])
				_brightest = i
		return N.arange(_num)+_brightest


		
	
	def _2dNpyInListSum(self,_2dList,dir):
		if dir == 0:
			sumRes = N.zeros(_2dList[0].shape,dtype=N.uint64)
			for i in range(len(_2dList)):
				sumRes += _2dList[i]
			return sumRes
		
		if dir == 1:
			sumRes = N.zeros((len(_2dList),_2dList[0].shape[1]),\
													dtype = N.uint64)
			for i in range(len(_2dList)):
				for j in range(_2dList[0].shape[0]):
					sumRes[i]+=_2dList[i][j]
			return sumRes
		
		if dir == 2:
			sumRes = N.zeros((len(_2dList),_2dList[0].shape[0]),\
															dtype = N.uint64)
			for i in range(len(_2dList)):
				for j in range(_2dList[0].shape[1]):
					sumRes[i]+=_2dList[i][::,j]
			return sumRes
	
	def _getSumOfPicInDiffPlaneWithSameMirrPosAndHolo(self,plane = [0],\
		holoIndex = [0]):
		
		imgsIndexArray = (N.arange(self._numImgPlane)+1)*\
			((N.array([holoIndex])+1).swapaxes(0,1))*\
				((N.array([[plane]])+1).swapaxes(0,2)) - 1
		#start with loading an array for the first picture in all planes
		print imgsIndexArray.shape
		nImg = 0	#first Image
		hI = 0	#first hologram
		
		try:
			
			data = self._PPD.getTiffsAs3dNumpy(picRange =\
											imgsIndexArray[nImg,hI])
			self._memType = "3dNumpy"
		except:
			
			data = self._PPD.getTiffsAs2dNumpyInList(picRange =\
											imgsIndexArray[nImg,hI])
			self._memType = "List"
		
		sumPlanePic = N.zeros((len(holoIndex),self._numImgPlane,\
			data[0].shape[0], data[0].shape[1]), dtype = N.int32)
		
		for pl in range(len(plane)):
					#sumPlanePic[hI][nImg] +=  data[pl]
					sumPlanePic[hI, nImg] +=  data[pl]
		hI += 1
		del data
		
		while nImg < self._numImgPlane:
			
			while hI < len(holoIndex):
				print "nImg:", nImg, "holoIndex:", hI
				
				try:
					data = self._PPD.getTiffsAs3dNumpy(picRange =\
													imgsIndexArray[nImg][hI])
					self._memType = "3dNumpy"
				except:
					data = self._PPD.getTiffsAs2dNumpyInList(picRange =\
													 imgsIndexArray[nImg][hI])
					self._memType = "List"
					
				for pl in range(len(plane)):
					sumPlanePic[hI, nImg] +=  data[pl]
				del data
				
				hI += 1
			nImg += 1
		
		self._imgsIndexArray=imgsIndexArray
		
		return sumPlanePic
"""	
	def konfkPostProcessNew(self, plane = [0], holoIndx = [0],outFolder = "",
			oneBeamPos = True,debug = False, avg = False):
		
		if outFolder == "":
			outFolder = self._PPD._folder 
		planeNum = N.array(plane).shape[0]
		holoNum = N.array(holoIndx).shape[0]
		#beamPositions: [plane,holo,pos,strahl]
		self.beamPositions = N.zeros((planeNum,holoNum,self._numImgPlane,\
								self._numHolos))
		print "beampositions.shape", self.beamPositions.shape
		
		if oneBeamPos == True:
			sumPlanePic = _getSumOfPicInDiffPlaneWithSameMirrPosAndHolo(plane,\
				holoIndx)
			#right now, the function gives only a numpyArray back!
			
			PosPolyArrArr = []
			for hI in range(len(holoIndx)):
				imgStackProjMaxPos, imgStackProjMax = self._get3dTiffImgStackMaxAndPos(\
						sumPlanePic[hI],self._numMax,self._numImgPlane,self._deltaBeam)
						
				PosPolyArrArr.append(self._getPosPolyArrFromMaxArr(self._getMaxArr(\
								imgStackProjMax,imgStackProjMaxPos,self._numMax),Plot=self._plot))
		
		self.PosPolyArrArr = PosPolyArrArr
		
		p=-1
		for pl in plane:
			p+=1
			q=-1
			for hI in holoIndx:
				q+=1
				bufferfirstImgNr = (hI + self._numHolos*pl)*self._numImgPlane
				_picRange = range(bufferfirstImgNr,bufferfirstImgNr + self._numImgPlane) 
				try:
					data = self._PPD.getTiffsAs3dNumpy(picRange = _picRange)
					self._memType = "3dNumpy"
				except:
					data = self._PPD.getTiffsAs2dNumpyInList(picRange = _picRange)
					self._memType = "List"       
				
				if oneBeamPos == True:
					PosPolyArr = self.PosPolyArrArr[holoIndex.index(hI)]
				else:	
					if self._memType == "3dNumpy":
						imgStackProjMaxPos, imgStackProjMax = self._get3dTiffImgStackMaxAndPos(\
											data,self._numMax,self._numImgPlane,self._deltaBeam)
				
					if self._memType == "List":
						imgStackProjMaxPos, imgStackProjMax = self._get2dTiffImgListMaxAndPos(\
											data,self._numMax,self._numImgPlane,self._deltaBeam)
						
					PosPolyArr = self._getPosPolyArrFromMaxArr(self._getMaxArr(\
									imgStackProjMax,imgStackProjMaxPos,self._numMax),Plot=self._plot)
					
				# save Positions of the beams: [plane,holo,pos,strahl]
				self.PosPolyArr=PosPolyArr #FF 13.09.2010
				self.beamPositions[p,q]=PosPolyArr
				
				#new Picture with same size as raw-data-picture
				imgStackBeamOnlyProj=N.zeros(data[0].shape) 
				
				imgStackProj=N.zeros(data[0].shape)
				
				mask = N.zeros((self._numImgPlane,data[0].shape[0]),N.float96)
				maskNorm = N.zeros(data[0].shape[0],N.float96)

				#####################anderen Namen Waehlen!!!###############
				#nameAttach = "_Holo" + str(hI) + "_ZPlane" + str(pl)
				nameAttach = ""
				   
				for i in range(0,self._numImgPlane, self._picPer):
					x = 0
					for j in range(self._numMax-1):
						xmax = (PosPolyArr[i,j+1] +  PosPolyArr[i,j])*0.5
						while (x < xmax):
							mask[i,x] = N.exp(-((x-PosPolyArr[i,j])/self._cWidth)**2)
							x+=1
					while (x < data[0].shape[0]):
						mask[i,x] = N.exp(-((x-PosPolyArr[i,self._numMax-1])/self._cWidth)**2)
						x+=1
					maskNorm += mask[i]
				
				for i in range(self._numImgPlane):
					imgStackBeamOnlyProj += data[i]*mask[i].reshape((data[0].shape[0],1))
					imgStackProj += data[i]
				
				#imgStackBeamOnlyProj /= maskNorm.reshape((data[0].shape[0],1))        
				for ix in range(imgStackBeamOnlyProj.shape[0]):
					if maskNorm[ix] != 0:
						imgStackBeamOnlyProj[ix] /= maskNorm[ix]
					else:
						imgStackBeamOnlyProj[ix] *= 0   

				Utilities.store(imgStackBeamOnlyProj, outFolder  + "\\" + "y" + str(pl) + "-h" + str(hI) + '-w' + str(self._cWidth) + nameAttach, 'TIFF')
				Utilities.store(imgStackProj, outFolder  + "\\" + "y" + str(pl) + "-h" + str(hI) + '-sum' + nameAttach, 'TIFF')
"""

class PostProcessData:
	def __init__(self, folder, extension = "", startText = "",\
				contentsText = "", endText = ""):
		"""class to load huge amounts of tiff-images. When the data doesn't fit
			as one complet (continous) NumpyArray in the ram, it tries to store
			as a list.
			By creating an object of this class, you create a list of filenames
			that satisfy the parameters given. 
			To load a defined part or all images use the getTiffsAs... - \
			functions 
			@param folder: from which to load the images
			@param extension: extension of the files, like "tif", or "tiff" 
			@param startText: a string with which the filenames start
			@param contentsText: a string that should be within the filenames
			@param endText: a string whith which the filenames should end"""
		self._folder = folder
		self.extension = extension
		filelist1 = os.listdir(folder)
		filelist2 = []
		funcArr = []
		textArr = []
		
		if extension:
			funcArr.append(self._checkAndremExt)
			textArr.append(extension)
			self.extension  = extension
		if startText:
			funcArr.append(self._checkStartText)
			textArr.append(startText)
		if contentsText:
			funcArr.append(self._contentsText)
			textArr.append(contentsText)
		if endText:
			funcArr.append(self._endText)
			textArr.append(endText)
			
		funcArr.append(self._appendString)
		textArr.append("")

		for i in range(len(filelist1)):
				for j in range(len(funcArr)):
						if not(funcArr[j](filelist1[i],textArr[j],filelist1, i,\
										filelist2)):
							break
							
		filelist2.sort()
		self.filelist = filelist2
		print "\n", len(filelist2), " files available"

	def _checkStartText(self, string, startText, filelist1, index1, filelist2):
		if string[0:len(startText)] == startText:
			return 1
		return 0
		
	def _endText(self, string, endText,filelist1, index1, filelist2):
		if string[-len(endText):] == endText:
			return 1
		return 0
	
	def _contentsText(self, string, contentsText,filelist1, index1, filelist2):
		lenString = len(string)
		for i in range((lenString - len(contentsText))):
			if (string[i:i+len(contentsText)] == contentsText):
				return 1
		return 0

	def _appendString(self, string, Text, filelist1, index1, filelist2):
		filelist2.append(filelist1[index1])
		return 1

	def _checkAndremExt(self, string, Text, filelist1, index1, filelist2):
		if filelist1[index1][-len(Text):] == Text:
			filelist1[index1] = filelist1[index1][:-len(Text)]
			return 1
		return 0

	def getTiffsAs2dNumpyInList(self, picRange = []):
		""" returns the images in picRange as a list filled with
			2d-numpy-arrays.
		This function works only with 16bit tifs.
		@param picRange: a list of image-numbers, when zero, all Images
			are loaded and returned"""
		TiffList = []
		if picRange == []:
			picRange = range(len(self.filelist))
		for i in picRange:
			dataRaw = Image.open(self._folder + "\\" + self.filelist[i] +\
															self.extension)
			TiffList.append(N.fromstring(dataRaw.tostring(),dtype = N.uint16).\
								reshape((dataRaw.size[1],dataRaw.size[0])))
		return TiffList
		
	def getTiffsAs3dNumpy(self, picRange=[]):
		""" returns the images in picRange as a 3d-numpy-array.
		This function works only with 16bit tifs.
		@param picRange: a list of image-numbers, when zero, all Images
			are loaded and returned"""
		if picRange == []:
			picRange = range(len(self.filelist))
		i = picRange[0]
		dataRaw = Image.open(self._folder + "\\" + self.filelist[i] +\
															self.extension)
		TiffPic = N.fromstring(dataRaw.tostring(),dtype = N.uint16).\
														reshape(dataRaw.size)
		
		
		TiffArr = N.zeros((len(picRange),TiffPic.shape[1],TiffPic.shape[0]),\
														dtype=N.uint16)
		TiffArr[0] = TiffPic
		
		for i in picRange[1:]:
			dataRaw = Image.open(self._folder + "\\" + self.filelist[i] +\
														self.extension)
			TiffArr[i] = N.fromstring(dataRaw.tostring(),dtype = N.uint16).\
									reshape((TiffPic.shape[1],TiffPic.shape[0]))
		return TiffArr
	
	
"""
	def func(self):
		return 0
	"""