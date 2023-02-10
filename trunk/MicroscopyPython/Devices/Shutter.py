#***** LaserCobolt.py *****
'''
This file contains the basic functions needed to control a Thorlabs shutter (e.g. SHB1) via a digital output on a NIDAQ card with MicPy.
To activate the external modulation mode of the Thorlabs shutter controller press the ENABLE button for 3s.

Created on 21.02.2019

@author: Luis

'''

import MicroscopyPython as M
from MicroscopyPython import NIDAQmx
from time import sleep, clock


class ThorlabsShutter(object):
    '''
    This class contains the basic functions needed to control a Thorlabs shutter (e.g. SHB1)
    '''
    
    def __init__(self, settings = 0):
        
        self._isOpen = False
        self.settings = settings.NIDAQsettings
        self.nidaqShutterTask = None
        
        # shutter specific parameters 
        self.timeToOpen = settings.timeToOpen
        self.timeToClose = settings.timeToClose
        
        # generate the NIDAQ task for the shutter
        self._prepareLaserShutter()
        self.close()
    
    
    def _prepareLaserShutter(self):
        '''
        generates a new digital switch array task for the digital output specified in the settings
        '''
        self.nidaqShutterTask = NIDAQmx.DigitalSwitchArray(self.settings)
        
    def _destroyLaserShutter(self):
        '''
        sets the nidaqShutterTask to None to basically delete the object
        '''
        self.nidaqShutterTask = None
    
    
    def open(self):
        '''
        opens shutter if it is closed else it stays open
        '''
        
        if not self._isOpen:
            self.nidaqShutterTask.switchOn(self.settings.lines, True)
            self._isOpen = True
        elif self._isOpen:
            self.nidaqShutterTask.switchOn(self.settings.lines, True)
            self._isOpen = True
        else:
            None # here a warning should be raised
        
        sleep(self.timeToOpen) # sleep for 10ms to give the shutter time to open 
        
        
    def close(self):
        '''
        closes shutter if it is open else it stays closed
        '''
        
        if self._isOpen:
            self.nidaqShutterTask.switchOn(self.settings.lines, False)
            self._isOpen = False
        elif not self._isOpen:
            self.nidaqShutterTask.switchOn(self.settings.lines, False)
            self._isOpen = False
        else:
            None # here a warning should be raised
        
        sleep(self.timeToClose) # sleep for 10ms to give the shutter time to close 
    
    
    def testShutterRoutine(self):
        '''
        Just a quick test for the shutter open and close quickly a few times
        '''
        
        # open and close shutter quickly for testing
        for it in range(0,30):
            self.open()
            sleep(0.05) # wait 50 ms
            self.close() 
            sleep(0.05) # wait 50 ms
            
    def testShutterMaxSpeed(self):
        '''
        Tests the maximum speed of shutter to open and close
        '''
        
        # open and close shutter quickly for testing
        for it in range(0,30):
            timeShutterOpens = clock()
            self.open()
            self.close() 
            M.getApp().info('Shutter info: Shutter was open for {:0.2f} ms'.format((clock()-timeShutterOpens)*1000))
            sleep(0.02 - (clock()-timeShutterOpens)) # wait 20 ms till next opening -> 50Hz
        M.getApp().info('Shutter info: Operating frequency was {:0.2f} Hz'.format(1/(clock()-timeShutterOpens)))

    
    
    