#***** Microscopes.py *****
#
"""
The TIRFSIMmicroscopeSM module is the main module of the TIRF SIM microscope set
up that uses a scan mirror and a  phase shift mirror.

Some methods simply call other methods and are therefore useless for functionality
but rather improve the readability and understanding.

Scrolling down in code shows bottom methods which are called by higher methods 
finally merging in the SIMmeasurement() method.

For a SIM measurement the setIllParameter() sets the overall measurement para-
meters; the SIMmeasurement() methods starts a measurement.

Coordinates the hardware components
	- Scan Mirror
	- Phase Shifter Mirror
	- Hammamatsu Orca Camera 
	- MIPOS objective piezo 
"""
import MicroscopyPython as M
from MicroscopyPython.Core import info
from time import sleep, ctime, clock
from MicroscopyPython.Microscopes.Microscope import Microscope
from MicroscopyPython import Settings, Utilities
from MicroscopyPython.DataStructures import Wave, HDF5ImageStack
import numpy as N
import os
import threading
import time
import ctypes as C
from math import *
from Theory.Physics import generateEllipse

settings = Settings.Microscopes.TIRFSIMmicroscopeSM
focusSettings = Settings.Microscopes.TIRFSIMmicroscopeSM.focusParams


# global event flags; used in separate threads
# realized as threading.Event() objects; initially set to False
hardwareMoved = threading.Event() 
camAcquisitionFinished = threading.Event()
camExposureFinished = threading.Event()
#exposureStarted = threading.Event()


class TIRFSIMmicroscope(Microscope):
	'''
	This is the class to control the TIRFSIM microscope.
		
	Device list: 
	 - camera that is controlled by a cameraManager
	 - AOTF that basically is a MicPy Laser object
	 - phase shift mirror
	 - scan mirror
	 - positioner: MIPOS 100 z-piezo for objective
	 '''

	def __init__(self, cameraManager, objPositioner, scanMirror, phaseShifter, \
				laserBlue, laserYellow, psfName = None):
		"""Constructor
		
		@param cameraManager: CameraManager
		@type cameraManager: L{FlowControl.CameraManager}
		
		@param objPositioner: Mipos objective piezo
		@type objPositioner: 
		
		@param polRotator: polarisation rotator. It's a positioner, 
			that is rotating stepping motor
		@type polRotator: L{Positioners.SMCI33Controller}
		
		@param scanMirror: piezo scan mirror, analog positioner object
		@type scanMirror: L{Positioners.AnalogPositioner}
		
		@param phaseShifter: piezo scan mirror, analog positioner object
		@type phaseShifter: L{Positioners.AnalogPositioner}
		
		@param laserBlue: The 488nm laser to be used by this STIRFMicroscope
		@type laserBlue: L{Devices.Laser}
		
		@param laserYellow: The 561nm laser to be used by this STIRFMicroscope
		@type laserYellow: L{Devices.Laser}
		
		@param psfName:
		@type psfName:
		
		"""

		# Microscope init, use MIPOS as 'objPositioner' in this predefined class
		Microscope.__init__(self, cameraManager, objPositioner)
		
		# below are all hardware elements
		self.cameraManager = cameraManager
		self.camera = self.cameraManager.camera
		self.sm = scanMirror
		self.scanMirror = scanMirror
		self.psm = phaseShifter
		self.phaseShifter = phaseShifter
		self.laserBlue = laserBlue
		self.laserYellow = laserBlue
				
		# Initialize all measurement parameters; see method setIllParameter()	
		self.smRadBFP = None
		self.smDirections = [None, None, None]
		self.psmMoveBlue = [None, None, None]
		self.psmMoveYellow = [None, None, None]
		self.powerLaserBlue = None
		self.powerLaserYellow = None
		self.camExpTimeBlue = None
		self.camExpTimeYellow = None
		self.camRegion = 'measurement region 1'
		
		# storage specific variables; extra folders for each image set and BGDN images
		self.folderMeasurementName = 'TIRFSIM measurement'
		self.folderMeasurementImagesNameBlue = 'blue_image sequence'
		self.folderMeasurementImagesNameYellow = 'yellow_image sequence'
		self.folderBGNDImagesName = 'BGND images'
		self.measurementDirectory = 'D:\\Thomas\Messungen\\' + \
													self.folderMeasurementName
		self.measurementDirectoryCopy = self.measurementDirectory
		self.imagesDirectoryBlue = None
		self.imagesDirectoryYellow = None
		self.BGNDimagesDirectory = None
		self.data = None # maybe not needed
		self.imageType = None # can be 'background' or 'image'
				
		# counting variables
		self.nrBGNDImages = None
		self.repetitions = None
		self.repetitionsCopy = None # copy needed in _createMeasurementImagesFolder()
		self.k = None # k counts from 0 to 9 for 9 pictures per image
		# i = [0, 1, 2] and j = [0, 1, 2] enumerate the nine pictures per image
		self.i = None # smDirections; 0-360 degrees
		self.j = None # psmMovement; 488e-9nm
		self.color = None # can be 'blue' or 'yellow'
		
		# data and files to load
		self.psf = None # this file is stored together with measurement images
		
		# variables for class owned logging methods
		self.startTime = None
		
