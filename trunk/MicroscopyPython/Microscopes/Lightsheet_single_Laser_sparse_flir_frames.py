from MicroscopyPython.Microscopes.Microscope import Microscope
from MicroscopyPython.Displays import Direct2dWindow, VTKWindows
from MicroscopyPython import Settings
from MicroscopyPython.FormBuilder.MiserbOrientationControl import MiserbOrientationControl

from MicroscopyPython import Holograms
from MicroscopyPython import Utilities

import MicroscopyPython.CoordinateTransforms as ct
from MicroscopyPython.DataStructures import Wave, HDF5ImageStack
from MicroscopyPython.DataStructures.Convert.Tiff import frameToTIFF
from MicroscopyPython.Displays.Autoplot import autoPlot 
from MicroscopyPython import NIDAQmx

from MicroscopyPython.Controllers.HologramController import HologramController

from External import fitEllipse

from ConfigParser import ConfigParser

import matplotlib.pyplot as plt
from scipy import ndimage, stats, misc
import scipy.io as sio

from time import sleep, time, clock, strftime, localtime
#import timeit
import os, sys
#import tables

from multiprocessing.pool import ThreadPool
import threading as thr

import numpy as N
import MicroscopyPython as M
from numpy.core.numeric import dtype

import Theory
from MicroscopyPython.Core import info, warning
from MicroscopyPython.ImageProcessing import flatfieldCorrection
#import sys, traceback

class HoloPar:
	"""
	Class storing hologram parameters, not data arrays or bitmaps.
	This allows a flexible variation of single hologram parameters,
	while keeping other parameters untouched.
	
	Supports so far:
		grating:		type='grating'
		miserbAxicon: 	type='miserbAxicon'
		miserbLens:		type='miserbLens'
	"""
	
	def __init__(self, slm, holo):
		"""
		@param slm: 	SLM class
		@type slm:  	STED_MISERB_SLM_D2D or STED_MISERB_SLM_WxGl
		
		@param holo: 	'491' or '560', depending which hologram these parameters
						shall be applied to
		@type holo:		string
		"""
		self.slm 	= slm
		self.holo 	= holo
		
		self.type = 0
		
		#needed for all supported holograms so far
		self.px = 0
		self.py = 0	
		
		#needed for miserbAxicon and miserbLens
		self.center = [0,0]
		self.charge = 0
		self.order = 0
		self.rLP = 0
		
		#needed for miserbAxicon
		self.pAx = 0	# axicon period
		self.NAex = 0		# axicon NA
		self.alpha = 1	# for STED MISERB only (k_r_STED = alpha*k_r_ex)
		self.rI = 0
		self.rO = 0
		
		#needed for miserbLens
		self.phase = 0
		self.rLens = 0
		self.rMask = 0
		
		self.offset = 0
		
		#needed for miserbSectBessel
		self.sec = 90		#random default value
		self.rotate = 90	#random default value
		self.step = None	#if set true an pi phase step will be added
		
		#lattice stuff
		# stuff for settings
		self.refIndex = 1.33 # ref index
		self.pixelPitch = self.slm.settings.pixelSize	# pixel pitch SLM 
		self.wavelength = 491E-9							# wavelength in m
#		self.magnification = 1/97.0							# magnification in illumination
		self.magnification = self.slm.settings.magnification
		self.PairOfStripes = 2		# stripes in BFP + center stripe
		self.krScaleFactor = 0.8	# scaling factor for stripes; 1 means 100% of krmax
		self.sampleFactor = 1
		self.epsilon = 0.9			# 
		self.zLengthSLM = 100.0/self.slm.settings.magnification**2				# beam length in um (in sample)
		
		#variables only for rectBessel
		self.zLength = 100.0
		self.zCentre=100.0
		self.gaussFilter=2.0
		
	def genHolo(self):
		
		if self.holo == '491':
			holo = self.slm.H491
		elif self.holo == '560':
			holo = self.slm.H560
		elif self.holo == 'TwoP':
			holo = self.slm.H491
		else:
			M.application.warning("HoloPar: Target hologram '%s' not supported. \Abort!" %(self.holo))
			return None
		
		if self.type == 'constant':
			holo.setPhase(self.offset)
		elif self.type == 'grating':
			holo.genGrating(self.px, self.py)
		elif self.type == 'miserbAxicon':
			holo.miserbAxicon(self.pAx, self.rI, self.rO, self.rLP,\
				self.px, self.py, center = self.center, charge = self.charge)
		elif self.type == 'Bessel':	
			holo.Bessel(self.pAx, self.px, self.py, self.pixelPitch, self.wavelength, self.refIndex, self.zLength, \
						self.zCentre, self.rLP, self.magnification, mirror=True, center=self.center)
		elif self.type == 'rectBessel':	
			holo.rectBessel(self.pAx, self.rLP, self.px, self.py, self.pixelPitch, self.wavelength, self.refIndex, self.zLength, \
						self.zCentre, self.gaussFilter, self.magnification, self.sampleFactor, mirror=True, center=self.center)
		elif self.type == 'miserbLens':
			holo.miserbLens(self.phase, self.rLens, self.rMask, self.rLP, \
				self.px, self.py, center = self.center, charge = self.charge)
		elif self.type == 'miserbLGLens':	
			holo.miserbLGLens(self.phase, self.rLens, self.rMask, self.rLP, \
				self.px, self.py, center = self.center, charge=self.charge, order=self.order, step=self.step)
		elif self.type == 'miserbSectBesselLP':	
			holo.miserbSectBesselLP(self.pAx, self.rI, self.rO, self.rLP, self.px, self.py, self.sec, self.rotate, \
				mirror=True, center=self.center, charge=self.charge, step=self.step)
		elif self.type == 'miserbLattice':	
			#holo.miserbLattice(self.pAx, self.rI, self.rO, self.rLP, self.px, self.py, self.sec, self.rotate, \
			#	mirror=True, center=self.center, charge=self.charge, step=self.step)
			holo.miserbLattice(self.pAx, self.rI, self.rO, self.rLP, self.px, self.py, self.pixelPitch, self.wavelength, \
							self.refIndex, self.PairOfStripes, self.epsilon, self.zLengthSLM, self.sampleFactor, self.krScaleFactor, mirror=True, center=self.center)
	
		else:
			M.application.warning("HoloPar: Type of Hologram '%s' not supported. Abort!" %(self.type))
			return None
		
		
	def printPar(self):
		M.application.info("HoloPar info: \n\t" + \
			 "Type: " + str(self.type) + "\n\t" + \
			 "Grating period px: " + str(self.px) + "\n\t" + \
			 "Grating period py: " + str(self.py) + "\n\t" + \
			 "Center: " + str(self.center) + "\n\t" + \
			 "Charge: " + str(self.charge) + "\n\t" + \
			 "Radius LP mask: " + str(self.rLP) + "\n\t" + \
			 "Axicon period: " + str(self.pAx) + "\n\t" + \
			 "Axicon inner radius: " + str(self.rI) + "\n\t" + \
			 "Axicon outer radius: " + str(self.rO) + "\n\t" + \
			 "Lens phase: " + str(self.phase) + "\n\t" + \
			 "Lens radius: " + str(self.rLens) + "\n\t" + \
			 "Lens mask radius: " + str(self.rMask))
		
	def getHoloLabel(self):
		"""
		Return a short string with information typical to this hologram  
		"""
		
		label = ''

		if self.type == 'constant':
			label = label + 'const., p=' + "%0.2f" %(self.offset) 
		elif self.type == 'grating':
			label = label + 'grating, px=' + "%0.2f" %(self.px) + ', py=' + "%0.2f" %(self.py)
		elif self.type == 'miserbAxicon':
			label = label + 'axicon, l=' + str(self.charge) + ', pAx=' + "%0.2f" %(self.pAx) + \
						', (rI/rO)=(' + str(self.rI)+ '/' + str(self.rO) + ')'
		elif self.type == 'miserbLens':
			label = label + 'lens, mP=' + "%0.2f" %(self.phase) + ', l=' + str(self.charge) + \
						', (rL/rM)=(' + str(self.rLens)+ '/' + str(self.rMask) + ')'
		elif self.type == 'miserbLGLens':
			label = label + 'lens, mP=' + "%0.2f" %(self.phase) + ', l=' + str(self.charge) + \
						', o=' + str(self.order) + ', (rL/rM)=(' + str(self.rLens)+ '/' + str(self.rMask) + ')'
		elif self.type == 'miserbSectBesselLP':
			label = label + 'axicon, l=' + str(self.charge) + ', pAx=' + "%0.2f" %(self.pAx) + \
						', (rI/rO)=(' + str(self.rI)+ '/' + str(self.rO) + '), sec=' + str(self.sec) + ', rot=' + str(self.rotate) + ')'
		elif self.type == 'Bessel':
			label = label + 'Bessel, pAx=' + "%0.2f" %(self.pAx) + ', (zCentre/zLength)=(' + str(self.zCentre)+ '/' + str(self.zLength) + ')'
		elif self.type == 'rectBessel':
			label = label + 'rectBessel, pAx=' + "%0.2f" %(self.pAx) + ', (zCentre/zLength)=(' + str(self.zCentre)+ '/' + str(self.zLength) + ')'
		else:
			M.application.warning("HoloPar: Type of Hologram '%s' not supported. Abort!" %(self.type))
			return None
		
		return label
	


class EllipseFitAlignment:
	"""
	Alignment helper performing an ellipse fit to the intensity distribution of
	the frame of a given camera manager
	"""
	
	def __init__(self, camManager, fitThresh = 0.5, keyBase="cmScatEllipse"):
		
		self.cm = camManager
		
		self.fitThresh = fitThresh		# intensity threshold applied before performing the fit
		
		self.showEll = True				# show the drawing or not?
		self.keepDrawing = False		# keep markup drawing after stopping the fit or not?
		self.keepRefCross = True		# keep reference center drawing after stopping the fit or not?
		
		# fit to filled circle? if yes: fill holes after thresholding
		self.fillHoles = False
		
		#some keys
		self.keyBase = keyBase					# string defining the base name for the vtk drawings
		#self.txtKey = self.keyBase + "Text"
		self.ellKey = self.keyBase + "Ell"
		self.ellCentKey = self.keyBase + "EllCent"
		self.ellCmKey = self.keyBase + "EllCM"
		self.ellCentRefKey = self.keyBase + "EllCentRef"
		
		self.fitRunning = False			
		
		#markup colors
		self.ellColor = (1,0,0);
		self.cmColor = (1,1,0);
		
		
		# results
		self.fitOK = False
		
		#current coordinates
		self.center 		= [0,0]
		self.centerOfMass 	= [0,0]
		self.a				= 0
		self.b				= 0
		self.alpha			= 0
		self.ellipticity	= 0
		
		#reference coordinates
		self.refCenter 			= [0,0]
		self.refCenterOfMass 	= [0,0]
		self.refA				= 0
		self.refB				= 0
		self.refAlpha			= 0
		self.refEllipticity		= 0
		
		self.refStored = False
		
		
	def storeRef(self):
		self.refCenter = self.center
		self.refCenterOfMass = self.centerOfMass
		self.refA = self.a
		self.refB = self.b
		self.refAlpha = self.alpha
		self.refEllipticity = self.ellipticity
		
		self.refStored = True
		
		
		
	def _ellFit(self):
		"""
		a function performing an ellipse fit and showing an appropiate mark up in
		the camera window
		
		also shows the center of the fitted ellipse and the center of mass of 
		the masked area
		"""
	
		if self.fitRunning:
			
			camWin = self.cm.cameraWindow
			camWinMag = camWin.getMagnification()[0]
			
			#apply intensity threshold
			frame = self.cm.frame
			frameMask = frame > self.fitThresh * N.max(frame)
			
			#fit to solid circle?
			if self.fillHoles:
				#fill holes and apply sobel filter for edge detection
				frameMask = ndimage.sobel(ndimage.binary_fill_holes(frameMask))
			
			
			ptList = N.where(frameMask != 0) #list of points to inlcude in ellipse fit
			
			#perform fit
			self.fitOK = True
			try:
				[z, a, b, alpha] = fitEllipse.fitellipse(ptList, 'linear')
			except:
				self.fitOK = False
			
			#draw markup and set variables
			if self.fitOK:
				
				#draw ellipse
				centerCoord = ct.frameIndicesToVtkIndices(self.cm.camera, camWin, z)
				if self.showEll:
					camWin.generateEllipse(centerCoord[:,N.newaxis], \
						a*camWinMag, b*camWinMag, alpha*N.pi/180.+N.pi/2, \
						self.ellKey, segments=100, color=self.ellColor)
				
				#draw center cross
				camWin.generateCross(centerCoord[:,N.newaxis], 20, self.ellCentKey, color=self.ellColor)
				
				#draw center of mass of masked ellipse
				cmCoord = ndimage.center_of_mass(frame*frameMask)
				cmVTKCoord = ct.frameIndicesToVtkIndices(self.cm.camera, camWin, cmCoord)
				camWin.generateCross(cmVTKCoord[:,N.newaxis], 20, self.ellCmKey, color=self.cmColor)
				
				
				# store infos in frame coordinates (pixel!) or in global coordinates (um!) 
				self.center 		= z
				self.centerOfMass 	= cmCoord
				self.a				= a
				self.b				= b
				self.alpha			= alpha
				self.ellipticity 	= a/b

			
			else:
				#delete ellipse
				if self.ellKey in self.cm.cameraWindow.lines.keys():
					self.cm.cameraWindow.showLine(self.ellKey, show=False)
				#delete center cross
				if self.ellCentKey in self.cm.cameraWindow.lines.keys():
					self.cm.cameraWindow.showLine(self.ellCentKey, show=False) 
				#delete cross for center of mass
				if self.ellCmKey in self.cm.cameraWindow.lines.keys():
					self.cm.cameraWindow.showLine(self.ellCmKey, show=False) 

				
			#if ellipse is not to be shown:
			if self.cm.cameraWindow.lines.has_key(self.ellKey) and not self.showEll:
				self.cm.cameraWindow.showLine(self.ellKey, show=False)
				
			#show reference cross if reference is stored
			if self.refStored:
				centerCoordRef = ct.frameIndicesToVtkIndices(\
							self.cm.camera, camWin, self.refCenter)
				camWin.generateCross(centerCoordRef[:,N.newaxis], \
							20, self.ellCentRefKey, color=0.5*N.array(self.ellColor))


class MiserbOrientation:
	"""
	Class for generating and updating an orientation window that computes the
	distances to the borders of the agarose cylinder each time the stage
	has moved
	"""
	
	def __init__(self, stage, cylRad, winSize=(200,200) ):
		"""
		stage: 	positioner used
		cylRad:	radius of gel cylinder in um
		"""
		
		self.stage = stage
		
		#stage positions in um
		self.refPos = [0, 0, 0]		#stage axes correspond to following MISERB axes: (y, z, x)
		self.lastStagePos = [0,0,0]
		
		self.R = cylRad
		
		#distances to gel borders in um
		self.dy = 0
		self.dzLeft = 0
		self.dzRight = 0
		
		
		#----- stage synchro stuff -----
		self.listenToStageThread = thr.Thread(target=self._listenToStage)
		
		self.listening = False
		self.abortListening = False
		
		
		#----- drawing stuff -----
		self.winSize = winSize
		self.dx = 2*self.R/(winSize[0]-40) 	# pixel size in um
		
		#center of gel cylinder in pixels
		self.gelCylCentVTK = N.asarray(self.winSize)[:,N.newaxis]/2
		self.refPointVTK = self.gelCylCentVTK-N.array([[0],[self.R/self.dx]])
		self.stagePosVTK = self.gelCylCentVTK-N.array([[0],[self.R/self.dx]])
		
		# VTK2D window used for drawing the 
		self.vtkOrientWin = VTKWindows.VTK2dWindow(title='MISERB Orientation Window', statusBar=False, \
			pos = (750, 900), size=self.winSize)
		
		self.initWindows()
		
		#----- control window -----
		self.controlWindow = MiserbOrientationControl( M.getApp().shellWindow, self, (750,1200))
		
		
	def initWindows(self):
		
		self.vtkOrientWin.ren.SetBackground(0.3, 0.3, 0.3)
		
		#draw gel cylinder
		self.vtkOrientWin.generateCircle(self.gelCylCentVTK, self.R/self.dx, 'gelCyl')
		self.vtkOrientWin.lines['gelCyl'].GetProperty().SetLineWidth(2)
		
		#draw reference point in green
		self.vtkOrientWin.generateCross(self.refPointVTK, 10, 'refPoint', (0, 1, 0))
		self.vtkOrientWin.lines['refPoint'].GetProperty().SetLineWidth(2)
		
		#draw actual point in cyan
		self.vtkOrientWin.generateCross(self.stagePosVTK, \
								 10, 'stagePoint', (0, 1, 1))
		self.vtkOrientWin.lines['stagePoint'].GetProperty().SetLineWidth(2)
		
		#draw note on direction of detection and illumination
		self.vtkOrientWin.displayText('detText', text='Det', \
							position=self.gelCylCentVTK-N.array([[0+10],[self.R/self.dx+18]]), \
							fontSize=12)
		
		self.vtkOrientWin.displayText('illText', text='Ill', \
							position=self.gelCylCentVTK+N.array([[self.R/self.dx+5],[-6]]), \
							fontSize=12)
		
		self.vtkOrientWin.render()
	
			
	def storeRefPosition(self):
		self.refPos = self.stage.position * 1E6
		self.updateControlWindows()	
		
	def startListeningToStage(self):
		if not self.listening:		
			self.listening = True
			self.listenToStageThread = thr.Thread(target=self._listenToStage)
			self.listenToStageThread.start()
			
			self.updateControlWindows()
	
	def stopListeningToStage(self):
		self.abortListening = True
				
					
	def _listenToStage(self):
		self.updateStagePosition()
		
		while self.listening:
			sleep(0.5)
			
			self.updateStagePosition()
			
			if self.abortListening:
				self.listening = False
				self.abortListening = False
				self.updateControlWindows()
				return			
				
				
	def updateStagePosition(self):
				
		deltaStage = self.refPos - self.stage.position*1E6
		
		#dzRight + dzLeft = zMax
		self.zMax = 2*N.sqrt(deltaStage[0]*(2*self.R-deltaStage[0])) 
		
		self.dzRight = self.zMax/2 - deltaStage[1]
		self.dzLeft = self.zMax - self.dzRight
		
		#dy:
		self.dy = N.sqrt(self.R**2-deltaStage[1]**2) + deltaStage[0] -self.R
		
		#update stage position in VTK coordinates
		self.stagePosVTK = self.refPointVTK + N.asarray([[deltaStage[1]],[deltaStage[0]]])/self.dx

		self.updateControlWindows()
		
		
	def updateControlWindows(self):
		#update orientation window
		self.vtkOrientWin.generateCross(self.stagePosVTK, \
								 10, 'stagePoint', (0, 1, 1))
		self.vtkOrientWin.lines['stagePoint'].GetProperty().SetLineWidth(2)
		self.vtkOrientWin.render()
		
		#update control window
		self.controlWindow.update()
		
		

class STED_MISERB_2P_LineConfocal(Microscope):
	"""
	STED MISERB Microscope with Hologramm and Laser integration fo 2P experiments
	"""
	
	class MeasPar:
		"""
		Subclass defining measurement parameters,
		more flexible than simple dictionaries
		"""
		
		def __init__(self):
			
			#cam Settings (Fluo only so far)
			#considering 32 rows,and each row maximum readout time is 1 ms. So, 0.032 seconds
			self.tExp = 0.00025			# Exposure Time of a single line in seconds min. 0.001 (~500ms full frame at slitWidth = 4)
			self.tExp_slow = 0.002
			self.tExpFluo = self.tExp
			self.tExpScat = 0.0001
			self.tExpFlir = 6*1e+3 # in micro-seconds
			self.repeatFlirFlag = True
			self.record_BFP = False
			self.recordFlirAvgStack = False
			self.recordBeadsFlirStack = False
			self.measFanSpeed = "Off"   # Andor Neo Only
			self.oldFanSpeed = "On"		# Andor Neo Only
			self.fanAdaptTime = 2		# wait for fanSpeed to settle. Andor Neo Only
			
			#stage settings for scanned or confocal stack or light sheet
			self.startPos = [0,0,0]
			self.stopPos = [0,0,0]
			self.deltaPos = [0,0,0]
			self.numSteps = 1
			self.deltaPosMin = 0
			
			#stage velocities
			self.oldStageVel = [1, 1, 1]
			self.newStageVel = [1, 1, 1]
		
			#galvo settings
			self.galvoStart = [0]
			self.galvoStop = [0]
			self.scanAreaExtention = None # additional path distance for light sheet mode
			self.lowerBound = None 		  # where to start scan? Depends on light sheet speed
			self.upperBound = None 		  # where to stop scan? Depends on light sheet speed
			self.scanArea = None		  # distance between upper and lower bound
			self.galvoInitPos = [0]		  # position of galvo before measurement
			self.galvoOffExc = [0]		  	  # beam offset from center of camera
			self.galvoOffSted = [0]		  	  # beam offset from center of camera
			
			#line confocal settings
			self.galvoDeltaSteps = [0]	# step size in um
			self.galvoDeltaBeams = [0]	# gap between beams in one image
			self.galvoBPI = 1			# beams / image
			self.galvoIPP = 1			# images / plane
			
			#light sheet mode settings
			self.slitWidth = 8 			# number of pixels which form the slit
			self.slitSpeed = None		# compute via exposure time in prepareMeasurementLightSheet
			
			self.fluoPos= 0
			self.inFluoMode = True
			self.inTandemMode = False
			self.flirTriggerMode = 'hardware'
			#hologram controller settings
			self.holoLabels = []
			self.holoNum = 0
			self.activeHolo = 0
			self.changeHoloAfterEachFrame = False
			self.useHoloStack = False
			self.waitHolo = 50E-3		# time to wait for hologram to be displayed (s)
										# measured on 06.02.
			# sample chamber cleaning parameters
			self.cleanThread = None
			self.fillChamberThread = None
			self.ringSavingThread = None
			self.ringAlignmentThread = None
			self.numCycles = 0
			self.fillDuration = 1
			
			#laser parameters
			self.useExc = False
			self.powerExc = 0
			self.useSTED = False
			self.useBothLasers = False
			self.powerSTED = 0
			self.coboltState = True
			self.coboltTriggerLow = 0.53 #42mW also, 0.6=22mW approx
			self.coboltTriggerHigh = 0.9 #66mW
			self.katanaTriggerVolt = 3.3
			self.laserModulation = False
			
			#measurement parameters
			self.measMode = 'lightSheetMode'	# either 'AreaMode or 'lightSheetMode'
			self.liveViewRunning = False #was false..changed by Yatish 27.09.22
			self.measurementRunning = False
			self.abortMeasurement = False
			self.numStack=1
			self.dtStacks = 0
			self.initialIndex=1
			self.rotationAngleStep = 0
			self.rotateSample = 1
			#info string for last stack
			self.lastStackState = 'Last Stack OK'	
			
			#analogOutTask and corresponding properties
			self.sampleRateOut = 1E5		#corresponding to 10us readout time per row # 1E6 gives warning
			self.sampleRateIn  = 1E4		#poll incoming signal every 10us, that's enough
			self.sampleNoMaxOut = None		#compute via exposure time before starting measurement
			self.sampleNoMaxOut_slow = None
			self.sampleNoMaxIn  = 10*self.sampleRateIn	#for continuous acquisition
			self.sampleNumberTotal = None
			self.sampleNumberTotal_slow = None
#			self.maxNumberofSamples = 1E5
#			self.maxNumChannels = 3
#			self.analogOutData = N.zeros((int(self.maxNumberofSamples), int(self.maxNumChannels)), dtype = N.float64)
		
			self.anaOut = None
			self.anaOut_slow = None
			self.anaIn = None #for reading the ARM  and FIRE signal
			self.anaOutDataExc = None
			self.anaOutDataExc_slow = None
			#timing of anaOut Task 
			self.timeWaitStart = 0	 		# delay between start of exp time and start of mirrorSignal Out: <10us
			self.randomOnOffArray = []
											# checked 11.12.13.
			self.timeScan = self.tExp
			self.timeWaitMed = 7.5E-3		# time for letting mirror come to rest
			self.timeMoveBack = 2E-3		# time for mirror to move back to startPos
			self.timeTot = None				# compute in calcAnaOutDataScan()
			
			self.lightSheetDelayLines = 14
			self.galvoSpeedFactor = 0.9735
			
			#for polling of AnaIn
			self.pollAnaIn = False
			self.pollNoOfSamples = -1						# -1: every sample that is available
			self.pollTimeOut = 1 # was 1 , changed to avoid pollin input error
			self.pollSleepTime = 0
			self.pollMaxSamples = int(0.5E-3*self.sampleRateIn)		# analyze only the last 0.5ms  

			#syncEvents
			self.syncEventARMHigh = thr.Event()				# defined by AnaIn.channel[0] (ARM signal of Neo)
			self.syncEventStackAcquired = thr.Event()		# set when all frames have been written to stack
			self.syncEventExposureFinished = thr.Event()	# defined by AnaIn.channel[1] (FIRE signal of Neo)
			self.syncEventStageMovementDone = None			# set to stage Event at the begging of the measurement
			self.syncEventHoloReady = thr.Event()			# set when the Hamamatsu hologram has been updated
			self.syncEventHoloHoReady = thr.Event()			# set when the Holoeye hologram has been updated
			self.syncEventFlirStackAcquired = thr.Event()	# set when all Flir frames have been written to stack
			self.syncEventFlirInStack=thr.Event()			# set when all Flir frames per light sheet image have been written to stack
			#measurement control parameters
			self.measDir = None
			
			self.num_scan_x = None
			self.numFramesPerHolo = None
			self.numFrames = None
			self.numFramesFlir = None
			self.currentFrame = 0
			self.currentFlirFrame = 1
			self.acqStackSleepTime = 5E-3
			
			# for saving aligned ring

			self.ellipseFitX = None
			self.ellipseFitY = None
			self.alignedRing = []
			self.alignedRingCenter = None
			# for scanning in spiral fashion
			self.num_squares = 3
			self.pos = []
			
			self.measThread = None
			self.storeFlirStackThread = None
			self.storeBeadsFlirStackInThread = None
			self.storeI_krStackThread = None
			self.storeAveragedFlirStackInThread = None
			self.saveFlirStackThread = None
			self.pollThread = None 	# thread used for polling anaIn
			
			self.writeChunksFluo = 100	# no. of images to write simultaneously to disk 
			self.writeChunksFlir = 100
			#results
#			self.frameAcquisitionTimes = []
			self.frameCycleTimes = []
			self.framePosisitions = []
			
			self.flirTimeOut = 5000 # in ms
			self.flirFrameBuffer = []
			self.flirStack = []
			self.I_krStack = []
			self.flirStackAvg = []
			self.flirStackBeads = []
			self.flirStackForCenter = []
			self.BFPcenterArray = []
			self.BFPradiusArray = []
			self.distance_from_center = []
			self.flirhdf5Stack = None
			self.I_krhdf5Stack = None
			self.stack = []
			self.hdf5Stack = None	#object used to write stack to HDF5 file
									#supports addition of metadata as attributes of channel0
			self.hdf5compLevel = 1
			self.fileNameSupplement = ''
			self.hdf5FilePrefix = ''			
			
		def adaptNumSteps(self):
			"""
			adapt the number of stage steps to a given deltaPos and refine deltaPos
			afterwards such that a integer number of steps is assured 
			"""
			dPos = N.asarray(self.stopPos) - N.asarray(self.startPos)
			
			numStepsArr = [0.,0.,0.]
			for sIt in range(3):
				if self.deltaPos[sIt] != 0:
					numStepsArr[sIt] = dPos[sIt] / self.deltaPos[sIt]
			
			#M.getApp().info('adapt adaptNumSteps: numStepsArr=' + str(numStepsArr))	
			
			self.numSteps = float(max( N.abs(N.round(numStepsArr )) ))
			
			if self.numSteps == 0:
				self.deltaPos = N.array([0.,0.,0.])
				return
			
			for sIt in range(3):
				if dPos[sIt] > 0:
					self.deltaPos[sIt] = max( dPos[sIt] / self.numSteps, self.deltaPosMin)
				elif dPos[sIt] < 0:
					self.deltaPos[sIt] = min( dPos[sIt] / self.numSteps, -self.deltaPosMin)
				else:
					self.deltaPos[sIt] = 0
			
		def adaptDeltaPos(self):
			"""
			adapt the deltaPos to a given number of steps 
			"""
			if self.numSteps == 0:
				self.deltaPos = N.array([0.,0.,0.])
				return
			
			#M.getApp().info('adapt DeltaPos: numSteps=' + str(self.numSteps))
			
			dPos = N.asarray(self.stopPos) - N.asarray(self.startPos)
			#M.getApp().info('adapt DeltaPos: dPos=' + str(dPos))
			for sIt in range(3):
				if dPos[sIt] > 0:
					self.deltaPos[sIt] = max( dPos[sIt] / self.numSteps, self.deltaPosMin)
				elif dPos[sIt] < 0:
					self.deltaPos[sIt] = min( dPos[sIt] / self.numSteps, -self.deltaPosMin)
				else:
					self.deltaPos[sIt] = 0
			#M.getApp().info('adapt DeltaPos: ' + str(self.deltaPos))
			self.adaptNumSteps()
			
			
		def adaptConfDeltaBeams(self):
			"""
			adapt the distance between beams in one image in confocal mode
			"""
			
			if self.galvoBPI <= 0:
				self.galvoBPI = 1
			
			dGalvo = self.galvoStop[0] - self.galvoStart[0]
			self.galvoDeltaBeams[0] = dGalvo/self.galvoBPI
						
		def adaptConfImagesPerPlane(self):
			"""
			adapt the images per plane according to a given confocal step size
			and the currently set beams per image
			refine confocal steps size if necessary in order to get a integer 
			number of images per plane
			"""
			
			if self.galvoDeltaSteps[0] == 0 or self.galvoDeltaBeams[0] == 0:
				self.galvoIPP = 1
				self.galvoDeltaSteps[0] = 0
				return
			
			self.galvoIPP = abs(int(round(self.galvoDeltaBeams[0]/self.galvoDeltaSteps[0])))+1
			
			if N.sign(self.galvoDeltaBeams[0]) != N.sign(self.galvoDeltaSteps[0]):
				self.galvoDeltaSteps[0] = -self.galvoDeltaSteps[0]
			
			#integer number of planes realizable with current step size?
			if self.galvoDeltaSteps[0] != self.galvoDeltaBeams[0]/(self.galvoIPP-1):
				self.adaptConfDeltaSteps()
						
		def adaptConfDeltaSteps(self):
			"""
			sometimes it is necessary to adapt the steps size instead of the
			number of images per plane.
			use this function in that case			
			"""
			
			if self.galvoIPP == 1:
				self.galvoDeltaSteps[0] = 0
				return
			
			self.galvoDeltaSteps[0] = self.galvoDeltaBeams[0]/(self.galvoIPP-1)
					
					
#	def __init__(self, settings, cmFluo, cmScat, flir, stage, rotator, wheel, galvoPos,\
#				excLaser, stedLaser, twoPhotLaser, slmHa, holoCtrlHa, slmHo, holoCtrlHo):
	def __init__(self, settings, cmFluo, flir, stage, rotator, wheel, galvoPos,\
				excLaser, stedLaser, twoPhotLaser, slmHa, holoCtrlHa, slmHo, holoCtrlHo):
		
		#initialize super class
		Microscope.__init__(self, cmFluo, stage)
		
		self.settings = settings
		self.cmFluo = cmFluo			#camera manager of camera used for fluorescence detection (currently Orca Flash)
		self.camFluo = cmFluo.camera	#camera used for fluorescence detection (currently Orca Flash)
#		self.cmScat = cmScat			#camera manager of camera used for detection of scattered light (currently PhotonFocus)
#		self.camScat = cmScat.camera	#camera used for detection of scattered light (currently PhotonFocus)
#		self.cmFlir = cmFlir
		self.camFlir = flir

		self.stage = stage
		self.rotator = rotator
		self.wheel = wheel
		
		self.galvoPos = galvoPos
		self.excLaser = excLaser		
		self.stedLaser = stedLaser
		self.twoPhotLaser = twoPhotLaser
#		self.shutter = sht			
		self.slm = slmHa				# SLM object of Hamamatsu device
		self.holoCtrl = holoCtrlHa		# Hologramcontroller for Hamamatsu device
		self.slmHo = slmHo				# SLM object of Holoeye device
		self.holoCtrlHo = holoCtrlHo	# Hologramcontroller for Holoeye device
		
		# sample chamber cleaning stuff
		self.NIDAQSwitchArray = NIDAQmx.DigitalSwitchArray(Settings.NIDAQmx.DigitalSwitchArray.LabB4Yatish)
		
		#config stuff
		self.config = ConfigParser()
		
		#contrlWindow
		self.updateGui = False
		self.controlWindow = None
		
		#initialize Orientation class
		self.mo = MiserbOrientation(stage, settings.gelCylinderRadius)
		
		#hologram parameters - will be initialized at startup by loadConfig()
		self.hpEx 			= HoloPar(self.slm, '491')
		self.hpSted			= HoloPar(self.slm, '560')
		self.hp2P			= HoloPar(self.slmHo, 'TwoP')
		
		#grating period used for fast blocking of illumination beams by SLM
		self.hpBlockPx			= 800
		self.hpBlockPy			= -10
		self.hpBlockType		= 'grating'
		
		#grating period used for fast blocking of 2P laser beam by SLM
		self.hp2PBlockPx			= 1920
		self.hp2PBlockPy			= -20
		self.hp2PBlockType		= 'grating'
		
		self.hpExSlmBlocked 	= False
		self.hpStedSlmBlocked 	= False
		self.hp2PSlmBlocked 	= False
		
		self.hpExPxOld 			= 0
		self.hpExPyOld			= 0
		self.hpExTypeOld		= 0
		self.hpStedPxOld 		= 0
		self.hpStedPyOld 		= 0
		self.hpStedTypeOld		= 0
		
		#data array to be directly passed to the slm object when blocking
		#faster than creating the block hologram new, every time!
		self.blockStedData = None
		self.blockExData = None
		self.block2PData = None
		self.originalStedData = None
		self.originalExData = None
		self.original2PData = None
		
		
		#variables for autoAlignment procedures
		self.stopAutoAlign = False
		
		self.autoAlignXZPar = {	"avgFrames":3, \
								"avgForMapping":2, \
								"maxIterations":20, \
								"intThresh":0.7,\
								"alignmentRunning":False,\
								"getTCRunning":False,\
								"deltaPyMappingRatio":0.1,\
								"oldPy":None, \
								"frame":None,\
								"slope2P":None,\
								"slopeSted":None,\
								"slopeEx":None,\
								"centSted":None,\
								"centEx":None,\
								"x02P":None,\
								"x0Sted":None,\
								"x0Ex":None,\
								"mappingSted":None,\
								"mappingEx":None,\
								"figList":[],\
								"figIt":0,\
								"thrPool":None,\
								"asyncRes":None	}
		
		self.autoAlignRingPar = {"ringAvgFrames":20,\
								"ringThreshold":0.2,\
								"figList1":[],\
								"figIt1":0,\
								"thrPool1":None,\
								"asyncRes1":None,\
								"figList2":[],\
								"figIt2":0,\
								"thrPool2":None,\
								"asyncRes2":None}		
		
		self.autoAlignYZPar = {	"avgFrames":3, \
								"avgForMapping":1, \
								"maxIterations":10, \
								"dz":4, \
								"contrastThresh":0.5,\
								"fMin":1/40.,\
								"fMax":1/20.,\
								"alignmentRunning":False,\
								"getTCRunning":False,\
								"deltaPxMappingRatio":0.1,\
								"oldPx":None, \
								"oldCenter":None, \
								"yScanRange":1.5,\
								"yCentArray":None,\
								"yImgStack":None,\
								"yContrastProj":None,\
								"slope2P":None,\
								"slopeSted":None,\
								"slopeEx":None,\
								"centSted":None,\
								"centEx":None,\
								"y02P":None,\
								"y0Sted":None,\
								"y0Ex":None,\
								"mappingSted":None,\
								"mappingEx":None,\
								"figList":[],\
								"figIt":0,\
								"thrPool":None,\
								"asyncRes":None	}
		
		#scat. camera ellipse fitting parameters
#		self.csBFPEllEx = EllipseFitAlignment(self.cmScat, 0.5, 'cmScatEllEx')
#		self.csBFPEllEx.ellColor = (0,0,0.75)
#		
#		self.csBFPEllSTED = EllipseFitAlignment(self.cmScat, 0.5, 'cmScatEllSTED')
#		self.csBFPEllSTED.ellColor = (1,0,0)
#		
#		self.csBFP = EllipseFitAlignment(self.cmScat, 0.2, 'cmScatBFP')
#		self.csBFP.fillHoles = True
#		self.csBFP.keepDrawing = True
#		self.csBFP.ellColor = (0.75,0,1)
				

		#set up measurement parameters
		self.mp = self.MeasPar()
		self.mp.deltaPosMin = self.stage.settings.deltaPosMin
		
		#hologram controller (Hamamatsu) for measurement
		self.measHoloCtrl = HologramController(self.slm.slmWindow)
		self.measHoloCtrl.checkWinUpdateByEvent = False
		self.measHoloCtrl.controlWindow = self.controlWindow
		self.measHoloCtrl.updateGUI = True
		
		#hologram controller (Holoeye) for measurement
		self.measHoloCtrlHo = HologramController(self.slmHo.slmWindow)
		self.measHoloCtrlHo.checkWinUpdateByEvent = False
		self.measHoloCtrlHo.controlWindow = self.controlWindow
		self.measHoloCtrlHo.updateGUI = True
		

		self.wheel.setPosition(self.mp.fluoPos)
		
		
		
		#load old configuration file
		self.loadConfig()
		
		#compute block holograms
		self._computeBlockDataArrays()
		
		#register exit functions
		M.getApp().atExit(self.close)
		
		
		

	#----------------- Config Stuff -----------------#
	
	def close(self):
		
		#reset holograms to their 'unblocked' state
		"""
		if self.hpStedSlmBlocked:
			self.hpSted.type		= self.hpStedTypeOld
			self.hpSted.px			= self.hpStedPxOld
			self.hpSted.py			= self.hpStedPyOld
			self.hpStedSlmBlocked 	= False
			
		if self.hpExSlmBlocked:
			self.hpEx.type			= self.hpExTypeOld
			self.hpEx.px			= self.hpExPxOld
			self.hpEx.py			= self.hpExPyOld
			self.hpExSlmBlocked 	= False 
		"""
		
		self.saveConfig()
		
	def saveConfig(self):
		"""Saves user-specific configurations to a MicroscopyPython.cfg file."""
		
		config = self.config
		
		if not config.has_section('STED-2P MISERB'):
			config.add_section('STED-2P MISERB')
		
		config.set('STED-2P MISERB', 'hpEx.Type', str(self.hpEx.type))
		config.set('STED-2P MISERB', 'hpEx.centerX', str(self.hpEx.center[0]))
		config.set('STED-2P MISERB', 'hpEx.centerY', str(self.hpEx.center[1]))
		config.set('STED-2P MISERB', 'hpEx.px', str(self.hpEx.px))
		config.set('STED-2P MISERB', 'hpEx.py', str(self.hpEx.py))
		config.set('STED-2P MISERB', 'hpEx.pAx', str(self.hpEx.pAx))
		#config.set('STED-2P MISERB', 'hpEx.NAex', str(self.hpEx.NAex))
		config.set('STED-2P MISERB', 'hpEx.rI', str(self.hpEx.rI))
		config.set('STED-2P MISERB', 'hpEx.rO', str(self.hpEx.rO))
		config.set('STED-2P MISERB', 'hpEx.rLP', str(self.hpEx.rLP))
		config.set('STED-2P MISERB', 'hpEx.phase', str(self.hpEx.phase))
		config.set('STED-2P MISERB', 'hpEx.rLens', str(self.hpEx.rLens))
		config.set('STED-2P MISERB', 'hpEx.rMask', str(self.hpEx.rMask))	
		config.set('STED-2P MISERB', 'hpEx.offset', str(self.hpEx.offset))
		config.set('STED-2P MISERB', 'hpEx.charge', str(self.hpEx.charge))
		config.set('STED-2P MISERB', 'hpEx.gaussFilter', str(self.hpEx.gaussFilter))
		config.set('STED-2P MISERB', 'hpEx.zCentre', str(self.hpEx.zCentre))
		config.set('STED-2P MISERB', 'hpEx.zLength', str(self.hpEx.zLength))
		
		config.set('STED-2P MISERB', 'hpSted.Type', str(self.hpSted.type))
		config.set('STED-2P MISERB', 'hpSted.centerX', str(self.hpSted.center[0]))
		config.set('STED-2P MISERB', 'hpSted.centerY', str(self.hpSted.center[1]))
		config.set('STED-2P MISERB', 'hpSted.px', str(self.hpSted.px))
		config.set('STED-2P MISERB', 'hpSted.py', str(self.hpSted.py))
		config.set('STED-2P MISERB', 'hpSted.pAx', str(self.hpSted.pAx))
		config.set('STED-2P MISERB', 'hpSted.alpha', str(self.hpSted.alpha))
		config.set('STED-2P MISERB', 'hpSted.rI', str(self.hpSted.rI))
		config.set('STED-2P MISERB', 'hpSted.rO', str(self.hpSted.rO))
		config.set('STED-2P MISERB', 'hpSted.rLP', str(self.hpSted.rLP))
		config.set('STED-2P MISERB', 'hpSted.phase', str(self.hpSted.phase))
		config.set('STED-2P MISERB', 'hpSted.rLens', str(self.hpSted.rLens))
		config.set('STED-2P MISERB', 'hpSted.rMask', str(self.hpSted.rMask))	
		config.set('STED-2P MISERB', 'hpSted.offset', str(self.hpSted.offset))
		config.set('STED-2P MISERB', 'hpSted.charge', str(self.hpSted.charge))
		
		config.set('STED-2P MISERB', 'hp2P.Type', str(self.hp2P.type))
		config.set('STED-2P MISERB', 'hp2P.centerX', str(self.hp2P.center[0]))
		config.set('STED-2P MISERB', 'hp2P.centerY', str(self.hp2P.center[1]))
		config.set('STED-2P MISERB', 'hp2P.px', str(self.hp2P.px))
		config.set('STED-2P MISERB', 'hp2P.py', str(self.hp2P.py))
		config.set('STED-2P MISERB', 'hp2P.pAx', str(self.hp2P.pAx))
		config.set('STED-2P MISERB', 'hp2P.rI', str(self.hp2P.rI))
		config.set('STED-2P MISERB', 'hp2P.rO', str(self.hp2P.rO))
		config.set('STED-2P MISERB', 'hp2P.rLP', str(self.hp2P.rLP))
		config.set('STED-2P MISERB', 'hp2P.phase', str(self.hp2P.phase))
		config.set('STED-2P MISERB', 'hp2P.rLens', str(self.hp2P.rLens))
		config.set('STED-2P MISERB', 'hp2P.rMask', str(self.hp2P.rMask))	
		config.set('STED-2P MISERB', 'hp2P.offset', str(self.hp2P.offset))
		config.set('STED-2P MISERB', 'hp2P.charge', str(self.hp2P.charge))
		
		with open(self.getConfigFile(), 'wb') as configfile:
			self.config.write(configfile)
				
	def loadConfig(self):
		"""Loads user-specific configurations from MicroscopyPython.cfg file."""
		
		config = self.config
		config.read(self.getConfigFile())
		
		self.hpEx.type = config.get('STED-2P MISERB', 'hpEx.Type')
		self.hpEx.center[0] = float(config.get('STED-2P MISERB', 'hpEx.centerX'))
		self.hpEx.center[1] = float(config.get('STED-2P MISERB', 'hpEx.centerY'))
		self.hpEx.px = float(config.get('STED-2P MISERB', 'hpEx.px'))
		self.hpEx.py = float(config.get('STED-2P MISERB', 'hpEx.py'))
		self.hpEx.pAx = float(config.get('STED-2P MISERB', 'hpEx.pAx'))
		self.hpEx.rI = int(config.get('STED-2P MISERB', 'hpEx.rI'))
		self.hpEx.rO = int(config.get('STED-2P MISERB', 'hpEx.rO'))
		self.hpEx.rLP = int(config.get('STED-2P MISERB', 'hpEx.rLP'))
		self.hpEx.phase = float(config.get('STED-2P MISERB', 'hpEx.phase'))
		self.hpEx.rLens = int(config.get('STED-2P MISERB', 'hpEx.rLens'))
		self.hpEx.rMask = int(config.get('STED-2P MISERB', 'hpEx.rMask'))		
		self.hpEx.offset = float(config.get('STED-2P MISERB', 'hpEx.offset'))
		self.hpEx.charge = int(config.get('STED-2P MISERB', 'hpEx.charge'))
		self.hpEx.gaussFilter = float(config.get('STED-2P MISERB', 'hpEx.gaussFilter'))
		self.hpEx.zCentre = float(config.get('STED-2P MISERB', 'hpEx.zCentre'))
		self.hpEx.zLength = float(config.get('STED-2P MISERB', 'hpEx.zLength'))
		
		self.hpSted.type = config.get('STED-2P MISERB', 'hpSted.Type')
		self.hpSted.center[0] = float(config.get('STED-2P MISERB', 'hpSted.centerX'))
		self.hpSted.center[1] = float(config.get('STED-2P MISERB', 'hpSted.centerY'))
		self.hpSted.px = float(config.get('STED-2P MISERB', 'hpSted.px'))
		self.hpSted.py = float(config.get('STED-2P MISERB', 'hpSted.py'))
		self.hpSted.pAx = float(config.get('STED-2P MISERB', 'hpSted.pAx'))
		self.hpSted.alpha = float(config.get('STED-2P MISERB', 'hpSted.alpha'))
		self.hpSted.rI = int(config.get('STED-2P MISERB', 'hpSted.rI'))
		self.hpSted.rO = int(config.get('STED-2P MISERB', 'hpSted.rO'))
		self.hpSted.rLP = int(config.get('STED-2P MISERB', 'hpSted.rLP'))
		self.hpSted.phase = float(config.get('STED-2P MISERB', 'hpSted.phase'))
		self.hpSted.rLens = int(config.get('STED-2P MISERB', 'hpSted.rLens'))
		self.hpSted.rMask = int(config.get('STED-2P MISERB', 'hpSted.rMask'))
		self.hpSted.offset = float(config.get('STED-2P MISERB', 'hpSted.offset'))
		self.hpSted.charge = int(config.get('STED-2P MISERB', 'hpSted.charge'))
		
		self.hp2P.type = config.get('STED-2P MISERB', 'hp2P.Type')
		self.hp2P.center[0] = float(config.get('STED-2P MISERB', 'hp2P.centerX'))
		self.hp2P.center[1] = float(config.get('STED-2P MISERB', 'hp2P.centerY'))
		self.hp2P.px = float(config.get('STED-2P MISERB', 'hp2P.px'))
		self.hp2P.py = float(config.get('STED-2P MISERB', 'hp2P.py'))
		self.hp2P.pAx = float(config.get('STED-2P MISERB', 'hp2P.pAx'))
		self.hp2P.rI = int(config.get('STED-2P MISERB', 'hp2P.rI'))
		self.hp2P.rO = int(config.get('STED-2P MISERB', 'hp2P.rO'))
		self.hp2P.rLP = int(config.get('STED-2P MISERB', 'hp2P.rLP'))
		self.hp2P.phase = float(config.get('STED-2P MISERB', 'hp2P.phase'))
		self.hp2P.rLens = int(config.get('STED-2P MISERB', 'hp2P.rLens'))
		self.hp2P.rMask = int(config.get('STED-2P MISERB', 'hp2P.rMask'))		
		self.hp2P.offset = float(config.get('STED-2P MISERB', 'hp2P.offset'))
		self.hp2P.charge = int(config.get('STED-2P MISERB', 'hp2P.charge'))
		
		self.updateControlWindow()
		
	def getConfigFile(self):
		if sys.platform=='win32':
			path =  os.path.join(os.environ['APPDATA'], \
				'MicroscopyPython\\MicroscopyPythonS2PM.cfg')
		else:
			path = os.environ['HOME'] + '/.MicroscopyPythonPreferencesSM'
		folder = os.path.dirname(path)
		if not os.path.exists(folder):
			os.makedirs(folder)
		return path 
		
	
	#----------------- Laser Controls -----------------#
	
	def setLaserOpen(self, laser, state):
		if laser.lower() == "sted":
			if state:
				self.stedLaser.open()
			else:
				self.stedLaser.close()
		elif laser.lower() == "ex":
			if state:
				self.excLaser.open()
			else:
				self.excLaser.close()
		self.updateControlWindow('Laser')
		
		
	def setLaserOn(self, laser, state):
		if laser.lower() == "sted":
			if state:
				self.stedLaser.setLaserOnWaitForCurrent()
			else:
				self.stedLaser.setLaserOffWaitForCurrent()
			
		elif laser.lower() == "ex":
			#self.excLaser.powerReachedEvent.clear()
			if state:
				self.excLaser.setLaserOnWaitForPower()
			else:
				self.excLaser.setLaserOffWaitForPower()
			#self.excLaser.powerReachedEvent.wait()
		self.updateControlWindow('Laser')	
	
	def setLaserPower(self, laser, value):
		if laser.lower() == "sted":
			self.stedLaser.setLaserCurrent(value)
		elif laser.lower() == "ex":
			self.excLaser.setLaserPower(value)
		self.updateControlWindow('Laser')	
	
	def setLaserLineExclusive(self, laser, blockBySLM=True):
		"""set one laser line, turn the other off
		"""
		
		if blockBySLM:
			if laser.lower() == "sted":
				self.setBlockLaserBySLM(True, False)
			elif laser.lower() == "ex":
				self.setBlockLaserBySLM(False, True)
			else:
				M.Core.error("Choose a valid laser line")
				return
			self.updateControlWindow('HoloPars')
		else:
			if laser.lower() == "sted":
				self.excLaser.setLaserOffWaitForPower()
				self.stedLaser.setLaserOnWaitForCurrent()
			elif laser.lower() == "ex":
				self.excLaser.setLaserOnWaitForPower()
				self.stedLaser.setLaserOffWaitForCurrent()
			else:
				M.Core.error("Choose a valid laser line")
				return
		
		#self.updateControlWindow('Laser')
			
	
	#----------------- Auto Alignment XZ -----------------#
	def setAutoAlignPar(self, plane, par, value):
		"""
		set a autoAlignmentParameter parameter for a given plane
		
		@param plane: 	plane the alignment parameter should be applied for ('xz' or 'yz')
		@type plane:	string
		
		@param par:		parameter to be set. must be contained in the dictionaries
						self.autoAlignXZPar or autoAlignYZPar
		@type par:		string
		
		@param value:	value to set the parameter to
		@type value:	string, int or float 
		"""
		if plane.lower() == "xz":
			if self.autoAlignXZPar.has_key(par): 
				self.autoAlignXZPar[par] = value
			else:
				M.application.info("AutoAlignment for '" + plane.upper() + \
						"'-plane: parameter '" + par + "' not known")
		elif plane.lower() == "yz":
			if self.autoAlignYZPar.has_key(par): 
				self.autoAlignYZPar[par] = value
			else:
				M.application.info("AutoAlignment for '" + plane.upper() + \
						"'-plane: parameter '" + par + "' not known")
		elif plane.lower() == "bfp":
			if self.autoAlignRingPar.has_key(par): 
				self.autoAlignRingPar[par] = value
			else:
				M.application.info("AutoAlignment for '" + plane.upper() + \
						"'-ring: parameter '" + par + "' not known")
		else:
			M.application.info("AutoAlignment: plane '" + plane.upper() + "' not known.")
	
		self.updateControlWindow('AutoAlign')
	
	
	def autoAlignXZTilt(self, laser, showPlots=True):
		"""
		wrapper calling the _autoAlignXZTilt in an own thread and preparing the
		plotting of the results
		""" 
		
		#it's important to create the figures we will plot to in the main thread if they
		#are to survive the worker thread.
		if showPlots:
			
			self.autoAlignXZPar["figList"] = []
			self.autoAlignXZPar["figIt"] = 0
			
			for _ in range(4):
				self.autoAlignXZPar["figList"].append(plt.figure())
				
		self.autoAlignXZPar["thrPool"] = pool = ThreadPool(processes=1)
		self.autoAlignXZPar["asyncRes"] = pool.apply_async(self._autoAlignXZTilt, \
							(laser, showPlots), callback=self._cbAutoAlignXZDone) # run function and don't wait for return

	def saveAlignedRing(self):
		"""
		wrapper calling the _saveAlignedRing in an own thread and preparing the
		plotting of the results
		""" 
		
		#it's important to create the figures we will plot to in the main thread if they
		#are to survive the worker thread.
			
		self.autoAlignRingPar["figList1"] = []
		self.autoAlignRingPar["figIt1"] = 0
		self.autoAlignRingPar["figList1"].append(plt.figure())
				
		self.autoAlignRingPar["thrPool1"] = pool = ThreadPool(processes=1)
		self.autoAlignRingPar["asyncRes1"] = pool.apply_async(self._saveAlignedRing, callback=self._cbSaveAlignedRingDone) # run function and don't wait for return		
	
	def _saveAlignedRing(self):
		'''
		To save the initial ring which is well aligned at the beginning of an experiment
		Also, fits an ellipse to that ring and finds out the centre coordinates
		'''

		self.camFlir.setTriggerMode('software')
		self.camPtr=self.camFlir.getCamPointer()
		self.node_softwaretrigger_cmd = self.camFlir.grabImageOnTrigger()	
		images = []
		for _ in range(self.autoAlignRingPar["ringAvgFrames"]):
			self.node_softwaretrigger_cmd.Execute()
			frame = self.camPtr.GetNextImage(1000)
			# get current frame
			images.append(frame.GetNDArray())
			frame.Release()
		
		self.mp.alignedRing = N.asarray(images).mean(0)
		flatfieldCorrected_alignedRing = flatfieldCorrection(self.mp.alignedRing, 80)
		frameMask = flatfieldCorrected_alignedRing > self.autoAlignRingPar["ringThreshold"] * N.max(flatfieldCorrected_alignedRing)
		ptList = N.where(frameMask != 0)
		
		[z, a, b, alpha] = fitEllipse.fitellipse(ptList, 'linear', constraint = 'circle')
#		[z, a, b, alpha] = fitEllipse.fitellipse(ptList, 'linear')
		
		self.mp.ellipseFitX,self.mp.ellipseFitY = fitEllipse.calcEllipse(z,a,b,alpha,Nb=50)
		
		self.mp.alignedRingCenter = z
		
#		if showPlots:
		currFig = self.autoAlignRingPar["figList1"][self.autoAlignRingPar["figIt1"]]
		currFig.set_label('Aligned Ring')
		self.autoAlignRingPar["figIt1"] =self.autoAlignRingPar["figIt1"] + 1 
		
		plt.figure(currFig.number)
		plt.imshow(frameMask)
		plt.plot(self.mp.ellipseFitY, self.mp.ellipseFitX, 'y')
		plt.xlim(0,self.mp.alignedRing.shape[0])
		plt.ylim(0,self.mp.alignedRing.shape[1])
		plt.title('z = ' + str("%0.2f" %z[0])+ ', ' + str("%0.2f" %z[1]))
		plt.xlabel('k_y (px)'); plt.ylabel('k_x (px)')
		plt.draw()

#		plt.figure(currFig.number)
#		currFig.set_size_inches(8,6,forward=True)
#		ax = currFig.add_subplot(111)
#		ax.imshow(frameMask)
#		info('frameMask shape: ' + str(frameMask.shape()))
#		ax.plot(self.mp.ellipseFitY, self.mp.ellipseFitX, 'y')
#		ax.set_title('z = ' + str("%0.2f" %z[0])+ ', ' + str("%0.2f" %z[1]))
#		plt.xlim(0,self.mp.alignedRing.shape[0])
#		plt.ylim(0,self.mp.alignedRing.shape[1])
#		plt.xlabel('k_y (px)'); plt.ylabel('k_x (px)')
#		plt.draw()
			
	def _cbSaveAlignedRingDone(self,results):
		pass
	
	def alignRing(self):
		"""
		wrapper calling the _saveAlignedRing in an own thread and preparing the
		plotting of the results
		""" 
		
		#it's important to create the figures we will plot to in the main thread if they
		#are to survive the worker thread.
			
		self.autoAlignRingPar["figList2"] = []
		self.autoAlignRingPar["figIt2"] = 0
		for _ in range(2):
			self.autoAlignRingPar["figList2"].append(plt.figure())
				
		self.autoAlignRingPar["thrPool2"] = pool = ThreadPool(processes=1)
		self.autoAlignRingPar["asyncRes2"] = pool.apply_async(self._alignRing, callback=self._cb_alignRingDone) # run function and don't wait for return		
	
	def _alignRing(self):
		'''
		To capture unaligned ring during experiment and then compare the center coordinates with the initial aligned ring
		'''
		
		self.camFlir.setTriggerMode('software')
		self.camPtr=self.camFlir.getCamPointer()
		self.node_softwaretrigger_cmd = self.camFlir.grabImageOnTrigger()
			
		images = []
		for _ in range(self.autoAlignRingPar["ringAvgFrames"]):
			self.node_softwaretrigger_cmd.Execute()
			frame = self.camPtr.GetNextImage(1000)
			# get current frame
			images.append(frame.GetNDArray())
			frame.Release()
		
		unalignedRing = N.asarray(images).mean(0)
		flatfieldCorrected_unalignedRing = flatfieldCorrection(unalignedRing, 80)
		frameMask = flatfieldCorrected_unalignedRing > self.autoAlignRingPar["ringThreshold"] * N.max(flatfieldCorrected_unalignedRing)
		ptList = N.where(frameMask != 0)
		
		[z, a, b, alpha] = fitEllipse.fitellipse(ptList, 'linear', constraint = 'circle')
		
		X,Y = fitEllipse.calcEllipse(z,a,b,alpha,Nb=50)		

		currFig = self.autoAlignRingPar["figList2"][self.autoAlignRingPar["figIt2"]]
		currFig.set_label('Displaced Ring')
		self.autoAlignRingPar["figIt2"] =self.autoAlignRingPar["figIt2"] + 1 
		
		plt.figure(currFig.number)
		plt.imshow(flatfieldCorrected_unalignedRing, cmap='hot')
		plt.plot(Y, X, 'w')
		plt.xlim(0,unalignedRing.shape[0])
		plt.ylim(0,unalignedRing.shape[1])
		plt.title('z = ' + str("%0.2f" %z[0])+ ', ' + str("%0.2f" %z[1]))
		plt.xlabel('k_y (px)'); plt.ylabel('k_x (px)')
		plt.draw()
		
		currFig = self.autoAlignRingPar["figList2"][self.autoAlignRingPar["figIt2"]]
		currFig.set_label('Aligned Ring')
		self.autoAlignRingPar["figIt2"] =self.autoAlignRingPar["figIt2"] + 1 
		
		plt.figure(currFig.number)
		plt.imshow(frameMask)
		plt.plot(self.mp.ellipseFitY, self.mp.ellipseFitX, 'wo-')
		plt.plot(Y, X, 'r')
		plt.xlim(0,unalignedRing.shape[0])
		plt.ylim(0,unalignedRing.shape[1])
		plt.title('$\delta z = $' + str("%0.3f" %(z[0]-self.mp.alignedRingCenter[0])) + ', ' + str("%0.3f" %(z[1]-self.mp.alignedRingCenter[1])))
		plt.xlabel('k_y (px)'); plt.ylabel('k_x (px)')
		plt.draw()

#		plt.figure(currFig.number)
#		currFig.set_size_inches(8,6,forward=True)
#		ax = currFig.add_subplot(111)
#		ax.imshow(frameMask)
#		info('frameMask shape: ' + str(frameMask.shape()))
#		ax.plot(self.mp.ellipseFitY, self.mp.ellipseFitX, 'y')
#		ax.set_title('z = ' + str("%0.2f" %z[0])+ ', ' + str("%0.2f" %z[1]))
#		plt.xlim(0,self.mp.alignedRing.shape[0])
#		plt.ylim(0,self.mp.alignedRing.shape[1])
#		plt.xlabel('k_y (px)'); plt.ylabel('k_x (px)')
#		plt.draw()
			
	def _cb_alignRingDone(self,results):
		pass
		
	def _cbAutoAlignXZDone(self,results):
		self.autoAlignXZPar["alignmentRunning"] = False
		self.autoAlignXZPar["getTCRunning"] = False
		self.updateControlWindow('AutoAlign')
	
	
	def _restoreAutoAlignXZ(self, laser):
		if self.autoAlignXZPar["oldPy"] is not None:
			if laser.lower() == "sted":
				self.hpSted.py = self.autoAlignXZPar["oldPy"]
				self.hpSted.genHolo()
				self.slm.updateSLM()
			elif laser.lower() == "ex":
				self.hpEx.py = self.autoAlignXZPar["oldPy"]
				self.hpEx.genHolo()
				self.slm.updateSLM()
			self.updateControlWindow('HoloPars')
		self.autoAlignXZPar["oldPy"] = None
		self.stopAutoAlign = False
		M.getApp().info("Alignment Aborted")
		self._cbAutoAlignXZDone(None)
			
	
	def _autoAlignXZTilt(self, laser, showPlots=True):
		"""
		procedure for auto alignment of beam in xz-plane
		best done in fluorescein or any medium that produces a proper beam
		profile
		
		@param laser:	String denoting which laser to align. "sted" or "ex"
		@type laser: 	String
		
		@param showPlots: Plot some results or not?
		@type showPlots:	boolean
		"""
		
		try:
			
			self.autoAlignXZPar["alignmentRunning"] = True
			self.updateControlWindow('AutoAlign')
			
			#set one laser line, turn the other off
			self.setLaserLineExclusive(laser)
			
			
			
			#store current value of py and generate alignment hologram
			if laser.lower() == "sted":
				self.autoAlignXZPar["oldPy"] = self.hpSted.py
			elif laser.lower() == "ex":
				self.autoAlignXZPar["oldPy"] = self.hpEx.py
			
			#Get tilt in xz plane
			res = self._autoAlignXZGetTiltAndCent(laser,showPlots)
			if res is None or self.stopAutoAlign:
				M.application.warning("Error in determining XZ tilt. Abort!")
				self.stopAutoAlign = False
				return		
			
			slope = res[0]
			
			#check whether refinement needs to be performed based on length of current
			#frame, no further action needs to be taken if the misalignment is less
			#then 1 pixel over the length of the current frame
			dz = self.camFluo.frame.shape[1]
			dx = slope*dz
			
			#Get Mapping if refinement necessary
			if abs(dx) >= 1:
				if laser.lower() == "sted" or laser.lower() == "ex": 
					if self._autoAlignXZGetMapping(laser) is None or self.stopAutoAlign:
						M.application.warning("Error determining the XZ Mapping. Return.")
						self._restoreAutoAlignXZ(laser)
						return
				else:
					M.application.warning("Choose a valid laser line")
					return
			
			#Start refinement loop
			it = 1
			while abs(dx) >= 1 and it <= self.autoAlignXZPar["maxIterations"] :
				M.application.info("!!Beam misaligned. dx=%.2f px over dz=%.3g px!!" % (dx,dz))
				
				#Perform refinement on correction hologram
				if laser.lower() == "sted":
					self.hpSted.py -= slope*self.autoAlignXZPar["mappingSted"]
					self.hpSted.genHolo()
					self.slm.updateSLM()
				elif laser.lower() == "ex":
					self.hpEx.py -= slope*self.autoAlignXZPar["mappingEx"]
					self.hpEx.genHolo()
					self.slm.updateSLM()
				sleep(0.2)
				
				#Get tilt in xz plane
				res = self._autoAlignXZGetTiltAndCent(laser, False)
				if res is None or self.stopAutoAlign:
					M.application.warning("Error in determining XZ tilt. Abort!")
					self._restoreAutoAlignXZ(laser)
					return
				slope = res[0]
				
				dx = slope*dz
				it += 1
			
			if it <= self.autoAlignXZPar["maxIterations"]:
				self._autoAlignXZGetTiltAndCent(laser, showPlots)
				self.autoAlignXZPar["oldPy"] = None
				M.application.info("Beam aligned in xz-plane in %g iterations. dx=%.2f px over dz=%.3g px" % (it-1,dx,dz))
			else:
				self._restoreAutoAlignXZ(laser)
				M.application.warning("!! Beam alignment in xz plane unsuccessful in %g iterations !!" % self.autoAlignXZPar["maxIterations"])
			
			self.stopAutoAlign = False
			self.updateControlWindow('HoloPars')
			
		except:
			M.Core.logError()
	
	
	def autoAlignXZGetTiltAndCent(self, laser, showPlots=True):
		"""
		wrapper calling the _autoAlignXZGetTiltAndCent in an own thread and preparing the
		plotting of the results
		""" 
		
		#it's important to create the figures we will plot to in the main thread if they
		#are to survive the worker thread.
		if showPlots:
			
			self.autoAlignXZPar["figList"] = []
			self.autoAlignXZPar["figIt"] = 0
			
			for _ in range(2):
				fig = plt.figure()
				self.autoAlignXZPar["figList"].append(fig)
				
		self.autoAlignXZPar["thrPool"] = pool = ThreadPool(processes=1)
		self.autoAlignXZPar["asyncRes"] = pool.apply_async(self._autoAlignXZGetTiltAndCent, \
							(laser, showPlots), callback=self._cbAutoAlignXZDone) # run function and don't wait for return	
			
			
	def _autoAlignXZGetTiltAndCent(self, laser, showPlots=True, supervision=False):
		"""
		Get the tilt and the x-coordinate of the center of the beam in the xz plane
		from an image averaged over self.autoAlignAvgFramesPerImage frames.
		
		The x-coordinate of the center of the beam is detremined by extracting the
		maximum position over z and averaging. This is of course only valid if
		the tilt of the beam is negligible. 
		
		@param laser:	String denoting which laser to align. "sted" or "ex"
		@type laser: 	String
		"""
		
		try:
				
			self.autoAlignXZPar["getTCRunning"] = True
			self.updateControlWindow('AutoAlign')
			
			images = []
			# get current frame
			images.append(self.cmFluo.frame)
			for _ in range(self.autoAlignXZPar["avgFrames"]-1):
				sleep(1.5*self.camFluo.expTime)
				images.append(self.cmFluo.frame)
				if self.stopAutoAlign:
					if not self.autoAlignXZPar["alignmentRunning"]:
						self._restoreAutoAlignXZ(laser)
					return
			#img = N.asarray(images).mean(0)
			img = N.asarray(images).min(0)
			
			
			#find the largest connected region around the maximum, after thresholding
			imgThresh = img > self.autoAlignXZPar["intThresh"]*img.max()
			imgLabels = ndimage.label(imgThresh)
			imgObjects = ndimage.find_objects(imgLabels[0])
			maxInd = N.argmax(ndimage.maximum(img, imgLabels[0], index=range(1,imgLabels[1]+1)))
			
			slice_x, slice_y = imgObjects[maxInd]
			roi = img[slice_x,slice_y]
			
			#center of the beam
			xCent = img[:,slice_y].argmax(axis=0).mean()
			
			if showPlots:
				currFig = self.autoAlignXZPar["figList"][self.autoAlignXZPar["figIt"]]
				currFig.set_label('XZ Image+Center')			
				self.autoAlignXZPar["figIt"] =self.autoAlignXZPar["figIt"] + 1 
				plt.figure(currFig.number)
				currFig.set_size_inches(8,6,forward=True)
				ax = currFig.add_subplot(111)
				ax.plot(xCent*N.ones(img.shape[1]),'k', linewidth=2)
				ax.axvline(slice_y.start,0,img.shape[0],color='k')
				ax.axvline(slice_y.stop,0,img.shape[0],color='k')
				im = ax.imshow(img)
				ax.set_title("Image + x-Center")
				plt.xlabel('z (px)'); plt.ylabel('x (px)')
				#draw colobar manually
				currFig.subplots_adjust(right=0.8)
				cbar_ax = currFig.add_axes([0.85, 0.1, 0.05, 0.8])
				currFig.colorbar(im, cax=cbar_ax)
				plt.draw()
				
			
			if self.stopAutoAlign:
				if not self.autoAlignXZPar["alignmentRunning"]:
						self._restoreAutoAlignXZ(laser)
				return
			
			#extract position of maxima in roi
			roimax = roi.argmax(axis=0)
			
			#create linear fit to max positions
			m,b,r,_,stderr=stats.linregress(range(roimax.shape[0]),roimax)		
			
			#xPosition at start of the frame (for comparison between ex and sted)
			x0 = slice_x.start + b - m*slice_y.start
			
			if not supervision: 
				M.application.info('b=' + str(b) + ', m=' + str(m) + ', slice_y.start' + str(slice_y.start))
			
			
			roimaxfit = m*N.array(range(roimax.shape[0]))+b
			roiMaxFitStdFluct = (roimax-roimaxfit).std()
			
			if showPlots:
				currFig = self.autoAlignXZPar["figList"][self.autoAlignXZPar["figIt"]]
				currFig.set_label('XZ Image croped, fitted')
				self.autoAlignXZPar["figIt"] =self.autoAlignXZPar["figIt"] + 1
				
				plt.figure(currFig.number);
				currFig.set_size_inches(8, 3.5, forward=True)
				ax = currFig.add_subplot(111)
				ax.plot(roimax, 'k.')
				ax.plot(roimaxfit,'k',linewidth=2)
				im = ax.imshow(roi, aspect='auto');
				ax.set_title("Image (cropped), with max. pos + fit")
				ax.text(10,0.2*roi.shape[0],"R^2=%.5f\nstderr=%.5f\nmaxFitFluctStd=%.2f"\
					%(r**2,stderr,roiMaxFitStdFluct),backgroundcolor='w')
				plt.xlabel('z (px)'); plt.ylabel('x (px)')
				#draw colobar manually
				currFig.subplots_adjust(right=0.8)
				cbar_ax = currFig.add_axes([0.85, 0.1, 0.05, 0.8])
				currFig.colorbar(im, cax=cbar_ax)
				plt.draw()
			
			#use the standard deviation of the fluctuation of the maxima found inside the roi
			#from the fit as a measure for the validity
			if roiMaxFitStdFluct > 5:
				M.application.warning("Std. Dev. of the fluctuation of the max. positions around the fit too high: %.3g > 5 px. Refine intensity threshold." % (roiMaxFitStdFluct))
			
			#set results
			self.autoAlignXZPar["frame"] = img
			if laser.lower() == "sted":
				self.autoAlignXZPar["slopeSted"] = m
				self.autoAlignXZPar["centSted"] = xCent
				self.autoAlignXZPar["x0Sted"] = x0
			elif laser.lower() == "ex":
				self.autoAlignXZPar["slopeEx"] = m
				self.autoAlignXZPar["centEx"] = xCent
				self.autoAlignXZPar["x0Ex"] = x0
			elif laser.lower() == "2p":
				self.autoAlignXZPar["slope2P"] = m
				self.autoAlignXZPar["cent2P"] = xCent
				self.autoAlignXZPar["x02P"] = x0
			
			self.updateControlWindow('AutoAlign')
			# return (m, xCent)
			return (m, x0)
		
		except:
			M.Core.logError()
				

	def _autoAlignXZGetMapping(self, laser):
		"""
		Determine the change of the slope in the xz-plane associated with a
		change in grating period py  (in the hologram function creating a grating
		it is the py period that governs beam deflection ion x-direction!)
		
		@param laser:	String denoting which laser to align. "sted" or "ex"
		@type laser: 	String
		"""
		
		try:
			
			deltaPyRatio = self.autoAlignXZPar["deltaPyMappingRatio"]
			mapping = N.zeros(self.autoAlignXZPar["avgForMapping"])
			
			
			#set one laser line, turn the other off
			self.setLaserLineExclusive(laser)
				
			
			if laser.lower() == "sted":
				
				deltaPy = deltaPyRatio*self.hpSted.py
				
				for rep in range(self.autoAlignXZPar["avgForMapping"]):
									
					self._autoAlignXZGetTiltAndCent(laser, False)
					if self.autoAlignXZPar["slopeSted"] is None or self.stopAutoAlign:
						M.application.warning("Error in determining XZ tilt. Abort!")
						return None
					else:
						m1 = self.autoAlignXZPar["slopeSted"]
					
					self.hpSted.py += deltaPy
					self.hpSted.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					self._autoAlignXZGetTiltAndCent(laser, False)
					if self.autoAlignXZPar["slopeSted"] is None or self.stopAutoAlign:
						M.application.warning("Error in determining XZ tilt. Abort!")
						return None
					else:
						m2 = self.autoAlignXZPar["slopeSted"]
					
					self.hpSted.py -= deltaPy
					self.hpSted.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					mapping[rep] = deltaPy/(m2-m1)
					
				self.autoAlignXZPar["mappingSted"] = mapping.mean()
			
			elif laser.lower() == "ex":
				
				deltaPy = deltaPyRatio*self.hpEx.py
				
				for rep in range(self.autoAlignXZPar["avgForMapping"]):
					
					self._autoAlignXZGetTiltAndCent(laser, False)
					if self.autoAlignXZPar["slopeEx"] is None or self.stopAutoAlign:
						M.application.warning("Error in determining XZ tilt. Abort!")
						return None
					else:
						m1 = self.autoAlignXZPar["slopeEx"]
					
					self.hpEx.py += deltaPy
					self.hpEx.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					self._autoAlignXZGetTiltAndCent(laser, False)
					if self.autoAlignXZPar["slopeEx"] is None or self.stopAutoAlign:
						M.application.warning("Error in determining XZ tilt. Abort!")
						return None
					else:
						m2 = self.autoAlignXZPar["slopeEx"]
					
					self.hpEx.py -= deltaPy
					self.hpEx.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					mapping[rep] = deltaPy/(m2-m1)
					
				self.autoAlignXZPar["mappingEx"] = mapping.mean()
				
			return True
		
		except:
			M.Core.logError()
			
			
	def autoAlignXZAdaptCenters(self):
		"""
		automatically adapt the center of the exc. hologram so that the 
		exc. beam and STED beam overlap in the XZ plane
		
		CAUTION 1: adjust the tilt of both exc. and STED beam first and then the
		center positions  
		
		CAUTION 2: a manual readjustment of the position of exc. beam on the SLM
		might be necessary if the difference is to big.
		A higly assymetric illumination of the hologram might be the consequence
		if not doing so.  
		"""
		
		centXEx = self.autoAlignXZPar["x0Ex"]
		centXSted = self.autoAlignXZPar["x0Sted"]
		
		dxHolo = int( self.camFluo.magnification[0]*(centXEx-centXSted)/\
			self.settings.illMag/self.slm.settings.pixelSize )
		newCent = tuple(N.asarray(self.hpEx.center)-N.array([dxHolo,0]))
		self.setHoloPar('ex', 'center', newCent)
		
		
	
	#----------------- Auto Alignment YZ -----------------#		
	
	def autoAlignYZTilt(self, laser, showPlots=True):
		"""
		wrapper calling the _autoAlignYZTilt in an own thread and preparing the
		plotting of the results
		""" 
		
		#it's important to create the figures we will plot to in the main thread if they
		#are to survive the worker thread.
		if showPlots:
			
			self.autoAlignYZPar["figList"] = []
			self.autoAlignYZPar["figIt"] = 0
			
			for _ in range(4):
				fig = plt.figure()
				self.autoAlignYZPar["figList"].append(fig)
				
		self.autoAlignYZPar["thrPool"] = pool = ThreadPool(processes=1)
		self.autoAlignYZPar["asyncRes"] = pool.apply_async(self._autoAlignYZTilt, \
							(laser, showPlots), callback=self._cbAutoAlignYZDone) # run function and don't wait for return
		
		
	def _cbAutoAlignYZDone(self,results):
		self.autoAlignYZPar["alignmentRunning"] = False
		self.autoAlignYZPar["getTCRunning"] = False
		self.updateControlWindow('AutoAlign')
		
	def _restoreAutoAlignYZ(self, laser):
		self.autoAlignYZPar["oldCenter"]
		if laser.lower() == "sted":
			if self.autoAlignYZPar["oldPx"] is not None:
				self.hpSted.px = self.autoAlignYZPar["oldPx"]
			if self.autoAlignYZPar["oldCenter"] is not None:
				self.hpSted.center = self.autoAlignYZPar["oldCenter"] 	
			self.hpSted.genHolo()
			self.slm.updateSLM()
		elif laser.lower() == "ex":
			if self.autoAlignYZPar["oldPx"] is not None:
				self.hpEx.px = self.autoAlignYZPar["oldPx"]
			if self.autoAlignYZPar["oldCenter"] is not None:
				self.hpEx.center = self.autoAlignYZPar["oldCenter"]
			self.hpEx.genHolo()
			self.slm.updateSLM()
		elif laser.lower() == "2p":
			if self.autoAlignYZPar["oldPx"] is not None:
				self.hp2P.px = self.autoAlignYZPar["oldPx"]
			if self.autoAlignYZPar["oldCenter"] is not None:
				self.hp2P.center = self.autoAlignYZPar["oldCenter"]
			self.hp2P.genHolo()
			self.slmHo.updateSLM()
		self.updateControlWindow('HoloPars')
		self.autoAlignYZPar["oldPx"] = None
		self.autoAlignYZPar["oldCenter"] = None
		self.stopAutoAlign = False
		M.getApp().info("Alignment Aborted")
		self._cbAutoAlignYZDone(None)	
			

	def _autoAlignYZTilt(self, laser, showPlots=True):
		"""
		procedure for auto alignment of beam in yz-plane
		best done in fluorescein or any medium that produces a homogeneous line
		profile
		
		@param laser:	String denoting which laser to align. "sted" or "ex"
		@type laser: 	String
		"""
		
		try:
			
			self.autoAlignYZPar["alignmentRunning"] = True
			self.updateControlWindow('AutoAlign')
			
			#set one laser line, turn the other off
			self.setLaserLineExclusive(laser)
			
			#store current value of px and generate alignment hologram
			if laser.lower() == "sted":
				self.autoAlignYZPar["oldPx"] = self.hpSted.px
			elif laser.lower() == "ex":
				self.autoAlignYZPar["oldPx"] = self.hpEx.px
			
			#Get tilt in xz plane
			res = self._autoAlignYZGetTiltAndCent(laser, showPlots)
			if res is None or self.stopAutoAlign:
				M.Core.error("Error in determining YZ tilt. Abort!")
				return
			slope = res[0]
			
			#check whether refinement needs to be performed based on length of current
			#frame, no further action needs to be taken if the misalignment is less
			#then 1 pixel over the length of the current frame
			dz = self.camFluo.frame.shape[1]
			dy = slope*dz
			
	
			#Get Mapping if refinement necessary
			if abs(dy) >= 1:
				if laser.lower() == "sted" or laser.lower() == "ex":
					if self._autoAlignYZGetMapping(laser) is None or self.stopAutoAlign:
						M.Core.error("Error determining the YZ Mapping. Return.")
						self._restoreAutoAlignYZ(laser)
						return
				else:
					M.Core.error("Choose a valid laser line")
					return
			
			
			#Start refinement loop
			it = 1
			while abs(dy) >= 1 and it <= self.autoAlignYZPar["maxIterations"] :
				M.Core.info("!!Beam misaligned. dy=%.2f px over dz=%.3g px!!" % (dy,dz))
				
				#Perform refinement on correction hologram
				if laser.lower() == "sted":
					self.hpSted.px -= slope*self.autoAlignYZPar["mappingSted"]
					self.hpSted.genHolo()
					self.slm.updateSLM()
				elif laser.lower() == "ex":
					self.hpEx.px -= slope*self.autoAlignYZPar["mappingEx"]
					self.hpEx.genHolo()
					self.slm.updateSLM()
				sleep(0.2)
				
				#Get tilt in xz plane
				res = self._autoAlignYZGetTiltAndCent(laser, False)
				if res is None or self.stopAutoAlign:
					M.Core.error("Error in determining XY tilt. Abort!")
					self._restoreAutoAlignYZ(laser)
					self.updateControlWindow('HoloPars')
					return
				slope = res[0]
				
				dy = slope*dz
				it += 1
			
			if it <= self.autoAlignYZPar["maxIterations"]:
				self._autoAlignYZGetTiltAndCent(laser, showPlots)
				self.autoAlignYZPar["oldPx"] = None
				M.Core.info("Beam aligned in yz-plane in %g iterations. dy=%.2f px over dz=%.3g px" % (it-1,dy,dz))
			else:
				self._restoreAutoAlignYZ(laser)					
				M.Core.error("!! Beam alignment in yz plane unsuccessful in %g iterations !!" % \
									self.autoAlignYZPar["maxIterations"])
			
			self.stopAutoAlign = False
			self.updateControlWindow('HoloPars')
			
		except:
			M.Core.logError()
		
		
	def autoAlignYZGetTiltAndCent(self, laser, showPlots=True, compNewHolos=True):
		"""
		wrapper calling the _autoAlignYZGetTiltAndCent in an own thread and preparing the
		plotting of the results
		""" 
		
		#it's important to create the figures we will plot to in the main thread if they
		#are to survive the worker thread.
		if showPlots:
			
			self.autoAlignYZPar["figList"] = []
			self.autoAlignYZPar["figIt"] = 0
			
			for _ in range(2):
				fig = plt.figure()
				self.autoAlignYZPar["figList"].append(fig)
				
		self.autoAlignYZPar["thrPool"] = pool = ThreadPool(processes=1)
		self.autoAlignYZPar["asyncRes"] = pool.apply_async(self._autoAlignYZGetTiltAndCent, \
							(laser, showPlots, compNewHolos), callback=self._cbAutoAlignYZDone) # run function and don't wait for return	
		

	#----------------- To Dos: Add 2P SLM 01.2019 -----------------#		
	def _autoAlignYZGetTiltAndCent(self, laser, showPlots=True, compNewHolos=True):
		"""	
		Get the tilt and the y-coordinate of the center of the beam in the yz plane
		from a series of images with the beam shifted the y-direction.
		
		Induce the beam shift by shifting the center of the hologram on the SLM
		(CAUTION: this might induce unwanted distortions of the beam profile!
		See also automatic alignment of hologram center on the SLM.)
		Ideal would be to shift either the detection objective or the beam via a 
		x-y-scan mirror. Both is not at hand in the current STED MISERB setup.
		
		Extracts the tilt and center from a line-by-line analysis of the image contrast in
		x-direction, for each plane of the image stack.
		This is necessary because the maximum intensity of the beam is not sensitive
		enough to a shift of the Bessel beam after convolution with the detection PSF.
		
		@param laser:	String denoting which laser to align. "sted" or "ex"
		@type laser: 	String
		
		@param showPlots:		Optional parameter indicating whether to show
								plots for user feedback or not (default True)
		@type showPlots:		boolean
		
		@param compNewHolos:	compute new alignment Holograms or not? In most cases 
								its necessary, in some you can save time if using the
								old ones
		@type compNewHolos:		boolean 
		"""

		try:
		
			self.autoAlignYZPar["getTCRunning"] = True
			self.updateControlWindow('AutoAlign')
			
			measTime = True
			
			#store original hologram center
			if laser.lower() == "sted":
				self.autoAlignYZPar["oldCenter"] = self.hpSted.center
			elif laser.lower() == "ex":
				self.autoAlignYZPar["oldCenter"] = self.hpEx.center
			elif laser.lower() == "2p":
				self.autoAlignYZPar["oldCenter"] = self.hp2P.center
			
			# create alignment holograms if not already done
			if measTime: startGenHol = time()
			#if compNewHolos: self._autoAlignYZCreateAlignmentHolos(laser)
			if compNewHolos: self._autoAlignYZCreateAlignmentHolosFast(laser)
			if measTime: M.Core.info("Duration of creation of alignment holos (s): " + \
							str(time()-startGenHol))
			if self.stopAutoAlign:
				if not self.autoAlignYZPar["alignmentRunning"]:
					self._restoreAutoAlignYZ(laser)
				return
			
			#acquire image stack and wait for acquisition of complete stack
			if measTime: startStackAcq = time()
			self.autoAlignYZPar["yImgStack"] = []
			if laser.lower() == "sted":
				#self.holoCtrl.displayHologramList("autoAlignYZStedHolos", 0.2, \
				self.holoCtrl.displayHologramList("autoAlignYZStedHolos", 0.15, \
							callbackFunc=self._cbAutoAlignYZGetTiltStack)
				self.holoCtrl.thread.join()
			elif laser.lower() == "ex":
				self.holoCtrl.displayHologramList("autoAlignYZExHolos", 0.15, \
							callbackFunc=self._cbAutoAlignYZGetTiltStack)
				self.holoCtrl.thread.join()
			elif laser.lower() == "2p":
				self.holoCtrlHo.displayHologramList("autoAlignYZExHolos", 0.15, \
							callbackFunc=self._cbAutoAlignYZGetTiltStack)
				self.holoCtrlHo.thread.join()
			
			self.autoAlignYZPar["yImgStack"] = N.asarray(self.autoAlignYZPar["yImgStack"])
			if measTime: M.Core.info("Duration of stack Acquisition (s): " + \
							str(time()-startStackAcq))
						
			#reset original hologram
			if laser.lower() == "sted":
				self.hpSted.center = self.autoAlignYZPar["oldCenter"]
				self.hpSted.genHolo()
			elif laser.lower() == "ex":
				self.hpEx.center = self.autoAlignYZPar["oldCenter"]
				self.hpEx.genHolo()
			elif laser.lower() == "2p":
				self.hp2P.center = self.autoAlignYZPar["oldCenter"]
				self.hp2P.genHolo()
			self.slm.updateSLM()
			self.slmHo.updateSLM()
			self.autoAlignYZPar["oldCenter"] = None
			
			if self.stopAutoAlign:
				if not self.autoAlignYZPar["alignmentRunning"]:				
					self._restoreAutoAlignYZ(laser)
				return
			
			
			#extract the ratio of the power in desired-frequency components to total
			#power for each x-linescan in each y/z point -> see also "useful contrast" 
			#in Truong-paper
			
			if measTime: startConfProjTime = time()
			
			#refine min and max freq components
			df = 1/float(self.autoAlignYZPar["yImgStack"].shape[1]-1)
			fMinRnd = round(self.autoAlignYZPar["fMin"]/df)*df
			fMaxRnd = round(self.autoAlignYZPar["fMax"]/df)*df
			f0 = N.floor(1/df/2.) 	# index of 0-freq after fftshift
			
			M.application.info('Compute contrast projection in range: fMinRnd=' + str(fMinRnd) \
							+ ', fMaxRnd=' + str(fMaxRnd) + ', f0=' + str(f0))
			
			
			#find the largest connected region around the maximum of the maxProjection, after thresholding
			#compute the contrastProjection only here in order to speed up things
			img = N.max(self.autoAlignYZPar["yImgStack"],axis=0)
			imgThresh = img > self.autoAlignXZPar["intThresh"]*img.max()
			imgLabels = ndimage.label(imgThresh)
			imgObjects = ndimage.find_objects(imgLabels[0])
			maxInd = N.argmax(ndimage.maximum(img, imgLabels[0], index=range(1,imgLabels[1]+1)))
			
			_, slice_y = imgObjects[maxInd]
			
			# evaluate contrast projection only every dz pixel !! -> speed things up!
			zVec = range(slice_y.start, slice_y.stop, self.autoAlignYZPar["dz"])
			
			# !!!!!! debug plot !!!!!! 
			M.Core.info('zVec: start ' + str(zVec[0]) + ', stop ' + str(zVec[-1]) + ', len ' + str(len(zVec))) 
			M.Core.info('Slice_y: start ' + str(slice_y.start) + ', stop ' + str(slice_y.stop) ) 
			
						
			#self.autoAlignYZPar["yContrastProj"] = N.zeros( (self.autoAlignYZPar["yImgStack"].shape[::2])
			self.autoAlignYZPar["yContrastProj"] = N.zeros( (self.autoAlignYZPar["yImgStack"].shape[0], len(zVec)))			
			for yIt in range(self.autoAlignYZPar["yImgStack"].shape[0]):
				#for zIt in range(self.autoAlignYZPar["yImgStack"].shape[2]):
				#for zIt in range(slice_y.start, slice_y.stop):
				for zIt in range(len(zVec)):
					spec = N.abs(N.fft.fftshift(N.fft.fft(self.autoAlignYZPar["yImgStack"][yIt,:,zVec[zIt]])))
					spec_filt = spec.copy()
					spec_filt[0:int(f0-fMaxRnd/df)] = 0
					spec_filt[int(f0-fMinRnd/df+1):int(f0+fMinRnd/df)] = 0
					spec_filt[int(f0+fMaxRnd/df+1):] = 0
					self.autoAlignYZPar["yContrastProj"][yIt, zIt] = N.sum(spec_filt)/N.sum(spec)
					if self.stopAutoAlign:
						return
			
			contrastProj = self.autoAlignYZPar["yContrastProj"]
			
			#contrastProj[contrastProj == 0] = contrastProj[:,slice_y].min()
			self.autoAlignYZPar["yContrastProj"] = contrastProj
					
			#lineNormalize the contrast projection (for plotting later)
			contrastProjMax = N.max(contrastProj,axis=0)
			contrastProjLineNorm = contrastProj /contrastProjMax[N.newaxis,:]
				
			#find the largest connected region around the maximum, after thresholding
			cpThresh = contrastProj > self.autoAlignYZPar["contrastThresh"]* \
				(contrastProj.max()-contrastProj.min()) + contrastProj.min()
			cpLabels = ndimage.label(cpThresh)
			cpObjects = ndimage.find_objects(cpLabels[0])
			maxInd = N.argmax(ndimage.maximum(contrastProj, cpLabels[0], index=range(1,cpLabels[1]+1)))
			
			_, slice_yCP = cpObjects[maxInd]
			roi = contrastProj[:,slice_yCP]
			
			M.Core.info('slice_yCP: start ' + str(slice_yCP.start) + ', stop ' + str(slice_yCP.stop) )
			
			#extract position of maxima in roi
			roimax = roi.argmax(axis=0)
			
			#center of the beam
			yCent = roimax.mean()
			yCentArray = self.autoAlignYZPar["yCentArray"]
			
			if showPlots:
				#plot 1
				currFig = self.autoAlignYZPar["figList"][self.autoAlignYZPar["figIt"]]
				currFig.set_label('YZ ContrastProj.')
				self.autoAlignYZPar["figIt"] =self.autoAlignYZPar["figIt"] + 1 
				plt.figure(currFig.number)
				currFig.set_size_inches(8, 6, forward=True)
				ax1 = currFig.add_subplot(211)
				im1 = ax1.imshow( contrastProj, aspect='auto', \
						extent=[zVec[0],zVec[-1],\
								self.autoAlignYZPar["yCentArray"].max(),self.autoAlignYZPar["yCentArray"].min()], \
								interpolation="none" )
				ax1.axvline(zVec[slice_yCP.start],0,contrastProj.shape[0],color='k')
				ax1.axvline(zVec[slice_yCP.stop-1],0,contrastProj.shape[0],color='k')
				ax1.set_title('Contrast Projection')
				plt.xlabel('z (px)'); plt.ylabel('y-center of holo. (px)')
				
				ax2 = currFig.add_subplot(212)
				im2 = ax2.imshow(contrastProjLineNorm,aspect = 'auto', \
						extent=[zVec[0],zVec[-1],\
								self.autoAlignYZPar["yCentArray"].max(),self.autoAlignYZPar["yCentArray"].min()], \
								interpolation="none" )
				ax2.axvline(zVec[slice_yCP.start],0,contrastProj.shape[0],color='k')
				ax2.axvline(zVec[slice_yCP.stop-1],0,contrastProj.shape[0],color='k')
				ax2.set_title('Contrast Projection, line normalized')
				plt.xlabel('z (px)'); plt.ylabel('y-center of holo. (px)')
				#draw colobar manually
				currFig.subplots_adjust(right=0.8)
				cbar_ax1 = currFig.add_axes([0.85, 0.5364, 0.05, 0.3636])
				currFig.colorbar(im1, cax=cbar_ax1)
				cbar_ax2 = currFig.add_axes([0.85, 0.1, 0.05, 0.3636])
				currFig.colorbar(im2, cax=cbar_ax2)
				plt.draw()
				
				"""
				#plot 2
				currFig = self.autoAlignYZPar["figList"][self.autoAlignYZPar["figIt"]]
				currFig.set_label('YZ ContrastProj. cropped + Center')
				self.autoAlignYZPar["figIt"] =self.autoAlignYZPar["figIt"] + 1 
				plt.figure(currFig.number)
				currFig.set_size_inches(8, 3.5, forward=True)
				ax = currFig.add_subplot(111)
				ax.plot((yCent+yCentArray.min())*N.ones(roi.shape[1]),'k', linewidth=2)
				im = ax.imshow(roi, aspect='auto', \
						extent=[0,roi.shape[1]-1,\
						yCentArray.max(),yCentArray.min()] )
				ax.set_title('Contrast Projection, cropped (thresh=%.3g) + y-Center' % \
						(self.autoAlignYZPar["contrastThresh"]))
				plt.xlabel('z (px)'); plt.ylabel('y-center of holo. (px)')
				#draw colobar manually
				currFig.subplots_adjust(right=0.8)
				cbar_ax = currFig.add_axes([0.85, 0.1, 0.05, 0.8])
				currFig.colorbar(im, cax=cbar_ax)
				plt.draw()
				"""
				
			if self.stopAutoAlign:
				if not self.autoAlignYZPar["alignmentRunning"]:				
					self._restoreAutoAlignYZ(laser)
				return
			
			#create linear fit to max positions
			#m,b,r,_,stderr=stats.linregress(range(roimax.shape[0]),roimax)
			m,b,r,_,stderr=stats.linregress(zVec[slice_yCP],roimax)		
			
			#xPosition at start of the frame (for comparison between ex and sted)
			y0 = b-m*zVec[slice_yCP.start]
			M.application.info('b=' + str(b) + ', m=' + str(m) + ', slice_y.start' + str(slice_yCP.start))
			
			#roimaxfit = m*N.array(range(roimax.shape[0]))+b
			roimaxfit = m*N.array(zVec[slice_yCP])+b
			roiMaxFitStdFluct = (roimax-roimaxfit).std()
			
			if showPlots:
				#plot 3
				currFig = self.autoAlignYZPar["figList"][self.autoAlignYZPar["figIt"]]
				currFig.set_label('YZ ContrastProj. cropped, fitted')
				self.autoAlignYZPar["figIt"] =self.autoAlignYZPar["figIt"] + 1 
				plt.figure(currFig.number)
				currFig.set_size_inches(8, 3.5, forward=True)
				ax = currFig.add_subplot(111)
				ax.plot(zVec[slice_yCP],roimax+yCentArray.min(), 'k.')
				ax.plot(zVec[slice_yCP],roimaxfit+yCentArray.min(),'k', linewidth=2)
				im = ax.imshow(roi, aspect='auto', \
						extent=[zVec[slice_yCP.start],zVec[slice_yCP.stop-1],\
						yCentArray.max(),yCentArray.min()], interpolation="none" )
				plt.title('Contrast Projection (cropped) with max. pos + fits')
				plt.xlabel('z (px)'); plt.ylabel('y-center of holo. (px)')
				plt.text(10,yCentArray.min()+5,"R^2=%.5f\nstderr=%.5f\nmaxFitFluctStd=%.2f"\
						%(r**2,stderr,roiMaxFitStdFluct),backgroundcolor='w')
				#draw colobar manually
				currFig.subplots_adjust(right=0.8)
				cbar_ax = currFig.add_axes([0.85, 0.1, 0.05, 0.8])
				currFig.colorbar(im, cax=cbar_ax)
				plt.draw()
			
				
			#use the standard deviation of the fluctuation of the maxima found inside the roi
			#from the fit as a measure for the validity
			if roiMaxFitStdFluct > 5:
				M.Core.warning("Std. Dev. of the fluctuation of the max. positions around the fit too high: %.3g > 5 px. Refine threshold." % (roiMaxFitStdFluct))
			
			#interpolate center values, extend center array by +/- 30px around for interpolation 
			dyc = 60 
			xAx = N.arange(len(yCentArray)+dyc)-dyc/2
			ycMod = xAx + yCentArray[0]
			yCentInterp = N.interp(yCent, xAx, ycMod)
			y0Interp = N.interp(y0, xAx, ycMod)
			
			#set results
			if laser.lower() == "sted":
				self.autoAlignYZPar["slopeSted"] = m
				self.autoAlignYZPar["centSted"] = yCentInterp
				self.autoAlignYZPar["y0Sted"] = y0Interp
			elif laser.lower() == "ex":
				self.autoAlignYZPar["slopeEx"] = m
				self.autoAlignYZPar["centEx"] = yCentInterp
				self.autoAlignYZPar["y0Ex"] = y0Interp
			elif laser.lower() == "2p":
				self.autoAlignYZPar["slope2P"] = m
				self.autoAlignYZPar["cent2P"] = yCentInterp
				self.autoAlignYZPar["y02P"] = y0Interp
				
			
			if measTime: M.Core.info("Duration of contrast projection (s): " + \
							str(time()-startConfProjTime))
			
			
			self.updateControlWindow('AutoAlign')
			return (m, yCentInterp)
		
		except:
			M.Core.logError()
	
	
	
	
	def _autoAlignYZCreateAlignmentHolosFast(self, laser):
		"""
		Create a list of holograms with their center shifted in the y-direction.
		Create by computing one hologram and shifting it via 
		
		@param laser:	String denoting which laser to align. "sted" or "ex" or "2p"
		@type laser: 	String
		"""
		
		try:
			
			yShiftMax = N.round(self.autoAlignYZPar["yScanRange"]*1E-6/ \
							(self.slm.settings.pixelSize*self.settings.illMag))	
			yScanArray = N.arange(int(-yShiftMax),int(yShiftMax+1))
			
			alignmentHolos = []
			
			if laser.lower() == "sted":
				dataArray = self.slm.H560.dataArray
				self.autoAlignYZPar["yCentArray"] = yScanArray + self.hpSted.center[1]
				for yIt in range(len(yScanArray)):
					self.slm.H560.dataArray = N.roll(dataArray,yScanArray[yIt])
					alignmentHolos.append(self.slm.getHologramObject())
					if self.stopAutoAlign:
						return
				self.holoCtrl.addHologram("autoAlignYZStedHolos", alignmentHolos, True)
			elif laser.lower() == "ex":
				dataArray = self.slm.H491.dataArray
				self.autoAlignYZPar["yCentArray"] = yScanArray + self.hpEx.center[1]
				for yIt in range(len(yScanArray)):
					self.slm.H491.dataArray = N.roll(dataArray,yScanArray[yIt]) 
					alignmentHolos.append(self.slm.getHologramObject())
					if self.stopAutoAlign:
						return
				self.holoCtrl.addHologram("autoAlignYZExHolos", alignmentHolos, True)
			elif laser.lower() == "2p":
				dataArray = self.slmHo.H491.dataArray
				self.autoAlignYZPar["yCentArray"] = yScanArray + self.hp2P.center[1]
				for yIt in range(len(yScanArray)): # axis = 0 in the roll command is needed sice the SML is rotated by 90deg
					self.slmHo.H491.dataArray = N.roll(dataArray,yScanArray[yIt],axis=0)
					alignmentHolos.append(self.slmHo.getHologramObject())
					if self.stopAutoAlign:
						return
				self.holoCtrlHo.addHologram("autoAlignYZExHolos", alignmentHolos, True)
			
		except:
			M.Core.logError()
	
	
	
	
	def _autoAlignYZCreateAlignmentHolos(self, laser):
		"""
		Create a list of holograms with their center shifted in the y-direction. 
		
		@param laser:	String denoting which laser to align. "sted" or "ex"
		@type laser: 	String
		"""
		
		try:
			
			yShiftMax = N.round(self.autoAlignYZPar["yScanRange"]*1E-6/ \
							(self.slm.settings.pixelSize*self.settings.illMag))	
			yScanArray = N.arange(int(-yShiftMax),int(yShiftMax+1))
			
			alignmentHolos = []
			
			if laser.lower() == "sted":
				oldCenter = self.hpSted.center
				self.autoAlignYZPar["yCentArray"] = yScanArray + self.hpSted.center[1]
				for yIt in range(len(yScanArray)):
					self.hpSted.center = (self.hpSted.center[0],self.autoAlignYZPar["yCentArray"][yIt]) 
					self.hpSted.genHolo()
					alignmentHolos.append(self.slm.getHologramObject())
					if self.stopAutoAlign:
						return
				self.hpSted.center = oldCenter
				self.holoCtrl.addHologram("autoAlignYZStedHolos", alignmentHolos, True)
			elif laser.lower() == "ex":
				oldCenter = self.hpEx.center
				self.autoAlignYZPar["yCentArray"] = yScanArray + self.hpEx.center[1]
				for yIt in range(len(yScanArray)):
					self.hpEx.center = (self.hpEx.center[0],self.autoAlignYZPar["yCentArray"][yIt]) 
					self.hpEx.genHolo()
					alignmentHolos.append(self.slm.getHologramObject())
					if self.stopAutoAlign:
						return
				self.hpEx.center = oldCenter
				self.holoCtrl.addHologram("autoAlignYZExHolos", alignmentHolos, True)
			
			
		
		except:
			M.Core.logError()

		
	def _cbAutoAlignYZGetTiltStack(self):
		
		if self.stopAutoAlign:
			return
		
		try:
			
			images = []
			lastAcqClock = self.camFluo.getLastAcquisitionClock()
			images.append(self.camFluo.getData()) 
			for _ in range(self.autoAlignYZPar["avgFrames"]-1):
				while self.camFluo.getLastAcquisitionClock() == lastAcqClock:
					sleep(1E-3)
				lastAcqClock = self.camFluo.getLastAcquisitionClock()
				images.append(self.camFluo.getData())
				if self.stopAutoAlign:
					return
			"""
			images.append(self.cmFluo.frame)
			for _ in range(self.autoAlignYZPar["avgFrames"]-1):
				sleep(1.25*self.camFluo.expTime)
				images.append(self.cmFluo.frame)
				if self.stopAutoAlign:
					return
					"""
						
			#self.autoAlignYZImgStack.append(N.asarray(images).mean(0))
			#test min projection in order to minimze influence of dirt
			self.autoAlignYZPar["yImgStack"].append(N.asarray(images).min(0))
			
		except:
			M.Core.logError()
		
	
	def _autoAlignYZGetMapping(self, laser):
		"""
		Determine the change of the slope in the yz-plane associated with a
		change in grating period px  (in the hologram function creating a grating
		it is the px period that governs beam deflection in y-direction!)
		
		@param laser:	String denoting which laser to align. "sted" or "ex"
		@type laser: 	String
		"""
		
		try:
			
			deltaPxRatio = self.autoAlignYZPar["deltaPxMappingRatio"]
			
			avg = self.autoAlignYZPar["avgForMapping"]
			mapping = N.zeros(avg)
			
			#set one laser line, turn the other off
			self.setLaserLineExclusive(laser)
			
			M.Core.info("Start slope mapping.")	
			
			if laser.lower() == "sted":
				
				deltaPx = deltaPxRatio*self.hpSted.px
				
				for rep in range(avg):
					
					res = self._autoAlignYZGetTiltAndCent(laser, False)
					if res is None or self.stopAutoAlign:
						M.Core.error("Error in determining YZ tilt. Abort!")
						return None
					m1 = res[0]
					
					self.hpSted.px += deltaPx
					self.hpSted.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					res = self._autoAlignYZGetTiltAndCent(laser, False)
					if res is None or self.stopAutoAlign:
						M.Core.error("Error in determining YZ tilt. Abort!")
						return None
					m2 = res[0]
					
					self.hpSted.px -= deltaPx
					self.hpSted.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					mapping[rep] = deltaPx/(m2-m1)
					
				self.autoAlignYZPar["mappingSted"] = mapping.mean()
			
			elif laser.lower() == "ex":
				
				deltaPx = deltaPxRatio*self.hpEx.px
				
				for rep in range(avg):
					
					res = self._autoAlignYZGetTiltAndCent(laser, False)
					if res is None or self.stopAutoAlign:
						M.Core.error("Error in determining YZ tilt. Abort!")
						return None
					m1 = res[0]
					
					self.hpEx.px += deltaPx
					self.hpEx.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					res = self._autoAlignYZGetTiltAndCent(laser, False)
					if res is None or self.stopAutoAlign:
						M.Core.error("Error in determining YZ tilt. Abort!")
						return None
					m2 = res[0]
					
					self.hpEx.px -= deltaPx
					self.hpEx.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					mapping[rep] = deltaPx/(m2-m1)
					
				self.autoAlignYZPar["mappingEx"] = mapping.mean()
				
			M.Core.info("Slope mapping successfully finished.")
			return True
		
		except:
			M.Core.logError()
			
			
	def autoAlignYZSliceImgStack(self):
		
		if self.autoAlignYZPar["yImgStack"] is not None:
			w = Wave.easyWave(data=[self.autoAlignYZPar["yImgStack"]])
			autoPlot(w,0)
		else:
			M.Core.warning("No image stack to plot.")
			
			
			
	#----------------- Supervize XZ tilt -----------------#
	
	def initXZTiltSupervision(self, lenBuffer, laser):
		
		self.xzTiltBufferLen = lenBuffer
		self.xzTiltBuffer = N.zeros((2,self.xzTiltBufferLen), dtype=N.float32)
		
		self.xzTiltLaserSupervised = laser
		
		self.xzTiltWin = VTKWindows.VTK1dWindow(2, 'samples', ['m', 'x0'], \
												 size=(600,600), name = 'XZ Tilt Window')
		
		self.xzTiltWin.setXValues(N.arange(self.xzTiltBufferLen))
		self.xzTiltWin.setXRange([0, self.xzTiltBufferLen-1])
		
		self.xzTiltWin.scaleFont(2)
		
		(m, x0) = self._autoAlignXZGetTiltAndCent(self.xzTiltLaserSupervised, False, True)
		
		self.xzTiltWin.setRangeAndOffset(1, offset=x0)
		
		if not self.cmScat.todoItems.has_key('getXZTilt'):
			self.cmScat.insertTodoItem('getXZTilt', None, self._getXzTiltForSupervision)
		if not self.cmScat.todoItems.has_key('plotXZTilt'):
			self.cmScat.insertTodoItem('plotXZTilt', None, self._updateXzTiltWin)
			
		self.startXzTiltSupervision()
	
	
#	def _getXzTiltForSupervision(self):
#		(m, x0) = self._autoAlignXZGetTiltAndCent(self.xzTiltLaserSupervised, False, True)
#		
#		self.xzTiltBuffer = N.roll(self.xzTiltBuffer, 1, 1)
#		self.xzTiltBuffer[0,0] = m*1000
#		self.xzTiltBuffer[1,0] = x0
#		
#	def _updateXzTiltWin(self):
#		self.xzTiltWin.setYValues( self.xzTiltBuffer.astype(N.float32) )
#		self.xzTiltWin.render()
#		
#		
#	def startXzTiltSupervision(self):
#		self.XzTiltSupervisionRunning = True
#		
#		self.cmScat.switchOnTodoItems('getXZTilt')
#		self.cmScat.switchOnTodoItems('plotXZTilt')
#		
#	def stopXzTiltSupervision(self):
#		self.cmScat.switchOnTodoItems('getXZTilt', False)
#		self.cmScat.switchOnTodoItems('plotXZTilt', False)
#		
#		self.autoAlignXZPar["getTCRunning"] = False
#		self.updateControlWindow('AutoAlign')
#	
#	def killCurrentXZSuperVision(self):
#		if self.XzTiltSupervisionRunning:
#			self.XzTiltSupervisionRunning = False
#			self.cmScat.appendTodoOnceItem(self._killCurrentXZSuperVision)
#		
#	def _killCurrentXZSuperVision(self):
#		self.stopXzTiltSupervision()
#		self.xzTiltWin.Close()
		

	#----------------- Hologram Controls -----------------#

	def setHoloPar(self, holo, par, value, genHolo = True, applyCorr=True):
		"""
		set a hologram parameter for a given hologram
		
		@param holo: 	hologram the prameter should be applied for ('sted' or 'ex')
		@type holo:		string
		
		@param par:		parameter to be set. must be a member variable of a HoloPar
						object
		@type par:		string
		
		@param value:	value to set the parameter to
		@type value:	string, int or float 
		
		@param genHolo:	Immediately generate new hologram
		@type genHolo:	boolean
		
		@param applyCorr:	apply correction hologram or not?
		@type applyCorr:	boolean
		"""
		holoChanged = False
		
		# set parameter to STED hologramm
		if holo.lower() == "sted":
			if hasattr(self.hpSted, par): 
				setattr(self.hpSted, par, value)
				holoChanged = True
			else:
				M.application.info(holo + " hologram: parameter '" + par + "' not known")
			
			#adapt pAx to Alpha and vice versa
			if par.lower() == 'alpha':
				self.hpSted.pAx = self.hpEx.pAx/self.hpSted.alpha
				
			if par.lower() == 'pax':
				self.hpSted.alpha = self.hpEx.pAx/self.hpSted.pAx
		
		# set parameter to excitation hologramm
		elif holo.lower() == "ex":
			if hasattr(self.hpEx, par): 
				setattr(self.hpEx, par, value)
				holoChanged = True
			else:
				M.application.info(holo + " hologram: parameter '" + par + "' not known")
		
		# set parameter to 2P hologramm
		elif holo.lower() == "twop":
			if hasattr(self.hp2P, par): 
				setattr(self.hp2P, par, value)
				holoChanged = True
			else:
				M.application.info(holo + " hologram: parameter '" + par + "' not known")
		else:
			M.application.info("Hologram '" + holo + "' not known.")
			
		# if hologram is to be updated and parameter were set calculate new hologram
		if genHolo and holoChanged:
			if holo.lower() == "sted" and not self.hpStedSlmBlocked:
				self.hpSted.genHolo()
				#if not self.hpExSlmBlocked: self.slm.updateSLM(applyCorr)
				self.slm.updateSLM(applyCorr)
				
			elif holo.lower() == "ex" and not self.hpExSlmBlocked:
				self.hpEx.genHolo()
				#if not self.hpStedSlmBlocked: self.slm.updateSLM(applyCorr)
				self.slm.updateSLM(applyCorr)
				
			elif holo.lower() == "twop" and not self.hp2PSlmBlocked:
				self.hp2P.genHolo()
				self.slmHo.updateSLM(applyCorr)
			
		# update the GUI to show the new values
		self.updateControlWindow('HoloPars')
		
	
	def _computeBlockDataArrays(self):
		"""
		compute the data array that will be used in self.setBlockLaserBySLM() for fast
		blocking of the beams
		"""
		
		#set parameters for blocking
		self.hpStedTypeOld		= self.hpSted.type
		self.hpStedPxOld 		= self.hpSted.px
		self.hpStedPyOld 		= self.hpSted.py
		self.hpSted.type		= self.hpBlockType
		self.hpSted.px			= self.hpBlockPx
		self.hpSted.py			= self.hpBlockPy
		
		self.hpExTypeOld		= self.hpEx.type
		self.hpExPxOld 			= self.hpEx.px
		self.hpExPyOld 			= self.hpEx.py
		self.hpEx.type			= self.hpBlockType
		self.hpEx.px			= self.hpBlockPx
		self.hpEx.py			= self.hpBlockPy
		
		self.hp2PTypeOld		= self.hp2P.type
		self.hp2PPxOld 			= self.hp2P.px
		self.hp2PPyOld 			= self.hp2P.py
		self.hp2P.type			= self.hp2PBlockType
		self.hp2P.px			= self.hp2PBlockPx
		self.hp2P.py			= self.hp2PBlockPy
		
		#genHolos and store dataArray (in radians, for later application of correction)
		#holograms)
		self.genHoloHa(False, applyCorr=False)
		self.slm.H491.convertToRadians()
		self.slm.H560.convertToRadians()
		self.blockExData = self.slm.H491.dataArray
		self.blockStedData = self.slm.H560.dataArray
		
		self.genHoloHo(False, applyCorr=False)
		self.slmHo.H491.convertToRadians()
		self.block2PData = self.slmHo.H491.dataArray
		
		#reset hologram parameters and compute original holograms
		self.hpSted.type		= self.hpStedTypeOld
		self.hpSted.px			= self.hpStedPxOld
		self.hpSted.py			= self.hpStedPyOld
		
		self.hpEx.type			= self.hpExTypeOld
		self.hpEx.px			= self.hpExPxOld
		self.hpEx.py			= self.hpExPyOld
		
		self.hp2P.type			= self.hp2PTypeOld
		self.hp2P.px			= self.hp2PPxOld
		self.hp2P.py			= self.hp2PPyOld
		
		self.genHoloHa(False, applyCorr=False)
		self.genHoloHo(False, applyCorr=False)
				
		
	def setBlockLaserBySLM(self, blockEx, blockSted, applyCorr = True):
		"""
		send laser lines to be blocked by the pinhole after the scan mirror
		by applying apropiate grating to the SLM
		
		send lasers to be blocked by the pinhole after the scan mirror
		by applying apropiate grating to the SLM
		
		!! use predefined blocking holograms, this is much faster !!
		
		runtime: ca. 150 ms, independent of hologram (measured 12.12.)
		NOTE: May be further sped up by not converting the data array and 
		applying the correction hologram each time when updating the SLM
		
		@param blockEx: block excitation beam or not?
		@type blockEx:	boolean
		
		@param blockSted: 	block sted beam or not?
		@type blockSted:	boolean
		
		@param applyCorr:	apply correction hologram or not when updating SLM?
		@type applyCorr:	boolean (default = True)   
		"""
		
		blockSted = bool(blockSted)
		blockEx = bool(blockEx)
		
		if blockSted and not self.hpStedSlmBlocked:
			self.originalStedData = self.slm.H560.dataArray
			self.slm.H560.setData(self.blockStedData)
			self.hpStedSlmBlocked 	= True
		
		if blockEx and not self.hpExSlmBlocked:
			self.originalExData = self.slm.H491.dataArray
			self.slm.H491.setData(self.blockExData)
			self.hpExSlmBlocked 	= True
		
		if not blockSted and self.hpStedSlmBlocked:
			self.slm.H560.setData(self.originalStedData)
			self.hpStedSlmBlocked 	= False
			
		if not blockEx and self.hpExSlmBlocked:
			self.slm.H491.setData(self.originalExData)
			self.hpExSlmBlocked 	= False
			
		self.slm.updateSLM(applyCorr)
		
		self.updateControlWindow('HoloPars')
		
		
	def setBlock2PLaserBySLM(self, block2P, applyCorr = True):
		"""
		send 2P laser line to be blocked by the pinhole after the scan mirror
		by applying apropiate grating to the SLM
		
		!! use predefined blocking holograms, this is much faster !!
		
		runtime: ca. 150 ms, independent of hologram (measured 12.12.)
		NOTE: May be further sped up by not converting the data array and 
		applying the correction hologram each time when updating the SLM
		
		@param block2P: block two photon beam or not?
		@type block2P:	boolean

		@param applyCorr:	apply correction hologram or not when updating SLM?
		@type applyCorr:	boolean (default = True)   
		"""
		
		block2P = bool(block2P)
		
		if block2P and not self.hp2PSlmBlocked:
			self.original2PData = self.slmHo.H491.dataArray
			self.slmHo.H491.setData(self.block2PData)
			self.hp2PSlmBlocked 	= True
		
		if not block2P and self.hp2PSlmBlocked:
			self.slmHo.H491.setData(self.original2PData)
			self.hp2PSlmBlocked 	= False
			
		self.slmHo.updateSLM(applyCorr)
		
		self.updateControlWindow('HoloPars')
		
	
	def setBlockLaserBySLMSlow(self, blockEx, blockSted, applyCorr = True):
		"""
		send lasers to be blocked by the pinhole after the scan mirror
		by applying apropiate grating to the SLM
		
		!! recalculate blocking hologram at each call of this function !! 
		
		runtime: 0.5-2.5 sec, depending on holograms to create (measured 12.12.)
		
		@param blockEx: block excitation beam or not?
		@type blockEx:	boolean
		
		@param blockSted: 	block sted beam or not?
		@type blockSted:	boolean
		
		@param applyCorr:	apply correction hologram or not when updating SLM?
		@type applyCorr:	boolean (default = True)   
		"""
		
		blockSted = bool(blockSted)
		blockEx = bool(blockEx)
		
		if blockSted and not self.hpStedSlmBlocked:
			self.hpStedTypeOld		= self.hpSted.type
			self.hpStedPxOld 		= self.hpSted.px
			self.hpStedPyOld 		= self.hpSted.py
			self.hpSted.type		= self.hpBlockType
			self.hpSted.px			= self.hpBlockPx
			self.hpSted.py			= self.hpBlockPy
			self.hpStedSlmBlocked 	= True
		
		if blockEx and not self.hpExSlmBlocked:
			self.hpExTypeOld		= self.hpEx.type
			self.hpExPxOld 			= self.hpEx.px
			self.hpExPyOld 			= self.hpEx.py
			self.hpEx.type			= self.hpBlockType
			self.hpEx.px			= self.hpBlockPx
			self.hpEx.py			= self.hpBlockPy
			self.hpExSlmBlocked 	= True
		
		if not blockSted and self.hpStedSlmBlocked:
			self.hpSted.type		= self.hpStedTypeOld
			self.hpSted.px			= self.hpStedPxOld
			self.hpSted.py			= self.hpStedPyOld
			self.hpStedSlmBlocked 	= False
			
		if not blockEx and self.hpExSlmBlocked:
			self.hpEx.type			= self.hpExTypeOld
			self.hpEx.px			= self.hpExPxOld
			self.hpEx.py			= self.hpExPyOld
			self.hpExSlmBlocked 	= False
			
		self.genHolos(True, applyCorr)
		
		self.updateControlWindow('HoloPars')
		
		
	def genHoloHa(self, updateSLM=True, applyCorr=True):
		"""
		generate holograms and update SLM if desired
		
		@param updateSLM:	show holograms on SLM or not? 
		@type updateSLM: 	bool
		
		@param applyCorr:	when showing hologram, apply correction or not?
		@type applyCorr: 	bool
		"""
		self.hpEx.genHolo()
		self.hpSted.genHolo()
		if updateSLM:
			self.slm.updateSLM(applyCorr)
			self.holoCtrl.addHologram("activeHolo", self.slm.getHologramObject(),True)
			
	def genHoloHo(self, updateSLM=True, applyCorr=False):
		"""
		generate holograms and update SLM if desired
		
		@param updateSLM:	show holograms on SLM or not? 
		@type updateSLM: 	bool
		
		@param applyCorr:	when showing hologram, apply correction or not?
		@type applyCorr: 	bool
		"""
		self.hp2P.genHolo()
		if updateSLM:
			self.slmHo.updateSLM(applyCorr)
			self.holoCtrlHo.addHologram("activeHolo", self.slmHo.getHologramObject(),True)
			
			
	def getBeamNAex(self):
		"""
		calculates the excitation beams NA based on the current hologram parameters.
		"""
		#calculate NA for excitation beam
		if self.hpEx.type == 'constant':
			return 0	# no NA for this type of hologram
		elif self.hpEx.type == 'grating':
			return 0	# no NA for this type of hologram
		elif self.hpEx.type == 'miserbAxicon' or self.hpEx.type == 'miserbSectBesselLP' or self.hpEx.type == 'rectBessel' or self.hpEx.type == 'Bessel':
			# for explanation see lab jounral Luis 2016-07-04s
			NAex = 1.33*N.sin(N.arctan((1/self.settings.illMag)*self.excLaser.waveLength/(self.slm.settings.pixelSize * self.hpEx.pAx)))
		elif self.hpEx.type == 'miserbLens' or self.hpEx.type == 'miserbLGLens':
			# for explanation see lab jounral Luis 2016-07-04
			NAex = 1.33*N.sin(1/self.settings.illMag*N.arctan(self.hpEx.rMask*self.slm.settings.pixelSize/(2*(self.hpEx.rLens*self.slm.settings.pixelSize)**2/(self.hpEx.phase/N.pi*self.excLaser.waveLength)+(self.hpEx.phase/N.pi*self.excLaser.waveLength)/2)))
		else:
			M.application.warning("HoloPar: Type of Hologram '%s' not supported. Abort!" %(self.type))
			return None
		
		return NAex
	
	
	def getBeamNAsted(self):
		"""
		calculates the excitation beams NA based on the current hologram parameters.
		"""
		#calculate NA for STED beam
		if self.hpSted.type == 'constant':
			return 0	# no NA for this type of hologram
		elif self.hpSted.type == 'grating':
			return 0	# no NA for this type of hologram
		elif self.hpSted.type == 'miserbAxicon' or self.hpEx.type == 'miserbSectBesselLP':
			# for explanation see lab jounral Luis 2016-07-04
			NAsted = 1.33*N.sin(1/self.settings.illMag*N.arctan(self.stedLaser.waveLength/(self.slm.settings.pixelSize * self.hpSted.pAx)))
		elif self.hpSted.type == 'miserbLens' or self.hpEx.type == 'miserbLGLens':
			# for explanation see lab jounral Luis 2016-07-04
			NAsted = 1.33*N.sin(1/self.settings.illMag*N.arctan(self.hpSted.rMask*self.slm.settings.pixelSize/(2*(self.hpSted.rLens*self.slm.settings.pixelSize)**2/(self.hpSted.phase/N.pi*self.excLaser.waveLength)+(self.hpSted.phase/N.pi*self.excLaser.waveLength)/2)))
		else:
			M.application.warning("HoloPar: Type of Hologram '%s' not supported. Abort!" %(self.type))
			return None
		
		return NAsted
	
	
	def getBeamNA2P(self):
		"""
		calculates the two photon beams NA based on the current hologram parameters.
		"""
		#calculate NA for excitation beam
		if self.hp2P.type == 'constant':
			return 0	# no NA for this type of hologram
		elif self.hp2P.type == 'grating':
			return 0	# no NA for this type of hologram
		elif self.hp2P.type == 'miserbAxicon' or self.hp2P.type == 'miserbSectBesselLP':
			# for explanation see lab jounral Luis 2016-07-04
			NA2P = 1.33*N.sin(1/self.settings.illMag*N.arctan(self.twoPhotLaser.waveLength/(self.slmHo.settings.pixelSize * N.abs(self.hp2P.pAx))))
		elif self.hp2P.type == 'miserbLens' or self.hp2P.type == 'miserbLGLens':
			# for explanation see lab jounral Luis 2016-07-04
			NA2P = 1.33*N.sin(1/self.settings.illMag*N.arctan(self.hp2P.rMask*self.slmHo.settings.pixelSize/(2*(self.hp2P.rLens*self.slmHo.settings.pixelSize)**2/(self.hp2P.phase/N.pi*self.twoPhotLaser.waveLength)+(self.hp2P.phase/N.pi*self.twoPhotLaser.waveLength)/2)))
		else:
			M.application.warning("HoloPar: Type of Hologram '%s' not supported. Abort!" %(self.type))
			return None
		
		return NA2P
			
				
	#----------------- scat. Cam BFP Alignment Helpers -----------------#
	
	def setEllFitPar(self, fit, par, value):
		"""
		set a fitting parameter for a given fit
		
		@param fit: 	what fit shall this parameter be applied to? 'ex', 'sted' or 'BFP'
		@type fit:		string
		
		@param par:		parameter to be set. must be a member variable of a ScatCamBFPAlignPar
						object
		@type par:		string
		
		@param value:	value to set the parameter to
		@type value:	string, int or float 

		"""
		
		if fit.lower() == "ex":
			if hasattr(self.csBFPEllEx, par): 
				setattr(self.csBFPEllEx, par, value)
			else:
				M.application.info("Fit '" + fit + "': parameter '" + par + "' not known")
				
		elif fit.lower() == "sted":
			if hasattr(self.csBFPEllSTED, par): 
				setattr(self.csBFPEllSTED, par, value)
			else:
				M.application.info("Fit '" + fit + "': parameter '" + par + "' not known")
				
		elif fit.lower() == "bfp":
			if hasattr(self.csBFP, par): 
				setattr(self.csBFP, par, value)
			else:
				M.application.info("Fit '" + fit + "': parameter '" + par + "' not known")
		
		else:
			M.application.info("Fit '" + fit + "' not known.")
		
		self.updateControlWindow('CamScat')
		
		
	
	def storeEllFitRef(self, fit):
		"""
		Store the current fit results of 'fit' as reference
		
		@param fit: 	what fit shall this be applied to? 'ex', 'sted' or 'BFP'
		@type fit:		string
		"""
		
		#what fit parameters do we need?
		if fit.lower() == "ex":
			fitPar = self.csBFPEllEx
		elif fit.lower() == "sted":
			fitPar = self.csBFPEllSTED
		elif fit.lower() == "bfp":
			fitPar = self.csBFP
		else:
			M.application.info("Fit '" + fit + "' not known.")
			return
		
		fitPar.storeRef()
				
		
	def startEllFit(self, fit):
		"""
		Start Ellipse Fitting routine on camera Manager of ScatCam 
		
		@param fit: 	what fit shall this be applied to? 'ex', 'sted' or 'BFP'
		@type fit:		string
		"""
		
		
		#what fit parameters do we need?
		if fit.lower() == "ex":
			fitPar = self.csBFPEllEx
		elif fit.lower() == "sted":
			fitPar = self.csBFPEllSTED
		elif fit.lower() == "bfp":
			fitPar = self.csBFP
		else:
			M.application.info("Fit '" + fit + "' not known.")
			return
		
		fitKey = fitPar.keyBase + 'Fit'

		# turn on the computation of the ellipse and the update of the 
		# microscope control window
		if not fitPar.cm.todoItems.has_key(fitKey):
			fitPar.cm.insertTodoItem(fitKey, None, function=fitPar._ellFit)
		if not fitPar.cm.todoItems.has_key('updateEllFit'):
			fitPar.cm.insertTodoItem('updateEllFit', None, function=self._updateCtrlWindowEllFit)
		
		fitPar.cm.switchOnTodoItems(fitKey)
		fitPar.cm.switchOnTodoItems('updateEllFit')
		
		fitPar.fitRunning = True
		
		
	def stopEllFit(self, fit):
		"""
		Stop Ellipse Fitting routine on camera Manager of ScatCam 
		
		@param fit: 	what fit shall this be applied to? 'ex', 'sted' or 'BFP'
		@type fit:		string
		"""
		
		
		#what fit parameters do we need?
		if fit.lower() == "ex":
			fitPar = self.csBFPEllEx
		elif fit.lower() == "sted":
			fitPar = self.csBFPEllSTED
		elif fit.lower() == "bfp":
			fitPar = self.csBFP
		else:
			M.application.info("Fit '" + fit + "' not known.")
			return
		
		fitPar.fitRunning = False
		
		fitKey = fitPar.keyBase + 'Fit'
		
		#switch off the fitting and the update of the control window 
		fitPar.cm.switchOnTodoItems(fitKey, on=False)
		fitPar.cm.switchOnTodoItems('updateEllFit', on=False)
		
		sleep(self.camScat.expTime)
		
		
		#keep drawing after stopping the fit or not?
		if not fitPar.keepDrawing:
			#delete ellipse
			if fitPar.cm.cameraWindow.lines.has_key(fitPar.ellKey):
				fitPar.cm.cameraWindow.showLine(fitPar.ellKey, show=False)
			#delete center cross
			if fitPar.cm.cameraWindow.lines.has_key(fitPar.ellCentKey):
				fitPar.cm.cameraWindow.showLine(fitPar.ellCentKey, show=False) 
				
		if not fitPar.keepRefCross:
			#delete reference center cross
			if fitPar.cm.cameraWindow.lines.has_key(fitPar.ellCentRefKey):
				fitPar.cm.cameraWindow.showLine(fitPar.ellCentRefKey, show=False)
				
		# --- delete these drawings in any case ---
		
		#delete cross for center of mass
		if fitPar.cm.cameraWindow.lines.has_key(fitPar.ellCmKey):
			fitPar.cm.cameraWindow.showLine(fitPar.ellCmKey, show=False)
			
		self.updateControlWindow('CamScatFitRes')
			
			
	def _updateCtrlWindowEllFit(self):
		self.updateControlWindow('CamScatFitRes')
		
	
	
	#------------------- Measurement ------------------#
	def setTExp(self, expTime): 
		'''Sets the exposure time'''
		if expTime < self.camFluo.settings.minLineInterval:
			expTimeCorrected = self.camFluo.settings.minLineInterval
		elif expTime > self.camFluo.settings.exposureTimeMax: 
			expTimeCorrected = self.camFluo.settings.exposureTimeMax
		else:	
			expTimeCorrected = expTime		
		
		dataCorrect = False
		slitWidthOld = self.mp.slitWidth
		expTimeOld = expTimeCorrected
		j=0
		while (dataCorrect==False) & (j<3):
			slitWidthNew = self.checkSlitWidth(expTimeOld, slitWidthOld)
			expTimeNew = self.checkExpTimeNewTime(expTimeOld, slitWidthNew)
			dataCorrect = (slitWidthNew==slitWidthOld) & (expTimeNew==expTimeOld)
			slitWidthOld = slitWidthNew
			expTimeOld = expTimeNew
			if dataCorrect==False: 
				j=j+1
		if j==3:
			M.application.info('Microscope: No possible combination of Exposure Time and Slit Width found!')
		else:
			self.mp.tExp = expTimeNew
			self.mp.slitWidth = slitWidthNew
			
	def setTExp_slow(self, expTime): 
		'''Sets the exposure time'''
		if expTime < self.camFluo.settings.minLineInterval:
			expTimeCorrected = self.camFluo.settings.minLineInterval
		elif expTime > self.camFluo.settings.exposureTimeMax: 
			expTimeCorrected = self.camFluo.settings.exposureTimeMax
		else:	
			expTimeCorrected = expTime		
		
		dataCorrect = False
		slitWidthOld = self.mp.slitWidth
		expTimeOld = expTimeCorrected
		j=0
		while (dataCorrect==False) & (j<3):
			slitWidthNew = self.checkSlitWidth(expTimeOld, slitWidthOld)
			expTimeNew = self.checkExpTimeNewTime(expTimeOld, slitWidthNew)
			dataCorrect = (slitWidthNew==slitWidthOld) & (expTimeNew==expTimeOld)
			slitWidthOld = slitWidthNew
			expTimeOld = expTimeNew
			if dataCorrect==False: 
				j=j+1
		if j==3:
			M.application.info('Microscope: No possible combination of Exposure Time and Slit Width found!')
		else:
			self.mp.tExp_slow = expTimeNew
			self.mp.slitWidth = slitWidthNew
		
	def setTExpFlir(self, expTimeFlir): 
		self.mp.tExpFlir = self.camFlir.setExposureTime(expTimeFlir)
		
	def useFlir(self, state):
		if state:
			self.mp.record_BFP = True
			info('FLIR ready to acquire images!')
		else:
			self.mp.record_BFP = False
			info('FLIR is idle now!')

	def recordFlirAvgStack(self, state):
		if state:
			self.mp.recordFlirAvgStack = True
			info('FLIR Avg stack will be recorded!')
		else:
			self.mp.recordFlirAvgStack = False
			info('FLIR frames will be recorded!')
	
	def recordBeadsFlirStack(self, state):
		if state:
			self.mp.recordBeadsFlirStack = True
			info('FLIR stack for beads will be recorded!')
		else:
			self.mp.recordBeadsFlirStack = False
			info('FLIR frames will be recorded!')			
					
	def setSlitWidth(self, slitWidth):  
		'''Sets the slit width in pixel'''
		if slitWidth < 1:
			slitWidthCorrected = 1.0
		elif slitWidth>self.camFluo.dataSize[0]:
			slitWidthCorrected = self.camFluo.dataSize[0]
		else:
			slitWidthCorrected = N.round(slitWidth)
			
		dataCorrect = False
		slitWidthOld = slitWidthCorrected
		expTimeOld = self.mp.tExp
		j=0
		while (dataCorrect==False) & (j<3):
			expTimeNew1 = self.checkExpTimeNewSlit(expTimeOld, slitWidthOld)
			expTimeNew2 = self.checkExpTimeNewTime(expTimeNew1, slitWidthOld)
			dataCorrect = (expTimeNew1==expTimeOld)&(expTimeNew1==expTimeOld)
			expTimeOld = expTimeNew2
			if dataCorrect==False: 
				j=j+1
		if j==3:
			M.application.info('Microscope: No possible combination of Exposure Time and Slit Width found!')
		else:
			self.mp.tExp = expTimeOld
			self.mp.slitWidth = slitWidthOld
		
	def checkSlitWidth(self, expTime, slitWidth):
		'''Checks if desired slit width & exporsure time are in the maximum range'''
		slitSpeedChip = slitWidth * self.camFluo.pixelSize / expTime
		if slitSpeedChip < self.camFluo.settings.minSlitSpeed:
			slitWidthNew = N.ceil(self.camFluo.settings.minSlitSpeed/(self.camFluo.pixelSize/expTime))
		elif slitSpeedChip > self.camFluo.settings.maxSlitSpeed:	
			slitWidthNew = N.floor(self.camFluo.settings.maxSlitSpeed/(self.camFluo.pixelSize/expTime))
		else:
			slitWidthNew = slitWidth
		return slitWidthNew	
	
	def checkExpTimeNewSlit(self, expTime, slitWidth):
		'''Checks desired slit width (speed) is possible and adapts exposure time if needed'''
		slitSpeedChip = slitWidth*self.camFluo.pixelSize/expTime
		if slitSpeedChip < self.camFluo.settings.minSlitSpeed:
			expTimeNew = slitWidth*self.camFluo.pixelSize/self.camFluo.settings.minSlitSpeed
		elif slitSpeedChip > self.camFluo.settings.maxSlitSpeed:	
			expTimeNew = slitWidth*self.camFluo.pixelSize/self.camFluo.settings.maxSlitSpeed
		else:
			expTimeNew = expTime	
		return expTimeNew	
		
	def checkExpTimeNewTime(self, expTime, slitWidth):
		'''Checks desired slit width & exporsure time and adapts exposure time if needed'''
		setLineinterval = expTime/slitWidth
		if expTime<setLineinterval:
			expTimeNew = setLineinterval
		elif expTime>setLineinterval*(self.camFluo.dataSize[0]+9):
			expTimeNew = setLineinterval*(self.camFluo.dataSize[0]+9)
		else:
			expTimeNew = expTime	
		return expTimeNew	
	
	
	def setMeasPar(self, par, value):
		
		if hasattr(self.mp, par): 
			setattr(self.mp, par, value)
		else:
			M.application.info("Measurement info: parameter '" + par + "' not known")
		
		if par == 'powerSTED':
			if value < self.stedLaser.minCurrent:
				self.mp.powerSTED = self.stedLaser.minCurrent
			elif value > self.stedLaser.maxPower:
				self.mp.powerSTED = self.stedLaser.maxCurrent
			
		if par == 'deltaPos':
			self.mp.adaptNumSteps()
			
		if par == 'numSteps' or par == 'startPos' or par == 'stopPos':
			self.mp.adaptDeltaPos()
			
		if par == 'galvoBPI':
			self.mp.adaptConfDeltaBeams()
			self.mp.adaptConfImagesPerPlane()
			
		if par == 'galvoDeltaSteps':
			self.mp.adaptConfImagesPerPlane()
			
		if par == 'galvoStart' or par == 'galvoStop':
			self.mp.adaptConfDeltaBeams()
			self.mp.adaptConfDeltaSteps()
		
		if par == 'tExp':
			self.setTExp(self.mp.tExp) #adapts slit width if given exposure time is too long or short

		if par == 'tExp_slow':
			self.setTExp_slow(self.mp.tExp_slow) #adapts slit width if given exposure time is too long or short
		
		if par == 'tExpFlir':
			self.setTExpFlir(self.mp.tExpFlir)
			
		if par == 'slitWidth':
			self.setSlitWidth(self.mp.slitWidth) #adapts slit width if given exposure time is too long or short
		
		self.updateControlWindow('Measurement')
	
	def setMeasMode(self, mode):
		if mode.lower() == 'scan':
			self.setMeasPar('measMode', 'scan')
		elif mode.lower() == 'confocal':
			self.setMeasPar('measMode', 'confocal')
		elif mode.lower() == 'lightsheetmode':				# New measurement mode for OrcaFlash. This will swich the camera to light sheet mode
			self.setMeasPar('measMode', 'lightSheetMode')
		elif mode.lower() == 'areamode':					# New measurement mode for OrcaFlash. This will swich the camera to global shutter (area) mode
			self.setMeasPar('measMode', 'areaMode')
		elif mode.lower() == 'customareamode':					# New measurement mode for OrcaFlash. This will swich the camera to global shutter (area) mode
			self.setMeasPar('measMode', 'customAreaMode')
		else:
			M.getApp().warning("Measurement mode '" + mode + "' not known")
	
	def setWheelPos(self,pos):
		self.wheel.setPosition(pos)
		
	def addMeasHoloStack(self):
		"""
		adds multiple holograms with labels in a dictionary self.measHoloCtrl.holograms
		Edited: 4/9/23-Yatish
		Access through Sted2PMiserbControlWindow line 937
		"""		
		ring_thickness = 50
		for new_rI in range(200,-1,-50):
			
			new_rO= new_rI + ring_thickness

			self.setHoloPar('ex', 'rI', new_rI)
			self.setHoloPar('ex', 'rO', new_rO)
			
			label = ''
			if self.hpStedSlmBlocked:
				label = label + "STED: Blocked"
			else:
				label = label + "STED: " + self.hpSted.getHoloLabel() 
				
			if self.hpExSlmBlocked:
				label = label + " -- Ex: Blocked"
			else:
				label = label + " -- Ex: " + self.hpEx.getHoloLabel()

			if self.hp2PSlmBlocked:
				label = label + " -- 2P: Blocked"
			else:
				label = label + " -- 2P: " + self.hp2P.getHoloLabel()		
				
			self.mp.holoLabels.append(label)
			self.mp.holoNum = len(self.mp.holoLabels)			
			self.measHoloCtrl.addHologram(label, self.slm.getHologramObject(), True)
			
			self.measHoloCtrlHo.addHologram(label, self.slmHo.getHologramObject(), True)
			
		info('Total holograms = '+ str(len(self.measHoloCtrl.holograms)))
#		info(self.measHoloCtrl.holograms)
	
	def addMeasHolo(self):
		"""
		adds the currently active hologram to the measHolo Ctrl and gives it an 
		appropiate name
		"""
		
		label = ''
		if self.hpStedSlmBlocked:
			label = label + "STED: Blocked"
		else:
			label = label + "STED: " + self.hpSted.getHoloLabel() 
			
		if self.hpExSlmBlocked:
			label = label + " -- Ex: Blocked"
		else:
			label = label + " -- Ex: " + self.hpEx.getHoloLabel()
	#-------- NEU 2018.07.05 ----
		if self.hp2PSlmBlocked:
			label = label + " -- 2P: Blocked"
		else:
			label = label + " -- 2P: " + self.hp2P.getHoloLabel()
			
		self.mp.holoLabels.append(label)
		self.mp.holoNum = len(self.mp.holoLabels)
		self.measHoloCtrl.addHologram(label, self.slm.getHologramObject(), True)

		info(len(self.measHoloCtrl.holograms))
		info(self.measHoloCtrl.holograms)
	#-------- NEU 2018.07.05 ----
		self.measHoloCtrlHo.addHologram(label, self.slmHo.getHologramObject(), True)
		
		
		
	def removeMeasHolo(self, labels):
		"""
		remove saved measurement hologram
		
		label: list of labels to remove 
		"""
		for label in labels:
			if label in self.mp.holoLabels:
				self.mp.holoLabels.remove(label)
				self.mp.holoNum = self.mp.holoNum-1
				self.measHoloCtrl.removeHologram(label)
	#-------- NEU 2018.07.05 ----
				self.measHoloCtrlHo.removeHologram(label)
	
	
	def getMeasStagePos(self, flag):
		if flag.lower() == 'start':
			self.setMeasPar('startPos', self.stage.position)
		if flag.lower() == 'stop':
			self.setMeasPar('stopPos', self.stage.position)
	
	def getMeasGalvoPos(self, flag):
		if flag.lower() == 'start':
			self.setMeasPar('galvoStart', self.galvoPos.position)
		if flag.lower() == 'stop':
			self.setMeasPar('galvoStop', self.galvoPos.position)
			
	def getMeasExcPower(self):
		self.setMeasPar('powerExc', self.excLaser.getLaserPower())
		
	def getMeasStedPower(self):
		self.setMeasPar('powerSTED', self.stedLaser.getLaserCurrent())
	
	
	def showMeasStack(self):
		
		if self.mp.stack != []:
			w = Wave.easyWave(data=[self.mp.stack])
			autoPlot(w,0)
		else:
			M.Core.warning("No image stack to plot.")
	
	
	def abortMeasurement(self):
		if self.mp.measurementRunning:
			self.mp.abortMeasurement = True
			self.updateControlWindow('Measurement')

	def readFlirTriggerMode(self, mode):
		if mode.lower() == 'software':
			self.setMeasPar('flirTriggerMode', 'software')
		elif mode.lower() == 'hardware':
			self.setMeasPar('flirTriggerMode', 'hardware')
		else:
			M.getApp().warning("Flir Trigger mode '" + mode + "' not known")
	
	def setFlirTriggerMode(self):
		self.camFlir.setTriggerMode(self.mp.flirTriggerMode.lower())	
				
	def startCleaning(self):
		self.mp.cleanThread = thr.Thread(target=self._startCleaning)
		self.mp.cleanThread.start()
			
	def _startCleaning(self):
		'''
		only for console testing
		from MicroscopyPython import Settings
		from MicroscopyPython import NIDAQmx
		NIDAQSwitchArray = NIDAQmx.DigitalSwitchArray(Settings.NIDAQmx.DigitalSwitchArray.LabB4Yatish)
		NIDAQSwitchArray.switchOn(1, True)
		'''
		relay1Pin = 0
		relay2Pin = 1
		
		if self.mp.numCycles == 0:
			info('Emptying sample chamber. Wait!')
			self.NIDAQSwitchArray.switchOn(relay2Pin, False)
			self.NIDAQSwitchArray.switchOn(relay1Pin, True)
			sleep(35)
		elif self.mp.numCycles == -1:
			info('Filling sample chamber. Wait!')
			self.NIDAQSwitchArray.switchOn(relay2Pin, True)
			self.NIDAQSwitchArray.switchOn(relay1Pin, False)
			sleep(28)
		else:
			for _ in range(self.mp.numCycles):
				info('Cleaning cycle # : '+ str(_+1)+'/'+str(self.mp.numCycles))
				info('Emptying sample chamber. Wait!')
				self.NIDAQSwitchArray.switchOn(relay2Pin, False)
				self.NIDAQSwitchArray.switchOn(relay1Pin, True)
				sleep(35)		
				info('Filling sample chamber. Wait!')
				
				self.NIDAQSwitchArray.switchOn(relay2Pin, True)
#				info('relay2 on')
				self.NIDAQSwitchArray.switchOn(relay1Pin, False)
#				info('relay1 off')
				sleep(28)
		
		info('Cleaning Done!')
		self.NIDAQSwitchArray.switchOn(relay2Pin, False)
		self.NIDAQSwitchArray.switchOn(relay1Pin, False)	

	def startFillingChamber(self):
		self.mp.fillChamberThread = thr.Thread(target=self._startFillingChamber)
		self.mp.fillChamberThread.start()
		
	def _startFillingChamber(self):#
		
		relay1Pin = 0
		relay2Pin = 1
		
		info('Filling sample chamber. Wait!')
		
		self.NIDAQSwitchArray.switchOn(relay2Pin, True)
#				info('relay2 on')
		self.NIDAQSwitchArray.switchOn(relay1Pin, False)
#				info('relay1 off')
		sleep(self.mp.fillDuration) # in seconds
		self.NIDAQSwitchArray.switchOn(relay2Pin, False)
		self.NIDAQSwitchArray.switchOn(relay1Pin, False)	
#	def saveAlignedRing(self):
#		self.mp.ringSavingThread = thr.Thread(target=self._saveAlignedRing)
#		self.mp.ringSavingThread.start()
		
#	def _saveAlignedRing(self):
#		'''
#		To save the initial ring which is well aligned at the beginning of an experiment
#		Also, fits an ellipse to that ring and finds out the centre coordinates
#		'''
#		self.camFlir.setTriggerMode('software')
#		self.node_softwaretrigger_cmd = self.camFlir.grabImageOnTrigger()	
#		self.node_softwaretrigger_cmd.Execute()
#		self.camPtr=self.camFlir.getCamPointer()
#		frame = self.camPtr.GetNextImage(1000)
#		self.mp.alignedRing = frame.GetNDArray().astype('uint16')
#		frame.Release()
##		info('here')
#		frameMask = self.mp.alignedRing > self.autoAlignRingPar["ringThreshold"] * N.max(self.mp.alignedRing)
#		ptList = N.where(frameMask != 0)
#		
#		[z, a, b, alpha] = fitEllipse.fitellipse(ptList, 'linear')
#		
#		self.mp.ellipseFitX,self.mp.ellipseFitY = fitEllipse.calcEllipse(z,a,b,alpha,Nb=50)
#		
#		self.mp.alignedRingCenter = z
#		
##		plt.ioff()
#		plt.figure(1)
#		plt.imshow(frameMask)
#		plt.plot(self.mp.ellipseFitY, self.mp.ellipseFitX, 'y')
#		plt.xlim(0,self.mp.alignedRing.shape[0])
#		plt.ylim(0,self.mp.alignedRing.shape[1])
#		plt.title('z = ' + str("%0.2f" %z[0])+ ', ' + str("%0.2f" %z[1]))
#		plt.draw()
		
	def genSpiralScanPoints(self):
		[y, z, x] = N.asarray(self.mp.startPos)
		[dy, dz, dx] = N.asarray(self.mp.deltaPos)
		
		info('startPos: ' + str(self.mp.startPos))
		info('deltaPos: ' + str(self.mp.deltaPos))
		
		pos=N.zeros((int((2*self.mp.num_squares+1)**2+1),3), dtype=float)
		
		for j in range(2):
			pos[j] = y, z+dz, x
			
		j+=1
		for i in range(1, self.mp.num_squares + 1):
			x-=dx
			y+=0
			pos[j] = y, z, x
			j+=1
			
			for _ in range(2*i-1):
				x+=0
				y-=dy
				pos[j] = y, z, x
				j+=1
			
			for _ in range(2*i):
				x+=dx
				y+=0
				pos[j] = y, z, x
				j+=1
			
			for _ in range(2*i):
				x+=0
				y+=dy
				pos[j] = y, z, x
				j+=1
			
			for _ in range(2*i):
				x-=dx
				y+=0
				pos[j] = y, z, x
				j+=1
		
		return pos

	def startCustomScan(self):
		self.mp.measThread = thr.Thread(target=self._startCustomScan)
		self.mp.measThread.start()
				
	def _startCustomScan(self):
		self.setMeasPar('measurementRunning', True)
		
		#close shutter to be safe 
#		self.shutter.close()

		if bool(self.mp.initialIndex) and self.mp.inTandemMode == True:
			self.setWheelPos(self.mp.fluoPos)
					
		#prepare measurent
		if not self.prepareMeasurementAreaMode(): # Prepares NIDAQ, stages and galvo
			M.getApp().warning('Measurement WARNING: Preparation went wrong. Abort!')
			self.finalizeMeasurement()
			return
		
#		#compute anaOut data
#		self.calcAnaOutDataAreaMode()
#		self.calcAnaOutDataAreaModeSlow(1)
									
		#---  start measurement ---

		#initialize camera acquisition first
		self.mp.syncEventStackAcquired.clear()
		
#		self.mp.numFramesPerHolo = int(self.mp.numSteps+1)
#		self.mp.numFrames = self.mp.numFramesPerHolo * self.mp.holoNum
		self.mp.numFrames = int((2*self.mp.num_squares+1)**2)
		self.mp.currentFrame = 0
		
		# try starting the acquisition, if failing -> stop 
		if not self.camFluo.startAcquisitionSeries(self.mp.numFrames):
			self.finalizeMeasurement()
			return
		
		#start polling for new frames
		self.camFluo.acquisitionReadyEvent.clear()
		self.camFluo.waitForAcquisitionSeries(timeout = int(10E3))
		
#		if self.mp.record_BFP and self.mp.repeatFlirFlag: # repeatFlirFlag tells whether multiple acquisition are needed
#			self.camPtr=self.camFlir.getCamPointer()
#			self.camFlir.prepareFlirAcquisition()
#			self.node_softwaretrigger_cmd = self.camFlir.grabImageOnTrigger()
#			self.camFlir.prepareFlirAcquisition()
#			info('first flir stack measurement starts now')
#			self.mp.repeatFlirFlag = False
			
		if self.mp.record_BFP:
			self.setFlirTriggerMode()
			self.node_softwaretrigger_cmd = self.camFlir.grabImageOnTrigger()
			self.mp.numFramesFlir = int((2*self.mp.num_squares+1)**2)
#			self.mp.num_scan_x = int(self.mp.numFramesFlir//2)
			self.mp.pos = self.genSpiralScanPoints()
			self.camFlir.currentFlirBuffer = 0
			self.mp.currentFlirFrame = 0
			self.camFlir.flirFrameBuffer = []
			self.camFlir.numFlirBuffers = self.mp.numFramesFlir

			self.camFlir.acquisitionReadyEvent.clear()
			self.camFlir.waitForAcquisitionSeries(timeout = int(self.mp.flirTimeOut))
			
		#start storing fresh frames to RAM
		self.mp.syncEventStackAcquired.clear()
		self.storeFrameSeriesInRamAndDisk(self.mp.measMode + self.mp.fileNameSupplement)
		self.mp.hdf5FilePrefix = strftime('%Y-%m-%d %H-%M-%S ')
		self.saveXMLfile(self.mp.numFrames, self.mp.deltaPos[0]*1E6, self.mp.measMode)
		
		#check whether to abort measurement
		if self.mp.abortMeasurement:
			self._abortMeasurement()
			return
		
		#reset log arrays
		self.mp.framePositions = []
		self.mp.galvoPositions = []
		self.mp.frameCycleTimes = []
		self.mp.holoInd = []
		
		info('subsequent flir stack measurement starts now')	
		
		
		if self.mp.record_BFP:
			self.mp.syncEventFlirStackAcquired.clear()
			self.storeFlirCustomStackInThread()
			
		counter = 0
		
		#compute anaOut data
		# NIDAQ objects are created only the first time unlike previously where new objects were created each time under 'prepareMeasurementLightSheet'
		if self.mp.initialIndex == 1:
			self.calcAnaOutDataAreaMode()
			
		self.prepareNIDAQTasksAreaMode()	
		
		#meaurement loop
		M.getApp().info('Measurement info: Start measurement')
		
			
		for loc in range(self.mp.numFramesFlir+1):
			counter = counter + 1
			self.mp.anaOut.setData(self.mp.anaOutData,autostart=False)
			self.mp.framePositions.append(N.asarray(self.mp.pos[loc,:]))
			
			#display hologram and wait till it's displayed
			self.mp.syncEventHoloReady.clear()
			self.measHoloCtrl.displayHologramList( \
					self.mp.holoLabels[self.mp.activeHolo], waitFor=self.mp.waitHolo, \
					callbackFunc=self._holoThreadFinished)
			self.mp.syncEventHoloReady.wait() # wait for the Hamamatsu hologram to be displayed

			self.mp.syncEventHoloHoReady.clear() # clear flag if Holoeye thread
			self.measHoloCtrlHo.displayHologramList( \
					self.mp.holoLabels[self.mp.activeHolo], waitFor=self.mp.waitHolo, \
					callbackFunc=self._holoHoThreadFinished)					
			self.mp.syncEventHoloHoReady.wait() # wait for the Holoeye hologram to be displayed

			#trigger cam and move mirror
			self.mp.anaOut.stop()
			self.mp.anaOut.start()
# =============================================================================
			if self.mp.record_BFP:
			# here comes the flir cam methods
				time_before_capture = clock()
				self.node_softwaretrigger_cmd.Execute()
				info('Measurement info: BFP ring #'+str(counter)+' took {:0.1f} ms'.format((clock() - time_before_capture)*1e3))
# =============================================================================						
			#wait for exposure finished
			self.mp.syncEventExposureFinished.wait() # Wait for Orca output trigger on FIRE port	
			M.getApp().info('Measurement info: Exposure finished (Frame ' + str(counter) + ')')	
			
			self.mp.syncEventARMHigh.wait()# wait for the camera

			M.getApp().info('Measurement info: Camera ready for new frame')
			
			#check whether to abort measurement
			if self.mp.abortMeasurement:
				self._abortMeasurement()
				return
			
			#in case of last stage position don't wait for stage movement etc. to complete 
			if loc == self.mp.numFramesFlir:	
				self.mp.syncEventARMHigh.wait() # wait for NIDAQ output to finish before leaving nested loop
#				M.getApp().info('Measurement info: Camera ready for new frame')
				break
				
			#move stage (and/or change holo)
			self.mp.syncEventStageMovementDone.clear()
			self.moveStageInThread(N.asarray(self.mp.pos[loc,:])) # make it 0 from 1 for keeping the plane stationary
			
			self.mp.syncEventARMHigh.wait()
			M.getApp().info('Measurement info: Camera ready for new frame')
						
			#wait for stage movement and readout to be finished
			self.mp.syncEventStageMovementDone.wait()
			M.getApp().info('Measurement info: Stage movement finished')	
			
				
		#wait for frame series acquistion to be finished in extra thread
		self.camFluo.acquisitionReadyEvent.wait()							
		self.camFluo.acquisitionReadyEvent.clear()
		M.getApp().info('Measurement info: All frames acquired')
				
		#block lasers
		laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, args=(True,True))
		laserBlockThread.start()
		
		if self.mp.record_BFP:
			self.camFlir.acquisitionReadyEvent.wait()
			self.camFlir.acquisitionReadyEvent.clear()
			M.getApp().info('Measurement info: All Flir frames acquired')
		#stop polling, etc.
		self.killNIDAQTasks()
		
		#wait for stack acquicisition to be transmitted to RAM
		M.getApp().info('Measurement info: Frames are now stored. Be patient :-)!')
		self.mp.syncEventStackAcquired.wait()
		self.mp.syncEventStackAcquired.clear()
		M.getApp().info('Measurement info: All frames in RAM and disk')
		
		if N.max(self.mp.stack) > 53200:
			self.setMeasPar('lastStackState', 'Last Stack OVEREXPOSED')
			M.getApp().warning('!!! --- Measurement info: Stack overexposed --- !!!')
		else:
			self.setMeasPar('lastStackState', 'Last Stack OK')
	
		if self.mp.record_BFP:
			info('Wait! Saving HDF5 file for Flir frames')
			self.mp.syncEventFlirStackAcquired.wait()
			self.mp.syncEventFlirStackAcquired.clear()
			M.getApp().info('Measurement info: All Flir frames saved')
						
		# reset events to avoid complications if measurement routine is restarted
		if self.mp.syncEventExposureFinished.isSet():
			self.mp.syncEventExposureFinished.clear()
		if self.mp.syncEventARMHigh.isSet():
			self.mp.syncEventARMHigh.clear()
	
		#finalize measurement
		self.finalizeMeasurement()

	def storeFlirCustomStackInThread(self):
		self.mp.storeFlirStackThread = thr.Thread(target=self._storeFlirCustomStack)
		self.mp.storeFlirStackThread.start()		
		
	def _storeFlirCustomStack(self):		
		flirFrameShape = (self.camFlir.height, self.camFlir.width)
		
		current_time = strftime("%H-%M-%S", localtime())
		filename = "Flir_stack_" + current_time
				#prepare hdf5 file
		self.mp.flirhdf5Stack = HDF5ImageStack.HDF5ImageStack(filename, \
										flirFrameShape, dtype = N.uint16, \
										complevel = self.mp.hdf5compLevel,
										expectedrows=self.mp.numFramesFlir)
		
#		self.mp.flirStack = N.empty((self.mp.numFramesFlir , self.camFlir.height, self.camFlir.width), dtype='uint16')
		self.mp.flirStack = N.empty((self.mp.numFramesFlir , self.camFlir.height, self.camFlir.width), dtype='uint16')
#		self.saveXMLfile(self.mp.numFrames, self.mp.deltaPos[0]*1E6, 'CustomAreaMode')
		###################
		toWrite = 0
#		info('self.mp.currentFlirFrame' + str(self.mp.currentFlirFrame))
#		info('self.camFlir.currentFlirBuffer' + str(self.camFlir.currentFlirBuffer))
		info('total no. of flir frames: '+ str(self.mp.numFramesFlir))
		while self.mp.currentFlirFrame < self.mp.numFramesFlir:
			#sleep(self.camFluo.getReadoutTime()) # wait for the frame to be recorded before string to HDD
#			info(self.mp.currentFlirFrame)
			if self.mp.abortMeasurement:
				break # if the flag was set no further frames are captured
			
			frame2D = self.camFlir.getDataFromSeries(self.mp.currentFlirFrame)
			
			if frame2D is not None:
				
#				self.mp.flirStack[self.mp.currentFlirFrame, :, :]=frame2D
				self.mp.flirStack[toWrite, :, :]=frame2D
				info('Ring # '+str(self.mp.currentFlirFrame + 1)+' put in Flir Stack!!')
				self.mp.currentFlirFrame += 1
				toWrite += 1
				
			if self.mp.currentFlirFrame == self.mp.numFramesFlir:
				info('it is set')
				self.camFlir.acquisitionReadyEvent.set()	
#		self.mp.flirhdf5Stack.append( self.mp.flirStack )
#			
#		
#		self.mp.flirhdf5Stack.close()
#		self.mp.syncEventFlirStackAcquired.set()
#		M.getApp().info("Measurement info: FLIR HDF5 stack closed!")
			
	def startMeasurement(self):
		
		if self.mp.measurementRunning:
			M.getApp().warning('Measurement already running. Wait for this one to finish!')
			return
		
		if self.mp.measMode.lower() == 'scan':
			self.startScan()	
			
		if self.mp.measMode.lower() == 'confocal':
			self.startConfocal()
			
		if self.mp.measMode.lower() == 'lightsheetmode':
			self.startLightSheetMode()
				
		if self.mp.measMode.lower() == 'areamode':
			self.startAreaMode()
			
		if self.mp.measMode.lower() == 'customareamode':
			self.startCustomScan()
	

	def startLightSheetMode(self):
		self.mp.measThread = thr.Thread(target=self._startLightSheetMode)
		self.mp.measThread.start()
			
		
	def _startLightSheetMode(self):
		
		self.setMeasPar('measurementRunning', True)
		
		#close shutter to be safe 
#		self.shutter.close()
		
#		if bool(self.mp.initialIndex) and self.mp.inTandemMode == True:
		self.setWheelPos(self.mp.fluoPos)
		

		if self.mp.rotateSample:
			try:
				self.rotator.open(updateGUI = False)
				info('rotator open')
			except:
				info('rotator already open!!!')
				pass
			
		#prepare measurent
		info('subsequent flir stack measurement starts now')	
		self.mp.num_scan_x = 64 #int(self.camFluo.chipSize[0]/self.mp.slitWidth) # due to 390rings/6planes=65
		
		num_scan_y = 64
		
		if not self.prepareMeasurementLightSheet(): # Prepares NIDAQ, stages and galvo
			M.getApp().warning('Measurement WARNING: Preparation went wrong. Abort!')
			self.finalizeMeasurement()
			return
		if self.mp.laserModulation:
			self.setCoboltAnaMod(1)
			
#		#compute anaOut data
#		self.calcAnaOutDataLightSheet()  
									
		#---  start measurement ---

		#initialize camera acquisition first
		self.mp.syncEventStackAcquired.clear()
		
		self.mp.numFramesPerHolo = int(self.mp.numSteps+1)
		self.mp.numFrames = self.mp.numFramesPerHolo * self.mp.holoNum
		self.mp.currentFrame = 0
		
		# try starting the acquisition, if failing -> stop 
		if not self.camFluo.startAcquisitionSeries(self.mp.numFrames):  # basically checks if the size of stack would exceed 20GB memory
			self.finalizeMeasurement()
			return
		
		#start polling for new frames
		self.camFluo.acquisitionReadyEvent.clear()
		self.camFluo.waitForAcquisitionSeries(timeout = int(10E3))
		
#		self.useFlir()

		# the conditional below runs only for the first acquisition
#		if self.mp.record_BFP and self.mp.repeatFlirFlag: # repeatFlirFlag tells whether multiple acquisition are needed
#			self.camPtr=self.camFlir.getCamPointer()
#			self.node_softwaretrigger_cmd = self.camFlir.grabImageOnTrigger() # not really used if triggered via hardware
#			self.camFlir.prepareFlirAcquisition()
#			info('first flir stack measurement starts now')
#			self.mp.repeatFlirFlag = False
#			
#		if self.mp.record_BFP:
#			self.camFlir.acquisitionReadyEvent.clear()
#			self.camFlir.waitForAcquisitionSeries(timeout = int(self.mp.flirTimeOut))


		
		if self.mp.record_BFP:
			self.setFlirTriggerMode()
			self.node_softwaretrigger_cmd = self.camFlir.grabImageOnTrigger()
			self.mp.numFramesFlir = num_scan_y * (self.mp.num_scan_x) * len(self.measHoloCtrl.holograms)
			self.camFlir.currentFlirBuffer = 0
			self.mp.currentFlirFrame = 1
			self.camFlir.flirFrameBuffer = []
			self.camFlir.numFlirBuffers = self.mp.numFramesFlir

			self.camFlir.acquisitionReadyEvent.clear()
			self.camFlir.waitForAcquisitionSeries(timeout = int(self.mp.flirTimeOut))
			
		#start storing fresh frames to RAM
		self.mp.syncEventStackAcquired.clear()
		self.mp.hdf5FilePrefix = strftime('%Y-%m-%d %H-%M-%S ')
		self.storeFrameSeriesInRamAndDisk(self.mp.measMode + self.mp.fileNameSupplement)
		
#		self.saveXMLfile(self.mp.numFrames, self.mp.deltaPos[0]*1E6, self.mp.measMode)
		#check whether to abort measurement
		if self.mp.abortMeasurement:
			self._abortMeasurement()
			return
		
		#reset log arrays
		self.mp.framePositions = []
		self.mp.galvoPositions = []
		self.mp.frameCycleTimes = []
		self.mp.holoInd = []
		
		# self.generateWorkingDirectoryByDate()
#		self.camFlir.prepareFlirAcquisition()

#		height = self.camFlir.getFrameSizeFromCamera()[0]
#		width = self.camFlir.getFrameSizeFromCamera()[1]
#		self.height = 32*19
#		self.width = 32*19
		
		#compute anaOut data
		# NIDAQ objects are created only the first time unlike previously where new objects were created each time under 'prepareMeasurementLightSheet'
#		if self.mp.initialIndex == 1:
#			self.calcAnaOutDataLightSheet_slow()
#			self.calcAnaOutDataLightSheet()

		self.prepareNIDAQTasksLightSheetMode_slow()	
#		self.prepareNIDAQTasksLightSheetMode()
		
		if self.mp.record_BFP:
			self.mp.syncEventFlirStackAcquired.clear()
			if self.mp.recordFlirAvgStack:
				self.storeAveragedFlirStackInThread()
#				self.storeI_krStackInThread()
			elif self.mp.recordBeadsFlirStack:
				self.storeBeadsFlirStackInThread()
			else:
				self.storeFlirStackInThread()

		counter = 0
		
		#meaurement loop
		M.getApp().info('Measurement info: Start measurement')
		
		if self.mp.changeHoloAfterEachFrame:
			
			for self.stageIt in range(self.mp.numFramesPerHolo):
				
				for self.mp.activeHolo in range(self.mp.holoNum):
#					if self.mp.record_BFP:
#						self.mp.syncEventFlirInStack.clear()
					self.killNIDAQTasks()
					self.prepareNIDAQTasksLightSheetMode()
					counter = counter + 1
					if counter%9 == 1 and counter < 575: #64*9=576
						self.setOrcaParameters_slow()
						self.calcAnaOutDataLightSheet()
						self.mp.anaOut_slow.setData(self.mp.anaOutDataExc_slow,autostart=False)
					else:
						self.setOrcaParameters_fast()
						self.calcAnaOutDataLightSheet()
						self.mp.anaOut.setData(self.mp.anaOutDataExc,autostart=False)
						

#					if self.mp.useBothLasers:
#						if counter%2 == 1:
#							self.mp.anaOut.setData(self.mp.anaOutDataExc,autostart=False)
#						else:
#							self.mp.anaOut.setData(self.mp.anaOutDataSted,autostart=False)
#					else:
#						self.mp.anaOut.setData(self.mp.anaOutDataExc,autostart=False)
#					if self.mp.laserModulation:
#						self.setLightsheetAnalogDataToDAQ()
#						if counter%2 == 1:
#							self.mp.coboltState = True
#							self.stedLaser.setLaserOff()
#						else:
#							self.mp.coboltState = False
#							self.stedLaser.setLaserOn()
					
					#log time at which this frame cycle was started
					self.mp.frameCycleTimes.append(clock())
					#log current stage position and holoIndex for this frame
					self.mp.framePositions.append(N.asarray(self.mp.startPos) + (self.stageIt)*N.asarray(self.mp.deltaPos))
					self.mp.galvoPositions.append(self.mp.galvoStart[0])
					self.mp.holoInd.append(self.mp.activeHolo)
					
					#display hologram and wait till it's displayed
					self.mp.syncEventHoloReady.clear()
					self.measHoloCtrl.displayHologramList( \
							self.mp.holoLabels[self.mp.activeHolo], waitFor=self.mp.waitHolo, \
							callbackFunc=self._holoThreadFinished)
					self.mp.syncEventHoloReady.wait() # wait for the Hamamatsu hologram to be displayed
	#-------- NEU 2018.07.12 ----
					self.mp.syncEventHoloHoReady.clear() # clear flag if Holoeye thread
					self.measHoloCtrlHo.displayHologramList( \
							self.mp.holoLabels[self.mp.activeHolo], waitFor=self.mp.waitHolo, \
							callbackFunc=self._holoHoThreadFinished)					
					self.mp.syncEventHoloHoReady.wait() # wait for the Holoeye hologram to be displayed
				
					#trigger cam and move mirror and open shutter
#					self.mp.anaOut.stop()
#					self.mp.anaOut_slow.stop()
#					self.shutter.open()		# open shutter for light exposure
#					timeShutterOpens = clock()
					timeOrcaTriggered = clock()
					if counter%9 == 1 and counter < 575:
						self.mp.anaOut_slow.start()
					else:
						self.mp.anaOut.start()
# =============================================================================
# =============================================================================
					#wait for exposure finished
					self.mp.syncEventExposureFinished.wait() # Wait for Orca output trigger on FIRE port	(not connected since Orca???)
					M.getApp().info('Measurement info: Exposure finished (Frame ' + str(counter) + ') in {:0.1f} ms'.format((clock()-timeOrcaTriggered)*1000))

					#in case of last frame of holo cycle don't wait for camera to be ready 
					if self.mp.activeHolo == self.mp.holoNum-1:	
						break
					
					self.mp.syncEventARMHigh.wait()
#					if self.mp.record_BFP:
#						self.mp.syncEventFlirInStack.wait()
#					if self.shutter._isOpen:
#						self.shutter.close()
#						M.getApp().info('Measurement info: Shutter closed after {:0.1f} ms'.format((clock()-timeShutterOpens)*1000))
					M.getApp().info('Measurement info: Camera ready for new frame')
					
					#check whether to abort measurement
					if self.mp.abortMeasurement:
						self._abortMeasurement()
						return
					
				"""# set block hologram here! else sample will be illuminated during stage movement (slow!!)
				#block lasers
				laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, args=(True,True))
				laserBlockThread.start()	"""
				
				#in case of last stage position don't wait for stage movement etc. to complete 
				if self.stageIt == self.mp.numFramesPerHolo-1:	
					self.mp.syncEventARMHigh.wait() # wait for NIDAQ output to finish before leaving nested loop
#					if self.mp.record_BFP:
#						self.mp.syncEventFlirInStack.wait()
#					if self.shutter._isOpen:
#						self.shutter.close()
#						M.getApp().info('Measurement info: Shutter closed after {:0.1f} ms'.format((clock()-timeShutterOpens)*1000))
					M.getApp().info('Measurement info: Camera ready for new frame')
					break
					
				#move stage (and/or change holo)
				self.mp.syncEventStageMovementDone.clear()
				self.moveStageInThread(N.asarray(self.mp.startPos) + (self.stageIt+1)*N.asarray(self.mp.deltaPos))
				
				self.mp.syncEventARMHigh.wait()
#				self.stedLaser.setLaserOff()
#				if self.mp.record_BFP:
#					self.mp.syncEventFlirInStack.wait()
#				if self.shutter._isOpen:
#					self.shutter.close()
#					M.getApp().info('Measurement info: Shutter closed after {:0.1f} ms'.format((clock()-timeShutterOpens)*1000))
				M.getApp().info('Measurement info: Camera ready for new frame')
							
				#wait for stage movement and readout to be finished
				self.mp.syncEventStageMovementDone.wait()
				M.getApp().info('Measurement info: Stage movement finished')
				
				
		else:
			
			for self.mp.activeHolo in range(self.mp.holoNum):
				info('starts in the second one')
				#display Hamamatsu hologram
				self.mp.syncEventHoloReady.clear()
				self.measHoloCtrl.displayHologramList( \
						self.mp.holoLabels[self.mp.activeHolo], waitFor=self.mp.waitHolo, \
						callbackFunc=self._holoThreadFinished)
	#-------- NEU 2018.07.12 ----
				#display Holoeye hologram
				self.mp.syncEventHoloHoReady.clear()
				self.measHoloCtrlHo.displayHologramList( \
						self.mp.holoLabels[self.mp.activeHolo], waitFor=self.mp.waitHolo, \
						callbackFunc=self._holoHoThreadFinished)
			
				for stageIt in range(self.mp.numFramesPerHolo):
#					if self.mp.record_BFP:
#						self.mp.syncEventFlirInStack.clear()
#					timeLoopStarts = clock()
#					self.killNIDAQTasks()   # think about how to make it faster

					counter = counter + 1
					
					if counter%9==2:
						self.killNIDAQTasks()
						self.prepareNIDAQTasksLightSheetMode()
						info('fast starts')
						
					if counter%9 == 1 and counter < 575: #64*9=576
						self.killNIDAQTasks()
						self.prepareNIDAQTasksLightSheetMode_slow()
						
						self.camFluo.setExposureTime(self.mp.tExp_slow)
						self.mp.slitSpeed = self.mp.slitWidth * self.camFluo.magnification[0] / self.camFluo.getExposureTime()
						self.camFluo.setLightsheetSpeed(self.mp.slitSpeed * self.camFluo.pixelSize / N.abs(self.camFluo.magnification[0]))
						if self.mp.laserModulation:
							self.mp.anaOut.setData(self.mp.anaOutDataExcLow,autostart=False)
						else:
							self.mp.anaOut.setData(self.mp.anaOutDataExc_slow,autostart=False)
							
						info('slow')
					else:
						self.camFluo.setExposureTime(self.mp.tExp)
						self.mp.slitSpeed = self.mp.slitWidth * self.camFluo.magnification[0] / self.camFluo.getExposureTime()
						self.camFluo.setLightsheetSpeed(self.mp.slitSpeed * self.camFluo.pixelSize / N.abs(self.camFluo.magnification[0]))
						if self.mp.laserModulation:
							self.mp.anaOut.setData(self.mp.anaOutDataExcHigh,autostart=False)
						else:
							self.mp.anaOut.setData(self.mp.anaOutDataExc,autostart=False)
							
						info('fast')
						
#					if self.mp.laserModulation:
#						self.setLightsheetAnalogDataToDAQ()
#						if counter%2 == 1:
#							self.mp.coboltState = True
#							self.stedLaser.setLaserOff()
#						else:
#							self.mp.coboltState = False
#							self.stedLaser.setLaserOn()
										
					#log time at which this frame cycle was started
					self.mp.frameCycleTimes.append(clock())
					#log current stage position and holoIndex for this frame
					self.mp.framePositions.append(N.asarray(self.mp.startPos) + (stageIt)*N.asarray(self.mp.deltaPos))
					self.mp.holoInd.append(self.mp.activeHolo)
				
					#wait for hologram to be displayed
					self.mp.syncEventHoloReady.wait() # wait for the Hamamatsu hologram to be displayed
					self.mp.syncEventHoloHoReady.wait() # wait for the Holoeye hologram to be displayed
				
					#trigger cam and move mirror

#					self.shutter.open()
#					timeShutterOpens = clock()
					timeOrcaTriggered = clock()

					self.mp.anaOut.start()
#					self.moveStageOutsideForLoop()
					#wait for exposure finished
					self.mp.syncEventExposureFinished.wait() # Wait for Orca output trigger on FIRE port
					M.getApp().info('Measurement info: Exposure finished (Frame ' + str(counter) + ') in {:0.1f} ms'.format((clock()-timeOrcaTriggered)*1000))
#					M.getApp().info('Measurement info: Exposure finished (Frame ' + str(counter) + ')' )					
					"""# TODO: set block hologram here! else sample will be illuminated during stage movement (slow!!)
					#block lasers
					laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, args=(True,True))
					laserBlockThread.start()"""
					#in case of last stage position doesn't wait for stage movement etc. to complete 
					if stageIt == self.mp.numFramesPerHolo-1:	
						break
					
#					M.getApp().info('Measurement info: Time taken before stage has moved {:0.1f} ms'.format((clock()-timeLoopStarts)*1000))
					self.mp.syncEventARMHigh.wait()  # Wait for ARM Signal i.e. ready for next frame
#					if self.mp.record_BFP:
#						self.mp.syncEventFlirInStack.wait()
#					if self.shutter._isOpen:
#						self.shutter.close()
#						M.getApp().info('Measurement info: Shutter closed after {:0.1f} ms'.format((clock()-timeShutterOpens)*1000))
					M.getApp().info('Measurement info: Camera and Mirror ready for new frame')	
					
					
					#move stage (and/or change holo)
					
					self.mp.syncEventStageMovementDone.clear()
#					startStageMovement = clock()
#					self.moveStageInThread(N.asarray(self.mp.startPos) + (stageIt+1)*N.asarray(self.mp.deltaPos))
					self.moveStageYaxisInThread(N.asarray(self.mp.startPos) + (stageIt+1)*N.asarray(self.mp.deltaPos))
					
					#wait for stage movement and readout to be finished
					self.mp.syncEventStageMovementDone.wait()
					M.getApp().info('Measurement info: Stage movement finished')
#					M.getApp().info('Measurement info: Stage moved in {:0.1f} ms'.format((clock()-startStageMovement)*1000))
#					M.getApp().info('Measurement info: Frame closed after {:0.1f} ms'.format((clock()-timeLoopStarts)*1000))
					#check whether to abort measurement
					if self.mp.abortMeasurement:
						self._abortMeasurement()	
						return			
						
				#in case of last frame of holo cycle don't wait for camera to be ready 
				if self.mp.activeHolo == self.mp.holoNum-1:
					self.mp.syncEventARMHigh.wait() # wait for NIDAQ output to finish before leaving nested loop
#					if self.mp.record_BFP:
#						self.mp.syncEventFlirInStack.wait()
#					if self.shutter._isOpen:
#						self.shutter.close()
#						M.getApp().info('Measurement info: Shutter closed after {:0.1f} ms'.format((clock()-timeShutterOpens)*1000))
					M.getApp().info('Measurement info: Camera ready for new frame')
					break
				
				
				self.mp.syncEventARMHigh.wait()  # Wait for ARM Signal i.e. ready for next frame
#				if self.mp.record_BFP:
#					self.mp.syncEventFlirInStack.wait()
#				if self.shutter._isOpen:
#					self.shutter.close()
#					M.getApp().info('Measurement info: Shutter closed after {:0.1f} ms'.format((clock()-timeShutterOpens)*1000))
				M.getApp().info('Measurement info: Camera and Mirror ready for new frame')			
				
				#move stage to start position
				self.mp.syncEventStageMovementDone.clear()
				self.setToOldStageVel() # resets stage velocity to permit fast movement to initial position
				self.moveStageInThread(self.mp.startPos)	
		
				#wait for stage movement and readout to be finished
				self.mp.syncEventStageMovementDone.wait()
				self.adaptStageVelToMeas() #set stage velocity again to 10x deltaPos/s to avoid vibrations
				M.getApp().info('Measurement info: Stage movement finished')
			
						
		#wait for frame series acquistion to be finished in extra thread
		self.camFluo.acquisitionReadyEvent.wait()							
		self.camFluo.acquisitionReadyEvent.clear()
		M.getApp().info('Measurement info: All Orca frames acquired')
							
		#block lasers
		laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, args=(True,False))
		laserBlockThread.start()
		
		self.killNIDAQTasks()		
		
		if self.mp.record_BFP:
			self.camFlir.acquisitionReadyEvent.wait()
			self.camFlir.acquisitionReadyEvent.clear()
			M.getApp().info('Measurement info: All Flir frames acquired')
#		stop polling, etc.

#		self.killNIDAQInputTask()
#		self.killNIDAQOutputTask()
		#wait for stack acquicisition to be transmitted to RAM

		
		M.getApp().info('Measurement info: Orca Frames are now stored. Be patient :-)!')
		self.mp.syncEventStackAcquired.wait()
		self.mp.syncEventStackAcquired.clear()
		M.getApp().info('Measurement info: All Orca frames in RAM and disk')		
		

#		if N.max(self.mp.stack) > 53200:
#			self.setMeasPar('lastStackState', 'Last Stack OVEREXPOSED')
#			M.getApp().warning('!!! --- Measurement info: Stack overexposed --- !!!')
#		else:
#			self.setMeasPar('lastStackState', 'Last Stack OK')
			
		if self.mp.record_BFP:
			info('Wait! Saving HDF5 file for Flir frames')
			self.mp.syncEventFlirStackAcquired.wait()
			self.mp.syncEventFlirStackAcquired.clear()
			M.getApp().info('Measurement info: All Flir frames saved')
		
		# reset events to avoid complications if measurement routine is restarted
		if self.mp.syncEventExposureFinished.isSet():
			self.mp.syncEventExposureFinished.clear()
			
		if self.mp.syncEventARMHigh.isSet():
			self.mp.syncEventARMHigh.clear()

		self.finalizeMeasurement()
		

			
#		if record_BFP:	
#			info('Wait! Saving HDF5 file for BFP-rings')
#			self.mp.syncEventFlirStackAcquired.wait()
#			self.mp.syncEventFlirStackAcquired.clear()
#			self.camFlir.finaliseFlirAcquisition()
			
#			self.saveFlirStack()
		#finalize measurement

			
		
	def storeBeadsFlirStackInThread(self):
		self.mp.storeBeadsFlirStackInThread = thr.Thread(target=self._storeBeadsFlirStack)
		self.mp.storeBeadsFlirStackInThread.start()		
		
#===============================================================================
	def _storeBeadsFlirStack(self):		
		"""
		was used for bead experiments
		"""
		#=======================================================================
		# flirFrameShape = (self.camFlir.height, self.camFlir.width)
		# 
		# current_time = strftime("%H-%M-%S", localtime())
		# filename = "Flir_stack_" + current_time
		#		#prepare hdf5 file
		# self.mp.flirhdf5Stack = HDF5ImageStack.HDF5ImageStack(filename, \
		#								flirFrameShape, dtype = N.uint16, \
		#								complevel = self.mp.hdf5compLevel,
		#								expectedrows=self.mp.numFramesFlir)
		#=======================================================================
		
#		num_gap_steps = int(round(50/self.mp.deltaPos[0]*10**6)) # 50 micron gap is required before next BFP-rings are recorded
		num_gap_steps=int(round(50/(N.abs(self.mp.deltaPos[0])*1E6)))
#		self.mp.flirStack = N.zeros((self.mp.numFramesFlir , self.camFlir.height, self.camFlir.width), dtype='uint16')
#		self.mp.flirStack = N.empty((self.mp.writeChunksFlir , self.camFlir.height, self.camFlir.width), dtype='uint16')
		self.mp.flirStackBeads = N.zeros((self.mp.num_scan_x *5*int(self.mp.numFramesPerHolo//num_gap_steps + 1) , self.camFlir.height, self.camFlir.width), dtype='uint16')
		
		###################
		toWrite = 1
		i = 0
#		info('self.mp.currentFlirFrame' + str(self.mp.currentFlirFrame))
#		info('self.camFlir.currentFlirBuffer' + str(self.camFlir.currentFlirBuffer))
		info('total no. of flir frames: '+ str(self.mp.numFramesFlir))
		while self.mp.currentFlirFrame < self.mp.numFramesFlir-1:
			#sleep(self.camFluo.getReadoutTime()) # wait for the frame to be recorded before string to HDD
#			info(self.mp.currentFlirFrame)
			if self.mp.abortMeasurement:
				break # if the flag was set no further frames are captured
			
			frame2D = self.camFlir.getDataFromSeries(self.mp.currentFlirFrame)
			
			
			if frame2D is not None:
				info('Ring # '+str(self.mp.currentFlirFrame + 1)+' was found!!')
#				self.mp.flirStack[self.mp.currentFlirFrame, :, :]=frame2D

				if self.mp.num_scan_x *num_gap_steps * i <= self.mp.currentFlirFrame <= self.mp.num_scan_x *num_gap_steps * i + self.mp.num_scan_x *5 - 1: 
					self.mp.flirStackBeads[toWrite, :, :]=frame2D
					info('Ring # '+str(toWrite + 1)+' put in Flir Stack!!')
					
					toWrite += 1
					
				self.mp.currentFlirFrame += 1	
				
#				self.camFlir.flirFrameBuffer.pop(0)
				if self.mp.currentFlirFrame == self.mp.num_scan_x *num_gap_steps * i + self.mp.num_scan_x *5:
					i+=1
			
			if self.mp.currentFlirFrame == self.mp.numFramesFlir-1:
				info('it is set')
				self.mp.syncEventFlirInStack.set()
				self.camFlir.acquisitionReadyEvent.set()	
#===============================================================================
				################################# ends here
#				info('self.mp.currentFlirFrame1: ' +str(self.mp.currentFlirFrame))
#===============================================================================
#				if toWrite == self.mp.writeChunksFlir:
#					self.mp.flirhdf5Stack.append( self.mp.flirStack )
#					lw = lw+toWrite
#					toWrite = 0	
#					info('a chunk of ' + str(lw) + ' Flir images is saved!!!' )
##				else:
##					if toWrite == self.mp.num_scan_x: #self.mp.writeChunksFlir:
##	#					self.mp.flirhdf5Stack.append( self.mp.flirStack[lw:lw+toWrite,:,:] )
##						self.mp.flirhdf5Stack.append( self.mp.flirStack )
##						lw = lw+toWrite
##						toWrite = 0	
## #						self.mp.syncEventFlirInStack.set()
##						info('a chunk of ' + str(lw) + ' Flir images is saved!!!' )					
#===============================================================================
#					
#		if toWrite > 0:
#			self.mp.flirhdf5Stack.append( self.mp.flirStack[lw:lw+toWrite,:,:] )

##		self.mp.flirhdf5Stack.append( self.mp.flirStack )
##		
##
##		
##		self.mp.flirhdf5Stack.close()
##		self.mp.syncEventFlirStackAcquired.set()
##		M.getApp().info("Measurement info: FLIR HDF5 stack closed!")
			
		
#	def saveFlirStack(self):
#		current_time = strftime("%H-%M-%S", localtime())
#		filename = "Flir_stack_" + current_time
#				#prepare hdf5 file
#		self.mp.flirhdf5Stack = HDF5ImageStack.HDF5ImageStack(filename, \
#										self.frameShape, dtype = N.uint16, \
#										complevel = self.mp.hdf5compLevel,
#										expectedrows=self.numFramesFlir)
#
#		self.mp.flirhdf5Stack.append( self.mp.flirStack )
#		self.mp.flirhdf5Stack.close()
#		M.getApp().info("Measurement info: FLIR HDF5 stack closed!")

	def storeFlirStackInThread(self):
		self.mp.storeFlirStackThread = thr.Thread(target=self._storeFlirStack)
		self.mp.storeFlirStackThread.start()		
		
	def _storeFlirStack(self):		
		"""
		used in general experiments
		"""
		
#		current_dir = os.getcwd()
#		parent_dir = os.path.dirname(current_dir)
#		output_dir = os.path.join(parent_dir, str(self.mp.hdf5FilePrefix) + '_Flir_frames')
#
#		# Create the file sub-directory
#		os.makedirs(output_dir)
		
		#create directory to write data to
#		os.chdir(output_dir)	
		#=======================================================================
		# flirFrameShape = (self.camFlir.height, self.camFlir.width)
		# 
		# current_time = strftime("%H-%M-%S", localtime())
		# filename = "Flir_stack_" + current_time
		#		#prepare hdf5 file
		# self.mp.flirhdf5Stack = HDF5ImageStack.HDF5ImageStack(filename, \
		#								flirFrameShape, dtype = N.uint16, \
		#								complevel = self.mp.hdf5compLevel,
		#								expectedrows=self.mp.numFramesFlir)
		#=======================================================================
		
#		self.mp.flirStack = N.zeros((self.mp.numFramesFlir , self.camFlir.height, self.camFlir.width), dtype='uint16')
		###################
#		info('self.mp.currentFlirFrame' + str(self.mp.currentFlirFrame))
#		info('self.camFlir.currentFlirBuffer' + str(self.camFlir.currentFlirBuffer))
		info('total no. of flir frames: '+ str(self.mp.numFramesFlir))
		while self.mp.currentFlirFrame < self.mp.numFramesFlir - 1:
			#sleep(self.camFluo.getReadoutTime()) # wait for the frame to be recorded before string to HDD
#			info(self.mp.currentFlirFrame)
			if self.mp.abortMeasurement:
				break # if the flag was set no further frames are captured
			
			frame2D = self.camFlir.getDataFromSeries(self.mp.currentFlirFrame)
			
			if frame2D is not None:
#				filename = os.path.join(output_dir, "image_{}".format(self.mp.currentFlirFrame))
				filename = "ring_%05d" %(self.mp.currentFlirFrame)
				frameToTIFF(frame2D, filename)
#				self.mp.flirStack[self.mp.currentFlirFrame, :, :]=frame2D
				info('Ring # '+str(self.mp.currentFlirFrame + 1)+' saved!!')
					
				self.mp.currentFlirFrame += 1	
				
			if self.mp.currentFlirFrame == self.mp.numFramesFlir - 1:
				info('it is set')
				self.mp.syncEventFlirInStack.set()
				self.camFlir.acquisitionReadyEvent.set()	
				self.mp.syncEventFlirStackAcquired.set()

	def storeAveragedFlirStackInThread(self):
		self.mp.storeAveragedFlirStackThread = thr.Thread(target=self._storeAveragedFlirStack)
		self.mp.storeAveragedFlirStackThread.start()
		
	def _storeAveragedFlirStack(self):		
		"""
		generally used for organoid experiments
		"""
		map_pixels_x = 64
		map_pixels_y = 64
		maxflirFrames = (self.mp.numFrames//map_pixels_y)*self.mp.num_scan_x*map_pixels_y
		factor = (self.mp.numFrames//map_pixels_y)*self.mp.num_scan_x # number of frames per column of 64x64
		info('factor = '+str(factor))
		grouping_factor_x = self.mp.num_scan_x//map_pixels_x
		info('grouping_factor_x = '+str(grouping_factor_x))
		self.mp.flirStackAvg = N.zeros((map_pixels_x*map_pixels_y , self.camFlir.height, self.camFlir.width), dtype='uint32')
		while True:
			if self.mp.abortMeasurement:
				break
			
			frame2D = self.camFlir.getDataFromSeries(self.mp.currentFlirFrame)
			index = map_pixels_x*(self.mp.currentFlirFrame//factor) + (self.mp.currentFlirFrame%self.mp.num_scan_x)//grouping_factor_x

			if frame2D is None:
				continue
				
			if self.mp.currentFlirFrame < maxflirFrames:
				self.mp.flirStackAvg[index, :, :] += frame2D
				info('Ring # '+str(self.mp.currentFlirFrame + 1)+' put in Flir Stack!!')
			
			self.mp.currentFlirFrame += 1
				
			if self.mp.currentFlirFrame == self.mp.numFramesFlir - 1:
				info('it is set')
				self.mp.syncEventFlirInStack.set()
				self.camFlir.acquisitionReadyEvent.set()
				break
			
	def calcBFP_ringCenter(self):
		'''calculates center array of shape [self.mp.num_scan_x,2]
		'''
		self.mp.BFPcenterArray = N.zeros((self.mp.num_scan_x , 2))
		self.mp.BFPradiusArray = N.zeros(self.mp.num_scan_x)
		self.mp.distance_from_center = N.zeros((self.mp.num_scan_x, self.camFlir.height, self.camFlir.width))
		x, y = N.indices((self.camFlir.height, self.camFlir.width))
		
		for ring in range(self.mp.num_scan_x):
			image = self.mp.flirStackForCenter[ring,:,:]
			flatfieldCorrected_alignedRing = flatfieldCorrection(image, 80)
			frameMask = flatfieldCorrected_alignedRing > self.autoAlignRingPar["ringThreshold"] * N.max(flatfieldCorrected_alignedRing)
			ptList = N.where(frameMask != 0)
			
			[z, a, _, _] = fitEllipse.fitellipse(ptList, 'linear', constraint = 'circle')
			info(z)
			self.mp.BFPcenterArray[ring,:] = z
			self.mp.BFPradiusArray[ring] = a
			self.mp.distance_from_center[ring,:] = N.sqrt((x - z[0]) ** 2 + (y - z[1]) ** 2)
			
	def storeI_krStackInThread(self):
		''' currently unused but could be used to directly record I_kr without recording bulky ring images
		'''
		self.mp.storeI_krStackThread = thr.Thread(target=self._storeI_krStack)
		self.mp.storeI_krStackThread.start()	
						
	def _storeI_krStack(self):
		"""
		generally used for organoid experiments where it's impossible to store over 200GB data in ram
		"""

		#=======================================================================
		# flirFrameShape = (self.camFlir.height, self.camFlir.width)
		# 
		# current_time = strftime("%H-%M-%S", localtime())
		# filename = "Flir_stack_" + current_time
		#	#prepare hdf5 file
		# self.mp.I_krhdf5Stack = HDF5ImageStack.HDF5ImageStack(filename, \
		#							flirFrameShape, dtype = N.uint16, \
		#							complevel = self.mp.hdf5compLevel,
		#							expectedrows=self.mp.numFramesFlir)
		#=======================================================================

		radii = N.arange(1, self.camFlir.width // 2 - 30)
		self.mp.I_krStack = N.zeros((1, self.mp.numFramesFlir , len(radii)), dtype='uint16')
		
#		self.mp.flirStack = N.empty((self.mp.writeChunksFlir , self.camFlir.height, self.camFlir.width), dtype='uint16')
		###################
#		info('self.mp.currentFlirFrame' + str(self.mp.currentFlirFrame))
#		info('self.camFlir.currentFlirBuffer' + str(self.camFlir.currentFlirBuffer))
		info('total no. of flir frames: '+ str(self.mp.numFramesFlir))
		while self.mp.currentFlirFrame < self.mp.numFramesFlir - 1:
			#sleep(self.camFluo.getReadoutTime()) # wait for the frame to be recorded before string to HDD
#			info(self.mp.currentFlirFrame)
			if self.mp.abortMeasurement:
				break # if the flag was set no further frames are captured
			
			frame2D = self.camFlir.getDataFromSeries(self.mp.currentFlirFrame)
	
			if frame2D is not None:
				distance_from_center = self.mp.distance_from_center[self.mp.currentFlirFrame%self.mp.num_scan_x,...]
				I_kr_mask = (distance_from_center[..., None] >= radii - 0.5) & (distance_from_center[..., None] < radii + 0.5)
				circle_sums = N.einsum('ij,ijr->r', frame2D, I_kr_mask)
				
				self.mp.I_krStack[0, self.mp.currentFlirFrame, :] = circle_sums
				info('Ring # '+str(self.mp.currentFlirFrame + 1)+' put in Flir Stack!!')
					
				self.mp.currentFlirFrame += 1	
				
			if self.mp.currentFlirFrame == self.mp.numFramesFlir - 1:
				info('it is set')
				self.mp.syncEventFlirInStack.set()
				self.camFlir.acquisitionReadyEvent.set()	
				
#===============================================================================
#	def saveFlirHdf5Stack(self):
#		'''
#		for saving flirStack in chunks; number of chunks = self.mp.num_scan_x
#		each chunk will have self.mp.num_scan_y + 1 images
#		'''
#		flirFrameShape = (self.camFlir.height, self.camFlir.width)
#		numFrameChunksFlir = int(self.mp.numFramesFlir/self.mp.num_scan_x)
#		for row in range(self.mp.num_scan_x):
#			info('wait! saving hdf5 file for row #'+str(row+1))
#			current_time = strftime("%H-%M-%S", localtime())
#			filename = "Flir_stack_" +str(row+1)+"_"+ current_time
#					#prepare hdf5 file
#			self.mp.flirhdf5Stack = HDF5ImageStack.HDF5ImageStack(filename, \
#											flirFrameShape, dtype = N.uint16, \
#											complevel = self.mp.hdf5compLevel,
#											expectedrows=numFrameChunksFlir)
#		
#			slices = range(row, self.mp.flirStack.shape[0], 64)
# #			new_image_stack = self.mp.flirStack[:, :, slices]
#			self.mp.flirhdf5Stack.append(N.array(self.mp.flirStack[slices, :, :]))
#			
#			self.mp.flirhdf5Stack.close()
#			
#			if row == self.mp.num_scan_x - 1:
#				self.mp.syncEventFlirStackAcquired.set()
#===============================================================================

	def saveFlirHdf5Stack(self):
		
		current_time = strftime("%H-%M-%S", localtime())
		
		if self.mp.recordFlirAvgStack:
#			flirFrameShape = (self.mp.numFramesFlir, self.camFlir.width // 2 - 31)
#			info('wait! saving I_kr hdf5 file')
#			filename = "I_kr_stack_" + current_time
#			#prepare hdf5 file
#			self.mp.I_krhdf5Stack = HDF5ImageStack.HDF5ImageStack(filename, \
#											flirFrameShape, dtype = N.uint16, \
#											complevel = self.mp.hdf5compLevel,
#											expectedrows=1)
#		
#			self.mp.I_krhdf5Stack.append(self.mp.I_krStack)
#			
#			self.mp.I_krhdf5Stack.close()
#			num_avg_frames = N.float16(self.mp.numFrames//self.mp.num_scan_x)
			flirFrameShape = (self.camFlir.height, self.camFlir.width)
			info('wait! saving Avg Flir hdf5 file')
			filename = "Avg_Flir_stack_" + current_time
			#prepare hdf5 file
			self.mp.I_krhdf5Stack = HDF5ImageStack.HDF5ImageStack(filename, \
											flirFrameShape, dtype = N.uint32, \
											complevel = self.mp.hdf5compLevel,
											expectedrows=self.mp.num_scan_x*self.mp.num_scan_x)
		
			self.mp.I_krhdf5Stack.append(self.mp.flirStackAvg)
			
			self.mp.I_krhdf5Stack.close()
		
		elif self.mp.recordBeadsFlirStack:
			flirFrameShape = (self.camFlir.height, self.camFlir.width)
			info('wait! saving beads flir hdf5 file')
			filename = "Beads_Flir_stack_" + current_time
#			# for center detection slice a few frames from flirStack
#			self.mp.flirStackForCenter = self.mp.flirStack[self.mp.num_scan_x:2*self.mp.num_scan_x, :, :] 
			#prepare hdf5 file
			self.mp.beadsFlirhdf5Stack = HDF5ImageStack.HDF5ImageStack(filename, \
											flirFrameShape, dtype = N.uint16, \
											complevel = self.mp.hdf5compLevel,
											expectedrows=self.mp.numFramesFlir)
		
			self.mp.beadsFlirhdf5Stack.append(self.mp.flirStackBeads)
			
			self.mp.beadsFlirhdf5Stack.close()			
		else:
			flirFrameShape = (self.camFlir.height, self.camFlir.width)
			info('wait! saving ring hdf5 file')
			filename = "Flir_stack_" + current_time
#			# for center detection slice a few frames from flirStack
#			self.mp.flirStackForCenter = self.mp.flirStack[self.mp.num_scan_x:2*self.mp.num_scan_x, :, :] 
			#prepare hdf5 file
			self.mp.flirhdf5Stack = HDF5ImageStack.HDF5ImageStack(filename, \
											flirFrameShape, dtype = N.uint16, \
											complevel = self.mp.hdf5compLevel,
											expectedrows=self.mp.numFramesFlir)
		
			self.mp.flirhdf5Stack.append(self.mp.flirStack)
			
			self.mp.flirhdf5Stack.close()
			
#			self.calcBFP_ringCenter()
							
		self.mp.syncEventFlirStackAcquired.set()
						
	def startAreaMode(self):
		self.mp.measThread = thr.Thread(target=self._startAreaMode)
		self.mp.measThread.start()
		
	def _startAreaMode(self):
		
		self.setMeasPar('measurementRunning', True)
		
		#close shutter to be safe 
#		self.shutter.close()

		if bool(self.mp.initialIndex) and self.mp.inTandemMode == True:
			self.setWheelPos(self.mp.fluoPos)
					
		#prepare measurent
		if not self.prepareMeasurementAreaMode(): # Prepares NIDAQ, stages and galvo
			M.getApp().warning('Measurement WARNING: Preparation went wrong. Abort!')
			self.finalizeMeasurement()
			return
		
		#compute anaOut data
		self.calcAnaOutDataAreaMode()
#		self.calcAnaOutDataAreaModeSlow(1)
									
		#---  start measurement ---

		#initialize camera acquisition first
		self.mp.syncEventStackAcquired.clear()
		
		self.mp.numFramesPerHolo = int(self.mp.numSteps+1)
		self.mp.numFrames = self.mp.numFramesPerHolo * self.mp.holoNum
		self.mp.currentFrame = 0
		
		# try starting the acquisition, if failing -> stop 
		if not self.camFluo.startAcquisitionSeries(self.mp.numFrames):
			self.finalizeMeasurement()
			return
		
		#start polling for new frames
		self.camFluo.acquisitionReadyEvent.clear()
		self.camFluo.waitForAcquisitionSeries(timeout = int(20E3))
		
		if self.mp.record_BFP and self.mp.repeatFlirFlag: # repeatFlirFlag tells whether multiple acquisition are needed
			self.camPtr=self.camFlir.getCamPointer()
			self.node_softwaretrigger_cmd = self.camFlir.grabImageOnTrigger()
			self.camFlir.prepareFlirAcquisition()
			info('first flir stack measurement starts now')
			self.mp.repeatFlirFlag = False
			
		if self.mp.record_BFP:
			self.camFlir.acquisitionReadyEvent.clear()
			self.camFlir.waitForAcquisitionSeries(timeout = int(self.mp.flirTimeOut))
			
		#start storing fresh frames to RAM
		self.mp.syncEventStackAcquired.clear()
		self.storeFrameSeriesInRamAndDisk('AreaMode' + self.mp.fileNameSupplement)
		
		#check whether to abort measurement
		if self.mp.abortMeasurement:
			self._abortMeasurement()
			return
		
		#reset log arrays
		self.mp.framePositions = []
		self.mp.galvoPositions = []
		self.mp.frameCycleTimes = []
		self.mp.holoInd = []
		
		info('subsequent flir stack measurement starts now')	
		
		if self.mp.record_BFP:
			self.mp.numFramesFlir = int(self.mp.numFramesPerHolo-1)
			self.camFlir.currentFlirBuffer = 0
			self.mp.currentFlirFrame = 0
			self.camFlir.flirFrameBuffer = []
			self.camFlir.numFlirBuffers = self.mp.numFramesFlir

			self.mp.syncEventFlirStackAcquired.clear()
			self.storeFlirStackInThread()
						
		counter = 0
		#meaurement loop
		M.getApp().info('Measurement info: Start measurement')
		
		if self.mp.changeHoloAfterEachFrame:
			
			for stageIt in range(self.mp.numFramesPerHolo):
				
					for self.mp.activeHolo in range(self.mp.holoNum):
						counter = counter + 1
						
						#log time at which this frame cycle was started
						self.mp.frameCycleTimes.append(clock())
						#log current stage position and holoIndex for this frame
						self.mp.framePositions.append(N.asarray(self.mp.startPos) + (stageIt)*N.asarray(self.mp.deltaPos))

						self.mp.galvoPositions.append(self.mp.galvoStart[0])
						self.mp.holoInd.append(self.mp.activeHolo)
						
						#display hologram and wait till it's displayed
						self.mp.syncEventHoloReady.clear()
						self.measHoloCtrl.displayHologramList( \
								self.mp.holoLabels[self.mp.activeHolo], waitFor=self.mp.waitHolo, \
								callbackFunc=self._holoThreadFinished)
						self.mp.syncEventHoloReady.wait() # wait for the Hamamatsu hologram to be displayed
		#-------- NEU 2018.07.12 ----
						self.mp.syncEventHoloHoReady.clear() # clear flag if Holoeye thread
						self.measHoloCtrlHo.displayHologramList( \
								self.mp.holoLabels[self.mp.activeHolo], waitFor=self.mp.waitHolo, \
								callbackFunc=self._holoHoThreadFinished)					
						self.mp.syncEventHoloHoReady.wait() # wait for the Holoeye hologram to be displayed
						#comment below if needed since it's for slow scan working with flir
#						self.calcAnaOutDataAreaModeSlow(counter)
#						self.calcAnaOutDataAreaMode()
						#trigger cam and move mirror
						self.mp.anaOut.stop()
#						self.shutter.open()		# open shutter for light exposure
#						timeShutterOpens = clock()
						self.mp.anaOut.start()
# =============================================================================
						if self.mp.record_BFP:
						# here comes the flir cam methods
#							self.ring_counter = counter-1
							time_before_capture = clock()
	#						self.camFlir.grabImageOnTrigger()
							self.node_softwaretrigger_cmd.Execute()
#							self.captured_frame = self.camPtr.GetNextImage(1000)
							
#							self.storeFlirStack()
#							self.storeFlirStackInThread()
#							self.captured_frame.Release()
	
							info('Measurement info: BFP ring #'+str(counter)+' took {:0.1f} ms'.format((clock() - time_before_capture)*1e3))
					
# =============================================================================						
						#wait for exposure finished
						self.mp.syncEventExposureFinished.wait() # Wait for Orca output trigger on FIRE port	
						M.getApp().info('Measurement info: Exposure finished (Frame ' + str(counter) + ')')	
						
						#in case of last frame of holo cycle don't wait for camera to be ready 
						if self.mp.activeHolo == self.mp.holoNum-1:	
							break
						
						self.mp.syncEventARMHigh.wait()# wait for the camera
#						if self.shutter._isOpen:
#							self.shutter.close()
#							M.getApp().info('Measurement info: Shutter closed after {:0.1f} ms'.format((clock()-timeShutterOpens)*1000))
						M.getApp().info('Measurement info: Camera ready for new frame')
						
						#check whether to abort measurement
						if self.mp.abortMeasurement:
							self._abortMeasurement()
							return
						
					"""# set block hologram here! else sample will be illuminated during stage movement (slow!!)
					#block lasers
					laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, args=(True,True))
					laserBlockThread.start()	"""
					
					#in case of last stage position don't wait for stage movement etc. to complete 
					if stageIt == self.mp.numFramesPerHolo-1:	
						self.mp.syncEventARMHigh.wait() # wait for NIDAQ output to finish before leaving nested loop
#						if self.shutter._isOpen:
#							self.shutter.close()
#							M.getApp().info('Measurement info: Shutter closed after {:0.1f} ms'.format((clock()-timeShutterOpens)*1000))
						M.getApp().info('Measurement info: Camera ready for new frame')
						break
						
					#move stage (and/or change holo)
					self.mp.syncEventStageMovementDone.clear()
					self.moveStageInThread(N.asarray(self.mp.startPos) + (stageIt+0)*N.asarray(self.mp.deltaPos)) # make it 0 from 1 for keeping the plane stationary
					
					self.mp.syncEventARMHigh.wait()
#					if self.shutter._isOpen:
#						self.shutter.close()
#						M.getApp().info('Measurement info: Shutter closed after {:0.1f} ms'.format((clock()-timeShutterOpens)*1000))
					M.getApp().info('Measurement info: Camera ready for new frame')
								
					#wait for stage movement and readout to be finished
					self.mp.syncEventStageMovementDone.wait()
					M.getApp().info('Measurement info: Stage movement finished')
				
				
		else:
			
			for self.mp.activeHolo in range(self.mp.holoNum):
				
				#display Hamamatsu hologram
				self.mp.syncEventHoloReady.clear()
				self.measHoloCtrl.displayHologramList( \
						self.mp.holoLabels[self.mp.activeHolo], waitFor=self.mp.waitHolo, \
						callbackFunc=self._holoThreadFinished)
	#-------- NEU 2018.07.12 ----
				#display Holoeye hologram
				self.mp.syncEventHoloHoReady.clear()
				self.measHoloCtrlHo.displayHologramList( \
						self.mp.holoLabels[self.mp.activeHolo], waitFor=self.mp.waitHolo, \
						callbackFunc=self._holoHoThreadFinished)
				
				for stageIt in range(self.mp.numFramesPerHolo):
					counter = counter + 1
										
					#log time at which this frame cycle was started
					self.mp.frameCycleTimes.append(clock())
					#log current stage position and holoIndex for this frame
					self.mp.framePositions.append(N.asarray(self.mp.startPos) + (stageIt)*N.asarray(self.mp.deltaPos))
					self.mp.holoInd.append(self.mp.activeHolo)
				
					#wait for hologram to be displayed
					self.mp.syncEventHoloReady.wait() # wait for the Hamamatsu hologram to be displayed
					self.mp.syncEventHoloHoReady.wait() # wait for the Holoeye hologram to be displayed
				
					#trigger cam and move mirror
					self.mp.anaOut.stop()
#					self.shutter.open()		# open shutter for light exposure
#					timeShutterOpens = clock()
					self.mp.anaOut.start()

					#wait for exposure finished
					self.mp.syncEventExposureFinished.wait()	 # Wait for Orca output trigger on FIRE port				
					M.getApp().info('Measurement info: Exposure finished (Frame ' + str(counter) + ')')					
					
					"""# TODO: set block hologram here! else sample will be illuminated during stage movement (slow!!)
					#block lasers
					laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, args=(True,True))
					laserBlockThread.start()"""
					#in case of last stage position doesn't wait for stage movement etc. to complete 
					if stageIt == self.mp.numFramesPerHolo-1:	
						break
					
					#move stage (and/or change holo)
					self.mp.syncEventStageMovementDone.clear()
					self.moveStageInThread(N.asarray(self.mp.startPos) + (stageIt+1)*N.asarray(self.mp.deltaPos))
															
					self.mp.syncEventARMHigh.wait()  # Wait for ARM Signal i.e. ready for next frame
#					if self.shutter._isOpen:
#						self.shutter.close()
#						M.getApp().info('Measurement info: Shutter closed after {:0.1f} ms'.format((clock()-timeShutterOpens)*1000))
					M.getApp().info('Measurement info: Camera and Mirror ready for new frame')
								
					#wait for stage movement and readout to be finished			
					self.mp.syncEventStageMovementDone.wait()
					M.getApp().info('Measurement info: Stage movement finished')			
													
					#check whether to abort measurement
					if self.mp.abortMeasurement:
						self._abortMeasurement()	
						return			
						
				#in case of last frame of holo cycle don't wait for camera to be ready 
				if self.mp.activeHolo == self.mp.holoNum-1:
					self.mp.syncEventARMHigh.wait() # wait for NIDAQ output to finish before leaving nested loop
#					if self.shutter._isOpen:
#						self.shutter.close()
#						M.getApp().info('Measurement info: Shutter closed after {:0.1f} ms'.format((clock()-timeShutterOpens)*1000))
					M.getApp().info('Measurement info: Camera ready for new frame')
					break
				
				#move stage to start position
				self.mp.syncEventStageMovementDone.clear()
				self.setToOldStageVel() # resets stage velocity to permit fast movement to initial position
				self.moveStageInThread(self.mp.startPos)	
		
				self.mp.syncEventARMHigh.wait()  # Wait for ARM Signal i.e. ready for next frame
#				if self.shutter._isOpen:
#					self.shutter.close()
#					M.getApp().info('Measurement info: Shutter closed after {:0.1f} ms'.format((clock()-timeShutterOpens)*1000))
				M.getApp().info('Measurement info: Camera and Mirror ready for new frame')			
		
				#wait for stage movement and readout to be finished
				self.mp.syncEventStageMovementDone.wait()
				self.adaptStageVelToMeas() #set stage velocity again to 10x deltaPos/s to avoid vibrations
				M.getApp().info('Measurement info: Stage movement finished')
		
			
						
		#wait for frame series acquistion to be finished in extra thread
		self.camFluo.acquisitionReadyEvent.wait()							
		self.camFluo.acquisitionReadyEvent.clear()
		M.getApp().info('Measurement info: All frames acquired')
				
		#block lasers
		laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, args=(True,True))
		laserBlockThread.start()
		
		if self.mp.record_BFP:
			self.camFlir.acquisitionReadyEvent.wait()
			self.camFlir.acquisitionReadyEvent.clear()
			M.getApp().info('Measurement info: All Flir frames acquired')
		#stop polling, etc.
		self.killNIDAQTasks()
		
		#wait for stack acquicisition to be transmitted to RAM
		M.getApp().info('Measurement info: Frames are now stored. Be patient :-)!')
		self.mp.syncEventStackAcquired.wait()
		self.mp.syncEventStackAcquired.clear()
		M.getApp().info('Measurement info: All frames in RAM and disk')
		
		if N.max(self.mp.stack) > 53200:
			self.setMeasPar('lastStackState', 'Last Stack OVEREXPOSED')
			M.getApp().warning('!!! --- Measurement info: Stack overexposed --- !!!')
		else:
			self.setMeasPar('lastStackState', 'Last Stack OK')

		if self.mp.record_BFP:
			info('Wait! Saving HDF5 file for Flir frames')
			self.mp.syncEventFlirStackAcquired.wait()
			self.mp.syncEventFlirStackAcquired.clear()
			M.getApp().info('Measurement info: All Flir frames saved')
						
		# reset events to avoid complications if measurement routine is restarted
		if self.mp.syncEventExposureFinished.isSet():
			self.mp.syncEventExposureFinished.clear()
		if self.mp.syncEventARMHigh.isSet():
			self.mp.syncEventARMHigh.clear()
		
#		if record_BFP:	
#			self.camFlir.finaliseFlirAcquisition()
#			info('Wait! Saving HDF5 file for BFP-rings')
#			self.saveFlirStack()
		#finalize measurement
		self.finalizeMeasurement()
	
	
#	def startConfocal(self):
#		self.mp.measThread = thr.Thread(target=self._startConfocal)
#		self.mp.measThread.start()
#	
#	
#	def _startConfocal(self):
#		
#		try:
#			
#			self.setMeasPar('measurementRunning', True)
#					
#			#prepare measurent
#			if not self.prepareMeasurement():
#				M.getApp().warning('Measurement WARNING: Preparation went wrong. Abort!')
#				self.finalizeMeasurement()
#				return		
#			
#			#first call to compute basis of anaOut Data
#			self.calcAnaOutDataConf()
#			self.mp.gDataBase = N.copy(self.mp.anaOutData[0])
#			gAmpStart = self.mp.galvoStart[0]*N.asarray(self.galvoPos.coordinateToChannelMapping)[0][0]
#			gAmpDeltaSteps = self.mp.galvoDeltaSteps[0]*N.asarray(self.galvoPos.coordinateToChannelMapping)[0][0]
#			
#			
#			#---  start measurement ---
#	
#			#initialize camera acquisition first
#			self.mp.syncEventStackAcquired.clear()
#			
#			self.mp.numFramesPerHolo = int((self.mp.numSteps+1)*self.mp.galvoIPP)
#			self.mp.numFrames = self.mp.numFramesPerHolo * self.mp.holoNum 
#			self.mp.currentFrame = 0
#
#			# try starting the acquisition, if failing -> stop 
#			if not self.camFluo.startAcquisitionSeries(self.mp.numFrames):
#				self.finalizeMeasurement()
#				return
#			
#			#start polling for new frames
#			self.camFluo.acquisitionReadyEvent.clear()
#			self.camFluo.waitForAcquisitionSeries(timeout = int(10E3))
#			
#			#start storing fresh frames to RAM
#			self.mp.syncEventStackAcquired.clear()
#			self.storeFrameSeriesInRamAndDisk('confocal' + self.mp.fileNameSupplement)
#			
#			#check whether to abort measurement
#			if self.mp.abortMeasurement:
#				self._abortMeasurement()
#				return
#			
#			#reset log arrays
#			self.mp.framePositions = []
#			self.mp.galvoPositions = []
#			self.mp.frameCycleTimes = []
#			self.mp.holoInd = []
#			
#			#meaurement loop
#			M.getApp().info('Measurement info: Start measurement')
#			
#			if self.mp.changeHoloAfterEachFrame:
#				
#				for stageIt in range(int(self.mp.numSteps)+1):
#					
#					for beamIt in range(self.mp.galvoIPP):
#						
#						for self.mp.activeHolo in range(self.mp.holoNum):
#					
#							#log current stage position for this frame
#							self.mp.framePositions.append(N.asarray(self.mp.startPos) + (stageIt)*N.asarray(self.mp.deltaPos))
#							self.mp.galvoPositions.append(self.mp.galvoStart[0] + beamIt*self.mp.galvoDeltaSteps[0])
#							self.mp.holoInd.append(self.mp.activeHolo)
#							#log time at which this frame cycle started
#							self.mp.frameCycleTimes.append(clock())
#						
#							#display hologram and wait till it's displayed
#							self.mp.syncEventHoloReady.clear()
#							self.measHoloCtrl.displayHologramList( \
#									self.mp.holoLabels[self.mp.activeHolo], waitFor=self.mp.waitHolo, \
#									callbackFunc=self._holoThreadFinished)
#							self.mp.syncEventHoloReady.wait()
#						
#							#trigger cam and move mirror
#							self.mp.anaOut.stop()
#							self.mp.anaOut.start()	
#						
#						
#							#wait for exposure finished
#							self.mp.syncEventExposureFinished.clear()
#							self.mp.syncEventExposureFinished.wait()
#							M.getApp().info('Measurement info: Exposure finished')
#							
#							# blocking lasers by SLM too slow here!
#							
#							
#							M.getApp().info('holoIt: ' + str(self.mp.activeHolo) +  \
#										', stageIt: ' + str(stageIt) + \
#										', beamIt: ' + str(beamIt) + \
#										', Max galvoPos: ' + str(max(self.mp.anaOutData[0])))
#							
#							
#							#wait for camera to be ready for new frame
#							self.mp.syncEventARMHigh.wait()
#							M.getApp().info('Measurement info: Camera ready for new frame')
#							
#							#check whether to abort measurement
#							if self.mp.abortMeasurement:
#								self._abortMeasurement()
#								return
#						
#						
#						#compute new anaOut
#						self.mp.anaOut.waitTaskDone(1E-3)
#						self.mp.gData = self.mp.gDataBase + gAmpDeltaSteps*(beamIt+1)
#						if beamIt == self.mp.galvoIPP-2:
#							self.mp.gData[-1] = gAmpStart
#						elif beamIt == self.mp.galvoIPP-1:
#							self.mp.gData = N.copy(self.mp.gDataBase)
#						self.mp.anaOutData[0] = N.copy(self.mp.gData)
#						self.mp.anaOut.setData(self.mp.anaOutData,autostart=False)
#						
#						#wait for camera to be ready for new frame
#						self.mp.syncEventARMHigh.wait()
#						M.getApp().info('Measurement info: Camera ready for new frame')
#					
#					
#					"""# set block hologram here! else sample will be illuminated during stage movement (slow!!)
#					# block lasers
#					laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, args=(True,True))
#					laserBlockThread.start()
#					
#					# wait for block holo to be shown
#					laserBlockThread.join()"""
#					
#					#in case of last frame don't wait for stage movement etc. to complete 
#					if (beamIt+1)*(stageIt+1) == self.mp.numFramesPerHolo:	
#						break
#					
#					#move stage (and/or change holo)
#					self.mp.syncEventStageMovementDone.clear()
#					self.moveStageInThread(N.asarray(self.mp.startPos) + (stageIt+1)*N.asarray(self.mp.deltaPos))
#								
#					#wait for stage movement and readout to be finished
#					self.mp.syncEventStageMovementDone.wait()
#					M.getApp().info('Measurement info: Stage movement finished')
#					
#					
#				
#				
#			else:	#change hologram only after acquiring a whole confocal scan!
#				
#				
#				for self.mp.activeHolo in range(self.mp.holoNum):
#				
#					#display hologram
#					self.mp.syncEventHoloReady.clear()
#					self.measHoloCtrl.displayHologramList( \
#							self.mp.holoLabels[self.mp.activeHolo], waitFor=self.mp.waitHolo, \
#							callbackFunc=self._holoThreadFinished)
#
#				
#					for stageIt in range(int(self.mp.numSteps)+1):
#						
#						for beamIt in range(self.mp.galvoIPP):
#						
#							#log current stage position for this frame
#							self.mp.framePositions.append(N.asarray(self.mp.startPos) + (stageIt)*N.asarray(self.mp.deltaPos))
#							self.mp.galvoPositions.append(self.mp.galvoStart[0] + beamIt*self.mp.galvoDeltaSteps[0])
#							self.mp.holoInd.append(self.mp.activeHolo)
#							#log time at which this frame cycle started
#							self.mp.frameCycleTimes.append(clock())
#
#							#wait till hologram is displayed
#							self.mp.syncEventHoloReady.wait()
#
#							#trigger cam and move mirror
#							self.mp.anaOut.stop()
#							self.mp.anaOut.start()	
#												
#							#wait for exposure finished
#							self.mp.syncEventExposureFinished.clear()
#							self.mp.syncEventExposureFinished.wait()
#							M.getApp().info('Measurement info: Exposure finished')
#							
#							
#							# blocking lasers by SLM too slow here
#							
#
#							M.getApp().info('holoIt: ' + str(self.mp.activeHolo) +  \
#										', stageIt: ' + str(stageIt) + \
#										', beamIt: ' + str(beamIt) + \
#										', Max galvoPos: ' + str(max(self.mp.anaOutData[0])))
#							
#							#compute new anaOut
#							self.mp.anaOut.waitTaskDone(1E-3)
#							self.mp.gData = self.mp.gDataBase + gAmpDeltaSteps*(beamIt+1)
#							if beamIt == self.mp.galvoIPP-2:
#								self.mp.gData[-1] = gAmpStart
#							elif beamIt == self.mp.galvoIPP-1:
#								self.mp.gData = N.copy(self.mp.gDataBase)
#							self.mp.anaOutData[0] = N.copy(self.mp.gData)
#							self.mp.anaOut.setData(self.mp.anaOutData,autostart=False)
#							
#							#wait for camera to be ready for new frame
#							self.mp.syncEventARMHigh.wait()
#							M.getApp().info('Measurement info: Camera ready for new frame')
#							
#							#check whether to abort measurement
#							if self.mp.abortMeasurement:
#								self._abortMeasurement()
#								return
#						
#						"""
#						# set block hologram here! else sample will be illuminated during stage movement (slow!!)
#						# block lasers
#						laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, args=(True,True))
#						laserBlockThread.start()	
#					
#						laserBlockThread.join()"""
#					
#						#in case of last frame don't wait for stage movement etc. to complete 
#						if (beamIt+1)*(stageIt+1) == self.mp.numFramesPerHolo:	
#							break
#
#						#move stage (and/or change holo)
#						self.mp.syncEventStageMovementDone.clear()
#						self.moveStageInThread(N.asarray(self.mp.startPos) + (stageIt+1)*N.asarray(self.mp.deltaPos))
#									
#						#wait for stage movement and readout to be finished
#						self.mp.syncEventStageMovementDone.wait()
#						M.getApp().info('Measurement info: Stage movement finished')
#						
#						
#				
#				
#					#in case of last frame of holo cycle don't wait for camera to be ready 
#					if self.mp.activeHolo == self.mp.holoNum-1:
#						break
#					
#					#move stage (and/or change holo)
#					self.mp.syncEventStageMovementDone.clear()
#					self.moveStageInThread(self.mp.startPos)
#								
#					#wait for stage movement and readout to be finished
#					self.mp.syncEventStageMovementDone.wait()
#					M.getApp().info('Measurement info: Stage movement finished')
#			
#					
#			#wait for frame series acquistion to be finished in extra thread
#			self.camFluo.acquisitionReadyEvent.wait()
#			self.camFluo.acquisitionReadyEvent.clear()
#			M.getApp().info('Measurement info: All frames acquired')
#			
#			
#			#block lasers
#			laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, args=(True,True))
#			laserBlockThread.start()
#			
#			#stop polling, etc.
#			self.killNIDAQTasks()
#			
#			#wait for stack acquicisition to be transmitted to RAM
#			self.mp.syncEventStackAcquired.wait()
#			self.mp.syncEventStackAcquired.clear()
#			M.getApp().info('Measurement info: All frames in RAM and disk')
#			
#			if N.max(self.mp.stack) > 53200:
#				self.setMeasPar('lastStackState', 'Last Stack OVEREXPOSED')
#				M.getApp().warning('!!! --- Measurement info: Stack overexposed --- !!!')
#			else:
#				self.setMeasPar('lastStackState', 'Last Stack OK')
#			
#			#finalize measurement
#			self.finalizeMeasurement()
#		
#		except:
#			M.getApp().warning("!! Exception raised !!")
#			M.Core.logError()
#			self.finalizeMeasurement()
#	
#	
	
#	def startScan(self):	
#		self.mp.measThread = thr.Thread(target=self._startScan)
#		self.mp.measThread.start()
#	
#	
#	def _startScan(self):
#		
#		self.setMeasPar('measurementRunning', True)
#		
#		#prepare measurent
#		if not self.prepareMeasurement():
#			M.getApp().warning('Measurement WARNING: Preparation went wrong. Abort!')
#			self.finalizeMeasurement()
#			return
#		
#		#compute anaOut data
#		self.calcAnaOutDataScan()
#		
#		
#		#---  start measurement ---
#
#		#initialize camera acquisition first
#		self.mp.syncEventStackAcquired.clear()
#		
#		self.mp.numFramesPerHolo = int(self.mp.numSteps+1)
#		self.mp.numFrames = self.mp.numFramesPerHolo * self.mp.holoNum
#		self.mp.currentFrame = 0
#		
#		# try starting the acquisition, if failing -> stop 
#		if not self.camFluo.startAcquisitionSeries(self.mp.numFrames):
#			self.finalizeMeasurement()
#			return
#		
#		#start polling for new frames
#		self.camFluo.acquisitionReadyEvent.clear()
#		self.camFluo.waitForAcquisitionSeries(timeout = int(10E3))
#		
#		#start storing fresh frames to RAM
#		self.mp.syncEventStackAcquired.clear()
#		self.storeFrameSeriesInRamAndDisk('scanned' + self.mp.fileNameSupplement)
#		
#		#check whether to abort measurement
#		if self.mp.abortMeasurement:
#			self._abortMeasurement()
#			return
#		
#		#reset log arrays
#		self.mp.framePositions = []
#		self.mp.galvoPositions = []
#		self.mp.frameCycleTimes = []
#		self.mp.holoInd = []
#		
#		
#		#meaurement loop
#		M.getApp().info('Measurement info: Start measurement')
#		
#		if self.mp.changeHoloAfterEachFrame:
#			
#			for stageIt in range(self.mp.numFramesPerHolo):
#				
#				for self.mp.activeHolo in range(self.mp.holoNum):
#					
#					#log time at which this frame cycle was started
#					self.mp.frameCycleTimes.append(clock())
#					#log current stage position and holoIndex for this frame
#					self.mp.framePositions.append(N.asarray(self.mp.startPos) + (stageIt)*N.asarray(self.mp.deltaPos))
#					self.mp.galvoPositions.append(self.mp.galvoStart[0])
#					self.mp.holoInd.append(self.mp.activeHolo)
#					
#					#display hologram and wait till it's displayed
#					self.mp.syncEventHoloReady.clear()
#					self.measHoloCtrl.displayHologramList( \
#							self.mp.holoLabels[self.mp.activeHolo], waitFor=self.mp.waitHolo, \
#							callbackFunc=self._holoThreadFinished)
#					self.mp.syncEventHoloReady.wait()
#				
#					#trigger cam and move mirror
#					self.mp.anaOut.stop()
#					self.mp.anaOut.start()
#					
#					#wait for exposure finished
#					self.mp.syncEventExposureFinished.clear()
#					self.mp.syncEventExposureFinished.wait()
#					M.getApp().info('Measurement info: Exposure finished')
#					
#					
#					#in case of last frame of holo cycle don't wait for camera to be ready 
#					if self.mp.activeHolo == self.mp.holoNum-1:	
#						break
#					
#					self.mp.syncEventARMHigh.wait()
#					M.getApp().info('Measurement info: Camera ready for new frame')
#					
#					#check whether to abort measurement
#					if self.mp.abortMeasurement:
#						self._abortMeasurement()
#						return
#					
#				"""# set block hologram here! else sample will be illuminated during stage movement (slow!!)
#				#block lasers
#				laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, args=(True,True))
#				laserBlockThread.start()	"""
#				
#				#in case of last stage position don't wait for stage movement etc. to complete 
#				if stageIt == self.mp.numFramesPerHolo-1:	
#					break
#					
#				#move stage (and/or change holo)
#				self.mp.syncEventStageMovementDone.clear()
#				self.moveStageInThread(N.asarray(self.mp.startPos) + (stageIt+1)*N.asarray(self.mp.deltaPos))
#				
#				self.mp.syncEventARMHigh.wait()
#				M.getApp().info('Measurement info: Camera ready for new frame')
#							
#				#wait for stage movement and readout to be finished
#				self.mp.syncEventStageMovementDone.wait()
#				M.getApp().info('Measurement info: Stage movement finished')
#				
#				
#		else:
#			
#			for self.mp.activeHolo in range(self.mp.holoNum):
#			
#				#display hologram
#				self.mp.syncEventHoloReady.clear()
#				self.measHoloCtrl.displayHologramList( \
#						self.mp.holoLabels[self.mp.activeHolo], waitFor=self.mp.waitHolo, \
#						callbackFunc=self._holoThreadFinished)
#			
#				for stageIt in range(self.mp.numFramesPerHolo):
#				
#					#log time at which this frame cycle was started
#					self.mp.frameCycleTimes.append(clock())
#					#log current stage position and holoIndex for this frame
#					self.mp.framePositions.append(N.asarray(self.mp.startPos) + (stageIt)*N.asarray(self.mp.deltaPos))
#					self.mp.holoInd.append(self.mp.activeHolo)
#				
#					#wait for hologram to be displayed
#					self.mp.syncEventHoloReady.wait()
#				
#					#trigger cam and move mirror
#					self.mp.anaOut.stop()
#					self.mp.anaOut.start()
#					
#					#wait for exposure finished
#					self.mp.syncEventExposureFinished.clear()
#					self.mp.syncEventExposureFinished.wait()
#					M.getApp().info('Measurement info: Exposure finished')
#					
#					
#					"""# TODO: set block hologram here! else sample will be illuminated during stage movement (slow!!)
#					#block lasers
#					laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, args=(True,True))
#					laserBlockThread.start()"""
#					
#					#in case of last stage position don't wait for stage movement etc. to complete 
#					if stageIt == self.mp.numFramesPerHolo-1:	
#						break
#					
#					#move stage (and/or change holo)
#					self.mp.syncEventStageMovementDone.clear()
#					self.moveStageInThread(N.asarray(self.mp.startPos) + (stageIt+1)*N.asarray(self.mp.deltaPos))
#					
#					self.mp.syncEventARMHigh.wait()
#					M.getApp().info('Measurement info: Camera ready for new frame')
#					
#					#wait for stage movement and readout to be finished
#					self.mp.syncEventStageMovementDone.wait()
#					M.getApp().info('Measurement info: Stage movement finished')
#					
#					#check whether to abort measurement
#					if self.mp.abortMeasurement:
#						self._abortMeasurement()	
#						return			
#						
#				#in case of last frame of holo cycle don't wait for camera to be ready 
#				if self.mp.activeHolo == self.mp.holoNum-1:
#					break
#				
#				#move stage to start position
#				self.mp.syncEventStageMovementDone.clear()
#				self.moveStageInThread(self.mp.startPos)	
#		
#				self.mp.syncEventARMHigh.wait()
#				M.getApp().info('Measurement info: Camera ready for new frame')
#		
#				#wait for stage movement and readout to be finished
#				self.mp.syncEventStageMovementDone.wait()
#				M.getApp().info('Measurement info: Stage movement finished')
#		
#			
#						
#		#wait for frame series acquistion to be finished in extra thread
#		self.camFluo.acquisitionReadyEvent.wait()
#		self.camFluo.acquisitionReadyEvent.clear()
#		M.getApp().info('Measurement info: All frames acquired')
#		
#		
#		#block lasers
#		laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, args=(True,True))
#		laserBlockThread.start()
#		
#		#stop polling, etc.
#		self.killNIDAQTasks()
#		
#		#wait for stack acquicisition to be transmitted to RAM
#		self.mp.syncEventStackAcquired.wait()
#		self.mp.syncEventStackAcquired.clear()
#		M.getApp().info('Measurement info: All frames in RAM and disk')
#		
#		if N.max(self.mp.stack) > 53200:
#			self.setMeasPar('lastStackState', 'Last Stack OVEREXPOSED')
#			M.getApp().warning('!!! --- Measurement info: Stack overexposed --- !!!')
#		else:
#			self.setMeasPar('lastStackState', 'Last Stack OK')
#		
#		#finalize measurement
#		self.finalizeMeasurement()
	
	def setCoboltAnaMod(self, state):
		if state:
			self.excLaser.enableAnalogMod()
#			self.stedLaser.prepareKatanaAnalogMod()
			self.mp.laserModulation = True
		else:
			self.excLaser.disableAnalogMod()
#			self.stedLaser.disableKatanaAnalogMod()
			self.mp.laserModulation = False
	
	def useBothLasers(self, state):
		if state:
			self.mp.useBothLasers = True
		else:
			self.mp.useBothLasers = False

	def setOrcaParameters_slow(self):
		"""	
		function to change the exposure time of Orca Flash during a stack measurement.
		"""
		
		self.camFluo.setSensorMode('PROGRESSIVE')
		self.camFluo.setExposureTime(self.mp.tExp_slow)	# set exposure time in camera 
		#set camera to light-sheet mode
		self.camFluo.setTrigger('EXTERNAL')
		self.mp.slitSpeed = self.mp.slitWidth * self.camFluo.magnification[0] / self.camFluo.getExposureTime()
#		info('set expTime = '+str(self.mp.tExp_slow))
#		info('get expTime = '+str(self.camFluo.expTime))
#		info('set slitSpeed = '+str(self.mp.slitSpeed))
#		self.camFluo.setSensorMode('PROGRESSIVE')
		self.camFluo.setLightsheetSpeed(self.mp.slitSpeed * self.camFluo.pixelSize / N.abs(self.camFluo.magnification[0]))
#		info('set lightsheetSpeed = '+str(self.camFluo.lightsheetSpeed))
		self.camFluo.getLightsheetSpeed()
#		info('get lightsheetSpeed = '+str(self.camFluo.lightsheetSpeed))
		self.camFluo.setReadoutDirection('FORWARD')
		self.mp.slitSpeedActual = self.camFluo.lightsheetSpeed * N.abs(self.camFluo.magnification[0]) / self.camFluo.pixelSize
#		info('actual slitSpeed = '+str(self.mp.slitSpeedActual))
		self.mp.tExp_slow = self.camFluo.getExposureTime() # write exact exposure time into measurement parameter set+#
		#check if desired exposure time can be kept
		oldExp = self.camFluo.expTime
		if oldExp != self.camFluo.getExposureTime():
			M.getApp().warning("!! Orca Flash WARNING: Could not keep exposure time during measurement! \n" + \
						"				Exposure time set to: %0.2f ms !!" %(self.camFluo.expTime*1E3))
			self.setMeasPar('tExp_slow', self.camFluo.expTime)
			return False	

	def setOrcaParameters_fast(self):
		"""	
		function to change the exposure time of Orca Flash during a stack measurement.
		"""
		
		self.camFluo.setSensorMode('PROGRESSIVE')
		self.camFluo.setExposureTime(self.mp.tExp)	# set exposure time in camera 
		#set camera to light-sheet mode
		self.camFluo.setTrigger('EXTERNAL')
		self.mp.slitSpeed = self.mp.slitWidth * self.camFluo.magnification[0] / self.camFluo.getExposureTime()
		info('set expTime = '+str(self.mp.tExp))
		info('get expTime = '+str(self.camFluo.expTime))
		info('set slitSpeed = '+str(self.mp.slitSpeed))
#		self.camFluo.setSensorMode('PROGRESSIVE')
		self.camFluo.setLightsheetSpeed(self.mp.slitSpeed * self.camFluo.pixelSize / N.abs(self.camFluo.magnification[0]))
		info('set lightsheetSpeed = '+str(self.camFluo.lightsheetSpeed))
		self.camFluo.getLightsheetSpeed()
		info('get lightsheetSpeed = '+str(self.camFluo.lightsheetSpeed))
		self.camFluo.setReadoutDirection('FORWARD')
		self.mp.slitSpeedActual = self.camFluo.lightsheetSpeed * N.abs(self.camFluo.magnification[0]) / self.camFluo.pixelSize
		info('actual slitSpeed = '+str(self.mp.slitSpeedActual))
		self.mp.tExp = self.camFluo.getExposureTime() # write exact exposure time into measurement parameter set+#
		#check if desired exposure time can be kept
		oldExp = self.camFluo.expTime
		if oldExp != self.camFluo.getExposureTime():
			M.getApp().warning("!! Orca Flash WARNING: Could not keep exposure time during measurement! \n" + \
						"				Exposure time set to: %0.2f ms !!" %(self.camFluo.expTime*1E3))
			self.setMeasPar('tExp', self.camFluo.expTime)
			return False	
				
	def prepareMeasurementLightSheet(self):
		"""	
		function executing all tasks needed to prepare measurement in lightsheet mode. For Orca Flash only.
		"""
		#block lasers during preparation of measurement
		laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, \
									args=(True,True))
		laserBlockThread.start()
#		self.excLaser.enableAnalogMod()
		
		if self.excLaser.writeAndReadAnswer('f?') != str(0):
			info('Laser ran into some error')
		
			
		self.mp.syncEventStageMovementDone = self.stage.syncEventMovementDone
		
		#turn off camFluoerManagers and put FluoCam into External Trigger Mode 
		self.hideAndDisableCamMgrs()
		if self.camFluo.acqStarted:
			self.camFluo.abortCurrentAcquisition()		
		
		#turn water cooler on
		self.camFluo.turnSensorCoolerOn()
		
		self.calcAnaOutDataLightSheet_slow()
		self.calcAnaOutDataLightSheet()
		

		#set exposure time
#		self.setTExp(self.mp.tExp) # takes tExp and checks slitwith & exp. time are a valid combination
#===============================================================================
#		self.camFluo.setExposureTime(self.mp.tExp)	# set exposure time in camera 
#		
#		#set camera to light-sheet mode
#		self.camFluo.setTrigger('EXTERNAL')
#		self.mp.slitSpeed = self.mp.slitWidth * self.camFluo.magnification[0] / self.camFluo.getExposureTime()
#		info('set expTime = '+str(self.mp.tExp))
#		info('get expTime = '+str(self.camFluo.expTime))
#		info('set slitSpeed = '+str(self.mp.slitSpeed))
# #		self.camFluo.setSensorMode('PROGRESSIVE')
#		self.camFluo.setLightsheetSpeed(self.mp.slitSpeed * self.camFluo.pixelSize / N.abs(self.camFluo.magnification[0]))
#		info('set lightsheetSpeed = '+str(self.camFluo.lightsheetSpeed))
#		self.camFluo.getLightsheetSpeed()
#		info('get lightsheetSpeed = '+str(self.camFluo.lightsheetSpeed))
#		self.camFluo.setReadoutDirection('FORWARD')
#		self.mp.slitSpeedActual = self.camFluo.lightsheetSpeed * N.abs(self.camFluo.magnification[0]) / self.camFluo.pixelSize
#		info('actual slitSpeed = '+str(self.mp.slitSpeedActual))
#		self.mp.tExp = self.camFluo.getExposureTime() # write exact exposure time into measurement parameter set
#===============================================================================
		##########edit-start
#		self.camFluo.setTrigger('EXTERNAL')
##		self.mp.slitSpeed = self.mp.slitWidth * self.camFluo.magnification[0] / self.camFluo.getExposureTime()
#		self.camFluo.setSensorMode('PROGRESSIVE')
#		self.camFluo.setLightsheetSpeed(0.25e-03,mode = 'DCAM_IDPROP_INTERNAL_LINEINTERVAL') #value represents time between start of exposure of adjacent lines [s]
#		self.camFluo.getLightsheetSpeed(mode = 'DCAM_IDPROP_INTERNAL_LINEINTERVAL') #stores the value in self.camFluo.lightsheetLineinterval
#		self.camFluo.setReadoutDirection('FORWARD')
##		self.mp.slitSpeedActual = self.camFluo.lightsheetSpeed * N.abs(self.camFluo.magnification[0]) / self.camFluo.pixelSize
#		self.mp.tExp = self.camFluo.getExposureTime() # write exact exposure time into measurement parameter set
## 		self.mp.tExp = self.camFluo.lightsheetLineinterval * self.camFluo.chipSize[0]
#		M.getApp().info('ILI='+str(self.camFluo.lightsheetLineinterval)+'seconds')
#		M.getApp().info('camFluo.expTime='+str(self.camFluo.getExposureTime())+'seconds')
		#######edit-end
		
		#=======================================================================
		# #check if desired exposure time can be kept
		# oldExp = self.camFluo.expTime
		# if oldExp != self.camFluo.getExposureTime():
		#	M.getApp().warning("!! Orca Flash WARNING: Could not keep exposure time during measurement! \n" + \
		#				"				Exposure time set to: %0.2f ms !!" %(self.camFluo.expTime*1E3))
		#	self.setMeasPar('tExp', self.camFluo.expTime)
		#	return False	
		#=======================================================================
		
		#set camera output for ARM signal (delayed to permit galvo movement to initial position)
		self.camFluo.setOutputTrigger('READOUTEND', polarity='POSITIVE', delay=0.0, period=0.0001, kind='TRIGGERREADY', preHsyncCount=0, portNum=1)
		#set camera output for FIRE signal
		self.camFluo.setOutputTrigger('READOUTEND', polarity='NEGATIVE', delay=0.0, period=0.0001, kind='TRIGGERREADY', preHsyncCount=0, portNum=2)
		#set camera output for HSYNC signal
#		self.camFluo.setOutputTrigger('HSYNC', polarity='POSITIVE', delay=0.0, period=0.0001, kind='PROGRAMABLE', preHsyncCount=0, portNum=3)
		#move stage to start position
		self.moveStageToStart()
	
		#store initial position of galvo
		self.mp.galvoInitPos = self.galvoPos.position
		#self.galvoPos.moveAbs(self.mp.galvoStart)
		
		#set galvo offset variable according to XZ-alignment
		self.setGalvoOffsetExc()
#		self.setGalvoOffsetSted()
					
		#set desired laser powers and unblock lasers  
#		if self.mp.useExc:
#			if self.excLaser.getLaserOnOffState():	#laser is on
#				self.setLaserPower('ex',self.mp.powerExc)
#			else:
#				M.getApp().warning('Measurement WARNING: Turn exc. laser on first. Abort now.')
#				return False
		
		if self.mp.useSTED:
			if self.stedLaser.getLaserOnOffState():	#laser is on
				self.setLaserCurrent('sted',self.mp.powerSTED)
			else:
				M.getApp().warning('Measurement WARNING: Turn STED laser on first. Abort now.')
				return False
			
		if not self.mp.useSTED and not self.mp.useExc:
			M.getApp().warning('Measurement WARNING: Select a laser line. Abort now.')
			return False
		
#		prepare NIDAQ Tasks
#		self.prepareNIDAQTasksLightSheetMode()
		
		#wait for all preparations to be complete
		self.mp.syncEventStageMovementDone.wait()
		laserBlockThread.join(10)

		#set stage velocity to 10x deltaPos/s
		self.adaptStageVelToMeas()
		
		return True
		
	
	def prepareMeasurementAreaMode(self):
		"""	
		function executing all tasks needed to prepare measurement in area mode. For Orca Flash only.
		"""
		#block lasers during preparation of measurement
		laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, \
									args=(True,True))
		laserBlockThread.start()
	
		self.mp.syncEventStageMovementDone = self.stage.syncEventMovementDone
		
		#turn off camFluoerManagers and put FluoCam into External Trigger Mode 
		self.hideAndDisableCamMgrs()
		if self.camFluo.acqStarted:
			self.camFluo.abortCurrentAcquisition()		
		
		#turn water cooler on
		self.camFluo.turnSensorCoolerOn()
		#set exposure time
		self.camFluo.setExposureTime(self.mp.tExp)	# set exposure time in camera 
		
		#set camera to area mode
		self.camFluo.setTrigger('EXTERNAL')
		self.camFluo.setSensorMode('PROGRESSIVE') 
		self.camFluo.setSensorMode('AREA') 
		self.camFluo.setReadoutDirection('FORWARD')
		self.mp.tExp = self.camFluo.getExposureTime() # write exact exposure time into measurement parameter set
		
		#check if desired exposure time can be kept
		oldExp = self.camFluo.expTime
		if oldExp != self.camFluo.getExposureTime():
			M.getApp().warning("!! Orca Flash WARNING: Could not keep exposure time during measurement! \n" + \
						"				Exposure time set to: %0.2f ms !!" %(self.camFluo.expTime*1E3))
			self.setMeasPar('tExp', self.camFluo.expTime)
			return False	
		
		#set camera output for ARM signal (delayed to permit galvo movement to initial position)
		self.camFluo.setOutputTrigger('READOUTEND', polarity='POSITIVE', delay=0.0, period=0.0001, kind='TRIGGERREADY', preHsyncCount=0, portNum=1)
		#set camera output for FIRE signal
		self.camFluo.setOutputTrigger('READOUTEND', polarity='NEGATIVE', delay=0.0, period=0.0001, kind='TRIGGERREADY', preHsyncCount=0, portNum=2)

		#move stage to start position
		self.moveStageToStart()
	
		#store initial position of galvo
		self.mp.galvoInitPos = self.galvoPos.position
					
		#set desired laser powers and unblock lasers  
		if self.mp.useExc:
			if self.excLaser.getLaserOnOffState():	#laser is on
				self.setLaserPower('ex',self.mp.powerExc)
			else:
				M.getApp().warning('Measurement WARNING: Turn exc. laser on first. Abort now.')
				return False
		
		if self.mp.useSTED:
			if self.stedLaser.getLaserOnOffState():	#laser is on
				self.setLaserCurrent('sted',self.mp.powerSTED)
			else:
				M.getApp().warning('Measurement WARNING: Turn STED laser on first. Abort now.')
				return False
			
		if not self.mp.useSTED and not self.mp.useExc:
			M.getApp().warning('Measurement WARNING: Select a laser line. Abort now.')
			return False
		
#		#prepare NIDAQ Tasks
#		self.prepareNIDAQTasksAreaMode()
		
		#wait for all preparations to be complete
		self.mp.syncEventStageMovementDone.wait()
		laserBlockThread.join(10)

		#set stage velocity to 10x deltaPos/s
		self.adaptStageVelToMeas()
		
		return True
		
		
		
		
	def prepareMeasurement(self):
		"""
		function executing all tasks common to every kind of measurement before
		starting it. For Andor Neo only! Use prepareMeasurementLightSheet of Orca Flash.
		"""
		
		#block lasers during preparation of measurement
		laserBlockThread = thr.Thread(target=self.setBlockLaserBySLM, \
									args=(True,True))
		laserBlockThread.start()
		
	
		self.mp.syncEventStageMovementDone = self.stage.syncEventMovementDone
		
		#turn off camerManagers, set FanSpeed and put FluoCam into ExternalTriggerMode 
		self.cmFluo.setExpTime(self.mp.tExp)
		
		self.mp.oldFanSpeed = self.camFluo.getFanSpeed()
		self.camFluo.setFanSpeed(self.mp.measFanSpeed)
		
		self.hideAndDisableCamMgrs()
		if self.camFluo.acqStarted:
			self.camFluo.abortCurrentAcquisition()
		self.camFluo.setTriggerMode('External')
	
		#check if desired exposure time can be kept
		oldExp = self.camFluo.expTime
		if oldExp != self.camFluo.getExposureTime():
			M.getApp().warning("!! Andor Neo WARNING: Could not keep exposure time during measurement! \n" + \
						"				Exposure time set to: %0.2f ms !!" %(self.camFluo.expTime*1E3))
			#self.cmFluo.updateControlWindow('setParams')
			self.setMeasPar('tExp', self.camFluo.expTime)
			return False
				
		
		
		#move stage to start position
		self.mp.syncEventStageMovementDone.clear() 
		self.moveStageInThread(self.mp.startPos)
	
		#move galvo to start position
		self.galvoPos.moveAbs(self.mp.galvoStart)
		
		
		#set desired laser powers and unblock lasers  
		if self.mp.useExc:
			if self.excLaser.getLaserOnOffState():	#laser is on
				self.setLaserPower('ex',self.mp.powerExc)
			else:
				M.getApp().warning('Measurement WARNING: Turn exc. laser on first. Abort now.')
				return False
		
		if self.mp.useSTED:
			if self.stedLaser.getLaserOnOffState():	#laser is on
				self.setLaserCurrent('sted',self.mp.powerSTED)
			else:
				M.getApp().warning('Measurement WARNING: Turn STED laser on first. Abort now.')
				return False
			
		if not self.mp.useSTED and not self.mp.useExc:
			M.getApp().warning('Measurement WARNING: Select a laser line. Abort now.')
			return False
		
		#prepare NIDAQ Tasks
		self.prepareNIDAQTasks()

		
		#wait for all preparations to be complete
		self.mp.syncEventStageMovementDone.wait()
		laserBlockThread.join(10)
		#M.getApp().info('Measurement info: Stage movement complete.')
		
		#set stage velocity to 10x deltaPos/s
		self.adaptStageVelToMeas()
		
		# wait for fanSpeed to settle
		sleep(self.mp.fanAdaptTime)
		
		return True
		
		
	def finalizeMeasurement(self):
		"""
		stuff to do when the measurement is finished
		"""
				
		#close shutter again just in case
#		self.shutter.close()
				
		self.killNIDAQTasks()
		
		#camera stuff
		if self.camFluo.acqStarted:
			self.camFluo.abortCurrentAcquisition()

			
		#set old stage velocity
		self.stage._setVelocity(self.mp.oldStageVel)
		
		#move galvo back to initial position
		if self.mp.galvoInitPos > -150*1E-6 and self.mp.galvoInitPos < 150*1E6:
			self.galvoPos.moveAbs(self.mp.galvoInitPos)
		else:
			M.getApp().info('Measurement not finalized: Galvo position not reasonable')

		self.setMeasPar('measurementRunning', False)
		#self.mp.measurementRunning = False
		if hasattr(self.mp, 'flirStack'):
			del self.mp.flirStack
		
#		del self.mp.stack
		
		if self.mp.initialIndex < self.mp.numStack/2:
			info('stack number = '+str(self.mp.initialIndex))
			if self.mp.initialIndex == 1:
				self.mp.tExpFluo=self.mp.tExp
				info('expTime after stack-1 = '+str(self.mp.tExpFluo))
#				self.mp.tExp=self.mp.tExpFluo
				
			if self.mp.inTandemMode == True:
				if (self.mp.initialIndex+1)%2 ==0:
#					self.setWheelPos(self.mp.fluoPos+1) # at scat position
					self.wheel.turnClockwise()
					info('new scat stack starts....')
					self.mp.tExp = self.mp.tExpScat
					info('scat tExp set....')
				else:
#					self.setWheelPos(self.mp.fluoPos) # at fluo position
					self.wheel.turnCounterClockwise()
					info('new fluo stack starts....')
					self.mp.tExp = self.mp.tExpFluo
					info('fluo tExp set....')
			else:
				self.mp.tExp = self.mp.tExpFluo
				info('new stack starts....')
			
			#self.startFillingChamber()
			self.mp.initialIndex+=1
			
			self.camFluo.setTrigger(self.camFluo.settings.defaultTrigger)
			self.camFluo.setSensorMode('AREA')	
			self.camFluo.setOutputTrigger('READOUTEND', kind='LOW', portNum=1) # set output trigger port 1 (ARM) to constant low
			self.camFluo.setOutputTrigger('READOUTEND', kind='LOW', portNum=2) # set output trigger port 2 (FIRE)to constant low
			self.camFluo.setOutputTrigger('READOUTEND', kind='LOW', portNum=3) # set output trigger port 3 (HSYNC)to constant low # Hsync is supported only for Lightsheet mode
			self.camFluo.startAcquisition() #makes sure camera display window appears again
			if self.mp.rotateSample == 1:
				self.rotator.TurnDegree(self.mp.rotationAngleStep)
				info('cw rotation')
			sleep(self.mp.dtStacks) # time difference between consecutive stacks
			if self.stedLaser.state == True:
				self.showAndEnableCamMgrs()
				self.moveStageInThread((self.mp.startPos+self.mp.stopPos)/2)
				self.stedLaser.setLaserCurrent(7.8)
				sleep(60)#
				self.stedLaser.setLaserCurrent(0.0)
				sleep(3)#
			self.startMeasurement()
			
		elif self.mp.numStack / 2 <= self.mp.initialIndex < self.mp.numStack:
			self.mp.tExp = self.mp.tExpFluo
			info('new stack starts....')
			
			self.mp.initialIndex+=1
			self.camFluo.setTrigger(self.camFluo.settings.defaultTrigger)
			self.camFluo.setSensorMode('AREA')	
			self.camFluo.setOutputTrigger('READOUTEND', kind='LOW', portNum=1) # set output trigger port 1 (ARM) to constant low
			self.camFluo.setOutputTrigger('READOUTEND', kind='LOW', portNum=2) # set output trigger port 2 (FIRE)to constant low
			self.camFluo.setOutputTrigger('READOUTEND', kind='LOW', portNum=3) # set output trigger port 3 (HSYNC)to constant low # Hsync is supported only for Lightsheet mode
			self.camFluo.startAcquisition() #makes sure camera display window appears again
			if self.mp.rotateSample == 1:
				self.rotator.TurnDegree(self.mp.rotationAngleStep)
				info('ccw rotation')
			sleep(self.mp.dtStacks)
			if self.stedLaser.state == True:
				self.showAndEnableCamMgrs()
				self.moveStageInThread((self.mp.startPos+self.mp.stopPos)/2)
				self.stedLaser.setLaserCurrent(7.8)
				sleep(60)#
				self.stedLaser.setLaserCurrent(0.0)
				sleep(3)
			self.startMeasurement()
			
						
		else:
			self.mp.initialIndex=1
			self.rotator.close(updateGUI = False)
			self.camFluo.setTrigger(self.camFluo.settings.defaultTrigger)
			self.camFluo.setSensorMode('AREA')	
			self.camFluo.setOutputTrigger('READOUTEND', kind='LOW', portNum=1) # set output trigger port 1 (ARM) to constant low
			self.camFluo.setOutputTrigger('READOUTEND', kind='LOW', portNum=2) # set output trigger port 2 (FIRE)to constant low
			self.camFluo.setOutputTrigger('READOUTEND', kind='LOW', portNum=3) # set output trigger port 3 (HSYNC)to constant low # Hsync is supported only for Lightsheet mode
				
			self.camFluo.startAcquisition() #makes sure camera display window appears again
			#self.camFluo.sendSoftwareTrigger() #for transmitting the change of the trigger mode
			
			self.showAndEnableCamMgrs()
			
#			if self.mp.laserModulation:
#				self.setCoboltAnaMod(0)
		
		
	def _abortMeasurement(self):
		
		M.getApp().info('!! Measurement aborted by the user !!')
		self.mp.abortMeasurement = False
		self.finalizeMeasurement()
		

	def prepareNIDAQTasksAreaMode(self):
		"""
		function to create the input and output tasks for camera triggering 
		"""
	
		#create output task
		self.mp.sampleNoMaxOut = 2*self.mp.tExp*self.mp.sampleRateOut;
#		channels = [self.galvoPos.settings.channels[0], self.camFluo.settings.channels[0],self.camFlir.settings.channels[0]]
#		channelRanges = N.array([[-10,10],[-10,10],[-10,10]])
		channels = [self.galvoPos.settings.channels[0], self.camFluo.settings.channels[0]]
		channelRanges = N.array([[-10,10],[-10,10]])		
		
		self.mp.anaOut = NIDAQmx.NIDAQmxOutputTask("anaOut", 1, channels, channelRanges, \
			self.mp.sampleRateOut,self.mp.sampleNoMaxOut, self.mp.sampleNumberTotal, finite=True, scopeWindow = None)

#		self.mp.anaOut = NIDAQmx.NIDAQmxOutputTask("anaOut", 1, channels, channelRanges, \
#			self.mp.sampleRateOut,self.mp.sampleNoMaxOut, finite=True, scopeWindow = None)
					
		#create input task for readout of ARM signal and start polling
		channelRanges = N.array([[-10,10],[-10,10]])
		
		self.mp.anaIn = NIDAQmx.NIDAQmxInputTask('anaIn', 1, \
			self.camFluo.settings.channelsIn, channelRanges, \
			self.mp.sampleRateIn, self.mp.sampleNoMaxIn, finite=False, mode=None)
#import numpy as N
#from MicroscopyPython import NIDAQmx
#anaIn = NIDAQmx.NIDAQmxInputTask('anaIn', 1, [0, 1], N.array([[-10,10],[-10,10]]), 1E4, 1E5, finite=False, mode=None)
#anaIn.start()
#anaIn.getNumberOfAvailableSamples()
#anaIn.getScaledData(5, 1)
#anaIn.getRawData(5, 1)		
		self.startAnaInPolling()
		
	def setDigitalOutputSignal(self, line, state):
		""" Get P0 on BNC2110 to be turned on
		line: line number like P0.0 up to P0.7
		state: True or False
		"""
		# to make high
		self.NIDAQSwitchArray.switchOn(line, state)

			
	def prepareNIDAQTasksLightSheetMode(self):
		"""
		function to create the input and output tasks for camera triggering 
		"""
	
		#create output task
		self.mp.sampleNoMaxOut = 2*self.mp.tExp*self.mp.sampleRateOut;
#		channels = [self.galvoPos.settings.channels[0], self.camFluo.settings.channels[0],self.camFlir.settings.channels[0]]
#		channelRanges = N.array([[-10,10],[-10,10],[-10,10]])
		channels = [self.galvoPos.settings.channels[0], self.camFluo.settings.channels[0],self.camFlir.settings.channels[0], self.excLaser.channels[0]]
		channelRanges = N.array([[-10,10],[-10,10],[-10,10],[-10,10]])
#		self.mp.anaOut = NIDAQmx.NIDAQmxOutputTask_old("anaOut", 1, channels, channelRanges, \
#			self.mp.sampleRateOut,self.mp.sampleNoMaxOut, finite=True, scopeWindow = None)
		
		# only for recording the fluo frames; flir camera too slow here to capture frames at more than 128frames/s
		self.mp.anaOut = NIDAQmx.NIDAQmxOutputTask("anaOut", 1, channels, channelRanges, \
			self.mp.sampleRateOut,self.mp.sampleNoMaxOut, self.mp.sampleNumberTotal, finite=True, scopeWindow = None)
		
#		self.mp.anaOut = NIDAQmx.NIDAQmxOutputTask("anaOut", 1, channels, channelRanges, \
#			self.mp.sampleRateOut,self.mp.sampleNoMaxOut, finite=True, scopeWindow = None)
					
		#create input task for readout of ARM signal and start polling
		channelRanges = N.array([[-10,10],[-10,10]])
		
		self.mp.anaIn = NIDAQmx.NIDAQmxInputTask('anaIn', 1, \
			self.camFluo.settings.channelsIn, channelRanges, \
			self.mp.sampleRateIn, self.mp.sampleNoMaxIn, finite=False, mode=None)
		
		self.startAnaInPolling()

	def prepareNIDAQTasksLightSheetMode_slow(self):
		"""
		function to create the input and output tasks for camera triggering 
		"""
	
		#create output task
		self.mp.sampleNoMaxOut = 2*self.mp.tExp_slow*self.mp.sampleRateOut;
#		channels = [self.galvoPos.settings.channels[0], self.camFluo.settings.channels[0],self.camFlir.settings.channels[0]]
#		channelRanges = N.array([[-10,10],[-10,10],[-10,10]])
		channels = [self.galvoPos.settings.channels[0], self.camFluo.settings.channels[0],self.camFlir.settings.channels[0], self.excLaser.channels[0]]
		channelRanges = N.array([[-10,10],[-10,10],[-10,10],[-10,10]])
#		self.mp.anaOut = NIDAQmx.NIDAQmxOutputTask_old("anaOut", 1, channels, channelRanges, \
#			self.mp.sampleRateOut,self.mp.sampleNoMaxOut, finite=True, scopeWindow = None)
		
		# only for recording the fluo frames; flir camera too slow here to capture frames at more than 128frames/s
		self.mp.anaOut = NIDAQmx.NIDAQmxOutputTask("anaOut", 1, channels, channelRanges, \
			self.mp.sampleRateOut,self.mp.sampleNoMaxOut, self.mp.sampleNumberTotal, finite=True, scopeWindow = None)
		
#		self.mp.anaOut = NIDAQmx.NIDAQmxOutputTask("anaOut", 1, channels, channelRanges, \
#			self.mp.sampleRateOut,self.mp.sampleNoMaxOut, finite=True, scopeWindow = None)
					
		#create input task for readout of ARM signal and start polling
		channelRanges = N.array([[-10,10],[-10,10]])
		
		self.mp.anaIn = NIDAQmx.NIDAQmxInputTask('anaIn', 1, \
			self.camFluo.settings.channelsIn, channelRanges, \
			self.mp.sampleRateIn, self.mp.sampleNoMaxIn, finite=False, mode=None)
		
		self.startAnaInPolling()
			
	def killNIDAQTasks(self):
		#kill opened NIDAQ tasks -> unreserve tasks for controlling of stages by positioner objects
		if hasattr(self.mp, 'anaIn'):
			if self.mp.anaIn is not None:
				M.getApp().info('Measurement Info: Stop AnaIn Thread')
				self.stopAnaInPolling()
				self.mp.pollThread.join()
				self.mp.anaIn.stop()
				del self.mp.anaIn
		if hasattr(self.mp, 'anaOut'):
			if self.mp.anaOut is not None:
				M.getApp().info('Measurement Info: Stop AnaOut Thread')
				self.mp.anaOut.stop()
				del self.mp.anaOut

	def killNIDAQInputTask(self):
		#kill opened NIDAQ tasks -> unreserve tasks for controlling of stages by positioner objects
		if hasattr(self.mp, 'anaIn'):
			if self.mp.anaIn is not None:
				M.getApp().info('Measurement Info: Stop AnaIn Thread')
				self.stopAnaInPolling()
				self.mp.pollThread.join()
				self.mp.anaIn.stop()
#				del self.mp.anaIn
				
	def killNIDAQOutputTask(self):
		if hasattr(self.mp, 'anaOut'):
			if self.mp.anaOut is not None:
				M.getApp().info('Measurement Info: Stop AnaOut Thread')
				self.mp.anaOut.stop()
#				del self.mp.anaOut
		
		
	def startAnaInPolling(self):
		"""
		start polling the analogIn Task in regular intervals
		"""
		self.mp.pollAnaIn = True
		self.mp.pollThread = thr.Thread(target=self.pollAnaIn)
		self.mp.pollThread.start()
	
	def stopAnaInPolling(self):
		"""
		stop polling the analogIn Task in regular intervals
		"""
		self.mp.pollAnaIn = False
	
	def pollAnaIn(self):
		"""
		poll if the camera is ready for exposure
		"""
		
		self.mp.anaIn.start()
		
		while self.mp.pollAnaIn:
			
			try:
				
				if self.mp.pollNoOfSamples == -1:
					pollSamples = min(self.mp.anaIn.getNumberOfAvailableSamples(), self.mp.sampleNoMaxIn)
				else:
					pollSamples = self.mp.pollNoOfSamples
				
				if pollSamples == 0:
					pollSamples = 1
#				info('self.mp.anaIn.getNumberOfAvailableSamples = '+str(self.mp.anaIn.getNumberOfAvailableSamples()))
#				info('AnaIn: Poll ' + str(pollSamples) + ' samples.')
				
				data = self.mp.anaIn.getScaledData(pollSamples, self.mp.pollTimeOut)
				
				# check max the last 0.5 ms for signal change (see also self.mp.pollMaxSamples)
				dataNumSamples = data.shape[1]
				if dataNumSamples > self.mp.pollMaxSamples:
					data = data[:,-self.mp.pollMaxSamples:]
				
				#check for ARM signal
				if N.max(data[0]) >= self.camFluo.settings.signalThreshold:
					if not self.mp.syncEventARMHigh.isSet():
						if self.mp.anaOut.checkTaskDone():
							self.mp.syncEventARMHigh.set()		# Set ARM event only if NIDAQ output is done.
						self.mp.syncEventARMHigh.clear()
				else:
					if self.mp.syncEventARMHigh.isSet():
						self.mp.syncEventARMHigh.clear()
			
				#check for FIRE signal	
				if N.max(data[1]) >= self.camFluo.settings.signalThreshold:
					if self.mp.syncEventExposureFinished.isSet():
						self.mp.syncEventExposureFinished.clear() #still exposing
				else:
					if not self.mp.syncEventExposureFinished.isSet():
						self.mp.syncEventExposureFinished.set()
				sleep(self.mp.pollSleepTime)
				
			except:
				M.getApp().warning('Problem polling AnaIn:')
				M.Core.logError()
				

	def _holoThreadFinished(self):
		self.mp.syncEventHoloReady.set()
		
	def _holoHoThreadFinished(self):
		self.mp.syncEventHoloHoReady.set()
		
		
	def setGalvoOffsetExc(self):
		"""
		this fcn sets self.mp.galvoOff variable according to the current alignment of the beam in the FOV. 
		It allows to compensate an offset of the beam w.r.t. the central pixel row (1024) 
		by utilizig the x0 value generated by the XZ-alignment procedure.
		"""
		if not self.autoAlignXZPar['x0Ex']:
			self.mp.galvoOffExc = 0 # if no alignment was done 
			M.getApp().warning('Measurement WARNING: No galvo offset defined for Exc beam. Run alignment routine first!')
		if self.autoAlignXZPar['x0Ex']:
			centerPx = (self.camFluo.region[1]-self.camFluo.region[0])/2 # pixel in the center of current ROI on camera
			pxOffsetAbs = self.autoAlignXZPar['x0Ex'] # pixel value of x-axis offset of excitation beam
			pxOffset = -(centerPx-pxOffsetAbs) # if positive: beam is in upper half of image
			offsetInMeter = pxOffset * self.camFluo.getPixelSize()[0] # Offset in meter
			
			# checks if offset is more than 1/8 of full chip size
			halfFrameSize = self.camFluo.getChipSize()[0]/2 * self.camFluo.getPixelSize()[0]
			if offsetInMeter < -halfFrameSize/4 or offsetInMeter >= halfFrameSize/4:
				self.mp.galvoOffExc = 0 # if alignment obviously is too bad 
				M.getApp().warning('Measurement WARNING: Galvo offset too high. Check your alignment!')
				return False
			else:
				self.mp.galvoOffExc = offsetInMeter  # sets galvo offset

	def setGalvoOffsetSted(self):
		"""
		this fcn sets self.mp.galvoOff variable according to the current alignment of the beam in the FOV. 
		It allows to compensate an offset of the beam w.r.t. the central pixel row (1024) 
		by utilizig the x0 value generated by the XZ-alignment procedure.
		"""
		if not self.autoAlignXZPar['x0Sted']:
			self.mp.galvoOffSted = 0 # if no alignment was done 
			M.getApp().warning('Measurement WARNING: No galvo offset defined for Sted beam. Run alignment routine first!')
		if self.autoAlignXZPar['x0Sted']:
			centerPx = (self.camFluo.region[1]-self.camFluo.region[0])/2 # pixel in the center of current ROI on camera
			pxOffsetAbs = self.autoAlignXZPar['x0Sted'] # pixel value of x-axis offset of excitation beam
			pxOffset = -(centerPx-pxOffsetAbs) # if positive: beam is in upper half of image
			offsetInMeter = pxOffset * self.camFluo.getPixelSize()[0] # Offset in meter
			
			# checks if offset is more than 1/8 of full chip size
			halfFrameSize = self.camFluo.getChipSize()[0]/2 * self.camFluo.getPixelSize()[0]
			if offsetInMeter < -halfFrameSize/4 or offsetInMeter >= halfFrameSize/4:
				self.mp.galvoOffSted = 0 # if alignment obviously is too bad 
				M.getApp().warning('Measurement WARNING: Galvo offset too high. Check your alignment!')
				return False
			else:
				self.mp.galvoOffSted = offsetInMeter # sets galvo offset				

	def adaptStageVelToMeas(self):
		"""
		adapt stage velocity so that it is 10x deltaPos/s
		limits the stage movement induced vibrations 
		"""
		
		self.mp.oldStageVel = self.stage._getVelocity()
		
		self.mp.newStageVel = N.abs(10*1E3*N.array(self.mp.deltaPos))
		for sIt in range(3):
			self.mp.newStageVel[sIt] = max(self.mp.newStageVel[sIt], self.stage.settings.minVel[sIt])
			self.mp.newStageVel[sIt] = min(self.mp.newStageVel[sIt], self.stage.settings.maxVel[sIt])
	
		self.stage._setVelocity(self.mp.newStageVel)
		
	def setToOldStageVel(self):
		"""
		sets stage velocity to old value (maximum velocity) 
		to enable faster movement to start position.
		To be used together with adaptStageVelToMeas()
		"""
		self.stage._setVelocity(self.mp.oldStageVel)
	
	
	def moveStageInThread(self, pos):
		"""
		call the moveAbs function of our stage in an extra thread,
		snychronize with the self.syncEventStageMovementDone
		"""
		stageMovThread = thr.Thread(target=self.stage.moveAbs, args=(pos,))
		stageMovThread.start()

	def moveStageYaxisInThread(self, pos):
		"""
		call the moveAbs function of our stage in an extra thread,
		snychronize with the self.syncEventStageMovementDone
		"""
		stageYaxisMovThread = thr.Thread(target=self.stage.moveAbsYaxis, args=(pos,))
		stageYaxisMovThread.start()
		
	def moveStageToStart(self):
		"""
		moves the stage to the start position and checks from which side the motor is comming
		to account for gear backlash (ca. 2 um). This is necessary to avoid multiple images at 
		one position in the stack for small steps. Compensates for x-axis only!
		"""
		# is delta positive or negative, i.e. in which direction is the measurement going?
		if self.mp.deltaPos[0] > 0:
			if self.stage.position[0] > self.mp.startPos[0]: # this case would cause problems
				if self.stage.coordinateRanges[1][0] < self.mp.startPos[0]+3e-6: # too close to limits
					# stage out of range!!
					M.getApp().warning('Measurement WARNING: Stage out of range. Abort!')
					self.finalizeMeasurement()
				else:
					# move stage a little bit further than start position
					self.mp.syncEventStageMovementDone.clear() 
					self.moveStageInThread(self.mp.startPos-[2.5e-6,0,0])
					self.mp.syncEventStageMovementDone.wait()
					# now approach the start position from the correct side
					self.mp.syncEventStageMovementDone.clear() 
					self.moveStageInThread(self.mp.startPos)
			
			else: # the motor approches the start position from the correct side -> no problem
				self.mp.syncEventStageMovementDone.clear() 
				self.moveStageInThread(self.mp.startPos)
		
		elif self.mp.deltaPos[0] < 0:
			if self.stage.position[0] < self.mp.startPos[0]: # this case would cause problems
				if self.stage.coordinateRanges[0][0] > self.mp.startPos[0]-3e-6: # too close to limits
					# stage out of range!!
					M.getApp().warning('Measurement WARNING: Stage out of range. Abort!')
					self.finalizeMeasurement()
				else:
					# move stage a little bit further than start position
					self.mp.syncEventStageMovementDone.clear() 
					self.moveStageInThread(self.mp.startPos+[2.5e-6,0,0])
					self.mp.syncEventStageMovementDone.wait()
					M.getApp().info('STAGE pos case 2 = ' + str(self.stage.getData()[0]))
					# now approach the start position from the correct side
					self.mp.syncEventStageMovementDone.clear() 
					self.moveStageInThread(self.mp.startPos)
					M.getApp().info('STAGE pos case 2 = ' + str(self.stage.getData()[0]))
			
			else: # the motor approches the start position from the correct side -> no problem
				self.mp.syncEventStageMovementDone.clear() 
				self.moveStageInThread(self.mp.startPos)
		
		else: # no stage movement during measurement, i.e. nothing extra to do
			self.mp.syncEventStageMovementDone.clear() 
			self.moveStageInThread(self.mp.startPos)
			
		# y-axis and z-axis can be implementet here
			
	
	def storeFrameSeriesInRamAndDisk(self, storeInfo=''):
		"""
		store 
		"""
		self.mp.getFrameThread = thr.Thread(target=self._storeFrameSeriesInRamAndDisk, args=(storeInfo,))
		self.mp.getFrameThread.start()
		
	def saveXMLfile(self, size_z, delta_y, mode):

		xml_content = '<?xml version="1.0" encoding="utf-8" standalone="no"?>\n' + \
		              '<SpimData version="0.2">\n' + \
		              '  <BasePath type="relative">.</BasePath>\n' + \
		              '  <SequenceDescription>\n' + \
		              '\n' + \
		              '    <ImageLoader format="bdv.hdf5">\n' + \
		              '      <hdf5 type="relative">' + str(self.mp.hdf5FilePrefix) + str(mode) + '.h5</hdf5>\n' + \
		              '    </ImageLoader>\n' + \
		              '\n' + \
		              '    <ViewSetups>\n' + \
		              '\n' + \
		              '      <ViewSetup>\n' + \
		              '        <id>0</id>\n' + \
		              '        <name>P='+str(self.excLaser.getLaserPower()*1E3)+'mW'+'_NA='+str(round(self.getBeamNAex(),2))+'_slitW='+str(int(self.mp.slitWidth))+'px_tExp='+str(round(self.mp.tExp*1E3,3))+'ms'+'</name>\n' + \
		              '        <size>2048 2048 ' + str(size_z) + '</size>\n' + \
		              '        <voxelSize>\n' + \
		              '          <unit>micrometer</unit>\n' + \
		              '          <size>0.1625 0.1625 ' + str(round(N.abs(delta_y),3)) + '</size>\n' + \
		              '        </voxelSize>\n' + \
		              '        <attributes>\n' + \
		              '          <channel>0</channel>\n' + \
		              '        </attributes>\n' + \
		              '      </ViewSetup>\n' + \
		              '\n' + \
		              '    </ViewSetups>\n' + \
		              '\n' + \
		              '    <Timepoints type="range">\n' + \
		              '      <first>0</first>\n' + \
		              '      <last>0</last>\n' + \
		              '    </Timepoints>\n' + \
		              '\n' + \
		              '  </SequenceDescription>\n' + \
		              '\n' + \
		              '  <ViewRegistrations>\n' + \
		              '    <ViewRegistration timepoint="0" setup="0">\n' + \
		              '      <ViewTransform type="affine">\n' + \
		              '        <affine>0.1625 0.0 0.0 0.0 0.0 0.1625 0.0 0.0 0.0 0.0 ' + str(round(N.abs(delta_y),3)) + ' 0.0</affine>\n' + \
		              '      </ViewTransform>\n' + \
		              '    </ViewRegistration>\n' + \
		              '  </ViewRegistrations>\n' + \
		              '</SpimData>'
		
		with open(str(self.mp.hdf5FilePrefix) + str(mode) + '.xml', 'w') as f:
			f.write(xml_content)

	def _storeFrameSeriesInRamAndDisk(self, storeInfo=''):
		"""
		get all frames from the current frame series acquired by the camera
		"""
		
		oldDir = os.getcwd()

		new_directory = os.path.join(oldDir, str(self.mp.hdf5FilePrefix) + str(self.mp.measMode))
		self.saveXMLfile(self.mp.numFrames, self.mp.deltaPos[0]*1E6, self.mp.measMode)
		# Create the file sub-directory
		os.makedirs(new_directory)
		
		#create directory to write data to
		os.chdir(new_directory)	
#		os.chdir(LSM_output_dir)	
#		self.mp.measDir = os.getcwd()
		
#		frameShape = self.camFluo.frame.shape
		
		#preapre hdf5 file
#		self.mp.hdf5FilePrefix = strftime('%Y-%m-%d %H-%M-%S ')
#		self.mp.hdf5Stack = HDF5ImageStack.HDF5ImageStack(self.mp.hdf5FilePrefix + storeInfo, \
#										frameShape, dtype = N.uint16, \
#										complevel = self.mp.hdf5compLevel,
#										expectedrows=self.mp.numFrames)
		
#		self.saveXMLfile(self.mp.numFrames, self.mp.deltaPos[0]*1E6, 'LightSheet')
		# reset stacks
#		self.mp.stack = N.zeros([self.mp.numFrames, frameShape[0], frameShape[1]], dtype=N.uint16)
#		self.mp.stack = N.zeros([self.mp.writeChunksFluo, frameShape[0], frameShape[1]], dtype=N.uint16)
#		self.mp.frameAcquisitionTimes = N.zeros([self.mp.numFrames])
		
#		toWrite = 0
#		lw = 0			# array position last written
		while self.mp.currentFrame < self.mp.numFrames:
			#sleep(self.camFluo.getReadoutTime()) # wait for the frame to be recorded before string to HDD
			
			if self.mp.abortMeasurement:
				break # if the flag was set no further frames are captured
			
			frame = self.camFluo.getDataFromSeries(self.mp.currentFrame) # take frame from buffer
			
			if frame is not None:
				self.mp.currentFrame += 1	
#				acqTime = self.camFluo.seriesAcquisitionTimes[self.mp.currentFrame]
				
##				self.mp.frameAcquisitionTimes[self.mp.currentFrame] = (acqTime)
##				self.mp.stack[self.mp.currentFrame,:,:] = frame
#				self.mp.stack[toWrite,:,:] = frame
##				info('single frame is put in a 3d-stack' )
#				#write frame to disk
#				#self.mp.hdf5Stack.append(frame, acqTime )
				filename = "LSM_%05d" %(self.mp.currentFrame)
				frameToTIFF(frame, filename)
				
#				toWrite += 1
			
#			if toWrite == self.mp.writeChunksFluo:
##				self.mp.hdf5Stack.append( self.mp.stack[lw:lw+toWrite,:,:], self.mp.frameAcquisitionTimes[lw:lw+toWrite:] )
##				self.mp.hdf5Stack.append( self.mp.stack, self.mp.frameAcquisitionTimes[lw:lw+toWrite:] )
#				self.mp.hdf5Stack.append( self.mp.stack )
#				lw = lw+toWrite
#				toWrite = 0	
#				lw=0
#				info('a chunk of ' + str(self.mp.writeChunksFluo) + ' Orca images is saved!' )
#					
#		if toWrite > 0:
##			self.mp.hdf5Stack.append( self.mp.stack[lw:lw+toWrite,:,:], self.mp.frameAcquisitionTimes[lw:lw+toWrite:] )
##			self.mp.hdf5Stack.append( self.mp.stack, self.mp.frameAcquisitionTimes[lw:lw+toWrite:] )
#			self.mp.hdf5Stack.append( self.mp.stack[lw:lw+toWrite,:,:] )
		
#		self.mp.hdf5Stack.append( self.mp.stack )
								
		#write metadata to hdf5 file and close file
#		self.mp.hdf5Stack.setMetaData('storeInfo', storeInfo)
#		self.mp.hdf5Stack.setMetaData('tExp', self.mp.tExp)
#		self.mp.hdf5Stack.setMetaData('agarCylRefPos', N.asarray(self.mo.refPos,dtype=N.float32))
#		self.mp.hdf5Stack.setMetaData('startPos', N.asarray(self.mp.startPos,dtype=N.float32))
#		self.mp.hdf5Stack.setMetaData('stopPos', N.asarray(self.mp.stopPos,dtype=N.float32))
#		self.mp.hdf5Stack.setMetaData('deltaPos', N.asarray(self.mp.deltaPos,dtype=N.float32))
#		self.mp.hdf5Stack.setMetaData('galvoStart', self.mp.galvoStart[0])
#		self.mp.hdf5Stack.setMetaData('galvoStop', self.mp.galvoStop[0])
#		if self.mp.measMode.lower() == 'confocal':
#			self.mp.hdf5Stack.setMetaData('galvoDeltaSteps', self.mp.galvoDeltaSteps[0])
#			self.mp.hdf5Stack.setMetaData('galvoDeltaBeams', self.mp.galvoDeltaBeams[0])
#			self.mp.hdf5Stack.setMetaData('galvoBeamsPerImage', self.mp.galvoBPI)
#			self.mp.hdf5Stack.setMetaData('galvoImagesPerPlane', self.mp.galvoIPP)
#		if self.mp.useExc:
#			self.mp.hdf5Stack.setMetaData('powerExc', self.mp.powerExc)
#		else:
#			self.mp.hdf5Stack.setMetaData('powerExc', 0)
#		if self.mp.useSTED:
#			self.mp.hdf5Stack.setMetaData('powerSTED', self.mp.powerSTED)
#		else:
#			self.mp.hdf5Stack.setMetaData('powerSTED', 0)
#		self.mp.hdf5Stack.setMetaData('holoLabels', N.asarray(self.mp.holoLabels))
#		self.mp.hdf5Stack.setMetaData('numFrames', self.mp.numFrames)
#		self.mp.hdf5Stack.setMetaData('numFramesPerHolo', self.mp.numFramesPerHolo)
#		self.mp.hdf5Stack.setMetaData('numHolo', self.mp.holoNum)
#		
#		# store large metaData as additional dataSet to avoid HDF5 attribute error
#		self.mp.hdf5Stack.createNewDataSet('frameCycleTimes', (0, ), N.float32)
#		self.mp.hdf5Stack.createNewDataSet('framePositions', (0, 3), N.float32)
#		self.mp.hdf5Stack.createNewDataSet('galvoPositions', (0, ), N.float32)
#		self.mp.hdf5Stack.createNewDataSet('holoIndices', (0, ), N.float32)
#		
#		self.mp.hdf5Stack.addToDataSet('frameCycleTimes', N.asarray(self.mp.frameCycleTimes, dtype=N.float32) )
#		self.mp.hdf5Stack.addToDataSet('framePositions', N.asarray(self.mp.framePositions, dtype=N.float32) )
#		self.mp.hdf5Stack.addToDataSet('galvoPositions', N.asarray(self.mp.galvoPositions, dtype=N.float32) )
#		self.mp.hdf5Stack.addToDataSet('holoIndices', N.asarray(self.mp.holoInd, dtype=N.float32) )
		
#		self.mp.syncEventFlirStackAcquired.wait()
		
#		self.mp.stack = N.asarray(self.mp.stack)
		self.mp.syncEventStackAcquired.set()	#do this here or wait for close() to complete??

#		self.mp.hdf5Stack.close()
		M.getApp().info("Measurement info: LSM images saved!")
		
		if self.mp.record_BFP:
			self.mp.syncEventFlirInStack.wait()
##			self.mp.flirhdf5Stack.append( self.mp.flirStack )
#			self.saveFlirHdf5Stack()
##			self.mp.syncEventFlirStackAcquired.set()
##			self.mp.flirhdf5Stack.close()
			self.mp.syncEventFlirInStack.clear()
		
			M.getApp().info("Measurement info: FLIR images saved!")
			
		os.chdir(oldDir)

	def calcAnaOutDataLightSheet(self):
		"""
		calculate data array for the analog out task in case of Orca light sheet
		acquisition
		"""
		self.setOrcaParameters_fast()
		#calculate scan range (for explanation see diagram labbook Tobias Meinert 13/09/25 or Luis Koebele 23/03/16) 
		self.mp.scanAreaExtention = self.camFluo.getExposureTime() * self.mp.slitSpeedActual / 2.0 - N.abs(self.camFluo.magnification[0]) / 2.0
# 		self.mp.scanAreaExtention = (self.mp.slitWidth * N.abs(self.camFluo.magnification[0]) / 2.0) - N.abs(self.camFluo.magnification[0]) / 2.0
#		self.mp.scanAreaExtention = 0
		info('scanAreaExtention='+str(self.mp.scanAreaExtention))
		self.mp.lowerBound = (self.camFluo.region[0] - self.camFluo.chipSize[0]/2) * self.camFluo.magnification[0] - self.mp.scanAreaExtention
		self.mp.upperBound = ((self.camFluo.region[1]+1) - self.camFluo.chipSize[0]/2) * self.camFluo.magnification[0] + self.mp.scanAreaExtention
		self.mp.scanArea = self.mp.upperBound - self.mp.lowerBound
		info('scanArea='+str(self.mp.scanArea))
		#calculate time segments and number of samples per time segment (for explanation see diagram labbook Tobias Meinert 13/09/25 or Luis Koebele 23/03/16)  
		self.camFluo.getLightsheetSpeed(mode='DCAM_IDPROP_INTERNAL_LINEINTERVAL')
		self.mp.timeWait = self.mp.lightSheetDelayLines * self.camFluo.lightsheetLineinterval
		self.mp.timeScan = (self.mp.scanArea) / (self.mp.slitSpeedActual* self.mp.galvoSpeedFactor)
		info('slitspeedActual = '+str(self.mp.slitSpeedActual))
#		self.mp.timeScan = (self.mp.scanArea / N.abs(self.camFluo.magnification[0])) * self.camFluo.lightsheetLineinterval
		#self.mp.timeMoveBack = 50.0*self.camFluo.lightsheetLineinterval  # This is a dynamic alternative to the fixed value. Problem: for fast scans timeMoveBack gets really short
		self.mp.timeWaitRestart = 0 # Tobi is using 0.5 here since he needs to start and stop NIDAQ output each time
		self.mp.timeTotal = self.mp.timeWait + self.mp.timeScan + self.mp.timeMoveBack + self.mp.timeWaitRestart
		
		info('time to scan = '+str(self.mp.timeScan))

		self.mp.sampleNumberWait = int(N.round(self.mp.timeWait * self.mp.sampleRateOut))
		self.mp.sampleNumberScan = int(N.round(self.mp.timeScan * self.mp.sampleRateOut))
#		info(self.mp.sampleNumberScan)
		self.mp.sampleNumberMoveBack = int(N.round(self.mp.timeMoveBack * self.mp.sampleRateOut))
		self.mp.sampleNumberWaitRestart = int(N.round(self.mp.timeWaitRestart * self.mp.sampleRateOut))
		
		self.mp.sampleNumberTotal = self.mp.sampleNumberWait + self.mp.sampleNumberScan + self.mp.sampleNumberMoveBack + self.mp.sampleNumberWaitRestart

		#generate mirror wave						

		self.mp.waveWaitMeter = N.ones(int(self.mp.sampleNumberWait)) * int(self.mp.lowerBound)

		
		stepSize = (self.mp.scanArea) / (self.mp.sampleNumberScan - 1.0)
		self.mp.waveScanMeter = N.arange(self.mp.lowerBound, self.mp.upperBound + stepSize/2.0, stepSize)
		
		stepSize = (self.mp.scanArea) / (self.mp.sampleNumberMoveBack - 1.0)
		self.mp.waveMoveBackMeter = N.arange(self.mp.lowerBound, self.mp.upperBound + stepSize/2.0, stepSize)[::-1]
		
		self.mp.waveWaitRestartMeter = N.ones(self.mp.sampleNumberWaitRestart) * int(self.mp.lowerBound)

		self.mp.waveGalvoPositionerMeterExc = N.append(N.append(N.append(self.mp.waveWaitMeter, self.mp.waveScanMeter), self.mp.waveMoveBackMeter), self.mp.waveWaitRestartMeter) + self.mp.galvoOffExc #galvoOff is the offset in um of the beam w.r.t. the center line of the camera 
		self.mp.waveGalvoPositionerVoltExc=self.mp.waveGalvoPositionerMeterExc*self.galvoPos.coordinateToChannelMapping[0,0]
		
		#generate camera trigger
		self.mp.camTrigger = N.append(N.ones(self.mp.sampleNumberWait+self.mp.sampleNumberScan), N.zeros(self.mp.sampleNumberMoveBack+self.mp.sampleNumberWaitRestart))
		self.mp.camTriggerVolt = self.mp.camTrigger * self.camFluo.settings.triggerVoltage			
#===============================================================================
		self.mp.flirTriggerVolt = N.zeros(self.mp.sampleNumberTotal)
#===============================================================================
		# generate laser analog wave#
		if self.mp.laserModulation:
			self.mp.coboltTriggerOn = N.ones(self.mp.sampleNumberTotal)
			self.mp.coboltTriggerHighVolt = self.mp.coboltTriggerOn * float(self.mp.coboltTriggerHigh)
			self.mp.anaOutDataExcHigh = N.array([self.mp.waveGalvoPositionerVoltExc, self.mp.camTriggerVolt, self.mp.flirTriggerVolt, self.mp.coboltTriggerHighVolt]).astype(float)
			info('high laser power for fast acquisition')
		else:
			self.mp.coboltTriggerOffVolt = N.zeros(self.mp.sampleNumberTotal)
			self.mp.anaOutDataExc = N.array([self.mp.waveGalvoPositionerVoltExc, self.mp.camTriggerVolt, self.mp.flirTriggerVolt, self.mp.coboltTriggerOffVolt]).astype(float)

#		self.mp.anaOutDataExc = N.array([self.mp.waveGalvoPositionerVoltExc, self.mp.camTriggerVolt, self.mp.flirTriggerVolt]).astype(float)
		info(N.shape(self.mp.flirTriggerVolt))
			
	def setLightsheetAnalogDataToDAQ(self):
		if self.mp.coboltState:
			self.mp.anaOut.setData(self.mp.anaOutDataCoboltOn,autostart=False)
		else:
			self.mp.anaOut.setData(self.mp.anaOutDataKatanaOn,autostart=False)
				
	def calcAnaOutDataLightSheet_slow(self):
		"""
		calculate data array for the analog out task in case of Orca light sheet
		acquisition
		"""
		self.setOrcaParameters_slow()
		#calculate scan range (for explanation see diagram labbook Tobias Meinert 13/09/25 or Luis Koebele 23/03/16) 
		self.mp.scanAreaExtention = self.camFluo.getExposureTime() * self.mp.slitSpeedActual / 2.0 - N.abs(self.camFluo.magnification[0]) / 2.0
# 		self.mp.scanAreaExtention = (self.mp.slitWidth * N.abs(self.camFluo.magnification[0]) / 2.0) - N.abs(self.camFluo.magnification[0]) / 2.0
#		self.mp.scanAreaExtention = 0
		info('scanAreaExtention='+str(self.mp.scanAreaExtention))
		self.mp.lowerBound = (self.camFluo.region[0] - self.camFluo.chipSize[0]/2) * self.camFluo.magnification[0] - self.mp.scanAreaExtention
		self.mp.upperBound = ((self.camFluo.region[1]+1) - self.camFluo.chipSize[0]/2) * self.camFluo.magnification[0] + self.mp.scanAreaExtention
		self.mp.scanArea = self.mp.upperBound - self.mp.lowerBound
		info('scanArea='+str(self.mp.scanArea))
		#calculate time segments and number of samples per time segment (for explanation see diagram labbook Tobias Meinert 13/09/25 or Luis Koebele 23/03/16)  
		self.camFluo.getLightsheetSpeed(mode='DCAM_IDPROP_INTERNAL_LINEINTERVAL')
		self.mp.timeWait = self.mp.lightSheetDelayLines * self.camFluo.lightsheetLineinterval
		self.mp.timeScan = (self.mp.scanArea) / (self.mp.slitSpeedActual* self.mp.galvoSpeedFactor)
		info('slitspeedActual = '+str(self.mp.slitSpeedActual))
#		self.mp.timeScan = (self.mp.scanArea / N.abs(self.camFluo.magnification[0])) * self.camFluo.lightsheetLineinterval
		#self.mp.timeMoveBack = 50.0*self.camFluo.lightsheetLineinterval  # This is a dynamic alternative to the fixed value. Problem: for fast scans timeMoveBack gets really short
		self.mp.timeWaitRestart = 0 # Tobi is using 0.5 here since he needs to start and stop NIDAQ output each time
		self.mp.timeTotal = self.mp.timeWait + self.mp.timeScan + self.mp.timeMoveBack + self.mp.timeWaitRestart
		
		info('time to scan = '+str(self.mp.timeScan))

		self.mp.sampleNumberWait = int(N.round(self.mp.timeWait * self.mp.sampleRateOut))
		self.mp.sampleNumberScan = int(N.round(self.mp.timeScan * self.mp.sampleRateOut))
#		info(self.mp.sampleNumberScan)
		self.mp.sampleNumberMoveBack = int(N.round(self.mp.timeMoveBack * self.mp.sampleRateOut))
		self.mp.sampleNumberWaitRestart = int(N.round(self.mp.timeWaitRestart * self.mp.sampleRateOut))
		
		self.mp.sampleNumberTotal = self.mp.sampleNumberWait + self.mp.sampleNumberScan + self.mp.sampleNumberMoveBack + self.mp.sampleNumberWaitRestart

		#generate mirror wave						

		self.mp.waveWaitMeter = N.ones(int(self.mp.sampleNumberWait)) * int(self.mp.lowerBound)

		
		stepSize = (self.mp.scanArea) / (self.mp.sampleNumberScan - 1.0)
		self.mp.waveScanMeter = N.arange(self.mp.lowerBound, self.mp.upperBound + stepSize/2.0, stepSize)
		
		stepSize = (self.mp.scanArea) / (self.mp.sampleNumberMoveBack - 1.0)
		self.mp.waveMoveBackMeter = N.arange(self.mp.lowerBound, self.mp.upperBound + stepSize/2.0, stepSize)[::-1]
		
		self.mp.waveWaitRestartMeter = N.ones(self.mp.sampleNumberWaitRestart) * int(self.mp.lowerBound)

		self.mp.waveGalvoPositionerMeterExc = N.append(N.append(N.append(self.mp.waveWaitMeter, self.mp.waveScanMeter), self.mp.waveMoveBackMeter), self.mp.waveWaitRestartMeter) + self.mp.galvoOffExc #galvoOff is the offset in um of the beam w.r.t. the center line of the camera 
		self.mp.waveGalvoPositionerVoltExc=self.mp.waveGalvoPositionerMeterExc*self.galvoPos.coordinateToChannelMapping[0,0]
		
		#generate camera trigger
		self.mp.camTrigger = N.append(N.ones(self.mp.sampleNumberWait+self.mp.sampleNumberScan), N.zeros(self.mp.sampleNumberMoveBack+self.mp.sampleNumberWaitRestart))
		self.mp.camTriggerVolt = self.mp.camTrigger * self.camFluo.settings.triggerVoltage			

		if self.mp.record_BFP:
			self.mp.sampleNumberFlirScanPiece = int(self.mp.sampleNumberScan // self.mp.num_scan_x)
			self.mp.sampleNumberFlirRemaining = int(self.mp.sampleNumberScan % self.mp.num_scan_x)
			
			self.mp.timeFlirHigh = 0.2E-3 # 1 ms of trigger signal high
			
#			self.mp.sampleNumberFlirHigh = int(N.round(self.mp.timeFlirHigh * self.mp.anaOut.getSampleRate()))
			self.mp.sampleNumberFlirHigh = int(N.round(self.mp.timeFlirHigh * self.mp.sampleRateOut))
			self.mp.sampleNumberFlirLow = self.mp.sampleNumberFlirScanPiece - self.mp.sampleNumberFlirHigh
	
			self.mp.flirHigh01 = N.ones((self.mp.sampleNumberFlirHigh,), dtype=int) # sampleNumberFlirHigh is same in all num_scan_x pieces
			self.mp.flirLow01 = N.zeros((self.mp.sampleNumberFlirLow,), dtype=int)
			self.mp.flirRemaining01 = N.zeros((self.mp.sampleNumberFlirRemaining,), dtype=int)
			
			
#			result = N.concatenate([self.mp.flirHigh01, self.mp.flirLow01])
			result = N.concatenate([self.mp.flirLow01, self.mp.flirHigh01])
	#		info(result.shape)
			result = N.tile(result, self.mp.num_scan_x)
	#		info(result.shape)
			
			self.mp.flirTriggerScan = N.concatenate([result, self.mp.flirRemaining01])
#			self.mp.flirTriggerScan = N.concatenate([self.mp.flirRemaining01, result ])
	#		info(self.mp.flirTriggerScan.shape)
			#generate flir trigger
			self.mp.flirTrigger = N.append(N.append(N.zeros(self.mp.sampleNumberWait), self.mp.flirTriggerScan), N.zeros(self.mp.sampleNumberMoveBack+self.mp.sampleNumberWaitRestart))
	
			self.mp.flirTriggerVolt = self.mp.flirTrigger * self.camFlir.settings.triggerVoltage
		else:
			self.mp.flirTriggerVolt = N.zeros(self.mp.sampleNumberTotal)

		# generate laser analog wave#
		if self.mp.laserModulation:
			self.mp.coboltTriggerOn = N.ones(self.mp.sampleNumberTotal)
			self.mp.coboltTriggerLowVolt = self.mp.coboltTriggerOn * float(self.mp.coboltTriggerLow)
			self.mp.anaOutDataExcLow = N.array([self.mp.waveGalvoPositionerVoltExc, self.mp.camTriggerVolt, self.mp.flirTriggerVolt, self.mp.coboltTriggerLowVolt]).astype(float)
			info('low laser power for slow acquisition')
		else:
			self.mp.coboltTriggerOffVolt = N.zeros(self.mp.sampleNumberTotal)
			self.mp.anaOutDataExc_slow = N.array([self.mp.waveGalvoPositionerVoltExc, self.mp.camTriggerVolt, self.mp.flirTriggerVolt, self.mp.coboltTriggerOffVolt]).astype(float)
			
		info(N.shape(self.mp.flirTriggerVolt))
	
	def calcAnaOutDataAreaModeSlow(self, steps):
		"""
		calculates data array for the analog output task to create static beams after a long time when captured by 
		both orca and flir
		steps: how much should it galvo mirror jump by x1 or x2 or x3 from its initial lower position in one go, and stop for timeBeamStat
		"""
		#prepare mirror data
		self.mp.timeBeamStat = 0.05 #32 ms is enough for each beam position
		samplesWaitStart = N.round(self.mp.timeWaitStart*self.mp.sampleRateOut)
		samplesBeamStat = N.floor(self.mp.timeBeamStat*self.mp.sampleRateOut)
#		samplesWaitMed = N.round(self.mp.timeWaitMed*self.mp.sampleRateOut)
		samplesTot = samplesWaitStart+samplesBeamStat
		
		#generate mirror wave						
#		self.mp.waveWaitMeter = N.ones(self.mp.sampleNumberWait) * self.mp.lowerBound
#		self.mp.waveWaitMeter = N.ones(int(samplesWaitStart)) * int(-150*1E-6)
#
#		stepSize = 50*1E-6
#		self.mp.waveScanMeter = N.ones(int(samplesBeamStat)) * int(-150*1E-6 + steps * stepSize)
#
#		self.mp.waveGalvoPositionerMeter = N.append(self.mp.waveWaitMeter, self.mp.waveScanMeter)#galvoOff is the offset in um of the beam w.r.t. the center line of the camera 
#		gData=self.mp.waveGalvoPositionerMeter*self.galvoPos.coordinateToChannelMapping[0,0]
		
		#compute mirror voltages
		self.mp.scanAreaExtention = 0
		self.mp.lowerBound = (self.camFluo.region[0] - self.camFluo.chipSize[0]/2) * self.camFluo.magnification[0] - self.mp.scanAreaExtention
		self.mp.upperBound = ((self.camFluo.region[1]+1) - self.camFluo.chipSize[0]/2) * self.camFluo.magnification[0] + self.mp.scanAreaExtention
		self.mp.scanArea = self.mp.upperBound - self.mp.lowerBound
		scanDeltaSteps = self.mp.scanArea / (self.numFramesFlir - 1)
		gAmpStart = self.mp.lowerBound * N.asarray(self.galvoPos.coordinateToChannelMapping)[0][0]
#		gAmpDeltaBeams = self.mp.galvoDeltaBeams[0]*N.asarray(self.galvoPos.coordinateToChannelMapping)[0][0]
		gAmpDeltaSteps = scanDeltaSteps * N.asarray(self.galvoPos.coordinateToChannelMapping)[0][0]
		
		gDataWaitStart = gAmpStart*N.ones(int(samplesWaitStart))
		gDataBeam = gAmpStart + steps * gAmpDeltaSteps * N.ones(int(samplesBeamStat))
										
		
		gData = N.concatenate((gDataWaitStart,gDataBeam))
		
		#Triggering orca camera
		samplesTrig = max( N.round(0.005*self.mp.sampleRateOut), 10) # 5 ms is enough to trigger
		tDataTrig = self.camFluo.settings.triggerVoltage*N.ones(int(samplesTrig))
		tDataWait = N.zeros(int(samplesTot-samplesTrig))
		
		tData = N.concatenate((tDataTrig, tDataWait))
		
		#send anaOut data 	
		self.mp.anaOutData = N.array([gData,tData])
#		info(gData.shape)
#		info(tData.shape)		
		self.mp.anaOut.setData(self.mp.anaOutData,autostart=False)
		
	def calcAnaOutDataAreaMode(self):
		"""
		calculate data array for the analog output task in case of one or more static (one position per frame) beams 
		recorded in area mode. Exact same as calcAnaOutDataConf().
		"""
		
		#prepare mirror data
		self.mp.timeScan = self.mp.tExp
		self.mp.timeBeamStat = self.mp.tExp/self.mp.galvoBPI
		
		self.mp.timeTot = self.mp.timeWaitStart+self.mp.timeScan+self.mp.timeWaitMed
		
		samplesWaitStart = N.round(self.mp.timeWaitStart*self.mp.sampleRateOut)
		samplesScan = N.round(self.mp.timeScan*self.mp.sampleRateOut)
		samplesBeamStat = N.floor(self.mp.timeBeamStat*self.mp.sampleRateOut)
		samplesWaitMed = N.round(self.mp.timeWaitMed*self.mp.sampleRateOut)
		self.mp.sampleNumberTotal = samplesWaitStart+samplesScan+samplesWaitMed
		
		#compute mirror voltages
		gAmpStart = self.mp.galvoStart[0]*N.asarray(self.galvoPos.coordinateToChannelMapping)[0][0]
		gAmpDeltaBeams = self.mp.galvoDeltaBeams[0]*N.asarray(self.galvoPos.coordinateToChannelMapping)[0][0]
		gAmpDeltaSteps = self.mp.galvoDeltaSteps[0]*N.asarray(self.galvoPos.coordinateToChannelMapping)[0][0]
		
		
		gDataWaitStart = gAmpStart*N.ones((int(samplesWaitStart),), dtype='uint64')
		gDataDeltaBeams = N.array([])
		for it in range(self.mp.galvoBPI):
			gDataBeam = gAmpStart + it * gAmpDeltaBeams * N.ones((int(samplesBeamStat),), dtype='uint64')
			gDataDeltaBeams = N.concatenate((gDataDeltaBeams,gDataBeam))
		
		if len(gDataDeltaBeams) != samplesScan:
			gDataDeltaBeams = N.concatenate((gDataDeltaBeams, \
								(self.mp.galvoBPI-1)*gAmpDeltaBeams*N.ones((int(samplesScan-len(gDataDeltaBeams)),), dtype='uint64')  ))
										
		gDataWaitMed = gDataDeltaBeams[-1]*N.ones((int(samplesWaitMed),), dtype='uint64')
		
		gDataWaitMed[-1] = gAmpStart+gAmpDeltaSteps
		
		gData = N.concatenate((gDataWaitStart,gDataDeltaBeams,gDataWaitMed))
		
		#build camera trigger data
		samplesTrig = max( N.round(0.5*self.mp.tExp*self.mp.sampleRateOut), 10)
		
		# for Triggering mode: External Exposure
		#samplesTrig = N.round(self.mp.tExp*self.mp.sampleRateOut)
		
		tDataTrig = self.camFluo.settings.triggerVoltage*N.ones((int(samplesTrig),), dtype='uint64')
		tDataWait = N.zeros((int(self.mp.sampleNumberTotal-samplesTrig),), dtype='uint64')
		
		tData = N.concatenate((tDataTrig,tDataWait))
		
		#send anaOut data 	
		self.mp.anaOutData = N.array([gData,tData]).astype(float)
#		self.mp.anaOut.setData(self.mp.anaOutData,autostart=False)				
		
				
		
					
	def calcAnaOutDataScan(self):
		"""
		calculate data array for the analog out task in case of scanned light sheet
		acquisition
		"""
		
		#prepare mirror data
		self.mp.timeScan = self.mp.tExp
		self.mp.timeTot = self.mp.timeWaitStart+self.mp.timeScan+ \
			self.mp.timeWaitMed+self.mp.timeMoveBack
		
		samplesWaitStart = N.round(self.mp.timeWaitStart*self.mp.sampleRateOut)
		samplesScan = N.round(self.mp.timeScan*self.mp.sampleRateOut)
		samplesWaitMed = N.round(self.mp.timeWaitMed*self.mp.sampleRateOut)
		samplesMoveBack = N.round(self.mp.timeMoveBack*self.mp.sampleRateOut)
		samplesTot = samplesWaitStart+samplesScan+samplesWaitMed+samplesMoveBack
		
		#compute mirror voltages
		gAmpStart = self.mp.galvoStart[0]*N.asarray(self.galvoPos.coordinateToChannelMapping)[0][0]
		gAmpStop = self.mp.galvoStop[0]*N.asarray(self.galvoPos.coordinateToChannelMapping)[0][0]
		
		gDataWaitStart = gAmpStart*N.ones(samplesWaitStart)
		gDataScan = (gAmpStop-gAmpStart)/samplesScan*N.arange(samplesScan)+gAmpStart
		gDataWaitMed = gAmpStop*N.ones(samplesWaitMed)
		gDataMoveBack = (gAmpStart-gAmpStop)/samplesMoveBack*N.arange(samplesMoveBack)+gAmpStop
		
		gData = N.concatenate((gDataWaitStart,gDataScan,gDataWaitMed,gDataMoveBack))
		
		#build camera trigger data
		samplesTrig = max( N.round(0.5*self.mp.tExp*self.mp.sampleRateOut), 10)
		
		# for Triggering mode: External Exposure
		#samplesTrig = N.round(self.mp.tExp*self.mp.sampleRateOut)
		
		tDataTrig = self.camFluo.settings.triggerVoltage*N.ones(samplesTrig)
		tDataWait = N.zeros(samplesTot-samplesTrig)
		
		tData = N.concatenate((tDataTrig,tDataWait))
		
		#send anaOut data 	
		self.mp.anaOutData = N.array([gData,tData])
		self.mp.anaOut.setData(self.mp.anaOutData,autostart=False)
		
		
	def calcAnaOutDataConf(self):
		"""
		calculate data array for the analog out task in case of line confocal light sheet
		acquisition
		"""
				
		#prepare mirror data
		self.mp.timeScan = self.mp.tExp
		self.mp.timeBeamStat = self.mp.tExp/self.mp.galvoBPI
		
		self.mp.timeTot = self.mp.timeWaitStart+self.mp.timeScan+self.mp.timeWaitMed
		
		samplesWaitStart = N.round(self.mp.timeWaitStart*self.mp.sampleRateOut)
		samplesScan = N.round(self.mp.timeScan*self.mp.sampleRateOut)
		samplesBeamStat = N.floor(self.mp.timeBeamStat*self.mp.sampleRateOut)
		samplesWaitMed = N.round(self.mp.timeWaitMed*self.mp.sampleRateOut)
		samplesTot = samplesWaitStart+samplesScan+samplesWaitMed
		
		#compute mirror voltages
		gAmpStart = self.mp.galvoStart[0]*N.asarray(self.galvoPos.coordinateToChannelMapping)[0][0]
		gAmpDeltaBeams = self.mp.galvoDeltaBeams[0]*N.asarray(self.galvoPos.coordinateToChannelMapping)[0][0]
		gAmpDeltaSteps = self.mp.galvoDeltaSteps[0]*N.asarray(self.galvoPos.coordinateToChannelMapping)[0][0]
		
		
		gDataWaitStart = gAmpStart*N.ones(samplesWaitStart)
		gDataDeltaBeams = N.array([])
		for it in range(self.mp.galvoBPI):
			gDataBeam = gAmpStart + it * gAmpDeltaBeams * N.ones(samplesBeamStat)
			gDataDeltaBeams = N.concatenate((gDataDeltaBeams,gDataBeam))
		
		if len(gDataDeltaBeams) != samplesScan:
			gDataDeltaBeams = N.concatenate((gDataDeltaBeams, \
								(self.mp.galvoBPI-1)*gAmpDeltaBeams*N.ones(samplesScan-len(gDataDeltaBeams))  ))
										
		gDataWaitMed = gDataDeltaBeams[-1]*N.ones(samplesWaitMed)
		
		gDataWaitMed[-1] = gAmpStart+gAmpDeltaSteps
		
		gData = N.concatenate((gDataWaitStart,gDataDeltaBeams,gDataWaitMed))
		
		#build camera trigger data
		samplesTrig = max( N.round(0.5*self.mp.tExp*self.mp.sampleRateOut), 10)
		
		# for Triggering mode: External Exposure
		#samplesTrig = N.round(self.mp.tExp*self.mp.sampleRateOut)
		
		tDataTrig = self.camFluo.settings.triggerVoltage*N.ones(samplesTrig)
		tDataWait = N.zeros(samplesTot-samplesTrig)
		
		tData = N.concatenate((tDataTrig,tDataWait))
		
		#send anaOut data 	
		self.mp.anaOutData = N.array([gData,tData])
		self.mp.anaOut.setData(self.mp.anaOutData,autostart=False)
			
	
	def hideAndDisableCamMgrs(self):
		""" Stops all open cameraManagers and hides the cameraWindows
		"""
			
		# problem: what if the cameraManagers are stuck somewhere?
#		if self.cmScat is not None:
#			self.cmScat.setState('off', waitForStateReached=False)
#			self.cmScat.controlWindow.Hide()
#			self.cmScat.cameraWindow.Hide()

		if self.cmFluo is not None:
			self.cmFluo.setState('off', waitForStateReached=True)
			self.cmFluo.controlWindow.Hide()
			self.cmFluo.cameraWindow.Hide()		

#		if self.cmFlir is not None:
#			self.cmFlir.setState('off', waitForStateReached=True)
#			self.cmFlir.controlWindow.Hide()
#			self.cmFlir.cameraWindow.Hide()		

	def showAndEnableCamMgrs(self):
		""" Restarts all open cameraManagers and enables them, 
		"""
		
#		if self.cmScat is not None:
#			self.cmScat.cameraWindow.Show()
#			self.cmScat.controlWindow.Show()
#			self.cmScat.setState('on')
#			if hasattr(self.cmScat.cameraWindow, 'update'):
#				self.cmScat.cameraWindow.update()
			
		if self.cmFluo is not None:
			self.cmFluo.cameraWindow.Show()
			self.cmFluo.controlWindow.Show()
			self.cmFluo.setState('on')
			if hasattr(self.cmFluo.cameraWindow, 'update'):
				self.cmFluo.cameraWindow.update()

#		if self.cmFlir is not None:
#			self.cmFlir.cameraWindow.Show()
#			self.cmFlir.controlWindow.Show()
#			self.cmFlir.setState('on')
#			if hasattr(self.cmFlir.cameraWindow, 'update'):
#				self.cmFlir.cameraWindow.update()		

	#----------------- Control Window -----------------#
	def updateControlWindow(self, *args):
		"""Calls the update function of its GUI-controlWindow.
		
		@param *args: optional; specifies which part of the GUI to update
		@type *args: string -> list of strings"""
		if self.controlWindow and self.updateGUI and \
		  hasattr(self.controlWindow, 'update'):
			self.controlWindow.update(*args)
		
		
		
	#----------------- Live view line confocal for camera manager -----------------#	
	def startLineConfocalLiveView(self):
		'''
		This method instantiates an object of type LineConfocalLiveView which allows to switch the Orca camera manager into light sheet mode.
		The settings for slitWidth and exposure time will be taken from the STED-Miserb contoll window
		'''
		
		self.lclv = self.LineConfocalLiveView(self)
		
		# run the start method on the LineConfocalLiveView object
		# to prepare camera and NIDAQ output for the camara manager task
		self.lclv.start()
		
		
	def stopLineConfocalLiveView(self):
		'''
		This method stops the LineConfocalLiveView.
		'''
		self.lclv.stop()
		


	class LineConfocalLiveView(Microscope):
		"""
		Subclass for a single scan in light sheet mode,
		which can be repeadedly exexuted by the camera manager
		"""

		def __init__(self, sm):
			
			# copy and rename data from microscope
			self.sm = sm 				# sted miserb microscope
			self.camFluo = sm.camFluo	# Orca is renamed
			self.cmFluo = sm.cmFluo		# camera manager is renamed
			self.mp = sm.mp				# measurement parameters are copied form microscope
			
			# fill itemList of cameraManager
			self.sm.hideAndDisableCamMgrs()
			if not self.cmFluo.todoItems.has_key('startScanPlane'):
				self.cmFluo.insertTodoItem('startScanPlane', 0 ,self.takeImage)	
			self.sm.showAndEnableCamMgrs()
		
		
		def _prepareLiveViewLightSheet(self):
			"""	
			function executing all tasks needed to prepare the live view in lightsheet mode.
			"""
			
			# Put FluoCam into External Trigger Mode 
			if self.camFluo.acqStarted:
				self.camFluo.abortCurrentAcquisition()		
				
			#turn water cooler on
			self.camFluo.turnSensorCoolerOn()
			#set exposure time
			self.sm.setTExp(self.mp.tExp) # takes tExp and checks slitwith & exp. time are a valid combination
			self.camFluo.setExposureTime(self.mp.tExp)	# set exposure time in camera 
			
			#set camera to light-sheet mode
			self.camFluo.setTrigger('EXTERNAL')
			self.mp.slitSpeed = self.mp.slitWidth * self.camFluo.magnification[0] / self.camFluo.getExposureTime()
			self.camFluo.setSensorMode('PROGRESSIVE')
			self.camFluo.setLightsheetSpeed(self.mp.slitSpeed * self.camFluo.pixelSize / N.abs(self.camFluo.magnification[0]))
			self.camFluo.getLightsheetSpeed()
			self.camFluo.setReadoutDirection('FORWARD')
			self.mp.slitSpeedActual = self.camFluo.lightsheetSpeed * N.abs(self.camFluo.magnification[0]) / self.camFluo.pixelSize
			self.mp.tExp = self.camFluo.getExposureTime() # write exact exposure time into measurement parameter set
			
			#check if desired exposure time can be kept
			oldExp = self.camFluo.expTime
			if oldExp != self.camFluo.getExposureTime():
				M.getApp().warning("!! Orca Flash WARNING: Could not keep exposure time during measurement! \n" + \
						"				Exposure time set to: %0.2f ms !!" %(self.camFluo.expTime*1E3))
				self.sm.setMeasPar('tExp', self.camFluo.expTime)
				return False	
			
			#store initial position of galvo
			self.mp.galvoInitPos = self.sm.galvoPos.position
			
			#set galvo offset variable according to XZ-alignment
			self.sm.setGalvoOffsetExc()
			
			#prepare NIDAQ Tasks
			self.sm.prepareNIDAQTasksLightSheetMode()
			return True
		
		
		def _prepareLiveViewAreaMode(self):
			"""	
			function executing all tasks needed to prepare the live view in area mode, 
			i.e. changing back the settings before todoitem 'startAcquisition'.
			"""
			
			if self.camFluo.acqStarted:
				self.camFluo.abortCurrentAcquisition()
			
			# stop NIDAQ tasks
			self.sm.killNIDAQTasks()
			
			# set cam to software trigger mode and the sensor mode
			self.camFluo.setTrigger(self.camFluo.settings.defaultTrigger)
			self.camFluo.setSensorMode('AREA')	
			self.camFluo.setOutputTrigger('READOUTEND', kind='LOW', portNum=1) # set output trigger port 1 (ARM) to constant low
			self.camFluo.setOutputTrigger('READOUTEND', kind='LOW', portNum=2) # set output trigger port 2 (FIRE)to constant low
			
			# start camera in Area mode
			self.camFluo.startAcquisition()
			
			# move galvo back to initial position
			if self.mp.galvoInitPos > -150*1E-6 and self.mp.galvoInitPos < 150*1E6:
				self.sm.galvoPos.moveAbs(self.mp.galvoInitPos)
			else:
				M.getApp().info('Live View not finalized: Galvo position not reasonable')
		
		
		def start(self):
			'''
			Starts the line confocal live view, i.e. sets camera in light sheet mode 
			and activates todoitem in camaera manager.
			'''
			
			if self.mp.measurementRunning:
				M.application.warning('Microscope: Not able to start! Microscope in use!')
			elif self.mp.liveViewRunning:
				M.application.warning('Microscope: Not able to start! Live View already running!')
			else:
				M.application.info('Microscope: Plane imaging started!')
				self.mp.liveViewRunning = True
				
				self.sm.hideAndDisableCamMgrs()
				if not self._prepareLiveViewLightSheet(): # Prepares NIDAQ and galvo for light sheet mode
						M.getApp().warning('Measurement WARNING: Preparation for live view went wrong. Abort!')
						self.stop()
						return
				
				# calculate data array for the analog out task in case of Orca light sheet acquisition
				self.sm.calcAnaOutDataLightSheet()
				
				# activate todoitem in camera manager
				self.cmFluo.switchOnTodoItems(['startScanPlane'],True)
				self.cmFluo.switchOnTodoItems(['startAcquisition'],False)
				
				# restart the camera managers
				self.sm.showAndEnableCamMgrs()
				
				
		def stop(self):
			'''
			Stops the line confocal live view and sets the recording mode back to the software triggerd Area mode.
			'''
			
			if self.mp.measurementRunning:
				M.application.warning('Microscope: Not able to start! Microscope in use!')
			elif not self.mp.liveViewRunning:
				M.application.warning('Microscope: Not able to stop! Live View is not running!')
			else:
				M.application.info('Microscope: Plane imaging stopped!')
				self.mp.liveViewRunning = False
				
				self.sm.hideAndDisableCamMgrs()
				
				# reset camera into Area mode
				self._prepareLiveViewAreaMode()
				
				# switch back the todoitem to area mode in the camera manager
				self.cmFluo.switchOnTodoItems(['startScanPlane'],False)
				self.cmFluo.switchOnTodoItems(['startAcquisition'],True)
				
				self.sm.showAndEnableCamMgrs()
				
				
		def takeImage(self):
			'''
			The todoItem in the camara manager ponits to this function. All outputs are stopped and than activated again. 
			Hence the camara trigger plus the galvo signal are triggerd at the same instance and one more image is aquired each time.'
			'''
			
			self.mp.anaOut.start()
			self.mp.anaOut.waitTaskDone()
			self.mp.anaOut.stop()

class STED_MISERB_SLM_D2D:
	"""
	Class combining the SLM window and 2 holograms for simultaneous creation of 
	Exc. beam and STED beam one next to the other on the SLM
		
	SLM Windows are Direct2D Windows as the python packages 'pyglet' needed by
	the preferred WxGlFrames does not support Windows 7 64bit so far.
	'pyglet' version 1.2 will support 64bit systems, it however it exists only as
	alpha version so far (31.01.13)
	"""
	def __init__(self, settings):
		
		self.settings = settings
		self.holoSize = self.settings.dimensions
		
		#SLM window
		self.slmWindow = Direct2dWindow.Direct2dWindow('slmScreenHamamatsu', \
								settings.position, settings.screenSize)
	
		#Check Window
		
		self.checkWindow = Direct2dWindow.Direct2dWindow('SLM Hamamatsu Check Screen', \
									(1295,0), settings.screenSize) 
		""" was 3032"""
		"""
		self.checkWindow = Direct2dWindow.Direct2dWindow('SLM Check Screen', \
									(100,0), settings.screenSize)
		"""
		#initialize dataArray
		self.dataArray = N.uint8(N.ones(self.holoSize))
		
		#mask Computing Object
		self.maskObj491 = Holograms.Mask(self.holoSize, self.settings.angleToNormal, \
								self.settings.center491nm)
		#actual mask determining the region of the 491nm beam on the SLM
		self.mask491 = self.maskObj491.rect(self.settings.regionSize491nm[0], \
								self.settings.regionSize491nm[1])
		
		
		#create the two hologram objects, one for each beam, and initialize
		self.H491 = Holograms.MiserbHologram(self.holoSize, self.settings.center491nm, \
						self.settings.angleToNormal, self.settings.maxPhase491nm)
						#self.settings.angleToNormal, self.settings.maxPhase491nm+1)
						
		self.H560 = Holograms.MiserbHologram(self.holoSize, self.settings.center560nm, \
						self.settings.angleToNormal, self.settings.maxPhase560nm)
						#self.settings.angleToNormal, self.settings.maxPhase560nm+1)
		
		self.H491.setZero()
		self.H560.setZero()
		
		#create Correction Hologram for 491nm
		corr491 = Utilities.load(self.settings.correctionHologramPath + \
								self.settings.correction491nm, format = 'TIFF8bit')
		
		self.H491corr = self.H491.copy()
		self.H491corr.setDataFlex(N.uint8(corr491/255.0*self.H491.maxLUT), \
								center=(self.holoSize[0]/2, self.holoSize[1]/2))
		
		#create Correction Hologram for 560nm
		""" OLD- loading wrong correction hologram
		corr560 = Utilities.load(self.settings.correctionHologramPath + \
								self.settings.correction491nm, format = 'TIFF8bit')
		"""
		corr560 = Utilities.load(self.settings.correctionHologramPath + \
								self.settings.correction560nm, format = 'TIFF8bit')
		
		
		self.H560corr = self.H560.copy()
		self.H560corr.setDataFlex(N.uint8(corr560/255.0*self.H560.maxLUT), \
								center=(self.holoSize[0]/2, self.holoSize[1]/2))		

		
	
	def resetHolograms(self):
		"""
		reset both holograms
		"""
		self.H491.setZero()
		self.H560.setZero()
	
	
	def updateDataArray(self, applyCorr = True):
		"""
		Extracts the dataArrays from the 2 holograms, applies the appropriate correction
		hologram to them, clips them with self.mask491 and saves the result to self.dataArray 
		
		@param applyCorr: Flag stating whether to apply the correction hologram
						  prior to updating or not
		@type applyCorr: Bool
		"""
		
		H491show = self.H491.copy() # 6-10ms
		H560show = self.H560.copy() # 6-10ms
		
		if applyCorr:
			H491show.add(self.H491corr) # 20ms
			H560show.add(self.H560corr) # 20ms
			
		H491show.convertToGreyValues()	#takes about 50ms if in radians
		H560show.convertToGreyValues()	#takes about 50ms if in radians
		
		self.dataArray = N.uint8( H491show.dataArray*self.mask491 + \
							H560show.dataArray*(1-self.mask491) )	#15ms
		
	
	def updateSLM(self, applyCorr = True):
		"""
		Shows the current dataArray on the SLM and on the checkWindow if this is
		not	hidden
		
		@param applyCorr: Flag stating whether to apply the correction hologram
						  prior to updating or not
		@type applyCorr: Bool
		"""
		
		self.updateDataArray(applyCorr)
		self.slmWindow.displayArray(self.dataArray)
		if self.checkWindow.Shown:
			self.checkWindow.displayArray(self.dataArray)
		
	def updateCheckWindow(self, applyCorr = True):
		"""
		Updates the CheckWindow Only
		
		@param applyCorr: Flag stating whether to apply the correction hologram
						  prior to updating or not
		@type applyCorr: Bool
		"""
		if self.checkWindow.Shown:
			self.updateDataArray(applyCorr)
			self.checkWindow.displayArray(self.dataArray)
	
	
	def showCheckWindow(self):
		"""
		Shows the slm checkWindow, only if checkWindow is shown its content will
		be updated
		"""
		self.checkWindow.Show()
		
	def hideCheckWindow(self):
		"""
		Hides the slm checkWindow, only if checkWindow is shown its content will
		be updated
		"""
		self.checkWindow.Hide()


	def getCheckWindowShown(self):
		""" Return if CheckWindow is Shown (True) or not (False) """
		return self.checkWindow.Shown
	
	
	def setMaskSmoothTransition(self, rLP):
		"""
		Smoothen the transition between the 560nm hologram and the 491nm hologram
		by low pass filtering and random mask encoding the regular rectangular
		mask used for separating the two holograms
		
		@param rLP: radius of the guassian low pass filter to be applied to the
					mask in pixel
		@type rLP:  int
		"""
		
		self.maskObj491.lowPass(self.maskObj491.maskRectArray, rLP)
		self.maskObj491.random(self.maskObj491.maskLowPassArray)
		
		self.mask491 = self.maskObj491.maskRandomArray
		self.mask491[:,0:self.settings.regionSize491nm[1]-rLP] = 0
		self.mask491[:,self.settings.regionSize491nm[1]+rLP:800] = 1
		
	def setMaskHarshTransition(self):
		"""
		Restore the harsh transition between the two holograms
		"""
		self.mask491 = self.maskObj491.maskRectArray
		
		
	def getHologramObject(self, applyCorr = True):
		"""
		Return a hologram object with the current dataArray
		
		@param applyCorr: Flag stating whether to apply the correction hologram
						  prior to updating or not
		@type applyCorr: Bool
		"""
		self.updateDataArray(applyCorr)
		holo = Holograms.MiserbHologram(tuple(self.holoSize), N.asarray(self.holoSize)/2, \
						self.settings.angleToNormal, 255)
		info('hologram object address:'+str(id(holo)))
		holo.setData(self.dataArray)
		return holo
	

class STED_MISERB_SLM_WxGl:
	"""
	Class combining the SLM window and 2 holograms for simultaneous creation of 
	Exc. beam and STED beam one next to the other on the SLM
	
	Development with WxGlFrames stopped due to missing 64bit support of 'pyglet'
	(see above)
	
	
	SLM Windows are Direct2D Windows as the python packages 'pyglet' needed by
	the preferred WxGlFrames does not support Windows 7 64bit so far.
	'pyglet' version 1.2 will support 64bit systems, it however it exists only as
	alpha version so far (31.01.13)
	"""
	def __init__(self, settings):
		
		from MicroscopyPython.Displays.WxGlFrame import SimpleWxGlFrame, \
			MinimalWxGlFrame
		import wx
		
		self.settings = settings
		self.holoSize = self.settings.dimensions
		
		#SLM window
		self.slmWindow = MinimalWxGlFrame(M.getShell(), frameSize=self.holoSize, \
						pos=settings.position, title='SLM Window', \
						style=wx.BORDER_DOUBLE|wx.STAY_ON_TOP)
		
		a = self.holoSize[0] + self.settings.ClientSizeOffset[0]
		b = self.holoSize[1] + self.settings.ClientSizeOffset[1]
		self.slmWindow.SetClientSize((b,a))
		
		#Check Window
		self.checkWindow = SimpleWxGlFrame(M.getShell(), \
								self.holoSize, title = 'Actual Hologram')
		
		self.checkWindow.SetPosition((1920,0))	
		self.checkWindow.SetClientSize((b, a)) 
		
		#initialize dataArray
		self.dataArray = N.uint8(N.ones(self.holoSize))
		
		#mask Computing Object
		self.maskObj491 = Holograms.Mask(self.holoSize, self.settings.angleToNormal, \
								self.settings.center491nm)
		#actual mask determining the region of the 491nm beam on the SLM
		self.mask491 = self.maskObj491.rect(self.holoSize[0], self.holoSize[1]) 
		
		
		#create the two hologram objects, one for each beam
		self.H491 = Holograms.Hologram(self.holoSize, self.settings.center491nm, \
						self.settings.angleToNormal, self.settings.maxPhase491nm+1)
		
		self.H560 = Holograms.Hologram(self.holoSize, self.settings.center560nm, \
						self.settings.angleToNormal, self.settings.maxPhase560nm+1)
		
		
		#load the 2 correction holograms for each wavelength
		#TODO: only 600x792px, values from 0..255 -> rescaling neccessary!!
		self.corr491 = Utilities.load(self.settings.correctionHologramPath + \
								self.settings.correction491nm, format = 'TIFF8bit')
		self.corr560 = Utilities.load(self.settings.correctionHologramPath + \
								self.settings.correction560nm, format = 'TIFF8bit')
		
		
	def updateDataArray(self):
		"""
		Extracts the dataArrays from the 2 holograms, applies the appropriate correction
		hologram to them, clips them with self.mask491 and saves the result to self.dataArray 
		
		TODO:
		"""
		pass
	
	
	def updateSLM(self):
		"""
		Shows the current dataArray in the SLM
		"""
		self.updateDataArray()
		if self.checkWindow.Shown:
			self.slmWindow.postDisplayEvent(self.dataArray, redirect=[self.checkWindow])
		else:
			self.slmWindow.postDisplayEvent(self.dataArray)
			
		pass
		
		
	def updateCheckWindow(self):
		"""
		Updates the CheckWindow Only
		"""
		if self.checkWindow.Shown:
			self.updateDataArray()
			self.checkWindow.postDisplayEvent(self.dataArray)
	
	
	def showCheckWindow(self):
		"""
		Shows the slm checkWindow, only if checkWindow is shown its content will be updated
		"""
		self.checkWindow.Show()
		
	def hideCheckWindow(self):
		"""
		Hides the slm checkWindow, only if checkWindow is shown its content will be updated
		"""
		self.checkWindow.Hide()



class STED_MISERB_SLM_2P:
	"""
	Class combining the SLM window and hologram for the creation of the
	2P exc. beam on the SLM
		
	SLM Windows are Direct2D Windows as the python packages 'pyglet' needed by
	the preferred WxGlFrames does not support Windows 7 64bit so far.
	'pyglet' version 1.2 will support 64bit systems, however it exists only as
	alpha version so far (31.01.13).
	"""
	def __init__(self, settings):
		
		self.settings = settings
		self.holoSize = self.settings.dimensions
		
		#SLM window
		self.slmWindow = Direct2dWindow.Direct2dWindow('slmScreenHoloeye', \
								settings.position, settings.screenSize)
	
		#Check Window
		#self.checkWindow = Direct2dWindow.Direct2dWindow('SLM Holoeye Check Screen', \
		#							(3032-1920/2,0), settings.checkWindowSize)
		
		self.checkWindow = Direct2dWindow.Direct2dWindow('SLM Holoeye Check Screen', \
									(800,800), settings.checkWindowSize)
		#initialize dataArray
		self.dataArray = N.uint8(N.ones(self.holoSize))
		
		#mask Computing Object
		self.maskObj491 = Holograms.Mask(self.holoSize, self.settings.angleToNormal, \
								self.settings.center491nm)
		#actual mask determining the region of the 491nm beam on the SLM
		self.mask491 = self.maskObj491.rect(self.settings.regionSize491nm[0], \
								self.settings.regionSize491nm[1])
		
		
		#create and initialize the hologram object
		self.H491 = Holograms.MiserbHologram(self.holoSize, self.settings.center491nm, \
						self.settings.angleToNormal, self.settings.maxPhase491nm)
		
		
		self.H491.setZero()
		
		
		#create correction hologram
		corr491 = Utilities.load(self.settings.correctionHologramPath + \
								self.settings.correction491nm, format = 'TIFF8bit')
		
		self.H491corr = self.H491.copy()
		
		self.H491corr.setDataFlex(N.uint8(corr491/255.0*self.H491.maxLUT))
		
		
	
	def resetHolograms(self):
		"""
		reset hologram
		"""
		self.H491.setZero()
	
	
	def updateDataArray(self, applyCorr = True):
		"""
		Extracts the dataArrays from the 2 holograms, applies the appropriate correction
		hologram to them, clips them with self.mask491 and saves the result to self.dataArray 
		
		@param applyCorr: Flag stating whether to apply the correction hologram
						  prior to updating or not
		@type applyCorr: Bool
		"""
		
		H491show = self.H491.copy() # 6-10ms
		
		if applyCorr:
			H491show.add(self.H491corr) # 20ms
		
		H491show.convertToGreyValues()	#takes about 50ms if in radians
		
		self.dataArray = N.uint8(H491show.dataArray*self.mask491)	#15ms
		
	
	def updateSLM(self, applyCorr = True):
		"""
		Shows the current dataArray on the SLM and on the checkWindow if this is
		not	hidden
		
		@param applyCorr: Flag stating whether to apply the correction hologram
						  prior to updating or not
		@type applyCorr: Bool
		"""
		
		self.updateDataArray(applyCorr)
		self.slmWindow.displayArray(self.dataArray)
		if self.checkWindow.Shown:
			checkScreenSize = [self.settings.checkWindowSize[1] - self.settings.frameMarginHight, self.settings.checkWindowSize[0] - self.settings.frameMarginWidth]
		#	rotatedDataArray = misc.imrotate(self.dataArray, 90.0, 'bicubic') # rotates the hologram to fit the checkWindow orientation
			resizedRotatedDataArray = misc.imresize(self.dataArray, tuple(checkScreenSize), 'bicubic') # resize dataArray to checkWindowSize
			self.checkWindow.displayArray(resizedRotatedDataArray)
		
	def updateCheckWindow(self, applyCorr = True):
		"""
		Updates the CheckWindow Only
		
		@param applyCorr: Flag stating whether to apply the correction hologram
						  prior to updating or not
		@type applyCorr: Bool
		"""
		if self.checkWindow.Shown:
			self.updateDataArray(applyCorr)
			checkScreenSize = [self.settings.checkWindowSize[1] - self.settings.frameMarginHight, self.settings.checkWindowSize[0] - self.settings.frameMarginWidth]
		#	rotatedDataArray = misc.imrotate(self.dataArray, 90.0, 'bicubic') # rotates the hologram to fit the checkWindow orientation
			resizedRotatedDataArray = misc.imresize(self.dataArray, tuple(checkScreenSize), 'bicubic') # resize dataArray to checkWindowSize
			self.checkWindow.displayArray(resizedRotatedDataArray)
		
		
	def showCheckWindow(self):
		"""
		Shows the slm checkWindow, only if checkWindow is shown its content will
		be updated
		"""
		self.checkWindow.Show()
		
	def hideCheckWindow(self):
		"""
		Hides the slm checkWindow, only if checkWindow is shown its content will
		be updated
		"""
		self.checkWindow.Hide()


	def getCheckWindowShown(self):
		""" Return if CheckWindow is Shown (True) or not (False) """
		return self.checkWindow.Shown
	
	
	def setMaskSmoothTransition(self, rLP):
		"""
		Smoothen the transition between the 560nm hologram and the 491nm hologram
		by low pass filtering and random mask encoding the regular rectangular
		mask used for separating the two holograms
		
		@param rLP: radius of the guassian low pass filter to be applied to the
					mask in pixel
		@type rLP:  int
		"""
		
		self.maskObj491.lowPass(self.maskObj491.maskRectArray, rLP)
		self.maskObj491.random(self.maskObj491.maskLowPassArray)
		
		self.mask491 = self.maskObj491.maskRandomArray
		self.mask491[:,0:self.settings.regionSize491nm[1]-rLP] = 0
		self.mask491[:,self.settings.regionSize491nm[1]+rLP:800] = 1
		
	def setMaskHarshTransition(self):
		"""
		Restore the harsh transition between the two holograms
		"""
		self.mask491 = self.maskObj491.maskRectArray
		
		
	def getHologramObject(self, applyCorr = True):
		"""
		Return a hologram object with the current dataArray
		
		@param applyCorr: Flag stating whether to apply the correction hologram
						  prior to updating or not
		@type applyCorr: Bool
		"""
		self.updateDataArray(applyCorr)
		holo = Holograms.MiserbHologram(tuple(self.holoSize), N.asarray(self.holoSize)/2, \
						self.settings.angleToNormal, 255)
		holo.setData(self.dataArray)
		return holo