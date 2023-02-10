# -*- coding: utf-8 -*- 

###########################################################################
## Python code generated with wxFormBuilder (version Sep  8 2010)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx

###########################################################################
## Class _MiserbOrientationControl
###########################################################################

class _MiserbOrientationControl ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = u"MISERB Orientation Control", pos = wx.DefaultPosition, size = wx.Size( 386,124 ), style = wx.DEFAULT_FRAME_STYLE|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		bSizer1 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_panel2 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		fgSizer2 = wx.FlexGridSizer( 3, 1, 0, 0 )
		fgSizer2.SetFlexibleDirection( wx.BOTH )
		fgSizer2.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		fgSizer5 = wx.FlexGridSizer( 1, 3, 0, 0 )
		fgSizer5.SetFlexibleDirection( wx.BOTH )
		fgSizer5.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText2 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"Ref. Position (µm):", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText2.Wrap( -1 )
		fgSizer5.Add( self.m_staticText2, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_refPos = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 183,-1 ), wx.TE_READONLY )
		self.tc_refPos.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_ACTIVEBORDER ) )
		
		fgSizer5.Add( self.tc_refPos, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.b_storeRef = wx.Button( self.m_panel2, wx.ID_ANY, u"Store Ref.", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer5.Add( self.b_storeRef, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		fgSizer2.Add( fgSizer5, 1, wx.EXPAND, 5 )
		
		fgSizer4 = wx.FlexGridSizer( 1, 6, 0, 0 )
		fgSizer4.SetFlexibleDirection( wx.BOTH )
		fgSizer4.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText3 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"dy (µm):", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText3.Wrap( -1 )
		fgSizer4.Add( self.m_staticText3, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_dy = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 50,-1 ), wx.TE_READONLY )
		self.tc_dy.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_ACTIVEBORDER ) )
		
		fgSizer4.Add( self.tc_dy, 0, wx.ALL, 5 )
		
		self.m_staticText4 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"dz left (µm):", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText4.Wrap( -1 )
		fgSizer4.Add( self.m_staticText4, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_dzLeft = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 50,-1 ), wx.TE_READONLY )
		self.tc_dzLeft.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_ACTIVEBORDER ) )
		
		fgSizer4.Add( self.tc_dzLeft, 0, wx.ALL, 5 )
		
		self.m_staticText5 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"dz right (µm):", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText5.Wrap( -1 )
		fgSizer4.Add( self.m_staticText5, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_dzRight = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 50,-1 ), wx.TE_READONLY )
		self.tc_dzRight.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_ACTIVEBORDER ) )
		
		fgSizer4.Add( self.tc_dzRight, 0, wx.ALL, 5 )
		
		fgSizer2.Add( fgSizer4, 1, wx.EXPAND, 5 )
		
		fgSizer6 = wx.FlexGridSizer( 1, 3, 0, 0 )
		fgSizer6.SetFlexibleDirection( wx.BOTH )
		fgSizer6.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.t_state = wx.StaticText( self.m_panel2, wx.ID_ANY, u"Tracking NOT active", wx.DefaultPosition, wx.Size( 198,-1 ), wx.ALIGN_CENTRE|wx.ST_NO_AUTORESIZE )
		self.t_state.Wrap( -1 )
		fgSizer6.Add( self.t_state, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.b_start = wx.Button( self.m_panel2, wx.ID_ANY, u"Start", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer6.Add( self.b_start, 0, wx.ALL, 5 )
		
		self.b_stop = wx.Button( self.m_panel2, wx.ID_ANY, u"Stop", wx.Point( -1,-1 ), wx.DefaultSize, 0 )
		fgSizer6.Add( self.b_stop, 0, wx.ALIGN_RIGHT|wx.ALL|wx.RIGHT, 5 )
		
		fgSizer2.Add( fgSizer6, 1, wx.EXPAND|wx.ALIGN_RIGHT, 5 )
		
		self.m_panel2.SetSizer( fgSizer2 )
		self.m_panel2.Layout()
		fgSizer2.Fit( self.m_panel2 )
		bSizer1.Add( self.m_panel2, 1, wx.EXPAND |wx.ALL, 0 )
		
		self.SetSizer( bSizer1 )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.b_storeRef.Bind( wx.EVT_BUTTON, self.onStoreRef )
		self.b_start.Bind( wx.EVT_BUTTON, self.onStart )
		self.b_stop.Bind( wx.EVT_BUTTON, self.onStop )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onStoreRef( self, event ):
		event.Skip()
	
	def onStart( self, event ):
		event.Skip()
	
	def onStop( self, event ):
		event.Skip()
	

