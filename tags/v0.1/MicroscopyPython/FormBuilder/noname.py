# -*- coding: utf-8 -*- 

###########################################################################
## Python code generated with wxFormBuilder (version May  4 2010)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx

###########################################################################
## Class MyFrame3
###########################################################################

class MyFrame3 ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = wx.EmptyString, pos = wx.DefaultPosition, size = wx.Size( 468,147 ), style = wx.DEFAULT_FRAME_STYLE|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		bSizer2 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_panel2 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		gSizer1 = wx.GridSizer( 2, 4, 0, 0 )
		
		self.m_staticText1 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"scan-frequency", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText1.Wrap( -1 )
		gSizer1.Add( self.m_staticText1, 0, wx.ALL, 5 )
		
		self.tc_frequency = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer1.Add( self.tc_frequency, 0, wx.ALL, 5 )
		
		
		gSizer1.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		gSizer1.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText2 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"startPoint", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText2.Wrap( -1 )
		gSizer1.Add( self.m_staticText2, 0, wx.ALL, 5 )
		
		self.tc_startPoint = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer1.Add( self.tc_startPoint, 0, wx.ALL, 5 )
		
		self.m_staticText3 = wx.StaticText( self.m_panel2, wx.ID_ANY, u"endPoint", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText3.Wrap( -1 )
		gSizer1.Add( self.m_staticText3, 0, wx.ALL, 5 )
		
		self.tc_endPoint = wx.TextCtrl( self.m_panel2, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer1.Add( self.tc_endPoint, 0, wx.ALL, 5 )
		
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
	
	def __del__( self ):
		pass
	

