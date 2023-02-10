
from _STIRFControlWindow import _STIRFControlWindow
from STIRFlaserPowerOptionsDialog import STIRFlaserPowerOptionsDialog 
import wx
import numpy as N

class STIRFControlWindow(_STIRFControlWindow):
    def __init__(self, parent, microscope, pos = wx.DefaultPosition):
        _STIRFControlWindow.__init__(self, parent)
        self.microscope = microscope
        self.microscope.controlWindow = self
        self.microscope.updateGUI = True
        self.microscope.hologramController.controlWindow = self
        self.microscope.hologramController.updateGUI = True
        self.laserPowerDialog = None
        
        # *** initial filling ***
        # holograms
        if self.microscope.hologramController:
            holos = self.microscope.hologramController.holograms.keys()
            holos.sort()
            self.holograms_listBox.AppendItems(holos)
            self.activeHologram_textCtrl.SetValue( \
                self.microscope.hologramController.activeHologramName)
        # regions of camera manager
        self.simRegion_choice.AppendItems( \
            self.microscope.cameraManager.regions.keys())
        self.simRegion_choice.SetSelection(0)
        # laser power
        self.simLaserPower_textCtrl.SetValue( \
            str(self.microscope.laser.maxPower))
        self.simLaserPowerSingle_radioBtn.SetValue(True)
        self.laserPowerValues = None
        self.laserPowerParams = {
            'minPower' : 3.,
            'maxPower' : self.microscope.laser.maxPower,
            'tau'      : 0.1}
        # exposure time
        self.simExposureTime_textCtrl.SetValue( \
            str(self.microscope.camera.expTime * 1.e3))
        
        self.onImagingMode_choice(None)
        self.onTIRFangle_choice(None)
        self.onRegion_choice(None)
        self.SetPosition(pos)
        self.Show()
        self.update()
    
    def onHologramListBoxDClick(self, event):
        holoName = self.holograms_listBox.GetStringSelection()
        self.microscope.hologramController.displayHologram(holoName)
        
    def onRemoveButtonClick(self, event):
        holoName = self.holograms_listBox.GetStringSelection()
        self.microscope.hologramController.removeHologram(holoName)
        
    def onImagingMode_choice(self, event):
        imMode = self.imagingMode_choice.GetStringSelection()
        if imMode == 'STIRF':
            self.simTIRFimages_textCtrl.Enable()
            self.directionIncidence_choice.Disable()
        elif imMode == 'TIRF':
            self.simTIRFimages_textCtrl.Disable()
            self.directionIncidence_choice.Enable()
            
    def onRegion_choice(self, event):
        regionName = self.simRegion_choice.GetStringSelection()
        cmRegions = self.microscope.cameraManager.controlWindow.regionsListBox.GetStrings()
        for i in xrange(len(cmRegions)):
            if regionName == cmRegions[i].split(':')[0]:
                break
        self.microscope.cameraManager.controlWindow.regionsListBox.SetSelection(i)
            
    def onTIRFangle_choice(self, event):
        angle = int(self.TIRFangle_choice.GetStringSelection())
        dp = 488.0 / \
         (2 * N.pi * N.sqrt(1.52**2 * (N.sin(angle * N.pi / 180.))**2 - 1.33**2))
        self.penetrationDepth_staticText.SetLabel('d_p = ' + \
                                                  '{0:.1f}'.format(dp) + ' nm')
        
    def onSimStart(self, event):
        imMode = self.imagingMode_choice.GetStringSelection()
        region = self.simRegion_choice.GetStringSelection()
        display = self.display_checkbox.GetValue()
        TIRFangle = int(self.TIRFangle_choice.GetStringSelection())
        directionIncidence = \
            int(self.directionIncidence_choice.GetStringSelection())
        autofocus = self.simAutofocus_checkBox.GetValue()
        refocus = self.simRefocus_checkBox.GetValue()
        rotPol = self.simAdjustPol_choice.GetStringSelection()
        reps = int(self.simReps_textCtrl.GetValue())
        repBreakTime = float(self.simRepBreakTime_textCtrl.GetValue())
        nrOfBackgroundImages = int(self.simBackgroundImages_textCtrl.GetValue())
        if self.simLaserPowerSingle_radioBtn.GetValue() == True:
            laserPower = float(self.simLaserPower_textCtrl.GetValue())
        elif (self.simLaserPowerList_radioBtn.GetValue() == True) and \
         (self.laserPowerValues != None):
            laserPower = self.laserPowerValues
            assert len(laserPower) == reps
        else:
            print ('something is going wrong...')
        expTime = float(self.simExposureTime_textCtrl.GetValue())
        nrOfTIRFimages = int(self.simTIRFimages_textCtrl.GetValue())
        zStackPlanes = int(self.zPlanes_textCtrl.GetValue())
        zStackStep = int(self.zStep_textCtrl.GetValue())
        comment = self.simComment_textCtrl.GetValue()
        
        if imMode == 'STIRF':
            self.microscope.STIRFimaging(regionName = region, \
             TIRFangle = TIRFangle, \
             repetitions=reps, repBreakTime = repBreakTime, \
             rotPol = rotPol, nrOfBackgroundImages = nrOfBackgroundImages, \
             laserPower = laserPower, expTime = expTime, TIRFimages = \
             nrOfTIRFimages, autofocus = autofocus, refocus = refocus, \
             comment = comment, zStackPlanes = zStackPlanes, \
             zStackStep = zStackStep, display = display)
        elif imMode == 'TIRF':
            self.microscope.TIRFimaging(direction = directionIncidence, \
             TIRFangle = TIRFangle, \
             regionName = region, repetitions = reps,\
             repBreakTime = repBreakTime, rotPol = rotPol, \
             nrOfBackgroundImages = nrOfBackgroundImages, \
             laserPower = laserPower, expTime = expTime, autofocus = autofocus,\
             refocus = refocus, comment = comment, zStackPlanes = zStackPlanes,\
             zStackStep = zStackStep, display = display)
        
    def onSimStop(self, event):
        self.microscope.stopImaging()
        
    def onSimRegionsUpdateButton(self, event):
        self.update('simRegion')
        
    def onSimLaserPowerSingleRadioButton(self, event):
        val = self.simLaserPowerSingle_radioBtn.GetValue()
        self.simLaserPowerList_radioBtn.SetValue(N.invert(val))
        self._controlLaserPower()
    
    def onSimLaserPowerListRadioButton(self, event):
        val = self.simLaserPowerList_radioBtn.GetValue()
        self.simLaserPowerSingle_radioBtn.SetValue(N.invert(val))
        self._controlLaserPower()
        
    def _controlLaserPower(self):
        if self.simLaserPowerSingle_radioBtn.GetValue() == True:
            self.simLaserPower_textCtrl.Enable()
            self.simLaserPowerOptions_button.Disable()
        else:
            self.simLaserPower_textCtrl.Disable()
            self.simLaserPowerOptions_button.Enable()
        
    def onSimLaserPowerOptionsButton(self, event):
        self.laserPowerDialog = STIRFlaserPowerOptionsDialog(self, \
                                                             self.microscope)
        self.laserPowerDialog.ShowModal()
        self.laserPowerValues = self.laserPowerDialog.values
        
        
    def update(self, *args):
        if 'Holograms' in args or args==[]:
            self.holograms_listBox.Clear()
            holos = self.microscope.hologramController.holograms.keys()
            holos.sort()
            self.holograms_listBox.AppendItems(holos)
            self.activeHologram_textCtrl.SetValue( \
                self.microscope.hologramController.activeHologramName)
        if 'simRegion' in args or args == []:
            currentRegion = self.simRegion_choice.GetStringSelection()
            self.simRegion_choice.Clear()
            regions = self.microscope.cameraManager.regions.keys()
            regions.sort()
            self.simRegion_choice.AppendItems(regions)
            self.simRegion_choice.SetStringSelection(currentRegion)
        if 'SIM' in args or args == []:
            self.simRegion_choice.SetStringSelection( \
                self.microscope.imagingSetup['regionName'])
            self.simAdjustPol_choice.SetStringSelection( \
                self.microscope.imagingSetup['rotPol'])
            self.simReps_textCtrl.SetValue( \
                str(self.microscope.imagingSetup['repetitionsCopy']))
            self.simRepBreakTime_textCtrl.SetValue( \
                str(self.microscope.imagingSetup['repBreakTime']))
            self.simBackgroundImages_textCtrl.SetValue( \
                str(self.microscope.imagingSetup['nrOfBackgroundImages']))
            self.simLaserPower_textCtrl.SetValue( \
                str(self.microscope.imagingSetup['laserPower']))
            self.simExposureTime_textCtrl.SetValue( \
                str(self.microscope.imagingSetup['exposureTime']))
            self.simTIRFimages_textCtrl.SetValue( \
                str(self.microscope.imagingSetup['TIRFimages']))
            self.simComment_textCtrl.SetValue( \
                self.microscope.imagingSetup['comment'])
        if 'TIRDF' in args or args == []:
            pass
    