#===============================================================================
#===============================================================================
# 1) below method initializes all SIM measurement parameters
#===============================================================================
	def setIllParameter(self, smRadBFP = 2.8e-3, smDirections = [35, 35+120, 35+240], \
				psmMoveBlue = 481e-9/3, psmMoveYellow = 561e-9/3, \
				powerLaserBlue = 5.295e-3, powerLaserYellow = 0, \
				camExpTime = 10e-3, camRegion = (0, 1023, 0, 1343), \
				folderName = 'TIRFSIM measurement', repetitions = 1, nrBGNDImages = 1):
		'''
		Measurement parameters for hardware including
			- piezo scan mirror (PI)
			- piezo phase shifter mirror (PI)
			- laser blue and yellow (AOTF controlled)
			- camera (Hamamatsu Orca)
			
		@param smRadBFP: radial distance in objective back focal plane
		@type smRadBFP: float
		
		@param smDirections: azimuthal incidence angle [0 to 360]
		@type smDirections: integer
		
		@param psmMoveBlue: phase shifter movement
		@type psmMoveBlue: float
		
		@param psmMoveYellow: phase shifter movement
		@type psmMoveYellow: float
		
		@param powerLaserBlue: use laser power in mW
		@type powerLaserBlue: int
		
		@param powerLaserYellow: use laser power in mW
		@type powerLaserYellow: int
		
		@param camExpTime: exposure time
		@type camExpTime: float
		
		@param camRegion: measurement region
		@type camRegion: float
		
		@param folderMeasurementName: if not specified just enumerates measurements
		@type folderMeasurementName: string
		
		@param repetitions: number of repetitions; # of image sets
		@type powerLaserYellow: int
		
		@param nrBGNDImages: number of background images
		@type powerLaserYellow: int
		'''
		self.smRadBFP = smRadBFP
		self.smDirections = smDirections
		self.psmPositionsBlue = [psmMoveBlue, 2*psmMoveBlue, 3*psmMoveBlue]
		self.psmPositionsYellow = [psmMoveYellow, 2*psmMoveYellow, 3*psmMoveYellow]
		self.powerLaserBlue = powerLaserBlue
		self.powerLaserYellow = powerLaserYellow
		self.camExpTimeBlue = camExpTime
		self.camExpTimeYellow = camExpTime
		self.camRegion = camRegion		
		self.folderMeasurementName = folderName
		self.repetitions = repetitions
		self.repetitionsCopy = repetitions
		self.nrBGNDImages = nrBGNDImages

#===============================================================================
#===============================================================================
# 2) below methods are useful for alignment of both beams
#===============================================================================
	def alignDirections(self, radius = 0.0028, startdeg = 35):
		testingThread = AlignDirectionsThread(self, radius, startdeg)
		testingThread.start()	
	def _alignDirections(self, radius = 0.0028, startdeg = 35):
		''' switches SM between all 3 directions '''
		i=0
		rep=4
		repCopy=rep
		while i<repCopy:
			self.positionSM(startdeg, radius)
			time.sleep(1)
# 			self.positionSM(startdeg+60, radius)
# 			time.sleep(3)
			self.positionSM(startdeg+120, radius)
			time.sleep(1)
