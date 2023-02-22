  #***** FLIR.py *****

# This file contains the definition of the FLIR/Point Grey Research class that can be
# used to interface to PGR/FLIR cameras.

# based on the AxioCam Class. Adapted and rewritten by Yatish for FLIR Grasshopper3: GS3-U3-23S6M-C

# python libraries:
import numpy as N
from time import sleep, clock, localtime
import threading
# import time as T
# 3rd party libraries
import PySpin
import os

# MicPy imports:
from MicroscopyPython import Definitions, Settings
from MicroscopyPython.Core import info, warning
from MicroscopyPython.Cameras import Camera


class FLIRCam(Camera):
    """Class that represents a FLIR/PGR camera.
    Mainly written for the Grasshopper3 camera.
    Problems might occur with other camera models!
    
    The methods open() and
    close() have to be called before and after use."""
    
    def __init__(self, settings, expTime = 100,region = (0, 1199, 0, 1919), binning = (1, 1), \
       flipped = (False, False), sequentialMode = False):
        """Constructor.
        note: expTime=100 means expTime=100*10^-3*10^6 us
        @param settings: Settings class in L{Settings}"""
        
        # Initialize the base classs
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
        self.acqStarted = False
        self.currentFrame = 0
        self.lastFrame = 0
        self.parentPath = 'E://Yatish//MicPy_Data_Yatish//'
    
        self.cam_system = PySpin.System.GetInstance()
        
        self.chosenTrigger = software # or hardware
        
        # Retrieve GenICam nodemap
        self.nodemap = self.cam.GetNodeMap()
        # Retrieve transport layer Node Map
        self.nodemapTL = self.cam.GetTLDeviceNodeMap()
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
        for i, cam in enumerate(self.cam_list):
            self.cam = cam    
#        self.cam = self.camPtr
    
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
  
#            self.print_device_info()
            
            # Initialize camera
            self.cam.Init()
            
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
        info(self.opened)
        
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
            
        self.cam.DeInit()            
        # Deinitialize camera
        self.opened = False
    
    def setExposureTime(self, expTime):
        """Sets the exposure time.
        
        @param expTime: Exposure time in seconds.
        @type expTime: Int
        """
        if self.cam.ExposureAuto.GetAccessMode() != PySpin.RW:
            info('Unable to disable automatic exposure. Aborting...')

        self.cam.ExposureAuto.SetValue(PySpin.ExposureAuto_Off)
        info('Automatic exposure disabled...')

        # Set exposure time manually; exposure time recorded in microseconds
        #
        # *** NOTES ***
        # Notice that the node is checked for availability and writability
        # prior to the setting of the node. In QuickSpin, availability and
        # writability are ensured by checking the access mode.
        #
        # Further, it is ensured that the desired exposure time does not exceed
        # the maximum. Exposure time is counted in microseconds - this can be
        # found out either by retrieving the unit with the GetUnit() method or
        # by checking SpinView.

        if self.cam.ExposureTime.GetAccessMode() != PySpin.RW:
            info('Unable to set exposure time. Aborting...')

        # Ensure desired exposure time does not exceed the maximum
#        exposure_time_to_set = 500000.0
        expTime = min(self.cam.ExposureTime.GetMax(), expTime*1.e-03*1.e06)
        info('exposure time(us) actually set='+str(expTime))
        self.cam.ExposureTime.SetValue(expTime)
        info('Shutter time set to %s us...\n' % expTime) 
#        self.expTime = expTime*1.e-03
    
    def setAOI(self,region):
        """Sets the camera region of interest.
        
        self.region stores [top, bottom, left, right], while FLIR camera
        needs offsetX, offsetY, width and height( camRegion)
        Origin of the FLIR coordinate system is top-left
        @param region: region of interest in pixels
        @type region: 4-tuple Int list or numpy array"""
        
        offsetX = region[2]
        offsetY = region[0]
        width =  region[3] - region[2]+1
        height = region[1] - region[0]+1
        
        camRegion = [offsetX, offsetY, width, height]
