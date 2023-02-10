#***** Microscopes.py *****
#
"""
The TIRFSIMmicroscopeSM module is the main module of the TIRF SIM microscope set
up that substitutes the previous SLM by a piezoscanner and a  piezo phase shift
mirror.

It comprises different measurement procedures (TIRF, DF, TIRF SIM) and
coordinates the hardware components as Scan Mirror (SM), Phase
Shifter (PS), Hammamatsu Camera (HCam), MIPOS objective piezo (MIPOS).

to Do:
- generateIllPositions -> param: nrDirections and nrPhases always set to 3
- polRotator is addressed but not physically used
"""

from MicroscopyPython.Core import info
from time import sleep, ctime, clock
from MicroscopyPython.NIDAQmx import NIDAQmxDigitalInputTask, \
	NIDAQmxDigitalOutputTask
from MicroscopyPython.Microscopes.Microscope import Microscope
from MicroscopyPython import Settings, Utilities, ImageProcessing
from MicroscopyPython.DataStructures import Wave, HDF5ImageStack
import MicroscopyPython as M
import numpy as N
from math import *
import os
import tables
import copy
import threading
import wx
from scipy import ndimage
from Theory.Physics import generateEllipse

settings = Settings.Microscopes.TIRFSIMmicroscopeSM
focusSettings = Settings.Microscopes.TIRFSIMmicroscopeSM.focusParams

class TIRFSIMmicroscopeSM(Microscope):
	"""Class to control the TIRFSIM-MicroscopeSM set-up
	
	 A STIRFMicroscope has the following devices (so far): 
	 - a camera that is controlled by a cameraManager
	 - a hologramController with a SLM-window
	 - a AOTF that basically is a MicPy Laser object
	 - positioner: MIPOS 100 z-piezo for objective
	 - polRotator: polarization rotator that is actually a rotational
	 		stepping motor that turns a half-wave plate. The motor is 
	 		controlled by a SMCI33Controller. This is a subclass of 
	 		Positioner.
	 
	 This class sets up these objects. As they must all be 
	 synchronized with the image acquisition, the ToDo-list of the 
	 cameraManager is modified, respectively. (so far only AOTF, 
	 updateHologram + sumOfPixelValues is inserted in the 
	 hologramController)"""

	def __init__(self, cameraManager, positioner, scanMirror, phaseShifter, \
# 				polRotator, 
				laser, psfName = None):
		"""Constructor
		
		@param cameraManager: The CameraManager to be used by this
			STIRFMicroscope object.
		@type cameraManager: L{FlowControl.CameraManager}
		
		@param positioner: Mipos objective piezo
		@type positioner:
		
		@param polRotator: polarisation rotator. It's a positioner, 
			that is rotating stepping motor
		@type polRotator: L{Positioners.SMCI33Controller}
		
		@param scanMirror: piezo scan mirror, analog positioner object
		@type scanMirror: L{Positioners.AnalogPositioner}
		
		@param phaseShifter: piezo scan mirror, analog positioner object
		@type phaseShifter: L{Positioners.AnalogPositioner}
		
		@param laser: The laser to be used by this STIRFMicroscope
		@type laser: L{Devices.Laser}
		
		@param psfName:
		@type psfName"""
#=======================================================================
# Microscope init, use MIPOS as 'positioner' in this predefined class
#=======================================================================
		Microscope.__init__(self, cameraManager, positioner)
	
		self.scanMirror = scanMirror
		self.phaseShifter = phaseShifter
# 		self.polRotator = polRotator
		self.laser = laser
		self.psf = None
		
		self.loadSettings(settings, psfName)
		
#=======================================================================
# create wx.Timer()objects and bind event to event handler
# event is wx.EVT_Timer, handler is _triggeredImageAcquisition,
#=======================================================================
		self.timer = wx.Timer()
		self.timer.Bind(wx.EVT_TIMER, self._triggeredImageAcquisition, \
						id = self.timer.GetId())
		self.timerOneShot = wx.Timer()
		self.timerOneShot.Bind(wx.EVT_TIMER, self._triggeredImageAcquisition, \
							   id = self.timerOneShot.GetId())
#=======================================================================
# creates threading.Event() objects
# an event object manages an internal flag (set(), clear(), wait(),...)
# docs.python.org --> threading objects
#=======================================================================
		self.synchEvents = {
		'measuring' : threading.Event(),
#  		'polarisationTurned' : threading.Event(),
		'mirrorsMoved' : threading.Event(),
		'firetriggered' : threading.Event()
		}
		
		# miscellaneous for measurement
		self.imagingSetup = {
			'windowPosition': (400,0)}
		self.imMode = None
		self.nextIllPosition = None
		
		# for refocus system
		self.autofocussing = False
		self.refocussing = False
		self.focusParams = {
			'autofocusZstep' : focusSettings.autofocusZstep,
			'autofocusZrange' : focusSettings.autofocusZrange,
			'autofocusLaserPower' : focusSettings.autofocusLaserPower,
			'autofocusExpTime' : focusSettings.autofocusExpTime,
			'autofocusOffset' : focusSettings.autofocusOffset,
			'_calibWave' : None,
			'feedbackFunction' : self.focusFeedbackFunction,
			'_focusReferenceValue' : None,
			'illPosition' : focusSettings.illPosition,
			'_proportionalFeedbackTerm' : None,
			'positionRange' : focusSettings.positionRange,
			'refocusLaserPower' : focusSettings.refocusLaserPower, 
			'refocusExpTime' : focusSettings.refocusExpTime,
			'threshold' : focusSettings.threshold
			}
		
		self.logging = False
		self.controlWindow = None
		self.updateGUI = False
		self.focusParamsControlWindow = None
		
	
#===============================================================================
# specific imaging sequences TSimaging, TIRDF imaging, TIRF imaging,
# TIRsectioning imaging.
# All imaging methods call _imaging since several steps are equal.
#===============================================================================
	def TSimaging(self, regionName = 'measurement region 1', \
		 TIRFangle = 68, repetitions = 1, repBreakTime = 0., rotPol = 'S',\
		 nrOfBackgroundImages = 10, laserPower = 5.3e-3, expTime = 8.5, \
		 autofocus = False, refocus = False, comment = 'None', \
		 zStackStart = 0., zStackPlanes = 0, zStackStep = 500., display = True):
		"""Acquiring TIRF SIM images; post image procession of TIFF images is done
		by algorithm taken from Heintzmann research group.
		
		@param regionName: name of the region that should be used for imaging
		@type regionName: string
		
		@param TIRFangle: TIRF angle (theoretically 61-74 degrees)
		@type TIRFangle: integer
		
		@param repetitions: number of repetitions
		@type repetitions: integer
		
		@param repBreakTime: break time between repetitions in s
		@type repBreakTime: float
		
		@param rotPol: whether and how the polarization should be adjusted. 
					   'None', 'S' or 'P'
		@type rotPol: string
		
		@param nrOfBackgroundImages: number of background images to be acquired
						at the end of the imaging process
		@type nrOfBackgroundImages: integer
		
		@param laserPower: laser power(s) in Watt to be used. If a list of laser 
						   powers is given its length must equal the number of 
						   repetitions.
		@type laserPower: float or list of float
		
		@param expTime: exposure time to be used in ms
		@type expTime: float
		
		@param autofocus: whether to autofocus before image acquisition starts 
						  (see L{autofocus})
		@type autofocus: bool
		
		@param refocus: whether to refocus between repetitions
		@tpye refocus: bool
		
		@param comment: comment to this measurement. Will be saved in the log
						file
		@type comment: string
		
		@param zStackStart: axial start position for z-stack relative to current
							focal plane in nm
		@type zStackStart: float
		
		@param zStackPlanes: number of z-planes for epi-fluorescent z-stack
		@type zStackPlanes: positive integer
		
		@param zStackStep: distance between z-planes in nm
		@type zStackStep: float
		
		@param display: whether to display the last image after each repetition
		@type  display: bool"""		
#------ TIRF angle, standard is 68 ---------------------------------------------		
		TIRFangle = int(TIRFangle)		
#------ illPositions from .generateIllPositions() ------------------------------
		illPositions = self.generateIllPositions(TIRFangle, 3, 3, rotPol)				