# 			self.positionSM(startdeg+180, radius)
# 			time.sleep(3)
			self.positionSM(startdeg+240, radius)
			time.sleep(1)
# 			self.positionSM(startdeg+300, radius)
# 			time.sleep(3)
			i+=1
			rep-=1
			info('repetition'+str(rep))
	
	def alignSecondBeamToCoverFirst(self, direction = 140, radius = 0.0028):
		testingThread = AlignSecondBeamThread(self, direction, radius)
		testingThread.start()	
	def _alignSecondBeamToCoverFirst(self, direction, radius):
		''' switches SM between one position and 180deg rotated such that
		both beams should display the same spot '''
		i=0
		rep=30
		repCopy=rep
		while i<repCopy:
			self.positionSM(direction, radius)
			time.sleep(1)
			self.positionSM(direction+180, radius)
			time.sleep(1)
			i+=1
			rep-=1
			info('alignSecondBeam'+str(rep))
	
	def alignSWaveplateWithPerpendSpots(self, direction = 47, radius = 0.0028):
		testingThread = AlignSWaveplateThread(self, direction, radius)
		testingThread.start()	
	def _alignSWaveplateWithPerpendSpots(self, direction, radius):
		''' s-waveplate generates azimuthal polarization for linear input
		polarization; two perpendicular oriented focal spots have to have
		perpendicular polarizations, which can be tested with a pol filter '''
		i=0
		rep=30
		while i<rep:
			self.positionSM(145+90, radius)
			time.sleep(3)
			self.positionSM(135, radius)
			time.sleep(3)
			i+=1
	
	def alignRetroreflector(self, radius = 0.0028):
		testingThread = AlignRetroreflectorThread(self, radius)
		testingThread.start()	
	def _alignRetroreflector(self, radius = 0.0028):
		''' to avoid hitting edges of the retroreflector, different angles
		are tested between 0 and 60 deg '''
		i=0
		rep=2
		while i<rep:
			deg=0
			while deg<=60:
				self.positionSM(deg, radius)
				info('degree is '+str(deg))
				time.sleep(1)
				deg+=5
			i+=1
			
	def alignPhaseShiftMirror(self, stepDistance = 483e-9/3):
		testingThread = AlignPhaseShiftMirror(self, stepDistance)
		testingThread.start()
	def _alignPhaseShiftMirror(self, stepDistance):
		''' record three grating steps for one direction with different
		step size; acquire step size with best filling by superposition '''
		offset = 10e-9/3
		stepDifference = 2e-9/3
		stepDistanceCopy = stepDistance
		stepDistance = stepDistance - offset
		while stepDistance < stepDistanceCopy + offset:
			self.setIllParameter(smRadBFP = 2.8e-3, smDirections = [35, 155, 275], \
					psmMoveBlue = stepDistance, psmMoveYellow = 561e-9/3, \
					powerLaserBlue = 1e-3, powerLaserYellow = 0, \
					camExpTime = 10e-3, camRegion = (0, 1023, 0, 1343), \
					folderName = 'TIRFSIM measurement', repetitions = 1, \
					nrBGNDImages = 0)
			self.SIMmeasurement()
			info('current steps are '+ str(stepDistance))
			stepDistance += stepDifference
			
		

	
