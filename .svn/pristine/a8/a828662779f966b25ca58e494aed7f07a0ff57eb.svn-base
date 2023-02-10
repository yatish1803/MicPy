import numpy as N

class Cameras:
	class PVCamera:
		class PfmEmbl:
			laserCenterPixel = N.array((468, 724))
			magnification = N.array([107e-9, 107e-9])
	
	class AndorClara:
		dllPath = 'C:/Program Files/Andor Solis/Drivers/ATMCD32D.dll'
		filePath = 'C:/Program Files/Andor Solis/Drivers'
		
		objectives = {
			'40x': N.array([  1.58730159e-07,   1.56250000e-07]),
			'63x': N.array([9.80392157e-08, 9.90099010e-08])}
		defaultObjectiveKey = '40x'
		
		magnification = N.array([  1.58730159e-07,   1.56250000e-07])
		
		readoutTimePerPixel = 1.4e-6
		
	
	class AxioCam:
		dllpath = 'C:/WINDOWS/system32/mrfw.dll'
		magnification = N.array([1.54411765e-07, 1.55940594e-07])
		
	class AxioCamLabA4:
		dllpath = 'C:/WINDOWS/system32/mrfw.dll'
		magnification = N.array([1.54411765e-07, 1.55940594e-07])
		sampleRate = 20000
		numberOfSamples = 1000
		device = 1
		channels = [3] #triggerChannel
		coordinateRanges = N.array(((0), (5)))*1.0
		dataRanges = N.array(((0.0, ), (5.0, ))) 
		coordinateToChannelMapping = N.matrix([[1.0]]) #1V/unit
		triggerVoltage = 5.0
		triggerType = 0 #1 falling edge,  0 rising edge
		coordinateOffset = N.array([0.0])
		readOutAndExposureOverlapping = 0#readout and exposure \
										#cannot take place in the same time
		
	class AxioCamLabA2(AxioCam):
		objectives = {
			'40x': N.array([1.58730159e-07, 1.58730159e-07]),
			'63x': N.array([9.80392157e-08, 9.90099010e-08])}
		defaultObjectiveKey = '40x'
		magnification = N.array([  1.58730159e-07,   1.58730159e-07])
			
	class DCAMCamera:
		class STIRF:
			dllpath = 'C:\\WINDOWS\\system32\\dcamapi.dll'
	
	class UEyeCamera:
		dllpath = "C:\windows\system32\uEye_api.dll"
		magnification = N.array([5.2e-6, 5.2e-6])
		canDoBinning = False
		canDoSubsampling = True
	
	class SoliosMil:
		class BioMiserb:
			dllPath = 'mil.dll'
			
			class PF_DS1_80:
				#dllPath =  "C:\\Program Files\\Photonfocus\\PFRemote\\pfcam.dll"
				version  = 2
				dllPath = "pfcam.dll"
				port = 0
				
				#trigger information:
				sampleRate = 20000
				numberOfSamples = 1000
				device = 1
				channels = [1] #triggerChannel
				coordinateRanges = N.array(((0.0), (5.0)))*1.0
				dataRanges = N.array(((0.0,), (5.0,)))*1.0
				coordinateToChannelMapping = N.matrix([[1.0]]) #1V/unit
				triggerVoltage = 5.0
				triggerType = 0 #0 rising edge,  1 falling edge
				coordinateOffset = N.array([0.0])
				readOutAndExposureOverlapping = 1#readout and exposure \
				
		class SetupLabA4:
			dllPath = 'mil.dll'
		
			class PF_DS1_80:
				#dllPath =  "C:\\Program Files\\Photonfocus\\PFRemote\\pfcam.dll"
				version  = 3
				dllPath = "pfcam.dll"
				port = 0

	
	class ProsilicaGigE:
		
		class LabB2:
			# camera specific identification numbers etc.
			uniqueID = 34190
			serialString = '02-2130A-06190'
			partNumber = 2130
			partVersion = 65
			permittedAccess = 6
			interfaceID = 131074
			interfaceType = 2 # Ethernet
			displayName = 'GC1350M'
			dllpath = 'C:\\Program Files\\Prosilica\\GigESDK\\bin-pc\\PvAPI.dll' 
			magnification = N.array([1.54411765e-07, 1.55940594e-07])
		
		class LabA2:
			uniqueID = 101486
			serialString = '02-2142A-06179'
			partNumber = 2142
			partVersion = 65
			permittedAccess = 6
			interfaceID = 4
			interfaceType = 2 # Ethernet
			displayName = 'GC1350H'
			dllpath = 'C:\\Program Files\\Allied Vision Technologies\\GigESDK\\bin-pc\\PvAPI.dll'
			dlltriggerpath = 'C:\\Program Files\\Allied Vision Technologies\\GigESDK\\bin-pc\\PvSoftwareTrigger.dll'
			objectives = {
				'40x': N.array([1.54411765e-07, 1.55940594e-07]),
				'63x': N.array([9.80392159e-08, 9.90099010e-08])}
			defaultObjectiveKey = '40x'
			magnification = N.array([1.54411765e-07, 1.55940594e-07])
		
		class LabA2Frontport(LabA2):
			# Used with zoom of 0.5
			objectives = {
				'40x': N.array([3.12500000e-07, 3.12500000e-07]),
				'63x': N.array([1.98412698e-07, 1.98412698e-07])}
			defaultObjectiveKey = '40x'
			magnification = N.array([3.12500000e-07, 3.12500000e-07])
			shift = N.array([-5.9e-6, 20e-6])
		
		class LabA2Detection(LabA2):
			# Used with zoom of 0.5
			objectives = {
				'40x': N.array([3.12500000e-07, 3.12500000e-07])}
			defaultObjectiveKey = '40x'
			magnification = N.array([3.12500000e-07, 3.12500000e-07])
			shift = N.array([-5.9e-6, 20e-6])
	
	class  QImagExiAqua:
		class BioMiserb:
			
			#camera settings
			dllpath = 'QCamDriver'
			#readOutSpeed = 1# qcReadout10M, 10MHz (see definitions)
			readOutSpeed  = 0# qcReadout20M, 20MHz (see definitions)
			coordinateOffset = N.array([0.0])
			readOutAndExposureOverlapping = 1#readout and exposure can take place in the same time
			magnification = N.array([0.3225e-6,0.3225e-6])
			
			#settings for analog hardware triggering
			sampleRate = 20000
			numberOfSamples = 1000
			device = 1
			channels = [1] #triggerChannel
			coordinateRanges = N.array(((0.0), (5.0)))*1.0
			dataRanges = N.array(((0.0,), (5.0,)))*1.0
			coordinateToChannelMapping = N.matrix([[1.0]]) #1V/unit
			triggerVoltage = 5.0
			triggerType = 0 #0 rising edge,  1 falling edge
			
		#class BioMiserb:
			#triggerStuff:

class NIDAQmx:
	dllpath = 'C:/windows/system32/nicaiu.dll'
	
	class DigitalSwitchArray:
		class LabA2:
			deviceName = 'DigitalSwitchArray'
			device = 2
			port = 0
			lines = [0,1]
			channel = 0
			voltageOffset = 0
			
		class LabA3:
			deviceName = 'DigitalSwitchArray'
			device = 1
			port = 0
			lines = [0,1]
			channel = 0
			voltageOffset = 0

