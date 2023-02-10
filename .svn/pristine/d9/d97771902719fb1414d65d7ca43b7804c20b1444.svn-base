# -*- coding: utf-8 -*- 

###########################################################################
## Python code generated with wxFormBuilder (version Sep  8 2010)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx

###########################################################################
## Class _STIRFControlWindow
###########################################################################

class _STIRFControlWindow ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = u"STIRF Microscope", pos = wx.DefaultPosition, size = wx.Size( 300,625 ), style = wx.CAPTION|wx.MINIMIZE_BOX|wx.SYSTEM_MENU|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		bSizer1 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_notebook1 = wx.Notebook( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, 0 )
		self.general = wx.Panel( self.m_notebook1, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		fgSizer1 = wx.FlexGridSizer( 2, 2, 0, 0 )
		fgSizer1.SetFlexibleDirection( wx.BOTH )
		fgSizer1.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		holograms_listBoxChoices = []
		self.holograms_listBox = wx.ListBox( self.general, wx.ID_ANY, wx.DefaultPosition, wx.Size( 160,330 ), holograms_listBoxChoices, 0 )
		fgSizer1.Add( self.holograms_listBox, 0, wx.ALL, 5 )
		
		fgSizer3 = wx.FlexGridSizer( 3, 1, 0, 0 )
		fgSizer3.SetFlexibleDirection( wx.BOTH )
		fgSizer3.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.removeHologram_button = wx.Button( self.general, wx.ID_ANY, u"remove", wx.Point( -1,-1 ), wx.DefaultSize, 0 )
		fgSizer3.Add( self.removeHologram_button, 0, wx.ALL, 5 )
		
		self.m_staticText14 = wx.StaticText( self.general, wx.ID_ANY, u"active hologram:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText14.Wrap( -1 )
		fgSizer3.Add( self.m_staticText14, 0, wx.ALL, 5 )
		
		self.activeHologram_textCtrl = wx.TextCtrl( self.general, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer3.Add( self.activeHologram_textCtrl, 0, wx.ALL, 0 )
		
		fgSizer1.Add( fgSizer3, 1, wx.EXPAND, 5 )
		
		fgSizer8 = wx.FlexGridSizer( 4, 1, 0, 0 )
		fgSizer8.SetFlexibleDirection( wx.BOTH )
		fgSizer8.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticline1 = wx.StaticLine( self.general, wx.ID_ANY, wx.DefaultPosition, wx.Size( 170,-1 ), wx.LI_HORIZONTAL )
		self.m_staticline1.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 90, False, wx.EmptyString ) )
		
		fgSizer8.Add( self.m_staticline1, 0, wx.EXPAND |wx.ALL, 0 )
		
		self.m_staticText21 = wx.StaticText( self.general, wx.ID_ANY, u"Focus - System", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText21.Wrap( -1 )
		self.m_staticText21.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer8.Add( self.m_staticText21, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.calibrateFocusSystem_button = wx.Button( self.general, wx.ID_ANY, u"calibrate focus system", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer8.Add( self.calibrateFocusSystem_button, 0, wx.ALL, 5 )
		
		self.setFocus_button = wx.Button( self.general, wx.ID_ANY, u"set focus", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer8.Add( self.setFocus_button, 0, wx.ALL, 5 )
		
		fgSizer1.Add( fgSizer8, 1, wx.EXPAND, 5 )
		
		fgSizer9 = wx.FlexGridSizer( 1, 1, 0, 0 )
		fgSizer9.SetFlexibleDirection( wx.BOTH )
		fgSizer9.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticline2 = wx.StaticLine( self.general, wx.ID_ANY, wx.DefaultPosition, wx.Size( 200,-1 ), wx.LI_HORIZONTAL )
		fgSizer9.Add( self.m_staticline2, 0, wx.EXPAND |wx.ALL, 0 )
		
		fgSizer1.Add( fgSizer9, 1, wx.EXPAND, 5 )
		
		self.general.SetSizer( fgSizer1 )
		self.general.Layout()
		fgSizer1.Fit( self.general )
		self.m_notebook1.AddPage( self.general, u"general", True )
		self.STIRF = wx.Panel( self.m_notebook1, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		gSizer2 = wx.GridSizer( 16, 2, 0, 0 )
		
		self.m_staticText38 = wx.StaticText( self.STIRF, wx.ID_ANY, u"imaging mode", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText38.Wrap( -1 )
		gSizer2.Add( self.m_staticText38, 0, wx.ALL, 5 )
		
		imagingMode_choiceChoices = [ u"STIRF", u"TIRF" ]
		self.imagingMode_choice = wx.Choice( self.STIRF, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, imagingMode_choiceChoices, 0 )
		self.imagingMode_choice.SetSelection( 0 )
		gSizer2.Add( self.imagingMode_choice, 0, wx.ALL, 5 )
		
		self.m_staticText1 = wx.StaticText( self.STIRF, wx.ID_ANY, u"region", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_CENTRE )
		self.m_staticText1.Wrap( -1 )
		gSizer2.Add( self.m_staticText1, 0, wx.ALL, 5 )
		
		simRegion_choiceChoices = []
		self.simRegion_choice = wx.Choice( self.STIRF, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, simRegion_choiceChoices, 0 )
		self.simRegion_choice.SetSelection( 0 )
		gSizer2.Add( self.simRegion_choice, 0, wx.ALL, 5 )
		
		self.m_staticText4 = wx.StaticText( self.STIRF, wx.ID_ANY, u"display", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText4.Wrap( -1 )
		gSizer2.Add( self.m_staticText4, 0, wx.ALL, 5 )
		
		fgSizer2 = wx.FlexGridSizer( 1, 2, 0, 0 )
		fgSizer2.SetFlexibleDirection( wx.BOTH )
		fgSizer2.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.display_checkbox = wx.CheckBox( self.STIRF, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		self.display_checkbox.SetValue(True) 
		fgSizer2.Add( self.display_checkbox, 0, wx.ALL, 5 )
		
		self.simRegionsUpdate_button = wx.Button( self.STIRF, wx.ID_ANY, u"update regions", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer2.Add( self.simRegionsUpdate_button, 0, wx.ALIGN_RIGHT|wx.ALIGN_TOP, 0 )
		
		gSizer2.Add( fgSizer2, 1, wx.EXPAND, 5 )
		
		self.m_staticText17 = wx.StaticText( self.STIRF, wx.ID_ANY, u"TIRF-angle [°]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText17.Wrap( -1 )
		gSizer2.Add( self.m_staticText17, 0, wx.ALL, 5 )
		
		fgSizer21 = wx.FlexGridSizer( 1, 2, 0, 0 )
		fgSizer21.SetFlexibleDirection( wx.BOTH )
		fgSizer21.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		TIRFangle_choiceChoices = [ u"62", u"63", u"64", u"65", u"66", u"67", u"68", u"69", u"70", u"71", u"72", u"73" ]
		self.TIRFangle_choice = wx.Choice( self.STIRF, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, TIRFangle_choiceChoices, 0 )
		self.TIRFangle_choice.SetSelection( 6 )
		fgSizer21.Add( self.TIRFangle_choice, 0, wx.ALL, 5 )
		
		self.penetrationDepth_staticText = wx.StaticText( self.STIRF, wx.ID_ANY, u"d_p", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.penetrationDepth_staticText.Wrap( -1 )
		fgSizer21.Add( self.penetrationDepth_staticText, 0, wx.ALL, 5 )
		
		gSizer2.Add( fgSizer21, 1, wx.EXPAND, 5 )
		
		self.m_staticText18 = wx.StaticText( self.STIRF, wx.ID_ANY, u"direction of incidence [°]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText18.Wrap( -1 )
		gSizer2.Add( self.m_staticText18, 0, wx.ALL, 5 )
		
		directionIncidence_choiceChoices = [ u"0", u"60", u"120", u"180", u"240", u"300" ]
		self.directionIncidence_choice = wx.Choice( self.STIRF, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, directionIncidence_choiceChoices, 0 )
		self.directionIncidence_choice.SetSelection( 0 )
		gSizer2.Add( self.directionIncidence_choice, 0, wx.ALL, 5 )
		
		self.m_staticText141 = wx.StaticText( self.STIRF, wx.ID_ANY, u"autofocus", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText141.Wrap( -1 )
		gSizer2.Add( self.m_staticText141, 0, wx.ALL, 5 )
		
		self.simAutofocus_checkBox = wx.CheckBox( self.STIRF, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.simAutofocus_checkBox, 0, wx.ALL, 5 )
		
		self.m_staticText131 = wx.StaticText( self.STIRF, wx.ID_ANY, u"refocus", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText131.Wrap( -1 )
		gSizer2.Add( self.m_staticText131, 0, wx.ALL, 5 )
		
		self.simRefocus_checkBox = wx.CheckBox( self.STIRF, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.simRefocus_checkBox, 0, wx.ALL, 5 )
		
		self.m_staticText5 = wx.StaticText( self.STIRF, wx.ID_ANY, u"adjust polarisation", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText5.Wrap( -1 )
		gSizer2.Add( self.m_staticText5, 0, wx.ALL, 5 )
		
		simAdjustPol_choiceChoices = [ u"S", u"P", u"None" ]
		self.simAdjustPol_choice = wx.Choice( self.STIRF, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, simAdjustPol_choiceChoices, 0 )
		self.simAdjustPol_choice.SetSelection( 0 )
		gSizer2.Add( self.simAdjustPol_choice, 0, wx.ALL, 5 )
		
		self.m_staticText6 = wx.StaticText( self.STIRF, wx.ID_ANY, u"repetitions [#]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText6.Wrap( -1 )
		gSizer2.Add( self.m_staticText6, 0, wx.ALL, 5 )
		
		self.simReps_textCtrl = wx.TextCtrl( self.STIRF, wx.ID_ANY, u"1", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.simReps_textCtrl, 0, wx.ALL, 5 )
		
		self.m_staticText7 = wx.StaticText( self.STIRF, wx.ID_ANY, u"break time between \nrepetitions [s]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText7.Wrap( -1 )
		gSizer2.Add( self.m_staticText7, 0, wx.ALL, 5 )
		
		self.simRepBreakTime_textCtrl = wx.TextCtrl( self.STIRF, wx.ID_ANY, u"0", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.simRepBreakTime_textCtrl, 0, wx.ALL, 5 )
		
		self.m_staticText8 = wx.StaticText( self.STIRF, wx.ID_ANY, u"background images [#]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText8.Wrap( -1 )
		gSizer2.Add( self.m_staticText8, 0, wx.ALL, 5 )
		
		self.simBackgroundImages_textCtrl = wx.TextCtrl( self.STIRF, wx.ID_ANY, u"0", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.simBackgroundImages_textCtrl, 0, wx.ALL, 5 )
		
		self.m_staticText9 = wx.StaticText( self.STIRF, wx.ID_ANY, u"laser power [mW]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText9.Wrap( -1 )
		gSizer2.Add( self.m_staticText9, 0, wx.ALL, 5 )
		
		fgSizer5 = wx.FlexGridSizer( 1, 2, 0, 0 )
		fgSizer5.SetFlexibleDirection( wx.BOTH )
		fgSizer5.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.simLaserPowerSingle_radioBtn = wx.RadioButton( self.STIRF, wx.ID_ANY, u"single value", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer5.Add( self.simLaserPowerSingle_radioBtn, 0, wx.ALL, 5 )
		
		self.simLaserPowerList_radioBtn = wx.RadioButton( self.STIRF, wx.ID_ANY, u"list", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer5.Add( self.simLaserPowerList_radioBtn, 0, wx.ALL, 5 )
		
		gSizer2.Add( fgSizer5, 1, wx.EXPAND, 5 )
		
		self.m_panel4 = wx.Panel( self.STIRF, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		gSizer2.Add( self.m_panel4, 1, wx.EXPAND |wx.ALL, 5 )
		
		fgSizer4 = wx.FlexGridSizer( 2, 2, 0, 0 )
		fgSizer4.SetFlexibleDirection( wx.BOTH )
		fgSizer4.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		fgSizer4.SetMinSize( wx.Size( -1,50 ) ) 
		self.simLaserPower_textCtrl = wx.TextCtrl( self.STIRF, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 65,-1 ), 0 )
		fgSizer4.Add( self.simLaserPower_textCtrl, 0, wx.ALL, 5 )
		
		self.simLaserPowerOptions_button = wx.Button( self.STIRF, wx.ID_ANY, u"options", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer4.Add( self.simLaserPowerOptions_button, 0, wx.ALL, 5 )
		
		gSizer2.Add( fgSizer4, 1, wx.EXPAND, 5 )
		
		self.m_staticText10 = wx.StaticText( self.STIRF, wx.ID_ANY, u"exposure time [ms]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText10.Wrap( -1 )
		gSizer2.Add( self.m_staticText10, 0, wx.ALL, 5 )
		
		self.simExposureTime_textCtrl = wx.TextCtrl( self.STIRF, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.simExposureTime_textCtrl, 0, wx.ALL, 5 )
		
		self.m_staticText11 = wx.StaticText( self.STIRF, wx.ID_ANY, u"TIRF images [#]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText11.Wrap( -1 )
		gSizer2.Add( self.m_staticText11, 0, wx.ALL, 5 )
		
		self.simTIRFimages_textCtrl = wx.TextCtrl( self.STIRF, wx.ID_ANY, u"0", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.simTIRFimages_textCtrl, 0, wx.ALL, 5 )
		
		self.m_staticText20 = wx.StaticText( self.STIRF, wx.ID_ANY, u"epi-fluo z-start (rel) [nm]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText20.Wrap( -1 )
		gSizer2.Add( self.m_staticText20, 0, wx.ALL, 5 )
		
		self.zStart_textCtrl = wx.TextCtrl( self.STIRF, wx.ID_ANY, u"0", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.zStart_textCtrl, 0, wx.ALL, 5 )
		
		self.m_staticText39 = wx.StaticText( self.STIRF, wx.ID_ANY, u"epi-fluo z-planes [#]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText39.Wrap( -1 )
		gSizer2.Add( self.m_staticText39, 0, wx.ALL, 5 )
		
		self.zPlanes_textCtrl = wx.TextCtrl( self.STIRF, wx.ID_ANY, u"0", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.zPlanes_textCtrl, 0, wx.ALL, 5 )
		
		self.m_staticText40 = wx.StaticText( self.STIRF, wx.ID_ANY, u"epi-fluo z-step [nm]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText40.Wrap( -1 )
		gSizer2.Add( self.m_staticText40, 0, wx.ALL, 5 )
		
		self.zStep_textCtrl = wx.TextCtrl( self.STIRF, wx.ID_ANY, u"500", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.zStep_textCtrl, 0, wx.ALL, 5 )
		
		self.m_staticText12 = wx.StaticText( self.STIRF, wx.ID_ANY, u"comment", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText12.Wrap( -1 )
		gSizer2.Add( self.m_staticText12, 0, wx.ALL, 5 )
		
		self.simComment_textCtrl = wx.TextCtrl( self.STIRF, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 130,30 ), 0 )
		gSizer2.Add( self.simComment_textCtrl, 0, wx.ALL, 5 )
		
		self.simStop_button = wx.Button( self.STIRF, wx.ID_ANY, u"stop", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.simStop_button, 0, wx.ALL, 10 )
		
		self.simStart_button = wx.Button( self.STIRF, wx.ID_ANY, u"start", wx.Point( -1,-1 ), wx.DefaultSize, 0 )
		gSizer2.Add( self.simStart_button, 0, wx.ALL, 10 )
		
		self.STIRF.SetSizer( gSizer2 )
		self.STIRF.Layout()
		gSizer2.Fit( self.STIRF )
		self.m_notebook1.AddPage( self.STIRF, u"(S)TIRF", False )
		self.TIRDF = wx.Panel( self.m_notebook1, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		self.m_notebook1.AddPage( self.TIRDF, u"TIR-DF", False )
		
		bSizer1.Add( self.m_notebook1, 1, wx.EXPAND, 5 )
		
		self.SetSizer( bSizer1 )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.holograms_listBox.Bind( wx.EVT_LISTBOX_DCLICK, self.onHologramListBoxDClick )
		self.removeHologram_button.Bind( wx.EVT_BUTTON, self.onRemoveButtonClick )
		self.calibrateFocusSystem_button.Bind( wx.EVT_BUTTON, self.onCalibrateFocusSystemButtonClick )
		self.setFocus_button.Bind( wx.EVT_BUTTON, self.onSetFocusButtonClick )
		self.imagingMode_choice.Bind( wx.EVT_CHOICE, self.onImagingMode_choice )
		self.simRegion_choice.Bind( wx.EVT_CHOICE, self.onRegion_choice )
		self.simRegionsUpdate_button.Bind( wx.EVT_BUTTON, self.onSimRegionsUpdateButton )
		self.TIRFangle_choice.Bind( wx.EVT_CHOICE, self.onTIRFangle_choice )
		self.simLaserPowerSingle_radioBtn.Bind( wx.EVT_RADIOBUTTON, self.onSimLaserPowerSingleRadioButton )
		self.simLaserPowerList_radioBtn.Bind( wx.EVT_RADIOBUTTON, self.onSimLaserPowerListRadioButton )
		self.simLaserPowerOptions_button.Bind( wx.EVT_BUTTON, self.onSimLaserPowerOptionsButton )
		self.simStop_button.Bind( wx.EVT_BUTTON, self.onSimStop )
		self.simStart_button.Bind( wx.EVT_BUTTON, self.onSimStart )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onHologramListBoxDClick( self, event ):
		event.Skip()
	
	def onRemoveButtonClick( self, event ):
		event.Skip()
	
	def onCalibrateFocusSystemButtonClick( self, event ):
		event.Skip()
	
	def onSetFocusButtonClick( self, event ):
		event.Skip()
	
	def onImagingMode_choice( self, event ):
		event.Skip()
	
	def onRegion_choice( self, event ):
		event.Skip()
	
	def onSimRegionsUpdateButton( self, event ):
		event.Skip()
	
	def onTIRFangle_choice( self, event ):
		event.Skip()
	
	def onSimLaserPowerSingleRadioButton( self, event ):
		event.Skip()
	
	def onSimLaserPowerListRadioButton( self, event ):
		event.Skip()
	
	def onSimLaserPowerOptionsButton( self, event ):
		event.Skip()
	
	def onSimStop( self, event ):
		event.Skip()
	
	def onSimStart( self, event ):
		event.Skip()
	