#===============================================================================
#===============================================================================
# 2) contains methods used for testing of diverse things
#===============================================================================
	def testClosingAndReopeningOfToDO(self):
		# test camera manager shutdown; maybe also test if camera still works after	
		info(threading.active_count())
		self._closeToDoOftenObjects()
		time.sleep(1)
		info(threading.active_count())
		self._reopenToDoOftenObjects()
		time.sleep(1)
		info(threading.active_count())
		
	def testCreateFolders(self):
		# create all folders and files; except image.tif files
		# set IllParameter first
		self.color = 'blue'
		self._createOverallMeasurementFolder()
		self._createMeasurementImagesFolder('background')
		self._logToFile('test')
		self._logIllParametersToFile()
		self._createMeasurementImagesFolder('imageBlue')
		self._createMeasurementImagesFolder('imageYellow')
		
	def testSwitchLaser(self):
		# test switching of both lasers
		self.color = 'blue'
		self._switchLaserBlueOrYellow('off')
		time.sleep(1)
		self._switchLaserBlueOrYellow('on')
		time.sleep(1)
		self._switchLaserBlueOrYellow('off')
		time.sleep(1)
		self.color = 'yellow'
		self._switchLaserBlueOrYellow('on')
		time.sleep(1)
		self._switchLaserBlueOrYellow('off')
		info ('laser switched')
		
	def testHardwareMovement(self):
		# concerning the GUI
		self.updateGUI = False
		self.cameraManager.updateGUI = False
		self.k = 0
		self.color = 'blue'
		# test if hardware positions and wait Thread throws no error
		measTime = time.clock()
		self._positionIllHardware()
		self._hardwareStillMovingThread() # waits here till hardwareMoved is set
		info ('hardware Moved')
		info('hardwareMovement needed '+str(time.clock()-measTime)+'seconds')
	
	def testRecordNinePictures(self): 
		# call testAcquireFramePrimitive() before to initialize camera
		self._createOverallMeasurementFolder()
		self._recordBGNDImages()
		info('background images acquired')
		self._recordNinePictures('blue')
		info('laser blue images acquired')
		self._recordNinePictures('yellow')
		info('laser yellow images acquired')
		
	def testAcquireFrame(self):
		# call testAcquireFramePrimitive() before to initialize camera
		self.testCreateFolders()
		self.color='blue'
		self.k=0
		meastime = time.clock()
# 		self._camInitializeSnapCapture(True)
		self._camAcquireAndStoreFrameThread('image')
		camAcquisitionFinished.wait()
		camAcquisitionFinished.clear()
		info('oh yeah')
		info('meastime is '+str(time.clock()-meastime))
	
	def testAcquireFramePrimitive(self):
		self.testCreateFolders()
		self.color='blue'
		self.k=0
		meastime = time.clock()
		self._camInitializeSnapCapture(True)
		self._camAcquireAndStoreFrameThread('image')
		camAcquisitionFinished.wait()
		camAcquisitionFinished.clear()
		info('oh yeah')
		info('meastime is '+str(time.clock()-meastime))
		
		
#===============================================================================
#===============================================================================
# 3) below methods solve miscellaneous tasks for SIMmeasurement(); category:Diverse
#===============================================================================
	
	def _camSetAOI(self):
		# *** region - AOI ***
		camAOI = self.camera.cameraRegion
		regionName = self.camRegion
		region = self.cameraManager.regions[regionName]
		# region --> camera chip coordinates
		coords = self.camera.coordinatesToFrameIndices( \
			Wave.waveGetCornerCoordinates(region)[0:2,:])
		coords = self.camera.frameIndicesToChipIndices(coords)
		coords.sort() # see bugfix in cameraManager.setFrameToRegion
		coords = coords.flatten()
		# set AOI
		self.camRegion = coords
		
	def adjustLaserPower(self):
		pass
	
	def refocusCamera(self):
		pass
			
	def _closeToDoOftenObjects(self):
		# do not use cameraManager and toDoOften() in measurements
		self.cameraManager.setState('off')
		# concerning the GUI
		self.updateGUI = False
		self.cameraManager.updateGUI = False
		# switch all hardware to off state
		self.laserBlue.setState('off')
		self.laserYellow.setState('off')
	
	def _reopenToDoOftenObjects(self):
		# use cameraManager
		self.cameraManager.setState('on')
		# concerning the GUI
		self.updateGUI = True
		self.cameraManager.updateGUI = True


#===============================================================================			
#===============================================================================
# 4) below methods contain the main measurement method which calls _recordNinePictures()
# and also any "imaging" methods where image data is recorded
#===============================================================================
	def SIMmeasurement(self):
		self._closeToDoOftenObjects() # also sets all hardware to 'off' state
		self._camInitializeSnapCapture(True)
		
		self._createOverallMeasurementFolder()
		self._recordBGNDImages()
		
		info('start repetitions * _recordNinePictures')
		while self.repetitions > 0:
			time.sleep(0.1)
			info('left repetitions: '+str(self.repetitions))
			self._recordNinePictures('blue')
