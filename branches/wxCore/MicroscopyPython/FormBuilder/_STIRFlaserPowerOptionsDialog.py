# -*- coding: utf-8 -*- 

###########################################################################
## Python code generated with wxFormBuilder (version Sep  8 2010)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx

###########################################################################
## Class _STIRFlaserPowerOptionsDialog
###########################################################################

class _STIRFlaserPowerOptionsDialog ( wx.Dialog ):
	
	def __init__( self, parent ):
		wx.Dialog.__init__ ( self, parent, id = wx.ID_ANY, title = u"laser power options", pos = wx.DefaultPosition, size = wx.Size( 245,115 ), style = wx.DEFAULT_DIALOG_STYLE )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		fgSizer8 = wx.FlexGridSizer( 2, 1, 0, 0 )
		fgSizer8.SetFlexibleDirection( wx.BOTH )
		fgSizer8.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_panel4 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		fgSizer9 = wx.FlexGridSizer( 2, 4, 0, 0 )
		fgSizer9.SetFlexibleDirection( wx.BOTH )
		fgSizer9.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText14 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Min", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText14.Wrap( -1 )
		fgSizer9.Add( self.m_staticText14, 0, wx.ALL, 5 )
		
		self.m_staticText15 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Max", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText15.Wrap( -1 )
		fgSizer9.Add( self.m_staticText15, 0, wx.ALL, 5 )
		
		self.m_staticText16 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Tau", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText16.Wrap( -1 )
		fgSizer9.Add( self.m_staticText16, 0, wx.ALL, 5 )
		
		self.m_staticText17 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"#", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText17.Wrap( -1 )
		fgSizer9.Add( self.m_staticText17, 0, wx.ALL, 5 )
		
		self.simLaserPowerMin_textCtrl = wx.TextCtrl( self.m_panel4, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 50,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer9.Add( self.simLaserPowerMin_textCtrl, 0, wx.ALL, 5 )
		
		self.simLaserPowerMax_textCtrl = wx.TextCtrl( self.m_panel4, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 50,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer9.Add( self.simLaserPowerMax_textCtrl, 0, wx.ALL, 5 )
		
		self.simLaserPowerTau_textCtrl = wx.TextCtrl( self.m_panel4, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 50,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer9.Add( self.simLaserPowerTau_textCtrl, 0, wx.ALL, 5 )
		
		self.simLaserPowerNumber_textCtrl = wx.TextCtrl( self.m_panel4, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 50,-1 ), 0 )
		fgSizer9.Add( self.simLaserPowerNumber_textCtrl, 0, wx.ALL, 5 )
		
		self.m_panel4.SetSizer( fgSizer9 )
		self.m_panel4.Layout()
		fgSizer9.Fit( self.m_panel4 )
		fgSizer8.Add( self.m_panel4, 1, wx.EXPAND, 5 )
		
		self.m_panel6 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		fgSizer10 = wx.FlexGridSizer( 1, 3, 0, 0 )
		fgSizer10.SetFlexibleDirection( wx.BOTH )
		fgSizer10.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText13 = wx.StaticText( self.m_panel6, wx.ID_ANY, u"values", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText13.Wrap( -1 )
		fgSizer10.Add( self.m_staticText13, 0, wx.ALIGN_CENTER_HORIZONTAL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		self.simLaserPowerValues_textCtrl = wx.TextCtrl( self.m_panel6, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 150,-1 ), 0 )
		fgSizer10.Add( self.simLaserPowerValues_textCtrl, 0, wx.ALL, 5 )
		
		self.simLaserPowerOK_button = wx.Button( self.m_panel6, wx.ID_ANY, u"OK", wx.DefaultPosition, wx.Size( 30,-1 ), 0 )
		fgSizer10.Add( self.simLaserPowerOK_button, 0, wx.ALL, 5 )
		
		self.m_panel6.SetSizer( fgSizer10 )
		self.m_panel6.Layout()
		fgSizer10.Fit( self.m_panel6 )
		fgSizer8.Add( self.m_panel6, 1, wx.EXPAND, 5 )
		
		self.SetSizer( fgSizer8 )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.simLaserPowerMin_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.onSimLaserPowerMinTextEnter )
		self.simLaserPowerMax_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.onSimLaserPowerMaxTextEnter )
		self.simLaserPowerTau_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.onSimLaserPowerTauTextEnter )
		self.simLaserPowerNumber_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.onSimLaserPowerNumberTextEnter )
		self.simLaserPowerOK_button.Bind( wx.EVT_BUTTON, self.onSimLaserPowerOKButtonClick )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onSimLaserPowerMinTextEnter( self, event ):
		event.Skip()
	
	def onSimLaserPowerMaxTextEnter( self, event ):
		event.Skip()
	
	def onSimLaserPowerTauTextEnter( self, event ):
		event.Skip()
	
	def onSimLaserPowerNumberTextEnter( self, event ):
		event.Skip()
	
	def onSimLaserPowerOKButtonClick( self, event ):
		event.Skip()
	