#--------------------calls general _imaging method------------------------------
		self._imaging('SIM', self.camera, illPositions, regionName, \
		 repetitions, repBreakTime, rotPol, nrOfBackgroundImages,\
		 laserPower, expTime, autofocus, refocus, comment, \
		 zStackStart, zStackPlanes, zStackStep, display)

	def TIRDFimaging(self, TIRFangle = 68, nrOfDirections = 72,\
		 regionName = 'measurement region 1', repetitions = 1, \
		 repBreakTime = 0., rotPol = 'S', nrOfBackgroundImages = 20, \
		 laserPower = 0.3e-3, expTime = 8.5, TIRFimages = 0, autofocus = False, \
		 refocus = False, comment = 'None', zStackStart = 0., zStackPlanes = 0, \
		 zStackStep = 500., display = False):
		"""Acquiring TIR-DF images.
  		
		@param camName: camera to be used for imaging, either 'Ham' or 'Pros'
		@type camName: string
  		
		@param TIRangle: TIR angle of incidence in degree
						 range: 62, 63, ..., 73 
		@type TIRangle: integer
  		
		@param nrOfDirections: number of directions of incidence, equally 
							 distributed between 0 deg and 360 deg.
							 options: 6, 9, 12, 24, 36, 72
		@type nrOfDirections: integer
  		
		@param regionName: name of the region that should be used for imaging
		@type regionName: string
  		
		@param repetitions: number of repetitions
		@type repetitions: integer
  		
		@param repBreakTime: break time between repetitions in s
		@type repBreakTime: float
  		
		@param rotPol: whether and how the polarisation should be adjusted. 
					   'None', 'S' or 'P'
		@type rotPol: string
  		
		@param nrOfBackgroundImages: number of background images to be acquired
						at the end of the imaging process
		@type nrOfBackgroundImages: integer
  		
		@param laserPower: laser power in Watt to be used 
		@type laserPower: float
  		
		@param expTime: exposure time to be used in ms
		@type expTime: float
  		
		@param TIRFimages: nr of TIRF images to be acquired at the end
		@type TIRFimages: positive integer
  		
		@param autofocus: whether to autofocus before image acquisition starts 
						  (see L{autofocus})
		@type autofocus: bool
  		
		@param refocus: whether to refocus between repetitions
		@type refocus: bool
  		
		@param comment: comment to this measurement. Will be saved in the log
						file
		@type comment: string
  		
		@param zStackStart: axial start position for z-stack relative to current
							focal plane in nm
		@type zStackStart: float
  		
		@param zStackPlanes: number of z-planes for epi-fluorescent z-stack
		@type zStackPlanes: positive integer
  		
		@param zStackStep: distance between z-planes in nm
		@type zStackStep: float
  		
		@param display: whether to display the last image after each repetition
		@type  display: bool"""

		assert TIRFimages == 0 and zStackPlanes == 0
		
#------ illPositions only suits for TIRF SIM measurements ----------------------
		illPositions = self.generateIllPositions(TIRFangle, 3, 3, rotPol)		
			
		self._imaging('TIR-DF', self.camera, illPositions, regionName, repetitions, \
		 repBreakTime, rotPol, nrOfBackgroundImages, laserPower, \
		 expTime, TIRFimages, autofocus, refocus, comment, zStackStart, \
		 zStackPlanes, zStackStep, display)

	def TIRFimaging(self, direction = 0, TIRFangle = 68, \
		 regionName = 'measurement region 1', \
		 repetitions = 1, repBreakTime = 0., rotPol = 'S',\
		 nrOfBackgroundImages = 0, laserPower = 5.3e-3, expTime = 8.5, \
		 autofocus = True, refocus = True, comment = 'None', \
		 zStackStart = 0., zStackPlanes = 0, zStackStep = 500., display = True):
		"""...
		@param direction: polar angle of incidence
		@type direction: int
  		
		@param TIRFangle: azimuthal angle of incidence, influences penetration
							depth (62-73)
		@type TIRFangle: int"""

		TIRFimagesPerRep = 1
		hologramList = [self.generateTIRFhologram(direction, TIRFangle)]

		self._imaging('TIRF', self.camera, hologramList, regionName, \
		 repetitions, repBreakTime, rotPol, \
		 nrOfBackgroundImages, laserPower, expTime, TIRFimagesPerRep, \
		 autofocus, refocus, comment, zStackStart, zStackPlanes, zStackStep, \
		 display)

#===============================================================================
# _imaging method: is called by individual imaging methods above
#===============================================================================
	def _imaging(self, imMode, camera, illPositions, regionName, repetitions, \
		repBreakTime, rotPol, nrOfBackgroundImages, laserPower, \
		expTime, autofocus, refocus, comment, \
		zStackStart, zStackPlanes, zStackStep, display):
		"""
		This general imaging method is called by all imaging methods defined 
		above. Check differences in imaging methods to understand _imaging().
		
		@param camera: camera to be used for the imaging process
		@type camera: camera object 
		"""
		
		# assertions
# 		assert camera.opened
# 		if autofocus or refocus:
# 			assert self.focusParams['_proportionalFeedbackTerm'] != None
# 			assert self.focusParams['_focusReferenceValue'] != None
# 			assert self.camP.opened and self.cmP.state != 'on'
# 			assert self.positioner.opened
		
		info('start imaging: ' + imMode)

		self.imagingSetup = {
			'autofocus' : autofocus,
			'cameraRegion' : None,
			'camera' : camera,
			'comment' : comment,
			'display' : display,
			'exposureTime' : expTime,
			'endTimeMeasurement' : None, 
			'endTime' : None,
			'folderName' : None, 
			'focusRefValues' : [],
			'illPositions' : copy.copy(illPositions),
			'illPositionsCopy' : copy.copy(illPositions),
			'imagingMode' : imMode,
			'imageData' : None, # later becomes HDF5ImageStack data type
			'imagingStopped': False,
			'initialStates' : {},
			'initialWindowPosition': self.cameraManager.cameraWindow.GetPosition(),
			'laserPower' : laserPower,
			'logFile' : None, # created further down to be in the correct folder
			'nrOfBackgroundImages' : nrOfBackgroundImages,
			'nrOfImages' : len(illPositions) * repetitions,
			'oldAOI' : None,
			'piezoPositions' : [],
			'refocus' : refocus,
			'regionName' : regionName,
			'repetitions' : repetitions,
			'repetitionsCopy' : copy.copy(repetitions),
			'repBreakTime' : repBreakTime,
			'rotPol' : rotPol,
			'startTime' : clock(), 
			'startTimeMeasurement' : None,
			'tempMaxValues': [],
			'windowPosition': (400,0),
			'zStackStart' : zStackStart * 1.e-9, 
			'zStackPlanes' : zStackPlanes,
			'zStackStep' : zStackStep * 1.e-9,
			'zStackImageData' : None
			} 

#------ abbreviations ----------------------------------------------------------
		setImMode = self.imagingSetup['imagingMode']
		setCam = self.imagingSetup['camera']
		setRegionName = self.imagingSetup['regionName']
		
#------ Close GUI updates during measurement -----------------------------------
		self.updateGUI = False
		self.cameraManager.updateGUI = False
		self.scanMirror.updateGUI = False
			


#------ initialize all flag-Event states (--> set to False) --------------------
		self.synchEvents['measuring'].clear()
		self.synchEvents['polarisationTurned'].clear()
		self.synchEvents['mirrorsMoved'].clear()
		self.synchEvents['firetriggered'].clear()
		
#------ laser, change power between repetitions?! ------------------------------		
		self.imagingSetup['initialStates']['laserPower'] = self.laser.power
		self.laser.setState('off')
		if type(self.imagingSetup['laserPower']) == type([]):
			assert len(self.imagingSetup['laserPower']) == \
											 self.imagingSetup['repetitions']
			laserPower = self.imagingSetup['laserPower'][0]
		else:
			laserPower = self.imagingSetup['laserPower']
		self.laser.setPower(laserPower)
		
#------ camera and camera manager settings -------------------------------------
		# close all threads except main thread
		if self.cameraManager != None:
			self.imagingSetup['initialStates']['cmHam'] = self.cameraManager.state
			self.cameraManager.setState('off')
			
		# region - AOI and expTime; use Hammamatsu only
		self.imagingSetup['initialStates']['camAOI'] = setCam.cameraRegion
		self.imagingSetup['initialStates']['expTime'] = setCam.expTime
		region = self.cameraManager.regions[setRegionName]
			
		# region --> camera chip coordinates
		coords = setCam.coordinatesToFrameIndices( \
			Wave.waveGetCornerCoordinates(region)[0:2,:])
		coords = setCam.frameIndicesToChipIndices(coords)
		coords.sort() # see bugfix in cameraManager.setFrameToRegion
		coords = coords.flatten()
		
		# set AOI and expTime
		expTime = self.imagingSetup['exposureTime'] * 1.e-3
		setCam.setParams(expTime = expTime, region = coords, \
						binning = N.array([1, 1]), sequentialMode = True)
		self.imagingSetup['cameraRegion'] = setCam.cameraRegion	
				
		if self.imagingSetup['display'] == True:
			self._adjustCameraWindow()
							
#------ measurement specific folder names --------------------------------------
		measdir = 'D:\\Thomas\\Messungen\\'
		if setImMode == 'SIM':
			folderName = measdir + '\\TSIM measurement 01'
		elif setImMode == 'TIRF':
			folderName = measdir + '\\TIRF movie 01'
		elif setImMode == 'TIR-DF':
			folderName = measdir + '\\TIR-DF measurement 01'
		else: info('no imaging method selected')

