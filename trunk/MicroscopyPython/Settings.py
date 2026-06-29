import numpy as N
from MicroscopyPython import Definitions as Defs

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
		
	class AndorNeo:
		dllPath = 'C:/Program Files/Andor SDK3/atcore.dll'
		dllParentPath = 'C:/Program Files/Andor SDK3'
		
		camIndex = 0 #first and single Camera attached
		
		targetTemperature = -35.0 	#in C, choose between -30C (no water cooling)
									#or -40C (water cooling only!)
		fanSpeed = 'Off'			# 'off': water cooling only!! 
		#shutteringMode = 'Global'
		shutteringMode = 'Rolling'
		
		
		
		#magnification = N.array([  0.103e-6,   0.103e-6]) #theoretical value for 63x objective
		magnification = N.array([  0.10286e-6,   0.10286e-6]) #measured 28.01.14
		
		device = 1
		channels = [1] #triggerChannel -> output channel
		triggerVoltage = 4.8 # (V)
		
		channelsIn = [0, 1]; #[ARM, FIRE] channel
		signalThreshold = 2.5 #V
	
	class AxioCam:
		dllpath = 'C:/WINDOWS/system32/mrfw.dll'
		magnification = N.array([1.54411765e-07, 1.55940594e-07])
		
	class AxioCam64:
		dllpath = 'C:/WINDOWS/system32/mrfw64.dll'
		magnification = N.array([1.54411765e-07, 1.55940594e-07])
		
	class AxioCam64LabB3:
		dllpath = 'C:/WINDOWS/system32/mrfw64.dll'
		magnification = N.array([1.05263158e-07, 1.07526882e-07])
		#calibration 17-09-2012
		
	class AxioCamLabA4:
		dllpath = 'C:/WINDOWS/system32/mrfw64.dll'
		region = (1, 1040, 1, 1388)
		coordinateOffset = N.array([0.0])
		#magnification = N.array([  1.34881512231e-07,   1.34881512231e-07])
		magnification = N.array([ 3.17109088847e-07, 3.17109088847e-07])
		device = 1
		channels = [3] #triggerChannel
		triggerVoltage = 5.0
		
	class AxioCamLabA2(AxioCam):
		objectives = {
			'40x': N.array([1.58730159e-07, 1.58730159e-07]),
			'63x': N.array([9.80392157e-08, 9.90099010e-08])}
		defaultObjectiveKey = '40x'
		magnification = N.array([  1.58730159e-07,   1.58730159e-07])
			
	class DCAMCamera:
		class STIRF:
			dllpath = 'C:\\WINDOWS\\system32\\dcamapi.dll'
	
	class OrcaFlashLabA4:
		dllPath = 'C:/Windows/System32/dcamapi.dll'	
		#dllPath = 'C:/Windows/SysWOW64/DCAMAPI/Modules/digital/dcamdig.dll'	
		defaultTrigger = 'SOFTWARE'
		defaultOutputTrigger = 'READOUTEND'
		#defaultMagnification = {'40x': N.array([1.543*10**-7, 1.5421*10**-7])}
		defaultMagnification = {'40x': N.array([1.625*10**-7, 1.625*10**-7]),   #
								'20x': N.array([3.25*10**-7, 3.25*10**-7]),
								'63x': N.array([1.0317*10**-7, 1.0317*10**-7])}   
				
				
		MagnificationObjective = {'40x': 40.0,
								'20x':20.0,
								'63x': 63.0}
		pixelSize=6.5e-06
		device = 1
		channels = [3] #triggerChannel
		triggerVoltage = 3.3
		signalThreshold = 2.5 #V
		readOutTimeLine = 10.0e-6
		
		exposureTimeMin=0.001004
		exposureTimeMax=10
		
		minSlitSpeed=0.006474103585657371
		maxSlitSpeed=0.667
		minLineInterval=9.745127436281858e-06
				
		shift=N.array([0,0])
	
	class OrcaFlashLabB4:
		dllPath = 'C:/Windows/System32/dcamapi.dll'	
		#dllPath = 'C:/Windows/SysWOW64/DCAMAPI/Modules/digital/dcamdig.dll'	
		defaultTrigger = 'SOFTWARE'
		defaultOutputTrigger = 'READOUTEND'

		#defaultMagnification = {'40x': N.array([1.543*10**-7, 1.5421*10**-7])}
		defaultMagnification = {'40x': N.array([1.625*10**-7, 1.625*10**-7]),   
								'20x': N.array([3.25*10**-7, 3.25*10**-7]),
								'63x': N.array([1.0317*10**-7, 1.0317*10**-7])}   
					
		MagnificationObjective = {'40x': 40.0,
								'20x':20.0,
								'63x': 63.0}
		pixelSize=6.5e-06
		device = 1
		channels = [1] #triggerChannel
		triggerVoltage = 3.3
		signalThreshold = 2.5 #V
		channelsIn = [0, 1]; #[ARM, FIRE] channel
				
		readOutTimeLine = 10.0e-6
		
		exposureTimeMin=0.001004
		exposureTimeMax=10		
		
		minSlitSpeed=0.006474103585657371
		maxSlitSpeed=0.667
		minLineInterval=9.745127436281858e-06
		
	class Grasshopper3LabB4:
		magnification = N.array([97.666e-9, 97.666e-9])
		# In what mode to use the camera.
		mode = 7
		# index only relevant if more than one PGR cameras are used
		index = 0
		width = 800
		height = 600
		offsetX = 0 # from top-left corner
		offsetY = 0 # from top-left corner
		frameRate = 30
		sequentialMode = True
		channels=[2]
		triggerVoltage = 3.3
		signalThreshold = 2.5 #V
		# The initSettings are not yet used!