#			self._recordNinePictures('yellow')
			self.repetitions -= 1
		
		info('measurement completed')
# 		self._camInitializeSnapCapture(False)
		self._reopenToDoOftenObjects()
		# create log.txt file and log measurement infos
		self._logIllParametersToFile()
		
		
	def _recordNinePictures(self, color = 'blue'):
		self.color = color
		# records nine pics corresponding to one super resolved image
		self._createImageFolder(self.color) # also chdir to path

		self.k = 0 # k counts from 0 to 8 for 9 pictures per super resolved image
		self.i = 0 # smDirections
		self.j = 0 # psmMovement

		self._positionIllHardware() # position hardware the first time
		hardwareMoved.wait()
		hardwareMoved.clear()
		# camera is not used here; before first image

		while self.k<=8:
			self._logMeasurementTime(False, 'start') # can be set True to measure
				
			# second, set params and acquire image
			self._switchLaserBlueOrYellow('on')
			
			# perform complete acquisition and storage of image data
			# also sets exposure time depending on self.color
			self._camAcquireAndStoreFrameThread('image')
			camExposureFinished.wait() # waits for camera event set True
			camExposureFinished.clear()
			self._switchLaserBlueOrYellow('off')
			
			# third, increment k and position hardware to next positions
			self.k += 1	
			self._positionIllHardware() # calls hardwareStillMovingThread()			
			
			# call hardwareMoved.wait() and acquisitionFinished.wait()
			self._readyForNextIllumination()
			
			self._logMeasurementTime(False, 'stop')	
			
	def _recordBGNDImages(self):
		# creates BGND images folder; records BGND images; stores BGDN images
		self.color = 'blue' # needed color value
		self._switchLaserBlueOrYellow('off')
		self._createMeasurementImagesFolder('background')
		os.chdir(self.BGNDimagesDirectory)
		while self.nrBGNDImages > 0:
			# perform complete acquisition and storage of image data
			# also sets exposure time depending on self.color
			self._camAcquireAndStoreFrameThread('background')
			self.nrBGNDImages -= 1
			camAcquisitionFinished.wait()
			camAcquisitionFinished.clear()
		
			
								
#===============================================================================			
#===============================================================================
# 5) Below methods create folders; for measurement folder containing image set
# folders and a folder for the BGND images
#===============================================================================
	
	def _createOverallMeasurementFolder(self):
		'''create top measurement folder for each SIM measurement
			e.g. \\Messungen\\TIRF-SIMmeasurement13'''
		# convert string to list; strings are immutable in python
		i = 0
		measurementDirectoryCopy = list(self.measurementDirectoryCopy)
		measurementDirectoryCopy += str(0) + str(i)
		while True:
			if os.path.exists(''.join(measurementDirectoryCopy)):
				info('measurement folder already exists' + str(i))
				i += 1
				if i < 10:
					measurementDirectoryCopy[-2:] = str(0) + str(i)
				else:
					measurementDirectoryCopy[-2:] = str(i)
			else: break
		# create measurement specific folder -----------------------------------
		self.measurementDirectory = ''.join(measurementDirectoryCopy)
		os.mkdir(self.measurementDirectory)
		# does (on purpose) not change to directory, just creates!!!
		

	def _createMeasurementImagesFolder(self, imageType = 'imageBlue'):
		''' type can be one of 'background', 'imageBlue' or 'imageYellow' '''
		repetitionString = ' ' + str(self.repetitionsCopy - self.repetitions)
		# create image folder for each set of nine images ----------------------
		if imageType == 'imageBlue':
			self.imagesDirectoryBlue = self.measurementDirectory + '\\' + \
								self.folderMeasurementImagesNameBlue + \
								repetitionString
			os.mkdir(self.imagesDirectoryBlue)
		elif imageType == 'imageYellow':
			self.imagesDirectoryYellow = self.measurementDirectory + '\\' + \
								self.folderMeasurementImagesNameYellow + \
								repetitionString
			os.mkdir(self.imagesDirectoryYellow)
		elif imageType == 'background':
			self.BGNDimagesDirectory = self.measurementDirectory + '\\' + \
								self.folderBGNDImagesName
			os.mkdir(self.BGNDimagesDirectory)
		else: info ('no valid name for image set folders')
		# does (on purpose) not change to directory, just creates!!!
								

	def _createImageFolder(self, color):
		if color == 'blue':
			self._createMeasurementImagesFolder('imageBlue')
			os.chdir(self.imagesDirectoryBlue)
		elif color == 'yellow':
			self._createMeasurementImagesFolder('imageYellow')
			os.chdir(self.imagesDirectoryYellow)