#------ create storage location for measurement data --------------------------- 
		while os.path.exists(folderName):
			index = int(folderName[-2:])
			folderName = folderName[:-2] + str(index+1).zfill(2)
		self.imagingSetup['folderName'] = folderName
		os.mkdir(folderName)
#------ change working directory to created path ------------------------------- 
		os.chdir(folderName)
		
		# logging
		if self.logging:
			self.imagingSetup['logFile'] = open('logFile.txt', 'w')

		# focussing
		if self.imagingSetup['autofocus']:
			self.autofocus(True)
		if self.imagingSetup['refocus'] and not self.imagingSetup['autofocus']:
			self.refocus()
		self.imagingSetup['piezoPositions'].append(self.positioner.position[0])
		# creating the HDF5ImageStacks
		aoi = self.imagingSetup['cameraRegion']
		frameSize = (aoi[1]-aoi[0]+1, aoi[3]-aoi[2]+1)
		# 1) imageData
		self.imagingSetup['imageData'] = HDF5ImageStack.HDF5ImageStack( \
			'imageData', frameSize = frameSize,	metaData = {'magnification' : \
			self.imagingSetup['camera'].magnification}, complevel = 0)
# 		# 2) zStackImageData
# 		if self.imagingSetup['zStackPlanes'] > 0:
# 			self.imagingSetup['zStackImageData'] = HDF5ImageStack.HDF5ImageStack(\
# 			 'zStackImageData', frameSize = frameSize, \
# 			 metaData = {'zStackStart' : self.imagingSetup['zStackStart'], \
# 			 'zStackPlanes' : self.imagingSetup['zStackPlanes'], \
# 			 'zStackStep' : self.imagingSetup['zStackStep']}, complevel = 0)
#
#===============================================================================
# imaging loop - start timer
# - if repetitions == 1, make only one shot
# - else estimate measurement 'duration' & also start timerOneShot.Start()
#		if 'duration' < 'repBreakTime' use BreakTime for timer.Start()
#		else 'run at max speed'
# --> the timerOneShot.Start activates the _triggeredImageAcquisition (see _init_)
#===============================================================================
		if self.imagingSetup['repetitions'] == 1:
			self.timerOneShot.Start(milliseconds = 1, oneShot = True)
		else:
			estDuration = (0.1 + self.imagingSetup['exposureTime'] * 1.e-3) * \
			 len(self.imagingSetup['illPositions'])
			if self.imagingSetup['refocus']:
				refocusTime = 0.8 + self.focusParams['refocusExpTime']
				estDuration += refocusTime
# 			if self.imagingSetup['zStackPlanes'] > 0:
# 				estDurationAdd = (self.imagingSetup['zStackPlanes'] * \
# 					(self.imagingSetup['exposureTime'] * 1.e-3 + 0.02) + 0.2)
# 				if self.imMode == 'SIMz':
# # 					estDurationAdd *= len(hologramList)
# 					pass
# 				estDuration += estDurationAdd
			
			self.timerOneShot.Start(milliseconds = 1, oneShot = True)

			if estDuration < self.imagingSetup['repBreakTime']:
				self.timer.Start(self.imagingSetup['repBreakTime']*1.e3)
			else:
				info('running at max speed')
					
	def stopImaging(self, option = 'dismiss'):
		"""Stops the imaging process.
		
		@param option: 'dismiss' --> delete the current folder all its content
					   'save' --> save the data that was so far acquired
		@type option: string"""
		self.timer.Stop()
		self.imagingSetup['imagingStopped'] = True
		while self.synchEvents['measuring'].isSet():
			sleep(0.1)
		if self.imagingSetup['repetitions'] == 0:
			return
		
		if option == 'save':
			if self.imagingSetup['nrOfBackgroundImages'] >= 1:
				self._acquireBackgroundImages( \
					self.imagingSetup['nrOfBackgroundImages'])
			# correcting self.imagingSetup entries
			self.imagingSetup['repetitionsCopy'] -= \
				self.imagingSetup['repetitions'] 
			self.imagingSetup['nrOfImages'] = \
				len(self.imagingSetup['hologramListCopy']) * \
				self.imagingSetup['repetitionsCopy']
			if self.imMode in ['SIM', 'TIR-DF']:
				self.imagingSetup['TIRFimages'] = 0
			if type(self.imagingSetup['laserPower']) == type([]):
				self.imagingSetup['laserPower'] = \
					self.imagingSetup['laserPower'][:self.imagingSetup['repetitionsCopy']]
			self.imagingSetup['comment'] += '\r\ndropped out of imaging!\r\n'
			
			self._finishImaging()
		else:
			if option != 'dismiss':
				info('option not supported! --> dismiss')
			self._finishImagingEssentials()
			for dataFile in os.listdir(''):
				os.remove(dataFile)
			os.chdir('..')
			os.removedirs(self.imagingSetup['folderName'])
			info('imaging stopped')
			
#===============================================================================
# called by wxTimer event
#===============================================================================
	def _triggeredImageAcquisition(self, event):
		"""
		Called by wxTimer event ('timerOneShot' as 'timer' binds THIS method
		to same wxTimer event --> is called by these timers)
		 
		SIM: Organizes '_imagingLoopHam' and 'adjustIllumination' 
		to acquire one set of images (9 raw images).
		TIRF: Organizes one repetition
		"""
#------ initialization ---------------------------------------------------------		
		while self.synchEvents['measuring'].isSet():
			self.logToFile('waiting')
			sleep(0.05) # waits until "measuring" is clear
		
		self.synchEvents['measuring'].set()
		self.imagingSetup['repetitions'] -= 1
		
		# logging
		rep = self.imagingSetup['repetitionsCopy'] - \
			  self.imagingSetup['repetitions']
		info('rep ' + str(rep))
		self.logToFile('start - triggered image acquisition - rep ' +\
						str(rep))
		
		# max values
		self.imagingSetup['tempMaxValues'] = []
		
		# polarization change detection
# 		if rep == 1:
# 			self.polDetectionTask.start()
		
		# laser power
		if type(self.imagingSetup['laserPower']) == type([]):
			self.laser.setPower(self.imagingSetup['laserPower'][rep-1])
		
		# refocus
		if self.imagingSetup['refocus']:
			if rep != 1 and self.imagingSetup['autofocus'] == False:
				self.refocus()

		
#===============================================================================
# # ----- start of measurement ---------------------------------------------------
# # ----- .startSynchronisedTasks(): starts parallel thread '.adjustIllumination'-
# # ----- ._imagingLoopHam(): starts parallel thread '_imagingLoopHam' -----------
#===============================================================================
		self.imagingSetup['illPositions'] = \
  			 copy.copy(self.imagingSetup['illPositionsCopy'])
		self.imagingSetup['startTimeMeasurement'] = clock()
		if self.imMode not in ['TIRF','SIMz']:
			self.startSynchronisedTasks()
		if self.imMode == 'SIM': 
			self._imagingLoopHam()
# 		 to be changed....
		elif self.imMode == 'SIMz':
			initialPos = self.positioner.position
			self.positioner.moveRel([self.imagingSetup['zStackStart']], \
									updateGUI = False)
			sleep(0.05) # for movement of piezo
			for i in xrange(self.imagingSetup['zStackPlanes']):
				self.startSynchronisedTasks()
				self._imagingLoopHam()
				self.positioner.moveRel([self.imagingSetup['zStackStep']], \
										updateGUI = False)
				self.imagingSetup['hologramList'] = \
		 			copy.copy(self.imagingSetup['hologramListCopy'])
				sleep(0.04) # for movement of piezo
			self.positioner.moveAbs(initialPos, updateGUI = False)
			sleep(0.1)
		elif self.imMode == 'TIR-DF':
			self._imagingLoopHam()
# 		 to be adapted....
		elif self.imMode == 'TIRF':
			self._acquireTIRFimages(self.imagingSetup['TIRFimages'], \
									self.imagingSetup['hologramList'])			
#------ log measurement time ---------------------------------------------------
		self.imagingSetup['endTimeMeasurement'] = clock()
		if self.imagingSetup['display'] == True:
			self._updateCameraWindow()		
#------ epi-fluo z-stack -------------------------------------------------------
		if self.imagingSetup['zStackPlanes'] > 0 and \
		 self.imMode != 'SIMz':
			zData, tData = self.acquireEpiFluoZStack(self.imagingSetup[ \
			 'zStackPlanes'], self.imagingSetup['zStackStep'], \
			 startPos = self.positioner.position + \
			 self.imagingSetup['zStackStart'])
			for i in xrange(zData.shape[0]):
				self.imagingSetup['zStackImageData'].append( \
													zData[i], [tData[i]])
				# this copying takes about 10ms for a 3d array of shape 
				# (20,547,509) and dtype N.uint16				
#------ check remaining repetitions --------------------------------------------		
		self.logToFile('end - triggered image acquisition - rep ' + str(rep))
