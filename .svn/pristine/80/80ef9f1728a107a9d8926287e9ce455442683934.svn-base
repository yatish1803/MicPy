# -*- coding: utf-8 -*- 

###########################################################################
## Python code generated with wxFormBuilder (version Jun 30 2011)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx
import wx.xrc

###########################################################################
## Class _LoggerControl
###########################################################################

class _LoggerControl ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = u"LogAssistant", pos = wx.DefaultPosition, size = wx.Size( 246,300 ), style = wx.DEFAULT_FRAME_STYLE|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		bSizer2 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_panel1 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		bSizer11 = wx.BoxSizer( wx.VERTICAL )
		
		sbSizer1 = wx.StaticBoxSizer( wx.StaticBox( self.m_panel1, wx.ID_ANY, u"New measurement" ), wx.VERTICAL )
		
		gSizer2 = wx.GridSizer( 2, 2, 0, 0 )
		
		self.m_staticText1 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"#:", wx.DefaultPosition, wx.Size( 35,-1 ), 0 )
		self.m_staticText1.Wrap( -1 )
		gSizer2.Add( self.m_staticText1, 0, wx.ALL, 5 )
		
		bSizer3 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.numberTextCtrl = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 35,-1 ), wx.TE_PROCESS_ENTER )
		bSizer3.Add( self.numberTextCtrl, 0, wx.ALL, 5 )
		
		
		bSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.nextMeasuremetnButton = wx.Button( self.m_panel1, wx.ID_ANY, u"+1", wx.DefaultPosition, wx.Size( 35,-1 ), 0 )
		bSizer3.Add( self.nextMeasuremetnButton, 0, wx.ALL, 5 )
		
		gSizer2.Add( bSizer3, 1, wx.EXPAND, 5 )
		
		self.m_staticText3 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Name:", wx.DefaultPosition, wx.Size( 35,-1 ), 0 )
		self.m_staticText3.Wrap( -1 )
		gSizer2.Add( self.m_staticText3, 0, wx.ALL, 5 )
		
		self.nameTextCtrl = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer2.Add( self.nameTextCtrl, 0, wx.ALL, 5 )
		
		sbSizer1.Add( gSizer2, 1, wx.EXPAND, 5 )
		
		bSizer11.Add( sbSizer1, 1, wx.EXPAND, 5 )
		
		sbSizer2 = wx.StaticBoxSizer( wx.StaticBox( self.m_panel1, wx.ID_ANY, u"easyLog(scripts=...)" ), wx.VERTICAL )
		
		bSizer13 = wx.BoxSizer( wx.HORIZONTAL )
		
		scriptListChoices = []
		self.scriptList = wx.ListBox( self.m_panel1, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, scriptListChoices, 0|wx.STATIC_BORDER )
		bSizer13.Add( self.scriptList, 0, wx.ALL|wx.EXPAND, 5 )
		
		self.m_button2 = wx.Button( self.m_panel1, wx.ID_ANY, u"easyLog", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer13.Add( self.m_button2, 0, wx.ALL|wx.EXPAND, 5 )
		
		sbSizer2.Add( bSizer13, 1, wx.EXPAND, 5 )
		
		bSizer11.Add( sbSizer2, 1, wx.EXPAND, 5 )
		
		self.m_panel1.SetSizer( bSizer11 )
		self.m_panel1.Layout()
		bSizer11.Fit( self.m_panel1 )
		bSizer2.Add( self.m_panel1, 1, wx.EXPAND, 5 )
		
		self.SetSizer( bSizer2 )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.numberTextCtrl.Bind( wx.EVT_TEXT_ENTER, self.OnNewMeasurement )
		self.nextMeasuremetnButton.Bind( wx.EVT_BUTTON, self.OnNextMeasurementButton )
		self.nameTextCtrl.Bind( wx.EVT_TEXT_ENTER, self.OnNewMeasurement )
		self.m_button2.Bind( wx.EVT_BUTTON, self.OnEasyLog )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def OnNewMeasurement( self, event ):
		event.Skip()
	
	def OnNextMeasurementButton( self, event ):
		event.Skip()
	
	
	def OnEasyLog( self, event ):
		event.Skip()
	