# 		initSettings = {'FRAME_RATE' : [['onOff', 0], ['autoManualMode', 0]],\
# 					 'GAIN' : ['autoManualMode', 0], 'EXPOSURE' : ['autoManualMode', 0], \
# 					 'EXPOSURE': ['onOff', 0], 'BRIGHTNESS' : ['autoManualMode', 0], \
# 					 'SHARPNESS' : ['autoManualMode', 0]}
	class OrcaFlashLabB2:
		dllPath = 'C:/Windows/System32/dcamapi.dll'	
		#dllPath = 'C:/Windows/SysWOW64/DCAMAPI/Modules/digital/dcamdig.dll'	
		defaultTrigger = 'SOFTWARE'
		defaultOutputTrigger = 'READOUTEND'
		#defaultMagnification = {'100x': N.array([65*10**-9, 65*10**-9])} 
		defaultMagnification = {'40x': N.array([1.625*10**-7, 1.625*10**-7]),   
								'20x': N.array([3.25*10**-7, 3.25*10**-7]),
								'63x': N.array([1.0317*10**-7, 1.0317*10**-7]),
								'100x': N.array([65*10**-9, 65*10**-9])}   
				
		MagnificationObjective = {'40x': 40.0,
								'20x':20.0,
								'63x': 63.0,
								'100x': 100.0}
		pixelSize=6.5e-06
		device = 1
		channels = [1] #triggerChannel
		triggerVoltage = 3.3
		signalThreshold = 2.5 #V
		channelsIn = [0, 1]; #[ARM, FIRE] channel
				
		readOutTimeLine = 10.0e-6	
								
				
	class UEyeCamera:
		dllpath = "C:\windows\system32\uEye_api.dll"
		magnification = N.array([5.2e-6, 5.2e-6])
		canDoBinning = False
		canDoSubsampling = True
		
	class UEyeCamera64bit:
		dllpath = "C:\windows\system32\ueye_api_64.dll"
		magnification = N.array([5.2e-6, 5.2e-6])
		canDoBinning = False
		canDoSubsampling = True
		
	class UEyeLabB4:
		#dllpath = "C:\windows\system32\ueye_api_64.dll"
		pxClock = 140 #150 # pixel clock in MHz
		magnification = N.array([2.4e-6, 2.4e-6])
		canDoBinning = False
		canDoSubsampling = False
	
	class SoliosMil:
		class e2vSm2LineScan:
			dllPath = 'C:/Program Files/Matrox Imaging/Mil/DLL/Mil.dll'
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
		class LabA4:
			dllPath = 'C:\\Program Files\\Matrox Imaging\Mil\\DLL\\Mil.dll'
			MILversion = 9
			
			class PF_DS1_80:
				dllPath =  "C:\\Program Files\\Photonfocus\\PFRemote\\bin\\ds1_d1024_80.dll"
				version  = 2
				port = 8				
				bitDepth = 10
				pixelsize = N.array([  10.6e-6,   10.6e-6])
				magnificationObjective =  20.0
				fObjective =  10.0e-3
				magnificationLens =	0.8/0.8 
				#magnification = pixelsize /magnificationLens /magnificationObjective
				#magnification = pixelsize / (magnificationLens *fObjective) *1e-6# for k space coordinates in units of k0
				magnification = N.array([0.00104755855266*1e-6,   -0.00105458488973*1e-6])
				
				shift = N.array([-133.357433077, -36.0123964054])
				
				tReadout = {"1":13.3,"1/2":6.7,"1/4":3.3} # chipArea : milliseconds							
				sampleRate = 500000
				numberOfSamples = 1500000
				device = 1
				channels = [0] #triggerChannel
				coordinateRanges = N.array(((0.0), (5.0)))*1.0
				dataRanges = N.array(((0.0, ), (5.0, ))) *1.0
				coordinateToChannelMapping = N.matrix([[1.0]]) #1V/unit
				triggerVoltage = 5.0
				
				defaultTriggerGraber = 2
				defaultTriggerSource = 0
				triggerType = 0 #1 falling edge,  0 rising edge
				coordinateOffset = N.array([0.0])
				readOutAndExposureOverlapping = 1#readout and exposure \
		
		class LabB4:
			
			dllPath = "C:\\Program Files\\Matrox Imaging\\Mil\\DLL\\Mil.dll"
			#dllPath = "D:\\Hardware\\PhotonFocus\\Mil.dll"
			MILversion = 9
			
			class PF_DS1_80:
				dllPath = "C:\\Program Files\\Photonfocus\\PFRemote\\bin\\ds1_d1024_80.dll"
				version  = 2
				#dllPath = "pfcam.dll"
				port = 8 # port changed due to OrcaFlash form 1 to 8
				
				bitDepth = 10
				
				pixelsize = N.array([  10.6e-6,   10.6e-6])
				
				magnificationObjective =  20.0
				magnificationLens =	1
				# magnification = pixelsize / magnificationLens / magnificationObjective
				
				magnification = N.array([  10.6e-6,   10.6e-6]) #pixel size
				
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

	
	class ProsilicaGigE:
		
		class LabB2:
			# camera specific identification numbers etc.
			#uniqueID = 34190
			uniqueID = 101486
			#serialString = '02-2130A-06190'
			serialString = '02-2142A-06179'
						#partNumber = 2130
			partNumber = 2142
			partVersion = 65
			permittedAccess = 6
			#interfaceID = 131074
			interfaceID = 11
			interfaceType = 2 # Ethernet
			#displayName = 'GC1350M'
			displayName = 'GC1380H'
			dllpath = 'C:\\Program Files\\Prosilica\\GigESDK\\bin-pc\\x64\\PvAPI.dll' 
			#dllpath = 'C:\\Program Files\\Prosilica\\GigEViewer\\PvAPI.dll'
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
				'40x': N.array([ 3.44827586e-07,  3.44827586e-07]) }
			defaultObjectiveKey = '40x'
			magnification = N.array([ 3.44827586e-07,  3.44827586e-07]) 
			#shift = N.array([-23.,-4.]) 
		
		class LabA4:
			uniqueID = 34190
			serialString = '02-2130A-06190'
			partNumber = 2130
			partVersion = 65
			permittedAccess = 6
			interfaceID = 14
			interfaceType = 2 # Ethernet
			displayName = 'GC1350M'
			#dllpath = 'C:\\Program Files\\Prosilica\\GigESDK\\bin-pc\\x64\\PvAPI.dll'
			dllpath = 'C:\\Program Files\\Allied Vision Technologies\\GigESDK\\bin-pc\\x64\\PvAPI.dll'
			#dlltriggerpath = 'C:\\Program Files\\Allied Vision Technologies\\GigESDK\\bin-pc\\x64\\PvSoftwareTrigger.dll'
			objectives = {
				'20x': N.array([1.54411765e-07, 1.55940594e-07])}
			defaultObjectiveKey = '20x'
			magnification = N.array([1.54411765e-07, 1.55940594e-07])
			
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
			
#		class LabB4:
#			deviceName = 'DigitalSwitchShutter'
#			device = 1			# 'Dev1'
#			port = 0			# port 0 for P0.X on NIDAQ card
#			lines = [0] 		# P0.0 on NIDAQ card (other outputs i.e. P0.1, P0.2 can be added)
#			channel = 0
#			voltageOffset = 0

		class LabB4Yatish:
			deviceName = 'DigitalChamberCleaner'
			device = 1			# 'Dev1'
			port = 0			# port 0 for P0.X on NIDAQ card
#			lines = [0,1,2,3,4,5,6,7] 		# P0.0 on NIDAQ card (other outputs i.e. P0.1, P0.2 can be added)
			lines = [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15] 		# P0.0 on NIDAQ card (other outputs i.e. P0.1, P0.2 can be added)
			channel = 0
			voltageOffset = 0			

		class LabB4YatishOther:
			deviceName = 'BrightFieldLED'
			device = 1			# 'Dev1'
			port = 0			# port 0 for P0.X on NIDAQ card
#			lines = [0,1,2,3,4,5,6,7] 		# P0.0 on NIDAQ card (other outputs i.e. P0.1, P0.2 can be added)
			lines = [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15] 		# P0.0 on NIDAQ card (other outputs i.e. P0.1, P0.2 can be added)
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
			calibration = 0.0988 #d W / V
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
			lines = [0, 1]
			numberOfLaser = 2
			lineNames = {'blue' : 0, 'green' : 1}
			wavelength = {'491.5' : 0, '561' : 1}
			channels = [1]  #used be to consistent with other settings, like AxioCam
			channel = 1  # needed for LaserUnit file
			voltageOffset = 0
			
			minPower	= [0,0]
			
			#open loop
			#voltageToPowerMapping=[1, 1]
			#maxPower	= [10, 10]
			
			#closed loop
			#voltageToPowerMapping=[0.6, 1.42]
			voltageToPowerMapping=[0.6, 0.6]
			maxPower	= [1.25*voltageToPowerMapping[0], 1.25*voltageToPowerMapping[1]] #mW
			
			multiLaserOperation = 0#is not possible to power 2 laser at the same time
			controlType 	= 'nidaq'
			dataRanges = N.array([[-10,10]])
			#numAxis		= 1
			sampleRate = 100000.0
			#numberOfSamples = 100000
			
			laserInDevice = 1
			laserInChannels = 1
			laserInRanges = [[-1,3]]
			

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
			maxPower = 0.0053
			minPower = 0.0
			calibration = 0.001 #for testing purposes... 
			voltageOffset = 0
			
		class TIRFSIM_SM_AOTF_blue:
			outputDevice = 2			#Nidaq USB Device
			outputChannel = 0
			outputDevicePCI = 1			#Nidaq PCIe Device
			outputPortPCI = 0
			outputLinePCI = 6	
			maxPower = 0.0045
			minPower = 0.0
			calibration = 0.002 #for testing purposes... 
			voltageOffset = 0
		
		class TIRFSIM_SM_AOTF_yellow:
			outputDevice = 2			#Nidaq USB Device
			outputChannel = 1
			outputDevicePCI = 1			#Nidaq PCIe Device
			outputPortPCI = 0
			outputLinePCI = 6
			maxPower = 0.0045
			minPower = 0.0
			calibration = 0.002 #for testing purposes... 
			voltageOffset = 0
			
		class TIRFSIM_Oxxius405: 
			outputDevice = 1  # NI 9263 Dev3
			outputChannel = 1
			minPower = 0.0 # mW 
			maxPower = 17./1000 # mW after fiber 
			calibration = (maxPower - minPower) / 5.0 # W/V 
			voltageOffset = 0 # V	
			
		class LabB2_Cobolt:
			port = 4	# actually COM4, the ports in the python serial package are beginning with 0, i.e. port 0 -> COM1,etc.
			baud = 115200 
			minPower = 0.002 # in W!
			maxPower = 0.025
			
		class LabB4_Cobolt:
			port = 1	# actually COM2, the ports in the python serial package are beginning with 0, i.e. port 0 -> COM1,etc.
			baud = 115200 
			minPower = 0.002 # in W!
			maxPower = 0.025
			waveLength = 491e-9 # in m