#------ finishing sequence after all images were recorded ---------------------------		
		if self.imagingSetup['repetitions'] == 0:
			if self.imagingSetup['nrOfBackgroundImages'] >= 1:
				self._acquireBackgroundImages( \
					self.imagingSetup['nrOfBackgroundImages'])
			self.synchEvents['measuring'].clear()
			self._finishImaging()
		elif self.timer.IsRunning() == False and not \
		 							self.imagingSetup['imagingStopped']:
			self.synchEvents['measuring'].clear()
			# running at max speed
			self.timerOneShot.Start(milliseconds = 1, oneShot = True)
		else:
			self.synchEvents['measuring'].clear() # restarts in 'else' case
	
	def _imagingLoopHam(self):
		"""
		Called by _triggeredImageAcquisition(). Acquire and process frames from
		used camera. Runs in main thread (different to 'adjustIllumination')
		
		- cam = self.imagingSetup['camera'] uses Hammamatsu (--> DCAMCamera.py)
		- start Laser
		- Exposure finished --> 'firetriggered.set()' --> move hardware
		"""
		cam = self.imagingSetup['camera'] 
		for index in xrange(len(self.imagingSetup['illPositionsCopy'])):
#---------- wait for synchEvents to be set -------------------------------------
# 			self.synchEvents['polarisationTurned'].wait()
			self.synchEvents['mirrorsMoved'].wait()
# 			self.synchEvents['polarisationTurned'].clear()
			self.synchEvents['mirrorsMoved'].clear()
#---------- start laser --------------------------------------------------------
			self.laser.setState('on')
			self.logToFile('laser on')
#---------- start recording with cam object ------------------------------------
			cam.acquireFrame()
			self.logToFile('start acquisition of frame')
			timePoint = [clock()]
#---------- firetriggered.set()--> 'adjustIllumination()' ----------------------
			self.synchEvents['firetriggered'].set()
#---------- check whether image processing has been accomplished ---------------
			cam.checkAcquisitionReady()
			self.logToFile('acquisition ready')
#---------- save camera data to file -------------------------------------------
			data = cam.getData()
			self.imagingSetup['imageData'].append(data, timePoint)
			self.logToFile('frame saved')
			self.imagingSetup['tempMaxValues'].append(data.max())


	def startSynchronisedTasks(self):
		"""
		This method is needed to run parallel 'adjustIllumination' thread.
		
		- creates threading.Thread object
		- starts this threading.Thread object
		"""
		
		targetFunction = self.adjustIllumination
		self.adjustIlluminationThread = threading.Thread(\
						target = targetFunction, name = 'adjust Illumination')
		self.adjustIlluminationThread.start()

		
	def adjustIllumination(self):
		"""
		Preliminary hardware control commands for next exposure step. 
		(former 'displayHoloAndAdjustPolHam(self):')
		
		- wait for 'firetriggered' flag to be set
		- switch off laser after each image acquisition
		- send out movement commands for next image recording
		--> Half-wave plate, Scan Mirror, Piezo phase shifter
		"""
		while len(self.imagingSetup['illPositions']) > 0:
			# don't wait during first loop
			self.adjustIlluminationThread
			if len(self.imagingSetup['illPositions']) < \
			 len(self.imagingSetup['illPositionsCopy']):
				self.synchEvents['firetriggered'].wait()
				self.synchEvents['firetriggered'].clear()
#---------------check whether exposure has been finished ------------------------
#---------------image processing by camera is still running --------------------
				self.imagingSetup['camera'].checkExposureReady()
				self.logToFile('end of exposure')
				self.laser.setState('off')
				self.logToFile('laser off')
#---------- assign 'nextillPosition' --> equals list with 4 items --------------
#---------- ['illpositions'].pop(0) removes first item of this list ------------ 
			self.nextIllPosition = self.imagingSetup['illPositions'].pop(0)
#---------- mechanically rotate half-wave plate --------------------------------
# 			if self.imagingSetup['rotPol'] != 'None':
# 				self.adjustPolarisation(self.nextIllPosition[-1])
# 			else:
# 				self.synchEvents['polarisationTurned'].set()
#---------- mechanically move all mirrors simultaneously -----------------------
			self.positionMirrors(self.nextIllPosition[0:3])
			self.logToFile('mirrors moved: ' + str(self.nextIllPosition[0:3]))
#---------- Setting 'mirrorsMoved' and 'polarisationTurned' flag starts above
#---------- _imagingLoopHam() again (which is waiting).

#---------- 'illPositions' completed --> 9 images recorded --> last step -------
			if len(self.imagingSetup['illPositions']) == 0:
				self.synchEvents['firetriggered'].wait()
				self.synchEvents['firetriggered'].clear()
				self.imagingSetup['camera'].checkExposureReady()
				self.laser.setState('off')
				info('max value: ' + str(max(self.imagingSetup['tempMaxValues'])))

#===============================================================================
# 	Methods to position hardware elements SM, PS and PolRot.
#===============================================================================
	def positionMirrors(self, position):
		"""
		Set mirror positions corresponding to 'nextillPosition[0:3]'.
		
		Works as follows:
		AnalogPositioner object takes up settings (done in setup file)
			settings define conversion from m to voltage
		method 'AnalogPositioner.moveAbs[in m]' sends NIDAQ output voltage
		
		@param position: list of positions [xScanMirror, yScanMirror, 
											zPhaseShift]
		@type position: list, [float, float, float] 
		"""
		xyPos = position[0:2]
		zPos = position[2]
		self.scanMirror.moveAbs(xyPos, updateGUI = False)
		self.phaseShifter.moveAbs([zPos], updateGUI = False)
#------ here feedback should be implemented ?------------------------------------
		sleep(0.05)		
		self.synchEvents['mirrorsMoved'].set()
		
	def positionSM(self, direction, radius = 2.8e-3):
		xPos = cos(direction*pi/180)*radius
		yPos = sin(direction*pi/180)*radius
		self.scanMirror.moveAbs([xPos,yPos], updateGUI = False)	
		
	def positionPSM(self, distance):
		zPos = distance
		self.phaseShifter.moveAbs([zPos], updateGUI = False)
	
	def driveCircle(self, radius = 2.8e-3, frequency = 500, center = \
					[-992e-6,-595e-6], clockwise = False):
		self.scanMirror.moveAbs([0,0])
		"""radius in meter """
		if not self.scanMirror.waveFormOutputActive:
			trajectory = generateEllipse(center, 2*radius, 2*radius, 2*N.pi, \
							frequency, self.scanMirror.sampleRate, 0)
			self.scanMirror.outputWave(trajectory)
			
	def stopdriveCircle(self):
		self.scanMirror.moveAbs([0,0])
				
	def adjustPolarisation(self, direction):
		"""
		Adjust the Polarization using a half-wave plate. 
		
		@param direction: direction of incidence 
		@type direction: float
		"""
		position = direction/2.
		if self.imagingSetup['rotPol'] == 'P':
			position += 45
		if N.round(self.polRotator.position[0]) != position:
			self.polRotator.moveAbs([position], updateGUI = False)
			self.logToFile('start turning polarisation to: ' + \
						   '{0:.1f}'.format(position))
		else:
			self.synchEvents['polarisationTurned'].set()
			
