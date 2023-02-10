
import wx

###########################################################################
## Class _MiserbMicroscopeControl
###########################################################################


    

class _MiserbMicroscopeControl ( wx.Frame ):
      
    def __init__( self, parent ):
        wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = wx.EmptyString, pos = wx.DefaultPosition, size = wx.Size( 772,754 ), style = wx.DEFAULT_FRAME_STYLE|wx.TAB_TRAVERSAL )
        
        self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
        
        self.mainSizer = wx.BoxSizer( wx.VERTICAL )
        
        self.m_panel1 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
        bSizer2 = wx.BoxSizer( wx.VERTICAL )
        
        self.overallSizer = wx.FlexGridSizer( 4, 1, 0, 0 )
        self.overallSizer.SetFlexibleDirection( wx.BOTH )
        self.overallSizer.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.imagesPlaneSizer_1 = wx.FlexGridSizer( 1, 1, 0, 0 )
        self.imagesPlaneSizer_1.SetFlexibleDirection( wx.BOTH )
        self.imagesPlaneSizer_1.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.imagesPlaneSizer_2 = wx.FlexGridSizer( 3, 3, 0, 0 )
        self.imagesPlaneSizer_2.SetFlexibleDirection( wx.BOTH )
        self.imagesPlaneSizer_2.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.imagesStackSizer_1 = wx.FlexGridSizer( 1, 1, 0, 0 )
        self.imagesStackSizer_1.SetFlexibleDirection( wx.BOTH )
        self.imagesStackSizer_1.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.imagesStackSizer_2 = wx.FlexGridSizer( 1, 2, 0, 0 )
        self.imagesStackSizer_2.SetFlexibleDirection( wx.BOTH )
        self.imagesStackSizer_2.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
               
        self.imagesStackSizer_2_1 = wx.FlexGridSizer( 3, 2, 0, 0 )
        self.imagesStackSizer_2_1.SetFlexibleDirection( wx.BOTH )
        self.imagesStackSizer_2_1.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.imagesStackSizer_2_2 = wx.FlexGridSizer( 1, 1, 0, 0 )
        self.imagesStackSizer_2_2.SetFlexibleDirection( wx.BOTH )
        self.imagesStackSizer_2_2.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.imagesStackSizer_3 = wx.FlexGridSizer( 1, 2, 0, 0 )
        self.imagesStackSizer_3.SetFlexibleDirection( wx.BOTH )
        self.imagesStackSizer_3.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.imagesStackSizer_3_1 = wx.FlexGridSizer( 2, 2, 0, 0 )
        self.imagesStackSizer_3_1.SetFlexibleDirection( wx.BOTH )
        self.imagesStackSizer_3_1.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.imagesStackSizer_3_2 = wx.FlexGridSizer( 5, 1, 0, 0 )
        self.imagesStackSizer_3_2.SetFlexibleDirection( wx.BOTH )
        self.imagesStackSizer_3_2.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.imagesStackSizer_4 = wx.FlexGridSizer( 4, 3, 0, 0 )
        self.imagesStackSizer_4.SetFlexibleDirection( wx.BOTH )
        self.imagesStackSizer_4.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
         
        self.imagePlaneText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Image Plane", wx.DefaultPosition, (180,-1), wx.ALIGN_LEFT)
        self.imagePlaneText.Wrap( -1 )
        font = wx.Font(14, wx.DEFAULT, wx.NORMAL, wx.BOLD)
        self.imagePlaneText.SetFont(font)
        self.imagesPlaneSizer_1.Add( self.imagePlaneText, 0, wx.ALL, 5 )    
                
        self.exposureTimeText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Exposure Time (ms)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.exposureTimeText.Wrap( -1 )
        self.imagesPlaneSizer_2.Add( self.exposureTimeText, 0, wx.ALL, 5 )    
        
        self.slitWidthPixText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Slit Width (pixel)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.slitWidthPixText.Wrap( -1 )
        self.imagesPlaneSizer_2.Add( self.slitWidthPixText, 0, wx.ALL, 5 )    
        
        self.slitWidthUmText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Slit Width (\xb5m)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.slitWidthUmText.Wrap( -1 )
        self.imagesPlaneSizer_2.Add( self.slitWidthUmText, 0, wx.ALL, 5 )    
        
        self.exposureTimeControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.imagesPlaneSizer_2.Add( self.exposureTimeControl, 0, wx.ALL, 5 )
                
        self.slitWidthPixControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.imagesPlaneSizer_2.Add( self.slitWidthPixControl, 0, wx.ALL, 5 )
        
        self.slitWidthUmControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.imagesPlaneSizer_2.Add( self.slitWidthUmControl, 0, wx.ALL, 5 )
        self.slitWidthUmControl.SetBackgroundColour('light grey')
        
        self.startPlaneButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Start", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.imagesPlaneSizer_2.Add( self.startPlaneButton, 0, wx.ALL, 5 )
        
        self.stopPlaneButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Stop", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.imagesPlaneSizer_2.Add( self.stopPlaneButton, 0, wx.ALL, 5 )
        
        self.checkBoxPlaneLiveImage     = wx.CheckBox( self.m_panel1, wx.ID_ANY, \
                                unicode('Live Image'), wx.DefaultPosition,\
                                 wx.DefaultSize, wx.CHK_2STATE )
        self.imagesPlaneSizer_2.Add( self.checkBoxPlaneLiveImage, 0, wx.ALL, 5 )
        
        self.imageStackText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Image Stack", wx.DefaultPosition, (180,-1), wx.ALIGN_LEFT)
        self.imageStackText.Wrap( -1 )
        font = wx.Font(14, wx.DEFAULT, wx.NORMAL, wx.BOLD)
        self.imageStackText.SetFont(font)
        self.imagesStackSizer_1.Add( self.imageStackText, 0, wx.ALL, 5 )
            
        
        self.startStackButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Start", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.imagesStackSizer_2_1.Add( self.startStackButton, 0, wx.ALL, 5 )
        
        self.stopStackButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Stop", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.imagesStackSizer_2_1.Add( self.stopStackButton, 0, wx.ALL, 5 )
        
        self.stackListNameText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Name Stack List", wx.DefaultPosition, (80,-1), wx.ALIGN_LEFT)
        self.stackListNameText.Wrap( -1 )
        self.imagesStackSizer_2_1.Add( self.stackListNameText, 0, wx.ALL, 5 )  
               
        self.stackListNameControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.imagesStackSizer_2_1.Add( self.stackListNameControl, 0, wx.ALL, 5 )   
        
        self.stackTimerText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Timer (ms)", wx.DefaultPosition, (130,-1), wx.ALIGN_LEFT)
        self.stackTimerText.Wrap( -1 )
        self.imagesStackSizer_2_1.Add( self.stackTimerText, 0, wx.ALL, 5 )
        
        self.stackTimerControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (90,-1),wx.TE_PROCESS_ENTER )
        self.imagesStackSizer_2_1.Add( self.stackTimerControl, 0, wx.ALL, 5 ) 
              
        self.checkBoxStackLiveImage     = wx.CheckBox( self.m_panel1, wx.ID_ANY, \
                                unicode('Live Image'), wx.DefaultPosition,\
                                 wx.DefaultSize, wx.CHK_2STATE )
        self.imagesStackSizer_2_2.Add( self.checkBoxStackLiveImage, 0, wx.ALL, 5 )
        
        self.modeBox = wx.RadioBox(self.m_panel1, wx.ID_ANY, "Imaging Mode", choices=["Plane by Plane", "Stack by Stack"], majorDimension=0, style=wx.RA_SPECIFY_ROWS)
        self.imagesStackSizer_2_2.Add( self.modeBox, 0, wx.ALL, 5 )  
        
        self.allStacksText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"All Stacks", wx.DefaultPosition, (90,-1), wx.ALIGN_LEFT)
        self.allStacksText.Wrap( -1 )
        self.imagesStackSizer_3_1.Add( self.allStacksText, 0, wx.ALL, 5 ) 
        
        self.stacksToImageText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Stacks to Image", wx.DefaultPosition, (90,-1), wx.ALIGN_LEFT)
        self.stacksToImageText.Wrap( -1 )
        self.imagesStackSizer_3_1.Add( self.stacksToImageText, 0, wx.ALL, 5 ) 
        
        self.allStacksList=wx.ListBox(self.m_panel1, wx.ID_ANY, wx.DefaultPosition, wx.Size( 130,234 ), [], 0)
        self.imagesStackSizer_3_1.Add( self.allStacksList, 0, wx.ALL, 5 )
        
        self.stacksToImageList=wx.ListBox(self.m_panel1, wx.ID_ANY, wx.DefaultPosition, wx.Size( 130,234 ), [], 0)
        self.imagesStackSizer_3_1.Add( self.stacksToImageList, 0, wx.ALL, 5 )
        
        self.emptyText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"", wx.DefaultPosition, (90,-1), wx.ALIGN_LEFT)
        self.emptyText.Wrap( -1 )
        self.imagesStackSizer_3_2.Add( self.emptyText, 0, wx.ALL, 5 )
        
        self.newStackButton = wx.Button( self.m_panel1, wx.ID_ANY, u"New Stack", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.imagesStackSizer_3_2.Add( self.newStackButton, 0, wx.ALL, 5 )
        
        self.deleteStackButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Delete Stack", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.imagesStackSizer_3_2.Add( self.deleteStackButton, 0, wx.ALL, 5 )
        
        self.addStackButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Add Stack", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.imagesStackSizer_3_2.Add( self.addStackButton, 0, wx.ALL, 5 )
        
        self.removeStackButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Remove Stack", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.imagesStackSizer_3_2.Add( self.removeStackButton, 0, wx.ALL, 5 )
        
        self.nameStackSizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesStackSizer_4.Add( self.nameStackSizer, 0, wx.ALL, 5 )
        self.beamListSizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesStackSizer_4.Add( self.beamListSizer, 0, wx.ALL, 5 )
        self.beamNameSizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesStackSizer_4.Add( self.beamNameSizer, 0, wx.ALL, 5 )
        
        self.emptySizer2 = wx.BoxSizer(wx.VERTICAL)
        self.imagesStackSizer_4.Add( self.emptySizer2, 0, wx.ALL, 5 )
        self.wavelengthSizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesStackSizer_4.Add( self.wavelengthSizer, 0, wx.ALL, 5 )
        self.laserPowerSizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesStackSizer_4.Add( self.laserPowerSizer, 0, wx.ALL, 5 )
        
        self.exposureTimeSizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesStackSizer_4.Add( self.exposureTimeSizer, 0, wx.ALL, 5 )
        self.slitWidthPixSizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesStackSizer_4.Add( self.slitWidthPixSizer, 0, wx.ALL, 5 )
        self.slitWidthUmSizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesStackSizer_4.Add( self.slitWidthUmSizer, 0, wx.ALL, 5 )
        
        self.yStartSizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesStackSizer_4.Add( self.yStartSizer, 0, wx.ALL, 5 )
        self.yStopSizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesStackSizer_4.Add( self.yStopSizer, 0, wx.ALL, 5 )
        self.dySizer = wx.BoxSizer(wx.VERTICAL)
        self.imagesStackSizer_4.Add( self.dySizer, 0, wx.ALL, 5 )
        
        self.nameStackText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Name Stack", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.nameStackText.Wrap( -1 )
        font = wx.Font(8, wx.DEFAULT, wx.NORMAL, wx.BOLD)
        self.nameStackText.SetFont(font)
        self.nameStackSizer.Add( self.nameStackText, 0, 0, 0 )    
        self.nameStackControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.nameStackSizer.Add( self.nameStackControl, 0, 0, 0 )
        
        self.beamListText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Beam List", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.beamListText.Wrap( -1 )
        self.beamListSizer.Add( self.beamListText, 0, 0, 0 )    
        self.beamListDropdownBox = wx.ComboBox(self.m_panel1, wx.ID_ANY, choices=[], style=wx.CB_DROPDOWN)
        self.beamListDropdownBox.SetMinSize((130, -1))
        self.beamListSizer.Add( self.beamListDropdownBox, 0, 0, 0 )
        
        self.beamNameText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Beam Name", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.beamNameText.Wrap( -1 )
        self.beamNameSizer.Add( self.beamNameText, 0, 0, 0 )       
        self.beamNameDropdownBox = wx.ComboBox(self.m_panel1, wx.ID_ANY, choices=[], style=wx.CB_DROPDOWN)
        self.beamNameDropdownBox.SetMinSize((130, -1))
        self.beamNameSizer.Add( self.beamNameDropdownBox, 0, 0, 0 )
        
        self.wavelengthStackText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Wavelength (nm)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.wavelengthStackText.Wrap( -1 )
        self.wavelengthSizer.Add( self.wavelengthStackText, 0, 0, 0 )    
        self.wavelengthStackControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.wavelengthSizer.Add( self.wavelengthStackControl, 0, 0, 0 )
        self.wavelengthStackControl.SetBackgroundColour('light grey')
        
        self.laserPowerStackText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Laser Power (mW)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.laserPowerStackText.Wrap( -1 )
        self.laserPowerSizer.Add( self.laserPowerStackText, 0, 0, 0 )    
        self.laserPowerStackControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.laserPowerSizer.Add( self.laserPowerStackControl, 0, 0, 0 )
                
        self.exposureTimeStackText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Exposure Time (ms)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.exposureTimeStackText.Wrap( -1 )
        self.exposureTimeSizer.Add( self.exposureTimeStackText, 0, 0, 0 )    
        self.exposureTimeStackControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.exposureTimeSizer.Add( self.exposureTimeStackControl, 0, 0, 0 )
        
        self.slitWidthPixStackText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Slit Width (pixel)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.slitWidthPixStackText.Wrap( -1 )
        self.slitWidthPixSizer.Add( self.slitWidthPixStackText, 0, 0, 0 )    
        self.slitWidthPixStackControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.slitWidthPixSizer.Add( self.slitWidthPixStackControl, 0, 0, 0 )
        
        self.slitWidthUmStackText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Slit Width (\xb5m)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.slitWidthUmStackText.Wrap( -1 )
        self.slitWidthUmSizer.Add( self.slitWidthUmStackText, 0, 0, 0 ) 
        self.slitWidthUmStackControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.slitWidthUmSizer.Add( self.slitWidthUmStackControl, 0, 0, 0 )
        self.slitWidthUmStackControl.SetBackgroundColour('light grey')
        
        self.yStartText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"y Start (\xb5m)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.yStartText.Wrap( -1 )
        self.yStartSizer.Add( self.yStartText, 0, 0, 0 )    
        self.yStartControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.yStartSizer.Add( self.yStartControl, 0, 0, 0 )
        
        self.yStopText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"y Stop (\xb5m)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.yStopText.Wrap( -1 )
        self.yStopSizer.Add( self.yStopText, 0, 0, 0 ) 
        self.yStopControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.yStopSizer.Add( self.yStopControl, 0, 0, 0 )
        
        self.dyText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"dy (\xb5m)", wx.DefaultPosition, (100,-1), wx.ALIGN_LEFT)
        self.dyText.Wrap( -1 )
        self.dySizer.Add( self.dyText, 0, 0, 0 )               
        self.dyControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (130,-1),wx.TE_PROCESS_ENTER )
        self.dySizer.Add( self.dyControl, 0, 0, 0 )
                
        self.imagesStackSizer_2.Add( self.imagesStackSizer_2_1, 0, wx.ALL, 5 ) 
        self.imagesStackSizer_2.Add( self.imagesStackSizer_2_2, 0, wx.ALL, 5 )    
        
        self.imagesStackSizer_3.Add( self.imagesStackSizer_3_1, 0, wx.ALL, 5 ) 
        self.imagesStackSizer_3.Add( self.imagesStackSizer_3_2, 0, wx.ALL, 5 )    
                
        self.overallSizer.Add( self.imagesPlaneSizer_1, 0, wx.ALL, 3 )
        self.overallSizer.Add( self.imagesPlaneSizer_2, 0, wx.ALL, 3 )
        self.overallSizer.Add( self.imagesStackSizer_1, 0, wx.ALL, 3 )
        self.overallSizer.Add( self.imagesStackSizer_2, 0, wx.ALL, 3 )
        self.overallSizer.Add( self.imagesStackSizer_3, 0, wx.ALL, 3 )
        self.overallSizer.Add( self.imagesStackSizer_4, 0, wx.ALL, 3 )
        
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
        self.exposureTimeControl.Bind( wx.EVT_KILL_FOCUS, self.changeExposureTimePlane )
        self.exposureTimeControl.Bind( wx.EVT_TEXT_ENTER, self.changeExposureTimePlane )
        self.slitWidthPixControl.Bind( wx.EVT_KILL_FOCUS, self.changeSlitWidthPlane )
        self.slitWidthPixControl.Bind( wx.EVT_TEXT_ENTER, self.changeSlitWidthPlane )
        self.checkBoxPlaneLiveImage.Bind( wx.EVT_CHECKBOX, self.changeLiveImagePlane )
        
        self.startStackButton.Bind( wx.EVT_BUTTON, self.startImageStack )
        self.stopStackButton.Bind( wx.EVT_BUTTON, self.stopImageStack )
        
        self.checkBoxStackLiveImage.Bind( wx.EVT_CHECKBOX, self.changeLiveImageStack )
        
        self.modeBox.Bind( wx.EVT_RADIOBOX, self.setImagingMode )
        
        self.stackListNameControl.Bind( wx.EVT_KILL_FOCUS, self.setNameStackList )
        self.stackListNameControl.Bind( wx.EVT_TEXT_ENTER, self.setNameStackList )
        
        self.stackTimerControl.Bind( wx.EVT_KILL_FOCUS, self.setTimer )
        self.stackTimerControl.Bind( wx.EVT_TEXT_ENTER, self.setTimer )
                
        self.allStacksList.Bind( wx.EVT_LISTBOX, self.setActualStackByAllStacksList )
        self.stacksToImageList.Bind(wx.EVT_LISTBOX, self.setActualStackByStacksToImageList )
        
        self.newStackButton.Bind( wx.EVT_BUTTON, self.newStack )
        self.deleteStackButton.Bind( wx.EVT_BUTTON, self.deleteStack )
        self.addStackButton.Bind( wx.EVT_BUTTON, self.addStack )
        self.removeStackButton.Bind( wx.EVT_BUTTON, self.removeStack )
        
        self.nameStackControl.Bind( wx.EVT_KILL_FOCUS, self.changeStackName )
        self.nameStackControl.Bind( wx.EVT_TEXT_ENTER, self.changeStackName )
        
        self.beamListDropdownBox.Bind(wx.EVT_COMBOBOX, self.changeStackBeamList)
        self.beamNameDropdownBox.Bind(wx.EVT_COMBOBOX, self.changeStackBeamName)
        
        self.exposureTimeStackControl.Bind( wx.EVT_KILL_FOCUS, self.changeStackExpTime )
        self.exposureTimeStackControl.Bind( wx.EVT_TEXT_ENTER, self.changeStackExpTime )
        
        self.slitWidthPixStackControl.Bind( wx.EVT_KILL_FOCUS, self.changeStackSlitWidth )
        self.slitWidthPixStackControl.Bind( wx.EVT_TEXT_ENTER, self.changeStackSlitWidth )
        
        self.yStartControl.Bind( wx.EVT_KILL_FOCUS, self.changeStackYStart )
        self.yStartControl.Bind( wx.EVT_TEXT_ENTER, self.changeStackYStart )
        
        self.yStopControl.Bind( wx.EVT_KILL_FOCUS, self.changeStackYStop )
        self.yStopControl.Bind( wx.EVT_TEXT_ENTER, self.changeStackYStop )
        
        self.dyControl.Bind( wx.EVT_KILL_FOCUS, self.changeStackDY )
        self.dyControl.Bind( wx.EVT_TEXT_ENTER, self.changeStackDY )
        
        self.laserPowerStackControl.Bind( wx.EVT_KILL_FOCUS, self.changeLaserPower )
        self.laserPowerStackControl.Bind( wx.EVT_TEXT_ENTER, self.changeLaserPower )
       
        
    def __del__( self ):
        pass
    
    # Virtual event handlers, overide them in your derived class
    
    def startImagePlane( self, event ):
        event.Skip()
        
    def stopImagePlane( self, event ):
        event.Skip()
        
    def changeExposureTimePlane(self, event ):
        event.Skip()
        
    def changeSlitWidthPlane(self, event ):
        event.Skip()
    
    def changeLiveImagePlane(self, event ):
        event.Skip()
    
    def startImageStack(self, event ):
        event.Skip()
        
    def stopImageStack(self, event ):
        event.Skip()
    
    def changeLiveImageStack(self, event ):
        event.Skip()
    
    def setImagingMode(self, event ):
        event.Skip()
    
    def setNameStackList(self, event ):
        event.Skip()
    
    def setTimer(self, event ):
        event.Skip()
        
    def setActualStackByAllStacksList(self, event ):
        event.Skip()
        
    def setActualStackByStacksToImageList(self, event ):
        event.Skip()
    
    def changeStackName(self, event ):
        event.Skip()
        
    def changeStackBeamList(self, event ):
        event.Skip()
        
    def changeStackBeamName(self, event ):
        event.Skip()
        
    def newStack(self, event ):
        event.Skip()
        
    def deleteStack(self, event ):
        event.Skip()
    
    def addStack(self, event ):
        event.Skip()
        
    def removeStack(self, event ):
        event.Skip()
        
    def changeStackExpTime(self, event ):
        event.Skip()
        
    def changeStackSlitWidth(self, event ):
        event.Skip()
        
    def changeStackYStart(self, event ):
        event.Skip()
        
    def changeStackYStop(self, event ):
        event.Skip()
        
    def changeStackDY(self, event ):
        event.Skip()
        
    def changeLaserPower(self, event ):
        event.Skip()   