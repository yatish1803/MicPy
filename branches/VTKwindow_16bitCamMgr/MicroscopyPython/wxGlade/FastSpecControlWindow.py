from MicroscopyPython.Core import info
from MicroscopyPython.wxGlade.Misc import WaveContextMenu
from MicroscopyPython.wxGlade.SharedDialogs import setupTodoItemsListCtrl
from _FastSpecControlWindow import _FastSpecControlWindow
import MicroscopyPython as M
import numpy as N
import wx

class FastSpecControlWindow(_FastSpecControlWindow):
    def __init__(self, specManager, pos=(-1,-1)):
        _FastSpecControlWindow.__init__(self, \
            parent = M.getShell(), pos = pos)
        
        self.specManager = specManager
        self.specManager.controlWindow = self
        self.Show()


    def set10Hz(self, event): # wxGlade: _FastSpecControlWindow.<event_handler>
        self.setSampFreq(10)

    def setArbFreq(self, event): # wxGlade: _FastSpecControlWindow.<event_handler>
        arbFreq = float(self.acquisitionRateText.GetLineText(0))
        self.setSampFreq(arbFreq)
        
    def set100Hz(self, event): # wxGlade: _FastSpecControlWindow.<event_handler>
        self.setSampFreq(100)

    def set1kHz(self, event): # wxGlade: _FastSpecControlWindow.<event_handler>
        self.setSampFreq(1000)
                     
    def set10kHz(self, event): # wxGlade: _FastSpecControlWindow.<event_handler>
        self.setSampFreq(10000)

    def set50kHz(self, event): # wxGlade: _FastSpecControlWindow.<event_handler>
        self.setSampFreq(50000)
        
    def setSampFreq(self, freq):
        self.specManager.setSampFreq(freq)
        
    def setFilename(self, event): # wxGlade: _FastSpecControlWindow.<event_handler>
        names = self.fileNameTxt.GetLineText(0)
        self.specManager.setFilenames(names)
        self.qpdNameTxt.SetLabel(self.specManager.specFileName)
        self.specNameTxt.SetLabel(self.specManager.scopeFileName)

    def setIndexing(self, event): # wxGlade: _FastSpecControlWindow.<event_handler>
        indexing = self.indexingRadioBox.GetItemLabel(self.indexingRadioBox.GetSelection())
        if indexing=='Continuous Numbers':
            self.specManager.indexing = True
        if indexing=='Force Overwrite':
            self.specManager.indexing = False


    def setLoggingMode(self, event): # wxGlade: _FastSpecControlWindow.<event_handler>

        print "Event handler `setLoggingMode' not implemented"
        event.Skip()

    def setLoggingTime(self, event): # wxGlade: _FastSpecControlWindow.<event_handler>
        print "Event handler `setLoggingTime' not implemented"
        event.Skip()

    def startLogging(self, event): # wxGlade: _FastSpecControlWindow.<event_handler>
        logMode=self.loggingModeBox.GetItemLabel((self.loggingModeBox.GetSelection()))
        if logMode=='Free Run':
            self.specManager.startFreeRunStream()
        if logMode=='Locked to Scope':
            self.specManager.startSyncedStream()
            
    def cancelLogging(self, event): # wxGlade: _FastSpecControlWindow.<event_handler>
        self.specManager._syncedStreamDone()

    def arbFreq(self, event): # wxGlade: _FastSpecControlWindow.<event_handler>
        print "Event handler `arbFreq' not implemented"
        event.Skip()
        
         
        
        