#			minPower = 0.010 # in W!
#			maxPower = 0.050

		class LabB4_Cobolt06MLD:
			port = 11	# actually COM2, the ports in the python serial package are beginning with 0, i.e. port 0 -> COM1,etc.
			baud = 115200 
			minPower = 0.001 # in W!
			maxPower = 0.1 #1mW to 100mW
			waveLength = 488e-9 # in m
			channels=[3]
			coordinateToChannelMapping = N.matrix([[1.0]])
						
		class LabA4_Cobolt:
			port = 7	# actually COM8, the ports in the python serial package are beginning with 0, i.e. port 0 -> COM1,etc.
			baud = 115200 
			minPower = 0.002 # in W!
			maxPower = 0.025
			waveLength = 491.5
			
		class ETL_LabA3:
			port = 2	# actually COM3, the ports in the python serial package are beginning with 0, i.e. port 0 -> COM1,etc.
			baud = 115200 
				
			
		class LabA4_Obis:
			port = 12	# actually COM13, the ports in the python serial package are beginning with 0, i.e. port 0 -> COM1,etc.
			baud = 115200 
			minPower = 0.001 # in W!
			maxPower = 0.050
		
		class LabB2_MPB:
			port = 2	# actually COM3, the ports in the python serial package are beginning with 0, i.e. port 0 -> COM1,etc.
			baud = 9600 
			minPower = 0.2 # in W!
			maxPower = 2.2
			
		class LabB4_MPB:
			port = 3	# actually COM4, the ports in the python serial package are beginning with 0, i.e. port 0 -> COM1,etc.
			baud = 9600 
			minPower = 0.2 # in W!
			maxPower = 2.2
			waveLength = 560e-9 # in m
			
		class LabB4_Coherent:
			port = 9	# actually COM4, the ports in the python serial package are beginning with 0, i.e. port 0 -> COM1,etc.
			baud = 38400 
			minPower = 0.6 # in W!
			maxPower = 1.9
			waveLength = 800e-9 # in m
			
		class LabB4_KATANA:
			port = 2	# actually COM3, the ports in the python serial package are beginning with 0, i.e. port 0 -> COM1,etc.
			baud = 38400 
			minCurrent = 0.0 # in Amp!
			maxCurrent = 7.8
			waveLength = 592e-9 # in m
		
	class SLM:
		class LCR2500:
			dimensions = [1024, 768] # the SLM and the first axis are vertical 
			responseTime = 0.02  # the manual says 16ms (=0.016)
			class labA4:
				LUT488 = 100
				LUT532 = 120
				LUT543 = 190
				angle=N.array([0,14.75])*N.pi/180
				
		class PLUTO:
			#dimensions = [1920, 1080] # the SLM and the first axis are vertical
			dimensions = [1080, 1920] # the SLM and the first axis are horizontal
			pixelPitch = 8*1e-6
			responseTime = 0.02  # the manual says 16ms (=0.016)
			
						
			maxLUT={
			"488": 84,
			"532": 144,
			"543": 190,
			"760": 146,
			"780": 149,
			"800": 156,
			"820": 165,
			"840": 169}
			
			correctionPolynom={"488":[8.16484803406541,105.954439976982,-147.208605897073,112.145131575984,-48.0311389090589,12.1007235354122,-1.77751536586754,0.140639764096372,-0.00462623349242535],
							   "760":[21.6547664691558,104.563518455357,-171.517192782106,155.372756774686,-77.9648530709996,22.6971681727798,-3.80061479252421,0.339300719039200,-0.0125068275681533],
							   "780":[10.7502455399656,63.1796756563405,-7.20013996210102,-40.7875383065679,35.2593140445284,-12.8013684402980,2.39181946758305,-0.226561327550461,0.00863315496790432],
							   "800":[12.0379643507000,69.9226886793027,-26.9631676350781,-18.0280310856976,21.9912748028730,-8.60891601083153,1.65799723138488,-0.159268167873997,0.00610442511758654],
							   "820":[14.8901716740869,70.2109083913447,-49.1937777298512,17.0877309500464,0.240425298849307,-1.62262349699934,0.425126119283595,-0.0458529491542843,0.00185104641463298],
							   "840":[9.08687291119714,152.417967276170,-250.298147109961,223.588817733809,-110.932005755981,32.1285621508973,-5.38463312194922,0.483026137649528,-0.0179221938973430]}
			
			correctionLUTDatapath={"488":'G:\MiSerB\micPySetupData\LUT_488.csv',
							   "760":'G:\MiSerB\micPySetupData\LUT_760.csv',
							   "780":'G:\MiSerB\micPySetupData\LUT_780.csv',
							   "800":'G:\MiSerB\micPySetupData\LUT_800.csv',
							   "820":'G:\MiSerB\micPySetupData\LUT_820.csv',
							   "840":'G:\MiSerB\micPySetupData\LUT_840.csv'}
			
			class labA4:
				dimensions = [1080, 1920] # the SLM and the first axis are horizontal
				pixelPitch = 8*1e-6
				responseTime = 0.02  # the manual says 16ms (=0.016)
			
						
				maxLUT={
					"488": 84,
					"532": 144,
					"543": 190,
					"561": 84,
					"760": 146,
					"780": 149,
					"800": 156,
					"820": 165,
					"840": 169}
				
				correctionPolynom={"488":[8.16484803406541,105.954439976982,-147.208605897073,112.145131575984,-48.0311389090589,12.1007235354122,-1.77751536586754,0.140639764096372,-0.00462623349242535],
							   "561":[8.16484803406541,105.954439976982,-147.208605897073,112.145131575984,-48.0311389090589,12.1007235354122,-1.77751536586754,0.140639764096372,-0.00462623349242535],
							   "760":[21.6547664691558,104.563518455357,-171.517192782106,155.372756774686,-77.9648530709996,22.6971681727798,-3.80061479252421,0.339300719039200,-0.0125068275681533],
							   "780":[10.7502455399656,63.1796756563405,-7.20013996210102,-40.7875383065679,35.2593140445284,-12.8013684402980,2.39181946758305,-0.226561327550461,0.00863315496790432],
							   "800":[12.0379643507000,69.9226886793027,-26.9631676350781,-18.0280310856976,21.9912748028730,-8.60891601083153,1.65799723138488,-0.159268167873997,0.00610442511758654],
							   "820":[14.8901716740869,70.2109083913447,-49.1937777298512,17.0877309500464,0.240425298849307,-1.62262349699934,0.425126119283595,-0.0458529491542843,0.00185104641463298],
							   "840":[9.08687291119714,152.417967276170,-250.298147109961,223.588817733809,-110.932005755981,32.1285621508973,-5.38463312194922,0.483026137649528,-0.0179221938973430]}
				
				correctionLUTDatapath={"488":'G:\MiSerB\micPySetupData\LUT_488.csv',
							   "561":'G:\MiSerB\micPySetupData\LUT_561.csv',	
							   "760":'G:\MiSerB\micPySetupData\LUT_760.csv',
							   "780":'G:\MiSerB\micPySetupData\LUT_780.csv',
							   "800":'G:\MiSerB\micPySetupData\LUT_800.csv',
							   "820":'G:\MiSerB\micPySetupData\LUT_820.csv',
							   "840":'G:\MiSerB\micPySetupData\LUT_840.csv'}
				
				slmIntensityDatapath={"488":'G:\MiSerB\micPySetupData\slmIntensity_488.npy',
									"561":'G:\MiSerB\micPySetupData\slmIntensity_561.npy'}
				slmIntensityCorrectionCoeficient=0.2#0.085
				
				angleRad=N.array([13.750987083139757,-2.856670325230476])*N.pi/180
				screenSize = [1920+14,1080+36]

				center=(540,960)
				#specification of illumination path needed for class BesselBeam and GaussBeam
				magnification=0.0261#0.024461349362253415
				nImersion=1.33 
				px0Norm=10.5/840.0   #grating periode leading to 0 deg in probe chamber  
				py0Norm=10.5/840.0  #divided by wavelength 

				dataSize = [1920,1080]

				defaultWavelength=491.5
				defaultCorrectionWavelength='488'
				
				
			class labB4:
				
				dimensions = [1080, 1920] # the SLM and the first axis are horizontal
				responseTime = 0.02  # the manual says 16ms (=0.016)
				
				pixelSize = 8*1e-6	# pixel size in m
				
				
				position = [3840+800-9,-31]	#offset of -X for having only the active
												#window area on screen 4 	
				frameMarginHight, frameMarginWidth = 39, 16 # amount of pixels added by frames of hologram
				screenSize = [dimensions[1]+frameMarginWidth,dimensions[0]+frameMarginHight]	# size offset for having only the
												# active window area on screen 
				checkWindowSize = [dimensions[1]/2+frameMarginWidth, dimensions[0]/2+frameMarginHight] # size offset for having only the 
											#	 active window area on screen 
				
				correctionHologramPath = \
					'C:\\Programming\\Python\\Hardware\\Holoeye_Pluto_NIR2\\Correction Holograms\\'
				correction491nm = 'no_correction' # for this SLM there is no correction image so we load a black image
				
				# this value actually corresponds to the max gray value at 800nm (130) and 900nm (145) see lab book 14.01.2019
				maxPhase491nm = 130#145 #84#185 # grey value corresponding to 2pi, 491nm
				
				# The angles below have to me measured again! They are just estimated so far!!! (23.01.2019)
				angleToNormal = [0.08, 0]  # rad, angle of laser to chip normal
				angle_0DO_1DO = [0.034, 0]  # rad, angle of 0th diffraction order to first diffraction order
				
				center491nm = [dimensions[0]/2, dimensions[1]/2]#[540, 960] #for now in px
				
				regionSize491nm = dimensions#[1080, 1920] #for now in px
				magnification = 1/92.233
				
				
				
		class Hamamatsu_X10468_04:
			
			class labB4:
				dimensions = [600, 800]
				reponseTime = 0.015 # rise time from datasheet
				
				pixelSize = 20E-6	# pixel size in m
				
				position = [3840-4,0-23]	#offset of -X for having only the active
											#window area on screen 3 	
				screenSize = (800+8, 600+27)# size offset for having only the
											# active window area on screen 
				
				correctionHologramPath = \
					'C:\\Programming\\Python\\Hardware\\Hamamatsu_X10468_04\\Correction Holograms\\'
				correction491nm = 'CAL_LSH0500499_490nm'
				correction560nm = 'CAL_LSH0500499_560nm'
				
				maxPhase491nm = 185 # grey value corresponding to 2pi, 491nm
				maxPhase560nm = 222 # grey value corresponding to 2pi, 561nm
				#angleToNormal = [0.102, 0]  # rad, angle of laser to chip normal
				angleToNormal = [0.14, 0]  # rad, angle of laser to chip normal (old= 0.08)
				angle_0DO_1DO = [0.034, 0]  # rad, angle of 0th diffraction order 
											# to first diffraction order
				center491nm = [300, 600] #for now in px
				center560nm = [300, 200] #for now in px
				regionSize491nm = [600, 400] #for now in px
				regionSize560nm = [600, 400] #for now in px
				magnification = 1/92.233
			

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
			