class Devices:
	class AvantesAS5216:
		class PfmEMBL:
			dllpath = 'C:\AvaSoft7USB2\AS5216.dll'
			
	class Lamp:
		class HXP120_LabA3:
			outputDevice = 1
			outputChannel = 0
			maxPower = 5 #digital output for HXP120
			calibration = 1 
			voltageOffset = 0
			
	class Laser:
		class PfmEmbl:
			outputDevice = 2
			outputChannel = 0
			minPower = 0.0
			maxPower = 0.188
			calibration = 0.0988 # W / V
			voltageOffset = 0
			
		class LabA2: 
			outputDevice = 2
			outputChannel = 3
			minPower = 0.16 # W in focal plane with Markus' beam path
			maxPower = 1.46 # W
			calibration = (maxPower - minPower) / -5.0 # W/V 
			voltageOffset = - minPower / calibration # V
			
		class LabA3: 
			outputDevice = 1
			outputChannel = 3
			maxPower = 275.0 # mW
			calibration = -148.05# mW/V Must be negative in the current configuration
			voltageOffset = 0# -0.0228
			
		class LabA4:
			device = 1
			port = 0
			lines = [0, 1, 2]
			numberOfLaser = 3
			lineNames = {'blue' : 0, 'green' : 1, 'red' : 2}
			channel = 1
			channels = [1]
			voltageOffset = 0
			minPower	= [0,0,0]
			maxPower	= [8,8,8] #Volt
			multiLaserOperation = 0#is not possible to power 2 laser at the same time
			controlType 	= 'nidaq'
			dataRanges = N.array(((-10.0, ), (10.0, )))
			#numAxis		= 1
			#sampleRate = 200000.0
			#numberOfSamples = 200000

		class BioMiserb:
			class AOTFncCtrl:
				port = 11
				lines 	= [2,3]
				numberOfLaser = 2
				lineNames = {'488nm' : 2, '568nm' : 3}	#Cris 09.12.10: Mix up of dictionary (unsorted!!)and list
														#makes AOTF initializaion unstable!! Adapt if necessary
														#Especially initialization of MiserbLaserControl.py and
														#MiserbMainGuiWindow.py may result in wrong assignment of laser lines 
				#lineNames = {'blue' : 2, 'green' : 3}
				minPower	= [-12.3,-12.5]	 #db
				maxPower	= [17.9,20.1]#db
				multiLaserOperation = 1 #it is possible to power several laser at the same time
				controlType 	= 'rs232'
				channels = []
				#sampleRate = 200000.0
				#numberOfSamples = 200000
				nAxes = 2
				dllPath = None
				
				
				coordinateRanges = N.array([[0,0],[17.9,20.1]])
				sliderInversion = [True, True]
				directions = {
				'right' : N.array((0, -1)),
				'left' : N.array((0, 1)),
				'front' : N.array((-1, 0)),
				'back' : N.array((1, 0))
				}
				coordinateToChannelMapping = N.matrix( \
					[[1, 0], \
					[0, 1]]) 		
				lateralCenterPosition = N.array([1.0, 1.0,0.0])
				dataRanges = N.array(((0, 17.9), (1, 20.1)))

#definitions


				class line:
					number  = 0
					frq     = 0
					power   = 0
					OnOff   = 0

			
		class STIRF_AOTF:
			outputDevice = 1
			outputChannel = 1
			maxPower = 5.3
			calibration = 1.0 #for testing purposes... 
			voltageOffset = 0
		
	class SLM:
		class LCR2500:
			dimensions = [768, 1024]
			responseTime = 0.02  # the manual says 16ms (=0.016)
			class labA4:
				class holoeyeLUTs:
					class greenLine:
						maxPhaseShiftBlue = 210

	class TemperatureSensor:
		class LabA2:
			portNumber = 2
		class HygrosensLabA3:
			portNumber = 4
	
	class HeatingElement:
		class LabA3:
			outputDevice = 1
			outputChannel = 1
			maxTemperature = 100.0 #
			calibration = 20.0 #   C/W ???
			
class Managers:
	# The standartSleepTime is used when a HardwareManager waits
	# for something to happen.
	standardSleepTime = 0.05
	
	class CameraManagerBrightFluoDigitalSwitch:
		class LabA2:
			brightfieldDigitalLine = 0
			fluorescenceDigitalLine = 1
			
		class LabA3:
			brightfieldDigitalLine = 0
			fluorescenceDigitalLine = 1	
			
class Controllers:
	class HologramController:
		correctionHologramPath = \
		 'D:\\Philipp\\to load for MicPy\\correction hologram\\'
		maxPeriodHolosPath = \
		 'D:\\Philipp\\to load for MicPy\\maxPeriod_3directions_3phases\\'

class Microscopes:
	# The following step is used to autocalibrate the
	# magnification of the camera.
	cameraCalibrationStep = N.array((10e-6, 10e-6, 0))
	class ParticleSorter:
		brightfieldThreshold = 120
		brightfieldSizeThreshold = 100
		fluorescenceThreshold = 0
		fluorescenceSizeThreshold = 50
		# sortingDirection: 1 = positive global x direction, 
		# -1 = neg.
		dragDirection = -1
		isDraggingAtCenter = True
		# Drag velocities in meters per second: the first entry defines
		# the maximum velocity, the second (optional) entry the minimal
		# velocity, and the third (optional) entry an 
		# acceleration in m/s^2
		dragVelocities = [10e-6, 300e-6, 800e-6]
		autoFlowVelocity = False
		flowVelocity = -50e-6
		# trapParkingCoordinates in global coordinates
		trapParkingCoordinates = N.array([[-300e-6],[0e-6]])
		# name of the VTK polygon that marks a particle in display
		particleMarkerName = 'particleMarker'
		particleMarkerColor = (0,1,0,0.3)
		particleMarkerSize = 14
		contourMarkerName = 'contourMarker'
		contourMarkerColor = (0,0,1,0.3)
		contourMarkerSize = 20
		classificationMarkerName = 'classificationMarker'
		classificationMarkerColor = (1,0,0,0.5)
		classificationMarkerSize = 20
		classificationTextName = 'classificationText'
		classificationSound = False
		flowMarkerName = 'flowMarker'
		flowMarkerColor = (0.,0.,0.)
		trapPathMarkerName = 'trapPathMarker'
		trapPathMarkerColor = (0,0,1,0.5)
		registerMarkerName = 'registerMarker'
		registerMarkerColor = (0,1,0,0.3)
		numberOfSamples = 2000
		sampleRate = 2000
		contourFactor = 0.9
	
	class STIRFMicroscope:
		laserMaxPower = Devices.Laser.STIRF_AOTF.maxPower
		measurementRegionHam = None
		measurementRegionPros = [1e-6 * N.array([37.83, 41.168, 0]), \
								 1e-6 * N.array([-41.69, -64.24, 0.0]), \
		 						 1e-6 * N.array([0.45,0.45,0.45])]
		hologramSize = (768, 1024)
		
		generalPath = 'D:\\Philipp\\to load for MicPy\\h5 holos\\general'
		generalHoloList = ['black', 'corrHolo', 'corrHolo_new']
		generalHoloListCorr = ['k-vert_alignment', 'singleSpot0deg', 'sixSpots']
		STIRFpath = 'D:\\Philipp\\to load for MicPy\\h5 holos\\STIRF'
		STIRFHoloList = ['k-minus60_phase000', 'k-minus60_phase120', \
			'k-minus60_phase240', 'k-hori_phase000', 'k-hori_phase120', \
			'k-hori_phase240', 'k-plus60_phase000', 'k-plus60_phase120', \
			'k-plus60_phase240']
		TIRDFpath = 'D:\\Philipp\\to load for MicPy\\h5 holos\\TIRDFchangeDir'
		TIRDFHoloList = ['singleSpot_6pp_0deg', 'singleSpot_6pp_60deg', \
						 'singleSpot_6pp_120deg', 'singleSpot_6pp_180deg', \
						 'singleSpot_6pp_240deg', 'singleSpot_6pp_300deg']
		class focusParams:
			positionRange = 3.e-6
			threshold = 100
			hologram = 'singleSpot_6pp_0deg'
			refocusLaserPower = 0.1 
			refocusExpTime = 100.e-3
			autofocusZstep = 80.e-9
			autofocusZrange = 480.e-9
			autofocusLaserPower = 2.
			autofocusExpTime = 0.1
			autofocusOffset = 200
		

