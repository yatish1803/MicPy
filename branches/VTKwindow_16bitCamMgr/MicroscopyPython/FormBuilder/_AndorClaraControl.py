# -*- coding: utf-8 -*- 

###########################################################################
## Python code generated with wxFormBuilder (version Apr 10 2012)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx
import wx.xrc

###########################################################################
## Class _AndorClaraControl
###########################################################################

class _AndorClaraControl ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = u"Andor Clara Control", pos = wx.DefaultPosition, size = wx.Size( 392,245 ), style = wx.DEFAULT_FRAME_STYLE|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		bSizer13 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_panel1 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		bSizer1 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer2 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer5 = wx.BoxSizer( wx.HORIZONTAL )
		
		fgSizer1 = wx.FlexGridSizer( 2, 2, 0, 0 )
		fgSizer1.SetFlexibleDirection( wx.BOTH )
		fgSizer1.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText1 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Current temp", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText1.Wrap( -1 )
		fgSizer1.Add( self.m_staticText1, 0, wx.ALL, 5 )
		
		self.m_staticText7 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"10", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText7.Wrap( -1 )
		fgSizer1.Add( self.m_staticText7, 0, wx.ALL|wx.EXPAND, 5 )
		
		self.m_staticText2 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Set temp", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText2.Wrap( -1 )
		fgSizer1.Add( self.m_staticText2, 0, wx.ALL, 5 )
		
		self.m_textCtrl3 = wx.TextCtrl( self.m_panel1, wx.ID_ANY, u"-20", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		fgSizer1.Add( self.m_textCtrl3, 0, wx.BOTTOM, 5 )
		
		
		bSizer5.Add( fgSizer1, 0, 0, 0 )
		
		
		bSizer2.Add( bSizer5, 0, 0, 5 )
		
		bSizer6 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.m_toggleBtn1 = wx.ToggleButton( self.m_panel1, wx.ID_ANY, u"Cooler on", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer6.Add( self.m_toggleBtn1, 0, wx.ALL, 5 )
		
		
		bSizer2.Add( bSizer6, 0, 0, 5 )
		
		bSizer7 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.m_toggleBtn2 = wx.ToggleButton( self.m_panel1, wx.ID_ANY, u"Fan off", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer7.Add( self.m_toggleBtn2, 0, wx.ALL, 5 )
		
		
		bSizer2.Add( bSizer7, 0, 0, 5 )
		
		
		bSizer1.Add( bSizer2, 1, wx.EXPAND, 5 )
		
		bSizer3 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_staticText3 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"DO NOT switch off camera while current temp < -20!\nUse 'camera openend' checkbox of cameraManager\nto properly shutdown camera and wait till permisson\nto switch of camera appears in log window.", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText3.Wrap( -1 )
		self.m_staticText3.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		bSizer3.Add( self.m_staticText3, 0, wx.RIGHT|wx.LEFT, 5 )
		
		
		bSizer1.Add( bSizer3, 0, 0, 5 )
		
		bSizer4 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer8 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer24 = wx.BoxSizer( wx.VERTICAL )
		
		
		bSizer8.Add( bSizer24, 1, wx.EXPAND, 5 )
		
		bSizer25 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer17 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_radioBtn3 = wx.RadioButton( self.m_panel1, wx.ID_ANY, u"14 bit", wx.DefaultPosition, wx.DefaultSize, wx.RB_GROUP )
		bSizer17.Add( self.m_radioBtn3, 0, wx.ALL, 5 )
		
		
		bSizer25.Add( bSizer17, 0, 0, 5 )
		
		bSizer18 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_radioBtn4 = wx.RadioButton( self.m_panel1, wx.ID_ANY, u"16 bit", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer18.Add( self.m_radioBtn4, 0, wx.ALL, 5 )
		
		
		bSizer25.Add( bSizer18, 0, 0, 5 )
		
		
		bSizer8.Add( bSizer25, 0, 0, 5 )
		
		
		bSizer4.Add( bSizer8, 1, wx.EXPAND, 5 )
		
		bSizer9 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer15 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer26 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.m_staticText4 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"preAmpGain", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText4.Wrap( -1 )
		bSizer26.Add( self.m_staticText4, 0, wx.ALL, 5 )
		
		
		bSizer15.Add( bSizer26, 1, wx.EXPAND, 5 )
		
		bSizer27 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer19 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_radioBtn5 = wx.RadioButton( self.m_panel1, wx.ID_ANY, u"1.0x", wx.DefaultPosition, wx.DefaultSize, wx.RB_GROUP )
		bSizer19.Add( self.m_radioBtn5, 0, wx.ALL, 5 )
		
		
		bSizer27.Add( bSizer19, 1, wx.EXPAND, 5 )
		
		bSizer20 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_radioBtn6 = wx.RadioButton( self.m_panel1, wx.ID_ANY, u"1.5x", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer20.Add( self.m_radioBtn6, 0, wx.ALL, 5 )
		
		
		bSizer27.Add( bSizer20, 1, wx.EXPAND, 5 )
		
		bSizer21 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_radioBtn7 = wx.RadioButton( self.m_panel1, wx.ID_ANY, u"2.0x", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer21.Add( self.m_radioBtn7, 0, wx.ALL, 5 )
		
		
		bSizer27.Add( bSizer21, 1, wx.EXPAND, 5 )
		
		
		bSizer15.Add( bSizer27, 1, wx.EXPAND, 5 )
		
		
		bSizer9.Add( bSizer15, 1, wx.EXPAND, 5 )
		
		
		bSizer4.Add( bSizer9, 0, 0, 5 )
		
		
		bSizer1.Add( bSizer4, 0, 0, 5 )
		
		
		self.m_panel1.SetSizer( bSizer1 )
		self.m_panel1.Layout()
		bSizer1.Fit( self.m_panel1 )
		bSizer13.Add( self.m_panel1, 0, wx.SHAPED, 0 )
		
		
		self.SetSizer( bSizer13 )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.m_textCtrl3.Bind( wx.EVT_TEXT_ENTER, self.onSetTemp )
		self.m_toggleBtn1.Bind( wx.EVT_TOGGLEBUTTON, self.onCoolerOn )
		self.m_toggleBtn2.Bind( wx.EVT_TOGGLEBUTTON, self.onFanOff )
		self.m_radioBtn3.Bind( wx.EVT_RADIOBUTTON, self.onBitDepth )
		self.m_radioBtn4.Bind( wx.EVT_RADIOBUTTON, self.onBitDepth )
		self.m_radioBtn5.Bind( wx.EVT_RADIOBUTTON, self.onPreAmpGain )
		self.m_radioBtn6.Bind( wx.EVT_RADIOBUTTON, self.onPreAmpGain )
		self.m_radioBtn7.Bind( wx.EVT_RADIOBUTTON, self.onPreAmpGain )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onSetTemp( self, event ):
		event.Skip()
	
	def onCoolerOn( self, event ):
		event.Skip()
	
	def onFanOff( self, event ):
		event.Skip()
	
	def onBitDepth( self, event ):
		event.Skip()
	
	
	def onPreAmpGain( self, event ):
		event.Skip()
	
	
	