#	class Shutter:
#		class LabB4:
#			# settings for NIDAQ card
#			NIDAQsettings = NIDAQmx.DigitalSwitchArray.LabB4
#			
#			# definition of shutter type
#			shutterType = 'SHB025T'
#			
#			if shutterType.lower() == 'shb025t':
#				# shutter specific parameters: Thorlabs shutter (SHB025T) 
#				timeToOpen = 0.0067  # shutter response time (manual I->C)
#				timeToClose = 0.006  # shutter response time (manual D->G)
#			elif shutterType.lower() == 'shb1':
#				# shutter specific parameters: Thorlabs shutter (SHB1) 
#				timeToOpen = 0.021  # shutter response time (manual I->C)
#				timeToClose = 0.024 # shutter response time (manual D->G)
#			else:
#				timeToOpen = 0.03  # random delay of 30ms to be sure shutter is open
#				timeToClose = 0.03 # random delay of 30ms to be sure shutter is closed
			
			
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
			
		class LabB3:
			brightfieldDigitalLine = 0
			fluorescenceDigitalLine = 1
			
class Controllers:
	class HologramController:
		correctionHologramPath = \
		 'D:\\Philipp\\to load for MicPy\\correction hologram\\'
		maxPeriodHolosPath = \
		 'D:\\Philipp\\to load for MicPy\\maxPeriod_3directions_3phases\\'
	
	class MiserbHologramController:
		alignmentDataXZAnglePath = \
		 'G:\MiSerB\micPySetupData\\alignmentDataXZAngle.csv'
		alignmentDataYZAnglePath = \
		 'G:\MiSerB\micPySetupData\\alignmentDataYZAngle.csv'
		alignmentDataXPosPath = \
		 'G:\MiSerB\micPySetupData\\alignmentDataXPos.csv'
		alignmentDataYPosPath = \
		 'G:\MiSerB\micPySetupData\\alignmentDataYPos.csv' 
		beamFilePath = \
		 'G:\MiSerB\micPySetupData\\beamControllerData' 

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
		
	class TIRFSIMmicroscopeSM:
		laserMaxPower = Devices.Laser.STIRF_AOTF.maxPower
		measurementRegionHam = None
		measurementRegionPros = [1e-6 * N.array([37.83, 41.168, 0]), \
								 1e-6 * N.array([-41.69, -64.24, 0.0]), \
		 						 1e-6 * N.array([0.45,0.45,0.45])]
		
		
		
		measurementRegionOrca = 'E:\\Julian\\01_DATA\\_TIRFSIM\\measurement region 01.npy'
				
		
		#Definition of regions for dual color imaging:
		#Format: [x1,x2, y1, y2]
		#blue measurement region:
		DCmeasurementRegion1 = [250, 2047-250,100,1023] 
		#yellow measurement region:
		DCmeasurementRegion2 = [250, 2047-250,1023,2047-100]

		DCmeasurementRegion = [250, 2047-250,100,2047-100]
		
		#Compensation for axial shift between colors in dual beam viewer:
		axShift = -300.e-9
		
		class focusParams:
			positionRange = 3.e-6  # [m]
			threshold = 400  # grey values (originally 100 - only works if completely dark!) 
			illPosition = [0,0,0,''] # not implemented for SM - this is done differently now.
			refocusLaserPower = 0.25e-3  # [W] 
			refocusExpTime = 8.5e-3  # [s]
			autofocusZstep = 50.e-9  # [m]
			autofocusZrange = 480.e-9  # [m]
			autofocusLaserPower = 2.e-3  # [W]
			autofocusExpTime = 0.085  # [s]
			autofocusOffset = 200  # pixel values
			
			refocusLaserPowerY = 0.5e-3  # [W] NOT USED!!!
			autofocusLaserPower = 2.e-3  # [W]
	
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
		TIRDFHoloList = ['singleSpot_6.0pp_0deg', 'singleSpot_6.0pp_5deg', \
		 'singleSpot_6.0pp_10deg', 'singleSpot_6.0pp_15deg', 'singleSpot_6.0pp_20deg', \
		 'singleSpot_6.0pp_25deg', 'singleSpot_6.0pp_30deg', 'singleSpot_6.0pp_35deg', \
		 'singleSpot_6.0pp_40deg', 'singleSpot_6.0pp_45deg', 'singleSpot_6.0pp_50deg', \
		 'singleSpot_6.0pp_55deg', 'singleSpot_6.0pp_60deg', 'singleSpot_6.0pp_65deg', \
		 'singleSpot_6.0pp_70deg', 'singleSpot_6.0pp_75deg', 'singleSpot_6.0pp_80deg', \
		 'singleSpot_6.0pp_85deg', 'singleSpot_6.0pp_90deg', 'singleSpot_6.0pp_95deg', \
		 'singleSpot_6.0pp_100deg', 'singleSpot_6.0pp_105deg', 'singleSpot_6.0pp_110deg', \
		 'singleSpot_6.0pp_115deg', 'singleSpot_6.0pp_120deg', 'singleSpot_6.0pp_125deg', \
		 'singleSpot_6.0pp_130deg', 'singleSpot_6.0pp_135deg', 'singleSpot_6.0pp_140deg', \
		 'singleSpot_6.0pp_145deg', 'singleSpot_6.0pp_150deg', 'singleSpot_6.0pp_155deg', \
		 'singleSpot_6.0pp_160deg', 'singleSpot_6.0pp_165deg', 'singleSpot_6.0pp_170deg', \
		 'singleSpot_6.0pp_175deg', 'singleSpot_6.0pp_180deg', 'singleSpot_6.0pp_185deg', \
		 'singleSpot_6.0pp_190deg', 'singleSpot_6.0pp_195deg', 'singleSpot_6.0pp_200deg', \
		 'singleSpot_6.0pp_205deg', 'singleSpot_6.0pp_210deg', 'singleSpot_6.0pp_215deg', \
		 'singleSpot_6.0pp_220deg', 'singleSpot_6.0pp_225deg', 'singleSpot_6.0pp_230deg', \
		 'singleSpot_6.0pp_235deg', 'singleSpot_6.0pp_240deg', 'singleSpot_6.0pp_245deg', \
		 'singleSpot_6.0pp_250deg', 'singleSpot_6.0pp_255deg', 'singleSpot_6.0pp_260deg', \
		 'singleSpot_6.0pp_265deg', 'singleSpot_6.0pp_270deg', 'singleSpot_6.0pp_275deg', \
		 'singleSpot_6.0pp_280deg', 'singleSpot_6.0pp_285deg', 'singleSpot_6.0pp_290deg', \
		 'singleSpot_6.0pp_295deg', 'singleSpot_6.0pp_300deg', 'singleSpot_6.0pp_305deg', \
		 'singleSpot_6.0pp_310deg', 'singleSpot_6.0pp_315deg', 'singleSpot_6.0pp_320deg', \
		 'singleSpot_6.0pp_325deg', 'singleSpot_6.0pp_330deg', 'singleSpot_6.0pp_335deg', \
		 'singleSpot_6.0pp_340deg', 'singleSpot_6.0pp_345deg', 'singleSpot_6.0pp_350deg', \
		 'singleSpot_6.0pp_355deg']
		class focusParams:
			positionRange = 3.e-6  # [m]
			threshold = 100  # pixel values
			hologram = 'singleSpot_6.0pp_0deg'
			refocusLaserPower = 0.2e-3  # [W] 
			refocusExpTime = 100.e-3  # [s]
			autofocusZstep = 80.e-9  # [m]
			autofocusZrange = 480.e-9  # [m]
			autofocusLaserPower = 2.e-3  # [W]
			autofocusExpTime = 0.1  # [s]
			autofocusOffset = 200  # pixel values
		
		
		
	class STED_MISERB:
		#illMag = 5/150.*150/500. 	#total magnification of illumination beam path,
									#i.e. between SLM and object plane
		
		illMag = 1/92.233			# as measured on 04.06.2018
		
		"""
		#hologram parameters to align the illumination beams
		hpExCenter 		= [300,600]
		hpExPx 			= -8 
		hpExPy			= -0.7967
									
		hpStedCenter	= [300,200]
		hpStedPx 		= -8.9807918683 	#07.11.13
		hpStedPy		= -1.15113200097	#07.11.13
		"""
		
		
		fastMeasDir = "C:/__Data/"
		
		gelCylinderRadius = 800 #in um
		
	class MiserbFast:
		device = 1
		port = 0 
		linesStopMesh = [5]
		linesStartMesh = [6]
		pfiNidaqTrig = 1

	class Miserb:
		
		wavelengthAOTF=['491.5', '561']
		stackInfoPath="G:\MiSerB\micPySetupData\stackInfoData"
		#relations = "D:\\Alex\\Daten\\relations.cfg"
		#config = {"Alex":"D:\\Alex\\Daten\\miserbConfig.cfg"}
		fromYtoAngle = {"20x": .047322,"40x":.035953}  
	
	class MiserbAxioCam:
		
		wavelengthAOTF=['491.5', '561']
	
	class MiserbOptimizer:
		
		targetDataPath="G:\MiSerB\micPySetupData\optimizationTargetData"
		possibleCorrectionWavelength=["488",	"532", "543", "760", "780", "800", "820", "840"]
			