class Positioners:
	class DummyGalvos:
		channels = (0,1)
		# since the galvos have a cutoff-frequency of roughly
		# 1kHz, a sample rate of 10kHz should be sufficient:
		sampleRate = 10000
		numberOfSamples = 10000

		# The following dictonary connects a movement like
		# 'right' to a set of position changes like
		# (0, -1, 0) corresponding to x, y, z.
		directions = {
			'right' : N.array((0, -1, 0)),
			'left' : N.array((0, 1, 0)),
			'front' : N.array((-1, 0, 0)),
			'back' : N.array((1, 0, 0)),
			'up' : N.array((0, 0, 0)),
			'down' : N.array((0, 0, 0))}
		
		# limit coordinates to 20e-6 meters:
		coordinateRanges = \
			N.array(((-1, -1, -1), (1, 1, 1))) * 20e-6
		
		# limit output voltages to 10 Volts:
		dataRanges = N.array(((-1, -1, 0), (1, 1, 0))) * 10.0
		lateralCenterPosition = N.array([0e-6, 0e-6])
		sliderInversion = [True, True, False] 
		coordinateToChannelMapping = N.matrix([
			[-369430, -102182, 0],
			[-102182, 369430, 0],
			[0, 0, 1]])
		calibrationVoltages = N.array([[0,2.0,0],[0,0,2.0]])

	class DummyPiezo:
		coordinateRanges = N.array(((0, 0, 0), (1, 2, 3))) * 1e-6
		coordinateToChannelMapping = N.matrix([ \
			[0, 1.0, 0], \
			[1.0, 0, 0], \
			[0, 0, 1.0]]) * 2 ** 16 / 80e-6
		dataRanges = N.array(((0, 0, 0), (1, 1, 1))) * \
			(2 ** 16 - 1)
		sliderInversion = [True, False, False]
		lateralCenterPosition = N.array((0.5e-6, 1e-6))
		directions = {
			'right' : N.array((0, -1, 0)),
			'left' : N.array((0, 1, 0)),
			'front' : N.array((-1, 0, 0)),
			'back' : N.array((1, 0, 0)),
			'up' : N.array((0, 0, 1)),
			'down' : N.array((0, 0, -1))}		 
		responseTime = 50e-3

	class AnalogPositioner:
		class PfmEmbl:
			class LaserPositioner:
				maxSpeed = 4e-6
			class LaserPower:
				device = 2
				channels = [3]
				sampleRate = 1000 #?
				numberOfSamples = 1000 #?
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0,)),
					'left' : N.array((0,)),
					'front' : N.array((0,)),
					'back' : N.array((0,)),
					'up' : N.array((1,)),
					'down' : N.array((-1,))}
				
				# limit coordinates to 20e-6 meters:
				coordinateRanges = \
					N.array(((0, ), (1, )))
				
				# limit output voltages to 0 - 10 Volts:
				dataRanges = N.array(((0, ), (0.5, ))) * 1.0
				lateralCenterPosition = N.array([0])
				sliderInversion = [False]
				coordinateToChannelMapping = N.matrix([
					[0.5/1.0]])
				coordinateOffset = N.array([0])
				calibrationVoltages = N.array([[0,0,0]])
										
			class Galvos(LaserPositioner):
				device = 2
				channels = (0,1)
				# since the galvos have a cutoff-frequency of roughly
				# 1kHz, a sample rate of 10kHz should be sufficient:
				sampleRate = 10000
				numberOfSamples = 10000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0, -1)),
					'left' : N.array((0, 1)),
					'front' : N.array((-1, 0)),
					'back' : N.array((1, 0)),
					'up' : N.array((0, 0)),
					'down' : N.array((0, 0))}
				
				# limit coordinates to 20e-6 meters:
				coordinateRanges = \
					N.array(((-1, -1), (1, 1))) * 30e-6
				
				# limit output voltages to 10 Volts:
				dataRanges = N.array(((-1, -1), (1, 1))) * 10.0
				lateralCenterPosition = N.array([0e-6, 0e-6])
				sliderInversion = [True, True] 
				coordinateToChannelMapping = N.matrix([
					[-79260.91527708, 279744.40686027],
					[-289069.22042227, -79260.91527708]])
				coordinateOffset = N.zeros(2)
				calibrationVoltages = N.array([[0,2.0,0],[0,0,2.0]])
				responseTime = 1e-3
				
			class GalvosWithPowerModulation(LaserPositioner):
				device = 2
				channels = (0,1,2)
				# since the galvos have a cutoff-frequency of roughly
				# 1kHz, a sample rate of 10kHz should be sufficient:
				sampleRate = 10000
				numberOfSamples = 10000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0, -1, 0)),
					'left' : N.array((0, 1, 0)),
					'front' : N.array((-1, 0, 0)),
					'back' : N.array((1, 0, 0)),
					'up' : N.array((0, 0, 1)),
					'down' : N.array((0, 0, -1))}
				
				# limit coordinates to 20e-6 meters:
				coordinateRanges = \
					N.array(((-30e-6, -30e-6, 0.0), \
							(30e-6, 30e-6, 200e-3))) 
				
				# limit output voltages to 10 Volts:
				dataRanges = N.array(((-10.0, -10.0, -0.09), \
									(10.0, 10.0, 3.06)))
				lateralCenterPosition = N.array([0e-6, 0e-6])
				sliderInversion = [True, True, True] 
				coordinateToChannelMapping = N.matrix([
					[-79260.91527708, 279744.40686027, 0],
					[-289069.22042227, -79260.91527708, 0],
					[0, 0, -15.75]])
				coordinateOffset = N.array([0, 0, -0.1942])
				calibrationVoltages = N.array([[0,2.0,0],[0,0,2.0]])
				responseTime = 1e-3
				coordinateNames = ['x', 'y', 'I']
				
			class GalvosWithPowerModulationAndPiezo(LaserPositioner):
				device = 2
				channels = (0,1,2,3)
				# since the galvos have a cutoff-frequency of roughly
				# 1kHz, a sample rate of 10kHz should be sufficient:
				sampleRate = 10000
				numberOfSamples = 10000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0, -1, 0, 0)),
					'left' : N.array((0, 1, 0, 0)),
					'front' : N.array((-1, 0, 0, 0)),
					'back' : N.array((1, 0, 0, 0)),
					'up' : N.array((0, 0, 1, 0)),
					'down' : N.array((0, 0, -1, 0)),
					'PiezoUp' : N.array((0, 0, 0, 1)),
					'PiezoDown' : N.array((0, 0, 0, -1))}
				
				# limit coordinates to 20e-6 meters:
				coordinateRanges = \
					N.array(((-30e-6, -30e-6, 0.036, -8e-6), \
							(30e-6, 30e-6, 180e-3, 8e-6))) 
				
				# limit output voltages to 10 Volts:
				dataRanges = N.array(((-10.0, -10.0, 0.44, -1), \
									(10.0, 10.0, 3.6, 1)))
				lateralCenterPosition = N.array([0e-6, 0e-6])
				sliderInversion = [True, True, True] 
				coordinateToChannelMapping = N.matrix([
					[-79260.91527708, 279744.40686027, 0, 0],
					[-289069.22042227, -79260.91527708, 0, 0],
					[0, 0, -21.82, 0],
					[0, 0, 0, 125000]])
				coordinateOffset = N.array([0, 0, -0.2009, 0])
				calibrationVoltages = N.array([[0,2.0,0],[0,0,2.0]])
				responseTime = 1e-3
				coordinateNames = ['x', 'y', 'I', 'P']
				
			class AnalogPiezo(LaserPositioner):
				device = 2
				channels = [3]
				# since the galvos have a cutoff-frequency of roughly
				# 1kHz, a sample rate of 10kHz should be sufficient:
				sampleRate = 10000
				numberOfSamples = 10000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0,)),
					'left' : N.array((0,)),
					'front' : N.array((0,)),
					'back' : N.array((0,)),
					'up' : N.array((1)),
					'down' : N.array((-1))}
				
				# limit coordinates to 20e-6 meters:
				coordinateRanges = \
					N.array(([-8e-6], [8e-6])) 
				
				# limit output voltages to 10 Volts:
				dataRanges = N.array(([-1], [1]))
				lateralCenterPosition = N.array([0])
				sliderInversion = [True] 
				coordinateToChannelMapping = N.matrix([[125000]])
				coordinateOffset = N.array([0])
				calibrationVoltages = N.array([[0,0,0]])
