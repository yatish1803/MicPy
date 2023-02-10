# -*- coding: utf-8 -*- 

###########################################################################
## Python code generated with wxFormBuilder (version Sep  8 2010)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx

###########################################################################
## Class _STIRFfocusParamsControlWindow
###########################################################################

class _STIRFfocusParamsControlWindow ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = u"STIRF - focus params", pos = wx.DefaultPosition, size = wx.Size( 290,390 ), style = wx.CAPTION|wx.MINIMIZE_BOX|wx.SYSTEM_MENU|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		bSizer1 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_panel2 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.Size( 50,-1 ), wx.NO_BORDER )
		gSizer2 = wx.GridSizer( 11, 2, 0, 0 )
		
		self.m_staticText1 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"position range [µm]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText1.Wrap( -1 )
		gSizer2.Add( self.m_staticText1, 0, wx.ALL, 5 )
		
		self.positionRange_textCtrl = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.positionRange_textCtrl, 0, wx.ALL, 5 )
		
		self.m_staticText2 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"threshold [pixelV]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText2.Wrap( -1 )
		gSizer2.Add( self.m_staticText2, 0, wx.ALL, 5 )
		
		self.threshold_textCtrl = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.threshold_textCtrl, 0, wx.ALL, 5 )
		
		self.m_staticText3 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"refocus laser power [mW]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText3.Wrap( -1 )
		gSizer2.Add( self.m_staticText3, 0, wx.ALL, 5 )
		
		self.refocusLaserPower_textCtrl = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.refocusLaserPower_textCtrl, 0, wx.ALL, 5 )
		
		self.m_staticText4 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"refocus exp time [ms]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText4.Wrap( -1 )
		gSizer2.Add( self.m_staticText4, 0, wx.ALL, 5 )
		
		self.refocusExpTime_textCtrl = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.refocusExpTime_textCtrl, 0, wx.ALL, 5 )
		
		self.autofocusZstep_staticText = wx.StaticText( self.m_panel2, wx.ID_ANY, u"autofocus z-step [nm]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.autofocusZstep_staticText.Wrap( -1 )
		gSizer2.Add( self.autofocusZstep_staticText, 0, wx.ALL, 5 )
		
		self.autofocusZstep_textCtrl = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.autofocusZstep_textCtrl, 0, wx.ALL, 5 )
		
		self.m_staticText6 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"autofocus z-range [nm]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText6.Wrap( -1 )
		gSizer2.Add( self.m_staticText6, 0, wx.ALL, 5 )
		
		self.autofocusZrange_textCtrl = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.autofocusZrange_textCtrl, 0, wx.ALL, 5 )
		
		self.m_staticText7 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"autofocus laser power [mW]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText7.Wrap( -1 )
		gSizer2.Add( self.m_staticText7, 0, wx.ALL, 5 )
		
		self.autofocusLaserPower_textCtrl = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.autofocusLaserPower_textCtrl, 0, wx.ALL, 5 )
		
		self.m_staticText8 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"autofocus exp time [ms]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText8.Wrap( -1 )
		gSizer2.Add( self.m_staticText8, 0, wx.ALL, 5 )
		
		self.autofocusExpTime_textCtrl = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.autofocusExpTime_textCtrl, 0, wx.ALL, 5 )
		
		self.m_staticText9 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"autofocus offset [pixelV]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText9.Wrap( -1 )
		gSizer2.Add( self.m_staticText9, 0, wx.ALL, 5 )
		
		self.autofocusOffset_textCtrl = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.autofocusOffset_textCtrl, 0, wx.ALL, 5 )
		
		self.resetDefault_button = wx.Button( self.m_panel2, wx.ID_ANY, u"reset to default", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.resetDefault_button, 0, wx.ALL, 5 )
		
		self.resetCurrent_button = wx.Button( self.m_panel2, wx.ID_ANY, u"reset to current", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.resetCurrent_button, 0, wx.ALL, 5 )
		
		gSizer3 = wx.GridSizer( 1, 2, 0, 0 )
		
		self.m_button4 = wx.Button( self.m_panel2, wx.ID_ANY, u"get refocus \nmax value", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer3.Add( self.m_button4, 0, wx.ALIGN_LEFT, 5 )
		
		self.refocusMaxValue_textCtrl = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 50,-1 ), 0 )
		self.refocusMaxValue_textCtrl.SetMaxSize( wx.Size( 50,-1 ) )
		
		gSizer3.Add( self.refocusMaxValue_textCtrl, 0, wx.ALL, 5 )
		
		gSizer2.Add( gSizer3, 1, wx.EXPAND, 5 )
		
		self.apply_button = wx.Button( self.m_panel2, wx.ID_ANY, u"apply", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer2.Add( self.apply_button, 0, wx.ALL, 5 )
		
		self.m_panel2.SetSizer( gSizer2 )
		self.m_panel2.Layout()
		bSizer1.Add( self.m_panel2, 1, wx.EXPAND |wx.ALL, 0 )
		
		self.SetSizer( bSizer1 )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.positionRange_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.onApply )
		self.threshold_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.onApply )
		self.refocusLaserPower_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.onApply )
		self.refocusExpTime_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.onApply )
		self.autofocusZstep_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.onApply )
		self.autofocusZrange_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.onApply )
		self.autofocusLaserPower_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.onApply )
		self.autofocusExpTime_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.onApply )
		self.autofocusOffset_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.onApply )
		self.resetDefault_button.Bind( wx.EVT_BUTTON, self.onResetDefault )
		self.resetCurrent_button.Bind( wx.EVT_BUTTON, self.onResetCurrent )
		self.m_button4.Bind( wx.EVT_BUTTON, self.onGetRefocusMaxValue )
		self.apply_button.Bind( wx.EVT_BUTTON, self.onApply )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onApply( self, event ):
		event.Skip()
	
	
	
	
	
	
	
	
	
	def onResetDefault( self, event ):
		event.Skip()
	
	def onResetCurrent( self, event ):
		event.Skip()
	
	def onGetRefocusMaxValue( self, event ):
		event.Skip()
	
	

