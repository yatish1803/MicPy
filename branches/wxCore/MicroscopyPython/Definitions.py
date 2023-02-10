import ctypes as C
import numpy as N
import wx

class NIDAQ:
	deviceIdentifierString = '/Dev'
	portIdentifierString = '/port'
	lineIdentifierString = '/line'
	
	inputIdentifierString = '/ai'
	outputIdentifierString = '/ao'
	startTriggerIdentifierString = '/StartTrigger'

	errorStringLength = 500
	
	# The following definitions are take from NIDAQmx.h.
	DAQmx_Val_Cfg_Default = -1
	DAQmx_Val_RSE = 10083
	DAQmx_Val_NRSE = 10078
	DAQmx_Val_Diff = 10106
	DAQmx_Val_PseudoDiff = 12529
	DAQmx_Val_RisingSlope = 10280
	DAQmx_Val_FallingSlope = 10171
	DAQmx_Val_Rising = 10280
	DAQmx_Val_Falling = 10171
	DAQmx_Val_Volts = 10348
	DAQmx_Val_FiniteSamps = 10178
	DAQmx_Val_ContSamps = 10123
	DAQmx_Val_GroupByChannel = 0
	DAQmx_Val_GroupByScanNumber = 1
	DAQmx_Val_Task_Start = 0
	DAQmx_Val_Task_Stop = 1
	DAQmx_Val_Task_Verify = 2
	DAQmx_Val_Task_Commit = 3
	DAQmx_Val_Task_Reserve = 4
	DAQmx_Val_Task_Unreserve = 5
	DAQmx_Val_Task_Abort = 6
	DAQmx_Val_HWTimedSinglePoint = 12522
	DAQmx_Val_ChanPerLine = 0
	DAQmx_Val_DoNotInvertPolarity = 0
	DAQmx_Val_Ticks = 10304
	DAQmx_Val_ChangeDetectionEvent = 12511
	DAQmx_Val_StartTrigger         = 12491
	DAQmx_Val_ContSamps = 10123
	DAQmx_Val_Seconds = 10364
	DAQmx_Val_High = 10192
	DAQmx_Val_Low = 10214
	DAQmx_Val_SynchronousEventCallbacks = 1
	
	class PCI6133:
		availableInputRanges = [
		 (-1.25, 1.25),
		 (-2.5, 2.5),
		 (-5.0, 5.0),
		 (-10.0, 10.0)]
			
	class PCI6110:
		availableInputRanges = [
		 (-0.2, 0.2),
		 (-0.5, 0.5),
		 (-1.0, 1.0),
		 (-2.0, 2.0),
		 (-5.0, 5.0),
		 (-10.0, 10.0),
		 (-20.0, 20.0),
		 (-42.0, 42.0)]
		availableOutputRanges = [
		 (-10.0, 10.0)]
		
	class PCI6229:
		availableInputRanges = [
		 (-0.2, 0.2),
		 (-1.0, 1.0),
		 (-5.0, 5.0),
		 (-10.0, 10.0)]
		availabelOutputRanges = [
		 (-10.0, 10.0)]
		
	class PCI6259:
		availableInputRanges = [
		 (-0.1, 0.1),
		 (-0.2, 0.2), 
		 (-0.5, 0.5),
		 (-1.0, 1.0),
		 (-2.0, 2.0),
		 (-5.0, 5.0),
		 (-10.0, 10.0)]
		availableOutputRanges = [
		 (-5.0, 5.0),
		 (-10.0, 10.0)]
	
	class PCI6323:
		availableInputRanges = [
		 (-0.2, 0.2), 
		 (-1.0, 1.0),
		 (-5.0, 5.0),
		 (-10.0, 10.0)]
		availableOutputRanges = [
		 (-10.0, 10.0)]		