#				responseTime = 1e-3
				coordinateNames = ['P']

			class AODWithPowerModulation(LaserPositioner):
				device = 2
				channels = (0, 1, 2)
				sampleRate = 100000
				numberOfSamples = 100000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0, -1, 0)),
					'left' : N.array((0, 1, 0)),
					'front' : N.array((-1, 0, 0)),
					'back' : N.array((1, 0, 0)),
					'up' : N.array((0, 0, 1)),
					'down' : N.array((0, 0, -1))}
				
				# limit coordinates to 20e-6 meters:
				coordinateRanges = \
					N.array(((-1, -1, 210), (1, 1, 14000))) * 20e-6
				# limit output voltages to 10 Volts:
				dataRanges = N.array(((0, 0, 0), (1, 1, 0.5))) * 10.0
				lateralCenterPosition = N.array([0e-6, 0e-6])
				sliderInversion = [True, True, True] 
				coordinateToChannelMapping = N.matrix([
					[   -7.69808372e+03,   2.20036893e+05, 0],
           	    	[-2.18112372e+05,   3.84904186e+03, 0],
         	        [0,	0, 17.883968810358393]])
				coordinateOffset = N.array([-2.25368750e-05,   2.19350000e-05, -0.0042])
				calibrationVoltages = N.array( \
					[[5.0, 7.0, 3.0],[7.0, 3.0, 3.0]])
				coordinateNames = ['x', 'y', 'I']

			class AODWithPowerModulationDirectVoltageOutput( \
				AODWithPowerModulation):
				## Same as AODWithPowerModulation but the intensity output
				## is directly in Volt. 
		
				coordinateRanges = \
					N.array(((-1, -1, 0), (1, 1, 5 / 20e-6))) * 20e-6				
				dataRanges = N.array(((0, 0, 0), (1, 1, 0.5))) * 10.0
				coordinateToChannelMapping = N.matrix([
					[   -7.69808372e+03,   2.20036893e+05, 0],
           	    	[-2.18112372e+05,   3.84904186e+03, 0],
		 			[0,	0, 1]])
				coordinateOffset = N.array([-2.25368750e-05,   2.19350000e-05, 0])

			class AODWithGalvoAndPowerModulation(LaserPositioner):
				# Involves:	- position AOD x
				#			- position GALVO x and y
				#			- power modulation via Galvo
				
				device = 2
				channels = (0, 1, 2, 3)
				sampleRate = 100000
				numberOfSamples = 100000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0, -1, 0, 0)),
					'left' : N.array((0, 1, 0, 0)),
					'front' : N.array((-1, 0, 0, 0)),
					'back' : N.array((1, 0, 0, 0)),
					'up' : N.array((0, 0, 1, 0)),
					'down' : N.array((0, 0, -1, 0)),
					'Intup' : N.array((0, 0, 0, 1)),
					'Intdown' : N.array((0, 0, 0, -1))}
		
				
				# limit coordinates to 20e-6 meters:
				coordinateRanges = \
					N.array(((-1, -1.5, -1.5, 1800), (1, 1.5, 1.5, 9000))) * 20e-6
				
				# limit output voltages to 10 Volts:
				dataRanges = N.array(((0, -1, -1, 0.044), (1, 1, 1, 0.36))) * 10.0
				lateralCenterPosition = N.array([0e-6, 0e-6])
				sliderInversion = [True, True, True] 
				coordinateToChannelMapping = N.matrix([
					[-2.18112372e+05,   0, 0, 0],
           	    	[0, -79260.91527708, 279744.40686027, 0],
					[0, -289069.22042227, -79260.91527708, 0],
					[0, 0, 0, -21.82]])
				coordinateOffset = N.array([-2.25368750e-05, 3e-6, 1e-6, -0.2009])
				calibrationVoltages = N.array( \
					[[5.0, 7.0, 3.0],[7.0, 3.0, 3.0]])
				coordinateNames = ['AODx', 'GalvoX', 'GalvoY', 'I']
				
			class AODWithPowerModulationAndFb(LaserPositioner):
				device = 2
				channels = (0, 1, 2, 3)
				sampleRate = 100000
				numberOfSamples = 100000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0, -1, 0, 0)),
					'left' : N.array((0, 1, 0, 0)),
					'front' : N.array((-1, 0, 0, 0)),
					'back' : N.array((1, 0, 0, 0)),
					'up' : N.array((0, 0, 1, 0)),
					'down' : N.array((0, 0, -1, 0)),
					'up' : N.array((0, 0, 0, 1)),
					'down' : N.array((0, 0, 0, -1))}
				
				# limit coordinates to 20e-6 meters:
				coordinateRanges = \
					N.array(((-1, -1, 210, 0), (1, 1, 14000,100000000 ))) * 20e-6
				
				# limit output voltages to 10 Volts:
				dataRanges = N.array(((0, 0, 0, 0), (1, 1, 0.5, 0.5))) * 10.0
				lateralCenterPosition = N.array([0e-6, 0e-6])
				sliderInversion = [True, True, True] 
				coordinateToChannelMapping = N.matrix([
					[   -7.69808372e+03,   2.20036893e+05, 0, 0],
           	    	[-2.18112372e+05,   3.84904186e+03, 0, 0],
         	        [0,	0, 17.883968810358393, 0],
         	        [0,	0, 0, 1]])
				coordinateOffset = N.array([-2.25368750e-05,   2.19350000e-05, -0.0042, 0])
				calibrationVoltages = N.array( \
					[[5.0, 7.0, 3.0],[7.0, 3.0, 3.0]])
				coordinateNames = ['x', 'y', 'I', 'Uavg']
				
			class AOD(LaserPositioner):
				device = 2
				channels = (2, 3)
				sampleRate = 100000
				numberOfSamples = 100000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0, -1)),
					'left' : N.array((0, 1)),
					'front' : N.array((-1, 0)),
					'back' : N.array((1, 0)),
					'up' : N.array((0, 0)),
					'down' : N.array((0, 0))}
				
				# limit coordinates to 20e-6 meters:
				coordinateRanges = \
					N.array(((-1, -1), (1, 1))) * 20e-6
				
				# limit output voltages to 10 Volts:
				dataRanges = N.array(((0, 0), (1, 1))) * 10.0
				lateralCenterPosition = N.array([0e-6, 0e-6])
				sliderInversion = [True, True, False]
				coordinateToChannelMapping = N.matrix([
					[  -5447.8544987 ,  266944.8704364],
               [-254233.20993943,   -3631.90299913]
               ])
				coordinateOffset = N.array([-1.993e-5, 1.832e-5])
				calibrationVoltages = N.array( \
					[[5.0, 7.0, 3.0],[7.0, 3.0, 3.0]])
			
			class AODWithPowerModulationAndPiezo(LaserPositioner):
				device = 2
				channels = (0,1,2,3)
				sampleRate = 100000
				numberOfSamples = 100000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0, -1, 0, 0)),
					'left' : N.array((0, 1, 0, 0)),
					'front' : N.array((-1, 0, 0, 0)),
					'back' : N.array((1, 0, 0, 0)),
					'up' : N.array((0, 0, 1, 0)),
					'down' : N.array((0, 0, -1, 0)),
					'PiezoUp' : N.array((0, 0, 0, 1)),
					'PiezoDown' : N.array((0, 0, 0, -1))}
				
				# limit coordinates to 20e-6 meters:
				coordinateRanges = \
					N.array(((-20e-6, -20e-6, 0.0042, -8e-6), \
							(20e-6, 20e-6, 280e-3, 8e-6))) 
				
				# limit output voltages to 10 Volts:
				dataRanges = N.array(((0, 0, 0, -0.1), (1, 1, 0.5, 0.1))) * 10.0
				lateralCenterPosition = N.array([0e-6, 0e-6])
				sliderInversion = [True, True, True] 
				coordinateToChannelMapping = N.matrix([
					[  -3423.99501466,  208863.69589446, 0, 0],
					[-204298.36920824,    1141.33167155, 0, 0],
					[0,	0, 17.883968810358393, 0],
					[0, 0, 0, 125000]])
				coordinateOffset = N.array([-1.99300000e-05,   \
													1.83200000e-05, -0.0042, 0])
				calibrationVoltages = N.array( \
					[[5.0, 7.0, 3.0, 0],[7.0, 3.0, 3.0, 0]])
				coordinateNames = ['x', 'y', 'I', 'P']
				
		class LabA2:
			class Galvos:
				device = 3
				channels = (0,1)
				# since the galvos have a cutoff-frequency of roughly
				# 1kHz, a sample rate of 10kHz should be sufficient:
				sampleRate = 200
				numberOfSamples = 100
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0, -1)),
					'left' : N.array((0, 1)),
					'front' : N.array((-1, 0)),
					'back' : N.array((1, 0)),
					'up' : N.array((0, 0)),
					'down' : N.array((0, 0))}
				
				# limit coordinates to 20e-6 meters:
				coordinateRanges = \
					N.array(((-1, -1), (1, 1))) * 300e-6
				
				# limit output voltages to 2.5 Volts:
				dataRanges = N.array(((-1., -1.), (1., 1.))) * 5.0
				lateralCenterPosition = N.array([0e-6, 0e-6])
				sliderInversion = [True, True]
				coordinateToChannelMapping = N.matrix( \
					[[-11551.86287429,     58.52980447],
        			[  -144.03819045, -11969.34501491]])
