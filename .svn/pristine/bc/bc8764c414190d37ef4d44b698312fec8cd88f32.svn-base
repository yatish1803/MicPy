#***** Microscopes.py *****
#
"""
@author: Julian
The TIRFSIMmicroscopeSM module is the main module of the TIRF SIM microscope set
up that substitutes the previous SLM by a scan mirror and a  phase shift mirror.

It comprises different measurement procedures (TIRF, DF, TIRF SIM) and
coordinates the hardware components as Scan Mirror (SM), Phase
Shifter (PS), Hammamatsu Camera (HCam), MIPOS objective piezo (MIPOS).

to Do:
- generateIllPositions -> param: nrDirections and nrPhases always set to 3
- polRotator is addressed but not physically used
"""

from MicroscopyPython.Core import info
from time import sleep, ctime, clock
from MicroscopyPython.Microscopes.Microscope import Microscope
from MicroscopyPython import Settings, Utilities, ImageProcessing
from MicroscopyPython.DataStructures import Wave, HDF5ImageStack
from MicroscopyPython import Utilities, NIDAQmx	
import MicroscopyPython as M
import numpy as N
from math import *
import os
import tables
import copy
import sys
import threading
import time
import wx
from scipy import ndimage
from Theory.Physics import generateEllipse

settings = Settings.Microscopes.TIRFSIMmicroscopeSM
focusSettings = Settings.Microscopes.TIRFSIMmicroscopeSM.focusParams