#===========================================================================
# generateIllPositions: former 'generateSIMHolograms'
# illPositions = self.generateIllPositions(TIRFangle, 3, 3, rotPol)
#===========================================================================
	def generateIllPositions(self, angle, nrDirections, nrPhases, pol):
		"""
		Generates list with sublists of 4 parameters needed for each image 
		recording.
		
		- xSM, ySM in Back Focal Plane for SM movement, returned in m.
		- phase 1,2,3 for PiezoPhaseShifter movement, returned in m
		- angle of rotation for half-wave plate, returned in deg
		
		@param angle: incidence angle (standard set to 68) 
		@type angle: float

		@param pol: polarization type 
		@type pol: 'P' or 'S'

		"nrDirections, nrPhases still unused!"
		"""
		illPositions = []
		R_BFP = 2.e-3 * 1.52 * N.sin(N.deg2rad(angle))
		for i in xrange(3):
			direction = i*N.pi/3. # direction in rad
			xSM = R_BFP * N.sin(direction)
			ySM = R_BFP * N.cos(direction)
			if pol == 'P':
				direction += N.pi/4
			for j in xrange(3):
				phase = j*488.e-9/3/2
				illPositions.append([xSM, ySM, phase, N.rad2deg(direction)])
		return illPositions
		
		
	def _acquireBackgroundImages(self, number):
		info('acquiring background images')
		self.logToFile('start - acquisition of background images')
		
		self.laser.setState('off')
		
		cam = self.imagingSetup['camera']
		for index in xrange(number):
			cam.acquireFrame()
			cam.waitForAcquisition()
			self.imagingSetup['imageData'].append(cam.getData())
		
		self.logToFile('end - acquisition of background images')
	
	# to be done: hologramList --> angle, direction, polarisation = illPosition	
	def _acquireTIRFimages(self, nrOfImages, \
						   hologramList = ['singleSpot0deg']):
		self.logToFile('start - acquisition of TIRF images')
		self.hologramController.displayHologram(hologramList[0], \
		 waitFor = Settings.Devices.SLM.LCR2500.responseTime + 0.03)
		self.adjustPolarisation(hologramList[0])
		self.synchEvents['polarisationTurned'].wait()
		self.synchEvents['polarisationTurned'].clear()
		
		cam = self.imagingSetup['camera']
		for index in xrange(nrOfImages):
			self.laser.setState('on')
			cam.acquireFrame()
			timePoint = [clock()]
			cam.checkExposureReady()
			self.laser.setState('off')
			cam.checkAcquisitionReady()
			self.imagingSetup['imageData'].append(cam.getData(), timePoint)
		
		if self.imMode == 'TIRF':
			self.synchEvents['measuring'].clear()
		
		self.logToFile('end - acquisition of TIRF images')
			
	def _adjustCameraWindow(self):
		"""Adjust the camera window to the size of the measurement region - 
		for live display."""
		if self.imagingSetup['camera'] == self.camera:
			self.cameraManager.cameraWindow.setSize(( \
			(self.camera.cameraRegion[3] - self.camera.cameraRegion[2] + 1 ) / \
			 self.camera.binning[1], \
			(self.camera.cameraRegion[1] - self.camera.cameraRegion[0] + 1 ) / \
			 self.camera.binning[0]))
			if self.imagingSetup['repetitions'] == \
			 self.imagingSetup['repetitionsCopy']:
				self.imagingSetup['initialWindowPosition'] = \
				 self.cameraManager.cameraWindow.GetPosition()
				self.cameraManager.cameraWindow.SetPosition( \
				 self.imagingSetup['windowPosition'])
			else:
				self.cameraManager.cameraWindow.SetPosition( \
				 self.imagingSetup['initialWindowPosition'])
		else:
			pass
		
	def _updateCameraWindow(self):
		"""Displays the last image of the last repetition in the camera window
		"""
		if self.imMode != 'TIR-DF':
			ip = self.cameraManager.imagePipelines[0]
			ip.setData(self.imagingSetup['imageData'].imageArray[-1])
			ip.autoscale()
			ip.window.render()

		
	### *** finishing imaging *** ###
		
	def saveSTIRFdataAsTIFF(self, filename):
		"""The images are saved as TIFs in extra folders named 
		'image sequence #'. Nine images that belong together are saved in each 
		of these folders. They are named 'beads_000' ... 'beads_008' and are 
		used for the reconstruction algorithm from R. Heintzmann in Matlab. 
		
		@param filename: name (without suffix) of the hdf5-file which should be 
						 converted to tiffs
		@type filename: string"""
		
		dataFile = HDF5ImageStack.openHDF5ImageStack(filename, 'r+')
		
		for item in ['nrOfBackgroundImages', 'repetitions']:
			assert item in dataFile.metaData.keys()
		
		if dataFile.metaData['nrOfBackgroundImages'] > 0:
			avgDarkImage = dataFile.imageArray.read(-1)
		
		for reps in xrange(dataFile.metaData['repetitions']):
			folderName = 'image sequence ' + str(reps + 1)
			os.mkdir(folderName)
			os.chdir(folderName)
			Utilities.store(self.psf, 'psf', 'TIFF', True)
			if dataFile.metaData['nrOfBackgroundImages'] > 0:	
				Utilities.store(avgDarkImage, 'beads_Dark', format = 'TIFF')
			
			images = dataFile.imageArray.read(reps*9, (reps+1)*9)
			for index in xrange(9):
				name = 'beads_00' + str(index)
				image = images[index]
				
				# removing outliers
				threshold = N.round((image.max() - image.mean())/2)
				image = ImageProcessing.removeOutliers(image, 3, threshold, 'hot')
				
				Utilities.store(image, name, format = 'TIFF')
			os.chdir('..')
		dataFile.close()
		
	def _saveTIRDFdata(self):
		"""creates the sum image"""
		#don't know why I use tables here insted of HDF5ImageStack.open...
		dataFile = tables.openFile('imageData.h5', mode = 'r+')#+
		frameSize = dataFile.root.channel0.shape[1:]
		result = HDF5ImageStack.HDF5ImageStack('finalImages', \
		 frameSize = frameSize,	metaData = {'magnification' : \
		 self.imagingSetup['camera'].magnification}, complevel = 0)
		# metadata should be complete...
		Utilities.store(dataFile.root.channel0.read(-1)[0], 'darkImage', \
		 													format = 'TIFF')
						
		for i in xrange(self.imagingSetup['repetitionsCopy']):
			start = i * len(self.imagingSetup['hologramListCopy'])
			stop = (i+1) * len(self.imagingSetup['hologramListCopy'])
			images = dataFile.root.channel0.read(start, stop)
			avgImage = N.mean(images, axis = 0) 
			timePoint = [dataFile.root.time0.read(start)[0]] #time point of first partial image...
			result.append(avgImage, timePoint)
			
		result.close()
		dataFile.close()
		
	def _finishImaging(self):
		""" - calling '_finishImagingEssentials'
			- saving data
			- write log-file"""
		
		# *** finishing the hdf5-file ***
		data = self.imagingSetup['imageData']
		
		# saving only an averaged background image
		if self.imagingSetup['nrOfBackgroundImages'] > 0:
			start = -self.imagingSetup['nrOfBackgroundImages']
			stop = data.imageArray.shape[0]
			darkImages = data.imageArray.read(start, stop)
			
			# removing outliers
			threshold = 20
			for index in xrange(darkImages.shape[0]):
				darkImages[index] = ImageProcessing.removeOutliers( \
									darkImages[index], 3, threshold, 'hot')
				darkImages[index] = ImageProcessing.removeOutliers( \
									darkImages[index], 3, threshold, 'dark')
			avgDarkImage = darkImages.mean(axis = 0)
			# reducing size of data: only saving the averaged dark image
			nrImages = self.imagingSetup['nrOfImages']
			data.file.root.channel0.truncate(nrImages+1) # truncates to 'size' along main dimension
			data.file.root.channel0[nrImages,:,:] = avgDarkImage[:]
		
		# next: the ImageJ hdf5 plug-in expects an array of float32 values
		data.setMetaData('x0', N.array( \
		 [self.imagingSetup['startTimeMeasurement'], 0, 0], dtype = N.float32))
		cam = self.imagingSetup['camera']
		if self.imMode == 'TIRF':
			nrImages = self.imagingSetup['TIRFimages'] 
		else:
			nrImages = self.imagingSetup['nrOfImages']
		frameDuration = (self.imagingSetup['endTimeMeasurement'] - \
		 self.imagingSetup['startTimeMeasurement']) / nrImages
		data.setMetaData('dx', N.array([frameDuration, \
		 cam.magnification[0] * 1.e6, cam.magnification[1] * 1.e6], \
		 dtype = N.float32))
		# second: element_size_um is used by the Ronneberger group (imageJ HDF5 plug-in)
		data.setMetaData('element_size_um', N.array([frameDuration, \
		 cam.magnification[0] * 1.e6, cam.magnification[1] * 1.e6], \
		 dtype = N.float32))
		data.setMetaData('first_dimension','t')
#------ log 'key' values if used (--> if present as item) ----------------------
		keys = ['nrOfBackgroundImages', 'refocus', \
				'piezoPositions', 'cameraRegion', 'repBreakTime', \
				'nrOfImages', 'laserPower', 'exposureTime', \
				'comment', 'zStackStart', 'zStackPlanes', 'zStackStep']
		for item in keys:
			data.setMetaData(item, self.imagingSetup[item])
# change: add info about mirrors... not so important
		data.setMetaData('polarisation', self.imagingSetup['rotPol'])
		data.setMetaData('repetitions', self.imagingSetup['repetitionsCopy'])
		duration = self.imagingSetup['endTimeMeasurement'] - \
				   self.imagingSetup['startTimeMeasurement']
		data.setMetaData('duration_image_acquisition', duration)
		
		offset = data.timeArray[0]
		for i in xrange(data.timeArray.shape[0]):
			data.timeArray[i] -= offset
		if self.imagingSetup['zStackPlanes'] > 0 and self.imMode != 'SIMz':
			zData = self.imagingSetup['zStackImageData']
			for i in xrange(zData.timeArray.shape[0]):
				zData.timeArray[i] -= offset
		
		self._finishImagingEssentials() # closes the hdf5-image-stack
		
		# saving data
		info('Processing and saving data ...')
		if self.imMode == 'SIM':
			self.saveSTIRFdataAsTIFF('imageData')
		elif self.imMode == 'TIR-DF':
			self._saveTIRDFdata()
		self.logMeasurementData()
		Utilities.store(self.psf, 'psf', force = True)
		os.chdir('..')
		
		self.imMode = None
		info('end imaging')
			
	def _finishImagingEssentials(self):
		"""Do all the essential things for a proper termination of the
		image acquisition without saving the data.
		
			- display single spot  """
		
		self.timer.Stop()
		self.imagingSetup['imageData'].close()
		if self.logging:
			self.imagingSetup['logFile'].close()
		if self.imagingSetup['zStackPlanes'] > 0:
			self.imagingSetup['zStackImageData'].close()
		self.imagingSetup['imagingStopped'] = False
		
