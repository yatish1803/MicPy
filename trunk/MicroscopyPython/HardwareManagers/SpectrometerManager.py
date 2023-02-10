
from MicroscopyPython.Displays.VTKWindows import VTK1dWindow
from MicroscopyPython.HardwareManagers import HardwareManager
import MicroscopyPython as M
import numpy as N
from MicroscopyPython.Core import autoLog, info, warning, atExit
from time import sleep, clock
from MicroscopyPython import Settings, Utilities
from MicroscopyPython.DataStructures.HDF5ScopeLikeData import HDF5ScopeLikeData


class SpectrometerManager(HardwareManager):
    def __init__(self, spectrometer):
        
        HardwareManager.__init__(self)
        
        self.spectrometer = spectrometer
        
        self.window = VTK1dWindow(n = 1, \
            xlabel = 'wavelengths [nm]', ylabels = ['counts'], pos = (0, 0) , \
            size = (800, 400), name = 'Spectrometer')
        self.window.setFontFactor(1.3)
        self.n = 0
        self.lamda_Xmin = 200
        self.lamda_Xmax = 1100
        self.controlWindow = None
        
        self.dataAvailable = False
        self.driveReady = True
        self.data = N.array([[0]]).astype(N.float32)
        
        self.subtractionReference = N.array([N.ones(2048)]).astype(N.float32)
        self.DivisionReference = N.array([N.zeros(2048)]).astype(N.float32)

        self.integrationTime = self.spectrometer.MeasConfig.m_IntegrationTime
        self.nrOfAverages = self.spectrometer.MeasConfig.m_NrAverages
        self.serialNr = self.spectrometer.deviceInfoList.m_aSearialID
        self.firmwareVersion = self.spectrometer.firmwareVersion.value
        self.dllVersion = self.spectrometer.DLLVersion.value
        self.acquisitionTime = M.getApp().getClock()
        self.streamFile = None
        
        self.todoOften = [ \
            'startAcquisition', \
            'acquireNewData', \
            'divideByReference', \
            'subtractReference', \
            'displayData', \
            'streamToWave', \
            'streamToHD']
        
        self.todoOnce = []
        
        self.todoItems = {
            'startAcquisition' : [self._startAcquisition, False], \
            'acquireNewData' : [self._getData, False], \
            'divideByReference' : [self._divideByReference, False], \
            'subtractReference' : [self._subtractReference, False], \
            'displayData' : [self._displayData, False], \
            'streamToWave' : [None, False], \
            'streamToHD' : [self._streamToHD, False], \
            'saveReference' : [self._saveReference, False], \
            'updateSettings' : [self._updateSettings, False] }
        
        self.start()
        
        atExit(self.setState, 'stop')
        atExit(self.spectrometer.close)




    def openClose(self, open = True, updateGUI = True):
        """Open or close the spectrometer.
        
        @ param open: If open is True, this method will call 
        self.spectrometer.open. It also scales the X-axis of the VTK
        window, sets the specs resolution to 16 bit and sets the state
        to 'on'.
        
                      If open is False, this method will change the state of the
        SpecManager to 'off' and call self.spectrometer.close."""
        
        if open:
            self.spectrometer.open() 
            self.setScopeWindowXAxis()
            self.spectrometer.setHighRes()
            self.todoItems['startAcquisition'][1] = True
            self.todoItems['acquireNewData'][1] = True
            self.todoItems['displayData'][1] = True
            self.setState('on', waitForStateReached=True)
            self.updateSettings()
            
            if updateGUI and self.controlWindow:
                pass
            
            return
        
        #else:
        self.setState('off')
        self.spectrometer.close()
        
    
    def _startAcquisition(self):
        if self.driveReady:
            self.acquisitionTime = M.getApp().getClock()
            self.startAcquisition()
            
    def startAcquisition(self):
        '''Takes one spectrum and starts the self.spectrum.waitForAcquisitionThread'''
        self.spectrometer._measure(1)
        
    def _getData(self):
        '''Waits for the acquisition ready event and stores the acquired data in 
        self.data as a 2D Numpy Array'''
        self.spectrometer.getData()
        self.driveReady = True
        self.data = N.array([self.spectrometer.spectrum[:]]).astype(N.float32)
 
    def _displayData(self):
        '''Displays Data in a VTK window'''
        self.window.setXRange([self.xData[self.pixel_Xmin],  self.xData[self.pixel_Xmax]])
        self.window.setYValues(self.data)
        self.window.render()
  


    
    def _saveReference(self, Normed = False, lamdaMin = 400, lamdaMax = 700):
        '''Saves 2 reference spectra:
        1) division_Reference:
            - Holds ones everywhere but in the range of lamdaMin to lamdaMax.
              if Normed = True: division_Reference is normalised
        2) substraction_Reference:
            - Corresponds to an acquired spectrum
            
        @param Normed:   Normalisation of Division_reference
        @param lamdaMin: Division_reference spectrum is filled with ones up to
                         pixelMin = (N.abs(self.xData-lamdaMin)).argmin()   
        @param lamdaMax: Division_reference spectrum is filled with ones from 
                         pixelMax = (N.abs(self.xData-lamdaMax)).argmin() up to the end '''
        
        self.startAcquisition()
        self._getData()
        
        self.reference = N.array([N.ones(2048)]).astype(N.float32)
        pixelMin = (N.abs(self.xData-lamdaMin)).argmin()
        pixelMax = (N.abs(self.xData-lamdaMax)).argmin()
       
        self.division_Reference = N.array([N.ones(2048)]).astype(N.float32)
        self.subtraction_Reference = N.array([N.zeros(2048)]).astype(N.float32)
        
        if Normed:
            self.division_Reference[0,pixelMin:pixelMax] = self.data[0,pixelMin:pixelMax]/self.data.max()
            self.subtraction_Reference = self.data

        else:
            self.division_Reference[0,pixelMin:pixelMax] = self.data[0,pixelMin:pixelMax]
            self.subtraction_Reference = self.data 
                
    def _divideByReference(self):
        self.data = self.data/self.division_Reference
        
    def _subtractReference(self):
        self.data = self.data-self.subtraction_Reference
             
    def saveReference(self, Normed = True, lamdaMin = 400, lamdaMax = 700):
        self.appendTodoOnceItem(lambda: self._saveReference(Normed , lamdaMin, lamdaMax))
    
    def loadReference(self):
        '''Load from HDD'''
        pass



    def saveSpectrum(self, filename, forceOverwrite = False):
        '''The last acquired spectrum is saved to HD '''
        
        if self.streamFile:
            assert self.streamFile.closed
        
        self.streamFile = M.getApp().openCheckOverwrite( \
            filename + '.h5', mode = 'w', force = forceOverwrite, \
            returnClass = HDF5ScopeLikeData, nChannels = 1, dtype = N.dtype(N.float32))

        self.streamFile.createDataSet('timeLine', \
            N.array([[self.acquisitionTime]]).dtype, (1, 0))

        if not self.streamFile:
            self.stopStream()
            
            return False

        self.streamFile.setMetaData('x0', M.getApp().getTime())
        self.streamFile.setMetaData('integrationTime', self.integrationTime)
        self.streamFile.setMetaData('nrOfAverages', N.abs(self.nrOfAverages))
        #self.streamFile.setMetaData('lambdaRange', N.array([self.spectrometer.lamdaRange]).astype(N.float32))
        

        self.appendTodoOnceItem(self._streamToHD)
        self.todoOnce.append(self.streamFile.close)
        
        if self.controlWindow:
            pass
        
        return True
    
    def test(self):
        print 'Hi'
    
    def startStream(self, filename, forceOverwrite = False):
        '''Streams acquired spectra to HD
        The displayData item is stopped during streaming to HD to increase acquisition rate'''
        
        if self.streamFile:
            assert self.streamFile.closed
        
        self.streamFile = M.getApp().openCheckOverwrite( \
            filename + '.h5', mode = 'w', force = forceOverwrite, \
            returnClass = HDF5ScopeLikeData, nChannels = 1, dtype = self.data.dtype)
        
        self.streamFile.createDataSet('timeLine', \
            N.array([[self.acquisitionTime]]).dtype, (1, 0))

        if not self.streamFile:
            self.stopStream()
            
            return False
        
        self.streamFile.setMetaData('x0', M.getApp().getTime(), index = 0)
        self.streamFile.setMetaData('x0_offSessionStart', M.getApp().getClock(), index = 0) #because the x0 above is not saved with sufficient precision
        self.streamFile.setMetaData('integrationTime', self.integrationTime, index = 0)
        self.streamFile.setMetaData('nrOfAverages', N.abs(self.nrOfAverages), index = 0)
        #self.streamFile.setMetaData('lambdaRange', N.array([self.spectrometer.lamdaRange]).astype(N.float64), index = 0)
        self.switchOnTodoItems(['streamToHD'])
        self.switchOnTodoItems(['displayData'], False)
       

        if self.controlWindow:
            pass
        
        return True
    
    def _streamToHD(self):
        self.streamFile.appendData(self.data, index = 0)
        self.streamFile.appendData(N.array([[self.acquisitionTime]]), index = 1)
 
    def stopStream(self):
        self.switchOnTodoItems(['streamToHD'], False)
        self.switchOnTodoItems(['displayData'])
        
        if self.streamFile:
            self.todoOnce.append(self.streamFile.close)
        if self.controlWindow:
            pass

    def setScopeWindowXAxis(self):
        """Initializes the values of the x-axes of the scope window.
        
        This method generates self.xData. The first entry of xData corresponds to the first pixel of
        the spectrometer pixel array. The Array holds the corresponding wavelengths. Therefore each pixel and
        array-entry respectively can be assigned to a Lambda!"""
        
        self.xData = N.array(self.spectrometer.lamdaRange[:])
        self.window.setXValues(self.xData)
        self.window.setXRange([self.xData[0], self.xData[N.size(self.xData) - 1]])
        self.ScaleXAxis()
        self.window.render()
       
    def ScaleXAxis(self, lamda_Xmin = 200 , lamda_Xmax = 1100 ):
        '''This method calculates the pixelnumbers from the wanted wavelegths
        The pixel numbers are used in self.displayData to scale the X axis of the
        scope window'''
        self.pixel_Xmin = (N.abs(self.xData-lamda_Xmin)).argmin()
        self.pixel_Xmax = (N.abs(self.xData-lamda_Xmax)).argmin()



    def setIntegrationTime(self, integrationTime = 10):
        self.spectrometer.setIntegrationTime(integrationTime)
        self.updateSettings()
    
    def setAveraging(self, nrOfAverages = 1):
        self.spectrometer.setAveraging(nrOfAverages)
        self.updateSettings()
    
    def _updateSettings(self):
        '''Stops the spectrometer temporarily so that the new configurations 
        (self.spectrometer.MeasConfig) can be send'''
        self.spectrometer.stopMeasure()
        self.spectrometer.prepareMeasure()
        self.integrationTime = self.spectrometer.MeasConfig.m_IntegrationTime
        self.nrOfAverages = self.spectrometer.MeasConfig.m_NrAverages
        self.driveReady = True
        
    def updateSettings(self):
        self.appendTodoOnceItem(self._updateSettings)

        
    