class Cameras:
	class PVCamera:
		# The following definitions are taken from pvcam.h
		# and master.h.
		ERROR_MSG_LEN = 255
		CAM_NAME_LEN = 32
		OPEN_EXCLUSIVE = C.c_int16(0)
		PARAM_PAR_SIZE = C.c_uint32(100794425)
		PARAM_SER_SIZE = C.c_uint32(100794426)
		PARAM_BIT_DEPTH= C.c_uint32(16908799)
		ATTR_CURRENT = C.c_uint32(0)
		ATTR_TYPE = C.c_uint32(2)
		TIMED_MODE = 0
		CIRC_OVERWRITE = 1
		CCS_HALT = 1
		readout_states = ['READOUT_NOT_ACTIVE', \
			'EXPOSURE_IN_PROGRESS', \
			'READOUT_IN_PROGRESS', \
			'READOUT_COMPLETE', \
			'READOUT_FAILED', \
			'ACQUISITION_IN_PROGRESS']
		continiousBufferSize = 10
		
	class AxioCam:
		callbackStates = {
			1: 'mcamStatusStarted',
		  	2: 'mcamStatusReadout'}
		errorCode = {
			0 : 'NOERR',
			1 : 'DOWNLOADERR',
			2 : 'INITERR',
			3 : 'NOCAMERA',
			4 : 'ABORTERR',
			5 : 'WHITEERR',
			6 : 'IMAGESIZEERR',
			7 : 'NOMEMERR',
			8 : 'PARAMERR',
			10 : 'CAMERABUSY',
			11 : 'CAMERANOTSTARTED',
			12 : 'BLACKREFTOOBRIGHT',
			13 : 'WHITEREFTOOBRIGHT',
			14 : 'WHITEREFTOODARK',
			15 : 'NOTIMPLEMENTED',
			16 : 'NODEVICEFOUND',
			17 : 'HARDWAREVERSIONCONFLICT',
			18 : 'FIRMWAREVERSIONCONFLICT',
			20 : 'READERROR',
			21 : 'TRIGGERERROR',
			22 : 'BANDWIDTHERROR',
			23 : 'RESOURCEERROR',
			24 : 'ATTACHERROR',
			25 : 'CHANNELERROR',
			26 : 'STOPERROR',
			27 : 'WRITEERROR',
			28 : 'EPROMERR',
			29 : 'BUSRESETERR'}
		minExposureTime = 1*1e-3
		maxExposureTime = 60
		chipSize = N.array([1040, 1388])
		
	class ScreenshotCamera:
		DataRayRegion = [86, 694, 297, 924]
		
	class DCAMCamera:
		captureMode = {
			'ccCapture_Snap' : 0,
			'ccCapture_Sequence' : 1}
		status = {
			0: 'DCAM_STATUS_ERROR',
            1: 'DCAM_STATUS_BUSY',
            2: 'DCAM_STATUS_READY',
            3: 'DCAM_STATUS_STABLE',
            4: 'DCAM_STATUS_UNSTABLE'}
		triggerMode = {
			'internal': 1,
			'edge': 2,
			'level': 4,
			'software': 32,
			'neg' : 0,
			'pos' : 1}
		triggerModeInv = {
			1 : 'internal',
			2 : 'edge',
			4 : 'level',
			32 : 'software',
			0 : 'neg',
			1 : 'pos'}
		others = {
			'DCAM_IDMSG_SETPARAM' : 513,
			'DCAM_IDMSG_GETPARAM' : 514,
			'DCAM_IDPARAM_FEATURE' : 0xC00001E1,
			'DCAM_IDPARAM_FEATURE_INQ' : 0x800001A1,
			'DCAM_IDPARAM_SUBARRAY' : 3221225954,
			'DCAM_IDPARAM_SUBARRAY_INQ' : 2147484066,
			'DCAM_IDPARAM_FRAME_READOUT_TIME_INQ' : 0x800001A3}
		# some of these features are found in the dcamapix.h file 
		waitEvents = {
			'DCAM_EVENT_FRAMESTART': 1,
			'DCAM_EVENT_FRAMEEND': 2,
			'DCAM_EVENT_CYCLEEND': 4,
			'DCAM_EVENT_VVALIDBEGIN': 8}
		# these values are found in dcamapi.h
		extendedIDFeatures = {
			'gain' : 2,
			'gamma' : 6,
			'exposureTime' : 14,
			'lightmode' : 17}
		# these values are found in the features.h file
	
	class UEyeCamera:
		minExposureTime = 35e-6
		maxExposureTime = 0.98
		AOIWidthMin = 32
		AOIWidthMax = 1280
		AOIWidthStep = 16
		AOIHorizontalGrid = 4
		AOIHeightMin = 4
		AOIHeightMax = 1024
		AOIHeightStep = 2
		AOIVerticalGrid = 2
		IS_SET_IMAGE_AOI = 0x8002
		IS_DONT_WAIT = 0x0000
		IS_VIDEO_FINISH = 1
		IS_FORCE_VIDEO_STOP = 0x4000
		binning = {
			'IS_BINNING_DISABLE' : 0x00, \
			'IS_BINNING_2X_VERTICAL': 0x0001, \
			'IS_BINNING_2X_HORIZONTAL': 0x0002, \
			'IS_BINNING_3X_VERTICAL': 0x0010, \
			'IS_BINNING_3X_HORIZONTAL': 0x0020, \
			'IS_BINNING_4X_VERTICAL': 0x0004, \
			'IS_BINNING_4X_HORIZONTAL': 0x0008}
		subSampling = {
			'IS_SUBSAMPLING_DISABLE' : 0x00, 
			'IS_SUBSAMPLING_2X_VERTICAL' : 0x0001, 
			'IS_SUBSAMPLING_2X_HORIZONTAL' : 0x0002, 
			'IS_SUBSAMPLING_4X_VERTICAL' : 0x0004, 
			'IS_SUBSAMPLING_4X_HORIZONTAL' : 0x0008}
		class UEyeSensorInfo(C.Structure):
			_fields_ = [ \
				("SensorID", C.c_uint16), \
				("strSensorName", C.c_char * 32), \
				("nColorMode", C.c_char), \
				("nMaxWidth", C.c_uint32), \
				("nMaxHeight", C.c_uint32), \
				("bMasterGain", C.c_int32), \
				("bRGain", C.c_int32), \
				("bGGain", C.c_int32), \
				("bBGain", C.c_int32), \
				("bGlobShutter", C.c_int32), \
				("reserved", C.c_char * 16)]
		class colorModes:
			IS_SET_CM_RGB32 = 0
			IS_SET_CM_RGB24 = 1
			IS_SET_CM_RGB16 = 2
			IS_SET_CM_RGB15 = 3
			IS_SET_CM_Y8 = 6
			IS_SET_CM_RGB8 = 7
			IS_SET_CM_BAYER = 11
			IS_SET_CM_UYVY = 12
			IS_SET_CM_UYVY_MONO = 13
			IS_SET_CM_UYVY_BAYER = 14
			IS_SET_CM_CBYCRY = 23
			IS_SET_CM_RGBY = 24
			IS_SET_CM_RGB30 = 25
			IS_SET_CM_Y12 = 26
			IS_SET_CM_BAYER12 = 27
			IS_SET_CM_Y16 = 28
			IS_SET_CM_BAYER16 = 29

	class Mil:
		M_DEFAULT = C.c_long(0x10000000)
		M_WINDOWED	= C.c_long(0x01000000)
		M_SIZE_X	 = C.c_long(1002)
		M_SIZE_Y	 = C.c_long(1003)
		M_SIZE_BYTE = C.c_long(5061)
		M_NULL		= C.c_long(0)
		M_IMAGE		= C.c_int64(0x00000004)
		M_GRAB		= C.c_int64(0x00000008)
		M_DISP		= C.c_int64(0x00000020)
		M_PROC		= C.c_int64(0x00000010)
		M_IMAGE_GRAB= C.c_int64(0x0000000c)
		M_IMAGE_GRAB_DISP= C.c_int64(0x0000002c)
		M_IMAGE_GRAB_DISP_PROC = C.c_int64(0x0000003c)
		M_SYSTEM_SOLIOS = "\\\\.\\M_SYSTEM_SOLIOS" 
		M_GRAB_IN_PROGRESS	= C.c_long(4128)
		
	class ProsilicaGigE:
		minExposureTime = 8.e-6
		maxExposureTime = 60
		chipSize = N.array([1024, 1360])
		minBinning = 1
		maxBinning = 8
		
		tPvAccessFlags = {
			'ePvAccessMonitor'     : C.c_int(2),
			'ePvAccessMaster'      : C.c_int(4),
			'__ePvAccess_force_32' : C.c_int(0xFFFFFFFF)}
		
		errorCode = {
			0 : 'No error',
		    1 : 'Unexpected camera fault',
		    2 : 'Unexpected fault in PvApi or driver',
		    3 : 'Camera handle is invalid',
		    4 : 'Bad parameter to API call',
		    5 : 'Sequence of API calls is incorrect',
		    6 : 'Camera or attribute not found',
		    7 : 'Camera cannot be opened in the specified mode',
		    8 : 'Camera was unplugged',
		    9 : 'Setup is invalid (an attribute is invalid)',
		    10 : 'System/network resources or memory not available',
		    11 : '1394 bandwidth not available',
		    12 : 'Too many frames on queue',
		    13 : 'Frame buffer is too small',
		    14 : 'Frame cancelled by user',
		    15 : 'The data for the frame was lost',
		    16 : 'Some data in the frame is missing',
		    17 : 'Timeout during wait',
		    18 : 'Attribute value is out of the expected range',
		    19 : 'Attribute is not this type (wrong access function)',
		    20 : 'Attribute write forbidden at this time',
		    21 : 'Attribute is not available at this time',
		    22 : 'A firewall is blocking the traffic (Windows only)'}
		
		frameStartTriggerModes = ['Freerun', 'SyncIn1', 'SyncIn2', 'SyncIn2', \
								  'SyncIn3', 'SyncIn4', 'FixedRate', 'Software']

	class QImagExiAqua:
		chipSize = N.array([1040, 1392])
		readOutTime = 0.100 #maximum readoutTime, to be on the safe side
		
		readOutTimeBuffer = 5E-3 #Count 5ms to every computed readOut. Just to get sure...
		
		class QCam_CamListItem(C.Structure):
			_fields_ = [("cameraID",C.c_ulong),("cameraType",C.c_ulong),\
				("uniqueID",C.c_ulong),("isOpen",C.c_ulong),\
				("_reserved",(C.c_ulong*10))]
			
		class QCam_Settings(C.Structure):
			_fields_ = [("size", C.c_ulong),\
					    ("_private_data", (C.c_ulong*64))]

		class QCam_Frame(C.Structure):
			_fields_ = [("pBuffer",C.c_voidp),("bufferSize",C.c_ulong),\
					  ("format",C.c_ulong),("format",C.c_ulong),\
    		          ("width",C.c_ulong),("height",C.c_ulong),\
    		          ("size",C.c_ulong),("bits",C.c_ulong),\
    		          ("frameNumber",C.c_ulong),("bayerPattern",C.c_ulong),\
            		  ("errorCode",C.c_ulong),("timeStamp",C.c_ulong),\
            		  ("_reserved",(C.c_ulong*8))]
		
