
import wx

###########################################################################
## Class LineConfocalMicroscope
###########################################################################


    

class _LineConfocalMicroscopeControlWindow ( wx.Frame ):
      
    def __init__( self, parent ):
        wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = wx.EmptyString, pos = wx.DefaultPosition, size = wx.Size( 772,754 ), style = wx.DEFAULT_FRAME_STYLE|wx.TAB_TRAVERSAL )
        
        self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
        
        self.mainSizer = wx.BoxSizer( wx.VERTICAL )
        
        self.m_panel1 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
        bSizer2 = wx.BoxSizer( wx.VERTICAL )
        
        self.overallSizer = wx.FlexGridSizer( 2, 1, 0, 0 )
        self.overallSizer.SetFlexibleDirection( wx.BOTH )
        self.overallSizer.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        
        self.imagesPlaneSizer_2 = wx.FlexGridSizer( 7, 3, 0, 0 )
        self.imagesPlaneSizer_2.SetFlexibleDirection( wx.BOTH )
        self.imagesPlaneSizer_2.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        
        
        
                        
        self.exposureTimeText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Exposure Time (ms)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.exposureTimeText.Wrap( -1 )
        self.imagesPlaneSizer_2.Add( self.exposureTimeText, 0, wx.ALL, 5 )    
        
        self.slitWidthPixText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Slit Width (pixel)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.slitWidthPixText.Wrap( -1 )
        self.imagesPlaneSizer_2.Add( self.slitWidthPixText, 0, wx.ALL, 5 )    
        
        self.slitWidthUmText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Slit Width (\xb5m)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.slitWidthUmText.Wrap( -1 )
        self.imagesPlaneSizer_2.Add( self.slitWidthUmText, 0, wx.ALL, 5 )    
        
        self.exposureTimeControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (100,-1),wx.TE_PROCESS_ENTER )
        self.imagesPlaneSizer_2.Add( self.exposureTimeControl, 0, wx.ALL, 5 )
                
        self.slitWidthPixControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (100,-1),wx.TE_PROCESS_ENTER )
        self.imagesPlaneSizer_2.Add( self.slitWidthPixControl, 0, wx.ALL, 5 )
        
        self.slitWidthUmControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (100,-1),wx.TE_PROCESS_ENTER )
        self.imagesPlaneSizer_2.Add( self.slitWidthUmControl, 0, wx.ALL, 5 )
        self.slitWidthUmControl.SetBackgroundColour('light grey')
        
        self.startPlaneButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Start", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.imagesPlaneSizer_2.Add( self.startPlaneButton, 0, wx.ALL, 5 )
        
        self.stopPlaneButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Stop", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.imagesPlaneSizer_2.Add( self.stopPlaneButton, 0, wx.ALL, 5 )
        
        self.emptyText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"", wx.DefaultPosition, (10,-1), wx.ALIGN_LEFT)
        self.emptyText.Wrap( -1 )
        self.imagesPlaneSizer_2.Add( self.emptyText, 0, wx.ALL, 5 ) 
        
        self.getOffsetButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Get Offset", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.imagesPlaneSizer_2.Add( self.getOffsetButton, 0, wx.ALL, 5 )        
        
        self.xOffsetUmSizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesPlaneSizer_2.Add( self.xOffsetUmSizer, 0, wx.ALL, 5 )
        
        self.yOffsetUmSizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesPlaneSizer_2.Add( self.yOffsetUmSizer, 0, wx.ALL, 5 )
        
        self.xOffsetUmText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"x Offset (\xb5m)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.xOffsetUmText.Wrap( -1 )
        self.xOffsetUmSizer.Add( self.xOffsetUmText, 0, 0, 0 )    
        
        self.xOffsetUmControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (100,-1),wx.TE_PROCESS_ENTER )
        self.xOffsetUmSizer.Add( self.xOffsetUmControl, 0, 0, 0 )
        self.xOffsetUmControl.SetBackgroundColour('light grey')
        
        self.yOffsetUmText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"y Offset (\xb5m)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.yOffsetUmText.Wrap( -1 )
        self.yOffsetUmSizer.Add( self.yOffsetUmText, 0, 0, 0 )    
        
        self.yOffsetUmControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (100,-1),wx.TE_PROCESS_ENTER )
        self.yOffsetUmSizer.Add( self.yOffsetUmControl, 0, 0, 0 )
        self.yOffsetUmControl.SetBackgroundColour('light grey')
        
        self.fastScanAmplitudeSizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesPlaneSizer_2.Add( self.fastScanAmplitudeSizer, 0, wx.ALL, 5 )
        
        self.fastScanPeriodPerSlitSizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesPlaneSizer_2.Add( self.fastScanPeriodPerSlitSizer, 0, wx.ALL, 5 )
        
        self.fastScanFrequencySizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesPlaneSizer_2.Add( self.fastScanFrequencySizer, 0, wx.ALL, 5 )
        
        self.fastScanAmplitudeText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Fast Scan Amplitude (V)", wx.DefaultPosition, (130,-1), wx.ALIGN_LEFT)
        self.fastScanAmplitudeText.Wrap( -1 )
        self.fastScanAmplitudeSizer.Add( self.fastScanAmplitudeText, 0, 0, 0 )    
        
        self.fastScanAmplitudeControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.fastScanAmplitudeSizer.Add( self.fastScanAmplitudeControl, 0, 0, 0 )
                        
        self.fastScanPeriodPerSlitText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Fast Scan Period per Slit (#)", wx.DefaultPosition, (130,-1), wx.ALIGN_LEFT)
        self.fastScanPeriodPerSlitText.Wrap( -1 )
        self.fastScanPeriodPerSlitSizer.Add( self.fastScanPeriodPerSlitText, 0, 0, 0 )    
        
        self.fastScanPeriodPerSlitControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.fastScanPeriodPerSlitSizer.Add( self.fastScanPeriodPerSlitControl, 0, 0, 0 )                

        self.fastScanFrequencyText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Fast Scan Frequency (Hz)", wx.DefaultPosition, (130,-1), wx.ALIGN_LEFT)
        self.fastScanFrequencyText.Wrap( -1 )
        self.fastScanFrequencySizer.Add( self.fastScanFrequencyText, 0, 0, 0 )    
        
        self.fastScanFrequencyControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.fastScanFrequencySizer.Add( self.fastScanFrequencyControl, 0, 0, 0 )                
        self.fastScanFrequencyControl.SetBackgroundColour('light grey')
        
        self.plotScanWaveButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Plot Scan Wave", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.imagesPlaneSizer_2.Add( self.plotScanWaveButton, 0, wx.ALL, 5 )  
        
        self.overallSizer.Add( self.imagesPlaneSizer_2, 0, wx.ALL, 3 )
       
        
        bSizer2.Add( self.overallSizer, 1, wx.EXPAND, 5 )
        
        self.m_panel1.SetSizer( bSizer2 )
        self.m_panel1.Layout()
        bSizer2.Fit( self.m_panel1 )
        self.mainSizer.Add( self.m_panel1, 1, wx.EXPAND |wx.ALL, 5 )
        
        self.SetSizer( self.mainSizer )
        self.Layout()
        
        self.Centre( wx.BOTH )
        
        self.mainSizer.Fit(self) 
        
        
    
    
    # Connect Events
        self.startPlaneButton.Bind( wx.EVT_BUTTON, self.startImagePlane )
        self.stopPlaneButton.Bind( wx.EVT_BUTTON, self.stopImagePlane )
        self.getOffsetButton.Bind( wx.EVT_BUTTON, self.getOffset )
        self.plotScanWaveButton.Bind( wx.EVT_BUTTON, self.plotScanWave )
        self.exposureTimeControl.Bind( wx.EVT_KILL_FOCUS, self.changeExposureTimePlane )
        self.exposureTimeControl.Bind( wx.EVT_TEXT_ENTER, self.changeExposureTimePlane )
        self.slitWidthPixControl.Bind( wx.EVT_KILL_FOCUS, self.changeSlitWidthPlane )
        self.slitWidthPixControl.Bind( wx.EVT_TEXT_ENTER, self.changeSlitWidthPlane )
        
        self.fastScanAmplitudeControl.Bind( wx.EVT_KILL_FOCUS, self.changeFastScanAmplitude )
        self.fastScanAmplitudeControl.Bind( wx.EVT_TEXT_ENTER, self.changeFastScanAmplitude )
        self.fastScanPeriodPerSlitControl.Bind( wx.EVT_KILL_FOCUS, self.changeFastScanPeriodPerSlit )
        self.fastScanPeriodPerSlitControl.Bind( wx.EVT_TEXT_ENTER, self.changeFastScanPeriodPerSlit )
        
        
    def __del__( self ):
        pass
    
    # Virtual event handlers, overide them in your derived class
    
    def startImagePlane( self, event ):
        event.Skip()
        
    def stopImagePlane( self, event ):
        event.Skip()
        
    def getOffset( self, event ):
        event.Skip()
        
    def changeExposureTimePlane(self, event ):
        event.Skip()
        
    def changeSlitWidthPlane(self, event ):
        event.Skip()
        
    def plotScanWave(self, event ):
        event.Skip()
        
    def changeFastScanAmplitude(self, event ):
        event.Skip()
        
    def changeFastScanPeriodPerSlit(self, event ):
        event.Skip()