# 		self.synchEvents['polarisationTurned'].clear()
		self.synchEvents['mirrorsMoved'].clear()
		self.synchEvents['firetriggered'].clear()
		
# 		self.polDetectionTask.stop()
# 		self.polRotator.moveAbs([0])	
		self.laser.setState('off')
		self.laser.setPower(self.imagingSetup['initialStates']['laserPower'])
# change: set a certain mirror position... not so important
		
		# changing back camera AOI and expTime
		expTime = self.imagingSetup['initialStates']['expTime']
		aoi = self.imagingSetup['initialStates']['camAOI']
		self.imagingSetup['camera'].setParams(expTime = expTime, \
		 region = aoi, binning = N.array([1, 1]), \
		 sequentialMode = True)
		if self.imagingSetup['display'] == True:
			self._adjustCameraWindow()
		
		# switching on the camera managers
		if self.cameraManager != None:
			self.cameraManager.setState( \
			 self.imagingSetup['initialStates']['cmHam'], \
			 waitForStateReached = False)
			self.cameraManager.updateControlWindow() # cause we may be changed the expTime
# 		if self.cmP != None:
# 			self.cmP.setState(self.imagingSetup['initialStates']['cmPros'], \
# 			 waitForStateReached = False)
# 			self.cameraManager.updateControlWindow() # cause we may be changed the expTime
		
		# concerning the GUI
		guis = [self, self.cameraManager]
		for item in guis:
			if item.controlWindow != None:
				item.updateGUI = True	
		self.updateControlWindow(self.imMode)			
		
	def logMeasurementData(self):
		"""Writes measurement data to a .txt file."""
		
		logFile = open('measurementData.txt', 'w')
		
		# Titel - time / date
		logFile.write('Automated logged data @  ')
		logFile.write(ctime())
		# imaging mode
		logFile.write('\r\n\r\nImaging mode:\r\n')
		logFile.write(self.imMode)
		# camera used
		logFile.write('\r\n\r\nCamera:\r\n')
		logFile.write(str(self.imagingSetup['camera']))
		# laser power
		logFile.write('\r\n\r\nLaser power (mW):\r\n')
		if type(self.imagingSetup['laserPower']) == type([]):
			for power in self.imagingSetup['laserPower']:
				logFile.write('{0:.2f}'.format(power*1000) + ', ')
		else:
			logFile.write(str(self.imagingSetup['laserPower']*1000))
		# polarisation
		logFile.write('\r\n\r\nPolarisation:\r\n')
		logFile.write(str(self.imagingSetup['rotPol']))
		# camera region on chip
		logFile.write('\r\n\r\nCamera region on chip (pixel):\r\n')
		logFile.write(str(self.imagingSetup['cameraRegion']))
		# magnification
		logFile.write('\r\n\r\nCamera magnification (nm/pixel):\r\n')
		logFile.write('x: {0[0]:.2f}   y: {0[1]:.2f}'.format( \
			self.imagingSetup['camera'].magnification * 1.e9))
		# exposure time
		logFile.write('\r\n\r\nExposure time (ms): \r\n')
		logFile.write(str(self.imagingSetup['exposureTime']))
		# camera gain (if Hamamatsu)
		if self.imagingSetup['camera'] == self.camera:
			logFile.write('\r\n\r\nCamera gain:\r\n')
			logFile.write(str(self.camera.getExtendedIDFeatureParam('gain')))
		# duration of measurement
		logFile.write('\r\n\r\nDuration of whole measurement (s): \r\n')
		self.imagingSetup['endTime'] = clock()
		duration = self.imagingSetup['endTime'] - self.imagingSetup['startTime']
		logFile.write('{0:.2f}'.format(duration))
		logFile.write('\r\n\r\nDuration of last image acquisition (without background images) (s): \r\n')
		duration = self.imagingSetup['endTimeMeasurement'] - \
			self.imagingSetup['startTimeMeasurement']
		logFile.write('{0:.2f}'.format(duration))
		
		# scan mirror: directions
		# phase shift mirror: phase steps
		
		# repetitions
		logFile.write('\r\n\r\nRepetitions: \r\n')
		logFile.write(str(self.imagingSetup['repetitionsCopy']))
		# break time between repetitions
		logFile.write('\r\n\r\nBreak time between repetitions: \r\n')
		logFile.write(str(self.imagingSetup['repBreakTime']))
		# take time points of SIM images from HDF5 file
		dataFile = HDF5ImageStack.openHDF5ImageStack('imageData', 'r+')
		timeline = dataFile.timeArray.read()
		logFile.write('\r\n\r\nTime points: \r\n')
		if self.imMode == 'TIRF':
			for i in xrange(timeline.shape[0]):
				logFile.write('{0:.4f}'.format(float(timeline[i])) + '\r\n')
				# stranger error without float()
		else:
			length = len(self.imagingSetup['illPositionsCopy'])
			for i in xrange(self.imagingSetup['repetitionsCopy']):
				logFile.write('{0:.4f}'.format(float(timeline[i*length])) + '\r\n')
				# stranger error without float()
		dataFile.close()
		# normal TIRF images
# 		logFile.write('\r\n\r\nTIRF images: \r\n')
# 		logFile.write(str(self.imagingSetup['TIRFimages']))
		# autofocus
		logFile.write('\r\n\r\nAutofocus: \r\n')
		logFile.write(str(self.imagingSetup['autofocus']))
		# refocus
		logFile.write('\r\n\r\nRefocus: \r\n')
		logFile.write(str(self.imagingSetup['refocus']))
		if self.imagingSetup['refocus']:
			logFile.write('\r\n\r\n_proportionalFeedbackTerm: \r\n')
			logFile.write('{0:.2f}'.format( \
							self.focusParams['_proportionalFeedbackTerm']))
			logFile.write('\r\n\r\n_focusReferenceValue: \r\n')
			logFile.write('{0:.2f}'.format( \
							self.focusParams['_focusReferenceValue']))
		# comment
		logFile.write('\r\n\r\nComment: \r\n')
		logFile.write(self.imagingSetup['comment'])
		# epi-fluo z-stacks
		logFile.write('\r\n\r\nEpi-Fluorescence z-stack start relative to TIRF focal plane: \r\n')
		logFile.write(str(self.imagingSetup['zStackStart']))
		logFile.write('\r\n\r\nEpi-Fluorescence z-stack planes: \r\n')
		logFile.write(str(self.imagingSetup['zStackPlanes']))
		logFile.write('\r\n\r\nEpi-Fluorescence z-stack step [m]: \r\n')
		logFile.write(str(self.imagingSetup['zStackStep']))
		
		logFile.close()
	
	
	def calculateLaserPower(self, minPower, maxPower, tau, nr):
		"""Calculates the laser powers for a time series. 
		As bleaching appears exponentially the following approximation is used:
		laserpower = Max - (Max-Min) * exp(-tau * index)
		
		@param minPower: laser power for first image in Watt
		@type minPower: float
		
		@param maxPower: max laser power to approach asymptotically in Watt
		@type maxPower: float
		
		@param tau: exp. constant (values of 0.1 - 0.5 could be a OK)
		@tpye tau: float
		
		@param nr: nr of values to calculate
		@type nr: integer 
		
		@param return: returns a list of laser power values of length 'nr'
		@type return: list """
		powers = []
		for i in xrange(nr):
			power = maxPower - (maxPower - minPower) * N.exp(-tau * i)
			powers.append(power)
		return powers
	
	#===========================================================================
	# def startProsilicaCamera(self, expTime = 8.5e-3, aoi = None, \
	# 	binning = (1,1), flipped = (False, False), sequentialMode = True, \
	# 	posWindow = (0,-25), posControlWindow = (2145,480)):
	# 	"""Starts an additional Prosilica GigE GC1350M camera with corresponding
	# 	camera window, camera manager and camera control window.
	# 	
	# 	Idially, a script should be called here and the arguments passed to the 
	# 	script. This implementation will follow.
	# 	
	# 	Use of 'aoi' not yet implemented!"""
	# 	
	# 	from MicroscopyPython.Cameras.ProsilicaGigE import ProsilicaGigE
	# 	from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
	# 	from MicroscopyPython.HardwareManagers.CameraManagers import \
	# 															  CameraManager
	# 	from MicroscopyPython.wxGlade import CameraControlWindow
	# 	
	# 	self.camP = ProsilicaGigE(Settings.Cameras.ProsilicaGigE.LabB2, \
	# 				expTime, [0,1023,0,1359], binning, flipped, sequentialMode)
	# 	self.camP.open()
	# 	
	# 	self.cameraWindowProsilica = VTK2dWindow(pos = posWindow, size = \
	# 				(600,500), title = 'ProsilicaGigE-Cam', statusBar = True)
	# 				
	# 	self.cmP = CameraManager(self.camP, [self.cameraWindowProsilica], \
	# 							 displayManager = None)
	# 	self.cmP.start()
	# 	
	# 	self.cameraControlWindowProsilica = CameraControlWindow(self.cmP, \
	# 				pos = posControlWindow, title = 'ProsilicaGigE-Cam Control')
	# 	
	# 	M.getShell().todoOnClose.extend([ \
	# 		lambda: self.cmP.setState('stop'), \
	# 		self.camP.close, self.cameraWindowProsilica.Close])
	# 	
	# 	# measurement region
	# 	regionPros = settings.measurementRegionPros
	# 	region = Wave.generateWaveStartStop(regionPros[0], \
	# 		regionPros[1], regionPros[2], iterationMode = 'straight')
	# 	self.cmP.addRegion(region, 'measurement region 1')
	# 
	# def stopProsilicaCamera(self):
	# 	"""Stops the Prosilica camera and closes all corresponding windows."""
	# 	
	# 	# removing 'lambda: self.cmP.setState('stop')' from todoOnClose-list 
	# 	# doesn't work
	# 	for item in [self.camP.close, self.cameraWindowProsilica.Close]:
	# 		M.getShell().todoOnClose.remove(item)
	# 	self.cmP.setState('stop')
	# 	self.camP.close()
	# 	self.cameraControlWindowProsilica.Close()
	# 	self.cameraWindowProsilica.Close()	
	#===========================================================================
		