class Positioners:
	class NIDAQmxPositioner:
		class MultiPositioner:
			def __init__(self, positioners):
				"""	Just a kind of prototype. Does not work! 
				
				Combines 2 or more positioners to a multi positioner.
					Positioners can have different devices but may not share
					same channels on same devices!
				
				@param positioners: list of positioners.
				@type positioners: list, e.g. (pos1, pos2)."""				
				
				devices = []
				channels = []
				voltageRanges = []
				for pos in positioners:
					for dev in pos.devices:
						if not dev in devices:
							devices.append(dev)
				
		class LabA2:
			class AODXYDeflectionAODYIntensityAllInOne:
				definitions = [Defs.NIDAQ.PCI6259]
				devices = [2]
				channels = [[[0, 1, 2]]]
				channelLabels = [[['x', 'y', 'I']]]
				guiLabels = [['AOD - x, y, I']]
				
				positionsToVoltageMapping = [ \
					[[[  100000., -9000., 0.], [ -11111., -101020., 0.], [0., 0., 10.]] ]]
				positionsOffset = [ \
					[[[4.03e-5], [-4.10e-5], [0.]] ]]
				positionsRanges = [ \
					[[[-60e-6, -60e-6, 0.], [60e-6, 60e-6, 500e-3]]] ]
				voltageOffset = [ \
					[[[0.], [0.], [0.]]]]
				voltageRanges = [ \
					[[[0., 0., 0.], [10., 10., 5.]] ]]
				maxSampleRates = [1000000]
				
			class AODXYDeflectionAODXIntensity:
				definitions = [Defs.NIDAQ.PCI6259]
				devices = [2]
				channels = [[[0, 1], [2]]]
				channelLabels = [[['x', 'y'], ['I']]]
				guiLabels = [['AOD - x, y', 'AOD - I']]
				
				positionsToVoltageMapping = [ \
					[[[ 105154.63916054,   -1062.4868503 ],
   					[     -0.        ,  103061.22447949]],
					[[-1.0 / 0.47]]] ]
				positionsOffset = [ \
					[[[0.], [0.]],
					[[0.]]] ]
				positionsRanges = [ \
					[[[-45e-6, -50e-6], [27e-6, 30e-6]],
					[[0.], [600e-3]]] ]
				voltageOffset = [ \
					[[[5.1], [5.0]],
					[[2.294/0.470]]] ]
				voltageRanges = [ \
					[[[0., 0.], [10., 10.]],
					[[0.], [5.]]] ]
				maxSampleRates = [1000000]

			class AODXYDeflectionAODXYIntensity:
				definitions = [Defs.NIDAQ.PCI6259]
				devices = [2]
				channels = [[[0, 1], [2], [3]]]
				channelLabels = [[['x', 'y'], ['I'], ['I']]]
				guiLabels = [['AOD - x, y', 'AODx - I', 'AODy - I']]
				
				positionsToVoltageMapping = [[ \
					[[ 105154.63916054,   -1062.4868503 ],
   					[     -0.        ,  103061.22447949]],
					[[1.3]],
					#[[-8.5774]],
					[[1.]] ]]
				positionsOffset = [[ \
					[[0.], [0.]],
					[[0.]],
					[[0.]] ]]
				positionsRanges = [[ \
					[[-45e-6, -50e-6], [27e-6, 30e-6]],
					[[0.], [240e-3]],
					[[0.], [10000e-3]] ]]
				voltageOffset = [[ \
					[[5.1], [5.0]],
					[[2.0]],
					#[4.9094]],
					[[0.]] ]]
				voltageRanges = [[ \
					[[0., 0.], [10., 10.]],
					[[0.], [5.]],
					[[0.], [10.]] ]]
				maxSampleRates = [1000000]
				
				def convertPower(self, power, dev, ch):
					if dev == 0 and ch == 1:
						return N.arcsin(4.75 * (power - 0.21))
				
			class AODXYDeflectionGalvoXYDeflectionAODYIntensity:
				definitions = [Defs.NIDAQ.PCI6259, Defs.NIDAQ.PCI6323]
				devices = [2, 3]
				channels = [[[0, 1], [2]], [[0, 1]]]
				channelLabels = [[['x', 'y'], ['I']], [['x', 'y']]]
				guiLabels = [['AOD - x, y', 'AOD - I'], ['Galvo - x, y']]
				
				positionsToVoltageMapping = [ \
					[[[  100000., -9000.], [ -11111., -101020.]],
					[[10]]],
					[[[ -1.906e+04,  -1.06], [ -1.839e+02,  -1.927e+04]]] ]
				positionsOffset = [ \
					[[[4.03e-5], [-4.10e-5]],
					[[0.]]],
					[[[4.49e-6], [-3.78e-5]]]]
				positionsRanges = [ \
					[[[-60e-6, -60e-6], [60e-6, 60e-6]],
					[[0.], [500e-3]]],
					[[[-300e-6, -300e-6], [300e-6, 300e-6]]]]
				voltageOffset = [ \
					[[[0.], [0.]],
					[[0.]]], 
					[[[0.], [0.]]]]
				voltageRanges = [ \
					[[[0., 0.], [10., 10.]],
					[[0.], [5.]]],
					[[[-5., -5.], [5., 5.]]] ]
				maxSampleRates = [1000000, \
					800000]

		class LabB3:
			class GalvoXYAODIntensityY:
				definitions = [Defs.NIDAQ.PCI6259]
				devices = [2]
				channels = [[[0, 1, 2]]]
				channelLabels = [[['x', 'y', 'I']]]
				guiLabels = [['x, y, I']]
				
				positionsToVoltageMapping = [ \
					[[ [-79260.91527708, 279744.40686027, 0],
					[-289069.22042227, -79260.91527708, 0],
					[0, 0, -15.75 * 1e-3]] ]]
				positionsOffset = [ \
					[[[0.], [0.], [-0.1942]] ]]
				positionsRanges = [ \
					[[[-30e-6, -30e-6, 0.], [30e-6, 30e-6, 200e-3]]] ]
				voltageOffset = [ \
					[[[0.], [0.], [0.]]]]
				voltageRanges = [ \
					[[[-10., -10., -0.09], [10., 10., 3.06]] ]]
				maxSampleRates = [2000000]
			
			class ADOXYAODIntensityY:
				definitions = [Defs.NIDAQ.PCI6259]
				devices = [2]
				channels = [[[0, 1, 2]]]
				channelLabels = [[['x', 'y', 'I']]]
				guiLabels = [['x, y, I']]
				
				#positionsToVoltageMapping = [ \
				#	[[ [   -7.69808372e+03,   2.20036893e+05, 0],
				#	[-2.18112372e+05,   3.84904186e+03, 0],
				#    [0,	0, 17.883968810358393]] ]]
				positionsToVoltageMapping = [ \
					[[ [    679.96260076,  151491.66801597, 0],
   					[-145270.524,   -2693.18520917, 0],
   					[0,0,17.883968810358393] ]] ]
				positionsOffset = [ \
					[[[-41.3e-06], [25.9350000e-06], [-0.0042]] ]]
				positionsRanges = [ \
					[[[-40e-6, -40e-6, 210.0 * 20e-6], \
						[40e-6, 40e-6, 14000.0 * 20e-6]]] ]
				voltageOffset = [ \
					[[[0.], [0.], [0.]]]]
				voltageRanges = [ \
					[[[0., 0., 0.], [10., 10., 5.]] ]]
				maxSampleRates = [1000000]

		class Dummy:
			class FiveChannelsOnTwoDevices:
				definitions = [Defs.NIDAQ.Dummy, Defs.NIDAQ.Dummy]
				devices = [2, 3]
				channels = [[[0, 1], [2, 3]], [[0]]]
				channelLabels = [[['x', 'y'], ['x', 'y']], [['I']]]
				guiLabels = [['AOD - x, y', 'Galvo - x, y'], ['AOD - I']]
				
				positionsToVoltageMapping = N.array([ \
					[[[0.1e6, 0.], [0., 0.1e6]],
					[[0.2e6, 0.], [0., 0.2e6]]],
					[[[10]]]])
				positionsOffset = N.array([ \
					[[[0.], [0.]],
					[[0.], [0.]]],
					[[[0.]]]])
				positionsRanges = N.array([ \
					[[[-50.0e-6, -50.0e-6], [50.0e-6, 50.0e-6]],
					[[-50.0e-6, -50.0e-6], [50.0e-6, 50.0e-6]]],
					[[[0.], [100.0e-3]]]])
				voltageOffset = N.array([ \
					[[[0.], [0.]],
					[[0.], [0.]]], 
					[[[0.]]]])
				voltageRanges = N.array([ \
					[[[0., 0.], [5., 5.]],
					[[0., 0.], [10., 10.]]],
					[[[0.], [10.]]]])
				maxSampleRates = [definitions[0].maxSampleRatesOutput[len(channels[0]) - 1], \
					definitions[1].maxSampleRatesOutput[len(channels[1]) - 1]]
				
				intensityShift = 0
				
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
					[[-11538.46151885,      0.        ],
        			[   -43.21521168, -11985.01872659]])