#					[1.0, 0],
#					[0, 1.0]])*10.0/40.0*1e6	# Grad
				# misalignment of mirrors is corrected with offset position
				# offset = N.asarray(scanner.singleOutput.data.T * \
				# scanner.coordinateToChannelMapping.I).flatten()
				coordinateOffset = N.array( \
					[ -1.23809524e-05,  -4.95312500e-05]) 
				calibrationVoltages = N.array( \
					[[0,  1.5,  0],
       				[0,  0, 1.5]])
				responseTime = 1e-3
			class GalvosFrontport(Galvos):
				coordinateToChannelMapping = N.matrix([ \
					[-11649.92550584,     28.83644927],
        			[  -230.69159418, -11880.61710001]])
				coordinateOffset = N.array( \
					[  2.18750000e-06,  -3.75000000e-05])
			class GalvosMarkus(Galvos):
				coordinateOffset = N.array( \
					[  4.49137477e-06,  -3.78232717e-05])
#					[ -5.81715440e-05,  -2.96243919e-06])
				calibrationVoltages = N.array([
					[ 0.87195651,  1.30929451,  1.12049607],
       				[ 0.35943293,  0.36746963, -0.23154827]])
				coordinateToChannelMapping = N.matrix([
					[ -1.90634421e+04,  -1.06433866e+00],
        			[ -1.83981425e+02,  -1.92705458e+04]])
			
			class AOD2channels:
				#device = 2
				#channels = (2, 3)
				device = 2
				channels = (0, 1)
				# Since the access time for changes in the ultra sonic
				# frequency that have to cross the maximum allowed beam
				# diameter is approx. 10*10^-6s, a sample rate of 1MHz seems
				# to be appropriate.
				sampleRate = 1000000
				numberOfSamples = 1000000
		
				# The following dictionary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0, 0) corresponding to x, y, xInt, yInt.
				directions = {
					'right' : N.array((0, -1, 0)),
					'left' : N.array((0, 1, 0)),
					'front' : N.array((-1, 0, 0)),
					'back' : N.array((1, 0, 0)),
					'up' : N.array((0, 0, 1)),
					'down' : N.array((0, 0, -1))}
				
				# limit coordinates to +/- 60e-6 meters:
				coordinateRanges = \
					N.array(((-60e-6, -60e-6), (60e-6, 60e-6)))
				
				# limit output voltages
				dataRanges = N.array(((0, 0), (10., 10.)))
				lateralCenterPosition = N.array([0e-6, 0e-6])
				sliderInversion = [True, True, True]
				
				# self.coordinateToChannelMapping * (self.coordinateOffset + position)
				coordinateToChannelMapping = N.matrix([ \
					[ 96746.65653582, -10537.79758976],\
      				[-12577.06534966, -99630.08630323]])
				coordinateOffset = N.array( \
					[  3.25705882e-05,  -4.16504951e-05])
				calibrationVoltages = N.array( \
					[[0,  0],
       				[0.5,  0.5]])
				responseTime = 1e-3
					
			class AnalogMCLPiezo:
				device = 2
				channels = (0,1,2)
				sampleRate = 1000
				numberOfSamples = 1000
				directions = {
					'right' : N.array((0, -1, 0)),
					'left' : N.array((0, 1, 0)),
					'front' : N.array((-1, 0, 0)),
					'back' : N.array((1, 0, 0)),
					'up' : N.array((0, 0, 1)),
					'down' : N.array((0, 0, -1))}
				coordinateRanges = N.array( \
					[[ 0.        ,  0.        ,  0.        ],
       				[ 301.36e-6,  301.69e-6,  301.62e-6]])
				dataRanges = N.array( \
					[[-10.0, -10.0, -10.0], \
					[10.0, 10.0, 10.0]])
				lateralCenterPosition = N.array([150.68e-6, 150.85e-6])
				sliderInversion = [True, True, True] 
				coordinateToChannelMapping = N.matrix( \
					[[0, 10./301.69e-6, 0],
					[10./301.36e-6, 0, 0],
					[0, 0, 10./301.62e-6]])
				coordinateOffset = N.array([0, 0, 0])
				calibrationVoltages = N.array([[0,2.0,0],[0,0,2.0]])
				axialStartPosition = 150e-6
				responseTime = 30e-3
				coordinateNames = ['x', 'y', 'z']
			
			class AnalogMCLPiezoXY:
				device = 2
				channels = (2,3)
				sampleRate = 1000
				numberOfSamples = 1000
				directions = {
					'right' : N.array((0, -1)),
					'left' : N.array((0, 1)),
					'front' : N.array((-1, 0)),
					'back' : N.array((1, 0)),
					'up' : N.array((0, 0)),
					'down' : N.array((0, 0))}
				coordinateRanges = N.array( \
					[[ 0.        ,  0.],
       				[ 301.36e-6,  301.69e-6]])
				dataRanges = N.array( \
					[[-10.0, -10.0], \
					[10.0, 10.0]])
				lateralCenterPosition = N.array([150.68e-6, 150.85e-6])
				sliderInversion = [True, True, True] 
				coordinateToChannelMapping = N.matrix( \
					[[0, 10./301.69e-6],
					[10./301.36e-6, 0]])
				coordinateOffset = N.array([0, 0])
				calibrationVoltages = N.array([[0,2.0],[0,0]])
				responseTime = 30e-3
				coordinateNames = ['x', 'y']
		
		class LabA3:
			class MTA2Xanalog:
				device = 1
				channels = (0,1)
				# since the galvos have a cutoff-frequency of roughly
				# 1kHz, a sample rate of 10kHz should be sufficient:
				sampleRate = 10000
				numberOfSamples = 10000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((1, 0)),
					'left' : N.array((-1, 0)),
					'front' : N.array((0, 1)),
					'back' : N.array((0, -1)),
					'up' : N.array((0, 0)),
					'down' : N.array((0, 0))}
				
				# limit coordinates to 20e-6 meters:
				#coordinateRanges = \
					#N.array(((-5, -5),\
					#		 (5, 5)))*1e-6
				#coordinateRanges = N.array(((  -0.01e-05,  -0.07e-05),
				#						   (  -2.5e-05,  -2.0e-05)))
				coordinateRanges = N.array(((  1.245e-005,  0.965e-005),
        								   (  -1.245e-005,  -0.965e-005)))
				
				# limit output voltages to 0 - 10 Volts:
				dataRanges = N.array(((0, 0), (1, 1))) * 10.0
				lateralCenterPosition = N.array([ 0, 0])
				sliderInversion = [False, False] 
				#coordinateToChannelMapping = N.matrix([[1.0, 0],[0, 1.0]])*1e6
				#coordinateToChannelMapping = N.matrix([[1,  0],\
				#								[	0, 1]])*1e6				
				coordinateToChannelMapping = N.matrix([[-347990.54262165,   -7643.8139901 ],\
        									[  12608.35299354, -491752.03336326]])
				
				
				#([[16134.45372988, -472773.10697439],
				#									[-330756.30146259, -8151.26046508]])
				#
				
				#coordinateOffset = N.array([0,0])*1e-6
				coordinateOffset = N.array([ -1.255e-05,  -1.035e-005])

				#calibrationVoltages = N.array([[5.0, 7.0,5.0],[5.0, 5.0,7.0]])
				calibrationVoltages = N.array( \
					[[5.0, 2.0, 8.0],[5.0, 8.0, 9.0]])
			class MTA2XanalogWithPower:
				device = 1
				channels = (0,1,3)
				# since the galvos have a cutoff-frequency of roughly
				# 1kHz, a sample rate of 10kHz should be sufficient:
				sampleRate = 10000
				numberOfSamples = 10000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0, -1)),
					'left' : N.array((0, 1)),
					'front' : N.array((-1, 0)),
					'back' : N.array((1, 0)),
					'up' : N.array((0, 0)),
					'down' : N.array((0, 0))}
				
				# limit coordinates to 20e-6 meters:
				#coordinateRanges = \
					#N.array(((-5, -5),\
					#		 (5, 5)))*1e-6
				#coordinateRanges = N.array(((  -0.01e-05,  -0.07e-05),
				#						   (  -2.5e-05,  -2.0e-05)))
				# laser power parameters:
				maxPower = 145.0 # mW
				calibration = -19.328 # mW/V Must be negative in the current configuration
				voltageOffset = -0.0227

				coordinateRanges = N.array(((  1.245e-005,  0.965e-005,   0),
        								   (  -1.245e-005,  -0.965e-005,   maxPower)))

				# limit output voltages to 0 - 10 Volts:
				dataRanges = N.array(((0, 0, -0.75), (1, 1, 0))) * 10.0
				lateralCenterPosition = N.array([ 0, 0])
				sliderInversion = [False, False, False] 
				#coordinateToChannelMapping = N.matrix([[1.0, 0],[0, 1.0]])*1e6
				#coordinateToChannelMapping = N.matrix([[1,  0],\
				#								[	0, 1]])*1e6				
				coordinateToChannelMapping = N.matrix([[-347990.54262165,   -7643.8139901, 0 ],\
        									[  12608.35299354, -491752.03336326, 0],\
        									[  0, 0, 1/calibration]])
				
				#([[16134.45372988, -472773.10697439],
				#									[-330756.30146259, -8151.26046508]])
				#
				
				#coordinateOffset = N.array([0,0])*1e-6
				coordinateOffset = N.array([ -1.255e-05,  -1.035e-005, voltageOffset])

				#calibrationVoltages = N.array([[5.0, 7.0,5.0],[5.0, 5.0,7.0]])
				calibrationVoltages = N.array( \
					[[5.0, 2.0, 8.0],[5.0, 8.0, 9.0]])
				coordinateNames = ['x', 'y', 'I']
				
			class Mipos100:
				device = 1
				channels = [2]
				# since the galvos have a cutoff-frequency of roughly
				# 1kHz, a sample rate of 10kHz should be sufficient:
				sampleRate = 1000
				numberOfSamples = 1000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0,)),
					'left' : N.array((0,)),
					'front' : N.array((0,)),
					'back' : N.array((0,)),
					'up' : N.array((1,)),
					'down' : N.array((-1,))}
				
				# limit coordinates to 20e-6 meters:
				coordinateRanges = \
					N.array(((0, ), (1, ))) * 100e-6
				
				# limit output voltages to 0 - 10 Volts:
				dataRanges = N.array(((0, ), (1, ))) * 10.0
				lateralCenterPosition = N.array([60e-6])
				sliderInversion = [False]
				coordinateToChannelMapping = N.matrix([
					[100000.0]])
				coordinateOffset = N.array([[0]])
				calibrationVoltages = N.array([[0,0,0]])
		
		class LabA4:
			class GalvoMirror:
				device = 1
				channels = [2]
				# since the galvo has a cutoff-frequency of roughly
				# 3kHz, a sample rate of 20kHz should be sufficient:
				sampleRate = 20000
				numberOfSamples = 20000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((1,)), 'left' : N.array((-1,)),
					'front' : N.array((0,)), 'back' : N.array((0,)),
					'up' : N.array((0,)), 'down' : N.array((0,))}
				
				# limit coordinates to 400e-6 meters:
				coordinateRanges = N.array(((-1, ), (1, ))) * 200e-6
				
				# limit output voltages to -3.0 - +3.0 Volts:
				lateralCenterPosition = N.array([0])
				sliderInversion = [False]
				coordinateToChannelMapping = N.matrix([[1789.68]])
				#coordinateToChannelMapping = N.matrix([[1692.0]])
				# equivalent to the inverse of the slope of the lateral 
				# beam position vs. the voltage, which is 591um/V
				# --> 0.001692047377326565143824027072758 V/um
				# Unit is V pro Meter
				# from this, the datarange can be computed
				# to be 200e-6m*1692V/m=0.3384V
				# or be set to the max that can be applied to
				# the galvo
				dataRanges = N.array(((-3.0, ), (3.0, ))) 
				#
				coordinateOffset = N.array([0])
				calibrationVoltages = N.array([[-0.15, -0.1, -0.05, \
					0, 0.05, 0.1, 0.15]])
			
			class PJnanoSX400cap:
				device = 1
				channels = [0]
				# since the piezo has a cutoff-frequency of roughly
				# 3kHz, a sample rate of 20kHz should be sufficient:
				sampleRate = 20000
				numberOfSamples = 20000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0,)),
					'left' : N.array((0,)),
					'front' : N.array((0,)),
					'back' : N.array((0,)),
					'up' : N.array((1,)),
					'down' : N.array((-1,))}
				
				# limit coordinates to 20e-6 meters:
				coordinateRanges = \
					N.array(((0, ), (1, ))) * 320e-6
				
				# limit output voltages to 0 - 10 Volts:
				dataRanges = N.array(((0, ), (10.0, )))
				lateralCenterPosition = N.array([0])
				sliderInversion = [False]
				coordinateToChannelMapping = N.matrix([[31125]])
				# equivalent to 10V needed to displace 320um
				# Unit is V pro Meter
				coordinateOffset = N.array([0])
				calibrationVoltages = N.array([[0,-0.2,0.2]])				

		class BioMiserb:
			class Newport_FSM300:
				device = 1
				channels = [2,3]
				# since the galvo has a cutoff-frequency of roughly
				# 1kHz, a sample rate of 25kHz should be sufficient:
				sampleRate = 25000
				numberOfSamples = 1000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((1,0)), 'left' : N.array((-1,0)),
					'front' : N.array((0,-1)), 'back' : N.array((0,1)),
					'up' : N.array((0,0)), 'down' : N.array((0,0))}
				
				# limit coordinates to 400e-6 meters:
				#coordinateRanges = N.array(((-1.0,-1.0), (1.0,1.0))) * 40e-3# Cris ol limit to +- 40mRad
				coordinateRanges = N.array(((-1.0,-1.0), (1.0,1.0))) * 300e-6#limit to +- 300um (actual FOV: +-167.5um)
				
				# limit output voltages to -10.0 - +10.0 Volts:
				lateralCenterPosition = N.array([10, -10])*1E-6
				sliderInversion = [False,False]
				
				#old values by PSim
				#coordinateToChannelMapping = N.matrix([[3381.67,0],[0,3381.67]])#V/rad  ##N.matrix([[1789.68]])
				#coordinateToChannelMapping = N.matrix([[190.84,0],[0,190.84]])# Cris old: V/rad
				coordinateToChannelMapping = N.matrix([[12362.646363211587,0],[0,17684.68007015406]]) # Cris new: V/m
				
				#coordinateToChannelMapping = N.matrix([[1692.0]])
				# equivalent to the inverse of the slope of the lateral 
				# beam position vs. the voltage, which is 591um/V
				# --> 0.001692047377326565143824027072758 V/um
				# Unit is V pro Meter
				# from this, the datarange can be computed
				# to be 200e-6m*1692V/m=0.3384V
				# or be set to the max that can be applied to
				# the galvo
				dataRanges = N.array(((-10.0,-10.0), (10.0,10.0))) 
				
				#
				coordinateOffset = N.array([0,0])
				
				#What's that for??
				calibrationVoltages = N.array([[1.0, -1.0],[1.0, -1.0]])
		
		class STIRF:
			class Mipos100:
				device = 1
				channels = [0]
				# since the galvos have a cutoff-frequency of roughly
				# 1kHz, a sample rate of 10kHz should be sufficient:
				sampleRate = 1000
				numberOfSamples = 1000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0,)),
					'left' : N.array((0,)),
					'front' : N.array((0,)),
					'back' : N.array((0,)),
					'up' : N.array((1,)),
					'down' : N.array((-1,))}
				
				# limit coordinates to 20e-6 meters:
				coordinateRanges = \
					N.array(((0, ), (1, ))) * 100e-6
				
				# limit output voltages to 0 - 10 Volts:
				dataRanges = N.array(((0, ), (1, ))) * 10.0
				lateralCenterPosition = N.array([50e-6])
				sliderInversion = [False]
				coordinateToChannelMapping = N.matrix([
					[100000.0]])
				coordinateOffset = N.array([[0]])
				calibrationVoltages = N.array([[0,0,0]])
			
	class JenaPiezo:
		# The following dictonary connects a movement like
		# 'right' to a set of position changes like
		# (0, -1, 0) corresponding to x, y, z.
		directions = {
			'right' : N.array((0, -1, 0)),
			'left' : N.array((0, 1, 0)),
			'front' : N.array((-1, 0, 0)),
			'back' : N.array((1, 0, 0)),
			'up' : N.array((0, 0, 1)),
			'down' : N.array((0, 0, -1))}
		baudrate = 9600
		# The channel mapping controls how coordinates in
		# x, y, z are connected to the three channels of the
		# piezo driver.
		# The ratio between distance in meters and the value
		# that has to be send to the driver is 2^16 / 80um in
		# each channel.
		coordinateToChannelMapping = N.matrix([ \
			[0, 1, 0], \
			[1, 0, 0], \
			[0, 0, 1]]) * 2 ** 16 / 80e-6
		# ranges per channel
		dataRanges = N.array(((0, 0, 0), (1, 1, 1))) * \
			(2 ** 16 - 1)
		# ranges per coordinate
		coordinateRanges = N.array(((0, 0, 0), (1, 1, 1))) * \
			79.998e-6
		# This defines if the sliders in the associated
		# PositionerControlWindow shall be inverted (coordinatewise)
		sliderInversion = [True, True, True]
		lateralCenterPosition = N.array([40e-6, 40e-6])
		axialStartPosition = 53e-6
		responseTime = 50e-3
	
	class MCLPiezo:
		class LabA2:
			dllpath = 'C:\\Program Files\\Mad City Labs\\NanoDrive\\Madlib.dll'
			#Serial Number of NanoDrive for a unique identification of device
			serial= 1950
			
			# This defines if the sliders in the associated
			# PositionerControlWindow shall be inverted (coordinatewise)
			sliderInversion = [True, True, True]
			directions = {
				'right' : N.array((0, -1, 0)),
				'left' : N.array((0, 1, 0)),
				'front' : N.array((-1, 0, 0)),
				'back' : N.array((1, 0, 0)),
				'up' : N.array((0, 0, 1)),
				'down' : N.array((0, 0, -1))}
			coordinateToChannelMapping = N.matrix( \
				[[1, 0, 0], \
				[0, 1, 0], \
				[0, 0, 1]]) * 1e6	
			# on different setups, the piezo table can be rotated 180
			# degree
			isRotated180Deg = True
			# if autoRanges is set to True, coordinateRanges and 
			# coordinateOffset are read from firmware
			autoRanges = True
			# Unlike the JenaPiezo, the MCLPiezo directly accepts position
			# data in micrometers
			# ranges per coordinate 
			coordinateRanges = N.array([[0., 0., 0.], \
       			[0.00030136, 0.00030169, 0.00030162]])
			coordinateOffset = coordinateRanges[1]
			# ranges per channel 
			dataRanges = N.array(((0.0, 0.0, 0.0), (0.0, 0.0, 0.0)))
			lateralCenterPosition = coordinateRanges[1, [0,1]] / 2.0
			# (or) lateralCenterPosition = N.array([0, 0])
			axialStartPosition = 150e-6
			responseTime = 50e-3
			calibrationVoltages = N.array( \
					[[1.0, 2.0, 1.0],[0.4, 1.6, 2.3]])
			waveNumberOfSamplesMax = 6666
			waveMilliseconds = (1./6, 5)
			
		class LabA3:
			dllpath = 'C:/Program Files/NanoDrive/Madlib.dll'
			#Serial Number of NanoDrive for a unique identification of device
			serial= 1949
			
			# This defines if the sliders in the associated
			# PositionerControlWindow shall be inverted (coordinatewise)
			sliderInversion = [True, True, True]
			directions = {
				'right' : N.array((0, -1, 0)),
				'left' : N.array((0, 1, 0)),
				'front' : N.array((-1, 0, 0)),
				'back' : N.array((1, 0, 0)),
				'up' : N.array((0, 0, 1)),
				'down' : N.array((0, 0, -1))}
			coordinateToChannelMapping = N.matrix( \
				[[1, 0, 0], \
				[0, 1, 0], \
				[0, 0, 1]]) * 1e6		
			# on different setups, the piezo table can be rotated 180
			# degree
			isRotated180Deg = False
			# if autoRanges is set to True, coordinateRanges and 
			# coordinateOffset are read from firmware
			autoRanges = True
			# Unlike the JenaPiezo, the MCLPiezo directly accepts 
			# position data in micrometers
			# ranges per coordinate 
			coordinateRanges = N.array(((0, 0, 0), \
			 (1, 1, 1))) * 1e-6
			coordinateOffset = N.array([[0], [0], [0]])
			# ranges per channel 
			dataRanges = N.array(((0.0, 0.0, 0.0), (0.0, 0.0, 0.0)))
			lateralCenterPosition = \
			 coordinateRanges[1, [0,1]] / 2.0
			# (or) lateralCenterPosition = N.array([0, 0])
			axialStartPosition = 170e-6
			# (or) axialStartPosition = 0
			responseTime = 50e-3
			calibrationVoltages = N.array( \
					[[1.0, 2.0, 1.0],[0.4, 1.6, 2.3]])
			waveNumberOfSamplesMax = 6666
			waveMilliseconds = (1./6, 5)
			
	class MCL_MTA2Xdigital:
		dllpath = 'C:/Program Files/NanoDrive/Madlib.dll'
		#Serial Number of NanoDrive for a unique identification of device
		serial = 1933

		# This defines if the sliders in the associated
		# PositionerControlWindow shall be inverted (coordinate wise)
		sliderInversion = [True, True]
		directions = {
			'right' : N.array((0, -1)),
			'left' : N.array((0, 1)),
			'front' : N.array((-1, 0)),
			'back' : N.array((1, 0)),
			'up' : N.array((0, 0)),
			'down' : N.array((0, 0))}
		coordinateToChannelMapping = N.matrix( \
				[[   2257.7610464 , -246378.17379387],\
				[-168880.52627049,    -912.51175479]])
		#	[[0, 5.23/2], \
		#	[5.18/2, 0]]) * 1e6	
		# if autoRanges is set to True, coordinateRanges and 
		# coordinateOffset are read from firmware
		autoRanges = False
		
		# ranges per coordinate 
		#coordinateRanges = N.array(((-1, -1), \
		#(1, 1))) * 1e-6
		coordinateRanges = N.array([[ -1.5e-05,  -1.0e-05],
								[  1.5e-05,   1.0e-05]])
		#N.array([[ -1.53416645e-05,  -1.51949946e-05],
		#[  1.53416645e-05,   1.51949946e-05]])
		coordinateOffset = N.array([ -1.52781799e-05, -1.07537711e-05])
		# ranges per channel 
		dataRanges = N.array(((0.0, 0.0), (5.23, 5.18)))
		
		lateralCenterPosition = N.array([0, 0])
		#(or) ...=(N.diff(coordinateRanges, 1, 0) / 2.0)[0,0:2]
		calibrationVoltages = N.array( \
					[[1.0, 2.0, 1.0],[0.4, 1.6, 2.3]])		
		waveNumberOfSamplesMax = 10000
		waveMilliseconds = (1./30, 5)
		
	class SMCI33Controller:
		"""These are settings for this controller AND the rotational
		stepping motor from Linos. Some values will be different for 
		another motor. """
		motor = '1'
		port = 'COM3'
		timeout = 1
		baudrate = 115200
		motorStepAngle = '18' # can be set to 9 (=0.9 deg) or 18 (=1.8 deg)
		stepMode = '4' ## Motor step mode is the fraction of a total step 
		## can be set to (1, 2, 4, 5, 8, 10, 16, 32, 64) 
		## for whole steps down to 64th steps
		maxFreq = 2000  ## Maximum speed for the rotation (in Hertz): integer 60-25000 (controller! not motor)
		minFreq = 1000  ## Minimum speed for the rotation (in Hertz): integer 60-25000 (controller! not motor)
		ramp = 2000  ## Ramp acceleration in Hz/ms: integer 1-65535 (controller! not motor)
						## Acceleration in Hz/ms = ( (3000.0 / sqrt((float)<parameter>))
						## - 11.7 )
						
		# The following dictonary connects a movement like
		# 'right' to a set of position changes like
		# (0, -1, 0) corresponding to x, y, z.
		directions = {
			'right' : N.array((-1)),
			'left' : N.array((1))}
		# The channel mapping controls how coordinates in
		# x, y, z are connected to the three channels of the
		# piezo driver.
		# The ratio between distance in meters and the value
		# that has to be send to the driver is 2^16 / 80um in
		# each channel.
		coordinateToChannelMapping = N.matrix([1]) * \
			 1 / ((float(motorStepAngle)/(10 * float(stepMode))) * 0.7)
		
		# ranges per channel
		dataRanges = N.array(((-1.0), (1.0))) * N.ceil(360.0 * \
				coordinateToChannelMapping[0,0])
		# ranges per coordinate
		coordinateRanges = N.array(((-1.0), (1.0))) * 360.0
		# This defines if the sliders in the associated
		# PositionerControlWindow shall be inverted (coordinatewise)
		sliderInversion = [True, True, True]
		lateralCenterPosition = N.array([0])
		
	class MotionController:
		class LabA4:
			#the Motion Controller controls a rotating positioner
			#for the infinite datarange or, the periodic datarange
			#between 0 and 360deg sliders make no sense...
			#the angle is displayed in degree
			
			nAxes = 1
			dllPath = None
			rs232Port = 0
			
			coordinateToChannelMapping = N.matrix( \
				[[1]])*1894.4 		
			#dataRanges = N.array(((0), (360))) * 1894.4
			coordinateRanges = N.array([[0],[360]])
			
		class BioMiserb:
			#the Motion Controller controls a rotating positioner
			#for the infinite datarange or, the periodic datarange
			#between 0 and 360deg sliders make no sense...
			#the angle is displayed in degree
			
			nAxes = 1
			dllPath = None
			rs232Port = 12
			
			coordinateToChannelMapping = N.matrix( \
				[[1]])*1894.4 		
			#dataRanges = N.array(((0), (360))) * 1894.4
			coordinateRanges = N.array([[0],[360]])
			
	class BioMiserb:
		class Mercury_C863_DCMotionController:
			szStagesNames = "M-110.1DG\nM-110.1DG\nM-110.1DG\n"
			nAxes             = 3
			dllPath 	= "C:/Program Files/PI/Mercury/PI_GCS2_DLL/PI_Mercury_GCS_DLL.dll"
			rs232Port	= 11 # use the system COM port no. here!! (at all other RS232 devices use system COM port no -1)  
			
			#coordinateRanges = N.array([[0,0,0],[5,5,5]])*1e-3 # max ranges
			
			sliderInversion = [True, False, False]
			directions = {
			'right' : N.array((0, 1, 0)),
			'left' : N.array((0, -1, 0)),
			'front' : N.array((-1, 0, 0)),
			'back' : N.array((1, 0, 0)),
			'up' : N.array((0, 0, -1)),
			'down' : N.array((0, 0, 1))}
			coordinateOffset = N.array([0.0,0.0,0.0])
			coordinateToChannelMapping = N.matrix( \
				[[1, 0, 0], \
				[0, 1, 0], \
				[0, 0, 1]])*1e3 		
			lateralCenterPosition = N.array([3, 3.55,1])*1.0e-3
			"""
			coordinateRanges = N.array([[2.1,1.0,0],[5,5,2]])*1e-3 # limits due to sample chamber and det objective
			dataRanges = N.array(((2.1,1.0,0.0), (5.0, 5.0, 2.0))) * 1.0
			"""
			coordinateRanges = N.array([[0,1.0,0],[5,5,2]])*1e-3 # limits due to sample chamber and det objective
			dataRanges = N.array(((0,1.0,0.0), (5.0, 5.0, 2.0))) * 1.0
			
			velocity = [1,1,1] #try max velocity of 1 mm/s first
	