# change		
	def loadSettings(self, settings, psfName):
		"""Loads some default settings like psf and regions (soon).... """
		
		# psf
		self.psf = Utilities.load(psfName)
		
	def updateControlWindow(self, *args):
		"""Calls the update function of its GUI-controlWindow.
		
		@param *args: optional; specifies which part of the GUI to update
		@type *args: string -> list of strings"""
		if self.controlWindow and self.updateGUI and \
		  hasattr(self.controlWindow, 'update'):
			self.controlWindow.update(*args)
	
	# ignore	
	""" ***** Start: Refocus + autofocus system ***** """
	
	def calibrateFocusSystem(self, plot = True):
		"""Calibrates the focus system. 
		
		@param plot: if true the calibration curve including the linear fit will
					be plotted. 
		@type plot: bool """
		assert self.camP.opened and self.positioner.opened
		
		if self.hologramController.updateGUI == True:
			self.hologramController.updateGUI = False
			wasOnGUI = True
		
		if self.cmP.state == 'on':
			self.cmP.setState('off')
			wasOn = True
		else:
			wasOn = False
		info('calibrating focus-system around current position')
		params = self.focusParams
		
		# polarisation
		self.polRotator.moveAbs([0.], updateGUI = False)
		sleep(0.2)
		
		# hologram + laser power + expTime
		self.hologramController.displayHologram(params['hologram'], \
																 waitFor = 0.05)
		if N.round(self.camP.expTime, 4) != N.round(params['refocusExpTime'],4):
			self.camP.setParams(params['refocusExpTime'], self.camP.aoi, \
				self.camP.binning, self.camP.sequentialMode)
		initialLaserPower = self.laser.power
		self.laser.setPower(params['refocusLaserPower'])
		self.laser.setState('on')
		
		pos = self.positioner.position[0]
		step = 0.05e-6
		calibRange = params['positionRange']
		startPoint = pos - calibRange/2
		
		# wave for calibration data
		data = N.zeros((2,int(calibRange/step)+1))
		calibWave = Wave.Wave(data, ['z_position', 'centerOfMass_y'],\
										[0], [1], ['index'])
		
		self.positioner.moveAbs([startPoint], updateGUI = False)
		sleep(1.)
		for i in xrange(int(calibRange/step) + 1):	
			self.camP.acquireFrame()
			self.camP.waitForAcquisition()
			calibWave.data[1,i] = params['feedbackFunction']( \
															self.camP.getData())
			calibWave.data[0,i] = self.positioner.position[0]
			self.positioner.moveRel([step], updateGUI = False)
			sleep(0.02)
		self.positioner.moveAbs([pos], updateGUI = False)
		self.laser.setState('off')
		self.laser.setPower(initialLaserPower)
			
		params['_calibWave'] = calibWave
		# line fitting
		p1 = N.polyfit(calibWave.data[0], calibWave.data[1], 1)
		params['_proportionalFeedbackTerm'] = p1[0]
		
		if plot:
			import pylab as P
			linFunc = lambda p, x: p[0]*x + p[1]
			pos = N.linspace(calibWave.data[0].min(), calibWave.data[0].max(), \
																			100)
			P.figure()
			P.plot(calibWave.data[0], calibWave.data[1], "b^", \
				   pos, linFunc(p1,pos), "b-")
			P.xlabel('position [m]')
			P.ylabel('center of mass - y [pixel]')
			P.legend(('data', 'fit'))	
		
		if wasOn:
			self.cmP.setState('on')
		if wasOnGUI:
			self.hologramController.updateGUI = True
			
		info('finished calibration')
		
	def focusFeedbackFunction(self, frame):
		"""Returns the feedback value.
		 
		@param frame: camera frame
		@type frame: 2d-numpy array"""
		assert frame.max() < 4095
		frame = N.where(frame < self.focusParams['threshold'], 0, frame)
		return ndimage.center_of_mass(frame)[1]
	
	def setFocusReferenceValue(self):
		"""Set the value of the feedback function to (re)focus to. """
		assert self.camP.opened 
		
		if self.hologramController.updateGUI == True:
			self.hologramController.updateGUI = False
			wasOnGUI = True
		
		if self.cmP.state == 'on':
			self.cmP.setState('off')
			wasOn = True
		else:
			wasOn = False
		params = self.focusParams
		
		# initial values
		initialPositionPol = self.polRotator.position
		initialHolo = self.hologramController.activeHologramName
		initialLaserPower = self.laser.power
		
		self.setFocusHardware(params['refocusExpTime'], 'on', \
			params['refocusLaserPower'], \
			[self.hologramController.holograms[params['hologram']][0].metaInfo['angle']], \
			params['hologram'], False)
		
		self.camP.acquireFrame()
		self.camP.waitForAcquisition()
		self.laser.setState('off')
		params['_focusReferenceValue'] = \
			params['feedbackFunction'](self.camP.getData())
		
		self.setFocusHardware(params['refocusExpTime'], 'on', \
			initialLaserPower, initialPositionPol, initialHolo, False)
		if wasOn:
			self.cmP.setState('on')
		if wasOnGUI:
			self.hologramController.updateGUI = True
		
	def refocus(self):
		"""Refocus to the reference position stored in '_focusReferenceValue'
		"""
		self.refocussing = True
		assert self.camP.opened and self.cmP.state != 'on'
		assert self.positioner.opened
		params = self.focusParams
		
		# initial values
		initialPositionPol = self.polRotator.position
		initialHolo = self.hologramController.activeHologramName
		initialLaserPower = self.laser.power
		
		self.setFocusHardware(params['refocusExpTime'], 'on', \
			params['refocusLaserPower'], \
			[self.hologramController.holograms[params['hologram']][0].metaInfo['angle']], \
			params['hologram'], False)
		
		# get drift
		self.camP.acquireFrame()
		self.camP.waitForAcquisition()
		self.laser.setState('off')
		value = params['feedbackFunction'](self.camP.getData())
		diff = params['_focusReferenceValue'] - value
		if self.synchEvents['measuring'].isSet():
			self.imagingSetup['focusRefValues'].append(value)
		else:
			self.imagingSetup['focusRefValues'] = [value]
		
		# move back to focus
		pos = self.positioner.position[0]
		delta = params['positionRange'] / 2
		dist = diff / params['_proportionalFeedbackTerm']
		if ((pos - delta) < (pos + dist) < (pos + delta)):
			self.positioner.moveRel([dist], updateGUI = False)
			if self.synchEvents['measuring'].isSet():
				self.imagingSetup['piezoPositions'].append( \
													self.positioner.position[0])
