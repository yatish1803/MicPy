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
## Class _TrapControl
###########################################################################

class _TrapControl ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = u"NIDAQmxPositioner - Trap control", pos = wx.DefaultPosition, size = wx.Size( 569,516 ), style = wx.DEFAULT_FRAME_STYLE|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.Size( -1,-1 ), wx.Size( -1,-1 ) )
		
		bSizer3 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer28 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_panel5 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		bSizer75 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer17 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer25 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_toggleBtn1 = wx.ToggleButton( self.m_panel5, wx.ID_ANY, u"Start", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer25.Add( self.m_toggleBtn1, 0, wx.ALL, 5 )
		
		
		bSizer17.Add( bSizer25, 0, 0, 5 )
		
		bSizer82 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_button29 = wx.Button( self.m_panel5, wx.ID_ANY, u"Update", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer82.Add( self.m_button29, 0, wx.ALL, 5 )
		
		
		bSizer17.Add( bSizer82, 0, wx.EXPAND, 5 )
		
		bSizer83 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_checkBox4 = wx.CheckBox( self.m_panel5, wx.ID_ANY, u"Live update", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer83.Add( self.m_checkBox4, 0, wx.TOP, 5 )
		
		
		bSizer17.Add( bSizer83, 1, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		
		bSizer75.Add( bSizer17, 0, 0, 5 )
		
		bSizer81 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer27 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_checkBox2 = wx.CheckBox( self.m_panel5, wx.ID_ANY, u"Show trap markers", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer27.Add( self.m_checkBox2, 1, wx.ALL, 5 )
		
		
		bSizer81.Add( bSizer27, 0, wx.EXPAND, 5 )
		
		bSizer26 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_checkBox1 = wx.CheckBox( self.m_panel5, wx.ID_ANY, u"Show output windows", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer26.Add( self.m_checkBox1, 1, wx.ALL, 5 )
		
		
		bSizer81.Add( bSizer26, 0, wx.EXPAND, 5 )
		
		bSizer73 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_checkBox3 = wx.CheckBox( self.m_panel5, wx.ID_ANY, u"Show settings", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer73.Add( self.m_checkBox3, 1, wx.ALL, 5 )
		
		
		bSizer81.Add( bSizer73, 0, wx.EXPAND, 5 )
		
		bSizer831 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_checkBox7 = wx.CheckBox( self.m_panel5, wx.ID_ANY, u"Show tools", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer831.Add( self.m_checkBox7, 0, wx.ALL, 5 )
		
		
		bSizer81.Add( bSizer831, 1, wx.EXPAND, 5 )
		
		
		bSizer75.Add( bSizer81, 0, 0, 5 )
		
		
		self.m_panel5.SetSizer( bSizer75 )
		self.m_panel5.Layout()
		bSizer75.Fit( self.m_panel5 )
		bSizer28.Add( self.m_panel5, 1, wx.EXPAND, 5 )
		
		bSizer24 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_notebook2 = wx.Notebook( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_panel3 = wx.Panel( self.m_notebook2, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		bSizer32 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer33 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer37 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_radioBtn1 = wx.RadioButton( self.m_panel3, wx.ID_ANY, u"Time multiplexing", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer37.Add( self.m_radioBtn1, 0, wx.ALL, 5 )
		
		
		bSizer33.Add( bSizer37, 0, 0, 5 )
		
		bSizer39 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_radioBtn2 = wx.RadioButton( self.m_panel3, wx.ID_ANY, u"Trap multiplexing", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer39.Add( self.m_radioBtn2, 0, wx.ALL, 5 )
		
		
		bSizer33.Add( bSizer39, 0, 0, 5 )
		
		
		bSizer32.Add( bSizer33, 0, wx.SHAPED, 5 )
		
		self.m_scrolledWindow2 = wx.ScrolledWindow( self.m_panel3, wx.ID_ANY, wx.DefaultPosition, wx.Size( -1,-1 ), wx.ALWAYS_SHOW_SB|wx.VSCROLL )
		self.m_scrolledWindow2.SetScrollRate( 5, 5 )
		self.m_scrolledWindow2.SetMaxSize( wx.Size( -1,100 ) )
		
		bSizer74 = wx.BoxSizer( wx.VERTICAL )
		
		sbSizer3 = wx.StaticBoxSizer( wx.StaticBox( self.m_scrolledWindow2, wx.ID_ANY, u"Trap 0" ), wx.HORIZONTAL )
		
		bSizer40 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer44 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_radioBtn3 = wx.RadioButton( self.m_scrolledWindow2, wx.ID_ANY, u"Live trap", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer44.Add( self.m_radioBtn3, 0, wx.ALL, 5 )
		
		
		bSizer40.Add( bSizer44, 0, 0, 0 )
		
		bSizer45 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer46 = wx.BoxSizer( wx.VERTICAL )
		
		
		bSizer45.Add( bSizer46, 1, wx.EXPAND, 0 )
		
		bSizer47 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_button24 = wx.Button( self.m_scrolledWindow2, wx.ID_ANY, u"Down", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer47.Add( self.m_button24, 0, wx.ALL, 0 )
		
		
		bSizer45.Add( bSizer47, 1, wx.EXPAND, 0 )
		
		
		bSizer40.Add( bSizer45, 0, 0, 5 )
		
		
		sbSizer3.Add( bSizer40, 0, wx.ALIGN_BOTTOM, 5 )
		
		bSizer41 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer48 = wx.BoxSizer( wx.VERTICAL )
		
		m_choice1Choices = [ u"Point Trap", u"Line Trap" ]
		self.m_choice1 = wx.Choice( self.m_scrolledWindow2, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, m_choice1Choices, 0 )
		self.m_choice1.SetSelection( 0 )
		bSizer48.Add( self.m_choice1, 0, wx.ALL|wx.EXPAND, 5 )
		
		
		bSizer41.Add( bSizer48, 1, wx.EXPAND, 5 )
		
		bSizer49 = wx.BoxSizer( wx.VERTICAL )
		
		m_choice2Choices = [ u"Galvo - x, y", u"AOD - x, y", u"AOD - Int" ]
		self.m_choice2 = wx.Choice( self.m_scrolledWindow2, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, m_choice2Choices, 0 )
		self.m_choice2.SetSelection( 0 )
		bSizer49.Add( self.m_choice2, 0, wx.ALL|wx.EXPAND, 5 )
		
		
		bSizer41.Add( bSizer49, 1, wx.EXPAND, 5 )
		
		
		sbSizer3.Add( bSizer41, 0, 0, 5 )
		
		bSizer42 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer50 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_staticText12 = wx.StaticText( self.m_scrolledWindow2, wx.ID_ANY, u"Center:\nStayTime:\nLaser power:\nLaser power shape:", wx.DefaultPosition, wx.Size( 120,-1 ), 0 )
		self.m_staticText12.Wrap( -1 )
		bSizer50.Add( self.m_staticText12, 1, wx.ALL, 5 )
		
		
		bSizer42.Add( bSizer50, 0, 0, 5 )
		
		bSizer51 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_staticText13 = wx.StaticText( self.m_scrolledWindow2, wx.ID_ANY, u"(0, 0, 0) µm\n20 µs\n100mW\nconst.", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText13.Wrap( -1 )
		bSizer51.Add( self.m_staticText13, 0, wx.ALL, 5 )
		
		
		bSizer42.Add( bSizer51, 0, wx.EXPAND, 5 )
		
		
		sbSizer3.Add( bSizer42, 0, 0, 5 )
		
		
		bSizer74.Add( sbSizer3, 1, wx.EXPAND, 5 )
		
		sbSizer4 = wx.StaticBoxSizer( wx.StaticBox( self.m_scrolledWindow2, wx.ID_ANY, u"Trap 1" ), wx.HORIZONTAL )
		
		bSizer52 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer55 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer84 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_radioBtn4 = wx.RadioButton( self.m_scrolledWindow2, wx.ID_ANY, u"Live trap", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer84.Add( self.m_radioBtn4, 0, wx.ALL|wx.ALIGN_CENTER_HORIZONTAL, 5 )
		
		
		bSizer55.Add( bSizer84, 1, wx.EXPAND, 5 )
		
		bSizer85 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_button30 = wx.Button( self.m_scrolledWindow2, wx.ID_ANY, u"Delete", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer85.Add( self.m_button30, 0, 0, 5 )
		
		
		bSizer55.Add( bSizer85, 1, wx.EXPAND, 5 )
		
		
		bSizer52.Add( bSizer55, 0, wx.ALIGN_TOP, 5 )
		
		bSizer56 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer57 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_button25 = wx.Button( self.m_scrolledWindow2, wx.ID_ANY, u"Up", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_button25.Enable( False )
		
		bSizer57.Add( self.m_button25, 1, wx.ALL|wx.EXPAND, 0 )
		
		
		bSizer56.Add( bSizer57, 0, 0, 5 )
		
		bSizer58 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_button26 = wx.Button( self.m_scrolledWindow2, wx.ID_ANY, u"Down", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer58.Add( self.m_button26, 1, wx.ALL|wx.EXPAND, 0 )
		
		
		bSizer56.Add( bSizer58, 0, 0, 5 )
		
		
		bSizer52.Add( bSizer56, 0, wx.ALIGN_BOTTOM, 5 )
		
		
		sbSizer4.Add( bSizer52, 0, wx.ALIGN_BOTTOM, 5 )
		
		bSizer53 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer59 = wx.BoxSizer( wx.VERTICAL )
		
		m_choice3Choices = [ u"Point Trap", u"Line Trap" ]
		self.m_choice3 = wx.Choice( self.m_scrolledWindow2, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, m_choice3Choices, 0 )
		self.m_choice3.SetSelection( 1 )
		bSizer59.Add( self.m_choice3, 0, wx.EXPAND|wx.BOTTOM|wx.RIGHT|wx.LEFT, 5 )
		
		
		bSizer53.Add( bSizer59, 1, wx.EXPAND, 5 )
		
		bSizer60 = wx.BoxSizer( wx.VERTICAL )
		
		m_choice4Choices = [ u"Galvo - x, y", u"AOD - x, y", u"AOD - Int" ]
		self.m_choice4 = wx.Choice( self.m_scrolledWindow2, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, m_choice4Choices, 0 )
		self.m_choice4.SetSelection( 1 )
		bSizer60.Add( self.m_choice4, 0, wx.EXPAND|wx.RIGHT|wx.LEFT, 5 )
		
		
		bSizer53.Add( bSizer60, 1, wx.EXPAND, 5 )
		
		
		sbSizer4.Add( bSizer53, 0, 0, 5 )
		
		bSizer54 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer61 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_staticText14 = wx.StaticText( self.m_scrolledWindow2, wx.ID_ANY, u"Center:\nStayTime:\nLaser power:\nLaser power shape:\nCenter:\nStayTime:\nLaser power:\nLaser power shape:", wx.DefaultPosition, wx.Size( 120,-1 ), 0 )
		self.m_staticText14.Wrap( -1 )
		bSizer61.Add( self.m_staticText14, 1, wx.RIGHT|wx.LEFT, 5 )
		
		
		bSizer54.Add( bSizer61, 1, 0, 5 )
		
		bSizer62 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_staticText15 = wx.StaticText( self.m_scrolledWindow2, wx.ID_ANY, u"(0, 0, 0) µm\n20 µs\n100mW\nconst.", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText15.Wrap( -1 )
		bSizer62.Add( self.m_staticText15, 0, wx.ALL, 5 )
		
		
		bSizer54.Add( bSizer62, 0, wx.EXPAND, 5 )
		
		
		sbSizer4.Add( bSizer54, 0, 0, 5 )
		
		
		bSizer74.Add( sbSizer4, 0, 0, 5 )
		
		
		self.m_scrolledWindow2.SetSizer( bSizer74 )
		self.m_scrolledWindow2.Layout()
		bSizer74.Fit( self.m_scrolledWindow2 )
		bSizer32.Add( self.m_scrolledWindow2, 0, wx.ALL|wx.EXPAND, 5 )
		
		sbSizer5 = wx.StaticBoxSizer( wx.StaticBox( self.m_panel3, wx.ID_ANY, u"Trap 2" ), wx.HORIZONTAL )
		
		bSizer63 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer65 = wx.BoxSizer( wx.VERTICAL )
		
		m_choice5Choices = [ u"New trap..." ]
		self.m_choice5 = wx.Choice( self.m_panel3, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, m_choice5Choices, 0 )
		self.m_choice5.SetSelection( 0 )
		bSizer65.Add( self.m_choice5, 0, wx.ALL, 5 )
		
		
		bSizer63.Add( bSizer65, 0, 0, 5 )
		
		bSizer66 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer67 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_radioBtn5 = wx.RadioButton( self.m_panel3, wx.ID_ANY, u"By click", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer67.Add( self.m_radioBtn5, 0, wx.ALL, 5 )
		
		
		bSizer66.Add( bSizer67, 0, 0, 5 )
		
		bSizer68 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_radioBtn6 = wx.RadioButton( self.m_panel3, wx.ID_ANY, u"By parameters", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer68.Add( self.m_radioBtn6, 0, wx.ALL, 5 )
		
		
		bSizer66.Add( bSizer68, 0, 0, 5 )
		
		
		bSizer63.Add( bSizer66, 0, 0, 5 )
		
		
		sbSizer5.Add( bSizer63, 0, 0, 5 )
		
		bSizer64 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer69 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_textCtrl11 = wx.TextCtrl( self.m_panel3, wx.ID_ANY, u"Enter path here...", wx.DefaultPosition, wx.Size( 205,-1 ), 0 )
		bSizer69.Add( self.m_textCtrl11, 0, wx.ALL, 0 )
		
		
		bSizer64.Add( bSizer69, 1, wx.EXPAND, 5 )
		
		bSizer70 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer71 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_button27 = wx.Button( self.m_panel3, wx.ID_ANY, u"Load", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer71.Add( self.m_button27, 0, wx.ALL, 0 )
		
		
		bSizer70.Add( bSizer71, 1, 0, 5 )
		
		bSizer72 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_button28 = wx.Button( self.m_panel3, wx.ID_ANY, u"Save", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer72.Add( self.m_button28, 0, wx.ALL, 0 )
		
		
		bSizer70.Add( bSizer72, 1, 0, 5 )
		
		
		bSizer64.Add( bSizer70, 0, 0, 5 )
		
		
		sbSizer5.Add( bSizer64, 1, wx.EXPAND, 5 )
		
		
		bSizer32.Add( sbSizer5, 0, wx.EXPAND, 5 )
		
		
		self.m_panel3.SetSizer( bSizer32 )
		self.m_panel3.Layout()
		bSizer32.Fit( self.m_panel3 )
		self.m_notebook2.AddPage( self.m_panel3, u"Set 1", True )
		self.m_panel4 = wx.Panel( self.m_notebook2, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		self.m_notebook2.AddPage( self.m_panel4, u"Set 2", False )
		
		bSizer24.Add( self.m_notebook2, 0, wx.ALL, 0 )
		
		
		bSizer28.Add( bSizer24, 0, 0, 5 )
		
		
		bSizer3.Add( bSizer28, 0, 0, 5 )
		
		
		self.SetSizer( bSizer3 )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.m_notebook2.Bind( wx.EVT_NOTEBOOK_PAGE_CHANGED, self.onNotebookChanged )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onNotebookChanged( self, event ):
		event.Skip()
	

###########################################################################
## Class _Settings
###########################################################################

class _Settings ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = u"NIDAQmxPositioner - Settings", pos = wx.DefaultPosition, size = wx.Size( 488,500 ), style = wx.DEFAULT_FRAME_STYLE|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		bSizer96 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_panel7 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		bSizer93 = wx.BoxSizer( wx.VERTICAL )
		
		sbSizer6 = wx.StaticBoxSizer( wx.StaticBox( self.m_panel7, wx.ID_ANY, u"Parameters" ), wx.VERTICAL )
		
		bSizer90 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer87 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_button10 = wx.Button( self.m_panel7, wx.ID_ANY, u"Zero center", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer87.Add( self.m_button10, 0, 0, 5 )
		
		
		bSizer90.Add( bSizer87, 0, wx.ALIGN_LEFT, 5 )
		
		bSizer88 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_panel6 = wx.Panel( self.m_panel7, wx.ID_ANY, wx.DefaultPosition, wx.Size( 80,-1 ), wx.TAB_TRAVERSAL )
		bSizer88.Add( self.m_panel6, 0, 0, 5 )
		
		
		bSizer90.Add( bSizer88, 0, 0, 5 )
		
		bSizer86 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_staticText381 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"Step size [nm]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText381.Wrap( -1 )
		bSizer86.Add( self.m_staticText381, 0, wx.RIGHT, 5 )
		
		
		bSizer90.Add( bSizer86, 0, wx.TOP, 3 )
		
		bSizer85 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_textCtrl20 = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"50", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		bSizer85.Add( self.m_textCtrl20, 0, wx.RIGHT, 5 )
		
		
		bSizer90.Add( bSizer85, 0, 0, 5 )
		
		bSizer101 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_staticText16 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"Mouse wheel step size [°]", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText16.Wrap( -1 )
		bSizer101.Add( self.m_staticText16, 0, wx.RIGHT, 5 )
		
		
		bSizer90.Add( bSizer101, 0, wx.TOP, 3 )
		
		bSizer100 = wx.BoxSizer( wx.VERTICAL )
		
		self.textCtrl_MouseWheelStepSize = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"1", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		bSizer100.Add( self.textCtrl_MouseWheelStepSize, 0, 0, 2 )
		
		
		bSizer90.Add( bSizer100, 0, 0, 5 )
		
		
		sbSizer6.Add( bSizer90, 0, wx.ALIGN_RIGHT, 5 )
		
		bSizer91 = wx.BoxSizer( wx.VERTICAL )
		
		sbSizer9 = wx.StaticBoxSizer( wx.StaticBox( self.m_panel7, wx.ID_ANY, wx.EmptyString ), wx.HORIZONTAL )
		
		bSizer102 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer105 = wx.BoxSizer( wx.VERTICAL )
		
		fgSizer3 = wx.FlexGridSizer( 6, 4, 0, 0 )
		fgSizer3.SetFlexibleDirection( wx.BOTH )
		fgSizer3.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText20 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"x", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText20.Wrap( -1 )
		fgSizer3.Add( self.m_staticText20, 0, wx.ALL, 3 )
		
		self.textCtrl_x = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		fgSizer3.Add( self.textCtrl_x, 0, 0, 5 )
		
		self.m_staticText21 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"µm", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText21.Wrap( -1 )
		fgSizer3.Add( self.m_staticText21, 0, wx.TOP|wx.LEFT, 3 )
		
		self.slider_x = wx.Slider( self.m_panel7, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer3.Add( self.slider_x, 0, 0, 5 )
		
		self.m_staticText22 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"y", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText22.Wrap( -1 )
		fgSizer3.Add( self.m_staticText22, 0, wx.ALL, 3 )
		
		self.textCtrl_y = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		fgSizer3.Add( self.textCtrl_y, 0, 0, 5 )
		
		self.m_staticText23 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"µm", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText23.Wrap( -1 )
		fgSizer3.Add( self.m_staticText23, 0, wx.TOP|wx.LEFT, 3 )
		
		self.slider_y = wx.Slider( self.m_panel7, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer3.Add( self.slider_y, 0, 0, 5 )
		
		self.m_staticText24 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"z", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText24.Wrap( -1 )
		fgSizer3.Add( self.m_staticText24, 0, wx.ALL, 3 )
		
		self.textCtrl_z = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		fgSizer3.Add( self.textCtrl_z, 0, 0, 5 )
		
		self.m_staticText25 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"µm", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText25.Wrap( -1 )
		fgSizer3.Add( self.m_staticText25, 0, wx.TOP|wx.LEFT, 3 )
		
		self.slider_z = wx.Slider( self.m_panel7, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer3.Add( self.slider_z, 0, 0, 5 )
		
		self.m_staticText26 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"I", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText26.Wrap( -1 )
		fgSizer3.Add( self.m_staticText26, 0, wx.ALL, 3 )
		
		self.textCtrl_I = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"10", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		fgSizer3.Add( self.textCtrl_I, 0, 0, 5 )
		
		self.m_staticText27 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"mW", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText27.Wrap( -1 )
		fgSizer3.Add( self.m_staticText27, 0, wx.TOP|wx.LEFT, 3 )
		
		self.slider_I = wx.Slider( self.m_panel7, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer3.Add( self.slider_I, 0, 0, 5 )
		
		self.m_staticText29 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"dI", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText29.Wrap( -1 )
		fgSizer3.Add( self.m_staticText29, 0, wx.ALL, 3 )
		
		self.textCtrl_dI = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"3", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		fgSizer3.Add( self.textCtrl_dI, 0, 0, 5 )
		
		self.m_staticText30 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"µm", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText30.Wrap( -1 )
		fgSizer3.Add( self.m_staticText30, 0, wx.TOP|wx.LEFT, 3 )
		
		self.slider_dI = wx.Slider( self.m_panel7, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer3.Add( self.slider_dI, 0, 0, 5 )
		
		self.m_staticText41 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"Repeats", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText41.Wrap( -1 )
		fgSizer3.Add( self.m_staticText41, 0, wx.ALL, 3 )
		
		self.textCtrl_Repeats = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"1", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		fgSizer3.Add( self.textCtrl_Repeats, 0, 0, 5 )
		
		self.m_staticText42 = wx.StaticText( self.m_panel7, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText42.Wrap( -1 )
		fgSizer3.Add( self.m_staticText42, 0, wx.TOP|wx.LEFT, 3 )
		
		self.slider_Repeats = wx.Slider( self.m_panel7, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer3.Add( self.slider_Repeats, 0, 0, 5 )
		
		
		bSizer105.Add( fgSizer3, 0, 0, 5 )
		
		
		bSizer102.Add( bSizer105, 0, 0, 5 )
		
		bSizer106 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer107 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_staticText28 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"Modulation", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText28.Wrap( -1 )
		bSizer107.Add( self.m_staticText28, 0, wx.TOP|wx.RIGHT, 4 )
		
		
		bSizer106.Add( bSizer107, 0, 0, 5 )
		
		bSizer108 = wx.BoxSizer( wx.VERTICAL )
		
		choice_ModulationChoices = [ u"constant", u"Gauss" ]
		self.choice_Modulation = wx.Choice( self.m_panel7, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, choice_ModulationChoices, 0 )
		self.choice_Modulation.SetSelection( 0 )
		bSizer108.Add( self.choice_Modulation, 0, wx.LEFT, 5 )
		
		
		bSizer106.Add( bSizer108, 0, 0, 5 )
		
		
		bSizer102.Add( bSizer106, 0, 0, 5 )
		
		
		sbSizer9.Add( bSizer102, 0, 0, 5 )
		
		bSizer103 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.m_staticline1 = wx.StaticLine( self.m_panel7, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		bSizer103.Add( self.m_staticline1, 0, wx.ALL|wx.EXPAND, 5 )
		
		
		sbSizer9.Add( bSizer103, 0, 0, 5 )
		
		bSizer104 = wx.BoxSizer( wx.VERTICAL )
		
		fgSizer4 = wx.FlexGridSizer( 8, 4, 0, 0 )
		fgSizer4.SetFlexibleDirection( wx.BOTH )
		fgSizer4.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText31 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"stayTime", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText31.Wrap( -1 )
		fgSizer4.Add( self.m_staticText31, 0, wx.ALL, 3 )
		
		self.textCtrl_stayTime = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"20", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		fgSizer4.Add( self.textCtrl_stayTime, 0, 0, 5 )
		
		self.m_staticText32 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"µs", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText32.Wrap( -1 )
		fgSizer4.Add( self.m_staticText32, 0, wx.TOP|wx.LEFT, 3 )
		
		self.slider_stayTime = wx.Slider( self.m_panel7, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer4.Add( self.slider_stayTime, 0, 0, 5 )
		
		self.m_staticText33 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"Frequency", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText33.Wrap( -1 )
		fgSizer4.Add( self.m_staticText33, 0, wx.ALL, 3 )
		
		self.textCtrl_Frequency = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"100", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		fgSizer4.Add( self.textCtrl_Frequency, 0, 0, 5 )
		
		self.m_staticText34 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"Hz", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText34.Wrap( -1 )
		fgSizer4.Add( self.m_staticText34, 0, wx.TOP|wx.LEFT, 3 )
		
		self.slider_Frequency = wx.Slider( self.m_panel7, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer4.Add( self.slider_Frequency, 0, 0, 5 )
		
		self.m_staticText35 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"Phi", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText35.Wrap( -1 )
		fgSizer4.Add( self.m_staticText35, 0, wx.ALL, 3 )
		
		self.textCtrl_Phi = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		fgSizer4.Add( self.textCtrl_Phi, 0, 0, 5 )
		
		self.m_staticText36 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"°", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText36.Wrap( -1 )
		fgSizer4.Add( self.m_staticText36, 0, wx.TOP|wx.LEFT, 3 )
		
		self.slider_Phi = wx.Slider( self.m_panel7, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer4.Add( self.slider_Phi, 0, 0, 5 )
		
		self.m_staticText37 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"Length", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText37.Wrap( -1 )
		fgSizer4.Add( self.m_staticText37, 0, wx.ALL, 3 )
		
		self.textCtrl_Length = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"10", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		fgSizer4.Add( self.textCtrl_Length, 0, 0, 5 )
		
		self.m_staticText38 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"µm", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText38.Wrap( -1 )
		fgSizer4.Add( self.m_staticText38, 0, wx.TOP|wx.LEFT, 3 )
		
		self.slider_Length = wx.Slider( self.m_panel7, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer4.Add( self.slider_Length, 0, 0, 5 )
		
		self.m_staticText39 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"dx", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText39.Wrap( -1 )
		fgSizer4.Add( self.m_staticText39, 0, wx.ALL, 3 )
		
		self.textCtrl_dx = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"0.1", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		fgSizer4.Add( self.textCtrl_dx, 0, 0, 5 )
		
		self.m_staticText40 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"µm", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText40.Wrap( -1 )
		fgSizer4.Add( self.m_staticText40, 0, wx.TOP|wx.LEFT, 3 )
		
		self.slider_dx = wx.Slider( self.m_panel7, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer4.Add( self.slider_dx, 0, 0, 5 )
		
		self.m_staticText361 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"dy", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText361.Wrap( -1 )
		fgSizer4.Add( self.m_staticText361, 0, wx.ALL, 3 )
		
		self.textCtrl_dy = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"0.1", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		fgSizer4.Add( self.textCtrl_dy, 0, 0, 5 )
		
		self.m_staticText371 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"µm", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText371.Wrap( -1 )
		fgSizer4.Add( self.m_staticText371, 0, wx.LEFT|wx.TOP, 3 )
		
		self.slider_dy = wx.Slider( self.m_panel7, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer4.Add( self.slider_dy, 0, 0, 5 )
		
		self.m_staticText301 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"Dx", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText301.Wrap( -1 )
		fgSizer4.Add( self.m_staticText301, 0, wx.ALL, 3 )
		
		self.textCtrl_Dx = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"10", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		fgSizer4.Add( self.textCtrl_Dx, 0, 0, 5 )
		
		self.m_staticText311 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"µm", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText311.Wrap( -1 )
		fgSizer4.Add( self.m_staticText311, 0, wx.TOP|wx.LEFT, 3 )
		
		self.slider_Dx = wx.Slider( self.m_panel7, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer4.Add( self.slider_Dx, 0, 0, 5 )
		
		self.m_staticText321 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"Dy", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText321.Wrap( -1 )
		fgSizer4.Add( self.m_staticText321, 0, wx.ALL, 3 )
		
		self.textCtrl_Dy = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"10", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		fgSizer4.Add( self.textCtrl_Dy, 0, 0, 5 )
		
		self.m_staticText331 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"µm", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText331.Wrap( -1 )
		fgSizer4.Add( self.m_staticText331, 0, wx.TOP|wx.LEFT, 3 )
		
		self.slider_Dy = wx.Slider( self.m_panel7, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer4.Add( self.slider_Dy, 0, 0, 5 )
		
		
		bSizer104.Add( fgSizer4, 0, 0, 5 )
		
		
		sbSizer9.Add( bSizer104, 0, 0, 5 )
		
		
		bSizer91.Add( sbSizer9, 0, 0, 5 )
		
		
		sbSizer6.Add( bSizer91, 0, 0, 5 )
		
		
		bSizer93.Add( sbSizer6, 0, 0, 5 )
		
		self.bSizer88 = wx.BoxSizer( wx.HORIZONTAL )
		
		sbSizer7 = wx.StaticBoxSizer( wx.StaticBox( self.m_panel7, wx.ID_ANY, u"Parameter logging" ), wx.VERTICAL )
		
		bSizer109 = wx.BoxSizer( wx.HORIZONTAL )
		
		bSizer114 = wx.BoxSizer( wx.VERTICAL )
		
		self.button_SaveTrapData = wx.Button( self.m_panel7, wx.ID_ANY, u"Save trap data", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer114.Add( self.button_SaveTrapData, 0, wx.TOP|wx.BOTTOM|wx.RIGHT, 5 )
		
		
		bSizer109.Add( bSizer114, 0, 0, 5 )
		
		bSizer115 = wx.BoxSizer( wx.VERTICAL )
		
		self.radioBtn_Wave = wx.RadioButton( self.m_panel7, wx.ID_ANY, u"Wave", wx.DefaultPosition, wx.DefaultSize, wx.RB_GROUP )
		bSizer115.Add( self.radioBtn_Wave, 0, wx.TOP|wx.LEFT, 9 )
		
		
		bSizer109.Add( bSizer115, 0, 0, 5 )
		
		bSizer116 = wx.BoxSizer( wx.VERTICAL )
		
		self.radioBtn_HDF5 = wx.RadioButton( self.m_panel7, wx.ID_ANY, u"HDF5", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.radioBtn_HDF5.SetValue( True ) 
		bSizer116.Add( self.radioBtn_HDF5, 0, wx.TOP|wx.LEFT, 9 )
		
		
		bSizer109.Add( bSizer116, 0, 0, 5 )
		
		
		sbSizer7.Add( bSizer109, 0, 0, 5 )
		
		bSizer110 = wx.BoxSizer( wx.VERTICAL )
		
		self.checkBox_LiveParameterLogging = wx.CheckBox( self.m_panel7, wx.ID_ANY, u"Live parameter logging", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer110.Add( self.checkBox_LiveParameterLogging, 0, wx.TOP|wx.BOTTOM, 5 )
		
		
		sbSizer7.Add( bSizer110, 0, 0, 5 )
		
		bSizer111 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_staticText43 = wx.StaticText( self.m_panel7, wx.ID_ANY, u"Filename:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText43.Wrap( -1 )
		bSizer111.Add( self.m_staticText43, 0, 0, 5 )
		
		
		sbSizer7.Add( bSizer111, 0, 0, 5 )
		
		bSizer112 = wx.BoxSizer( wx.VERTICAL )
		
		self.textCtrl_Filename = wx.TextCtrl( self.m_panel7, wx.ID_ANY, u"trapParameters001", wx.DefaultPosition, wx.Size( 200,-1 ), 0 )
		bSizer112.Add( self.textCtrl_Filename, 0, 0, 5 )
		
		
		sbSizer7.Add( bSizer112, 0, 0, 5 )
		
		bSizer113 = wx.BoxSizer( wx.VERTICAL )
		
		listBox_FilenamesChoices = []
		self.listBox_Filenames = wx.ListBox( self.m_panel7, wx.ID_ANY, wx.DefaultPosition, wx.Size( 200,100 ), listBox_FilenamesChoices, wx.LB_ALWAYS_SB )
		bSizer113.Add( self.listBox_Filenames, 0, 0, 5 )
		
		
		sbSizer7.Add( bSizer113, 0, 0, 5 )
		
		
		self.bSizer88.Add( sbSizer7, 0, 0, 5 )
		
		self.sbSizer8 = wx.StaticBoxSizer( wx.StaticBox( self.m_panel7, wx.ID_ANY, u"Device control" ), wx.VERTICAL )
		
		self.sbSizer10 = wx.StaticBoxSizer( wx.StaticBox( self.m_panel7, wx.ID_ANY, u"SampleRates" ), wx.VERTICAL )
		
		
		self.sbSizer8.Add( self.sbSizer10, 0, 0, 5 )
		
		self.sbSizer11 = wx.StaticBoxSizer( wx.StaticBox( self.m_panel7, wx.ID_ANY, u"Number of samples" ), wx.VERTICAL )
		
		
		self.sbSizer8.Add( self.sbSizer11, 0, wx.EXPAND, 5 )
		
		
		self.bSizer88.Add( self.sbSizer8, 0, 0, 5 )
		
		
		bSizer93.Add( self.bSizer88, 0, 0, 5 )
		
		
		self.m_panel7.SetSizer( bSizer93 )
		self.m_panel7.Layout()
		bSizer93.Fit( self.m_panel7 )
		bSizer96.Add( self.m_panel7, 0, 0, 5 )
		
		
		self.SetSizer( bSizer96 )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.m_button10.Bind( wx.EVT_BUTTON, self.onZeroCenter )
		self.m_textCtrl20.Bind( wx.EVT_TEXT_ENTER, self.onSettingsStepSizeTextEnter )
		self.textCtrl_MouseWheelStepSize.Bind( wx.EVT_TEXT_ENTER, self.onSettingsMouseWheelTextEnter )
		self.textCtrl_x.Bind( wx.EVT_TEXT_ENTER, self.onSettingsTextEnter )
		self.slider_x.Bind( wx.EVT_SCROLL_THUMBRELEASE, self.onSettingsSliderThumbRelease )
		self.slider_x.Bind( wx.EVT_SCROLL_THUMBTRACK, self.onSettingsSliderThumbTrack )
		self.textCtrl_y.Bind( wx.EVT_TEXT_ENTER, self.onSettingsTextEnter )
		self.slider_y.Bind( wx.EVT_SCROLL_THUMBRELEASE, self.onSettingsSliderThumbRelease )
		self.slider_y.Bind( wx.EVT_SCROLL_THUMBTRACK, self.onSettingsSliderThumbTrack )
		self.textCtrl_z.Bind( wx.EVT_TEXT_ENTER, self.onSettingsTextEnter )
		self.slider_z.Bind( wx.EVT_SCROLL_THUMBRELEASE, self.onSettingsSliderThumbRelease )
		self.slider_z.Bind( wx.EVT_SCROLL_THUMBTRACK, self.onSettingsSliderThumbTrack )
		self.textCtrl_I.Bind( wx.EVT_TEXT_ENTER, self.onSettingsTextEnter )
		self.slider_I.Bind( wx.EVT_SCROLL_THUMBRELEASE, self.onSettingsSliderThumbRelease )
		self.slider_I.Bind( wx.EVT_SCROLL_THUMBTRACK, self.onSettingsSliderThumbTrack )
		self.textCtrl_dI.Bind( wx.EVT_TEXT_ENTER, self.onSettingsTextEnter )
		self.slider_dI.Bind( wx.EVT_SCROLL_THUMBRELEASE, self.onSettingsSliderThumbRelease )
		self.slider_dI.Bind( wx.EVT_SCROLL_THUMBTRACK, self.onSettingsSliderThumbTrack )
		self.textCtrl_Repeats.Bind( wx.EVT_TEXT_ENTER, self.onSettingsTextEnter )
		self.slider_Repeats.Bind( wx.EVT_SCROLL_THUMBRELEASE, self.onSettingsSliderThumbRelease )
		self.slider_Repeats.Bind( wx.EVT_SCROLL_THUMBTRACK, self.onSettingsSliderThumbTrack )
		self.choice_Modulation.Bind( wx.EVT_CHOICE, self.onSettingsTextEnter )
		self.textCtrl_stayTime.Bind( wx.EVT_TEXT_ENTER, self.onSettingsTextEnter )
		self.slider_stayTime.Bind( wx.EVT_SCROLL_THUMBRELEASE, self.onSettingsSliderThumbRelease )
		self.slider_stayTime.Bind( wx.EVT_SCROLL_THUMBTRACK, self.onSettingsSliderThumbTrack )
		self.textCtrl_Frequency.Bind( wx.EVT_TEXT_ENTER, self.onSettingsTextEnter )
		self.slider_Frequency.Bind( wx.EVT_SCROLL_THUMBRELEASE, self.onSettingsSliderThumbRelease )
		self.slider_Frequency.Bind( wx.EVT_SCROLL_THUMBTRACK, self.onSettingsSliderThumbTrack )
		self.textCtrl_Phi.Bind( wx.EVT_TEXT_ENTER, self.onSettingsTextEnter )
		self.slider_Phi.Bind( wx.EVT_SCROLL_THUMBRELEASE, self.onSettingsSliderThumbRelease )
		self.slider_Phi.Bind( wx.EVT_SCROLL_THUMBTRACK, self.onSettingsSliderThumbTrack )
		self.textCtrl_Length.Bind( wx.EVT_TEXT_ENTER, self.onSettingsTextEnter )
		self.slider_Length.Bind( wx.EVT_SCROLL_THUMBRELEASE, self.onSettingsSliderThumbRelease )
		self.slider_Length.Bind( wx.EVT_SCROLL_THUMBTRACK, self.onSettingsSliderThumbTrack )
		self.textCtrl_dx.Bind( wx.EVT_TEXT_ENTER, self.onSettingsTextEnter )
		self.slider_dx.Bind( wx.EVT_SCROLL_THUMBRELEASE, self.onSettingsSliderThumbRelease )
		self.slider_dx.Bind( wx.EVT_SCROLL_THUMBTRACK, self.onSettingsSliderThumbTrack )
		self.textCtrl_dy.Bind( wx.EVT_TEXT_ENTER, self.onSettingsTextEnter )
		self.textCtrl_Dx.Bind( wx.EVT_TEXT_ENTER, self.onSettingsTextEnter )
		self.slider_Dx.Bind( wx.EVT_SCROLL_THUMBRELEASE, self.onSettingsSliderThumbRelease )
		self.slider_Dx.Bind( wx.EVT_SCROLL_THUMBTRACK, self.onSettingsSliderThumbTrack )
		self.textCtrl_Dy.Bind( wx.EVT_TEXT_ENTER, self.onSettingsTextEnter )
		self.slider_Dy.Bind( wx.EVT_SCROLL_THUMBRELEASE, self.onSettingsSliderThumbRelease )
		self.slider_Dy.Bind( wx.EVT_SCROLL_THUMBTRACK, self.onSettingsSliderThumbTrack )
		self.button_SaveTrapData.Bind( wx.EVT_BUTTON, self.onSaveTrapData )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onZeroCenter( self, event ):
		event.Skip()
	
	def onSettingsStepSizeTextEnter( self, event ):
		event.Skip()
	
	def onSettingsMouseWheelTextEnter( self, event ):
		event.Skip()
	
	def onSettingsTextEnter( self, event ):
		event.Skip()
	
	def onSettingsSliderThumbRelease( self, event ):
		event.Skip()
	
	def onSettingsSliderThumbTrack( self, event ):
		event.Skip()
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
	def onSaveTrapData( self, event ):
		event.Skip()
	

###########################################################################
## Class _Tools
###########################################################################

class _Tools ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = u"NIDAQmxPositioner - Tools", pos = wx.DefaultPosition, size = wx.Size( 403,484 ), style = wx.DEFAULT_FRAME_STYLE|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		bSizer74 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_panel5 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		sbSizer10 = wx.StaticBoxSizer( wx.StaticBox( self.m_panel5, wx.ID_ANY, u"Synchronous streaming" ), wx.VERTICAL )
		
		fgSizer3 = wx.FlexGridSizer( 3, 3, 0, 0 )
		fgSizer3.SetFlexibleDirection( wx.BOTH )
		fgSizer3.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		bSizer75 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_staticText34 = wx.StaticText( self.m_panel5, wx.ID_ANY, u"Filename:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText34.Wrap( -1 )
		bSizer75.Add( self.m_staticText34, 0, wx.LEFT|wx.RIGHT|wx.TOP, 5 )
		
		
		fgSizer3.Add( bSizer75, 0, wx.EXPAND|wx.SHAPED, 5 )
		
		bSizer76 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_textCtrl17 = wx.TextCtrl( self.m_panel5, wx.ID_ANY, u"stream001", wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		bSizer76.Add( self.m_textCtrl17, 0, wx.LEFT|wx.RIGHT, 5 )
		
		
		fgSizer3.Add( bSizer76, 0, wx.EXPAND|wx.SHAPED, 5 )
		
		bSizer77 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_button9 = wx.Button( self.m_panel5, wx.ID_ANY, u"startAndStream", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_button9.SetToolTipString( u"Start output and synchronously begin to stream QPD data. Select desired channels and file format in scopeControlWindow." )
		
		bSizer77.Add( self.m_button9, 0, wx.LEFT|wx.RIGHT, 5 )
		
		
		fgSizer3.Add( bSizer77, 0, wx.EXPAND|wx.SHAPED, 5 )
		
		bSizer80 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_staticText35 = wx.StaticText( self.m_panel5, wx.ID_ANY, u"Time to stream (s):", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText35.Wrap( -1 )
		bSizer80.Add( self.m_staticText35, 0, wx.ALL|wx.LEFT|wx.RIGHT|wx.TOP, 5 )
		
		
		fgSizer3.Add( bSizer80, 0, wx.EXPAND|wx.SHAPED, 5 )
		
		bSizer81 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_textCtrl18 = wx.TextCtrl( self.m_panel5, wx.ID_ANY, u"10", wx.DefaultPosition, wx.Size( 40,-1 ), 0 )
		self.m_textCtrl18.SetToolTipString( u"Ineffective if piezo is scanned." )
		
		bSizer81.Add( self.m_textCtrl18, 0, wx.LEFT|wx.RIGHT, 5 )
		
		
		fgSizer3.Add( bSizer81, 0, wx.EXPAND|wx.SHAPED, 5 )
		
		bSizer82 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_checkBox6 = wx.CheckBox( self.m_panel5, wx.ID_ANY, u"streamToWave", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer82.Add( self.m_checkBox6, 0, wx.TOP|wx.RIGHT|wx.LEFT, 5 )
		
		
		fgSizer3.Add( bSizer82, 0, wx.EXPAND|wx.SHAPED, 5 )
		
		bSizer821 = wx.BoxSizer( wx.VERTICAL )
		
		
		fgSizer3.Add( bSizer821, 0, wx.EXPAND, 5 )
		
		bSizer83 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_checkBox8 = wx.CheckBox( self.m_panel5, wx.ID_ANY, u"streamCamera", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_checkBox8.SetToolTipString( u"Generate and select region in cameraControlWindow.\nChoose movie format in cameraControlWindow." )
		
		bSizer83.Add( self.m_checkBox8, 0, wx.TOP|wx.RIGHT|wx.LEFT, 5 )
		
		
		fgSizer3.Add( bSizer83, 0, wx.EXPAND, 5 )
		
		bSizer84 = wx.BoxSizer( wx.VERTICAL )
		
		self.m_checkBox9 = wx.CheckBox( self.m_panel5, wx.ID_ANY, u"scanPiezo", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_checkBox9.SetToolTipString( u"Generate and select scan wave in pfmControlWindow -> scan." )
		
		bSizer84.Add( self.m_checkBox9, 0, wx.TOP|wx.RIGHT|wx.LEFT, 5 )
		
		
		fgSizer3.Add( bSizer84, 0, wx.EXPAND, 5 )
		
		
		sbSizer10.Add( fgSizer3, 1, wx.EXPAND, 5 )
		
		
		self.m_panel5.SetSizer( sbSizer10 )
		self.m_panel5.Layout()
		sbSizer10.Fit( self.m_panel5 )
		bSizer74.Add( self.m_panel5, 0, wx.ALL|wx.EXPAND|wx.SHAPED, 0 )
		
		
		self.SetSizer( bSizer74 )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.m_textCtrl17.Bind( wx.EVT_TEXT_ENTER, self.onStartAndStream )
		self.m_button9.Bind( wx.EVT_BUTTON, self.onStartAndStream )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onStartAndStream( self, event ):
		event.Skip()
	
	