#            self.region = N.array((camRegion[1], camRegion[3]+camRegion[1], camRegion[0], camRegion[2] + camRegion[0]), dtype = N.int)
        offsetX = camRegion[0]
        offsetY = camRegion[1]
        self.width = camRegion[2]
        self.height = camRegion[3]

        # *** NOTES ***
        # Numeric nodes have both a minimum and maximum. A minimum is retrieved
        # with the method GetMin(). Sometimes it can be important to check
        # minimums to ensure that your desired value is within range.
        node_offset_x = PySpin.CIntegerPtr(self.nodemap.GetNode('OffsetX'))
        if PySpin.IsAvailable(node_offset_x) and PySpin.IsWritable(node_offset_x):
            node_offset_x.SetValue(offsetX)
            info('Offset X set to %i...' % offsetX)
        else:
            info('Offset X not available...')

        # *** NOTES ***
        # It is often desirable to check the increment as well. The increment
        # is a number of which a desired value must be a multiple of. Certain
        # nodes, such as those corresponding to offsets X and Y, have an
        # increment of 1, which basically means that any value within range
        # is appropriate. The increment is retrieved with the method GetInc().
        node_offset_y = PySpin.CIntegerPtr(self.nodemap.GetNode('OffsetY'))
        if PySpin.IsAvailable(node_offset_y) and PySpin.IsWritable(node_offset_y):
            node_offset_y.SetValue(offsetY)
            info('Offset Y set to %i...' % offsetY)
        else:
            info('Offset Y not available...')

        # *** NOTES ***
        # Other nodes, such as those corresponding to image width and height,
        # might have an increment other than 1. In these cases, it can be
        # important to check that the desired value is a multiple of the
        # increment. However, as these values are being set to the maximum,
        # there is no reason to check against the increment.
        node_width = PySpin.CIntegerPtr(self.nodemap.GetNode('Width'))

        if PySpin.IsAvailable(node_width) and PySpin.IsWritable(node_width):
            node_width.SetValue(self.width)
            info('Width set to %i...' % node_width.GetValue() )
        else:
            info('Width not available...')

        # *** NOTES ***
        # A maximum is retrieved with the method GetMax(). A node's minimum and
        # maximum should always be a multiple of its increment.
        node_height = PySpin.CIntegerPtr(self.nodemap.GetNode('Height'))
        if PySpin.IsAvailable(node_height) and PySpin.IsWritable(node_height):
            node_height.SetValue(self.height)
            info('Height set to %i...' % node_height.GetValue())
        else:
            info('Height not available...')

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
        if self.acqStarted:
            self.cam.EndAcquisition()
        self.setMode(sequentialMode)
        self.setExposureTime(expTime)
        self.setBinning(binning)
        self.setAOI(region)
        self.startAcquisition()
    
    def setBitDepth(self, depth='Mono16'):
        """
        Changes pixel depth. 
        Pixel depth between 6 and 16 possible (default 12). 
        Camera output values are of int16 type in any case.
        """
        self.node_pixel_format = PySpin.CEnumerationPtr(self.nodemap.GetNode('PixelFormat'))
        
        node_pixel_format_entry = PySpin.CEnumEntryPtr(self.node_pixel_format.GetEntryByName(depth))
        if PySpin.IsAvailable(node_pixel_format_entry) and PySpin.IsReadable(node_pixel_format_entry):
            pixel_format_entry = node_pixel_format_entry.GetValue()
            self.node_pixel_format.SetIntValue(pixel_format_entry)
            info('Pixel format set to %s...' % self.node_pixel_format.GetCurrentEntry().GetSymbolic())
    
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
        return self.node_pixel_format.GetCurrentEntry().GetSymbolic()
    
    def getFrameSizeFromCamera(self):
        """Reads the current frame size from camera firmware.
        
        @param return: frame size (height, width)
        @type return: 2-tuple"""
        return (self.height, self.width)
    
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
##        self.lastFrame = self.currentFrame
##        self.cam.fireSoftwareTrigger()
##        self.acquisitionReady = False
        self.waitForAcquisition()
    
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
            self.image = self.cam.GetNextImage(1000)
            image_data = self.image.GetNDArray()
            self.frame = image_data
#            info('image data shape:'+str(image_data.shape))
#            self.frame = image_data
            # Adapt to use the format specified
            # self.currentFrame = image.getFrameCount()
