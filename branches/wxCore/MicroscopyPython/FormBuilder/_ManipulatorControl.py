###########################################################################
## Python code generated with wxFormBuilder (version Jun 11 2009)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx

###########################################################################
## Class _ManipulatorControl
###########################################################################

class _ManipulatorControl ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__  ( self, parent, id = wx.ID_ANY, title = u"Manipulator", pos = wx.DefaultPosition, size = wx.Size( 342,300 ), style = wx.DEFAULT_FRAME_STYLE|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		self.statusBar = self.CreateStatusBar( 1, wx.ST_SIZEGRIP, wx.ID_ANY )
		bSizer1 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_notebook1 = wx.Notebook( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, 0 )
		self.Interaction = wx.Panel( self.m_notebook1, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		bSizer2 = wx.BoxSizer( wx.VERTICAL )
		
		self.moveMirrorsWithLeftDragCheckBox = wx.CheckBox( self.Interaction, wx.ID_ANY, u"Move mirrors with left drag", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer2.Add( self.moveMirrorsWithLeftDragCheckBox, 0, wx.ALL, 5 )
		
		self.generateHologramWithMiddleClickCheckBox = wx.CheckBox( self.Interaction, wx.ID_ANY, u"Generate Hologram with middle click", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer2.Add( self.generateHologramWithMiddleClickCheckBox, 0, wx.ALL, 5 )
		
		self.Interaction.SetSizer( bSizer2 )
		self.Interaction.Layout()
		bSizer2.Fit( self.Interaction )
		self.m_notebook1.AddPage( self.Interaction, u"Interaction", False )
		self.DoubleTrap = wx.Panel( self.m_notebook1, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		bSizer4 = wx.BoxSizer( wx.VERTICAL )
		
		sbSizer1 = wx.StaticBoxSizer( wx.StaticBox( self.DoubleTrap, wx.ID_ANY, u"Parameter" ), wx.VERTICAL )
		
		gSizer1 = wx.GridSizer( 6, 2, 0, 0 )
		
		self.m_staticText1 = wx.StaticText( self.DoubleTrap, wx.ID_ANY, u"Center (um)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText1.Wrap( -1 )
		gSizer1.Add( self.m_staticText1, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		bSizer6 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.center_textCtrl0 = wx.TextCtrl( self.DoubleTrap, wx.ID_ANY, u"0.0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		bSizer6.Add( self.center_textCtrl0, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		self.center_textCtrl1 = wx.TextCtrl( self.DoubleTrap, wx.ID_ANY, u"0.0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		bSizer6.Add( self.center_textCtrl1, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		self.center_textCtrl2 = wx.TextCtrl( self.DoubleTrap, wx.ID_ANY, u"0.0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		bSizer6.Add( self.center_textCtrl2, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		gSizer1.Add( bSizer6, 1, wx.EXPAND, 5 )
		
		self.m_staticText3 = wx.StaticText( self.DoubleTrap, wx.ID_ANY, u"Radius (um)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText3.Wrap( -1 )
		gSizer1.Add( self.m_staticText3, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.radius_textCtrl = wx.TextCtrl( self.DoubleTrap, wx.ID_ANY, u"10", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer1.Add( self.radius_textCtrl, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		self.m_staticText4 = wx.StaticText( self.DoubleTrap, wx.ID_ANY, u"Steps / 180 deg", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText4.Wrap( -1 )
		gSizer1.Add( self.m_staticText4, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		self.steps_textCtrl = wx.TextCtrl( self.DoubleTrap, wx.ID_ANY, u"1", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer1.Add( self.steps_textCtrl, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		self.m_staticText5 = wx.StaticText( self.DoubleTrap, wx.ID_ANY, u"Normal plane", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText5.Wrap( -1 )
		gSizer1.Add( self.m_staticText5, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		bSizer7 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.plane_normal_textCtrl0 = wx.TextCtrl( self.DoubleTrap, wx.ID_ANY, u"1.0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		bSizer7.Add( self.plane_normal_textCtrl0, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		self.plane_normal_textCtrl1 = wx.TextCtrl( self.DoubleTrap, wx.ID_ANY, u"0.0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		bSizer7.Add( self.plane_normal_textCtrl1, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		self.plane_normal_textCtrl2 = wx.TextCtrl( self.DoubleTrap, wx.ID_ANY, u"0.0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		bSizer7.Add( self.plane_normal_textCtrl2, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		gSizer1.Add( bSizer7, 1, wx.EXPAND, 5 )
		
		self.m_staticText6 = wx.StaticText( self.DoubleTrap, wx.ID_ANY, u"Scaling", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText6.Wrap( -1 )
		gSizer1.Add( self.m_staticText6, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		bSizer8 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.scaling_textCtrl0 = wx.TextCtrl( self.DoubleTrap, wx.ID_ANY, u"1.0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		bSizer8.Add( self.scaling_textCtrl0, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		self.scaling_textCtrl1 = wx.TextCtrl( self.DoubleTrap, wx.ID_ANY, u"1.0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		bSizer8.Add( self.scaling_textCtrl1, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		self.scaling_textCtrl2 = wx.TextCtrl( self.DoubleTrap, wx.ID_ANY, u"1.0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		bSizer8.Add( self.scaling_textCtrl2, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		gSizer1.Add( bSizer8, 1, wx.EXPAND, 5 )
		
		self.m_staticText7 = wx.StaticText( self.DoubleTrap, wx.ID_ANY, u"Time per hologram (s)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText7.Wrap( -1 )
		gSizer1.Add( self.m_staticText7, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		self.waitFor_textCtrl = wx.TextCtrl( self.DoubleTrap, wx.ID_ANY, u"0.2", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer1.Add( self.waitFor_textCtrl, 0, wx.ALL, 5 )
		
		sbSizer1.Add( gSizer1, 1, 0, 5 )
		
		bSizer4.Add( sbSizer1, 1, wx.EXPAND, 5 )
		
		self.DoubleTrap.SetSizer( bSizer4 )
		self.DoubleTrap.Layout()
		bSizer4.Fit( self.DoubleTrap )
		self.m_notebook1.AddPage( self.DoubleTrap, u"DoubleTrap", True )
		
		bSizer1.Add( self.m_notebook1, 1, wx.EXPAND, 5 )
		
		self.SetSizer( bSizer1 )
		self.Layout()
		
		# Connect Events
		self.moveMirrorsWithLeftDragCheckBox.Bind( wx.EVT_CHECKBOX, self.OnMoveMirrorsWithLeftDrag )
		self.generateHologramWithMiddleClickCheckBox.Bind( wx.EVT_CHECKBOX, self.OnGenerateHologramWithMiddleClick )
		self.center_textCtrl0.Bind( wx.EVT_TEXT_ENTER, self.OnGenerateDoubleTrap )
		self.center_textCtrl1.Bind( wx.EVT_TEXT_ENTER, self.OnGenerateDoubleTrap )
		self.center_textCtrl2.Bind( wx.EVT_TEXT_ENTER, self.OnGenerateDoubleTrap )
		self.radius_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.OnGenerateDoubleTrap )
		self.steps_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.OnGenerateDoubleTrap )
		self.plane_normal_textCtrl0.Bind( wx.EVT_TEXT_ENTER, self.OnGenerateDoubleTrap )
		self.plane_normal_textCtrl1.Bind( wx.EVT_TEXT_ENTER, self.OnGenerateDoubleTrap )
		self.plane_normal_textCtrl2.Bind( wx.EVT_TEXT_ENTER, self.OnGenerateDoubleTrap )
		self.scaling_textCtrl0.Bind( wx.EVT_TEXT_ENTER, self.OnGenerateDoubleTrap )
		self.scaling_textCtrl1.Bind( wx.EVT_TEXT_ENTER, self.OnGenerateDoubleTrap )
		self.scaling_textCtrl2.Bind( wx.EVT_TEXT_ENTER, self.OnGenerateDoubleTrap )
		self.waitFor_textCtrl.Bind( wx.EVT_TEXT_ENTER, self.OnGenerateDoubleTrap )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def OnMoveMirrorsWithLeftDrag( self, event ):
		event.Skip()
	
	def OnGenerateHologramWithMiddleClick( self, event ):
		event.Skip()
	
	def OnGenerateDoubleTrap( self, event ):
		event.Skip()
	
	
	
	
	
	
	
	
	
	
	
	