#		qcam_asyncCallbackType = C.WINFUNCTYPE(C.c_voidp,C.c_voidp,\
#								C.c_ulong, C.c_ulong,C.c_ulong)

		QCam_Handle = C.c_voidp
		qerrSuccess              = 0
		
		class QCam_qcCallbackFlags:
			qcCallbackReadoutDone			= C.c_long(1)	
			#Callback when QueueFrame (or QueueSettings) is done
			qcCallbackExposeDone	= C.c_long(2)
			qcCallbackReadOutAndExposureDone = C.c_long(3)	
			#Callback when exposure is done (readout starts)
			#For cameras manufactured after March 1, 2004 and all MicroPublishers
			#This callback is not guaranteed to occur

		
		
		#Param64:
		class Param64:
			qprm64Exposure	         = C.c_int(0) #exposureTime in ns
		
		#Param32:
		class Param32:
			qprmGain			    = 0	# Deprecated
			qprmOffset				= 1	# Deprecated
			qprmExposure			= 2	# Exposure in microseconds
			qprmBinning				= 3	# Symmetrical binning	(ex: 1x1 or 4x4)
			qprmHorizontalBinning	= 4	# Horizonal binning	(ex: 2x1)
			qprmVerticalBinning		= 5	# Vertical binning		(ex: 1x4)
			qprmReadoutSpeed		= 6	# Readout speed (see QCam_qcReadoutSpeed)
			qprmTriggerType			= 7	# Trigger type (see QCam_qcTriggerType)
			qprmColorWheel			= 8	# Manual control of current RGB filter 
			#wheel color
			qprmCoolerActive		= 9	# 1 turns cooler on, 0 turns off
			qprmExposureRed			= 10# For RGB filter mode, exposure (us) of 
			#red shot
			qprmExposureBlue		= 11# For RGB filter mode, exposure (us) of 
			#blue shot
			qprmImageFormat			= 12# Image format (see QCam_ImageFormat)
			qprmRoiX				= 13# Upper left X coordinate of the ROI
			qprmRoiY				= 14# Upper left Y coordinate of the ROI
			qprmRoiWidth			= 15# Width of ROI, in pixels
			qprmRoiHeight			= 16# Height of ROI, in pixels
			qprmReserved1			= 17
			qprmShutterState		= 18# Shutter position
			qprmReserved2			= 19
			qprmSyncb				= 20# Output type for SyncB port 
			#(see QCam_qcSyncb)
			qprmReserved3			= 21
			qprmIntensifierGain		= 22# Deprecated
			qprmTriggerDelay		= 23# Trigger delay in nanoseconds
			qprmCameraMode			= 24# Camera mode (see QCam_Mode)
			qprmNormalizedGain		= 25# Normalized camera gain (micro units)
			qprmNormIntensGaindB	= 26# Normalized intensifier gain dB 
			#(micro units)
			qprmDoPostProcessing	= 27# Turns post processing on and off, 
			#1 = On 0 = Off
			qprmPostProcessGainRed	= 28# Post processing red gain
			qprmPostProcessGainGreen= 29# Post processing green gain
			qprmPostProcessGainBlue	= 30# Post processing blue gain
			qprmPostProcessBayerAlgorithm= 31# Post processing bayer algorithm 
			#to use (see QCam_qcBayerInterp in QCamImgfnc.h)
			qprmPostProcessImageFormat= 32# Post processing image format	
			qprmFan					= 33# Fan speed (see QCam_qcFanSpeed)
			qprmBlackoutMode		= 34# Blackout mode, 1 turns all lights off,
			#0 turns them back on
			qprmHighSensitivityMode	= 35# High sensitivity mode, 1 turns high 
			#sensitivity mode on, 0 turns it off
			qprmReadoutPort			= 36# The readout port 
			#(see QCam_qcReadoutPort)
			qprmEMGain				= 37# EM (Electron Multiplication) Gain 
			qprmOpenDelay			= 38# Open delay for the shutter.  
			#Range is 0-419.43ms.
			#Must be smaller than expose time - 10us.  (micro units)
			qprmCloseDelay			= 39# Close delay for the shutter.  
			#Range is 0-419.43ms.  
			#Must be smaller than expose time - 10us.  (micro units)
			qprmCCDClearingMode		= 40# CCD clearing mode 
			#(see QCam_qcCCDClearingModes)
			qprmOverSample			= 41# set the oversample mode, 
			#only available on qcCameraGo21
			qprmReserved5			= 42	
			qprmReserved6			= 43	
			qprmReserved7			= 44	
			qprmReserved4			= 45# QImaging OEM reserved parameter
			qprmReserved8			= 46# QImaging OEM reserved parameter
			qprm_last				= 47
			_qprm_force32			= 0xFFFFFFFF

		#for use with getInfo:
		class getInfo:
			qinfCameraType			= 0# Camera model (see QCam_qcCameraType)
			qinfSerialNumber		= 1# Deprecated
			qinfHardwareVersion		= 2# Hardware version
			qinfFirmwareVersion		= 3# Firmware version
			qinfCcd					= 4# CCD model (see QCam_qcCcd)
			qinfBitDepth			= 5# Maximum bit depth
			qinfCooled				= 6# Returns 1 if cooler is available,
			# 0 if not
			qinfReserved1			= 7# Reserved
			qinfImageWidth			= 8# Width of the ROI (in pixels)
			qinfImageHeight			= 9# Height of the ROI (in pixels)
			qinfImageSize			= 10# Size of returned image (in bytes)
			qinfCcdType				= 11# CDD type (see QCam_qcCcdType)
			qinfCcdWidth			= 12# CCD maximum width
			qinfCcdHeight			= 13# CCD maximum height
			qinfFirmwareBuild		= 14# Build number of the firmware
			qinfUniqueId			= 15# Same as uniqueId in QCam_CamListItem
			qinfIsModelB			= 16# Cameras manufactured after March 1, 
			#2004 return 1, otherwise 0
			qinfIntensifierModel	= 17# Intensifier tube model 
			#(see QCam_qcIntensifierModel)
			qinfExposureRes			= 18# Exposure time resolution (nanoseconds)
			qinfTriggerDelayRes		= 19# Trigger delay Resolution (nanoseconds)
			qinfStreamVersion		= 20# Streaming version
			qinfNormGainSigFigs		= 21# Normalized Gain Significant 
			#Figures resolution
			qinfNormGaindBRes		= 22# Normalized Gain dB resolution 
			#(in micro units)
			qinfNormITGainSigFigs	= 23# Normalized Intensifier Gain 
			#Significant Figures
			qinfNormITGaindBRes		= 24# Normalized Intensifier Gain dB 
			#resolution (micro units)
			qinfRegulatedCooling	= 25# 1 if camera has regulated cooling
			qinfRegulatedCoolingLock= 26# 1 if camera is at regulated 
			#temperature, 0 otherwise
			qinfFanControl			= 29# 1 if camera can control fan speed
			qinfHighSensitivityMode	= 30# 1 if camera has high sensitivity 
			#mode available
			qinfBlackoutMode		= 31# 1 if camera has blackout mode available
			qinfPostProcessImageSize= 32# Returns the size (in bytes) of the 
			#post-processed image
			qinfAsymmetricalBinning	= 33# 1 if camera has asymmetrical 
			#binning (ex: 2x4)
			qinfEMGain				= 34# 1 if EM gain is supported, 0 if not
			qinfOpenDelay			= 35# 1 if shutter open delay controls 
			#are available, 0 if not
			qinfCloseDelay			= 36# 1 if shutter close delay controls 
			#are available, 0 if not
			qinfColorWheelSupported	= 37# 1 if color wheel is supported, 0 
			#if not	
			qinfReserved2			= 38#
			qinfReserved3			= 39#
			qinfReserved4			= 40#
			qinfReserved5			= 41#
			qinf_last				= 42#
			_qinf_force32			= 0xFFFFFFFF

		class ReadOutSpeed:
			qcReadout20M		= 0# 20 MHz
			qcReadout10M		= 1# 10 MHz
			qcReadout5M			= 2# 5  MHz
			qcReadout2M5		= 3# 2.5MHz
			qcReadout1M			= 4# 1  MHz
			qcReadout24M		= 5
			qcReadout48M		= 6
			qcReadout40M		= 7
			qcReadout30M		= 8
			qcReadout_last		= 9
			
		#Trigger Type => qprmTriggerType => qparam32
		qcTriggerNone		    = 0# Depreciated
		#Freerun mode: expose images as fast as possible
		qcTriggerFreerun	    = 0
		#Hardware trigger modes
		qcTriggerEdgeHi		    = 1# Edge triggers exposure start
		qcTriggerEdgeLow	    = 2
		qcTriggerPulseHi	    = 3# Integrate over pulse
		qcTriggerPulseLow	    = 4
		#Software trigger (trigger through API call)
		qcTriggerSoftware	    = 5
		#New hardware trigger modes
		qcTriggerStrobeHi	    = 6# Integrate over pulse without masking
		qcTriggerStrobeLow	    = 7
		qcTrigger_last		    = 8
		
		class ImageFormat:
			#QCam_ImageFormat;
			qfmtRaw8				= 0#Raw CCD output 
			#(this format is not supported)
			qfmtRaw16				= 1#Raw CCD output 
			#(this format is not supported)
			qfmtMono8				= 2#Data is bytes
			qfmtMono16				= 3#Data is shorts, LSB aligned
			qfmtBayer8				= 4#Bayer mosaic; data is bytes
			qfmtBayer16				= 5#Bayer mosaic; data is shorts, 
			#LSB aligned
			qfmtRgbPlane8		    = 6#Separate color planes
			qfmtRgbPlane16			= 7#Separate color planes
			qfmtBgr24				= 8#Common Windows format
			qfmtXrgb32				= 9#Format of Mac pixelmap
			qfmtRgb48				= 10#
			qfmtBgrx32				= 11#Common Windows format
			qfmtRgb24				= 12#RGB with no alpha
			qfmt_last				= 13#
	#QCam_ImageFormat;
		qfmtRaw8				= 0#Raw CCD output 
		#(this format is not supported)
		qfmtRaw16				= 1#Raw CCD output 
		#(this format is not supported)
		qfmtMono8				= 2#Data is bytes
		qfmtMono16				= 3#Data is shorts, LSB aligned
		qfmtBayer8				= 4#Bayer mosaic; data is bytes
		qfmtBayer16				= 5#Bayer mosaic; data is shorts, 
		#LSB aligned
		qfmtRgbPlane8		    = 6#Separate color planes
		qfmtRgbPlane16			= 7#Separate color planes
		qfmtBgr24				= 8#Common Windows format
		qfmtXrgb32				= 9#Format of Mac pixelmap
		qfmtRgb48				= 10#
		qfmtBgrx32				= 11#Common Windows format
		qfmtRgb24				= 12#RGB with no alpha
		qfmt_last				= 13#

	class AndorClara():
		errorCodes = {
			20001 : 'DRV_ERROR_CODES',
			20002 : 'DRV_SUCCESS',
			20003 : 'DRV_VXDNOTINSTALLED',
			20004 : 'DRV_ERROR_SCAN',
			20005 : 'DRV_ERROR_CHECK_SUM',
			20006 : 'DRV_ERROR_FILELOAD',
			20007 : 'DRV_UNKNOWN_FUNCTION',
			20008 : 'DRV_ERROR_VXD_INIT',
			20009 : 'DRV_ERROR_ADDRESS',
			20010 : 'DRV_ERROR_PAGELOCK',
			20011 : 'DRV_ERROR_PAGEUNLOCK',
			20012 : 'DRV_ERROR_BOARDTEST',
			20013 : 'DRV_ERROR_ACK',
			20014 : 'DRV_ERROR_UP_FIFO',
			20015 : 'DRV_ERROR_PATTERN',
			20017 : 'DRV_ACQUISITION_ERRORS',
			20018 : 'DRV_ACQ_BUFFER',
			20019 : 'DRV_ACQ_DOWNFIFO_FULL',
			20020 : 'DRV_PROC_UNKONWN_INSTRUCTION',
			20021 : 'DRV_ILLEGAL_OP_CODE',
			20022 : 'DRV_KINETIC_TIME_NOT_MET',
			20023 : 'DRV_ACCUM_TIME_NOT_MET',
			20024 : 'DRV_NO_NEW_DATA',
			20025 : 'DRV_PCI_DMA_FAIL',
			20026 : 'DRV_SPOOLERROR',
			20027 : 'DRV_SPOOLSETUPERROR',
			20028 : 'DRV_FILESIZELIMITERROR',
			20029 : 'DRV_ERROR_FILESAVE',
			20033 : 'DRV_TEMPERATURE_CODES',
			20034 : 'DRV_TEMPERATURE_OFF',
			20035 : 'DRV_TEMPERATURE_NOT_STABILIZED',
			20036 : 'DRV_TEMPERATURE_STABILIZED',
			20037 : 'DRV_TEMPERATURE_NOT_REACHED',
			20038 : 'DRV_TEMPERATURE_OUT_RANGE',
			20039 : 'DRV_TEMPERATURE_NOT_SUPPORTED',
			20040 : 'DRV_TEMPERATURE_DRIFT',
			20033 : 'DRV_TEMP_CODES',
			20034 : 'DRV_TEMP_OFF',
			20035 : 'DRV_TEMP_NOT_STABILIZED',
			20036 : 'DRV_TEMP_STABILIZED',
			20037 : 'DRV_TEMP_NOT_REACHED',
			20038 : 'DRV_TEMP_OUT_RANGE',
			20039 : 'DRV_TEMP_NOT_SUPPORTED',
			20040 : 'DRV_TEMP_DRIFT',
			20049 : 'DRV_GENERAL_ERRORS',
			20050 : 'DRV_INVALID_AUX',
			20051 : 'DRV_COF_NOTLOADED',
			20052 : 'DRV_FPGAPROG',
			20053 : 'DRV_FLEXERROR',
			20054 : 'DRV_GPIBERROR',
			20055 : 'DRV_EEPROMVERSIONERROR',
			20064 : 'DRV_DATATYPE',
			20065 : 'DRV_DRIVER_ERRORS',
			20066 : 'DRV_P1INVALID',
			20067 : 'DRV_P2INVALID',
			20068 : 'DRV_P3INVALID',
			20069 : 'DRV_P4INVALID',
			20070 : 'DRV_INIERROR',
			20071 : 'DRV_COFERROR',
			20072 : 'DRV_ACQUIRING',
			20073 : 'DRV_IDLE',
			20074 : 'DRV_TEMPCYCLE',
			20075 : 'DRV_NOT_INITIALIZED',
			20076 : 'DRV_P5INVALID',
			20077 : 'DRV_P6INVALID',
			20078 : 'DRV_INVALID_MODE',
			20079 : 'DRV_INVALID_FILTER',
			20080 : 'DRV_I2CERRORS',
			20081 : 'DRV_I2CDEVNOTFOUND',
			20082 : 'DRV_I2CTIMEOUT',
			20083 : 'DRV_P7INVALID',
			20084 : 'DRV_P8INVALID',
			20085 : 'DRV_P9INVALID',
			20086 : 'DRV_P10INVALID',
			20089 : 'DRV_USBERROR',
			20090 : 'DRV_IOCERROR',
			20091 : 'DRV_VRMVERSIONERROR',
			20093 : 'DRV_USB_INTERRUPT_ENDPOINT_ERROR',
			20094 : 'DRV_RANDOM_TRACK_ERROR',
			20095 : 'DRV_INVALID_TRIGGER_MODE',
			20096 : 'DRV_LOAD_FIRMWARE_ERROR',
			20097 : 'DRV_DIVIDE_BY_ZERO_ERROR',
			20098 : 'DRV_INVALID_RINGEXPOSURES',
			20099 : 'DRV_BINNING_ERROR',
			20100 : 'DRV_INVALID_AMPLIFIER',
			20990 : 'DRV_ERROR_NOCAMERA',
			20991 : 'DRV_NOT_SUPPORTED',
			20992 : 'DRV_NOT_AVAILABLE',
			20115 : 'DRV_ERROR_MAP',
			20116 : 'DRV_ERROR_UNMAP',
			20117 : 'DRV_ERROR_MDL',
			20118 : 'DRV_ERROR_UNMDL',
			20119 : 'DRV_ERROR_BUFFSIZE',
			20121 : 'DRV_ERROR_NOHANDLE',
			20130 : 'DRV_GATING_NOT_AVAILABLE',
			20131 : 'DRV_FPGA_VOLTAGE_ERROR',
			20150 : 'DRV_OW_CMD_FAIL',
			20151 : 'DRV_OWMEMORY_BAD_ADDR',
			20152 : 'DRV_OWCMD_NOT_AVAILABLE',
			20153 : 'DRV_OW_NO_SLAVES',
			20154 : 'DRV_OW_NOT_INITIALIZED',
			20155 : 'DRV_OW_ERROR_SLAVE_NUM',
			20156 : 'DRV_MSTIMINGS_ERROR',
			20173 : 'DRV_OA_NULL_ERROR',
			20174 : 'DRV_OA_PARSE_DTD_ERROR',
			20175 : 'DRV_OA_DTD_VALIDATE_ERROR',
			20176 : 'DRV_OA_FILE_ACCESS_ERROR',
			20177 : 'DRV_OA_FILE_DOES_NOT_EXIST',
			20178 : 'DRV_OA_XML_INVALID_OR_NOT_FOUND_ERROR',
			20179 : 'DRV_OA_PRESET_FILE_NOT_LOADED',
			20180 : 'DRV_OA_USER_FILE_NOT_LOADED',
			20181 : 'DRV_OA_PRESET_AND_USER_FILE_NOT_LOADED',
			20182 : 'DRV_OA_INVALID_FILE',
			20183 : 'DRV_OA_FILE_HAS_BEEN_MODIFIED',
			20184 : 'DRV_OA_BUFFER_FULL',
			20185 : 'DRV_OA_INVALID_STRING_LENGTH',
			20186 : 'DRV_OA_INVALID_CHARS_IN_NAME',
			20187 : 'DRV_OA_INVALID_NAMING',
			20188 : 'DRV_OA_GET_CAMERA_TYPE_ERROR',
			20189 : 'DRV_OA_MODE_ALREADY_EXISTS',
			20190 : 'DRV_OA_STRINGS_NOT_EQUAL',
			20191 : 'DRV_OA_NO_USER_DATA',
			20192 : 'DRV_OA_VALUE_NOT_SUPPORTED',
			20193 : 'DRV_OA_MODE_DOES_NOT_EXIST'}
		acquisitionModes = \
			{'SingleScan' : 1,
			'Accumulate' : 2,
			'KineticSeries' : 3,
			'FastKinetics' : 4,
			'RunTillAbort' : 5}
		chipSize = N.array([1040, 1392])
		readModes = {'FVB' : 0,
			'SingleTrack' : 1,
			'MultiTrack' : 2,
			'RandomTrack' : 3,
			'Image' : 4}
		triggerModes = {'Internal' : 0,
			'External' : 1,
			'Software' : 10}