#===============================================================================			
#===============================================================================
# 6) Below 10 methods control illumination hardware as well as camera and also
# realize the waiting time between each exposure time
#===============================================================================
#------ the next methods position ill Hardware depending on image count "k"
		
	def _positionIllHardware(self):
		# position all analog positioners by sending output voltages -------------
		illParameter = self._getNextIllParameter()
		self.sm.moveAbsScanMirror([illParameter[0], self.smRadBFP])
		if self.color == 'blue':
			self.psm.moveAbs([illParameter[1]])
		elif self.color == 'yellow':
			self.psm.moveAbs([illParameter[2]])
		else: info('_positionIllHardwareError')
		self._hardwareStillMovingThread()
		
	def _getNextIllParameter(self):
		# return illParameter list with entries for different illuminations ------
		self._calciandjfromk()
		smDirection = self.smDirections[self.i]
		psmPositionBlue = self.psmPositionsBlue[self.j]
		psmPositionYellow = self.psmPositionsYellow[self.j]
		expTimeBlue = self.camExpTimeBlue
		expTimeYellow = self.camExpTimeYellow
		illParameter = [smDirection, psmPositionBlue, psmPositionYellow, \
					expTimeBlue, expTimeYellow]
		return illParameter

	def _calciandjfromk(self):
		# assigns self.i and self.j depending on current self.k value ------------			
		# self.i: smDirections; 0-360 degrees
		# self.j: psmMovement; 488e-9nm
		if self.k<=2:
			self.i=0
			self.j=self.k
		elif self.k<=5:
			self.i=1
			self.j=self.k-3
		elif self.k<=8:
			self.i=2
			self.j=self.k-6
			
			
#-- below method switches states of both lasers --------------------------------
	def _switchLaserBlueOrYellow(self, state = "off"):
		'''
		state can be 'on' and 'off'; self.color has to be set 'blue' or 'yellow' before
		the laser power is self.powerLaser'-Color'
		'''
		color = self.color
		if state == "off":
			self.laserYellow.setState("off")
			self.laserBlue.setState("off") # line not needed due to hardware "blanking"
			return
		if (color == "blue" and state == "on"):
				self.laserYellow.setPower(0)
				self.laserYellow.setState("on") # due to "blanking" signal both lasers have to be in "on" state
				self.laserBlue.setPower(self.powerLaserBlue)
				self.laserBlue.setState("on")
				return
		if (color == "yellow" and state == "on"):
				self.laserBlue.setPower(0)
				self.laserBlue.setState("on") # due to "blanking" signal both lasers have to be in "on" state
				self.laserYellow.setPower(self.powerLaserYellow)
				self.laserYellow.setState("on")
				return
		else:
			print "no valid laser switching parameters"

					