#					[1.0, 0],
#					[0, 1.0]])*10.0/40.0*1e6	# Grad
				# misalignment of mirrors is corrected with offset position
				# offset = N.asarray(scanner.singleOutput.data.T * \
				# scanner.coordinateToChannelMapping.I).flatten()
				coordinateOffset = N.array( \
					[ -1.52718325e-05,  -9.33949774e-05])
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

			class GalvosWithIntensity:
				device = 2
				channels = (0,1,3)
				# since the galvos have a cutoff-frequency of roughly
				# 1kHz, a sample rate of 10kHz should be sufficient:
				sampleRate = 200
				numberOfSamples = 100
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0, -1, 0)),
					'left' : N.array((0, 1, 0)),
					'front' : N.array((-1, 0, 0)),
					'back' : N.array((1, 0, 0)),
					'up' : N.array((0, 0, -1)),
					'down' : N.array((0, 0, 1))}
				
				# limit coordinates to 20e-6 meters:
				coordinateRanges = \
					N.array(((-1, -1, 0.16 / 300e-6), (1, 1, 1.46 / 300e-6))) * 300e-6
				
				# limit output voltages to 2.5 Volts:
				dataRanges = N.array(((-1., -1., -1.), (1., 1., 0))) * 5.0
				lateralCenterPosition = N.array([0e-6, 0e-6])
				sliderInversion = [True, True, True]
				coordinateToChannelMapping = N.matrix( \
					[[ -1.90634421e+04,  -1.06433866e+00,		0],
        			[  -1.83981425e+02,  -1.92705458e+04, 		0],
        			[0, 	0,		-(1.46-0.16)/5]])
#					[1.0, 0],
#					[0, 1.0]])*10.0/40.0*1e6	# Grad
				# misalignment of mirrors is corrected with offset position
				# offset = N.asarray(scanner.singleOutput.data.T * \
				# scanner.coordinateToChannelMapping.I).flatten()
				coordinateOffset = N.array( \
					[ 4.49137477e-06,  -3.78232717e-05, 0]) 
				calibrationVoltages = N.array( \
					[[ 0.87195651,  1.30929451,  1.12049607],
       				[ 0.35943293,  0.36746963, -0.23154827]])
				responseTime = 1e-3
				
			class LaserPower:
				device = 2
				channels = [3]
				# since the galvos have a cutoff-frequency of roughly
				# 1kHz, a sample rate of 10kHz should be sufficient:
				sampleRate = 200
				numberOfSamples = 100
		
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
					N.array(((0.16,), (1.46,)))
				
				# limit output voltages to 2.5 Volts:
				dataRanges = N.array(((-1.,), (0,))) * 5.0
				lateralCenterPosition = N.array([0.16])
				sliderInversion = [True, True, True]
				coordinateToChannelMapping = N.matrix( \
					[[-(1.46-0.16)/5]])