#			info('Moved: ' + '{0:.1f}'.format(dist*1.e9) + ' nm')
		else:
			info('warning: refocus - out of range')
			if self.synchEvents['measuring'].isSet():
				self.imagingSetup['piezoPositions'].append(0)
		
		self.setFocusHardware(params['refocusExpTime'], 'off', \
			initialLaserPower, initialPositionPol, initialHolo, False)
		
		self.refocussing = False
		
	def setFocusHardware(self, expTime, laserState, laserPower = None, \
		 polRotPos = [0], hologramName = 'singleSpot0deg', updateGUI = False):
		"""Sets the hardware neccessary for any focussing actions in the desired
		state.
		
		@param expTime: exposure time of the prosilica camera in seconds
		@type expTime: float
		
		@param laserState: state of the laser, 'on' or 'off'
		@type laserState:  string
		
		@param laserPower: laser power in Watt
		@type laserPower: float
		
		@param polRotPos: absolute position of the polarisation rotator in 
						  degrees
		@type polRotPos: list of one value
		
		@param hologramName: name of the hologram to be displayed
		@type hologramName: string"""
		# exposure time
		if N.round(self.camP.expTime, 4) != N.round(expTime, 4):
			self.camP.setParams(expTime, self.camP.aoi, \
				self.camP.binning, self.camP.sequentialMode)
		
		# polarisation
		self.polRotator.moveAbs(polRotPos, updateGUI)
		sleep(0.2)
		
		# hologram
		self.hologramController.displayHologram(hologramName, waitFor = 0.05)
		
		# laser power
		if laserPower != None:
			self.laser.setPower(laserPower)
		self.laser.setState(laserState)
			
	
	def getRefocusMaxValue(self):
		assert self.camP.opened and self.cmP.state != 'on'
		assert self.positioner.opened
		params = self.focusParams
		
		# initial values
		initialPositionPol = self.polRotator.position
		initialHolo = self.hologramController.activeHologramName
		initialLaserPower = self.laser.power
		
		self.setFocusHardware(params['refocusExpTime'], 'on', \
			params['refocusLaserPower'], \
			[self.hologramController.holograms[params['hologram']][0].metaInfo['angle']], \
			params['hologram'], False)
		
		self.camP.acquireFrame()
		self.camP.waitForAcquisition()
		self.laser.setState('off')
		maxValue = self.camP.getData().max()
		
		self.setFocusHardware(params['refocusExpTime'], 'off', \
			initialLaserPower, initialPositionPol, initialHolo, False)
		
		return maxValue
		
		
	def autofocus(self, plot = False):
		"""Autofocussing by going to the axial position with maximal contrast
		of the fluorescent image.
		
		* going to the last focus position (you have to have the focusRefValue 
		  set!)
		* acquiring a stack of fluorescent images with low illumination intensity
		  (parameters set in self.focusParams) and calculates their contrast
		* fitting a polynomial of second order to contrast-over-position
		* moving to the position of maximum contrast
		
		@param plot: whether to plot the contrast-position-curve with fit
		@type plot: bool """
		assert self.cameraManager.state != 'on'
		assert self.camera.opened
		params = self.focusParams
		assert params['_focusReferenceValue'] != None
		self.autofocussing = True
		info('autofocussing')
		
		# go to last focus position
		# should be close to the focal position and a good starting point for 
		# autofocussing
		self.refocus()
		
		# polarisation + hologram
		self.polRotator.moveAbs([0.], updateGUI = False)
		sleep(0.2)
		self.hologramController.displayHologram(params['hologram'], \
																waitFor = 0.05)
		# laser power and camera exposure time
		initialLaserPower = self.laser.power
		self.laser.setPower(params['autofocusLaserPower'])
		initialExpTime = self.camera.expTime
		self.camera.setParams(expTime = params['autofocusExpTime'], \
		 region = self.camera.cameraRegion, binning = N.array([1, 1]), \
		 sequentialMode = True)
		
		# acquisition of images
		aoi = self.camera.cameraRegion
		frameSize = (aoi[1]-aoi[0]+1, aoi[3]-aoi[2]+1)
		nrOfImages = N.round(params['autofocusZrange']/params['autofocusZstep']) \
																			+ 1
		
		images = N.zeros((frameSize[0], frameSize[1], int(nrOfImages)))
		contrastPos = N.zeros((2,nrOfImages))
		self.positioner.moveRel([-params['autofocusZrange']/2.], \
								updateGUI = False)
		for i in xrange(int(nrOfImages)):
			sleep(0.05)
			contrastPos[1,i] = self.positioner.position[0]
			self.laser.setState('on')
			self.camera.acquireFrame()
			self.camera.waitForAcquisition()
			self.laser.setState('off')
			images[:,:,i] = self.camera.getData()
			self.positioner.moveRel([params['autofocusZstep']])
			
		# analysing the contrast to get the focus position
		# calculating contrast --> fitting a polynomial of degree 2 --> max = focus
		for i in xrange(int(nrOfImages)):
			image = images[:,:,i] - params['autofocusOffset']
			image = N.where(image < 0, 0, image)
			contrastPos[0,i] = ImageProcessing.getContrast(image)
		fitCoeff = N.polyfit(contrastPos[1], contrastPos[0], deg = 2)
		pos = N.linspace(contrastPos[1,0], contrastPos[1,-1], 200)
		fit = fitCoeff[0] * pos**2 + fitCoeff[1] * pos + fitCoeff[2]
		focusPosition = pos[fit.argmax()]
		
		if plot:
			import pylab as P
			fig = P.figure()
			P.plot(contrastPos[1], contrastPos[0], "b^", \
				   pos, fit, "b-")
			P.xlabel('position [m]')
			P.ylabel('contrast [a.u.]')
			P.legend(('contrast', 'fit'))
			if self.imMode == 'SIM':
				fig.savefig('autofocus plot.png')
			
		# finishing
		self.positioner.moveAbs([focusPosition])
		sleep(0.05)
		self.setFocusReferenceValue()
		self.camera.setParams(expTime = initialExpTime, \
		 region = self.camera.cameraRegion, binning = N.array([1, 1]), \
		 sequentialMode = True)
		self.laser.setPower(initialLaserPower)
		self.autofocussing = False
		
		
	def setFocusParams(self, **kwargs):
		"""Setting a refocus parameter.
		E.g. laserPower = 1.5
		 
		Parameters are: positionRange
						feedbackFunction
						threshold
						hologram
						refocusLaserPower
						refovusExpTime 
						autofocusZstep
						autofocusZrange
						autofocusLaserPower
						autofocusExpTime """
		params = self.focusParams
		for item in params.keys():
			if kwargs.has_key(item):
				params[item] = kwargs[item]

	""" ***** End: Refocus system ***** """

	### ------------------------------------------------ ###

	""" ***** epi-fluo-motor ***** """

		
	def acquireEpiFluoImage(self):
		"""... 
		
		@param return: camera image
		@type return: 2d-numpy array"""
		assert self.camera.opened and self.cameraManager.state != 'on'
		
		self.switchEpiFluorescence()
		#change: move scan mirror to center...later
		self.hologramController.displayHologram('corrHolo_new', \
	 	 waitFor = Settings.Devices.SLM.LCR2500.responseTime + 0.03)
		sleep(0.05)
		self.laser.setState('on')
		self.camera.acquireFrame()
		self.camera.waitForAcquisition()
		self.laser.setState('off')
		self.switchEpiFluorescence(on = False)
		
		return self.camera.getData()

	def acquireEpiFluoZStack(self, nrImages, zSeparation, startPos = None, \
		 expTime = None):
		"""acquires always full frame!
		uses hamamatsu camera!
		
		@param nrImages: nr of slices (=images) of the z-stack
		@type nrImages: integer
		
		@param zSeparation: z-distance between slices in meter
		@type zSeparation: float
		
		@param startPos: absolute start position of axial positioner in meter.
						 If None it starts from the current position.
		@type startPos: float
		
		@param expTime: exposure time to be used in ms
		@type expTiem: float
		
		@param return: stack of camera images and the timeline
		@type return: 3d-numpy array, 1d-numpy array
		"""
		self.logToFile('start - acquire epi-fluo z-stack')
		initialPos = self.positioner.position
		if startPos != None:
			self.positioner.moveAbs([startPos])
		shape = (nrImages, self.camera.frame.shape[0], \
				 self.camera.frame.shape[1])
		stack = N.empty(shape, dtype = N.uint16)
		timeline = N.empty((nrImages), dtype = N.float32)
		
		#change: move scan mirror to center...later
		self.hologramController.displayHologram('corrHolo_new', \
	 	 waitFor = Settings.Devices.SLM.LCR2500.responseTime + 0.03)
		sleep(0.05) # switch of fluorescence
		
		cam = self.imagingSetup['camera']
		for i in xrange(nrImages):
			self.laser.setState('on')
			cam.acquireFrame()
			timeline[i] = clock()
			cam.checkExposureReady()
			self.laser.setState('off')
			cam.checkAcquisitionReady()
			self.positioner.moveRel([zSeparation], updateGUI = False)
			stack[i] = cam.getData()
			sleep(0.02) # for movement of piezo
		
		self.positioner.moveAbs(initialPos, updateGUI = False)
		self.logToFile('end - acquire epi-fluo z-stack')
		return stack, timeline

	""" ***** End: epi-fluo-motor ***** """
	
	def logToFile(self, text):
		"""time is added
		text: string """
		
		# assert logfile exists
		# should be absolute time maybe?
		if self.logging: 
			timePoint = clock() - self.imagingSetup['startTime']
			self.imagingSetup['logFile'].write('{0:.4f}'.format(timePoint) + \
											   ' : ' + text + '\r\n')
		else:
			return
	
	
	
	
	