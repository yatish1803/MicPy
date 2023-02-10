# -*- coding: utf-8 -*- 

###########################################################################
## Python code generated with wxFormBuilder (version Sep  8 2010)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx

###########################################################################
## Class _RotatorControlWindow
###########################################################################

class _RotatorControlWindow ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = wx.EmptyString, pos = wx.DefaultPosition, size = wx.Size( 226,159 ), style = wx.CAPTION|wx.MINIMIZE_BOX|wx.SYSTEM_MENU|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		bSizer3 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_panel2 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		bSizer4 = wx.BoxSizer( wx.HORIZONTAL )
		
		gSizer3 = wx.GridSizer( 2, 2, 0, 0 )
		
		self.openCloseCheckBox = wx.CheckBox( self.m_panel2, wx.ID_ANY, u"open", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer3.Add( self.openCloseCheckBox, 0, wx.ALL, 5 )
		
		
		gSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText2 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"rel. angle", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText2.Wrap( -1 )
		gSizer3.Add( self.m_staticText2, 0, wx.ALL, 5 )
		
		self.tc_relAngle = wx.TextCtrl( self.m_panel2, wx.ID_ANY, u"0", wx.DefaultPosition, wx.Size( -1,-1 ), wx.TE_PROCESS_ENTER )
		gSizer3.Add( self.tc_relAngle, 0, wx.ALL, 5 )
		
		self.m_staticText5 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"angle change", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText5.Wrap( -1 )
		gSizer3.Add( self.m_staticText5, 0, wx.ALL, 5 )
		
		self.tc_angleChange = wx.TextCtrl( self.m_panel2, wx.ID_ANY, u"0", wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer3.Add( self.tc_angleChange, 0, wx.ALL, 5 )
		
		self.bt_minus = wx.Button( self.m_panel2, wx.ID_ANY, u"minus", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer3.Add( self.bt_minus, 0, wx.ALL, 5 )
		
		self.bt_plus = wx.Button( self.m_panel2, wx.ID_ANY, u"plus", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer3.Add( self.bt_plus, 0, wx.ALL, 5 )
		
		self.bt_zero = wx.Button( self.m_panel2, wx.ID_ANY, u"zero", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer3.Add( self.bt_zero, 0, wx.ALL, 5 )
		
		bSizer4.Add( gSizer3, 1, wx.EXPAND, 5 )
		
		self.m_panel2.SetSizer( bSizer4 )
		self.m_panel2.Layout()
		bSizer4.Fit( self.m_panel2 )
		bSizer3.Add( self.m_panel2, 1, wx.EXPAND |wx.ALL, 0 )
		
		self.SetSizer( bSizer3 )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.openCloseCheckBox.Bind( wx.EVT_CHECKBOX, self.onOpenClose )
		self.tc_relAngle.Bind( wx.EVT_KILL_FOCUS, self.onRelAngleChange )
		self.tc_relAngle.Bind( wx.EVT_TEXT_ENTER, self.onRelAngleChange )
		self.tc_angleChange.Bind( wx.EVT_KILL_FOCUS, self.onAngleChangeChange )
		self.tc_angleChange.Bind( wx.EVT_TEXT_ENTER, self.onAngleChangeChange )
		self.bt_minus.Bind( wx.EVT_BUTTON, self.onMinus )
		self.bt_plus.Bind( wx.EVT_BUTTON, self.onPlus )
		self.bt_zero.Bind( wx.EVT_BUTTON, self.onZero )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onOpenClose( self, event ):
		event.Skip()
	
	def onRelAngleChange( self, event ):
		event.Skip()
	
	
	def onAngleChangeChange( self, event ):
		event.Skip()
	
	
	def onMinus( self, event ):
		event.Skip()
	
	def onPlus( self, event ):
		event.Skip()
	
	def onZero( self, event ):
		event.Skip()
	