class TIRFSIMmicroscope_JR(Microscope):
	"""Class to control the TIRF-SIM set-up
	
	 A TIRF-SIM has the following devices (so far): 
	 - a camera that is controlled by a cameraManager
	 - an AOTF that basically is a MicPy LaserBlue object
	 - positioner: MIPOS 100 z-piezo for objective
	 
	 This class sets up these objects. As they must all be 
	 synchronized with the image acquisition, the ToDo-list of the 
	 cameraManager is modified, respectively. (so far only AOTF, 
	 updateHologram + sumOfPixelValues is inserted in the 
	 hologramController)"""

	def __init__(self, cameraManager, positioner, scanMirror, phaseShifter, \
 				laserBlue, laserYellow, polRotator=None, psfName = None):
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
		
		@param laserBlue: The laserBlue to be used by this STIRFMicroscope
		@type laserBlue: L{Devices.LaserBlue}
		
		@param psfName:
		@type psfName"""
#=======================================================================
# Microscope init, use MIPOS as 'positioner' in this predefined class
#=======================================================================
		Microscope.__init__(self, cameraManager, positioner)
		
		self.scanMirror = scanMirror
		self.phaseShifter = phaseShifter
		self.polRotator = polRotator
		self.laserBlue = laserBlue
		self.laserYellow = laserYellow
		self.psf = None

		psfName = 'E:\\Julian\\01_DATA\\_TIRFSIM\\TIRFSIM measurement 01\\psf'
		
		self.loadSettings(settings, psfName)
		
		#cam.setParams(expTime = 10e-3, region = self.region, \
		#				binning = N.array([1, 1]), sequentialMode = True)
		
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
  		'polarisationTurned' : threading.Event(),
		'mirrorsMoved' : threading.Event(),
		'firetriggered' : threading.Event(),
		'imLoopEnd' : threading.Event(),
		'acqEnd' : threading.Event(),
		'PSMEnd' : threading.Event(),
		'SMEnd' : threading.Event()
		}
		
		# miscellaneous for measurement
		self.imagingSetup = {
			'windowPosition': (400,0)}
		self.imMode = None
		self.nextIllPosition = None
		
		# polarisation and the callback function that is executed upon this 
		# detection
		def polDetectionFunction(a,b,c):
			if not self.refocussing and not self.autofocussing:
				self.synchEvents['polarisationTurned'].set()
				self.logToFile('polarisation turned!')
			return 0
		
		self.polDetectionTask = NIDAQmx.NIDAQmxDigitalInputTask('polDetectionTask', 1, \
													0, [1])
		self.polDetectionTask.registerSignalEvent(1, polDetectionFunction)
		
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
	def SIMimaging(self, SMVoltage = 10, startAngle = 28 , laserColor = 'blue',\
		 nrDirections=3, repetitions = 1, triggerMode = 'HT', rotPol = 'None', \
		 rotStart = 80, repBreakTime = 0., nrOfBackgroundImages = 10, \
		 laserPowerBlue = 5.3e-3, laserPowerYellow = 5.3e-3, expTime = 10, \
		 autofocus = False, refocus = False, comment = 'None', \
		 zStackStart = 0., zStackPlanes = 0, zStackStep = 500.,\
		 nrPhases=3, display = False, saveAsTiff = False, nrPeriods = 1, intCorr = True, intCorrMode = 'mean'):
		"""Acquiring TIRF SIM images; post image procession of TIFF images is done
		by algorithm taken from Heintzmann research group.
		
		@param regionName: name of the region that should be used for imaging
		@type regionName: string
		
		@param SMVoltage: former TIRF angle and R_BFP (theoretically 61-74 degrees). 
							Now Voltage on Scan Mirror. 10V is maximum.
		@type TIRFangle: integer
		
		@param laserColor: 'blue', 'yellow' or 'dual'
        @type laserColor: string
		
		@param repetitions: number of repetitions
		@type repetitions: integer
		
		@param triggerMode: software triggered ('ST') or hardware triggered acquisition ('HT')
		@type repetitions: string
		
		
		@param repBreakTime: break time between repetitions in s
		@type repBreakTime: float
		
		@param rotPol: whether and how the polarization should be adjusted. 
					   'None', 'S' or 'P'
		@type rotPol: string
		
		@param nrOfBackgroundImages: number of background images to be acquired
						at the end of the imaging process
		@type nrOfBackgroundImages: integer
		
		@param laserPower: laserBlue power(s) in Watt to be used. If a list of laserBlue 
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
		@type  display: bool
		
		@param nrPeriods: Number of grating periods to shift phase of grating
		@type  display: float
		
		@param intCorr: Intensity correction for different illumination directions with AOTF
		@type display: bool
		
		@param intCorrMode: Uses either mean or max values of images to correct intensity
        @type intCorrMode: string"""
			
		#------ TIRF angle, maximum is 10V!---------------------------------------------		
		SMVoltage = int(SMVoltage)	
#------ illPositions from .generateIllPositions()
		if laserColor == 'blue':
			illPositions = self.generateIllPositions(SMVoltage, startAngle, nrDirections, nrPhases, nrPeriods, rotStart, 488.e-9)
			print ('Imaging with blue laser !!!')
		elif laserColor == 'yellow':
			illPositions = self.generateIllPositions(SMVoltage, startAngle, nrDirections, nrPhases, nrPeriods, rotStart, 561.e-9)
			print ('Imaging with yellow laser !!!')
		elif laserColor == 'dual':
			illPositions = self.generateIllPositions(SMVoltage, startAngle, nrDirections, nrPhases, nrPeriods, rotStart, 520.e-9)
			print ('Intermediate phase shift is used. Dual color imaging not implemented yet!!!!')

#--------------------calls general _imaging method------------------------------
#		cam.acquireFrame()
#		self.data=cam.getData()

		self._imaging('SIM', triggerMode, self.camera, illPositions,\
		 repetitions, repBreakTime, rotPol, nrOfBackgroundImages,\
		 laserPowerBlue, laserPowerYellow, expTime, autofocus, refocus, comment, \
		 zStackStart, zStackPlanes, zStackStep, display, saveAsTiff, nrPhases, \
		 laserColor, intCorr, intCorrMode)


	def EpiZStackimaging(self, \
		 SMVoltage = 10, startAngle = 115 , nrDirections=3, repetitions = 1, rotPol = 'S', rotStart = 80, repBreakTime = 0.,\
		 nrOfBackgroundImages = 10, laserPower = 5.3e-3, expTime = 100, \
		 autofocus = False, refocus = False, comment = 'None', \
		 zStackStart = 48.5, zStackPlanes = 20, zStackStep = 100.,\
		 nrPhases=3, display = False, saveAsTiff = True, nrPeriods = 1):
		#------ TIRF angle, maximum is 10V!---------------------------------------------		
		SMVoltage = int(SMVoltage)			
		#------ illPositions from .generateIllPositions() ------------------------------
		illPositions = self.generateIllPositions(SMVoltage, startAngle, nrDirections, nrPhases, nrPeriods, rotStart)

		self._imaging('EpiZ', self.camera, illPositions,\
		 repetitions, repBreakTime, rotPol, nrOfBackgroundImages,\
		 laserPower, expTime, autofocus, refocus, comment, \
		 zStackStart, zStackPlanes, zStackStep, display, saveAsTiff, nrPhases)			 


#===============================================================================
# _imaging method: is called by individual imaging methods above
#===============================================================================
	def _imaging(self, imMode, triggerMode, camera, illPositions, repetitions, repBreakTime, \
				rotPol, nrOfBackgroundImages, laserPowerBlue, laserPowerYellow, expTime, \
				autofocus, refocus, comment, zStackStart, zStackPlanes, zStackStep, display, \
				saveAsTiff, nrPhases, laserColor, intCorr, intCorrMode):
		"""
		This general imaging method is called by all imaging methods defined 
		above.
		
		@param camera: camera to be used for the imaging process
		@type camera: camera object 
		"""
		
		# assertions
		assert camera.opened
 		if autofocus or refocus:
 			assert self.focusParams['_proportionalFeedbackTerm'] != None
 			assert self.focusParams['_focusReferenceValue'] != None
 			assert self.camP.opened and self.cmP.state != 'on'
 			assert self.positioner.opened
		
		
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
#			'folderName' : None, 
			'focusRefValues' : [],
			'illPositions' : copy.copy(illPositions),
			'illPositionsCopy' : copy.copy(illPositions),
			'imagingMode' : imMode,
			'imageData' : None, # later becomes HDF5ImageStack data type
			'imagingStopped': False,
			'intCorr' : intCorr,
            'intCorrMode' : intCorrMode,
			'initialStates' : {},
			'initialWindowPosition': self.cameraManager.cameraWindow.GetPosition(),
            'laserColor' : laserColor,
            'laserPowerBlue' : laserPowerBlue,
            'laserPowerYellow' : laserPowerYellow,
			'logFile' : None, # created further down to be in the correct folder
			'nrOfBackgroundImages' : nrOfBackgroundImages,
			'nrOfImages' : len(illPositions) * repetitions,
			'rotPol' : rotPol,
			'nrPhases' : nrPhases,
			'oldAOI' : None,
			'piezoPositions' : [],
			'refocus' : refocus,
#			'regionName' : regionName,
			'repetitions' : repetitions,
			'repetitionsCopy' : copy.copy(repetitions), #still needed somewhere?
			'saveAsTiff' : saveAsTiff,
			'repBreakTime' : repBreakTime,
			'startTime' : clock(), 
			'startTimeMeasurement' : None,
			'tempMaxValues': [],
			'triggerMode' : triggerMode,
			'windowPosition': (400,0),
			'zStackStart' : zStackStart * 1.e-9, 
			'zStackPlanes' : zStackPlanes,
			'zStackPlanesCopy' : copy.copy(zStackPlanes), #still needed somewhere?
			'zStackStep' : zStackStep * 1.e-9,
			'zStackImageData' : None
			} 

		self.NumberAppend = 0


#------ abbreviations ----------------------------------------------------------
 		setImMode = self.imagingSetup['imagingMode']
		self.imMode = self.imagingSetup['imagingMode']
		
		cam = self.imagingSetup['camera']

#		setRegionName = self.imagingSetup['regionName']
		self.imagingSetup['CameraRegion'] = cam.region
		cameraRegion = self.imagingSetup['CameraRegion']
		
#------ Close GUI updates during measurement -----------------------------------
		self.updateGUI = False
		self.cameraManager.updateGUI = False
		self.scanMirror.updateGUI = False
			
#------ initialize all flag-Event states (--> set to False) --------------------
		if self.imagingSetup['triggerMode'] == 'ST':
			self.synchEvents['measuring'].clear()
			self.synchEvents['polarisationTurned'].clear()
			self.synchEvents['mirrorsMoved'].clear()
			self.synchEvents['firetriggered'].clear()
		elif self.imagingSetup['triggerMode'] == 'HT':
			self.synchEvents['imLoopEnd'].clear()
			self.synchEvents['acqEnd'].clear()
			self.synchEvents['PSMEnd'].clear()
			self.synchEvents['SMEnd'].clear()
		else:
			info('Trigger mode not implemented!!!')
			sys.exit()
		
#------ laserBlue, change power between repetitions?! ------------------------------		
		self.imagingSetup['initialStates']['laserPowerBlue'] = self.laserBlue.power
		self.imagingSetup['initialStates']['laserPowerYellow'] = self.laserYellow.power
		self.laserBlue.setState('off')
		self.laserYellow.setState('on') #yellow stays off though, because laserBlue is off!!!
		if type(self.imagingSetup['laserPowerBlue']) == type([]):
			assert len(self.imagingSetup['laserPowerBlue']) == \
											 self.imagingSetup['repetitions']
			laserPowerBlue = self.imagingSetup['laserPowerBlue'][0]
		else:
			laserPowerBlue = self.imagingSetup['laserPowerBlue']
		self.laserBlue.setPower(laserPowerBlue)
		self.laserYellow.setPower(laserPowerYellow)
		
#------ camera and camera manager settings -------------------------------------
		# close all threads except main thread
		if self.cameraManager != None:
			self.imagingSetup['initialStates']['cmHam'] = self.cameraManager.state
			self.cameraManager.setState('off')
			
		# region - AOI and expTime; use Hamamatsu only
		self.imagingSetup['initialStates']['camAOI'] = cameraRegion
		self.imagingSetup['initialStates']['expTime'] = expTime
#		region = self.cameraManager.regions[setRegionName]
#		region=cam.frame.shape
		region=self.imagingSetup['CameraRegion']
			
		# region --> camera chip coordinates
#		coords = setCam.coordinatesToFrameIndices( \
#			Wave.waveGetCornerCoordinates(region)[0:2,:])
#		coords = setCam.frameIndicesToChipIndices(coords)
#		coords.sort() # see bugfix in cameraManager.setFrameToRegion
#		coords = coords.flatten()
		#coords = array([ 531, 1618,  527, 1856])
		# work around for now -> to be changed!!!!
		
		# set AOI and expTime
		expTime = self.imagingSetup['exposureTime'] * 1.e-3
		cam.setExposureTime(expTime)
		#setCam.setParams(expTime = expTime, region = coords, \
#						binning = N.array([1, 1]), sequentialMode = True)
#		self.imagingSetup['cameraRegion'] = setCam.cameraRegion	
				
#		if self.imagingSetup['display'] == True:
#			self._adjustCameraWindow()
							
#------ measurement specific folder name --------------------------------------
		measdir = 'E:\\Julian\\01_DATA\\_TIRFSIM'
		folderName = measdir + '\\TIRFSIM measurement 01' # former "if conditions"..
		
		
		
#------ create storage location for measurement data --------------------------- 
		while os.path.exists(folderName):
			index = int(folderName[-2:])
			folderName = folderName[:-2] + str(index+1).zfill(2)
		self.imagingSetup['folderName'] = folderName
		os.mkdir(folderName)
		self.measurementDirectory = folderName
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
		
		#------ Determine intensity difference between illumination directions for correction --------
		if self.imagingSetup['intCorr'] is True and \
					self.imagingSetup['repetitions'] == self.imagingSetup['repetitionsCopy']:
			self._getDirectionIntensity()
			info('Intensity Correction is ' + str(self.imagingSetup['intCorr']))

		
		# creating the HDF5ImageStacks

		# 1) imageData
#		self.imagingSetup['imageData'] = HDF5ImageStack.HDF5ImageStack( \
#			'imageData', frameSize = frameSize,	dtype='uint16', metaData = {'magnification' : \
#			self.imagingSetup['camera'].magnification}, complevel = 0)
		if self.imMode not in ['EpiZ']:
			self.imagingSetup['imageData'] = HDF5ImageStack.HDF5ImageStack( \
			'imageData', frameSize = cam.frame.shape,	dtype='uint16', complevel = 0)
		# 2) zStackImageData
		if self.imagingSetup['zStackPlanes'] > 0:
			self.imagingSetup['zStackImageData'] = HDF5ImageStack.HDF5ImageStack(\
 			 'zStackImageData', frameSize = cam.frame.shape, \
 			 metaData = {'zStackStart' : self.imagingSetup['zStackStart'], \
 			 'zStackPlanes' : self.imagingSetup['zStackPlanes'], \
 			 'zStackStep' : self.imagingSetup['zStackStep']}, dtype='uint16', complevel = 0)
#
#===============================================================================
# imaging loop - start timer
# - if repetitions == 1, make only one shot
# - else estimate measurement 'duration' & also start timerOneShot.Start()
#		if 'duration' < 'repBreakTime' use BreakTime for timer.Start()
#		else 'run at max speed'
# --> the timerOneShot.Start activates the _triggeredImageAcquisition (see _init_)
#===============================================================================
	
		if self.imagingSetup['repetitions'] == 1 and\
				self.imagingSetup['triggerMode'] == 'ST':
			self.timerOneShot.Start(milliseconds = 1, oneShot = True)
		else:
			estDuration = (0.1 + self.imagingSetup['exposureTime'] * 1.e-3) * \
			 len(self.imagingSetup['illPositions'])
			if self.imagingSetup['refocus']:
				refocusTime = 0.8 + self.focusParams['refocusExpTime']
				estDuration += refocusTime
 			if self.imagingSetup['zStackPlanes'] > 0:
 				estDurationAdd = (self.imagingSetup['zStackPlanes'] * \
 					(self.imagingSetup['exposureTime'] * 1.e-3 + 0.02) + 0.2)

 				estDuration += estDurationAdd
			
			self.imagingSetup['MeasurementStartFrameRate'] = clock()
			if self.imagingSetup['triggerMode'] == 'ST':
				self.timerOneShot.Start(milliseconds = 1, oneShot = True)

				if estDuration < self.imagingSetup['repBreakTime']:
					self.timer.Start(self.imagingSetup['repBreakTime']*1.e3)
				else:
					info('running at max speed')
			else:
				self._ImageAcquisitionHT()	
					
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
			if type(self.imagingSetup['laserPowerBlue']) == type([]):
				self.imagingSetup['laserPowerBlue'] = \
					self.imagingSetup['laserPowerBlue'][:self.imagingSetup['repetitionsCopy']]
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
# called by wxTimer event - software triggered acquisition
#===============================================================================
	def _triggeredImageAcquisition(self, event):
		"""
		Called by wxTimer event ('timerOneShot' as 'timer' binds THIS method
		to same wxTimer event --> is called by these timers)
		 
		SIM: Organizes '_imagingLoopHam' and 'adjustIllumination' 
		to acquire one set of images (9 raw images).
		SIMz: Organizes '_imagingLoopHam' and 'adjustIllumination'. 
				Additionally does z-Scan for every repetition.
		Epi: Does not change illumination for epi-fluorescent imaging.
		EpiZ: Additionally does z-Scan
		"""
#------ Initialization ---------------------------------------------------------		
		
		self.logToFile('imaging in mode: ' + self.imagingSetup['imagingMode'])	
		while self.synchEvents['measuring'].isSet():
			sleep(0.05) # waits until "measuring" is clear
		
		self.synchEvents['measuring'].set()
		self.logToFile('tIA - set measuring')
		
		#Following is only for Orca Output Triggers, not needed for software triggered acquisitionXXXX
		info('entered software triggered acquisition!!!')
		self._prepareNIDAQTasks()
		self.camFluo.setOutputTrigger('READOUTEND', polarity='POSITIVE', delay=0.0, period=0.0001, kind='PROGRAMABLE', preHsyncCount=0, portNum=1)
		self.camFluo.setOutputTrigger('READOUTEND', polarity='NEGATIVE', delay=0.002, period=0.0001, kind='PROGRAMABLE', preHsyncCount=0, portNum=2)
		self.camFluo.setOutputTrigger('READOUTEND', polarity='NEGATIVE', delay=0.005, period=0.0001, kind='PROGRAMABLE', preHsyncCount=0, portNum=3)
			
		# Count down of repetitions and/or z-planes 
		
		if not self.imagingSetup['imagingMode'] == 'SIMz' \
				or self.imagingSetup['imagingMode'] == 'EpiZ': 
			self.imagingSetup['repetitions'] -= 1
		
		# TIRFSIM z-Stacks: not functional yet!!!!!		
		else:
			if self.imagingSetup['zStackPlanes'] == 0 and self.imagingSetup['repetitions'] != 0:
				self.imagingSetup['zStackPlanes'] = self.imagingSetup['zStackPlanesCopy']			
			
			self.imagingSetup['zStackPlanes'] -= 1
			PlaneNum = self.imagingSetup['zStackPlanesCopy'] - \
				self.imagingSetup['zStackPlanes']
			if PlaneNum == 1:
				self.imagingSetup['repetitions'] -= 1
				# Get initial position from objektiv piezo:
				self.initialPos = self.positioner.position
				
		rep = self.imagingSetup['repetitionsCopy'] - \
			  self.imagingSetup['repetitions']
		
		# Do some logging:
		info('rep ' + str(rep))
		self.logToFile('----------------------------------------------')
		self.logToFile('XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX')
		self.logToFile('----------------------------------------------')
		self.logToFile('repetition: ' + str(rep))
		if  self.imagingSetup['imagingMode'] in ['SIMz', 'EpiZ']:
			info('Plane' + str(PlaneNum))
			self.logToFile('plane: ' + str(PlaneNum))
				
		# max values
		self.imagingSetup['tempMaxValues'] = []
		
		# polarization change detection
 		if (rep == 1 and self.imagingSetup['rotPol'] != 'None'):
 		 	self.polDetectionTask.start()
			self.logToFile('polDetectionTask started')
	
		# laserBlue power
		if type(self.imagingSetup['laserPowerBlue']) == type([]):
			self.laserBlue.setPower(self.imagingSetup['laserPowerBlue'][rep-1])
		# ??? warum hier rep-1? Eigentlich muesste nur rep hier stehen!
		#Nicht verstanden was hier gemacht wird. WArum rep notwendig??
				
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
	
		if rep != 1:
			self.imagingSetup['startTimeMeasurement2'] = clock()
			timeBreak = self.imagingSetup['startTimeMeasurement2'] - \
				self.imagingSetup['endTimeMeasurement']
			info('break time ' + str(timeBreak))		
			self.logToFile('break time ' + str(timeBreak))
		
		self.imagingSetup['startTimeMeasurement'] = clock()
		if self.imMode not in ['Epi', 'EpiZ']:
			self.startSynchronisedTasks()

		if self.imagingSetup['imagingMode'] == 'SIM': 
			self._imagingLoopHam()
			
# 		TIRFSIM z-Stacks: not functional yet!!!!!!
		elif self.imagingSetup['imagingMode'] == 'SIMz':
			# move to starting point for the first plane
			if PlaneNum in [0,1]:
				self.positioner.moveRel([self.imagingSetup['zStackStart']], \
									updateGUI = False)
				sleep(0.05) # for movement of objektive piezo since there is no trigger
			#for i in xrange(self.imagingSetup['zStackPlanes']):
			self._imagingLoopHam()
		
			self.positioner.moveRel([self.imagingSetup['zStackStep']], \
										updateGUI = False)
			self.logToFile('Mipos Pos: ' + str(self.positioner.position))
			self.imagingSetup['endTimeMeasurement'] = clock()
			# !!!! Hier Probleme!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!			
			#self._finishImaging()
			sleep(0.04) # for movement of piezo
				#data = self.imagingSetup['imageData']
				#self.imagingSetup['zStackImageData'].append(data)
				#self._finishImaging()
				#self.synchEvents['measuring'].clear()
				
			#self.positioner.moveAbs(initialPos, updateGUI = False)
			#sleep(0.1)

							
#------ log measurement time ---------------------------------------------------
		self.imagingSetup['endTimeMeasurement'] = clock()
		# duration for acquisition of one set of TIRFSIM images
		duration = self.imagingSetup['endTimeMeasurement'] - \
			self.imagingSetup['startTimeMeasurement']
		info('duration ' + str(duration))
		self.logToFile('duration ' + str(duration))
		# time between image sets:
		
		if self.imagingSetup['display'] == True:
			self._updateCameraWindow()		

#------ epi-fluo z-stack -------------------------------------------------------
		if self.imMode == 'EpiZ' and \
			self.imagingSetup['zStackPlanes']>0:

			print self.imagingSetup['zStackPlanes']
			zData, tData = self.acquireEpiFluoZStack(self.imagingSetup[ \
			 'zStackPlanes'], self.imagingSetup['zStackStep'], \
			 startPos = self.positioner.position + \
			 self.imagingSetup['zStackStart'])
			for i in xrange(zData.shape[0]):
				self.imagingSetup['zStackImageData'].append( \
													zData[i], [tData[i]])
				# this copying takes about 10ms for a 3d array of shape 
				# (20,547,509) and dtype N.uint16				

#------ finishing sequence after all images were recorded ---------------------------		
		cam = self.imagingSetup['camera']
		if self.imagingSetup['imagingMode'] == 'SIMz':
				if self.imagingSetup['repetitions'] == 0 and self.imagingSetup['zStackPlanes'] == 0:
					self.positioner.moveAbs(self.initialPos, updateGUI = False)
					if self.imagingSetup['nrOfBackgroundImages'] >= 1:
						self._acquireBackgroundImages( \
								self.imagingSetup['nrOfBackgroundImages'])
					self.synchEvents['measuring'].clear()		
					StartFinishImaging = time.clock()
					self._finishImaging()
					StopFinishImaging = time.clock()
					TimeFinishImaging = StopFinishImaging - StartFinishImaging
					self.logToFile('Time to finish imaging: ' + str(TimeFinishImaging))
				elif self.timer.IsRunning() == False and not \
		 							self.imagingSetup['imagingStopped']:
					self.synchEvents['measuring'].clear()
					# running at max speed
					self.timerOneShot.Start(milliseconds = 1, oneShot = True)
				else:
					self.synchEvents['measuring'].clear() # restarts in 'else' case					
		elif self.imagingSetup['imagingMode'] == 'SIM':
			if self.imagingSetup['repetitions'] == 0:
				# log end of measurement for average frame rate:
				self.imagingSetup['MeasurementEndFrameRate'] = clock()
				if self.imagingSetup['nrOfBackgroundImages'] >= 1:
					self._acquireBackgroundImages( \
						self.imagingSetup['nrOfBackgroundImages'])
				self.synchEvents['measuring'].clear()			
				self._finishImaging()
			elif self.timer.IsRunning() == False and not \
			 							self.imagingSetup['imagingStopped']:
				self.synchEvents['measuring'].clear()
				self.logToFile('clear measuring in timer is not running')
				# running at max speed
				self.timerOneShot.Start(milliseconds = 1, oneShot = True)
			else:
				self.synchEvents['measuring'].clear() # restarts in 'else' case
				self.logToFile('clear measuring in else case')
				
				
#===============================================================================
# linear measurement routine - acquisition timing with hardware triggers
#===============================================================================
	def _ImageAcquisitionHT(self):
		"""
		Based on external triggered image acquisition with Orca Flash Camera.
		Linear script with for loops for repetition, z-stacks etc.
		Timing is given by Orca as master		
		 
		at the moment only SIM implemented
		all other acquisition methods work via software triggering 
		"""
#------ Initialization ---------------------------------------------------------		
		
		cam = self.imagingSetup['camera']
		self.logToFile('imaging in mode: ' + self.imagingSetup['imagingMode'])
		self.logToFile('Hardware triggered acquisition with Orca as master')
		
		#Initialize threads for operations outside the main script
		#till now only for hardware triggers (only input tasks)
		self._prepareNIDAQTasks()
		self.adjustIllumination()
		
		#set Orca output triggers: 
		cam.setOutputTrigger('READOUTEND', polarity='POSITIVE', delay=0.0, period=0.0001, kind='PROGRAMABLE', preHsyncCount=0, portNum=1)
		cam.setOutputTrigger('READOUTEND', polarity='POSITIVE', delay=0.002, period=0.0001, kind='PROGRAMABLE', preHsyncCount=0, portNum=2)
		cam.setOutputTrigger('READOUTEND', polarity='POSITIVE', delay=0.005, period=0.0001, kind='PROGRAMABLE', preHsyncCount=0, portNum=3)
		
		#set Orca to external input trigger:
		self.cam.setTrigger('EXTERNAL')
		
		# Determine intensity difference between illumination directions
		if self.imagingSetup['intCorr'] is True: 
			self._getDirectionIntensity()
		
		# Count down of repetitions and/or z-planes 
		for rep in range(self.imagingSetup['repetitionsCopy']):
			
			# global counter to be used in other functions
			self.imagingSetup['repetitions'] -= 1
			
			for zPlane in range(self.imagingSetup['zStackPlanesCopy']):
						
				if zPlane == 1 & self.imagingSetup['zStackPlanesCopy'] > 1:

					# global counter to be used in other functions
					self.imagingSetup['zStackPlanes'] -= 1

					# Get initial position from objektiv piezo:
					self.initialPos = self.positioner.position
				
					# Do some logging:
					info('rep ' + str(rep))
					self.logToFile('----------------------------------------------')
					self.logToFile('XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX')
					self.logToFile('----------------------------------------------')
					self.logToFile('repetition: ' + str(rep))
					if self.imagingSetup['zStackPlanesCopy'] > 1:
						info('Plane' + str(zPlane))
						self.logToFile('plane: ' + str(zPlane))
				
				# max values
				self.imagingSetup['tempMaxValues'] = []
		
				# polarization change detection
 				if (rep == 1 and self.imagingSetup['rotPol'] != 'None'):
 		 	 		self.polDetectionTask.start()
			 		self.logToFile('polDetectionTask started')
			 		
			 	# laserBlue power
			 	# goal: adjust laserPower to compensate for bleaching
				if type(self.imagingSetup['laserPower']) == type([]):
					self.laserBlue.setPower(self.imagingSetup['laserPower'][rep-1])
				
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
	  	  	
				self.synchEvents['PSMEnd'].wait()
		
				self.imagingSetup['startTimeMeasurement'] = clock()
				
				# first mirror adjustments:
				if rep == 0:
					self.startSynchronisedTasks()
				
				# if z-Stacks acquired move objective piezo:
				if self.imagingSetup['zStackPlanes'] > 0:
					self.positioner.moveRel([self.imagingSetup['zStackStep']], \
										updateGUI = False)
					self.logToFile('Mipos Pos: ' + str(self.positioner.position))
				self.imagingSetup['endTimeMeasurement'] = clock()
				
				# triggered measurement routines
				self.imagingLoopHT()	
				self.synchEvent['imLoopEnd'].wait
				
				# XXXXhere possibly adjustillumination thread has to be closed??!?!
				self.startSynchronisedTasks()
				
						

							
				#------ log measurement time ---------------------------------------------------
				self.imagingSetup['endTimeMeasurement'] = clock()
				# duration for acquisition of one set of TIRFSIM images
				duration = self.imagingSetup['endTimeMeasurement'] - \
					self.imagingSetup['startTimeMeasurement']
				info('duration ' + str(duration))
				self.logToFile('duration ' + str(duration))
				# time between image sets:
		
		
		
		
		if self.imagingSetup['display'] == True:
			self._updateCameraWindow()		

#------ epi-fluo z-stack -------------------------------------------------------
		if self.imMode == 'EpiZ' and \
			self.imagingSetup['zStackPlanes']>0:

			print self.imagingSetup['zStackPlanes']
			zData, tData = self.acquireEpiFluoZStack(self.imagingSetup[ \
			 'zStackPlanes'], self.imagingSetup['zStackStep'], \
			 startPos = self.positioner.position + \
			 self.imagingSetup['zStackStart'])
			for i in xrange(zData.shape[0]):
				self.imagingSetup['zStackImageData'].append( \
													zData[i], [tData[i]])
				# this copying takes about 10ms for a 3d array of shape 
				# (20,547,509) and dtype N.uint16				

#------ finishing sequence after all images were recorded ---------------------------		
		cam = self.imagingSetup['camera']
		if self.imagingSetup['imagingMode'] == 'SIMz':
				if self.imagingSetup['repetitions'] == 0 and self.imagingSetup['zStackPlanes'] == 0:
					self.positioner.moveAbs(self.initialPos, updateGUI = False)
					if self.imagingSetup['nrOfBackgroundImages'] >= 1:
						self._acquireBackgroundImages( \
								self.imagingSetup['nrOfBackgroundImages'])
					self.synchEvents['measuring'].clear()		
					StartFinishImaging = time.clock()
					self._finishImaging()
					StopFinishImaging = time.clock()
					TimeFinishImaging = StopFinishImaging - StartFinishImaging
					self.logToFile('Time to finish imaging: ' + str(TimeFinishImaging))
				elif self.timer.IsRunning() == False and not \
		 							self.imagingSetup['imagingStopped']:
					self.synchEvents['measuring'].clear()
					# running at max speed
					self.timerOneShot.Start(milliseconds = 1, oneShot = True)
				else:
					self.synchEvents['measuring'].clear() # restarts in 'else' case					
		elif self.imagingSetup['imagingMode'] == 'SIM':
			if self.imagingSetup['repetitions'] == 0:
				# log end of measurement for average frame rate:
				self.imagingSetup['MeasurementEndFrameRate'] = clock()
				if self.imagingSetup['nrOfBackgroundImages'] >= 1:
					self._acquireBackgroundImages( \
						self.imagingSetup['nrOfBackgroundImages'])
				self.synchEvents['measuring'].clear()			
				self._finishImaging()
			elif self.timer.IsRunning() == False and not \
			 							self.imagingSetup['imagingStopped']:
				self.synchEvents['measuring'].clear()
				self.logToFile('clear measuring in timer is not running')
				# running at max speed
				self.timerOneShot.Start(milliseconds = 1, oneShot = True)
			else:
				self.synchEvents['measuring'].clear() # restarts in 'else' case
				self.logToFile('clear measuring in else case')				
				

	def _imagingLoopHT(self):
		"""
		Called by _HDImageAcquisition(). Triggering via hardware. Camera acts as master.
		Acquire and process frames from used camera. 
		Runs in main thread (different to 'adjustIllumination')
		
		- cam = self.imagingSetup['camera'] uses Hammamatsu Orca Flash (--> Orca.py)
		- start LaserBlue
		- Exposure finished --> 'firetriggered.set()' --> move hardware
		"""
		cam = self.imagingSetup['camera']

		for index in xrange(len(self.imagingSetup['illPositionsCopy'])):		
		# Start hardware triggered image acquisition via NidaqOutputTrigger start:
		# Aufpassen, dass auch wieder beeindet wird!
			self.logToFile('iLH - Start of _imagingLoopHam: rep ' + str(index))
			self.logToFile('----------------------------------------------')
			
#---------- wait for mirrors -----------------------------------------------------
			if index!=0 & self.imagingSetup['repetitionsCopy']-\
				 	self.imagingSetup['repetitions'] != 1:
				if (index+1)%3 == 0:
					#wait for scan mirror (5ms)
					self.synchEvents['SMEnd'].wait()
				else:
					#wait for psm (2ms)
					self.synchEvents['PSMEnd'].wait()
						
			
#---------- start laserBlue ------------------------------------------------------
			#adjust laser intensity depending on illumination direction:
			if type(self.imagingSetup['intCorr']) == type([]) & index%3 == 0:
				self.laserBlue.setPower(self.imagingSetup['laserPower']*self.imagingSetup['inCorr'][index/3])

			self.laserBlue.setState('on')	
			
#---------- initialize hardware triggered acquisition ----------------------------					
			if self.imagingSetup['triggerMode'] == 'HT_v2':
				self.camOutputTriggerTask.start()
#---------- wait for camera acquisition --------------------------------------------
				self.synchEvents['acqEnd'].set()
			else:
				cam.acquireFrame()
				cam.checkAcquisitionReady()
				self.synchEvents['acqEnd'].set()
			
			if self.imagingSetup['rotPol'] != 'None':
				self.synchEvents['polarisationTurned'].wait()
				self.synchEvents['polarisationTurned'].clear()
		
			# if last acquisition in loop, tell main loop to move on to next repetition:
			if (index+1) == xrange(len(self.imagingSetup['illPositionsCopy'])):
				self.synchEvents['imLoopEnd'].set
			
#---------- get data from camera to file--------------------------------------------
			data = cam.getData()
			self.synchEvents['acqEnd'].clear()
			timePoint = [clock()]
			self.imagingSetup['imageData'].append(data, timePoint)
			self.imagingSetup['tempMaxValues'].append(data.max())


	
	def _imagingLoopHam(self):
		"""
		Called by _triggeredImageAcquisition(). Acquire and process frames from
		used camera. Runs in main thread (different to 'adjustIllumination')
		
		- cam = self.imagingSetup['camera'] uses Hammamatsu (--> DCAMCamera.py)
		- start LaserBlue
		- Exposure finished --> 'firetriggered.set()' --> move hardware
		"""
		cam = self.imagingSetup['camera']

		for index in xrange(len(self.imagingSetup['illPositionsCopy'])):
			self.logToFile('iLH - Start of _imagingLoopHam: rep ' + str(index))
			self.logToFile('----------------------------------------------')
			# ACHTUNG: Pol und Spiegel bewegen sich hier nacheinander! Nicht optimal!
			MirrorMoveStart = time.clock()
					
			self.synchEvents['mirrorsMoved'].wait()
			self.synchEvents['mirrorsMoved'].clear()
			MirrorMoveEnd = time.clock()			
			if self.imagingSetup['rotPol'] != 'None':
				self.synchEvents['polarisationTurned'].wait()
				self.synchEvents['polarisationTurned'].clear()
				PolRotateEnd = time.clock()
			
			MirrorMoveWait = MirrorMoveEnd - MirrorMoveStart
			if self.imagingSetup['rotPol'] != 'None':
				PolMoveTime = PolRotateEnd - MirrorMoveEnd
				self.logToFile('Time for polRotator adjustment: ' + str(PolMoveTime) + 's')
			
			self.logToFile('Camera waits for mirros : ' + str(MirrorMoveWait) + 's')
			

#---------- start laserBlue ------------------------------------------------------
			#adjust laser intensity depending on illumination direction:
			if type(self.imagingSetup['intCorr']) == type(N.array([])) and index%3 == 0:
				if self.imagingSetup['laserColor'] == 'blue':
					self.laserBlue.setPower(self.imagingSetup['laserPowerBlue']*self.imagingSetup['intCorr'][index/3])
				elif self.imagingSetup['laserColor'] == 'yellow':
					self.laserYellow.setPower(self.imagingSetup['laserPowerYellow']*self.imagingSetup['intCorr'][index/3])
				else:
					info('Intensity correction not implemented for dual color')
				break    

			self.laserBlue.setState('on')
			self.logToFile('iLH - laserBlue on')
#---------- start recording with cam object ------------------------------------
			
			beforeAcquisition=time.clock()
			
			cam.acquireFrame()
			self.logToFile('iLH - acquire frame')

#---------- firetriggered.set()--> 'adjustIllumination()' ----------------------			
			cam.checkAcquisitionReady()
			self.synchEvents['firetriggered'].set()
			
			acquisitionEnded=time.clock()
			acquisitionTime = acquisitionEnded - beforeAcquisition
			self.logToFile('Time for acquisition: ' + str(acquisitionTime) + 's')
			
#---------- save camera data to file -------------------------------------------
			timePoint = [clock()]
			data = cam.getData()
			self.logToFile('iLH - transfer data')
			
			self.imagingSetup['imageData'].append(data, timePoint)
			self.imagingSetup['tempMaxValues'].append(data.max())
	
#----------Check for Hardware Triggers from Camera------------------------------	
	


				
		
	def _prepareNIDAQTasks(self):
		"""
		function to create the input and output tasks for camera triggering 
		"""
	
		#create output task  (provisional solution at the moment: use of existing 
		#functions like adjust illumination etc.)
		#XXXXXXXXXXXXX Not implemented, change parameters!)
		#self.mp.sampleNoMaxOut = 2*self.mp.tExp*self.mp.sampleRateOut;
		#channels = [self.galvoPos.settings.channels[0], self.camFluo.settings.channels[0]]
		#channelRanges = N.array([[-10,10],[-10,10]])
		
		#self.mp.anaOut = NIDAQmx.NIDAQmxOutputTask("anaOut", 1, channels, channelRanges, \
		#	self.mp.sampleRateOut,self.mp.sampleNoMaxOut, finite=True, scopeWindow = None)
		
		#generate NidaqTasks for hardware triggers 
		if self.imagingSetup['triggerMode'] == 'HT_v2':
			self.camOutputTriggerTask = NIDAQmx.NIDAQmxDigitalOutputTask( \
						'camOutputTriggerTask', 1, 0, [0])   #XXX Lines not implemented
			self.camOutputTriggerTask.setTiming(1000000, 1000, 'finite', '20MHzTimebase') #possible problems with clock!!!
																# Has clock to be set somewhere else??
	
		#Starten des Triggerns der Poldrehung
		if self.imagingSetup['rotPol'] != 'None':
			self.polDetectionTask = NIDAQmx.NIDAQmxDigitalInputTask('polDetectionTask', 1, \
													0, [7])
			self.polDetectionTask.registerSignalEvent(1, self.polDetectionFunction)
			
			self.polDetectionTask.start()
		
		#XXXXXXXXX adjust lines!!! Idea: one task for all inputs! How can this be triggered?
		#Start of trigger indicating end of acquisition with camera
		self.acqEndDetectionTask = NIDAQmx.NIDAQmxDigitalInputTask('acqEndDetectionTask', 1, \
													0, [0])
		self.acqEndDetectionTask.registerSignalEvent(1, self.acqEndDetectionFunction)
		
		self.acqEndDetectionTask.start()
		
		#Start of Trigger indicating the end of phase shifter (PSM) movement
		self.PSMEndDetectionTask = NIDAQmx.NIDAQmxDigitalInputTask('PSMEndDetectionTask', 1, \
													0, [2])
		self.PSMEndDetectionTask.registerSignalEvent(1, self.PSMEndDetectionFunction)
		
		self.PSMEndDetectionTask.start()
		
		#Start of Trigger indicating the end of scan mirror (SM) movement
		self.SMEndDetectionTask = NIDAQmx.NIDAQmxDigitalInputTask('SMEndDetectionTask', 1, \
													0, [3])
		self.SMEndDetectionTask.registerSignalEvent(1, self.SMEndDetectionFunction)
		
		#self.SMEndDetectionTask.start()

		
	#XXXXXXXXXXXXXXXXXXXXXXXXX not implemented yet!
	def _killNIDAQTasks(self):
		#kill opened NIDAQ tasks:
		if self.imagingSetup['rotPol'] != 'None':
			self.polDetectionTask.stop()
		self.acqEndDetectionTask.stop() 
		self.PSMEndDetectionTask.stop()
		self.SMEndDetectionTask.stop()  
		if self.imagingSetup['triggerMode'] == 'HT_v2':
			self.camOutputTriggerTask.stop()
	
#----------measurement routine----------------------------------------------------	
	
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

		self.logToFile('sS - startSynchronisedTasks - adjustIlluminationThread started')


		
	def adjustIllumination(self):
		"""
		Preliminary hardware control commands for next exposure step. 
		(former 'displayHoloAndAdjustPolHam(self):')
		
		- triggerMode (string): hardware triggered "HT" or
			software triggered "ST" 
		- wait for 'firetriggered' flag to be set (only of software triggered)
		- switch off laserBlue after each image acquisition
		- send out movement commands for next image recording
		--> Half-wave plate, Scan Mirror, Piezo phase shifter
		"""
	
		for index in xrange(len(self.imagingSetup['illPositionsCopy'])):		
			
			self.adjustIlluminationThread
			
#---------- assign 'nextillPosition' --> equals list with 4 items --------------
#---------- ['illpositions'].pop(0) removes first item of this list ------------ 
			self.nextIllPosition = self.imagingSetup['illPositions'].pop(0)
			
			if index > 0 & self.imagingSetup['repetitionsCopy']-\
				 	self.imagingSetup['repetitions'] == 1:
				# sleep before first image acquisition for mirror movement
				sleep(10)
			#---------------check whether exposure has been finished ------------------------
#---------------image processing by camera is still running ---------------------
			elif self.imagingSetup['triggerMode'] == "ST":
				self.synchEvents['firetriggered'].wait()
				self.synchEvents['firetriggered'].clear()
			else:
				self.synchEvents['acqEnd'].wait()
				
			self.logToFile('---------Beginn adjustIllumination-----------')
			self.laserBlue.setState('off')
			self.logToFile('aI - laser off')

#---------- mechanically move all mirrors simultaneously -----------------------		
			self.positionMirrors(self.nextIllPosition[0:3])
			
#---------- mechanically rotate half-wave plate --------------------------------
			if self.imagingSetup['rotPol'] != 'None':
				self.adjustPolarisation(self.nextIllPosition[-1])
				self.logToFile('aI - NextIllPosition - [-1]' + str(self.nextIllPosition[-1]))
				self.logToFile('aI - called adjustPolarisation function')

#---------- 'illPositions' completed --> 9 images recorded --> last step -------
#---------- only needed for software triggerin
			if len(self.imagingSetup['illPositions']) == 0:
				if self.imagingSetup['triggerMode'] == "ST":
					self.synchEvents['firetriggered'].wait()
					self.synchEvents['firetriggered'].clear()

					self.laserBlue.setState('off')
					self.logToFile('laserBlue off')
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
#------ Software sleep for software triggered acquisition ------------------------------------
		if self.imagingSetup['triggerMode'] == "ST":
			if (len(self.imagingSetup['illPositions'])+1)%3==0:
				sleep(0.005)
				self.logToFile('sleep 5ms')
			else:
				sleep(0.002)
				self.logToFile('sleep 2ms')
			self.synchEvents['mirrorsMoved'].set()
		self.logToFile('---------Ende adjustIllumination-----------')		
		
	def positionSM(self, direction=30, SMVoltage = 10):
		# calculated for center at 5V and range of 10Volts
		xPos = 0.5*(cos(direction*pi/180)*SMVoltage+10)
		yPos = 0.5*(sin(direction*pi/180)*SMVoltage+10)
		self.scanMirror.moveAbs([xPos,yPos], updateGUI = False)
		
	def positionPSM(self, distance):
		zPos = distance
		self.phaseShifter.moveAbs([zPos], updateGUI = False)
	
	def approach_Points(self, frequency = 25, center = \
					[0,0], clockwise = False):
		self.scanMirror.moveAbs([0,0])
	
		for x in range(100):
			self.scanMirror.moveAbs([-0.0028,0])
			sleep(1)
			self.scanMirror.moveAbs([+0.0028,0])
			sleep(1)

			
	def driveCircle(self, SMVoltage = 10, frequency = 25, center = \
					[5,5], clockwise = False):
		self.scanMirror.moveAbs([0,0])
		"""radius in meter """
		if not self.scanMirror.waveFormOutputActive:
			trajectory = generateEllipse(center, SMVoltage, SMVoltage, 2*N.pi, \
							frequency, self.scanMirror.sampleRate, 0)
			self.scanMirror.outputWave(trajectory)		
	
	def stopdriveCircle(self):
		self.scanMirror.moveAbs([0,0])
		
	def MoveToPoints(self, PntsArray=N.array([[ 0.0028,  0. ], [-0.0014, -0.0014], [ 0. ,  0. ]]), frequency = 10):
	
		"""
		Script is not validated yet, check correct positions first before use!
	
		@PntsArray: Numpy array containing the points to which the scan
			mirror moves. The array has the following shape:
			(Number of Points x 3). The first dimension is the 
			x direction, the second is y. The third is empty. 
			Check out the example below (uncommented).
		"""

#	N.array([[ 0.0028,  0.    ],   x-direction
#	    [-0.0014, -0.0014],     y-direction
#      [ 0.    ,  0.    ]])
	
		#frequency = 10
		#PntsArray=N.array([[ 0.0028,  0. ], [-0.0014, -0.0014], [ 0. ,  0. ]])
		NumPnts = PntsArray.ndim
	
		freqPerPoints = frequency/NumPnts
	
		PntsWave=Wave.Wave(PntsArray, ['x', 'y', 'I'], [0], \
							[freqPerPoints], ['t'], copy = False)
	
		self.scanMirror.outputWave(PntsWave)
				
	def adjustPolarisation(self, direction):
		"""
		Adjust the Polarization using a half-wave plate. 
		
		@param direction: direction of incidence 
		@type direction: float
		"""
		self.logToFile('XX - entered adjustPolarisation function')
		#position = direction/2.
		position = direction
		# lambda/2 Rotation wird momentan noch manuell eingeben.
		# Automatische BErechnung noch nicht implementiert!
		self.logToFile('XX - adjustPolarisation - position:' + str(position))
		if self.imagingSetup['rotPol'] == 'P':
			position += 45
		if N.round(self.polRotator.position[0]) != position:
			self.logToFile('XX - adjustPolarisation function: ready to moveAbs')
			self.polRotator.moveAbs([position], updateGUI = False)
			self.logToFile('XX - adjustPolarisation function: completed to moveAbs')
			self.logToFile('start turning polarisation to: ' + \
						   '{0:.1f}'.format(position))
		else:
			self.synchEvents['polarisationTurned'].set()
			
#===========================================================================
# generateIllPositions: former 'generateSIMHolograms'
# illPositions = self.generateIllPositions(TIRFangle, 3, 3, rotPol)
#===========================================================================
	def generateIllPositions(self, SMVoltage, startAngle, nrDirections, nrPhases, nrPeriods, rotStart, illuWaveLength):
		"""
		Generates list with sublists of 4 parameters needed for each image 
		recording.
		
		- xSM, ySM in Back Focal Plane for SM movement, returned in m.
		- phase 1,2,3 for PiezoPhaseShifter movement, returned in m
		- angle of rotation for half-wave plate, returned in deg
		
		@param angle: incidence angle (standard set to 68) 
		@type angle: float

		"""
		illPositions = []
		"f_objektiv = 2 mm"
		"refractive index medium (oil) = 1.52"
		#R_BFP = 2.e-3 * 1.52 * N.sin(N.deg2rad(angle))
		for i in xrange(nrDirections):
			direction = startAngle+360/nrDirections*i # direction in degrees
			xSM = 0.5*(N.cos(direction*pi/180)*SMVoltage+10)
			ySM = 0.5*(N.sin(direction*pi/180)*SMVoltage+10)
			if i==0:
				rotAngle = rotStart
				info('lambda/2 angle: '+ str(rotAngle))
			if i==1:
				rotAngle = rotStart + 60
				info('lambda/2 angle: '+ str(rotAngle))
			if i==2:
				rotAngle = rotStart + 30
				info('lambda/2 angle: '+ str(rotAngle))
			for j in xrange(nrPeriods*nrPhases):
				phase = j*illuWaveLength/nrPhases
				illPositions.append([xSM, ySM, phase, rotAngle])
		return illPositions
		
		
	def _acquireBackgroundImages(self, number):
		info('acquiring background images')
		self.logToFile('start - acquisition of background images')
		
		self.laserBlue.setState('off')
		
		cam = self.imagingSetup['camera']
		for index in xrange(number):
			cam.acquireFrame()
			cam.checkAcquisitionReady(timeout = 10000)	
			self.logToFile('background images - acquisition ready checked')
			self.imagingSetup['imageData'].append(cam.getData())
		
		self.logToFile('end - acquisition of background images')
	
	
	def _getDirectionIntensity(self):
		'''
		Takes an image of every illumination direction
		Determines the mean intensity for every direction
		Calculates and returns relative difference between intensities
		Return value is vector with 1 for strongest illumination direction
		Acquisition is not triggered, only software sleep used
		'''
		
		cam = self.imagingSetup['camera']
		image = dict()
		mode = self.imagingSetup['intCorrMode']
		
		# acquire an image for every illumination direction
		# illumination positions where only phase shifter position is different are not used.
		for index in xrange(len(self.imagingSetup['illPositionsCopy'])):
			self.nextIllPosition = self.imagingSetup['illPositions'].pop(0)
			if index%3 == 0:
				self.laserBlue.setState('on')
				self.positionMirrors(self.nextIllPosition[0:3])
				
				# allow time to move mirrors
				sleep(0.02)
				
				cam.acquireFrame()
					
				cam.checkAcquisitionReady(timeout = 1000)
				
				self.laserBlue.setState('off')
				
				image[index/3] = cam.getData()
				
		# analyse acquired images for intensity differences:	
		refInt=N.array([], dtype=float)
		meanInt=([])
		for i in range(3):
			if mode == 'mean':
				refInt = N.append(refInt, N.mean(image[i]))
			elif mode == 'max':
				refInt = N.append(refInt, N.max(image[i]))
			else:
				info('Correction mode not implemented!!!')
				break
			
		# get intensity distribution with lowest value set to 1:    
		info('Intensity values of images: ' + str(refInt))
		intDistribution = 1/(refInt/N.max(refInt))
		info('Intensity distribution of images: ' + str(intDistribution))

		# Devide through hightest value to normalize:
		self.imagingSetup['intCorr'] = intDistribution/max(intDistribution)
		info('Intensity correction of images: ' + str(self.imagingSetup['intCorr']))
	
	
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
			self.laserBlue.setState('on')
			cam.acquireFrame()
			timePoint = [clock()]
			cam.checkExposureReady()
			self.laserBlue.setState('off')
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
		
	def saveSTIRFdataAsTIFF(self, filename, measurementFolder, BGRNDsub = None):
		"""The images are saved as TIFs in extra folders named 
		'image sequence #'. Nine images that belong together are saved in each 
		of these folders. They are named 'beads_000' ... 'beads_008' and are 
		used for the reconstruction algorithm from R. Heintzmann in Matlab. 
		
		@param filename: name (without suffix) of the hdf5-file which should be 
						 converted to tiffs
		@type filename: string
		@type measurement folder: string
		@BGRNDsub: string - does automatic background subtraction"""
		
		os.chdir(measurementFolder)
		
		dataFile = HDF5ImageStack.openHDF5ImageStack(filename, 'r+')
		
		for item in ['nrOfBackgroundImages', 'repetitions']:
			assert item in dataFile.metaData.keys()
		
		if dataFile.metaData['nrOfBackgroundImages'] > 0:
			avgDarkImage3D = dataFile.imageArray.read(-1)
			avgDarkImage = avgDarkImage3D.reshape(avgDarkImage3D.shape[1], avgDarkImage3D.shape[2])
		
		for reps in xrange(dataFile.metaData['repetitions']):
		#	folderName = 'image sequence ' + str(reps + 1)
		#	os.mkdir(folderName)
		#	os.chdir(folderName)
		#	Utilities.store(self.psf, 'psf', 'TIFF', True)
			if dataFile.metaData['nrOfBackgroundImages'] > 0:	
				Utilities.store(avgDarkImage, 'beads_Dark', format = 'TIFF')
			images = dataFile.imageArray.read(reps*dataFile.metaData['nrOfImages'], \
				(reps+1)*dataFile.metaData['nrOfImages'])
			
			if BGRNDsub is not None:
				imagesInt = images.astype('int16')
			
			for index in xrange(dataFile.metaData['nrOfImages']):
				name = 'beads_00' + str(index)
				
				if BGRNDsub == None:
					image = images[index]
					self.logToFile('images saved WITHOUT background subtraction')
					
				if BGRNDsub is not None:
					image = imagesInt[index]
					self.logToFile('images saved WITH background subtraction')
					
				# removing outliers
				threshold = N.round((image.max() - image.mean())/2)
				image = ImageProcessing.removeOutliers(image, 3, threshold, 'hot')
				
				if BGRNDsub == None:
					Utilities.store(image, name, format = 'TIFF')

				if BGRNDsub is not None:
					imageSub =image - avgDarkImage
					imageSub[imageSub<0]=0
					Utilities.store(imageSub, name, format = 'TIFF')			
				
				
			os.chdir('..')
		dataFile.close()
		os.chdir('E:\\Julian\\01_DATA')
		print 'done'
		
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
		
		# *** finishing the hdf5-file 
		data = self.imagingSetup['imageData']
		info('start finishImaging')

		# saving only one averaged background image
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
			repetitions = self.imagingSetup['TIRFimages'] 
		else:
			repetitions = self.imagingSetup['repetitionsCopy']
		if repetitions > 1:	
			self.imagingSetup['frameDuration'] = (repetitions) / \
					(self.imagingSetup['MeasurementEndFrameRate'] - \
					self.imagingSetup['MeasurementStartFrameRate'])
			data.setMetaData('dx', N.array([self.imagingSetup['frameDuration'], \
			cam.magnification[0] * 1.e6, cam.magnification[1] * 1.e6], \
			dtype = N.float32))
		# second: element_size_um is used by the Ronneberger group (imageJ HDF5 plug-in)
			data.setMetaData('element_size_um', N.array([self.imagingSetup['frameDuration'], \
			cam.magnification[0] * 1.e6, cam.magnification[1] * 1.e6], \
			dtype = N.float32))
			data.setMetaData('first_dimension','t')
#------ log 'key' values if used (--> if present as item) ----------------------
		keys = ['nrOfBackgroundImages', 'refocus', \
				'piezoPositions', 'cameraRegion', 'repBreakTime', \
				'nrOfImages', 'laserPowerBlue', 'laserPowerYellow', 'exposureTime', \
				'comment', 'zStackStart', 'zStackPlanes', 'zStackStep', 'nrPhases']
		for item in keys:
			data.setMetaData(item, self.imagingSetup[item])
# change: add info about mirrors... not so important
#		data.setMetaData('polarisation', self.imagingSetup['rotPol'])
		data.setMetaData('repetitions', self.imagingSetup['repetitionsCopy'])
		duration = self.imagingSetup['endTimeMeasurement'] - \
				   self.imagingSetup['startTimeMeasurement']
		data.setMetaData('duration_image_acquisition', duration)
		
#		offset = data.timeArray[0]
#		for i in xrange(data.timeArray.shape[0]):
#			data.timeArray[i] -= offset
#		if self.imagingSetup['zStackPlanes'] > 0 and self.imMode != 'SIMz':
#			zData = self.imagingSetup['zStackImageData']
#			for i in xrange(zData.timeArray.shape[0]):
#				zData.timeArray[i] -= offset
		
		self._finishImagingEssentials() # closes the hdf5-image-stack
		
		# saving data
		info('Processing and saving data ...')
		info('imMode in finishImaging: ' + str(self.imMode))

		self.logMeasurementData()
		Utilities.store(self.psf, 'psf', force = True)

		if self.imagingSetup['saveAsTiff'] == True:
				info('saving Data as TIFF without BGRNDsub')
				self.saveSTIRFdataAsTIFF('imageData', self.measurementDirectory, BGRNDsub = None)
		os.chdir('..')
		
		self.imMode = None
		info('end imaging')
			
	def _finishImagingEssentials(self):
		"""Do all the essential things for a proper termination of the
		image acquisition without saving the data.
		
			- display single spot  """
		
		#cam = self.imagingSetup['camera']
		#info(cam.getStatus())
		#cam.abortCurrentAcquisition()
		#info(cam.getStatus())
		#cam.startAcquisition()
		#cam.acquisitionReadyEvent.set()
#		cam.checkAcquisitionReady(timeout=1000)
		#cam.waitForAcquisition
		#sleep(1)
		#info(cam.getStatus())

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
		
		if self.imagingSetup['rotPol'] != 'None':
			self.polDetectionTask.stop()
			self.polRotator.moveAbs([0])	
		self.laserBlue.setState('off')
		self.laserBlue.setPower(self.imagingSetup['initialStates']['laserPowerBlue'])
		self.laserYellow.setPower(self.imagingSetup['initialStates']['laserPowerYellow'])
# change: set a certain mirror position... not so important
		
		# changing back camera AOI and expTime
		expTime = self.imagingSetup['initialStates']['expTime']
#		aoi = self.imagingSetup['CameraRegion']
#		self.imagingSetup['camera'].setParams(expTime = expTime, \
#		 region = aoi, binning = N.array([1, 1]), \
#		 sequentialMode = True)
		if self.imagingSetup['display'] == True:
			self._adjustCameraWindow()
			
		# switching on the camera managers
		
		# this is only a workaround to avoid the following error:
		#  Orca Flash info:0x80000106: dcamdig.dll: Process Timeout!
		cam = self.imagingSetup['camera']
		cam.close()
		cam.open()
		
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
		logFile.write(self.imagingSetup['imagingMode'])
		# camera used
		logFile.write('\r\n\r\nCamera:\r\n')
		logFile.write(str(self.imagingSetup['camera']))
		# laserBlue power
		logFile.write('\r\n\r\nLaser power (mW):\r\n')
		if type(self.imagingSetup['laserPowerBlue']) == type([]):
			for power in self.imagingSetup['laserPowerBlue']:
				logFile.write('{0:.2f}'.format(power*1000) + ', ')
		else:
			logFile.write(str(self.imagingSetup['laserPowerBlue']*1000))
			logFile.write(str(self.imagingSetup['laserPowerYellow']*1000))
		# polarisation
#		logFile.write('\r\n\r\nPolarisation:\r\n')
#		logFile.write(str(self.imagingSetup['rotPol']))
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
		# average frame rate
		logFile.write('\r\n\r\nAverage frame rate (Hz): \r\n')
		if self.imagingSetup['repetitionsCopy']>1:
			logFile.write(str(self.imagingSetup['frameDuration']))
		else:
			logFile.write('n.a.')
		# camera gain (if Hamamatsu)
#		if self.imagingSetup['camera'] == self.camera:
#			logFile.write('\r\n\r\nCamera gain:\r\n')
#			logFile.write(str(self.camera.getExtendedIDFeatureParam('gain')))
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
	#		for i in xrange(self.imagingSetup['repetitionsCopy']):
	#			logFile.write('{0:.4f}'.format(float(timeline[i*length])) + '\r\n')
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


	def logToFile(self, logText):
		# creates 'Log File.txt'; logs logText to this file
		filename = 'Log File'
		os.chdir(self.measurementDirectory)
		try: 
			logFile = open(filename+'.txt', 'a')
		except:
			logFile = open(filename+'.txt', 'w')
		logFile.write(logText + '\n')
		logFile.close
	
	
	def calculateLaserPower(self, minPower, maxPower, tau, nr):
		"""Calculates the laserBlue powers for a time series. 
		As bleaching appears exponentially the following approximation is used:
		laserpower = Max - (Max-Min) * exp(-tau * index)
		
		@param minPower: laserBlue power for first image in Watt
		@type minPower: float
		
		@param maxPower: max laserBlue power to approach asymptotically in Watt
		@type maxPower: float
		
		@param tau: exp. constant (values of 0.1 - 0.5 could be a OK)
		@tpye tau: float
		
		@param nr: nr of values to calculate
		@type nr: integer 
		
		@param return: returns a list of laserBlue power values of length 'nr'
		@type return: list """
		powers = []
		for i in xrange(nr):
			power = maxPower - (maxPower - minPower) * N.exp(-tau * i)
			powers.append(power)
		return powers
	
	#===========================================================================
	def startProsilicaCamera(self, expTime = 8.5e-3, aoi = None, \
	 	binning = (1,1), flipped = (False, False), sequentialMode = False, \
	 	posWindow = (0,-25), posControlWindow = (2145,480)):
	 	"""Starts an additional Prosilica GigE GC1350M camera with corresponding
	# 	camera window, camera manager and camera control window.
	# 	
	# 	Idially, a script should be called here and the arguments passed to the 
	# 	script. This implementation will follow.
	# 	
	# 	Use of 'aoi' not yet implemented!"""
	# 	
	 	from MicroscopyPython.Cameras.ProsilicaGigE import ProsilicaGigE
	 	from MicroscopyPython.Displays.VTKWindows import VTK2dWindow
	 	from MicroscopyPython.HardwareManagers.CameraManagers import \
	 															  CameraManager
	 	from MicroscopyPython.wxGlade import CameraControlWindow
	 	
	 	self.camP = ProsilicaGigE(Settings.Cameras.ProsilicaGigE.LabB2, \
	 				expTime, [0,1023,0,1359], binning, flipped, sequentialMode)
	 	self.camP.open()
	 	
	 	self.cameraWindowProsilica = VTK2dWindow(pos = posWindow, size = \
	 				(600,500), title = 'ProsilicaGigE-Cam', statusBar = True)
	 				
	 	self.cmP = CameraManager(self.camP, [self.cameraWindowProsilica], \
	 							 displayManager = None)
	 	self.cmP.start()
	 	
	 	self.cameraControlWindowProsilica = CameraControlWindow(self.cmP, \
	 				pos = posControlWindow, title = 'ProsilicaGigE-Cam Control')
	 	
	 	M.getShell().todoOnClose.extend([ \
	 		lambda: self.cmP.setState('stop'), \
	 		self.camP.close, self.cameraWindowProsilica.Close])
	 	
	 	# measurement region
	 	regionPros = settings.measurementRegionPros
	 	region = Wave.generateWaveStartStop(regionPros[0], \
	 		regionPros[1], regionPros[2], iterationMode = 'straight')
	 	self.cmP.addRegion(region, 'measurement region 1')
	 
	def stopProsilicaCamera(self):
	 	"""Stops the Prosilica camera and closes all corresponding windows."""
	 	
	 	# removing 'lambda: self.cmP.setState('stop')' from todoOnClose-list 
	 	# doesn't work
	 	for item in [self.camP.close, self.cameraWindowProsilica.Close]:
	 		M.getShell().todoOnClose.remove(item)
	 	self.cmP.setState('stop')
	 	self.camP.close()
	 	self.cameraControlWindowProsilica.Close()
	 	self.cameraWindowProsilica.Close()	
	#===========================================================================
		