class MultiPositioners:
	
	class NIDAQmxMultiPositioner:
		
		class LabA2:
			device = 3
			channels = (0, 1)
			ranges = N.array(((-1., 1.), (-1., 1.))) * 5.0
			positionsToVoltageMatrix = N.array( \
				[[-11551.86287429,     58.52980447, 	0],
        		[  -144.03819045, -11969.34501491, 		0],
        		[0, 0 , 0]])
			positionsOffset = N.array([[0], [0], [0]])
			voltageOffset = N.array([[0], [0], [0]])
	
	class SpatialLightModulator:
		
		class LabA2:
			displayPosition = (1680*2+1+(1920-1280)/2, 0)
			coordinateRanges = N.array( \
			 [[-1, 1], [-1, 1], [-1, 1]])*300e-6
			centerPosition = N.zeros((2,3))
			hologramName = 'SLM-Hologram'
			size = (1080, 1280)
			axisAngle = (0, N.tan(6./23))
			axisPosition = (540, 640)
			# windowPosition = (3690,0)
			bfpRadius = 450 # pixels
			firstOrderGratingPeriod = 0
			firstOrderGratingAngle = 0.
			apertureGratingPeriod = 5
			apertureGratingAngle = 180.
			clearPosition = N.array([[39e-6],[-6.3e-6],[0]])
			responseTime = 0.016
			waveLength = 1064e-9
			pixelSize = 8e-6
			focusingLength = 400e-3
			magnification = N.matrix( \
				[[2.05485680e+01, -1.29455979e+02, 0.00000000e+00],
				 [1.25346265e+02,  1.84937112e+01, 0.00000000e+00],
				 [9.36567389e-01, -4.06777776e+00, 1.41053261e+04]])
			checkWindowPosition = (970, 0)
			calculationMethod = 'SR'
	
	class SpatialLightModulatorOpenGL:
		
		class LabA2:
			displayPosition = (1680*2+1+(1920-1080)/2, 0)
			coordinateRanges = N.array( \
			 [[-1, 1], [-1, 1], [-1, 1]])*300e-6
			size = (1080, 1080)
			axisAngle = (0, N.tan(6./23))
			axisPosition = (540, 640)
			bfpRadius = 450 # pixels
			firstOrderGratingPeriod = 0
			firstOrderGratingAngle = 0.
			apertureGratingPeriod = 5
			apertureGratingAngle = 180.
			clearPosition = N.array([[39e-6],[-6.3e-6],[0]])
			waveLength = 1064e-9
			pixelSize = 8e-6
			focusingLength = 400e-3
			estimatedMagnification = 200./52.5*138.4/4.11
			magnification = N.array( \
				[[  -18.63242217,  -122.5970473 ,    0.],
		    	[  126.50433999,   -18.34129054,     0.],
		    	[    0.        ,     0.        ,  6744.34991656]])
	
	class MultiplexedAnalogPositioner:
		
		class LabA2:
			trajectoryName = 'AnalogPositioner'
		
		
			