#					[1.0, 0],
#					[0, 1.0]])*10.0/40.0*1e6	# Grad
				# misalignment of mirrors is corrected with offset position
				# offset = N.asarray(scanner.singleOutput.data.T * \
				# scanner.coordinateToChannelMapping.I).flatten()
				coordinateOffset = N.array([0]) 
				calibrationVoltages = N.array( \
					[[ 0.87195651,  1.30929451,  1.12049607],
       				[ 0.35943293,  0.36746963, -0.23154827]])
				responseTime = 1e-3
			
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
#					[ 96746.65653582, -10537.79758976],\
#      				[-12577.06534966, -99630.08630323]])
					[ 105154.63916054,   -1062.4868503 ],
   					[     -0.        ,  103061.22447949]])
					#[  99999.999986  ,   -9001.78253029],
      				#[ -11111.11110956, -101020.00395108]]) 
				coordinateOffset = N.array( \
#					[  3.25705882e-05,  -4.16504951e-05])
#					[  4.03127451e-05,  -4.09613861e-05])
					[  30e-6,   30e-6])  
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
			
			class NPFSM300:
				device = 1
				channels = (0, 1)
				# since the galvos have a cutoff-frequency of roughly
				# 1kHz, a sample rate of 10kHz should be sufficient:
				sampleRate = 10000
				numberOfSamples = 10000
		
				# The following dictionary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((1, 0, 0)),
					'left' : N.array((-1, 0, 0)),
					'front' : N.array((0, 1, 0)),
					'back' : N.array((0, -1, 0)),
					'up' : N.array((0, 0, 1)),
					'down' : N.array((0, 0, -1))}
				
				# limit coordinates to 20e-6 meters:
					
				
				# theoretically, +/- 100umm should be possible
				coordinateRanges = N.array((( -50e-6, -50e-6),(50e-6, 50e-6)))
				
				# limit output voltages to 0 - 10 Volts:
				dataRanges = N.array(((-1, -1), (1, 1))) * 10.0
				lateralCenterPosition = N.array([ 0, 0])
				sliderInversion = [False, False] 
			
				coordinateToChannelMapping = N.matrix([ \
					[      0.        ,  103191.48886638],
 					[-131506.84889425,   -1413.58203927]])
				
				coordinateOffset = N.array([0, 0])

				calibrationVoltages = N.array( \
					[[5.0, 2.0, 8.0],[5.0, 8.0, 9.0]])
			
		class LabA4:
			class ETLlens:
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((1,)), 'left' : N.array((-1,)),
					'front' : N.array((0,)), 'back' : N.array((0,)),
					'up' : N.array((0,)), 'down' : N.array((0,))}
				
				
				
				# limit output voltages to -3.0 - +3.0 Volts:
				lateralCenterPosition = N.array([0])
				sliderInversion = [False]
				coordinateToChannelMapping = N.matrix([[1.0]])* 1e4
						
				# Unit is V pro Meter
				# from this, the datarange can be computed
				# to be 500e-6m*1413V/m=0.7065V
				# or be set to the max that can be applied to
				# the galvo
				dataRanges = N.array(((-1.5, ), (3.5, ))) 
				
				# limit coordinates to 400e-6 meters:
				coordinateRanges = N.array(((-1.5, ), (3.5, ))) * 100e-6
				#
				coordinateOffset = N.array([0])
				calibrationVoltages = N.array([[-0.15, -0.1, -0.05, \
					0, 0.05, 0.1, 0.15]])
				
			class GalvoMirror:
				device = 1
				channels = [2]
				# since the galvo has a cutoff-frequency of roughly
				# 3kHz, a sample rate of 20kHz should be sufficient:
				sampleRate = 20000
				numberOfSamples = 20000
				responseTime = 0.02 #seconds
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((1,)), 'left' : N.array((-1,)),
					'front' : N.array((0,)), 'back' : N.array((0,)),
					'up' : N.array((0,)), 'down' : N.array((0,))}
				
				# limit coordinates to 400e-6 meters:
				coordinateRanges = N.array(((-1, ), (1, ))) * 500e-6
				
				# limit output voltages to -3.0 - +3.0 Volts:
				lateralCenterPosition = N.array([0])
				sliderInversion = [False]
				coordinateToChannelMapping = N.matrix([[1421.77648417]])    #N.matrix([[1410.9357045]])
						
				# Unit is V pro Meter
				# from this, the datarange can be computed
				# to be 500e-6m*1413V/m=0.7065V
				# or be set to the max that can be applied to
				# the galvo
				dataRanges = N.array(((-3.0, ), (3.0, ))) 
				#
				coordinateOffset = N.array([0])
				calibrationVoltages = N.array([[-0.15, -0.1, -0.05, \
					0, 0.05, 0.1, 0.15]])
			
			class PhaseShifter:
				device = 1
				channels = [3]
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
				
				# limit coordinates to 100e-6 meters:
				coordinateRanges = \
					N.array(((0, ), (1, ))) * 100e-6
				
				# limit output voltages to 0 - 10 Volts:
				dataRanges = N.array(((0, ), (10.0, )))
				lateralCenterPosition = N.array([0])
				sliderInversion = [False]
				coordinateToChannelMapping = N.matrix([[1e5]])
				# equivalent to 10V needed to displace 100um
				# Unit is V pro Meter
				coordinateOffset = N.array([0])
				calibrationVoltages = N.array([[0,-0.2,0.2]])
			
			class PJnanoSX400capMonitor:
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
				
				# limit coordinates to 320e-6 meters:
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
				
			class PJnanoSX400capDigitalControl:
				device = 1
				channels = [0]
				port = 0
				linesRelativeMove=[8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22, 23, 24]
				linesClock=[3]
				linesClear=[4]
				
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
				
				# limit coordinates to 320e-6 meters:
				coordinateRanges = \
					N.array(((0, ), (1, ))) * 290e-6
				
				# limit output voltages to 0 - 10 Volts:
				dataRanges = N.array(((0, ), (10.0, )))
				lateralCenterPosition = N.array([0])
				sliderInversion = [False]
				#coordinateToChannelMapping = N.matrix([[31125]])
				coordinateToChannelMapping = N.matrix([[34333]])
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

			class PI_PiezoScanMirror:
				# sm S-330-4SL receives voltages 0-10V
				# set potentionmeter offset to 5V
				# NIDAQ output voltages -5V to 5V refer to -3mm to 3mm in BFP
				# JR: why was offset set so 4.5 V? Now the range is from 
				# -1 V till 10V!
				device = 1 # PCI6229, 4 analog outputs
				channels = [2,3] # custom NIDAQ box ports
				sampleRate = 1000	 # adjusted sR with oscilloscope
				numberOfSamples = 100 #??
				
				# The following dictionary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0, -1)),
					'left' : N.array((0, 1)),
					'front' : N.array((-1, 0)),
					'back' : N.array((1, 0)),
					'up' : N.array((0, 0)),
					'down' : N.array((0, 0))}
				
				# limit coordinates to 3mm (slightly more than the 
				# radius of the BFP)
				coordinateRanges = \
					N.array(((0, 0), (2, 2))) * 5
				
				# limit output voltages to 10 Volts:
				# negative values are needed in open loop operation, since
				# there's an offset of around 1.3 V to be compensated
				maxSpeed = 1e-1 # just any value - not used
				dataRanges = N.array(((0.0, 0.0), (1, 1))) * 10.0
				lateralCenterPosition = N.array([5, 5])
				sliderInversion = [True, True] 
				#coordinateToChannelMapping = N.matrix([
				#	[1.499862013e3, 0.],
				#	[0., 1.499862013e3]])
				coordinateToChannelMapping = N.matrix([
					[1, 0.],
					[0., 1]])
				# equivalent to the inverse of the slope of the lateral 
				# beam position vs. the voltage
				# Unit is V per Meter
				# from this, the datarange can be computed
				# to be 3e-3m*1.65e3V/m=4.95V
				# or be set to the max that can be applied to
				# the galvo
#  				coordinateOffset = N.array([3.33364e-3, 3.33364e-3]) #old values
 				coordinateOffset = N.array([0.0, 0.0])
				calibrationVoltages = N.array([[0,0,0],[0,0,0]])
# 				responseTime = 1e-3
				

			class PI_PiezoPhaseShiftMirror:
				# ps S-303OL receives voltages 0-10V
				# NIDAQ output voltages 0V - 10V refer to 0 - 2.8um travel
				device = 3 # PCI6229, 4 analog outputs
				channels = [2] # NI BNC2120
				# samples any 0.5ms
				sampleRate = 2000
				numberOfSamples = 2000
		
				# The following dictonary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0, 0)),
					'left' : N.array((0, 0)),
					'front' : N.array((-1, 0)),
					'back' : N.array((1, 0)),
					'up' : N.array((0, 0)),
					'down' : N.array((0, 0))}
				
				# limit coordinates to 1.16um (grating displacement)
				# consider, the mirror displacement is about the double value
				coordinateRanges = \
					N.array(((0,),(1,))) * 1e-6
				
				# limit output voltages to 10 Volts:
				maxSpeed = 4e-6 # just any value - not used
				dataRanges = N.array(((0, ), (1, ))) * 10.0
				lateralCenterPosition = N.array([0e-6])
				sliderInversion = [True] 
				coordinateToChannelMapping = N.matrix([[3073770]])
				coordinateOffset = N.zeros(1)
				calibrationVoltages = N.array([[0,0,0]])
# 				responseTime = 1e-3
				
				
			class GalvosSunny:
				device = 3 # NI 9263 Dev3
				channels = [0, 1]
				# since the galvos have a cutoff-frequency of roughly
				# 1kHz, a sample rate of 10kHz should be sufficient:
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
					N.array(((-1, -1), (1, 1))) * 5e-3
				
				# limit output voltages to 2.5 Volts:
				dataRanges = N.array(((-1., -1.), (1., 1.))) * 5.0
				lateralCenterPosition = N.array([0e-6, 0e-6])
				sliderInversion = [True, True]
				coordinateToChannelMapping = N.matrix( \
					[[1000.,      0.        ],
        			[   0., 1000.]])
					#[[  2.29183282,  75.057525  ],
        			#[-73.33865039,   2.00535372]]) 
					#[1.0, 0],
					#[0, 1.0]])*10.0/40.0*1e6	# Grad
				# misalignment of mirrors is corrected with offset position
				# offset = N.asarray(scanner.singleOutput.data.T * \
				# scanner.coordinateToChannelMapping.I).flatten()
				coordinateOffset = N.array( \
					[ 0., 0.])
				calibrationVoltages = N.array( \
					[[0,  1.5,  0],
       				[0,  0, 1.5]])
				responseTime = 1e-3
				
				
		class LabB4:
			
			class GalvoMirror:
				device = 1 # 
				channels = [0] # 
				# since the galvo has a cutoff-frequency of roughly
				# 3kHz, a sample rate of 20kHz should be sufficient:
				# ??? Data above correct for our mirror ???
				sampleRate = 20000 # (Hz) TODO -> 1 sample = 50us 
				numberOfSamples = 10000 # TODO