#            processor = PySpin.ImageProcessor()
#            self.frame = processor.Convert(self.frame, PySpin.PixelFormat_Mono16)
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
#            self.frame = image_data.view('<u2')
            self.frame = (self.frame).astype('int16')
#            self.frame = self.frame.reshape(-1, image.shape[1])
#            self.setAcquisitionTime()
        except PySpin.SpinnakerException as ex:
            shape = self.getFrameSizeFromCamera()
            self.frame = N.zeros(shape, dtype = 'int16')
            info('Error: %s' % ex)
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
        try:
            #info('Retrieving Buffer ... {}'.format(clock()- self.time))
            #self.time = clock()
            self.image = self.cam.GetNextImage(1000)
            newImage = self.image.GetNDArray()
            self.frame = newImage
            # Adapt to use the format specified
            # self.currentFrame = image.getFrameCount()
#            processor = PySpin.ImageProcessor()
#            self.frame = processor.Convert(self.frame, PySpin.PixelFormat_Mono16)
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
            
#            self.frame = newImage.getData().view('<u2')
            self.frame = (self.frame).astype('int16')
#            self.frame = self.frame.reshape(-1, image.getCols())
#            self.setAcquisitionTime()
        except PySpin.SpinnakerException as ex:
            shape = self.getFrameSizeFromCamera()
            self.frame = N.zeros(shape, dtype = 'int16')
            info('Error: %s' % ex)
        return self.frame.copy()
    
#    def _getData(self):
#        """
#        Not used!
#        Might be needed for the camera class
#        """
#        try:
#            image = self.cam.retrieveBuffer()
#            # Adapt to use the format specified
#            newImage = image.convert(PyCap2.PIXEL_FORMAT.MONO16)
#            
#            self.frame = newImage.getData().reshape(-1, image.getCols())
#        except PyCap2.Fc2error as fc2Err:
#            print 'Error retrieving buffer : %s' % fc2Err
#
#        self.setAcquisitionTime()
#        return self.frame.copy()
    
    def setMode(self, sequentialMode = False):
        """Sets the camera mode. If sequentialMode is True, single images are
        acquired. If False, images are acquired continuously.
        Annotation:
        Sequential mode sets the camera to trigger mode. Awaiting a software trigger from
        self.aquireFrame.
        ContinuousMode acquires continuously frames and goes by default to DROP_FRAMES mode.
        
        DROP_FRAMES: Always grab the newest image in the buffer. Older images are dropped.
        BUFFER_FRAMES: Images accumulate in the buffer. Always the oldest image is grabbed.  
        """
        node_acquisition_mode = PySpin.CEnumerationPtr(self.nodemap.GetNode('AcquisitionMode'))
            
        if sequentialMode==True: # change to sequentialMode    
            # Retrieve entry node from enumeration node
            node_acquisition_mode_singleFrame = node_acquisition_mode.GetEntryByName('SingleFrame')
            # Retrieve integer value from entry node
            acquisition_mode_singleFrame = node_acquisition_mode_singleFrame.GetValue()
            # Set integer value from entry node as new value of enumeration node
            node_acquisition_mode.SetIntValue(acquisition_mode_singleFrame)
                
            info('Camera set to sequential mode!')
            
        elif sequentialMode==False: # change to continuous
            # Retrieve entry node from enumeration node
            node_acquisition_mode_continuous = node_acquisition_mode.GetEntryByName('Continuous')
            # Retrieve integer value from entry node
            acquisition_mode_continuous = node_acquisition_mode_continuous.GetValue()
            # Set integer value from entry node as new value of enumeration node
            node_acquisition_mode.SetIntValue(acquisition_mode_continuous)
            
            info('Camera set to continuous mode!')
            
    def setUserFunctionAfterReadout(self, function):
        self._userFunctionAfterReadout = function
        
    def setUserFunctionAfterReadoutOnce(self, function):
        self._userFunctionAfterReadout = function
        
    def printBuildInfo(self):
        """
        
        """
        system = PySpin.System.GetInstance()
    
        # Get current library version
        version = system.GetLibraryVersion()
        info('Library version: %d.%d.%d.%d' % (version.major, version.minor, version.type, version.build))

    def printCameraInfo(self):
        """ This function prints the device information of the camera from the transport
    layer; please see NodeMapInfo example for more in-depth comments on printing
    device information from the nodemap.

    :param cam: Camera to get device information from.
    :type cam: CameraPtr"""

        info('*** DEVICE INFORMATION ***\n')

        node_device_information = PySpin.CCategoryPtr(self.nodemapTL.GetNode('DeviceInformation'))

        if PySpin.IsAvailable(node_device_information) and PySpin.IsReadable(node_device_information):
            features = node_device_information.GetFeatures()
            for feature in features:
                node_feature = PySpin.CValuePtr(feature)
                info('%s: %s' % (node_feature.GetName(),
                                  node_feature.ToString() if PySpin.IsReadable(node_feature) else 'Node not readable'))

        else:
            info('Device control information not available.')
    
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
    
    def setBufferHandling(self):
        
        sNodemap = self.cam.GetTLStreamNodeMap()
 
        # Change buffer handling mode to NewestOnly
        node_bufferhandling_mode = PySpin.CEnumerationPtr(sNodemap.GetNode('StreamBufferHandlingMode'))
        if not PySpin.IsAvailable(node_bufferhandling_mode) or not PySpin.IsWritable(node_bufferhandling_mode):
            info('Unable to set stream buffer handling mode.. Aborting...')
        
        # Retrieve entry node from enumeration node
        node_newestonly = node_bufferhandling_mode.GetEntryByName('NewestOnly')
        if not PySpin.IsAvailable(node_newestonly) or not PySpin.IsReadable(node_newestonly):
            info('Unable to set stream buffer handling mode.. Aborting...')
        
        # Retrieve integer value from entry node
        node_newestonly_mode = node_newestonly.GetValue()
        #    print('node_newestonly_mode='+str(node_newestonly_mode))
        # Set integer value from entry node as new value of enumeration node
        node_bufferhandling_mode.SetIntValue(node_newestonly_mode)
        
    def startAcquisition(self):
        '''
        Starts the acquisition. 
        Camera always running in continuous mode.
        '''
        if self.acqStarted == False:
            self.setBufferHandling()
            self.setBitDepth()
            self.acqStarted = True
            
        if self.opened:
            self.cam.BeginAcquisition()

        else:
            info('Camera is not opened. Can not start acquisition.')
        return
        

    def stopAcquisition(self, deInit=True):
        '''
        stops the acquisition
        '''
        if self.opened:
            self.image.Release()
            self.cam.EndAcquisition()
            if deInit:
                self.cam.DeInit()
