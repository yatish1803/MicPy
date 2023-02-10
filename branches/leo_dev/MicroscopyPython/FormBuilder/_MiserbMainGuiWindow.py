# -*- coding: utf-8 -*- 

###########################################################################
## Python code generated with wxFormBuilder (version Sep  8 2010)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx

###########################################################################
## Class _MiserbMainGuiWindow
###########################################################################

class _MiserbMainGuiWindow ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = wx.EmptyString, pos = wx.DefaultPosition, size = wx.Size( 472,788 ), style = wx.CAPTION|wx.RESIZE_BORDER|wx.SYSTEM_MENU|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.Size( 500,-1 ) )
		
		self.mainSizer = wx.BoxSizer( wx.VERTICAL )
		
		self.m_notebook1 = wx.Notebook( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_panel1 = wx.Panel( self.m_notebook1, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		self.m_panel1.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 90, False, wx.EmptyString ) )
		
		self.bSizer2 = wx.BoxSizer( wx.VERTICAL )
		
		fgSizer2 = wx.FlexGridSizer( 2, 1, 0, 0 )
		fgSizer2.SetFlexibleDirection( wx.VERTICAL )
		fgSizer2.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		bSizer3 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer3.SetMinSize( wx.Size( -1,80 ) ) 
		self.cmSizer = wx.GridSizer( 2, 2, 0, 0 )
		
		bSizer3.Add( self.cmSizer, 1, wx.EXPAND, 5 )
		
		fgSizer2.Add( bSizer3, 1, wx.EXPAND, 0 )
		
		fgSizer3 = wx.FlexGridSizer( 2, 2, 0, 0 )
		fgSizer3.SetFlexibleDirection( wx.BOTH )
		fgSizer3.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText1 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Position Control", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText1.Wrap( -1 )
		self.m_staticText1.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer3.Add( self.m_staticText1, 0, wx.ALL, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		gSizer4 = wx.GridSizer( 2, 4, 0, 0 )
		
		self.m_staticText2 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"x0 [µm]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText2.Wrap( -1 )
		gSizer4.Add( self.m_staticText2, 0, wx.ALL|wx.ALIGN_RIGHT, 3 )
		
		self.tc_x0 = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		self.tc_x0.Enable( False )
		
		gSizer4.Add( self.tc_x0, 0, wx.ALL, 3 )
		
		self.m_staticText3 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"xe [µm]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText3.Wrap( -1 )
		gSizer4.Add( self.m_staticText3, 0, wx.ALL|wx.ALIGN_RIGHT, 3 )
		
		self.tc_xe = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		self.tc_xe.Enable( False )
		
		gSizer4.Add( self.tc_xe, 0, wx.ALL, 3 )
		
		self.m_staticText4 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"y0 [µm]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText4.Wrap( -1 )
		gSizer4.Add( self.m_staticText4, 0, wx.ALL|wx.ALIGN_RIGHT, 3 )
		
		self.tc_y0 = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		self.tc_y0.Enable( False )
		
		gSizer4.Add( self.tc_y0, 0, wx.ALL, 3 )
		
		self.m_staticText5 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"ye [µm]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText5.Wrap( -1 )
		gSizer4.Add( self.m_staticText5, 0, wx.ALL|wx.ALIGN_RIGHT, 3 )
		
		self.tc_ye = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		self.tc_ye.Enable( False )
		
		gSizer4.Add( self.tc_ye, 0, wx.ALL, 3 )
		
		self.m_staticText6 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"z0 [µm]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText6.Wrap( -1 )
		gSizer4.Add( self.m_staticText6, 0, wx.ALL|wx.ALIGN_RIGHT, 3 )
		
		self.tc_z0 = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		self.tc_z0.Enable( False )
		
		gSizer4.Add( self.tc_z0, 0, wx.ALL, 3 )
		
		self.m_staticText7 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"ze [µm]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText7.Wrap( -1 )
		gSizer4.Add( self.m_staticText7, 0, wx.ALL|wx.ALIGN_RIGHT, 3 )
		
		self.tc_ze = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		self.tc_ze.Enable( False )
		
		gSizer4.Add( self.tc_ze, 0, wx.ALL, 3 )
		
		
		gSizer4.AddSpacer( ( 0, 0), 1, wx.EXPAND, 3 )
		
		self.bt_takeStartPosition = wx.Button( self.m_panel1, wx.ID_ANY, u"Take StartPosition", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer4.Add( self.bt_takeStartPosition, 0, wx.ALL, 3 )
		
		
		gSizer4.AddSpacer( ( 0, 0), 1, wx.EXPAND, 3 )
		
		self.bt_takeEndPosition = wx.Button( self.m_panel1, wx.ID_ANY, u"Take EndPosition", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer4.Add( self.bt_takeEndPosition, 0, wx.ALL, 3 )
		
		fgSizer3.Add( gSizer4, 1, wx.EXPAND, 5 )
		
		fgSizer2.Add( fgSizer3, 1, wx.EXPAND, 5 )
		
		gSizer5 = wx.GridSizer( 2, 2, 0, 0 )
		
		self.m_staticText8 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Number of Steps:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText8.Wrap( -1 )
		gSizer5.Add( self.m_staticText8, 0, wx.ALL|wx.ALIGN_RIGHT, 5 )
		
		self.tc_numberOfPositionSteps = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer5.Add( self.tc_numberOfPositionSteps, 0, wx.ALL, 5 )
		
		fgSizer2.Add( gSizer5, 1, wx.EXPAND, 5 )
		
		
		fgSizer2.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer2.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		bSizer71 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer71.SetMinSize( wx.Size( -1,15 ) ) 
		
		bSizer71.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		fgSizer2.Add( bSizer71, 1, wx.EXPAND, 5 )
		
		self.m_staticText9 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Mirror Control", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText9.Wrap( -1 )
		self.m_staticText9.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer2.Add( self.m_staticText9, 0, wx.ALL, 5 )
		
		
		fgSizer2.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		gSizer6 = wx.GridSizer( 1, 5, 0, 0 )
		
		self.m_staticText37 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Sample", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText37.Wrap( -1 )
		gSizer6.Add( self.m_staticText37, 0, wx.ALL, 5 )
		
		self.m_staticText21 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"startPoint - x,y [µm]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText21.Wrap( -1 )
		gSizer6.Add( self.m_staticText21, 0, wx.ALL, 5 )
		
		
		gSizer6.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText31 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"endPoint - x,y [µm]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText31.Wrap( -1 )
		gSizer6.Add( self.m_staticText31, 0, wx.ALL, 5 )
		
		
		gSizer6.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		fgSizer2.Add( gSizer6, 1, wx.EXPAND, 5 )
		
		self.m_staticline10 = wx.StaticLine( self.m_panel1, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer2.Add( self.m_staticline10, 0, wx.EXPAND |wx.ALL, 5 )
		
		gSizer14 = wx.GridSizer( 2, 5, 0, 0 )
		
		self.cb_sample_vertical = wx.CheckBox( self.m_panel1, wx.ID_ANY, u"Vertical", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer14.Add( self.cb_sample_vertical, 0, wx.ALL, 6 )
		
		gSizer7 = wx.GridSizer( 1, 2, 0, 0 )
		
		self.tc_startPoint_x_vert = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer7.Add( self.tc_startPoint_x_vert, 0, wx.ALL, 2 )
		
		self.tc_startPoint_y_vert = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer7.Add( self.tc_startPoint_y_vert, 0, wx.ALL, 2 )
		
		gSizer14.Add( gSizer7, 0, wx.EXPAND, 0 )
		
		self.bt_takeStartPoint_vert = wx.Button( self.m_panel1, wx.ID_ANY, u"Take StartPt.", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.bt_takeStartPoint_vert.SetMinSize( wx.Size( 80,-1 ) )
		
		gSizer14.Add( self.bt_takeStartPoint_vert, 0, wx.ALL, 2 )
		
		gSizer8 = wx.GridSizer( 2, 2, 0, 0 )
		
		self.tc_endPoint_x_vert = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer8.Add( self.tc_endPoint_x_vert, 0, wx.ALL, 2 )
		
		self.tc_endPoint_y_vert = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer8.Add( self.tc_endPoint_y_vert, 0, wx.ALL, 2 )
		
		gSizer14.Add( gSizer8, 1, wx.EXPAND, 2 )
		
		self.bt_takeEndPoint_vert = wx.Button( self.m_panel1, wx.ID_ANY, u"Take EndPt.", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.bt_takeEndPoint_vert.SetMinSize( wx.Size( 80,-1 ) )
		
		gSizer14.Add( self.bt_takeEndPoint_vert, 0, wx.ALL, 2 )
		
		
		gSizer14.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText381 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Beam Gap [µm]:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText381.Wrap( -1 )
		gSizer14.Add( self.m_staticText381, 0, wx.ALL, 5 )
		
		self.tc_BeamDistance_vert = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tc_BeamDistance_vert.SetMinSize( wx.Size( 80,-1 ) )
		
		gSizer14.Add( self.tc_BeamDistance_vert, 0, wx.ALL, 2 )
		
		self.m_staticText812 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Stepwidth [µm]:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText812.Wrap( -1 )
		gSizer14.Add( self.m_staticText812, 0, wx.ALL, 5 )
		
		self.tc_ConfocalStepwidth_vert = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		self.tc_ConfocalStepwidth_vert.SetMinSize( wx.Size( 80,-1 ) )
		
		gSizer14.Add( self.tc_ConfocalStepwidth_vert, 0, wx.ALL, 2 )
		
		fgSizer2.Add( gSizer14, 1, wx.EXPAND, 5 )
		
		self.m_staticline9 = wx.StaticLine( self.m_panel1, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer2.Add( self.m_staticline9, 0, wx.EXPAND |wx.ALL, 5 )
		
		gSizer15 = wx.GridSizer( 2, 5, 0, 0 )
		
		self.cb_sample_horizontal = wx.CheckBox( self.m_panel1, wx.ID_ANY, u"Horizontal", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer15.Add( self.cb_sample_horizontal, 0, wx.ALL, 6 )
		
		gSizer71 = wx.GridSizer( 1, 2, 0, 0 )
		
		self.tc_startPoint_x_hor = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer71.Add( self.tc_startPoint_x_hor, 0, wx.ALL, 2 )
		
		self.tc_startPoint_y_hor = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer71.Add( self.tc_startPoint_y_hor, 0, wx.ALL, 2 )
		
		gSizer15.Add( gSizer71, 1, wx.EXPAND, 5 )
		
		self.bt_takeStartPoint_hor = wx.Button( self.m_panel1, wx.ID_ANY, u"Take StartPt.", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.bt_takeStartPoint_hor.SetMinSize( wx.Size( 80,-1 ) )
		
		gSizer15.Add( self.bt_takeStartPoint_hor, 0, wx.ALL, 2 )
		
		gSizer81 = wx.GridSizer( 2, 2, 0, 0 )
		
		self.tc_endPoint_x_hor = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer81.Add( self.tc_endPoint_x_hor, 0, wx.ALL, 2 )
		
		self.tc_endPoint_y_hor = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer81.Add( self.tc_endPoint_y_hor, 0, wx.ALL, 2 )
		
		gSizer15.Add( gSizer81, 1, wx.EXPAND, 5 )
		
		self.bt_takeEndPoint_hor = wx.Button( self.m_panel1, wx.ID_ANY, u"Take EndPt.", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.bt_takeEndPoint_hor.SetMinSize( wx.Size( 80,-1 ) )
		
		gSizer15.Add( self.bt_takeEndPoint_hor, 0, wx.ALL, 2 )
		
		
		gSizer15.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText382 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Beam Gap [µm]:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText382.Wrap( -1 )
		gSizer15.Add( self.m_staticText382, 0, wx.ALL, 5 )
		
		self.tc_BeamDistance_hor = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tc_BeamDistance_hor.SetMinSize( wx.Size( 80,-1 ) )
		
		gSizer15.Add( self.tc_BeamDistance_hor, 0, wx.ALL, 2 )
		
		self.m_staticText813 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Stepwidth [µm]:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText813.Wrap( -1 )
		gSizer15.Add( self.m_staticText813, 0, wx.ALL, 5 )
		
		self.tc_ConfocalStepwidth_hor = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		self.tc_ConfocalStepwidth_hor.SetMinSize( wx.Size( 80,-1 ) )
		
		gSizer15.Add( self.tc_ConfocalStepwidth_hor, 0, wx.ALL, 2 )
		
		fgSizer2.Add( gSizer15, 1, wx.EXPAND, 5 )
		
		
		fgSizer2.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer2.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticline8 = wx.StaticLine( self.m_panel1, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer2.Add( self.m_staticline8, 0, wx.EXPAND |wx.ALL, 2 )
		
		gSizer51 = wx.GridSizer( 2, 4, 0, 0 )
		
		self.m_staticText35 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Beams / Image", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText35.Wrap( -1 )
		gSizer51.Add( self.m_staticText35, 0, wx.ALL|wx.ALIGN_RIGHT|wx.ALIGN_CENTER_VERTICAL, 5 )
		
		self.tc_NoOfBeams = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( -1,-1 ), 0 )
		gSizer51.Add( self.tc_NoOfBeams, 0, wx.ALL, 5 )
		
		self.m_staticText811 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Images / Plane", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText811.Wrap( -1 )
		gSizer51.Add( self.m_staticText811, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_ConfocalNumberOfSteps = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer51.Add( self.tc_ConfocalNumberOfSteps, 0, wx.ALL, 5 )
		
		fgSizer2.Add( gSizer51, 1, wx.EXPAND, 5 )
		
		bSizer72 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer72.SetMinSize( wx.Size( -1,20 ) ) 
		
		bSizer72.AddSpacer( ( 0, 5), 1, wx.EXPAND, 5 )
		
		fgSizer2.Add( bSizer72, 1, wx.EXPAND, 5 )
		
		self.m_staticText22 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Laser and Camera Settings:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText22.Wrap( -1 )
		self.m_staticText22.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer2.Add( self.m_staticText22, 0, wx.ALL, 5 )
		
		
		fgSizer2.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.laserControlSizer = wx.GridSizer( 2, 4, 0, 0 )
		
		self.m_staticText231 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"exposure Time (/ms)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText231.Wrap( -1 )
		self.m_staticText231.Hide()
		
		self.laserControlSizer.Add( self.m_staticText231, 0, wx.ALL, 5 )
		
		self.m_staticText241 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Power (/%)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText241.Wrap( -1 )
		self.m_staticText241.Hide()
		
		self.laserControlSizer.Add( self.m_staticText241, 0, wx.ALL, 5 )
		
		fgSizer2.Add( self.laserControlSizer, 1, wx.EXPAND, 5 )
		
		gSizer12 = wx.GridSizer( 2, 2, 0, 0 )
		
		self.laserSizer = wx.FlexGridSizer( 2, 3, 0, 0 )
		self.laserSizer.SetFlexibleDirection( wx.HORIZONTAL )
		self.laserSizer.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		
		self.laserSizer.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText221 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Color:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText221.Wrap( -1 )
		self.m_staticText221.SetMinSize( wx.Size( 50,-1 ) )
		
		self.laserSizer.Add( self.m_staticText221, 0, wx.ALL, 5 )
		
		self.m_staticText23 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Power:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText23.Wrap( -1 )
		self.laserSizer.Add( self.m_staticText23, 0, wx.ALL, 5 )
		
		gSizer12.Add( self.laserSizer, 1, wx.EXPAND, 5 )
		
		self.camSizer = wx.FlexGridSizer( 2, 3, 0, 0 )
		self.camSizer.SetFlexibleDirection( wx.HORIZONTAL )
		self.camSizer.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		
		self.camSizer.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText24 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Cam:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText24.Wrap( -1 )
		self.m_staticText24.SetMinSize( wx.Size( 50,-1 ) )
		
		self.camSizer.Add( self.m_staticText24, 0, wx.ALL, 5 )
		
		self.m_staticText25 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Exposure [ms]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText25.Wrap( -1 )
		self.camSizer.Add( self.m_staticText25, 0, wx.ALL, 5 )
		
		gSizer12.Add( self.camSizer, 1, wx.EXPAND, 5 )
		
		fgSizer2.Add( gSizer12, 1, wx.EXPAND, 5 )
		
		bSizer7 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer7.SetMinSize( wx.Size( -1,30 ) ) 
		
		bSizer7.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		fgSizer2.Add( bSizer7, 1, wx.EXPAND, 5 )
		
		self.m_staticText28 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Type of Measurment", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText28.Wrap( -1 )
		self.m_staticText28.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer2.Add( self.m_staticText28, 0, wx.ALL, 5 )
		
		gSizer20 = wx.GridSizer( 1, 4, 0, 0 )
		
		
		gSizer20.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.cb_confocal = wx.CheckBox( self.m_panel1, wx.ID_ANY, u"Confocal", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer20.Add( self.cb_confocal, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 2 )
		
		
		gSizer20.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.cb_average = wx.CheckBox( self.m_panel1, wx.ID_ANY, u"Average", wx.DefaultPosition, wx.DefaultSize, wx.CHK_2STATE )
		gSizer20.Add( self.cb_average, 0, wx.ALL, 5 )
		
		fgSizer2.Add( gSizer20, 1, wx.FIXED_MINSIZE|wx.LEFT, 0 )
		
		bSizer9 = wx.BoxSizer( wx.VERTICAL )
		
		fgSizer2.Add( bSizer9, 1, wx.EXPAND, 5 )
		
		fgSizer6 = wx.FlexGridSizer( 2, 1, 0, 0 )
		fgSizer6.SetFlexibleDirection( wx.BOTH )
		fgSizer6.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		fgSizer7 = wx.FlexGridSizer( 1, 6, 0, 0 )
		fgSizer7.SetFlexibleDirection( wx.BOTH )
		fgSizer7.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.cb_TimerActive = wx.CheckBox( self.m_panel1, wx.ID_ANY, u"Timer Active", wx.DefaultPosition, wx.DefaultSize, wx.CHK_2STATE )
		self.cb_TimerActive.Enable( False )
		
		fgSizer7.Add( self.cb_TimerActive, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 2 )
		
		
		fgSizer7.AddSpacer( ( 20, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText40 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Repetitions:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText40.Wrap( -1 )
		fgSizer7.Add( self.m_staticText40, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 4 )
		
		self.tc_timerQuantity = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer7.Add( self.tc_timerQuantity, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL, 2 )
		
		self.m_staticText41 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Interval:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText41.Wrap( -1 )
		fgSizer7.Add( self.m_staticText41, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT, 4 )
		
		self.tc_timerTimeBetweenMeasurements = wx.TextCtrl( self.m_panel1, wx.ID_ANY, u"0h 0m 0s", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer7.Add( self.tc_timerTimeBetweenMeasurements, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT, 2 )
		
		fgSizer6.Add( fgSizer7, 1, wx.EXPAND, 5 )
		
		gSizer21 = wx.GridSizer( 2, 2, 0, 0 )
		
		self.m_staticText32 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Approximate Duration for one Stack:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText32.Wrap( -1 )
		gSizer21.Add( self.m_staticText32, 0, wx.ALL, 5 )
		
		self.st_DurationMeasurement = wx.StaticText( self.m_panel1, wx.ID_ANY, u"0 Sek 0 Min 0 Hours", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.st_DurationMeasurement.Wrap( -1 )
		gSizer21.Add( self.st_DurationMeasurement, 0, wx.ALL, 5 )
		
		self.bt_startMeasurement = wx.Button( self.m_panel1, wx.ID_ANY, u"Start Measurement", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer21.Add( self.bt_startMeasurement, 0, wx.ALL, 1 )
		
		self.bt_stopMeasurement = wx.Button( self.m_panel1, wx.ID_ANY, u"Stop Measurement", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer21.Add( self.bt_stopMeasurement, 0, wx.ALL, 1 )
		
		self.bt_close = wx.Button( self.m_panel1, wx.ID_ANY, u"Close", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer21.Add( self.bt_close, 0, wx.ALL, 1 )
		
		self.bt_open = wx.Button( self.m_panel1, wx.ID_ANY, u"Open", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer21.Add( self.bt_open, 0, wx.ALL, 1 )
		
		fgSizer6.Add( gSizer21, 1, wx.EXPAND, 5 )
		
		fgSizer2.Add( fgSizer6, 1, wx.EXPAND, 5 )
		
		self.bSizer2.Add( fgSizer2, 1, wx.EXPAND, 5 )
		
		self.m_panel1.SetSizer( self.bSizer2 )
		self.m_panel1.Layout()
		self.bSizer2.Fit( self.m_panel1 )
		self.m_notebook1.AddPage( self.m_panel1, u"Measuring", True )
		self.m_panel3 = wx.Panel( self.m_notebook1, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		bSizer73 = wx.BoxSizer( wx.VERTICAL )
		
		fgSizer5 = wx.FlexGridSizer( 2, 2, 0, 0 )
		fgSizer5.SetFlexibleDirection( wx.BOTH )
		fgSizer5.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		fgSizer16 = wx.FlexGridSizer( 2, 3, 0, 0 )
		fgSizer16.SetFlexibleDirection( wx.BOTH )
		fgSizer16.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText211 = wx.StaticText( self.m_panel3, wx.ID_ANY, u"Path for Output:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText211.Wrap( -1 )
		fgSizer16.Add( self.m_staticText211, 0, wx.ALL, 5 )
		
		self.tc_outputPath = wx.TextCtrl( self.m_panel3, wx.ID_ANY, u"d:/temp/", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer16.Add( self.tc_outputPath, 0, wx.ALL, 5 )
		
		self.bt_setOutputFolder = wx.Button( self.m_panel3, wx.ID_ANY, u"set Output Folder", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer16.Add( self.bt_setOutputFolder, 0, wx.ALL, 5 )
		
		
		fgSizer16.AddSpacer( ( 0, 50), 1, wx.EXPAND, 5 )
		
		
		fgSizer16.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer16.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText27 = wx.StaticText( self.m_panel3, wx.ID_ANY, u"Input-Path for Postprocessing:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText27.Wrap( -1 )
		fgSizer16.Add( self.m_staticText27, 0, wx.ALL, 5 )
		
		self.tc_ppInputPath = wx.TextCtrl( self.m_panel3, wx.ID_ANY, u"d:/temp/", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer16.Add( self.tc_ppInputPath, 0, wx.ALL, 5 )
		
		self.bt_setPPInputFolder = wx.Button( self.m_panel3, wx.ID_ANY, u"set Folder", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer16.Add( self.bt_setPPInputFolder, 0, wx.ALL, 5 )
		
		self.m_staticText272 = wx.StaticText( self.m_panel3, wx.ID_ANY, u"Output-Path for Postprocessing:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText272.Wrap( -1 )
		fgSizer16.Add( self.m_staticText272, 0, wx.ALL, 5 )
		
		self.tc_ppOutputPath = wx.TextCtrl( self.m_panel3, wx.ID_ANY, u"d:/temp/", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer16.Add( self.tc_ppOutputPath, 0, wx.ALL, 5 )
		
		self.bt_setPPOutputFolder = wx.Button( self.m_panel3, wx.ID_ANY, u"set Folder", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer16.Add( self.bt_setPPOutputFolder, 0, wx.ALL, 5 )
		
		self.m_staticText271 = wx.StaticText( self.m_panel3, wx.ID_ANY, u"number of Holograms:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText271.Wrap( -1 )
		fgSizer16.Add( self.m_staticText271, 0, wx.ALL, 5 )
		
		self.tc_ppNumberHolograms = wx.TextCtrl( self.m_panel3, wx.ID_ANY, u"1", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer16.Add( self.tc_ppNumberHolograms, 0, wx.ALL, 5 )
		
		
		fgSizer16.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticTextxxx = wx.StaticText( self.m_panel3, wx.ID_ANY, u"number of Planes", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticTextxxx.Wrap( -1 )
		fgSizer16.Add( self.m_staticTextxxx, 0, wx.ALL, 5 )
		
		self.tc_ppNumberPlanes = wx.TextCtrl( self.m_panel3, wx.ID_ANY, u"1", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer16.Add( self.tc_ppNumberPlanes, 0, wx.ALL, 5 )
		
		
		fgSizer16.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText273 = wx.StaticText( self.m_panel3, wx.ID_ANY, u"number of Images per Plane", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText273.Wrap( -1 )
		fgSizer16.Add( self.m_staticText273, 0, wx.ALL, 5 )
		
		self.tc_ppNumberImagesPlane = wx.TextCtrl( self.m_panel3, wx.ID_ANY, u"300", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer16.Add( self.tc_ppNumberImagesPlane, 0, wx.ALL, 5 )
		
		
		fgSizer16.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText274 = wx.StaticText( self.m_panel3, wx.ID_ANY, u"number of Beams per Picture", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText274.Wrap( -1 )
		fgSizer16.Add( self.m_staticText274, 0, wx.ALL, 5 )
		
		self.tc_ppNumberBeamsPicture = wx.TextCtrl( self.m_panel3, wx.ID_ANY, u"1", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer16.Add( self.tc_ppNumberBeamsPicture, 0, wx.ALL, 5 )
		
		
		fgSizer16.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.bt_ppStartPostProcess = wx.Button( self.m_panel3, wx.ID_ANY, u"Start Post Process", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer16.Add( self.bt_ppStartPostProcess, 0, wx.ALL, 5 )
		
		
		fgSizer16.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		fgSizer5.Add( fgSizer16, 1, wx.EXPAND, 5 )
		
		bSizer73.Add( fgSizer5, 1, wx.EXPAND, 5 )
		
		self.m_panel3.SetSizer( bSizer73 )
		self.m_panel3.Layout()
		bSizer73.Fit( self.m_panel3 )
		self.m_notebook1.AddPage( self.m_panel3, u"Storage and Postprocessing", False )
		
		self.mainSizer.Add( self.m_notebook1, 1, wx.EXPAND |wx.ALL, 5 )
		
		self.SetSizer( self.mainSizer )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.tc_x0.Bind( wx.EVT_KILL_FOCUS, self.onX0 )
		self.tc_x0.Bind( wx.EVT_TEXT_ENTER, self.onX0 )
		self.tc_xe.Bind( wx.EVT_KILL_FOCUS, self.onXe )
		self.tc_xe.Bind( wx.EVT_TEXT_ENTER, self.onXe )
		self.tc_y0.Bind( wx.EVT_KILL_FOCUS, self.onY0 )
		self.tc_y0.Bind( wx.EVT_TEXT_ENTER, self.onY0 )
		self.tc_ye.Bind( wx.EVT_KILL_FOCUS, self.onYe )
		self.tc_ye.Bind( wx.EVT_TEXT_ENTER, self.onYe )
		self.tc_z0.Bind( wx.EVT_KILL_FOCUS, self.onZ0 )
		self.tc_z0.Bind( wx.EVT_TEXT_ENTER, self.onZ0 )
		self.tc_ze.Bind( wx.EVT_KILL_FOCUS, self.onZe )
		self.tc_ze.Bind( wx.EVT_TEXT_ENTER, self.onZe )
		self.bt_takeStartPosition.Bind( wx.EVT_BUTTON, self.onTakeStartPosition )
		self.bt_takeEndPosition.Bind( wx.EVT_BUTTON, self.onTakeEndPosition )
		self.tc_numberOfPositionSteps.Bind( wx.EVT_KILL_FOCUS, self.onNumberOfPositionSteps )
		self.tc_numberOfPositionSteps.Bind( wx.EVT_TEXT_ENTER, self.onNumberOfPositionSteps )
		self.cb_sample_vertical.Bind( wx.EVT_CHECKBOX, self.onSampleOrientation_vert )
		self.tc_startPoint_x_vert.Bind( wx.EVT_KILL_FOCUS, self.onStartPoint_x_vert )
		self.tc_startPoint_x_vert.Bind( wx.EVT_TEXT_ENTER, self.onStartPoint_x_vert )
		self.tc_startPoint_y_vert.Bind( wx.EVT_KILL_FOCUS, self.onStartPoint_y_vert )
		self.tc_startPoint_y_vert.Bind( wx.EVT_TEXT_ENTER, self.onStartPoint_y_vert )
		self.bt_takeStartPoint_vert.Bind( wx.EVT_BUTTON, self.onTakeStartPoint_vert )
		self.tc_endPoint_x_vert.Bind( wx.EVT_KILL_FOCUS, self.onEndPoint_x_vert )
		self.tc_endPoint_x_vert.Bind( wx.EVT_TEXT_ENTER, self.onEndPoint_x_vert )
		self.tc_endPoint_y_vert.Bind( wx.EVT_KILL_FOCUS, self.onEndPoint_y_vert )
		self.tc_endPoint_y_vert.Bind( wx.EVT_TEXT_ENTER, self.onEndPoint_y_vert )
		self.bt_takeEndPoint_vert.Bind( wx.EVT_BUTTON, self.onTakeEndPoint_vert )
		self.tc_BeamDistance_vert.Bind( wx.EVT_KILL_FOCUS, self.onBeamDistance_vert )
		self.tc_BeamDistance_vert.Bind( wx.EVT_TEXT_ENTER, self.onBeamDistance_vert )
		self.tc_ConfocalStepwidth_vert.Bind( wx.EVT_KILL_FOCUS, self.onConfocalStepwidth_vert )
		self.tc_ConfocalStepwidth_vert.Bind( wx.EVT_TEXT_ENTER, self.onConfocalStepwidth_vert )
		self.cb_sample_horizontal.Bind( wx.EVT_CHECKBOX, self.onSampleOrientation_hor )
		self.tc_startPoint_x_hor.Bind( wx.EVT_KILL_FOCUS, self.onStartPoint_x_hor )
		self.tc_startPoint_x_hor.Bind( wx.EVT_TEXT_ENTER, self.onStartPoint_x_hor )
		self.tc_startPoint_y_hor.Bind( wx.EVT_KILL_FOCUS, self.onStartPoint_y_hor )
		self.tc_startPoint_y_hor.Bind( wx.EVT_TEXT_ENTER, self.onStartPoint_y_hor )
		self.bt_takeStartPoint_hor.Bind( wx.EVT_BUTTON, self.onTakeStartPoint_hor )
		self.tc_endPoint_x_hor.Bind( wx.EVT_KILL_FOCUS, self.onEndPoint_x_hor )
		self.tc_endPoint_x_hor.Bind( wx.EVT_TEXT_ENTER, self.onEndPoint_x_hor )
		self.tc_endPoint_y_hor.Bind( wx.EVT_KILL_FOCUS, self.onEndPoint_y_hor )
		self.tc_endPoint_y_hor.Bind( wx.EVT_TEXT_ENTER, self.onEndPoint_y_hor )
		self.bt_takeEndPoint_hor.Bind( wx.EVT_BUTTON, self.onTakeEndPoint_hor )
		self.tc_BeamDistance_hor.Bind( wx.EVT_KILL_FOCUS, self.onBeamDistance_hor )
		self.tc_BeamDistance_hor.Bind( wx.EVT_TEXT_ENTER, self.onBeamDistance_hor )
		self.tc_ConfocalStepwidth_hor.Bind( wx.EVT_KILL_FOCUS, self.onConfocalStepwidth_hor )
		self.tc_ConfocalStepwidth_hor.Bind( wx.EVT_TEXT_ENTER, self.onConfocalStepwidth_hor )
		self.tc_NoOfBeams.Bind( wx.EVT_KILL_FOCUS, self.onNoOfBeams )
		self.tc_NoOfBeams.Bind( wx.EVT_TEXT_ENTER, self.onNoOfBeams )
		self.tc_ConfocalNumberOfSteps.Bind( wx.EVT_KILL_FOCUS, self.onConfocalNumberOfSteps )
		self.tc_ConfocalNumberOfSteps.Bind( wx.EVT_TEXT_ENTER, self.onConfocalNumberOfSteps )
		self.cb_confocal.Bind( wx.EVT_CHECKBOX, self.onModeConfocal )
		self.cb_average.Bind( wx.EVT_CHECKBOX, self.onModeAverage )
		self.cb_TimerActive.Bind( wx.EVT_CHECKBOX, self.onTimerActive )
		self.tc_timerQuantity.Bind( wx.EVT_KILL_FOCUS, self.onTimerQuantity )
		self.tc_timerQuantity.Bind( wx.EVT_TEXT_ENTER, self.onTimerQuantity )
		self.tc_timerTimeBetweenMeasurements.Bind( wx.EVT_KILL_FOCUS, self.onTimerTimeBetweenMeasurements )
		self.tc_timerTimeBetweenMeasurements.Bind( wx.EVT_TEXT_ENTER, self.onTimerTimeBetweenMeasurements )
		self.bt_startMeasurement.Bind( wx.EVT_BUTTON, self.onStartMeasurement )
		self.bt_stopMeasurement.Bind( wx.EVT_BUTTON, self.onStopMeasurement )
		self.bt_close.Bind( wx.EVT_BUTTON, self.onClose )
		self.bt_open.Bind( wx.EVT_BUTTON, self.onOpen )
		self.tc_outputPath.Bind( wx.EVT_KILL_FOCUS, self.on_tc_outputPath )
		self.tc_outputPath.Bind( wx.EVT_TEXT_ENTER, self.on_tc_outputPath )
		self.bt_setOutputFolder.Bind( wx.EVT_BUTTON, self.on_setOutputFolder )
		self.tc_ppInputPath.Bind( wx.EVT_KILL_FOCUS, self.on_tc_ppInputPath )
		self.tc_ppInputPath.Bind( wx.EVT_TEXT_ENTER, self.on_tc_ppInputPath )
		self.bt_setPPInputFolder.Bind( wx.EVT_BUTTON, self.on_setPPInputFolder )
		self.tc_ppOutputPath.Bind( wx.EVT_KILL_FOCUS, self.on_tc_ppOutputPath )
		self.tc_ppOutputPath.Bind( wx.EVT_TEXT_ENTER, self.on_tc_ppOutputPath )
		self.bt_setPPOutputFolder.Bind( wx.EVT_BUTTON, self.on_setPPOutputFolder )
		self.tc_ppNumberHolograms.Bind( wx.EVT_KILL_FOCUS, self.on_tc_ppNumberOfHolograms )
		self.tc_ppNumberHolograms.Bind( wx.EVT_TEXT_ENTER, self.on_tc_ppNumberOfHolograms )
		self.tc_ppNumberPlanes.Bind( wx.EVT_KILL_FOCUS, self.on_tc_ppNumberOfPlanes )
		self.tc_ppNumberPlanes.Bind( wx.EVT_TEXT_ENTER, self.on_tc_ppNumberOfPlanes )
		self.tc_ppNumberImagesPlane.Bind( wx.EVT_KILL_FOCUS, self.on_tc_ppNumberOfImagesPerPlane )
		self.tc_ppNumberImagesPlane.Bind( wx.EVT_TEXT_ENTER, self.on_tc_ppNumberOfImagesPerPlane )
		self.tc_ppNumberBeamsPicture.Bind( wx.EVT_KILL_FOCUS, self.on_tc_ppNumberBeamsPerPicture )
		self.tc_ppNumberBeamsPicture.Bind( wx.EVT_TEXT_ENTER, self.on_tc_ppNumberBeamsPerPicture )
		self.bt_ppStartPostProcess.Bind( wx.EVT_BUTTON, self.on_ppStartPostProcess )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onX0( self, event ):
		event.Skip()
	
	
	def onXe( self, event ):
		event.Skip()
	
	
	def onY0( self, event ):
		event.Skip()
	
	
	def onYe( self, event ):
		event.Skip()
	
	
	def onZ0( self, event ):
		event.Skip()
	
	
	def onZe( self, event ):
		event.Skip()
	
	
	def onTakeStartPosition( self, event ):
		event.Skip()
	
	def onTakeEndPosition( self, event ):
		event.Skip()
	
	def onNumberOfPositionSteps( self, event ):
		event.Skip()
	
	
	def onSampleOrientation_vert( self, event ):
		event.Skip()
	
	def onStartPoint_x_vert( self, event ):
		event.Skip()
	
	
	def onStartPoint_y_vert( self, event ):
		event.Skip()
	
	
	def onTakeStartPoint_vert( self, event ):
		event.Skip()
	
	def onEndPoint_x_vert( self, event ):
		event.Skip()
	
	
	def onEndPoint_y_vert( self, event ):
		event.Skip()
	
	
	def onTakeEndPoint_vert( self, event ):
		event.Skip()
	
	def onBeamDistance_vert( self, event ):
		event.Skip()
	
	
	def onConfocalStepwidth_vert( self, event ):
		event.Skip()
	
	
	def onSampleOrientation_hor( self, event ):
		event.Skip()
	
	def onStartPoint_x_hor( self, event ):
		event.Skip()
	
	
	def onStartPoint_y_hor( self, event ):
		event.Skip()
	
	
	def onTakeStartPoint_hor( self, event ):
		event.Skip()
	
	def onEndPoint_x_hor( self, event ):
		event.Skip()
	
	
	def onEndPoint_y_hor( self, event ):
		event.Skip()
	
	
	def onTakeEndPoint_hor( self, event ):
		event.Skip()
	
	def onBeamDistance_hor( self, event ):
		event.Skip()
	
	
	def onConfocalStepwidth_hor( self, event ):
		event.Skip()
	
	
	def onNoOfBeams( self, event ):
		event.Skip()
	
	
	def onConfocalNumberOfSteps( self, event ):
		event.Skip()
	
	
	def onModeConfocal( self, event ):
		event.Skip()
	
	def onModeAverage( self, event ):
		event.Skip()
	
	def onTimerActive( self, event ):
		event.Skip()
	
	def onTimerQuantity( self, event ):
		event.Skip()
	
	
	def onTimerTimeBetweenMeasurements( self, event ):
		event.Skip()
	
	
	def onStartMeasurement( self, event ):
		event.Skip()
	
	def onStopMeasurement( self, event ):
		event.Skip()
	
	def onClose( self, event ):
		event.Skip()
	
	def onOpen( self, event ):
		event.Skip()
	
	def on_tc_outputPath( self, event ):
		event.Skip()
	
	
	def on_setOutputFolder( self, event ):
		event.Skip()
	
	def on_tc_ppInputPath( self, event ):
		event.Skip()
	
	
	def on_setPPInputFolder( self, event ):
		event.Skip()
	
	def on_tc_ppOutputPath( self, event ):
		event.Skip()
	
	
	def on_setPPOutputFolder( self, event ):
		event.Skip()
	
	def on_tc_ppNumberOfHolograms( self, event ):
		event.Skip()
	
	
	def on_tc_ppNumberOfPlanes( self, event ):
		event.Skip()
	
	
	def on_tc_ppNumberOfImagesPerPlane( self, event ):
		event.Skip()
	
	
	def on_tc_ppNumberBeamsPerPicture( self, event ):
		event.Skip()
	
	
	def on_ppStartPostProcess( self, event ):
		event.Skip()
	