#				actualNumberOfSamples = 10000
				#responseTime = 0.02 #seconds TODO 
		
				# The following dictionary connects a movement like
				# 'right' to a set of position changes like
				# (0, -1, 0) corresponding to x, y, z.
				directions = {
					'right' : N.array((0,)), 'left' : N.array((0,)),
					'front' : N.array((-1,)), 'back' : N.array((1,)),
					'up' : N.array((0,)), 'down' : N.array((0,))}
				
				# limit coordinates to 400e-6 meters:
				# this is suitable for 40x and 63x objectives (lateral FOV on ANdor Neo: 
				# 350um and 222.2um respectively ) - change for other magnifications
				coordinateRanges = N.array(((-1, ), (1, ))) * 200e-6
				
				# limit output voltages to -10 - +10 Volts:
				lateralCenterPosition = N.array([0])
				sliderInversion = [True]
				
				coordinateToChannelMapping = N.matrix([[5.804523456689695e+04]])/5.0 # M_TS=2
#				coordinateToChannelMapping = N.matrix([[2.0454545454545e+03]]) # M_TS=2
				#coordinateToChannelMapping = N.matrix([[5.804523456689695e+04]]) #M_TS=5, determined on 30.01.
				# equivalent to the inverse of the slope of the lateral 
				# beam position vs. the voltage
				# Unit is V pro Meter
				# from this, the datarange can be computed
				# to be 200e-6m*40925.557V/m=8.185V
				# or be set to the max that can be applied to
				# the galvo
				dataRanges = N.array(((-10, ), (10, )))
				#
				coordinateOffset = N.array([0])
				calibrationVoltages = N.array([[-0.15, -0.1, -0.05, \
					0, 0.05, 0.1, 0.15]])
		
		
			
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
			axialStartPosition = 250e-6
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
		port = 'COM7'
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
			rs232Port = 9
			baud = 9600
			
			coordinateToChannelMapping = N.matrix( \
				[[1]])*1894.4 		
			#dataRanges = N.array(((0), (360))) * 1894.4
			coordinateRanges = N.array([[0],[360]])
			
		class LabB4:
			#the Motion Controller controls a rotating positioner
			#for the infinite datarange or, the periodic datarange
			#between 0 and 360deg sliders make no sense...
			#the angle is displayed in degree
			
			nAxes = 1
			dllPath = None
			rs232Port = 10 #actually COM11 in Windows settings
			baud = 9600
			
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
			baud = 9600
			
			coordinateToChannelMapping = N.matrix( \
				[[1]])*1894.4 		
			#dataRanges = N.array(((0), (360))) * 1894.4
			coordinateRanges = N.array([[0],[360]])
			
			
			
	class PI_C863_Controller:
		
		class BioMiserb:
			"""
			Uses the Mercury GCS command set!
			"""
			
			szStagesNames = "M-110.1DG\nM-110.1DG\nM-110.1DG\n"
			nAxes             = 3
			dllPath 	= "C:/Program Files/PI/Mercury/PI_GCS2_DLL/PI_Mercury_GCS_DLL.dll"
			rs232Port	= 1 # use the system COM port no. here!! (at all other RS232 devices use system COM port no -1)  
			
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
			
		
		class LabB4:
			"""
			Uses the GCS2 command set
			"""
			
			StagesNamesToSet	= ["M-110.1DG-NEW", "M-110.1DG-NEW","M-110.1DG-NEW"]
			
			nAxes             	= 3
			dllPath 			= "C:/ProgramData/PI/GCSTranslator/PI_GCS2_DLL_x64.dll"
			rs232Port			= 1 # use the system COM port no. here
									# -> port no. used for initializing Mercury-DLL, not python serial class
			baud 				= 115200 #38400 
			
			sliderInversion = [False, False, False]
			directions = {
			'right' : N.array((0, 1, 0)),
			'left' : N.array((0, -1, 0)),
			'front' : N.array((1, 0, 0)),
			'back' : N.array((-1, 0, 0)),
			'up' : N.array((0, 0, -1)),
			'down' : N.array((0, 0, 1))}
			
			coordinateToChannelMapping = N.matrix( \
				[[1, 0, 0], \
				[0, 1, 0], \
				[0, 0, 1]])*1e3 		
			
			coordinateOffset = N.array([0.0,0.0,0.0])
			lateralCenterPosition = N.array([2.5, 2.5,2.5])*1.0e-3 # units of Positioner-class (m)
			

			coordinateRanges = N.array([[0,0,0],[5,4,5]])*1e-3 	# limits due to sample chamber and det objective
																# in units of Positioner (m)
			dataRanges = N.array(((0,0,0.0), (5.0, 4.0, 5.0))) * 1.0	# in units of controller (mm)
			
			deltaPosMin = 10*1E-9;	# minimum step size in m 
			
			velocity = [1,1,1] 			# (mm/s) try max velocity of 1 mm/s first
			minVel = [1E-4,1E-4,1E-4]	# minimum accepted velocity (0.1um/s)
			maxVel = [1,1,1]			# maximum accepted velocity (1mm/s)
			
			#flags controlling stage behaviour
			measTimeFlag = False		# measures the exectution time of the positioning commands
			waitForMovFlag = True		# wait for Movement done or not?


	class PiezoConcept:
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
		baudrate = 115200
		# The channel mapping controls how coordinates in
		# x, y, z are connected to the three channels of the
		# piezo driver.
		# The ratio between distance in meters and the value
		# that has to be send to the driver is 2^16 / 80um in
		# each channel.
		coordinateToChannelMapping = N.matrix([ \
			[0, 1, 0], \
			[1, 0, 0], \
			[0, 0, 1]]) * 1
		# ranges per channel
		dataRanges = N.array(((0, 0, 0), (1, 1, 1))) * \
			(2 ** 16 - 1)
		#ranges per coordinate
		coordinateRanges = N.array(((0, 0, 0), (1, 1, 1))) * \
			79.998e-6
		# This defines if the sliders in the associated
		# PositionerControlWindow shall be inverted (coordinatewise)
		sliderInversion = [True, True, True]
		lateralCenterPosition = N.array([100e-6, 100e-6])
		axialStartPosition = 50e-6
		#responseTime = 50e-3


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

		class DummyGalvos:
			device = 'DummyDevice'
			channels = (0, 1)
			ranges = N.array(((0, 0), (1, 1))) * 10.0
			positionsToVoltageMatrix = N.array( \
				[[-369430, -102182, 0],
				[-102182, 369430, 0],
				[0, 0, 0]])
			positionsOffset = N.array([[0], [0], [0]])
			voltageOffset = N.array([[0], [0], [0]])
			
			sliderInversion = [True, True, True]
			coordinateRanges = \
				N.array(((0, 0, 0), (10.0 / 369430, 10.0 / 369430, 0)))
	
	class SpatialLightModulator:
		
		class LabA2:
			displayPosition = (1680*2+1+(1920-1080)/2, 0)
			coordinateRanges = N.array( \
			 [[-1, 1], [-1, 1], [-1, 1]])*300e-6
			centerPosition = N.zeros((2,3))
			hologramName = 'SLM-Hologram'
			size = (1080, 1080)
			axisAngle = (0, 0)
			axisPosition = (530, 530)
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
			axisAngle = (0, 0)
			axisPosition = (530, 540)
			bfpRadius = 475 # pixels
			firstOrderGratingPeriod = 0
			firstOrderGratingAngle = 0.
			apertureGratingPeriod = 5
			apertureGratingAngle = 180.
			clearPosition = N.array([[39e-6],[-6.3e-6],[0]])
			waveLength = 1064e-9
			pixelSize = 8e-6 * 138.4/52.5*200/400
			focusingLength = 4.11e-3
			estimatedMagnification = 200./52.5*138.4/4.11
			magnification = N.array( \
				[[-0.13      , -0.98      ,  0.        ],
       			[ 0.96      , -0.13      ,  0.        ],
          		[ 0.        ,  0.        ,  0.71428571]])
			zernikeFactors = N.zeros(12)
	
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