class MCL:
	errorCodes = {
		 0 : 'MCL_SUCCESS',
		 -1 : 'MCL_GENERAL_ERROR',
		 -2 : 'MCL_DEV_ERROR',
		 -3 : 'MCL_DEV_NOT_ATTACHED',
		 -4 : 'MCL_USAGE_ERROR',
		 -5 : 'MCL_DEV_NOT_READY',
		 -6 : 'MCL_ARGUMENT_ERROR',
		 -7 : 'MCL_INVALID_AXIS',
		 -8 : 'MCL_INVALID_HANDLE'}

class Positioners:
	keyMapping = {
			'right' : wx.WXK_RIGHT,
			'left' : wx.WXK_LEFT,
			'front' : wx.WXK_DOWN,
			'back' : wx.WXK_UP,
			'up' : wx.WXK_PRIOR,
			'down' : wx.WXK_NEXT}
	
	class SMCI33Controller:
		## Globals
		TIMEOUT = 1
		BAUDRATE = 115200
		
		## The structure of all commands is HEAD + motor number + 
		## command + parameters + TAIL
		HEAD = '#'
		TAIL = '\r'
		
		STATUS = '$'
		MODE = '!'
		POSITION = '1'  
		POSITION_MODE = 'p'
		ABS_POSITION = '2'
		REL_POSITION = '1'
		
		## Next record to be executed: 0 to 32 (0 means no record follows)
		RECORD = 'N'
		DEFAULT_RECORD = '0'
		
		MAX_FREQ = 'o'
		MIN_FREQ = 'u'
		## Travel distance in (micro-)steps (must be positive); 
		## In absolute mode this is the target position (can be negative)
		## Distance is a 32-bit signed integer
		## Total distance is the product of number of steps, 
		## step mode (0.5, 0.25,...), and motor step angle
		DISTANCE = 's'
		RAMP = 'b'
		
		DIRECTION = 'd'
		LEFT = '0'
		RIGHT = '1'
		RAMP_MODE = ':ramp_mode='
		TRAPEZOID = '0'
		
		## Command to get firmware version (no parameter)
		VERSION = 'v'
		START_RECORD = 'A'
		REVERSE_WITH_REPETITION = 't'
		DONT_REVERSE = '0'
		
		## Number of repetitions of the current record: integer 0 - 254 
		## (0 is endless)
		REPETITIONS = 'W'
		DEFAULT_REPETITIONS = '1'
		
		## Specifies the pause between record repetitions or between a record and a
		## continuation record in ms: integer 0-65535
		PAUSE_BTW_RECORDS = 'P'
		DEFAULT_PAUSE = '0'
		
		STEP_ANGLE = 'a'
		STEP_MODE = 'g'
		