# change		
	def loadSettings(self, settings, psfName):
		"""Loads some default settings like psf and regions (soon).... """
		
		# psf
		self.psf = Utilities.load(psfName)
		self.region =  N.load(settings.measurementRegionOrca)
		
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
		
		if self.cmP.state == 'on':
			self.cmP.setState('off')
			wasOn = True
		else:
			wasOn = False
		info('calibrating focus-system around current position')
		params = self.focusParams
		
		
		if N.round(self.camP.expTime, 4) != N.round(params['refocusExpTime'],4):
			self.camP.setParams(params['refocusExpTime'], self.camP.aoi, \
				self.camP.binning, self.camP.sequentialMode)
		initialLaserPower = self.laserBlue.power
		self.laserBlue.setPower(params['refocusLaserPower'])
		self.laserBlue.setState('on')
		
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
		self.laserBlue.setState('off')
		self.laserBlue.setPower(initialLaserPower)
			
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
		
		if self.cmP.state == 'on':
			self.cmP.setState('off')
			wasOn = True
		else:
			wasOn = False
		params = self.focusParams
		
		# initial values
		initialPositionPol = self.polRotator.position
		initialHolo = self.hologramController.activeHologramName
		initialLaserPower = self.laserBlue.power
		
		self.setFocusHardware(params['refocusExpTime'], 'on', \
			params['refocusLaserPower'], False)
		
		self.camP.acquireFrame()
		self.camP.waitForAcquisition()
		self.laserBlue.setState('off')
		params['_focusReferenceValue'] = \
			params['feedbackFunction'](self.camP.getData())
		info('focusReferenceValue: ' + str(params['_focusReferenceValue']))
		
		self.setFocusHardware(params['refocusExpTime'], 'on', \
			initialLaserPower, False)
		if wasOn:
			self.cmP.setState('on')
		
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
		initialLaserPower = self.laserBlue.power
		
		self.setFocusHardware(params['refocusExpTime'], 'on', \
			params['refocusLaserPower'], False)
		
		# get drift
		self.camP.acquireFrame()
		self.camP.waitForAcquisition()
		self.laserBlue.setState('off')
		value = params['feedbackFunction'](self.camP.getData())
		diff = params['_focusReferenceValue'] - value
		info('drift movement: ' + str(diff))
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
			initialLaserPower, False)
		
		self.refocussing = False
		
	def setFocusHardware(self, expTime, laserState, laserPower = None, \
		      updateGUI = False):
		"""Sets the hardware neccessary for any focussing actions in the desired
		state.
		
		@param expTime: exposure time of the prosilica camera in seconds
		@type expTime: float
		
		@param laserState: state of the laserBlue, 'on' or 'off'
		@type laserState:  string
		
		@param laserPower: laserBlue power in Watt
		@type laserPower: float"""
		# exposure time
		if N.round(self.camP.expTime, 4) != N.round(expTime, 4):
			self.camP.setParams(expTime, self.camP.aoi, \
				self.camP.binning, self.camP.sequentialMode)
		
		# laserBlue power
		if laserPower != None:
			self.laserBlue.setPower(laserPower)
		self.laserBlue.setState(laserState)
			
	
	def getRefocusMaxValue(self):
		assert self.camP.opened and self.cmP.state != 'on'
		assert self.positioner.opened
		params = self.focusParams
		
		# initial values
		initialPositionPol = self.polRotator.position
		initialHolo = self.hologramController.activeHologramName
		initialLaserPower = self.laserBlue.power
		
		self.setFocusHardware(params['refocusExpTime'], 'on', \
			params['refocusLaserPower'], \
			[self.hologramController.holograms[params['hologram']][0].metaInfo['angle']], \
			params['hologram'], False)
		
		self.camP.acquireFrame()
		self.camP.waitForAcquisition()
		self.laserBlue.setState('off')
		maxValue = self.camP.getData().max()
		
		self.setFocusHardware(params['refocusExpTime'], 'off', \
			initialLaserPower, False)
		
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
		# laserBlue power and camera exposure time
		initialLaserPower = self.laserBlue.power
		self.laserBlue.setPower(params['autofocusLaserPower'])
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
			self.laserBlue.setState('on')
			self.camera.acquireFrame()
			self.camera.waitForAcquisition()
			self.laserBlue.setState('off')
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
		self.laserBlue.setPower(initialLaserPower)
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
		self.laserBlue.setState('on')
		self.camera.acquireFrame()
		self.camera.waitForAcquisition()
		self.laserBlue.setState('off')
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
		self.stopdriveCircle()
		sleep(0.05) # switch of fluorescence
		
		cam = self.imagingSetup['camera']

		for i in xrange(nrImages):
			self.laserBlue.setState('on')
			cam.acquireFrame()
			timeline[i] = clock()
			cam.checkAcquisitionReady()
			self.laserBlue.setState('off')
			self.positioner.moveRel([zSeparation], updateGUI = False)
			stack[i] = cam.getData()
			sleep(0.02) # for movement of piezo
		
		self.positioner.moveAbs(initialPos, updateGUI = False)
		self.logToFile('end - acquire epi-fluo z-stack')
		return stack, timeline

	""" ***** End: epi-fluo-motor ***** """
	

			
			
	def calcOutputData(self, stack):
		""" Calculates the output data for Nidaq Devices for one hardware triggered TRIF-SIM measurement
		Outputdata for Phase Shift Mirror, Scan Mirror, Cameratrigger and Lasertrigger (AOTF)
 		@param stack: if True data is calculated for imageStack; if False data is calculated for imagePlane
 		@type stack: boolean		
 		"""
		#from here original script written by Tobi
		#calculate scan range (for explanation see diagram labbook Tobias Meinert 13/09/25) 
		self.cam.getDataSize()
		self.chipSizeImagePlane=self.cam.dataSize[0]*N.abs(self.cam.magnification[0])
		self.scanAreaExtention=self.expTimeActual*self.slitSpeedActual/2.0-N.abs(self.cam.magnification[0])/2.0
		self.scanArea=self.chipSizeImagePlane+2*self.scanAreaExtention
		self.lowerBound=-self.scanArea/2.0
		self.upperBound=self.scanArea/2.0
		
		#calculate time segments and number of samples per time segment (for explanation see diagram labbook Tobias Meinert 13/09/25)  
		self.cam.getLightsheetSpeed(mode='DCAM_IDPROP_INTERNAL_LINEINTERVAL')
		self.timeResetCamTrig=0.5*self.cam.lightsheetLineinterval
		self.timeWait=9.5*self.cam.lightsheetLineinterval
		self.timeScan=float((self.cam.dataSize[0]-1))*self.cam.lightsheetLineinterval+self.expTimeActual
		self.timeMoveBack=50.0*self.cam.lightsheetLineinterval
		self.timeWaitRestart=0.0*self.cam.lightsheetLineinterval
		self.timeTotal=self.timeResetCamTrig+self.timeWait+self.timeScan+self.timeMoveBack+self.timeWaitRestart
		
		self.sampleNumberResetCamTrig=N.round(self.timeResetCamTrig*self.sampleRateActual)
		self.sampleNumberWait=N.round(self.timeWait*self.sampleRateActual)
		self.sampleNumberScan=N.round(self.timeScan*self.sampleRateActual)
		self.sampleNumberMoveBack=N.round(self.timeMoveBack*self.sampleRateActual)
		self.sampleNumberWaitRestart=N.round(self.timeWaitRestart*self.sampleRateActual)
		self.sampleNumberTotal=self.sampleNumberResetCamTrig+self.sampleNumberWait+self.sampleNumberScan+self.sampleNumberMoveBack+self.sampleNumberWaitRestart
		
		#generate mirror wave						
		self.waveWaitMeter=N.ones(self.sampleNumberWait+self.sampleNumberResetCamTrig)*self.lowerBound
				
		stepSize=(self.scanArea)/(self.sampleNumberScan-1.0)
		self.waveScanMeter=N.arange(self.lowerBound,self.upperBound+stepSize/2.0,stepSize)
		
		stepSize=(self.scanArea)/(self.sampleNumberMoveBack-1.0)
		self.waveMoveBackMeter=N.arange(self.lowerBound,self.upperBound+stepSize/2.0,stepSize)[::-1]
		
		self.waveWaitRestartMeter=N.ones(self.sampleNumberWaitRestart)*self.lowerBound
		
		self.waveGalvoPositionerMeter=N.append(N.append(N.append(self.waveWaitMeter,self.waveScanMeter),self.waveMoveBackMeter),self.waveWaitRestartMeter)+self.galvoOff
		self.waveGalvoPositionerVolt=self.waveGalvoPositionerMeter*self.galvoPositioner.coordinateToChannelMapping[0,0]
		
		#generate camera trigger
		self.camTrigger=N.append(N.zeros(self.sampleNumberResetCamTrig),N.append(N.ones(self.sampleNumberWait+self.sampleNumberScan),N.zeros(self.sampleNumberMoveBack+self.sampleNumberWaitRestart)))
		self.camtriggerVolt=self.camTrigger*self.cam.settings.triggerVoltage
		
		#generate laser trigger
		self.laserTrigger=N.zeros((self.laserUnit.settings.numberOfLaser,self.sampleNumberTotal), dtype=N.uint8)
		if self.laserColor != "2p":
			line = self.laserUnit.settings.lineNames[self.laserColor]
			self.laserTrigger[line,:]=N.append(N.append(N.zeros(self.sampleNumberWait+self.sampleNumberResetCamTrig),N.ones(self.sampleNumberScan)),N.zeros(self.sampleNumberMoveBack+self.sampleNumberWaitRestart))
		
		#generate piezo trigger
		self.piezoTrigger=N.zeros((1,self.sampleNumberTotal), dtype=N.uint8)	
		self.piezoTrigger[0,:]=N.append(N.zeros(self.sampleNumberResetCamTrig+self.sampleNumberWait+self.sampleNumberScan),N.ones(self.sampleNumberMoveBack+self.sampleNumberWaitRestart))
		
		#combine analog data
		self.anaOutData=N.array([self.waveGalvoPositionerVolt,self.camtriggerVolt])
		
		#combine digital data
		if stack == True:
			self.digOutData=N.zeros((self.laserUnit.settings.numberOfLaser+1,self.sampleNumberTotal), dtype=N.uint8)
			self.digOutData[0:self.laserUnit.settings.numberOfLaser,:]=self.laserTrigger
			self.digOutData[self.laserUnit.settings.numberOfLaser,:]=self.piezoTrigger
		if stack == False:
			self.digOutData=N.zeros((self.laserUnit.settings.numberOfLaser,self.sampleNumberTotal), dtype=N.uint8)
			self.digOutData[0:self.laserUnit.settings.numberOfLaser,:]=self.laserTrigger
							
		#send data to task (don't start the task)
		self.digOut.setData(self.digOutData,autostart=False)
		self.anaOut.setData(self.anaOutData,autostart=False)

	# Each Hardwaretrigger has its own function:
	def polDetectionFunction(self):
			if not self.refocussing and not self.autofocussing:
				self.synchEvents['polarisationTurned'].set()
				self.logToFile('polarisation turned!')
			return 0

	
	def acqEndDetectionFunction(self):
		self.synchEvents['acqEnd'].set()
		return 0
	
	def PSMEndDetectionFunction(self):
		self.synchEvents['PSMEnd'].set()
		return 0
	
	def SMEndDetectionFunction(self):
		self.synchEvents['SMEnd'].set()
		return 0


	def startBasic(self, stack, singlePlane=False):
		""" set parameters to prepare for measurement
 		@param stack: if True data is calculated for imageStack; if False data is calculated for imagePlane
 		@type stack: boolean		
 		"""
		
		#from here original script written by Tobi:		
		#check input values
		self.slitSpeedSpecified=self.slitWidth/self.expTimeSpecified
		if self.slitSpeedSpecified*self.objective < 0.0065:
			raise Exception("Speed of confocal slit to low! Increase slitWidth or decrease expTime")
			
		if self.slitSpeedSpecified*self.objective > 0.667:
			raise Exception("Speed of confocal slit to high! Increase expTime or decrease slitWidth")
		
		# remove Items from Camera Manager
		self.cameraManager.setState('off')
		self.cameraManager.switchOnTodoItems(['startAcquisition'],False)	
		if self.showImage==True :
			self.cameraManager.setState('on')
		
		#generate Outputtasks
		self.sampleRateSpecified=500000 
		self.sampleNumberMax=3*self.sampleRateSpecified  #maximum Length of Sample assumed as 3s (slowest scan=2.048s)
		self.sampleRateActual=self.sampleRateSpecified			
		
		#generate analog output task for cam trigger and galvo mirror 
		channels = [self.galvoPositioner.settings.channels[0],self.cam.settings.channels[0]]
		channelRanges = N.array([[-10,10],[-10,10]])
				
		#set real analog output task		
		#self.anaOut = NIDAQmx.NIDAQmxOutputTask("anaOutImagePlane", 1, channels,channelRanges, \
		#	self.sampleRateSpecified,self.sampleNumberMax, False, scopeWindow = None)
		
				
		if singlePlane==False:
			self.anaOut = NIDAQmx.NIDAQmxOutputTask("anaOutImagePlane", 1, channels,channelRanges, \
				self.sampleRateSpecified,self.sampleNumberMax, False, scopeWindow = None, clock='/Dev1/Ctr1InternalOutput')	
		else:
			self.anaOut = NIDAQmx.NIDAQmxOutputTask("anaOutImagePlane", 1, channels,channelRanges, \
				self.sampleRateSpecified,self.sampleNumberMax, True, scopeWindow = None)
		
								
		#generate digital output task for laser modulation 
		device=self.laserUnit.settings.device
		port=self.laserUnit.settings.port
		lines=list(self.laserUnit.settings.lines)
		if stack == True:
			lines.append(self.piezoPositioner.settings.linesClock[0])
		self.digOut = NIDAQmx.NIDAQmxDigitalOutputTask("digOutImagePlane", device, port, lines)
		#self.digOut.setTiming(self.sampleRateSpecified, self.sampleNumberMax, False, clock='/Dev1/ao/SampleClock')
		if singlePlane==False:
			self.digOut.setTiming(self.sampleRateSpecified, self.sampleNumberMax, False, clock='/Dev1/Ctr1InternalOutput')
		else:
			self.digOut.setTiming(self.sampleRateSpecified, self.sampleNumberMax, True, clock='/Dev1/ao/SampleClock')
		#set exposure time		
		self.cam.setExposureTime(self.expTimeSpecified)
		self.cam.getExposureTime()
		self.expTimeActual=self.cam.expTime
		
		#switch to lightsheet mode
		self.slitSpeedSpecified=self.slitWidth/self.expTimeActual
		self.cameraManager.camera.setSensorMode('PROGRESSIVE')
		self.cameraManager.camera.setLightsheetSpeed(self.slitSpeedSpecified*self.cam.pixelSize/N.abs(self.cam.magnification[0]))
		self.cameraManager.camera.getLightsheetSpeed()
		self.cameraManager.camera.setReadoutDirection('FORWARD')
		self.slitSpeedActual=self.cameraManager.camera.lightsheetSpeed*N.abs(self.cam.magnification[0])/self.cam.pixelSize
		
		#switch camera to external triggering 
		self.cameraManager.camera.setTrigger('EXTERNAL')
		
		#calculate output Data
		self.calcOutputData(stack)		
				
		#generate clk to trigger outputtasks
		self.clkSignal=NIDAQmx.NIDAQmxFrequenceGeneration('clkSignal', self.sampleRateSpecified, 0.5, N.int(self.sampleNumberTotal))		
		self.clkSignal.triggerToDigitalInput(1, self.settings.pfiNidaqTrig)		
		
		#set camera output trigger    
		self.cam.setOutputTrigger('READOUTEND', polarity='POSITIVE', delay=2*self.timeMoveBack-1.0*self.cam.settings.readOutTimeLine, period=self.timeResetCamTrig+self.timeWait, kind='PROGRAMABLE', preHsyncCount=0)
	

	
	
