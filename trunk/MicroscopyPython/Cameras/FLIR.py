  #***** FLIR.py *****

# This file contains the definition of the FLIR/Point Grey Research class that can be
# used to interface to PGR/FLIR cameras.

# based on the AxioCam Class. Adapted and rewritten by MA. 

# python libraries:
import numpy as N
import ctypes as C
from time import sleep, clock
import threading

# 3rd party libraries
import PySpin

# MicPy imports:
from MicroscopyPython import Definitions, Settings
from MicroscopyPython.Core import info, warning
from MicroscopyPython.Cameras import Camera


class FLIRCam(Camera):
    """Class that represents a FLIR/PGR camera.
    Mainly written for the Grasshopper3 camera.
    Problems might occure with other camera models!
    
    Objects of this class can be used to communicate with a camera
    that uses the PGRUsbCam.sys(2.7.3.90) driver. The methods open() and
    close() have to be called before and after use."""
    
    def __init__(self, settings, expTime = 10e-3, binning = (1, 1), \
       flipped = (False, False), sequentialMode = True):
        """Constructor.
        
        @param settings: Settings class in L{Settings}"""
        
        # Initialize the base class
        Camera.__init__(self)
    
        self.settings = settings
        self.definitions = Definitions.Cameras.Grasshopper3
        self.chipSize = self.definitions.chipSize
        self.magnification = settings.magnification
        self.mode = settings.mode        
        self.camIndex = settings.index        
        self.expTime = expTime
        self.region = N.asarray(region)
        self.binning = N.asarray(binning)
        self.sequentialMode = sequentialMode
        self.flipped = flipped
        self.frameRate = settings.frameRate
        self.bitDepth = self.definitions.bitDepth
        self.time = 0
        
        self.currentFrame = 0
        self.lastFrame = 0
        
        # Check whether a PGR/FLIR camera is connected
#        self.bus = PyCap2.BusManager()
#        self.num_cams = self.bus.getNumOfCameras()
#        self.index = 0
#        if self.num_cams == 0:
#            info('No Camera detected.')
#            return
        # Retrieve singleton reference to system object
        self.cam_system = PySpin.System.GetInstance()
        
        # Get current library version
        self.cam_version = self.cam_system.GetLibraryVersion()
        info('Library version: %d.%d.%d.%d' % (self.cam_version.major, self.cam_version.minor, self.cam_version.type, self.cam_version.build))
        
        # Retrieve list of cameras from the system
        self.cam_list = self.cam_system.GetCameras()
        
        self.num_cameras = self.cam_list.GetSize()
        
        info('Number of cameras detected: %d' % self.num_cameras)
        
        # Finish if there are no cameras
        if self.num_cameras == 0:
        
            # Clear camera list before releasing system
            self.cam_list.Clear()
        
            # Release system instance
            self.cam_system.ReleaseInstance()
        
            info('Not enough cameras!')
            
        cameraId = 0
        self.camPtr = cam_list.GetByIndex(cameraId)    
        self.cam = Grasshopper3.Grasshopper3(self.camPtr)   
        self.cam.start_camera()