#-- below methods communicate with camera --------------------------------------
#-- these are all methods used in a SIM measurement ---------------------------- 
#NOTES:
#-- call methods for one snap in order _camFirst.., _camSecond.., camThird
	
	def _camInitializeSnapCapture(self, boolMode):
		# call just once to initialize capture
		initialRegion = self.camRegion
		coords = self.camRegion # has to be implemented like before STIRF micr.
		if boolMode == True:
			self.cameraManager.setState('off')
			self.updateGUI = False
			self.cameraManager.updateGUI = False
			# calls DCAM camera method to set params and initialize
			self.camera.setParams(self.camExpTimeBlue, coords, \
		 					binning = N.array([1, 1]), sequentialMode = True)
		elif boolMode == False:
			self.camera.setParams(self.camExpTimeBlue, initialRegion, \
		 					binning = N.array([1, 1]), sequentialMode = True)
			self.cameraManager.setState('on')
			self.updateGUI = True
			self.cameraManager.updateGUI = True
		
	def _camAcquireAndStoreFrameThread(self, imageType = 'image'):
		''' imageType can be 'image' or 'background' '''
		# call _camFirstInitializeSnapCapture(True) for camera initialization
		# use this method for each snapshot
		self.imageType = imageType
		camThread = CamTakePictureThread(self)
		camThread.start()
		
	def _camAcquireAndStoreFrame(self):
		# call self._camTakePictureThread(); method to be run in extra thread
		# send trigger signal and check camera status
		camExposureFinished.clear()
		camAcquisitionFinished.clear()
 		self._camSetExpTime()
		self.camera.acquireFrame() # sends software trigger to camera hardware
		while self.camera.checkExposureReady() == False:
			pass
		camExposureFinished.set()
		while self.camera.checkAcquisitionReady() == False:
			pass
		# calls camera.getData and stores data on harddisk
		data = self.camera.getData()
		if self.imageType == 'image':
			Utilities.store(data, 'beads_00'+str(self.k-1), 'TIFF', force=False)
		elif self.imageType == 'background':
			Utilities.store(data, 'background img '+ \
									str(self.nrBGNDImages), 'TIFF', force=False)
		else: info('_camAcquireStoreFrame name error')
		camAcquisitionFinished.set()
	
	def _camSetExpTime(self):
		# sets the exposure time e.g. 10e-3
		if self.color == 'blue':
			expTimeParam = self.camExpTimeBlue
		elif self.color == 'yellow':
			expTimeParam = self.camExpTimeYellow
		else: info('no valid laser color')		
		self.camera.setExpTime(expTimeParam)
		

#-- below methods wait for illHardware and camera to be ready for next capture -
#-- these have to run in parallel in separate threads
	def _readyForNextIllumination(self):
		# calls illHardware and camera methods waiting for trigger signal
		hardwareMoved.wait() # waits for 15ms
		hardwareMoved.clear()
		camAcquisitionFinished.wait() # method implements waiting camera event
		camAcquisitionFinished.clear()
				
	def _hardwareStillMovingThread(self):
		# Wait for hardware to position with timeout (uses timer.sleep(0.015))
		waitForHardwarePositionedThread = WaitForHardwarePositionedThread(self)
		waitForHardwarePositionedThread.start()
	
	def _hardwareTimer(self):
		time.sleep(0.030)
		hardwareMoved.set()
		
	def _camAcquisitionFinished(self):
		# Event flag camAcquisitionFinished.wait() is used above;
		# this method is not needed
		pass
	
	def _camExposureFinished(self):
		# camExposureFinished.wait() is used above; this method is not needed
		pass


#===============================================================================
#===============================================================================
# 7) Below methods log different data to a .txt file called
#===============================================================================
	def _logToFile(self, logText):
		# creates 'Log File.txt'; logs logText to this file
		filename = 'Log File'
		os.chdir(self.measurementDirectory)
		try: 
			logFile = open(filename+'.txt', 'a')
		except:
			logFile = open(filename+'.txt', 'w')
		logFile.write(logText + '\n')
		logFile.close

	def _logIllParametersToFile(self):
		# log illumination parameter data; measurement folder is created at
		# start of SIMmeasurement(); so this method has to be called after
		self._logToFile('Ill Parameters:'+'\n'+\
					'smRadBFP = ' + str(self.smRadBFP)+'\n'+\
					'smDirections = ' + str(self.smDirections)+'\n'+\
					'psmMoveBlue = ' + str(self.psmMoveBlue)+'\n'+\
					'psmMoveYellow = ' + str(self.psmMoveYellow)+'\n'+\
					'powerLaserBlue = ' + str(self.powerLaserBlue)+'\n'+\
					'powerLaserYellow = ' + str(self.powerLaserYellow)+'\n'+\
					'camExpTimeBlue = ' + str(self.camExpTimeBlue)+'\n'+\
					'camExpTimeYellow = ' + str(self.camExpTimeYellow)+'\n'+\
					'camRegion = ' + str(self.camRegion)+'\n'+\
					'folderMeasurementName = ' + str(self.folderMeasurementName)+'n'+\
					'repetitions = ' + str(self.repetitions)+'\n'+\
					'nrBGNDImages = ' + str(self.nrBGNDImages)+'\n'+\
					'')
		
	def _logMeasurementTime(self, log = True, state = 'start'):
		# this method sets 'start' time and returns 'stop' time
		if log == False:
			return
		elif log == True:
			if state == 'start':
				self.startTime = time.clock()
			elif state == 'stop':
				self._logToFile('\n'+str(self.k) + 'needed' + \
												str(self.startTime-time.clock()))
	
	
