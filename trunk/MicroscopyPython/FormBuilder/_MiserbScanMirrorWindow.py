# -*- coding: utf-8 -*- 

###########################################################################
## Python code generated with wxFormBuilder (version Sep  8 2010)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx

###########################################################################
## Class _MiserbScanMirrorWindow
###########################################################################

class _MiserbScanMirrorWindow ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = wx.EmptyString, pos = wx.DefaultPosition, size = wx.Size( 468,147 ), style = wx.CAPTION|wx.MINIMIZE_BOX|wx.SYSTEM_MENU|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		bSizer2 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_panel2 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		gSizer1 = wx.GridSizer( 2, 4, 0, 0 )
		
		self.m_staticText1 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"Scan Frequency (Hz)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText1.Wrap( -1 )
		gSizer1.Add( self.m_staticText1, 0, wx.ALIGN_CENTER_VERTICAL|wx.SHAPED, 0 )
		
		self.tc_frequency = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer1.Add( self.tc_frequency, 0, wx.ALIGN_CENTER_HORIZONTAL|wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		
		gSizer1.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		gSizer1.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText2 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"Start x/y (µm)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText2.Wrap( -1 )
		gSizer1.Add( self.m_staticText2, 0, wx.ALIGN_CENTER_VERTICAL|wx.SHAPED, 0 )
		
		gSizer2 = wx.GridSizer( 1, 2, 0, 0 )
		
		self.tc_startPoint_x = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 50,-1 ), wx.TE_PROCESS_ENTER )
		gSizer2.Add( self.tc_startPoint_x, 0, wx.ALL, 6 )
		
		self.tc_startPoint_y = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 50,-1 ), wx.TE_PROCESS_ENTER )
		self.tc_startPoint_y.Enable( False )
		
		gSizer2.Add( self.tc_startPoint_y, 0, wx.ALL, 6 )
		
		gSizer1.Add( gSizer2, 0, wx.EXPAND, 0 )
		
		self.m_staticText3 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"End x/y (µm)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText3.Wrap( -1 )
		gSizer1.Add( self.m_staticText3, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.SHAPED, 0 )
		
		gSizer3 = wx.GridSizer( 2, 2, 0, 0 )
		
		self.tc_endPoint_x = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 50,-1 ), wx.TE_PROCESS_ENTER )
		gSizer3.Add( self.tc_endPoint_x, 0, wx.ALL, 6 )
		
		self.tc_endPoint_y = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 50,-1 ), wx.TE_PROCESS_ENTER )
		self.tc_endPoint_y.Enable( False )
		
		gSizer3.Add( self.tc_endPoint_y, 0, wx.ALL, 6 )
		
		gSizer1.Add( gSizer3, 1, wx.EXPAND, 5 )
		
		self.bt_start = wx.Button( self.m_panel2, wx.ID_ANY, u"start", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer1.Add( self.bt_start, 0, wx.ALL, 5 )
		
		self.tc_stop = wx.Button( self.m_panel2, wx.ID_ANY, u"stop", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer1.Add( self.tc_stop, 0, wx.ALL, 5 )
		
		self.bt_takeStartPoint = wx.Button( self.m_panel2, wx.ID_ANY, u"take startPoint", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer1.Add( self.bt_takeStartPoint, 0, wx.ALL, 5 )
		
		self.bt_takeEndPoint = wx.Button( self.m_panel2, wx.ID_ANY, u"take endPoint", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer1.Add( self.bt_takeEndPoint, 0, wx.ALL, 5 )
		
		self.m_panel2.SetSizer( gSizer1 )
		self.m_panel2.Layout()
		gSizer1.Fit( self.m_panel2 )
		bSizer2.Add( self.m_panel2, 1, wx.EXPAND |wx.ALL, 0 )
		
		self.SetSizer( bSizer2 )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.tc_frequency.Bind( wx.EVT_KILL_FOCUS, self.onScanFrequency )
		self.tc_frequency.Bind( wx.EVT_TEXT_ENTER, self.onScanFrequency )
		self.tc_startPoint_x.Bind( wx.EVT_KILL_FOCUS, self.onStartPoint_x )
		self.tc_startPoint_x.Bind( wx.EVT_TEXT_ENTER, self.onStartPoint_x )
		self.tc_startPoint_y.Bind( wx.EVT_KILL_FOCUS, self.onStartPoint_y )
		self.tc_startPoint_y.Bind( wx.EVT_TEXT_ENTER, self.onStartPoint_y )
		self.tc_endPoint_x.Bind( wx.EVT_KILL_FOCUS, self.onEndPoint_x )
		self.tc_endPoint_x.Bind( wx.EVT_TEXT_ENTER, self.onEndPoint_x )
		self.tc_endPoint_y.Bind( wx.EVT_KILL_FOCUS, self.onEndPoint_y )
		self.tc_endPoint_y.Bind( wx.EVT_TEXT_ENTER, self.onEndPoint_y )
		self.bt_start.Bind( wx.EVT_BUTTON, self.onStart )
		self.tc_stop.Bind( wx.EVT_BUTTON, self.onStop )
		self.bt_takeStartPoint.Bind( wx.EVT_BUTTON, self.onTakeStartPoint )
		self.bt_takeEndPoint.Bind( wx.EVT_BUTTON, self.onTakeEndPoint )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onScanFrequency( self, event ):
		event.Skip()
	
	
	def onStartPoint_x( self, event ):
		event.Skip()
	
	
	def onStartPoint_y( self, event ):
		event.Skip()
	
	
	def onEndPoint_x( self, event ):
		event.Skip()
	
	
	def onEndPoint_y( self, event ):
		event.Skip()
	
	
	def onStart( self, event ):
		event.Skip()
	
	def onStop( self, event ):
		event.Skip()
	
	def onTakeStartPoint( self, event ):
		event.Skip()
	
	def onTakeEndPoint( self, event ):
		event.Skip()
	