#               del self.cam
    
        # Clear camera list before releasing system
            self.cam_list.Clear()
            # Deinitialize camera
            
#            self.cam_system.ReleaseInstance()
        else:
            info('Camera is not opened. Can not stop acquisition.')
        return
    
#    def validateRegion(self, region, adapt = True):
#        '''
#        There are constraints on the values allowed for the
#        offsetX, offsetY, width and height of the Grasshopper3 camera.
#        Code still in setAOI
#        self.region stores [top, bottom, left, right], viewed from an origin 
#        at the left upper corner
#        '''    
#        isRegionNotValid = False #set it to valid 
##        
#        offsetX = region[2]
#        offsetY = region[0]
#        width =  region[3] - region[2]
#        height = region[1] - region[0]
#        
#        camRegion = [offsetX, offsetY, width, height]
#        
#        # if there is a remainder, any() will give True and make it invalid
#        isRegionNotValid = N.mod(camRegion, self.regionConstraints).any()
#        
#        if (adapt & isRegionNotValid):
#            remainder = N.mod(camRegion, self.regionConstraints)
#            for i, j in zip(range(4), remainder):
#                if (j <= (self.regionConstraints[i]/2)):
#                    camRegion[i] -= j
#                else:
#                    camRegion[i] += (self.regionConstraints[i]- j)
#            isRegionNotValid = False        
#        
#        # Do not exceed the overall chipSize and check for zero AOI size
#        if ((offsetX + width) > self.chipSize[1]) or ((offsetX + width) == offsetX):
#            isRegionNotValid = True
#        if ((offsetY + height) > self.chipSize[0]) or ((offsetY + height) == offsetY):
#            isRegionNotValid = True
#        
#        
#        return (camRegion, not isRegionNotValid)
    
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
        
    def setTriggerOn(self):
        """
        This function configures the camera to use a trigger. First, trigger mode is
        set to off in order to select the trigger source. Once the trigger source
        has been selected, trigger mode is then enabled, which has the camera
        capture only a single image upon the execution of the chosen trigger.

         :param cam: Camera to configure trigger for.
         :type cam: CameraPtr
        """
        
        if self.chosenTrigger == software:
            info('Software trigger chosen ...')
        elif self.chosenTrigger == hardware:
            info('Hardware trigger chosen ...')

        # Ensure trigger mode off
        # The trigger must be disabled in order to configure whether the source
        # is software or hardware.

        node_trigger_mode = PySpin.CEnumerationPtr(self.nodemap.GetNode('TriggerMode'))

        node_trigger_mode_off = node_trigger_mode.GetEntryByName('Off')

        node_trigger_mode.SetIntValue(node_trigger_mode_off.GetValue())

        info('Trigger mode disabled...')

        # Set TriggerSelector to FrameStart
        # For this example, the trigger selector should be set to frame start.
        # This is the default for most cameras.
        node_trigger_selector= PySpin.CEnumerationPtr(self.nodemap.GetNode('TriggerSelector'))

        node_trigger_selector_framestart = node_trigger_selector.GetEntryByName('FrameStart')

        node_trigger_selector.SetIntValue(node_trigger_selector_framestart.GetValue())

        info('Trigger selector set to frame start...')

        # Select trigger source
        # The trigger source must be set to hardware or software while trigger
        # mode is off.
        node_trigger_source = PySpin.CEnumerationPtr(self.nodemap.GetNode('TriggerSource'))
        node_trigger_activation = PySpin.CEnumerationPtr(self.nodemap.GetNode('TriggerActivation')) # basically polarity
        node_trigger_overlap = PySpin.CEnumerationPtr(self.nodemap.GetNode('TriggerOverlap'))
        
        if self.chosenTrigger == software:
            node_trigger_source_software = node_trigger_source.GetEntryByName('Software')

            node_trigger_source.SetIntValue(node_trigger_source_software.GetValue())
            info('Trigger source set to software...')

        elif self.chosenTrigger == hardware:
            node_trigger_source_hardware = node_trigger_source.GetEntryByName('Line0')
            node_trigger_source.SetIntValue(node_trigger_source_hardware.GetValue())
            
            node_trigger_activation_hardware = node_trigger_activation.GetEntryByName('RisingEdge')
            node_trigger_activation.SetIntValue(node_trigger_activation_hardware.GetValue())
            
            info('Trigger source set to hardware...')
            
        node_trigger_overlap_selector = node_trigger_overlap.GetEntryByName('ReadOut')
        node_trigger_overlap.SetIntValue(node_trigger_overlap_selector.GetValue())
        
        # Turn trigger mode on
        # Once the appropriate trigger source has been set, turn trigger mode
        # on in order to retrieve images using the trigger.
        node_trigger_mode_on = node_trigger_mode.GetEntryByName('On')

        node_trigger_mode.SetIntValue(node_trigger_mode_on.GetValue())
        info('Trigger mode turned back on...')
            
    def grabImageOnTrigger(self):
        """
        This function acquires an image by executing the trigger node.

        :param cam: Camera to acquire images from.
        :param nodemap: Device nodemap.
        :type cam: CameraPtr
        :type nodemap: INodeMap
        """
        # Use trigger to capture image
        # what might not be immediately apparent is that there is not a
        # continuous stream of images being captured; in other examples that
        # acquire images, the camera captures a continuous stream of images.
        # When an image is retrieved, it is plucked from the stream.
        
        if self.chosenTrigger == software:
            
            # Execute software trigger
            node_softwaretrigger_cmd = PySpin.CCommandPtr(self.nodemap.GetNode('TriggerSoftware'))

            node_softwaretrigger_cmd.Execute()

        elif self.chosenTrigger == hardware:
            info('Use the hardware to trigger image acquisition.')
                
    def setTriggerOff(self):
        """
        This function returns the camera to a normal state by turning off trigger mode.

        :param nodemap: Transport layer device nodemap.
        :type nodemap: INodeMap
        """
        node_trigger_mode = PySpin.CEnumerationPtr(self.nodemap.GetNode('TriggerMode'))

        node_trigger_mode_off = node_trigger_mode.GetEntryByName('Off')

        node_trigger_mode.SetIntValue(node_trigger_mode_off.GetValue())
        
    def acquireToSaveFrames(self,frame_index):
        """
        This function acquires and saves 10 images from a device.
        Please see Acquisition example for more in-depth comments on acquiring images.

        :param cam: Camera to acquire images from.
        :param nodemap: Device nodemap.
        :param nodemap_tldevice: Transport layer device nodemap.
        :type cam: CameraPtr
        :type nodemap: INodeMap
        :type nodemap_tldevice: INodeMap
        """
            # Create ImageProcessor instance for post processing images
        # processor = PySpin.ImageProcessor()

            # Set default image processor color processing method
            # *** NOTES ***
            # By default, if no specific color processing algorithm is set, the image
            # processor will default to NEAREST_NEIGHBOR method.
        # processor.SetColorProcessing(PySpin.HQ_LINEAR)


        #  Retrieve the next image from the trigger
        self.grabImageOnTrigger()

            #  Retrieve next received image
        # frame = self.cam.GetNextImage(1000) # asking the camera to wait for up to 1000 milliseconds (or 1 second) 
                                            # for an image to become available in the buffer.
        frame = self.image
            #  *** NOTES ***
            #  Images can be converted between pixel formats by using
            #  the appropriate enumeration value. Unlike the original
            #  image, the converted one does not need to be released as
            #  it does not affect the camera buffer.
            #
            #  When converting images, color processing algorithm is an
            #  optional parameter.
        processor = PySpin.ImageProcessor()
        frame_converted = processor.Convert(frame, PySpin.PixelFormat_Mono16)

        filename = 'Trigger-%d.jpg' % frame_index

            # Save image
            #
            #  *** NOTES ***
            #  The standard practice of the examples is to use device
            #  serial numbers to keep images of one device from
            #  overwriting those of another.
        frame_converted.Save(filename)
        info('Frame %d saved at %s\n' % (frame_index, filename))

            #  Release image
            #
            #  *** NOTES ***
            #  Images retrieved directly from the camera (i.e. non-converted
            #  images) need to be released in order to keep from filling the
            #  buffer.
        # frame.Release()
        
    def WriteAndSaveFLIR4DStack(self, index_scan_x, index_scan_y, num_scan_x, num_scan_y):
        # Create an HDF5 file and open it in write mode
        self.generateWorkingDirectoryByDate()

        # Get the current time
        current_time = time.strftime("%H-%M-%S", time.localtime())
        filename = "Flir_stack_" + current_time + ".h5"        
        
        height = self.cam.getFrameSizeFromCamera()[0]
        width = self.cam.getFrameSizeFromCamera()[1]
        
        with h5py.File(filename, 'w') as f:

            # Create a 4D dataset to store the 2D image stack
            dataSet4D = f.create_dataset('stack', shape=(num_scan_x, height, width, num_scan_y), dtype='u2')
            
            self.setTriggerOn()
            # Trigger the camera to acquire a frame
            self.grabImageOnTrigger()
    
            # Retrieve image data
            image_result = self.cam.GetNextImage(1000)
            frame2D = image_result.GetNDArray()
            
            # Add the 2D stack to the 4D stack dataset
            dataSet4D[index_scan_x, :, :, index_scan_y] = frame2D
                
    def generateWorkingDirectoryByDate(self):
        	"""Set the Working Directory to a folder named with the 
        	current date. If this folder does not exist such a folder
        	is created.
    
        	@param parentPath: directory where the folder should be created
        	/parent Path of existing Folder	
        	@type parentPath: String"""

        year = str(localtime()[0])
        month = str(localtime()[1]).rjust(2, '0')
        data = str(localtime()[2]).rjust(2, '0')
        self.fullPath=self.parentPath + '/' +year + '.' +month + '.' + day
        if not os.fullPath.isdir(self.fullPath):
            os.mkdir(self.fullPath)
        
        os.chdir(self.fullPath)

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