class TIFF:
	LittleEndian = 73
	NewSubfileType = 254
	ImageWidth = 256
	ImageLength = 257
	BitsPerSample = 258
	Compression = 259
	PhotometricInterpretation = 262
	RowsPerStrip = 278
	StripByteCounts = 279
	XResolution = 282
	YResolution = 283
	ResolutionUnit = 296
	SamplesPerPixel = 277
	SampleFormat = 339
	StripOffset = 273

class AvantesAS5216:
	errorCodes = {
		0 : 'ERR_SUCCESS',
		-1 : 'ERR_INVALID_PARAMETER',
		-2 :'ERR_OPERATION_NOT_SUPPORTED',
		-3 : 'ERR_DEVICE_NOT_FOUND',
		-4 : 'ERR_INVALID_DEVICE_ID',
		-5 : 'ERR_OPERATION_PENDING',
		-6 : 'ERR_TIMEOUT',
		-8 : 'ERR_INVALID_MEAS_DATA',
		-9 : 'ERR_INVALID_SIZE',
		-10 : 'ERR_INVALID_PIXEL_RANGE',
		-11 : 'ERR_INVALID_INT_TIME',
		-12 : 'ERR_INVALID_COMBINATION',
		-14 : 'ERR_NO_MEAS_BUFFER_AVAIL',
		-15 : 'ERR_UNKNOWN',
		-16 : 'ERR_COMMUNICATION',
		-17 : 'ERR_NO_SPECTRA_IN_RAM',
		-18 : 'ERR_INVALID_DLL_VERSION',
		-19 : 'ERR_NO_MEMORY',
		-20 : 'ERR_DLL_INITIALISATION',
		-21 : 'ERR_INVALID_STATE',
		-100 : 'ERR_INVALID_PARAMETER_NR_PIXEL',
		-101 : 'ERR_INVALID_PARAMETER_ADC_GAIN',
		-102 : 'ERR_INVALID_PARAMETER_ADC_OFFSET',
		-110 : 'ERR_INVALID_MEASPARAM_AVG_SAT2',
		-111 : 'ERR_INVALID_MEASPARAM_AVG_RAM',
		-112 : 'ERR_INVALID_MEASPARAM_SYNC_RAM',
		-113 : 'ERR_INVALID_MEASPARAM_LEVEL_RAM',
		-114 : 'ERR_INVALID_MEASPARAM_SAT2_RAM',
		-115 : 'ERR_INVALID_MEASPARAM_FWVER_RAM',
		-116 : 'ERR_INVALID_MEASPARAM_DYNDARK'}