#===============================================================================
# 2) below methods are useful for alignment of both beams
#===============================================================================
	def alignDirections(self, SMVoltage = 10, startdeg = 28, rep=4, sleepT=1):
		testingThread = AlignDirectionsThread(self, SMVoltage, startdeg, rep, sleepT)
		testingThread.start()	
	def _alignDirections(self, SMVoltage = 10, startdeg = 28, rep=4, sleepT=1):
		''' switches SM between all 3 directions '''
		i=0
#		rep=4
		repCopy=rep
		while i<repCopy:
			self.positionSM(startdeg, SMVoltage)
			time.sleep(sleepT)
# 			self.positionSM(startdeg+60, radius)
# 			time.sleep(3)
			self.positionSM(startdeg+120, SMVoltage)
			time.sleep(sleepT)
# 			self.positionSM(startdeg+180, radius)
# 			time.sleep(3)
			self.positionSM(startdeg+240, SMVoltage)
			time.sleep(sleepT)
# 			self.positionSM(startdeg+300, radius)
# 			time.sleep(3)
			i+=1
			rep-=1
			info('repetition'+str(rep))
			


	
#===============================================================================		
#===============================================================================
# below Thread classes were used for alignment; it is important that the laser
# and camera control still works parallel to the alignment method execution
#===============================================================================
class AlignDirectionsThread(threading.Thread):
	def __init__(self, main, SMVoltage, startdeg, rep, sleepT):
		threading.Thread.__init__(self)
		self.main = main
		self.SMVoltage = SMVoltage
		self.deg = startdeg
		self.rep = rep
		self.sleepT = sleepT
	def run(self):
		self.main._alignDirections(self.SMVoltage, self.deg, self.rep, self.sleepT)