class Theory:
	imageJpath = "C:/Program Files/ImageJ/imageJ.exe"

	class MiserbHoloMgrStartValues:
			grating488_period	= 4.0 
			grating488_angle	= 90.0
			grating543_period 	= 4.45
			grating543_angle	= 90.0
			grating633_period 	= 5.0
			grating633_angle	= 90.0
			gratingXXX_period 	= 4.0
			gratingXXX_angle	= 90.0
		
			lutMax488			= 210
			lutMax543			= 230
			lutMax633			= 255
			lutMaxXXX			= 210 
		
			axiconPeriod		= 10 
			sphericallensRadius	= 90
			sphericallensRmax	= 512
		
			ringmaskInnerRadius	= 10
			ringmaskOuterRadius	= 300
		
			randomCircMaskInnerRadius	= 10
			randomCircMaskOuterRadius	= 300
			randomCircMaskLp			= 10
			
class Display:
	class FigureNumbers:
		cameraCalibration = 101
		laserScannerCalibration = 107
		stiffnessCalibration = 108
		sensitivityCalibration = 109
	class FigureParameters:
		longFigureSize = (3, 8)
	colorsRGB = [(0.9,0,0), (0,0.8,0), (0,0,1), (0,0,0)]

class ScriptInterface:
	port = 25137
	socketMsgMaxLength = 256