#        # Create a new camera
#        self.cam = PyCap2.Camera()
#        
#
#
#        
#        
#        self._userFunctionAfterReadout = lambda: None
#        self._userFunctionAfterReadoutOnce = lambda: None
#        # flag indicating that continuous acquisition is in progress
#        self._continousAcquisition = not self.sequentialMode
#        # flag indicating that acquisition is completed
#        self.acquisitionReady = False
#        
#        self.CameraStatsParams = [
#                    'imageDropped',
#                    'imageCorrupt',
#                    'imageXmitFailed',
#                    'imageDriverDropped',
#                    'regReadFailed',
#                    'regWriteFaoled',
#                    'portErrors',
#                    'cameraPowerUp',
#                    'cameraVoltages',
#                    'cameraCurrents',
#                    'temperature',
#                    'timeSinceInitialization',
#                    'timeSinceBusReset',
#                    'timeStamp',
#                    'numResendPacketsRequested',
#                    'numResendPacketsReceived']
#        
#        self.Foramt7InfoParams = [
#                    'mode',
#                    'maxWidth',
#                    'maxHeight',
#                    'offsetHStepSize',
#                    'offsetVStepSize',
#                    'imageHStepSize',
#                    'imageVStepSize',
#                    'pixelFormatBitField',
#                    'vendorPixelFormatBitField',
#                    'packetSize',
#                    'minPacketSize',
#                    'maxPacketSize',
#                    'percentage']
#    
#        self.Format7ImageSettingsParams = [
#                    'mode',
#                    'offsetX',
#                    'offsetY',
#                    'width',
#                    'height',
#                    'PixelFormat']
#        
#        self.Format7PacketInfoParams = [
#                    'recommendedBytesPerPackte',
#                    'maxBytesPerPacket',
#                    'minBytesPerPacket']
#        
#        self.CamPropertyParams = [
#                    'type',
#                    'present',
#                    'absControl',
#                    'onePush',
#                    'onOff',
#                    'autoManualMode',
#                    'ValueA',
#                    'ValueB',
#                    'absValue']
#        
#        self.CamProperties = {
#                    'BRIGHTNESS' : 0,
#                    'AUTO_EXPOSURE' : 1,
#                    'SHARPNESS' : 2,
#                    'WHITE_BALANCE' : 3,
#                    'HUE' : 4,
#                    'SATURATION' : 5,
#                    'GAMMA' : 6,
#                    'IRIS' : 7,
#                    'FOCUS' : 8,
#                    'ZOOM' : 9,
#                    'PAN' : 10,
#                    'TILT': 11,
#                    'SHUTTER' : 12,
#                    'GAIN' : 13,
#                    'TRIGGER_MODE' : 14,
#                    'TRIGGER_DELAY' : 15,
#                    'FRAME_RATE' : 16,
#                    'TEMPERATURE' : 17,
#                    'UNSPECIFIED' : 18}
#        
#        self.CamPropertyInfoParams = [
#                    'type',
#                    'present',
#                    'autoSupported',
#                    'manualSupported',
#                    'onOffSupported',
#                    'onePushSuppoerted',
#                    'absValueSupported',
#                    'readOutSupported',
#                    'min',
#                    'max',
#                    'absMin',
#                    'absMax',
#                    'units',
#                    'unitAbbr']
#        
#        self.PyCap2Params = [
#                    'numBuffers ',
#                    'numImageNotifications ',
#                    'minNumImageNotifications ',
#                    'grabTimeout ',
#                    'grabMode ',
#                    'isochBusSpeed ',
#                    'asyncBusSpeed ',
#                    'bandwidthAllocation ',
#                    'registerTimeoutRetries ',
#                    #'registerTimeout '#,
#                    #'highPerformanceRetrieveBuffer ',
#                    ]
#    
#        self.pixelFormats = {
#                    'MONO8' : 2147483648,
#                    'MONO12': 1048576,
#                    'MONO16': 67108864,
#                    'RAW8'    : 4194304,
#                    'RAW12'    : 524288,
#                    'RAW16'    : 2097152}
#        
#        self.embeddedImageInfoDict = ['timestamp',
#                                    'gain',
#                                    'shutter',
#                                    'brightness',
#                                    'exposure',
#                                    'whiteBalance',
#                                    'frameCounter',
#                                    'strobePattern',
#                                    'ROIPosition']
#        
#        # offsetX, offsetY, width, height
#        self.regionConstraints = [4, 2, 32, 2]
        
    def _errCheck(self, returnValue):
        """
        NOT USED BY THE GRASSHOPPER3
        
        LEFTOVER from the AxioCam: Not working for the Grasshopper3
        Processes the return value of a called camera method. If 
        an error occurs, the error code is translated to its 
        description.
        
        @param returnValue: Return value of a camera method.
        @type returnValue: C.c_long""" 
        if returnValue == 0:
            return
        # else:
        raise EnvironmentError, \
            Definitions.Cameras.AxioCam.errorCode[ \
         returnValue]
    
    def _setSingleCallbackFunc(self):
        """Sets a callback function for single acquisition mode."""
        self.acquisitionReadyEvent.clear()
        self.cam.registerEvent('EventExposureEnd', self._singleCallbackFunc )
    
    def _singleCallbackFunc(self, image):
        """Sets acquisitionReady flag to True. If a user-defined function
        is set, it is executed after readout."""

        self.acquisitionReadyEvent.set()
        try:
            self._userFunctionAfterReadout()
        except:
            pass
        try:
            self._userFunctionAfterReadoutOnce()
            self._userFunctionAfterReadoutOnce = lambda : None
        except:
            pass
        
    def _setContinousCallbackFunc(self):
        """
        Not used right now! Might be relevant if the FRAME_RATE goes
        below the repetition rate of the todoOften list of the 
        cameraManager. The waitForAcquisition is still called from
        the cameraManager so _retrieveBuffer is called and might not find
        a frame in the camera buffer because the cameraManager loops faster than
        the FRAME_RATE.
        Sets a callback function for continuous acquisition mode.
        """
        self.acquisitionReadyEvent.clear()
        self.cam.registerEvent('EventExposureEnd', self._continuousCallbackFunc)
    
    def _continousCallbackFunc(self, data):
        """
        No function defined yet.
        If a user-defined function
        is set, it is executed after readout."""
        self.acquisitionReadyEvent.set()
        try:
            self._userFunctionAfterReadout()
        except:
            pass
    
    def open(self):
        """Initialize the camera.
        
        This method has to be called before the camera can be
        used to acquire frames.
        It sets the values defined in the settings file."""
        if self.opened:
            warning('FLIRCam: Warning, ' + \
                'trying to open an open camera')
            return
        
        try:
            
            self.nodemap_tldevice = self.cam.GetTLDeviceNodeMap()
  
            self.print_device_info()
            
            # Initialize camera
            self.cam.Init()
    
            # Retrieve GenICam nodemap
            self.nodemap = self.cam.GetNodeMap()
            
            # In order to access the node entries, they have to be casted to a pointer type (CEnumerationPtr here)
            self.node_acquisition_mode = PySpin.CEnumerationPtr(self.nodemap.GetNode('AcquisitionMode'))
            if not PySpin.IsAvailable(self.node_acquisition_mode) or not PySpin.IsWritable(self.node_acquisition_mode):
                info('Unable to set acquisition mode to continuous (enum retrieval). Aborting...')
                return False
    
            # Retrieve entry node from enumeration node
            self.node_acquisition_mode_continuous = self.node_acquisition_mode.GetEntryByName('Continuous')
            if not PySpin.IsAvailable(self.node_acquisition_mode_continuous) or not PySpin.IsReadable(self.node_acquisition_mode_continuous):
                info('Unable to set acquisition mode to continuous (entry retrieval). Aborting...')
                return False
    
            # Retrieve integer value from entry node
            self.acquisition_mode_continuous = self.node_acquisition_mode_continuous.GetValue()
    
            # Set integer value from entry node as new value of enumeration node
            self.node_acquisition_mode.SetIntValue(self.acquisition_mode_continuous)
            
            #self.result &= self.print_device_info()
    
            info('Acquisition mode set to continuous...')
    
        except PySpin.SpinnakerException as ex:
            info('Error: %s' % ex)
    
        # self.uid = self.bus.getCameraFromIndex(self.index)        
        # self.cam.connect(self.uid)
        # self.printCameraInfo()
        self.opened = True

        #Set the values in the settings file
        # image_settings = self.cam.getFormat7Configuration()[0]
        # # Always use mode7 to use the full 12bit range.
        # image_settings.mode = self.mode
        
        # Initializing with the full chip size. This seems to fix
        # a problem with the recommendedBytesPerPacket parameter.
        # If initializing with a reduced size the BytesPerPacket
        # somehow always stays at the initial value leading to freezes 
        # when increasing the frame size.
        # Initializing with max frame-size seems to fix that.
        # self.region is still set to the frame size from the settings-file
        # as starting the cameraManager also sets the AOI on initialization. 
        # Therefore the settings-file AOI is finally set.
        image_settings.height = self.chipSize[0]
        image_settings.width = self.chipSize[1]
        image_settings.offsetX = 0
        image_settings.offsetY = 0
        
        # Maybe set to MONO12 to safe bandwidth. When only using a 12bit
        # Camera in Mode7
        image_settings.pixelFormat = PyCap2.PIXEL_FORMAT.MONO16
        
        # Region in the shape of (top, bottom, left, right)
        self.region = N.asarray((self.settings.offsetY, \
                                self.settings.offsetY + self.settings.height, \
                                self.settings.offsetX,\
                                self.settings.offsetX + self.settings.width))
        
        fmt7_pkt_inf, isValid = self.cam.validateFormat7Settings(image_settings)
        
        if isValid:
            self.cam.setFormat7ConfigurationPacket(\
                    fmt7_pkt_inf.recommendedBytesPerPacket, image_settings)
        else:
            warning('Failed on __init__. Invalid initialisation settings.')
        
        # Disable Embedded Image formation as it leads to a flicker in 
        # the first 1 or 2 pixels.
        self.disableImageInfo([])
        #self.enableImageInfo(['frameCounter'])
        
        # Disable autoEXPOSURE
        # Disable autoFRAME_RATE
        # Disable autoSHUTTER
        self.setProperty('SHUTTER', 'autoManualMode', False)
        self.setProperty('FRAME_RATE', 'autoManualMode', False)
        self.setProperty('AUTO_EXPOSURE', 'autoManualMode', False)
        self.setProperty('AUTO_EXPOSURE', 'onOff', False)
        self.cam.setConfiguration(grabTimeout = 5000)
        
        # Make sure the right mode is set
        # Tell the camera to not be in init-mode
        # to force a mode-set in the setMode function.
        # start the acquisition for the first time.
        # It is stopped and restarted on self.setParams
        self.startAcquisition()
        self._continousAcquisition = self.sequentialMode # create a contradiction to force a modeSet
        self.setParams(self.expTime, self.region, self.binning, self.sequentialMode)
        
        self.printFormat7Configuration()
        self.printPyCap2Configuration()
        #self.printCameraConfiguration()
        
    def close(self):
        """Close and uninitialize the camera.
        
        This method has to be called before the application
        exits."""
        
        if not self.opened:
            warning('FLIRCamera: Warning, ' + \
                'trying to close non-open camera')
            return
        
        try:
            self.result = True
            #  End acquisition
            #
            #  *** NOTES ***
            #  Ending acquisition appropriately helps ensure that devices clean up
            #  properly and do not need to be power-cycled to maintain integrity.
            self.cam.EndAcquisition()
        
        except PySpin.SpinnakerException as ex:
            print('Error: %s' % ex)
        
        # Deinitialize camera
        self.cam.DeInit()
        self.opened = False
    
    def setExposureTime(self, expTime):
        """Sets the exposure time.
        
        @param expTime: Exposure time in seconds.
        @type expTime: Int
        """
        # set the exposure time.
        # For the FLIRCam one should set the SHUTTER value
        # check for the correct exposure time range.
        info = self.cam.getPropertyInfo(PyCap2.PROPERTY_TYPE.SHUTTER)
        validTimes = [info.absMax, info.absMin]
        # Convert to ms
        expTime = expTime*1.e3

        if ((expTime < validTimes[1]) or (expTime > validTimes[0])):
            info('The exposure time is to small!')
            return
        else:
            self.cam.setProperty(type = PyCap2.PROPERTY_TYPE.SHUTTER, absValue = expTime)
            
        self.expTime = expTime/1.e3
    
    def setAOI(self, region):
        """Sets the camera region of interest.
        
        self.region stores [top, bottom, left, right], while FLIR camera
        needs offsetX, offsetY, width and height( camRegion)
        Origin of the FLIR coordinate system is top-left
        @param region: region of interest in pixels
        @type region: 4-tuple Int list or numpy array"""
        
        
        image_settings = self.cam.getFormat7Configuration()[0]
        
        camRegion, isValid = self.validateRegion(region, adapt = True)
        
        if isValid:
            self.region = N.array((camRegion[1], camRegion[3]+camRegion[1], camRegion[0], camRegion[2] + camRegion[0]), dtype = N.int)
            image_settings.offsetX = camRegion[0]
            image_settings.offsetY = camRegion[1]
            image_settings.width = camRegion[2]
            image_settings.height = camRegion[3]
                
                
            fmt7_pkt_inf, isValid = self.cam.validateFormat7Settings(image_settings)
            
            if isValid:
                self.cam.setFormat7ConfigurationPacket(\
                        fmt7_pkt_inf.recommendedBytesPerPacket, image_settings)
            else:
                info('Invalid AOI defined!')
                return
        else:
            info('Invalid AOI defined! Image Size units: 32 - 2. Offset units: 4 - 2')
            return
    
    def setBinning(self, binning):
        """
        NOT USED BY THE GRASSHOPPER3
        
        Sets the binning.
        
        @param binning: Binning factor.
        @type binning: Int"""
        info('Set Binning is not implemented for this camera type')
        return
    
    def getBinning(self):
        """
        NOT USED BY THE GRASSHOPPER3
        
        Reads the current binning factor from the camera.
        
        @return: binning factor
        @rtype: Int"""
        info('Get binning is not implemented for this camera type')
    
    def setParams(self, expTime, region, binning, sequentialMode):
        """Set acquisition parameters.
        
        In continious mode, acquisition of images is started 
        automatically. Method acquireFrame() must not be called.
        @param expTime: exposition time in seconds
        @type expTime: Float
        @param region: region of interest in pixels
        @type region: 4-tuple Int list or numpy array
        @param binning: hardware binning in pixels
        @type binning: 2-tuple Int list or numpy array
        @param sequentialMode: camera mode
        @type sequentialMode: Boolean"""
        
        if not self.opened:
            warning('FLIRCam: Warning, ' + \
                'trying to set parameters of a ' + \
                'non-open camera')
            return
        
        # Need to stop acquisition. Otherwise an error occurs!
        self.stopAcquisition()
        self.setMode(sequentialMode)
        self.setExposureTime(expTime)
        self.setBinning(binning)
        self.setAOI(region)
        self.startAcquisition()
    
    def setBitDepth(self, depth):
        """
        Not working right now!
        Changes pixel depth. 
        Pixel depth between 6 and 16 possible (default 12). 
        Camera output values are of int16 type in any case.
        """
        # Always stay in mode 7. change image format between
        # MONO8, MONO12, MONO16
        pass
    
    def getAllowedCameraRegion(self, region):
        """
        FLIR Camera restrictions unkown.
        """
        # return the chipsize?
        return N.asarray(region, dtype = int)
    
    def getBitDepth(self):
        """
        Returns current camera pixel depth.
        """
        return self.bitDepth
    
    def getFrameSizeFromCamera(self):
        """Reads the current frame size from camera firmware.
        
        @param return: frame size (height, width)
        @type return: 2-tuple"""
        image_settings = self.cam.getFormat7Configuration()[0]    
        return (image_settings.height, image_settings.width)
    
    def setFrameRate(self, frameRate):
        '''
        Theoretical possible frameRate
        Bandwidth: possibly 370MB/s
        BPP( Bites per Pixel): 8bit = 1BPP, 12bit = 1.5BPP, 16bit = 2BPP
        FrameRate = (Bandwidth/ (W x H x BPP)) / Number of Cameras
        Only reasonable in continuous mode.
        '''
        if self.sequentialMode:
            info('Camera is running in sequential mode! FrameRate can not be set.')
        else:
            if (1./self.expTime) <= frameRate:
                info('The FRAME_RATE exceeds the maximum possible RATE at the current EXPOSURE_TIME!')
            else:
                self.setProperty('FRAME_RATE', 'absValue', frameRate)
                self.frameRate = frameRate
                info('FRAME_RATE set to {}'.format(frameRate))
    
    def checkAcquisitionReady(self):
        """
        !!!DEPRECATED!!!
        Now using _SingleCallbackFunction.
        Only works for Cameras able to do Eventhandling.
        
        Check if a frame is acquired and read out.
        
        This method will return True if the camera is in the
        'readout_complete'-state.
        
        Simply runs an infinite loop to check for the trigger register
        that is reset to 0 if the acquisition of an image has finished.
        
        Leads to problems and 'Timeout-Errors'. Probably the registerReading occurs
        to often/fast and the regiserReadout returns a the timeout-error. Not 100% sure
        about that.
        """
        if not self.opened:
            warning('FLIRCam: Warning, ' + \
                'trying to get a frame from a ' + \
                'non-open camera')
            sleep(Settings.Managers.standardSleepTime)
            return False
        
        software_trigger = 0x62C
        while True:
            reg_val = self.cam.readRegister(software_trigger)
            if not reg_val:
                break
        
        if not reg_val:
            self.acquisitionReady = True
            self.acquisitionReadyEvent.set()
            #info('{}'.format(clock()))
            return True
        else:
            return False
    
    def acquireFrame(self):
        """Start acquisition.
        
        This method will start the acquisition of one frame and is meant
        to be used in sequential camera mode. It will return 
        immediately.
        In continuous-mode it just passes through to get to waitForAcquisition
        """
        #Camera.acquireFrame(self)
        
        # To measure the time from trigger to trigger -> MicPy delay
        # bottleneck for framerate.
        #info('trig:{}'.format(clock()-self.time))
        #self.time = clock()
        #info('Fire software trigger ... {}'.format(clock() - self.time))
        #self.time = clock()
        self.lastFrame = self.currentFrame
        self.cam.fireSoftwareTrigger()
        self.acquisitionReady = False
    
    def waitForAcquisition(self):
        '''
        If in sequentialmode waits for the acquisitionReadyEvent to be
        set by the _singleCallbackFunction that is executed on and
        EventExposureEnd.
        Otherwise we just read one frame from the camera-buffer.
        '''
        
        # If the camera does not support EventHandling(singleCallbackFuction)
        # We start a Thread that tests whether the acquisition is finished or not.
        # 
        
        #self.waitForAcquisitionThread = WaitForAcquisitionThread(self)
        #self.waitForAcquisitionThread.start()
        #info('waiting for acquisition ... {}'.format(clock() - self.time))
        #self.time = clock()
        if self.sequentialMode:
            self.acquisitionReadyEvent.wait()
            self._retrieveBuffer()
            self.acquisitionReadyEvent.clear()
        else:
            self._retrieveBuffer()
        
    def _retrieveBuffer(self):
        """
        Fetching the data from the camera buffer.
        Provides the right part of the buffer as self.frame.
        If camera runs in sequential mode, the buffer holds exactly
        one frame.
        The data format is an np.ndarray in 'uint8' format.
        So a 16bit PIXEL_FORMAT of 600x800 pixels will return a 1200x800 uint8 array.
        Therefore the conversion below. Right now it is working in little endian,
        compatible with the systems settings.
        """
        try:
            #info('Retrieving Buffer ... {}'.format(clock()- self.time))
            #self.time = clock()
            image = self.cam.retrieveBuffer()
            # Adapt to use the format specified
            # self.currentFrame = image.getFrameCount()
            newImage = image.convert(PyCap2.PIXEL_FORMAT.MONO16)
            # need the data to be in 'int16' dtype.
            # Info from Point Grey for storing 12bit values in 16bit:
            # The 12 relevant bits start at the highest value of the 
            # 16bit value. If we now have values with a 1 in the highest value
            # of the 12bit representation, this would give a negative sign when
            # converting to a signed int16 value. Therefore converting first to unsigned int16
            # dividing by 16 to shift the 16bit interpreted data by 4bits.
            # Then convert to signed integer. As now the first 4 bits should be zero
            # there is no problem with signs anymore.
            # There is probably a better way to shift the bits
            self.frame = newImage.getData().view('<u2')
            self.frame = (self.frame/16).astype('int16')
            self.frame = self.frame.reshape(-1, image.getCols())
            self.setAcquisitionTime()
        except PyCap2.Fc2error as fc2Err:
            shape = self.getFrameSizeFromCamera()
            self.frame = N.zeros(shape, dtype = 'int16')
            info('Error retrieving buffer : %s' % fc2Err)
            #info('LastFrame: %d, currentFrame: %d' % self.lastFrame, self.currentFrame)
            #self.setUserFunctionAfterReadoutOnce(self.printFrameCount)
            
        
    def getData(self):
        '''
        Return the current frame.
        Is used by the camera manager without calling
        acquireFrame. Gives a problem in sequential mode as no
        trigger is send to the camera. Therefore cannot retrieveBuffer
        in this function. Shifted to _retrieveBuffer function.
        '''
        return self.frame.copy()
    
    def _getData(self):
        """
        Not used!
        Might be needed for the camera class
        """
        try:
            image = self.cam.retrieveBuffer()
            # Adapt to use the format specified
            newImage = image.convert(PyCap2.PIXEL_FORMAT.MONO16)
            
            self.frame = newImage.getData().reshape(-1, image.getCols())
        except PyCap2.Fc2error as fc2Err:
            print 'Error retrieving buffer : %s' % fc2Err

        self.setAcquisitionTime()
        return self.frame.copy()
    
    def setMode(self, sequentialMode = True):
        """Sets the camera mode. If sequentialMode is True, single images are
        acquired. If False, images are acquired continuously.
        Annotation:
        Sequential mode sets the camera to trigger mode. Awaiting a software trigger from
        self.aquireFrame.
        ContinuousMode acquires continuously frames and goes by default to DROP_FRAMES mode.
        
        DROP_FRAMES: Always grab the newest image in the buffer. Older images are dropped.
        BUFFER_FRAMES: Images accumulate in the buffer. Always the oldest image is grabbed.  
        """
        
        if sequentialMode==True: # change to sequentialMode
            if self._continousAcquisition: # executed if in continuous at the moment
                # Change to trigger mode
                trigger_mode = self.cam.getTriggerMode()
                trigger_mode.onOff = True
                trigger_mode.mode = 14 #14
                trigger_mode.parameter = 0
                trigger_mode.source = 7     # Using software trigger
                self.cam.setTriggerMode(trigger_mode)
                
                # TODO:
                # register a function to the EventExposureEnd
                self._setSingleCallbackFunc()
                
                self.sequentialMode = True
                self._continousAcquisition = False
                
                self.setProperty('FRAME_RATE', 'autoManualMode', False)
                self.setProperty('FRAME_RATE', 'onOff', False)
                
                info('Camera set to sequential mode!')
            
        elif sequentialMode==False: # change to continuous
            #self._setContinousCallbackFunc()
            if not self._continousAcquisition: # Executed if in sequential at the moment
                trigger_mode = self.cam.getTriggerMode()
                trigger_mode.onOff = False
                self.cam.setTriggerMode(trigger_mode)
                self.cam.deregisterAllEvents()
                self.cam.setConfiguration(grabMode = PyCap2.GRAB_MODE.DROP_FRAMES)
                #self.cam.setConfiguration(grabMode = PyCap2.GRAB_MODE.BUFFER_FRAMES)
                
                # Enable FRAME_RATE properly
                self.setProperty('FRAME_RATE', 'onOff', True)
                self.setProperty('FRAME_RATE', 'absControl', True)                
                
                self._continousAcquisition = True
                self.sequentialMode = False
                
                self.setFrameRate(self.frameRate)
                #self._setContinuousCallbackFunc()
                #self._setBuffer()
                
                info('Camera set to continuous mode!')
            
    def setUserFunctionAfterReadout(self, function):
        self._userFunctionAfterReadout = function
        
    def setUserFunctionAfterReadoutOnce(self, function):
        self._userFunctionAfterReadout = function
        
    def printBuildInfo(self):
        """
        
        """
        lib_ver = PyCap2.getLibraryVersion(self)
        info('PyCapture2 Library Version: %s' % lib_ver)

    def printCameraInfo(self):
        """
        
        """
        cam_info = self.cam.getCameraInfo()
        info('\n*** CAMERA INFORMATION ***\n')
        info('Serial number - %d' % cam_info.serialNumber)
        info('Camera model - %s' % cam_info.modelName)
        info('Camera vendor - %s' % cam_info.vendorName)
        info('Sensor - %s' % cam_info.sensorInfo)
        info('Resolution - %s' % cam_info.sensorResolution)
        info('Firmware version - %s' % cam_info.firmwareVersion)
        info('Firmware build time - %s' % cam_info.firmwareBuildTime)    
        
    def printFormat7Capabilities(self):
        """
        
        """
        fmt7_info, supported = self.cam.getFormat7Info(self.mode)
        info('Max image pixels: ({}, {})'.format(fmt7_info.maxWidth, fmt7_info.maxHeight))
        info('Image unit size: ({}, {})'.format(fmt7_info.imageHStepSize, fmt7_info.imageVStepSize))
        info('Offset unit size: ({}, {})'.format(fmt7_info.offsetHStepSize, fmt7_info.offsetVStepSize))
        info('Pixel format bitfield: 0x{}'.format(fmt7_info.pixelFormatBitField))
    
    def printFormat7Configuration(self):
        """
        
        """
        fmt7_config = self.cam.getFormat7Configuration()[0]
        info('Mode: {}'.format(fmt7_config.mode))
        info('Offset(x,y): {},{}'.format(fmt7_config.offsetX, fmt7_config.offsetY))
        info('Size(w,h): {},{}'.format(fmt7_config.width, fmt7_config.height))
        info('PixelFormat: {}'.format(fmt7_config.pixelFormat))
    
    def printPyCap2Configuration(self):
        """
        
        """
        configs = self.getCameraConfiguration(None)
        conf_dict = configs.__dict__
        for key in self.PyCap2Params:
            info('{} : {}'.format(key, conf_dict[key]))
        
    
    def printCameraConfiguration(self):
        """
        Prints the settings of the camera parameters such as
        FRAME_RATE, SHUTTER, etc. 
        """
        info('Type : absControl absValue autoManualMode OnOff \
        onePush present')
        for key in self.CamProperties.keys():
            conf_obj = self.cam.getProperty(self.CamProperties[key])
            values = conf_obj.__dict__
            info('{} : {} {} {} {} {} {}'.format(key, values['absControl'], \
                            values['absValue'], values['autoManualMode'], \
                            values['onOff'], values['onePush'], values['present']))
    
    def getCameraConfiguration(self, param = None):
        """
        
        """
        return self.cam.getConfiguration()
                
        
    def getProperty(self, cam_property):
        '''
        returns a PyCapture2.Property Object
        It has the CamPropertyParameters parameters
        '''
        return self.cam.getProperty(self.CamProperties[cam_property])
    
    def setProperty(self, cam_property, param, value):
        '''
        param has to be from CamPropertyParams
        most often it is absValue
        example: self.cam.setProperty( 'AUTO_EXPOSURE', 'autoManualMode', 0); Disable the AUTO mode of the AUTO_EXPOSURE.
        '''
        
        assert cam_property in self.CamProperties, 'No valid property.Check self.CamProperties'
        assert param in self.CamPropertyParams, 'No valid parameter of the given property {}. Check self.CamPropertyParams.'.format(cam_property)
        
        
        settings = {'type' : self.CamProperties[cam_property],
                    param : value}
        
        self.cam.setProperty(**settings)
    
    def getParam(self):
        '''
        Not sure what is coming in here!
        '''
        pass
    
    def setParam(self):
        '''
        Not sure what is coming in here!
        '''
        pass
    
    def startAcquisition(self):
        '''
        Starts the acquisition. 
        Camera always running in continuous mode.
        '''
        if self.opened:
            self.cam.BeginAcquisition()
            #self._continousAcquisition = False
        else:
            info('Camera is not opened. Can not start acquisition.')
        return

    def stopAcquisition(self):
        '''
        stops the acquisition
        '''
        if self.opened:
            self.cam.EndAcquisition()        
            # Deinitialize camera
            self.cam.DeInit()
        else:
            info('Camera is not opened. Can not stop acquisition.')
        return
    
    def validateRegion(self, region, adapt = True):
        '''
        There are constraints on the values allowed for the
        offsetX, offsetY, width and height of the Grasshopper3 camera.
        Code still in setAOI
        self.region stores [top, bottom, left, right], viewed from an origin 
        at the left upper corner
        '''    
        isRegionNotValid = False #set it to valid 
        
        offsetX = region[2]
        offsetY = region[0]
        width =  region[3] - region[2]
        height = region[1] - region[0]
        
        camRegion = [offsetX, offsetY, width, height]
        
        # if there is a remainder, any() will give True and make it invalid
        isRegionNotValid = N.mod(camRegion, self.regionConstraints).any()
        
        if (adapt & isRegionNotValid):
            remainder = N.mod(camRegion, self.regionConstraints)
            for i, j in zip(range(4), remainder):
                if (j <= (self.regionConstraints[i]/2)):
                    camRegion[i] -= j
                else:
                    camRegion[i] += (self.regionConstraints[i]- j)
            isRegionNotValid = False        
        
        # Do not exceed the overall chipSize and check for zero AOI size
        if ((offsetX + width) > self.chipSize[1]) or ((offsetX + width) == offsetX):
            isRegionNotValid = True
        if ((offsetY + height) > self.chipSize[0]) or ((offsetY + height) == offsetY):
            isRegionNotValid = True
        
        
        return (camRegion, not isRegionNotValid)
    
    def enableImageInfo(self, values):
        EIinfo = self.cam.getEmbeddedImageInfo()
        if len(values) == 0: # enable all
            for i in self.embeddedImageInfoDict:
                setattr(EIinfo, i, True)
        else:
            for i in values:
                setattr(EIinfo, i, True)
        self.cam.setEmbeddedImageInfo(EIinfo)
        
    def disableImageInfo(self, values):
        EIinfo = self.cam.getEmbeddedImageInfo()
        if len(values) == 0: # disable all
            for i in self.embeddedImageInfoDict:
                setattr(EIinfo, i, False)
        else:
            for i in values:
                setattr(EIinfo, i, False)
        self.cam.setEmbeddedImageInfo(EIinfo)
    
    def printFrameCount(self):
        info('FrameCount: %d' %self.currentFrame)
    
class WaitForAcquisitionThread(threading.Thread):
    '''
    Might not be used if working with callBackFunction on ExposureEndEvent.
    Only neede for cameras that do not support callbacks and EventHandling.
    '''
    def __init__(self, camera, timeout = 10000):
        threading.Thread.__init__(self)
        self.camera = camera
        self.timeout = timeout
        
    def run(self):
        self.camera.checkAcquisitionReady() 