#===============================================================================
# methods used for darkfield
#===============================================================================
	def positionSM(self, direction, radius = 2.8e-3):
		xPos = cos(direction*pi/180)*radius
		yPos = sin(direction*pi/180)*radius
		self.scanMirror.moveAbs([xPos,yPos], updateGUI = False)	
		
	def positionPSM(self, distance):
		zPos = distance
		self.phaseShifter.moveAbs([zPos], updateGUI = False)
	
	def driveCircle(self, radius = 2.8e-3, frequency = 50, center = \
					[0,0], clockwise = False):
		self.scanMirror.moveAbs([0,0])
		"""radius in meter """
		if not self.scanMirror.waveFormOutputActive:
			trajectory = generateEllipse(center, 2*radius, 2*radius, 2*N.pi, \
							frequency, self.scanMirror.sampleRate, 0)
			self.scanMirror.outputWave(trajectory)
			
	def stopdriveCircle(self):
		self.scanMirror.moveAbs([0,0])
		
			
#===============================================================================
#===============================================================================
# 8) Below classes are extra threads to main thread to let the programm work on time
# critical tasks simultaneously or wait for two events simultaneously
#===============================================================================
class WaitForHardwarePositionedThread(threading.Thread):
	# extra thread needed to wait for camera and positioner simultaneously
	def __init__(self, main):
		threading.Thread.__init__(self)
		self.main = main
	def run(self):
		self.main._hardwareTimer()
	
class CamTakePictureThread(threading.Thread):
	# use extra thread for storage - benefits are in question
	# use own events and generalize therefore here realized camera methods
	def __init__(self, main):
		threading.Thread.__init__(self)
		self.main = main           
	def run(self):
		self.main._camAcquireAndStoreFrame()
		
class TimeMeasurementThread(threading.Thread):
	# this extra thread runs next to measurement and logs the time needed for
	# different global threading.Events() to be set
	def __init__(self, main):
		threading.Thread.__init__(self)
		self.main = main
	def run(self):
		# start this measurement
		while self.main.k < 1:
			pass
		time = time.clock()
		while self.main.k < 2:
			pass
		logTime = 'time needed for one image is '+str(time.clock()-time)+' seconds'
		self.main._logToFile(logTime)

		
#===============================================================================		
#===============================================================================
# below Thread classes were used for alignment; it is important that the laser
# and camera control still works parallel to the alignment method execution
#===============================================================================
class AlignDirectionsThread(threading.Thread):
	def __init__(self, main, radius, startdeg):
		threading.Thread.__init__(self)
		self.main = main
		self.radius = radius
		self.deg = startdeg
	def run(self):
		self.main._alignDirections(self.radius, self.deg)

class AlignSecondBeamThread(threading.Thread):
	def __init__(self, main, direction, radius):
		threading.Thread.__init__(self)
		self.main = main
		self.direction = direction
		self.radius = radius
	def run(self):
		self.main._alignSecondBeamToCoverFirst(self.direction, self.radius)		

class AlignSWaveplateThread(threading.Thread):
	def __init__(self, main, direction, radius):
		threading.Thread.__init__(self)
		self.main = main
		self.radius = radius
		self.direction = direction
	def run(self):
		self.main._alignSWaveplateWithPerpendSpots(self.direction, self.radius)	

class AlignRetroreflectorThread(threading.Thread):
	def __init__(self, main, radius):
		threading.Thread.__init__(self)
		self.main = main
		self.radius = radius
	def run(self):
		self.main._alignRetroreflector(self.radius)	

class AlignPhaseShiftMirror(threading.Thread):
	def __init__(self, main, stepDistance):
		threading.Thread.__init__(self)
		self.main = main
		self.stepDistance = stepDistance
	def run(self):
		self.main._alignPhaseShiftMirror(self.stepDistance)	