###########################################################################
## Python code generated with wxFormBuilder (version Jun 11 2009)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx

###########################################################################
## Class _ScriptExecutionWindow
###########################################################################

class _ScriptExecutionWindow ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__  ( self, parent, id = wx.ID_ANY, title = u"Scripts", pos = wx.DefaultPosition, size = wx.Size( 150,200 ), style = wx.CAPTION|wx.MINIMIZE_BOX|wx.SYSTEM_MENU|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		bSizer4 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_panel1 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.Size( 200,-1 ), wx.TAB_TRAVERSAL )
		bSizer3 = wx.BoxSizer( wx.VERTICAL )
		
		self.button0 = wx.Button( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 120,-1 ), 0 )
		bSizer3.Add( self.button0, 0, wx.ALL|wx.ALIGN_CENTER_HORIZONTAL, 5 )
		
		self.button1 = wx.Button( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 120,-1 ), 0 )
		bSizer3.Add( self.button1, 0, wx.ALL|wx.ALIGN_CENTER_HORIZONTAL, 5 )
		
		self.button2 = wx.Button( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 120,-1 ), 0 )
		bSizer3.Add( self.button2, 0, wx.ALL|wx.ALIGN_CENTER_HORIZONTAL, 5 )
		
		self.button3 = wx.Button( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 120,-1 ), 0 )
		bSizer3.Add( self.button3, 0, wx.ALL|wx.ALIGN_CENTER_HORIZONTAL, 5 )
		
		self.button4 = wx.Button( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 120,-1 ), 0 )
		bSizer3.Add( self.button4, 0, wx.ALL|wx.ALIGN_CENTER_HORIZONTAL, 5 )
		
		self.m_panel1.SetSizer( bSizer3 )
		self.m_panel1.Layout()
		bSizer4.Add( self.m_panel1, 1, wx.ALL|wx.EXPAND, 0 )
		
		self.SetSizer( bSizer4 )
		self.Layout()
		
		# Connect Events
		self.button0.Bind( wx.EVT_BUTTON, self.onButton )
		self.button0.Bind( wx.EVT_MIDDLE_DOWN, self.onEdit )
		self.button1.Bind( wx.EVT_BUTTON, self.onButton )
		self.button1.Bind( wx.EVT_MIDDLE_DOWN, self.onEdit )
		self.button2.Bind( wx.EVT_BUTTON, self.onButton )
		self.button2.Bind( wx.EVT_MIDDLE_DOWN, self.onEdit )
		self.button3.Bind( wx.EVT_BUTTON, self.onButton )
		self.button3.Bind( wx.EVT_MIDDLE_DOWN, self.onEdit )
		self.button4.Bind( wx.EVT_BUTTON, self.onButton )
		self.button4.Bind( wx.EVT_MIDDLE_DOWN, self.onEdit )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onButton( self, event ):
		event.Skip()
	
	def onEdit( self, event ):
		event.Skip()
	
	
	
	
	
	
	
	
	

