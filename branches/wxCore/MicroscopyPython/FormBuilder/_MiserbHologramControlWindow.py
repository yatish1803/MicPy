# -*- coding: utf-8 -*- 

###########################################################################
## Python code generated with wxFormBuilder (version May  4 2010)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx

###########################################################################
## Class _MiserbHologramControlWindow
###########################################################################

class _MiserbHologramControlWindow ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = wx.EmptyString, pos = wx.DefaultPosition, size = wx.Size( 472,754 ), style = wx.DEFAULT_FRAME_STYLE|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		self.mainSizer = wx.BoxSizer( wx.VERTICAL )
		
		self.m_notebook1 = wx.Notebook( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_panel1 = wx.Panel( self.m_notebook1, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		fgSizer2 = wx.FlexGridSizer( 2, 1, 0, 0 )
		fgSizer2.SetFlexibleDirection( wx.BOTH )
		fgSizer2.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText1 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Grating:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText1.Wrap( -1 )
		fgSizer2.Add( self.m_staticText1, 0, wx.ALL, 5 )
		
		self.hologramControlSizer = wx.FlexGridSizer( 1, 4, 0, 0 )
		self.hologramControlSizer.SetFlexibleDirection( wx.BOTH )
		self.hologramControlSizer.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText2 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"          488nm:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText2.Wrap( -1 )
		self.hologramControlSizer.Add( self.m_staticText2, 0, wx.ALL, 5 )
		
		self.m_staticText3 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"          543nm:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText3.Wrap( -1 )
		self.hologramControlSizer.Add( self.m_staticText3, 0, wx.ALL, 5 )
		
		self.m_staticText4 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"          633nm", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText4.Wrap( -1 )
		self.hologramControlSizer.Add( self.m_staticText4, 0, wx.ALL, 5 )
		
		self.m_staticText5 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"          rand:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText5.Wrap( -1 )
		self.hologramControlSizer.Add( self.m_staticText5, 0, wx.ALL, 5 )
		
		gSizer3 = wx.GridSizer( 1, 2, 0, 0 )
		
		self.tc_grating488_period = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer3.Add( self.tc_grating488_period, 0, wx.ALL, 5 )
		
		self.tc_grating488_angle = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer3.Add( self.tc_grating488_angle, 0, wx.ALL, 5 )
		
		self.m_staticText7 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"period", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText7.Wrap( -1 )
		gSizer3.Add( self.m_staticText7, 0, wx.ALL, 5 )
		
		self.m_staticText8 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"angle", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText8.Wrap( -1 )
		gSizer3.Add( self.m_staticText8, 0, wx.ALL, 5 )
		
		self.hologramControlSizer.Add( gSizer3, 1, 0, 5 )
		
		gSizer4 = wx.GridSizer( 2, 2, 0, 0 )
		
		self.tc_grating543_period = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer4.Add( self.tc_grating543_period, 0, wx.ALL, 5 )
		
		self.tc_grating543_angle = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer4.Add( self.tc_grating543_angle, 0, wx.ALL, 5 )
		
		self.m_staticText71 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"period", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText71.Wrap( -1 )
		gSizer4.Add( self.m_staticText71, 0, wx.ALL, 5 )
		
		self.m_staticText81 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"angle", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText81.Wrap( -1 )
		gSizer4.Add( self.m_staticText81, 0, wx.ALL, 5 )
		
		self.hologramControlSizer.Add( gSizer4, 1, 0, 5 )
		
		gSizer5 = wx.GridSizer( 2, 2, 0, 0 )
		
		self.tc_grating633_period = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer5.Add( self.tc_grating633_period, 0, wx.ALL, 5 )
		
		self.tc_grating633_angle = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer5.Add( self.tc_grating633_angle, 0, wx.ALL, 5 )
		
		self.m_staticText72 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"period", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText72.Wrap( -1 )
		gSizer5.Add( self.m_staticText72, 0, wx.ALL, 5 )
		
		self.m_staticText82 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"angle", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText82.Wrap( -1 )
		gSizer5.Add( self.m_staticText82, 0, wx.ALL, 5 )
		
		self.hologramControlSizer.Add( gSizer5, 1, wx.EXPAND, 5 )
		
		gSizer6 = wx.GridSizer( 2, 2, 0, 0 )
		
		self.tc_gratingXXX_period = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer6.Add( self.tc_gratingXXX_period, 0, wx.ALL, 5 )
		
		self.tc_gratingXXX_angle = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		gSizer6.Add( self.tc_gratingXXX_angle, 0, wx.ALL, 5 )
		
		self.m_staticText73 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"period", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText73.Wrap( -1 )
		gSizer6.Add( self.m_staticText73, 0, wx.ALL, 5 )
		
		self.m_staticText83 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"angle", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText83.Wrap( -1 )
		gSizer6.Add( self.m_staticText83, 0, wx.ALL, 5 )
		
		self.hologramControlSizer.Add( gSizer6, 1, wx.EXPAND, 5 )
		
		fgSizer2.Add( self.hologramControlSizer, 1, 0, 5 )
		
		self.m_staticText11 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"max Lut:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText11.Wrap( -1 )
		fgSizer2.Add( self.m_staticText11, 0, wx.ALL, 5 )
		
		self.hologramControlSizer1 = wx.FlexGridSizer( 1, 4, 0, 0 )
		self.hologramControlSizer1.SetFlexibleDirection( wx.BOTH )
		self.hologramControlSizer1.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText21 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"          488nm:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText21.Wrap( -1 )
		self.hologramControlSizer1.Add( self.m_staticText21, 0, wx.ALL, 5 )
		
		self.m_staticText33 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"          543nm:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText33.Wrap( -1 )
		self.hologramControlSizer1.Add( self.m_staticText33, 0, wx.ALL, 5 )
		
		self.m_staticText41 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"          633nm", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText41.Wrap( -1 )
		self.hologramControlSizer1.Add( self.m_staticText41, 0, wx.ALL, 5 )
		
		self.m_staticText51 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"          rand:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText51.Wrap( -1 )
		self.hologramControlSizer1.Add( self.m_staticText51, 0, wx.ALL, 5 )
		
		gSizer31 = wx.GridSizer( 1, 1, 0, 0 )
		
		self.tc_maxLut488 = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 90,-1 ), wx.TE_PROCESS_ENTER )
		gSizer31.Add( self.tc_maxLut488, 0, wx.ALL, 5 )
		
		self.hologramControlSizer1.Add( gSizer31, 1, 0, 5 )
		
		gSizer41 = wx.GridSizer( 1, 1, 0, 0 )
		
		self.tc_maxLut543 = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 90,-1 ), wx.TE_PROCESS_ENTER )
		gSizer41.Add( self.tc_maxLut543, 0, wx.ALL, 5 )
		
		self.hologramControlSizer1.Add( gSizer41, 1, 0, 5 )
		
		gSizer51 = wx.GridSizer( 1, 1, 0, 0 )
		
		self.tc_maxLut633 = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 90,-1 ), wx.TE_PROCESS_ENTER )
		gSizer51.Add( self.tc_maxLut633, 0, wx.ALL, 5 )
		
		self.hologramControlSizer1.Add( gSizer51, 1, wx.EXPAND, 5 )
		
		gSizer61 = wx.GridSizer( 1, 1, 0, 0 )
		
		self.tc_maxLutXXX = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 90,-1 ), wx.TE_PROCESS_ENTER )
		gSizer61.Add( self.tc_maxLutXXX, 0, wx.ALL, 5 )
		
		self.hologramControlSizer1.Add( gSizer61, 1, wx.EXPAND, 5 )
		
		fgSizer2.Add( self.hologramControlSizer1, 1, wx.EXPAND, 5 )
		
		rb_wavelengthChoices = [ u"488nm ", u"543nm", u" 633nm", u" rand" ]
		self.rb_wavelength = wx.RadioBox( self.m_panel1, wx.ID_ANY, u"Wavelength", wx.DefaultPosition, wx.DefaultSize, rb_wavelengthChoices, 4, wx.RA_SPECIFY_COLS )
		self.rb_wavelength.SetSelection( 0 )
		fgSizer2.Add( self.rb_wavelength, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.m_staticText28 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Axicon:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText28.Wrap( -1 )
		fgSizer2.Add( self.m_staticText28, 0, wx.ALL, 5 )
		
		gSizer2 = wx.GridSizer( 3, 2, 0, 0 )
		
		self.m_staticText26 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Period:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText26.Wrap( -1 )
		gSizer2.Add( self.m_staticText26, 0, wx.ALL, 5 )
		
		self.tc_axiconPeriod = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer2.Add( self.tc_axiconPeriod, 0, wx.ALL, 5 )
		
		fgSizer2.Add( gSizer2, 1, 0, 5 )
		
		self.sl_axiconPeriod = wx.Slider( self.m_panel1, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer2.Add( self.sl_axiconPeriod, 0, wx.ALL|wx.EXPAND, 5 )
		
		self.m_staticText29 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Spherical Lens:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText29.Wrap( -1 )
		fgSizer2.Add( self.m_staticText29, 0, wx.ALL, 5 )
		
		gSizer7 = wx.GridSizer( 2, 4, 0, 0 )
		
		self.m_staticText30 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Radius", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText30.Wrap( -1 )
		gSizer7.Add( self.m_staticText30, 0, wx.ALL, 5 )
		
		self.tc_sphericallensRadius = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer7.Add( self.tc_sphericallensRadius, 0, wx.ALL, 5 )
		
		self.m_staticText31 = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Rmax", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText31.Wrap( -1 )
		gSizer7.Add( self.m_staticText31, 0, wx.ALL, 5 )
		
		self.tc_sphericallensRmax = wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer7.Add( self.tc_sphericallensRmax, 0, wx.ALL, 5 )
		
		fgSizer2.Add( gSizer7, 1, wx.EXPAND, 5 )
		
		self.sl_sphericallensRadius = wx.Slider( self.m_panel1, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		fgSizer2.Add( self.sl_sphericallensRadius, 0, wx.ALL|wx.EXPAND, 5 )
		
		gSizer18 = wx.GridSizer( 2, 2, 0, 0 )
		
		rb_hologramTypeChoices = [ u"Axicon", u"Spherical Lens" ]
		self.rb_hologramType = wx.RadioBox( self.m_panel1, wx.ID_ANY, u"Hologram Type", wx.DefaultPosition, wx.DefaultSize, rb_hologramTypeChoices, 1, wx.RA_SPECIFY_ROWS )
		self.rb_hologramType.SetSelection( 0 )
		gSizer18.Add( self.rb_hologramType, 0, wx.ALL, 5 )
		
		rb_MaskTypeChoices = [ u"RingMask", u"rnd Circ Mask" ]
		self.rb_MaskType = wx.RadioBox( self.m_panel1, wx.ID_ANY, u"MaskType", wx.DefaultPosition, wx.DefaultSize, rb_MaskTypeChoices, 1, wx.RA_SPECIFY_ROWS )
		self.rb_MaskType.SetSelection( 0 )
		gSizer18.Add( self.rb_MaskType, 0, wx.ALL, 5 )
		
		fgSizer2.Add( gSizer18, 1, wx.EXPAND, 5 )
		
		self.m_notebook2 = wx.Notebook( self.m_panel1, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_panel4 = wx.Panel( self.m_notebook2, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		fgSizer4 = wx.FlexGridSizer( 2, 1, 0, 0 )
		fgSizer4.SetFlexibleDirection( wx.HORIZONTAL )
		fgSizer4.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		gSizer8 = wx.GridSizer( 2, 2, 0, 0 )
		
		self.m_staticText35 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"inner Radius", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText35.Wrap( -1 )
		gSizer8.Add( self.m_staticText35, 0, wx.ALL, 5 )
		
		self.tc_ringmaskInnerRadius = wx.TextCtrl( self.m_panel4, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer8.Add( self.tc_ringmaskInnerRadius, 0, wx.ALL, 5 )
		
		fgSizer4.Add( gSizer8, 1, wx.EXPAND, 5 )
		
		bSizer9 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer9.SetMinSize( wx.Size( 450,-1 ) ) 
		self.sl_ringmaskInnerRadius = wx.Slider( self.m_panel4, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		bSizer9.Add( self.sl_ringmaskInnerRadius, 0, wx.ALL|wx.EXPAND, 5 )
		
		fgSizer4.Add( bSizer9, 1, wx.EXPAND, 5 )
		
		gSizer81 = wx.GridSizer( 2, 2, 0, 0 )
		
		self.m_staticText351 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"outer Radius", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText351.Wrap( -1 )
		gSizer81.Add( self.m_staticText351, 0, wx.ALL, 5 )
		
		self.tc_ringmaskOuterRadius = wx.TextCtrl( self.m_panel4, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer81.Add( self.tc_ringmaskOuterRadius, 0, wx.ALL, 5 )
		
		fgSizer4.Add( gSizer81, 1, wx.EXPAND, 5 )
		
		bSizer91 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer91.SetMinSize( wx.Size( 330,-1 ) ) 
		self.sl_ringmaskOuterRadius = wx.Slider( self.m_panel4, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		bSizer91.Add( self.sl_ringmaskOuterRadius, 0, wx.ALL|wx.EXPAND, 5 )
		
		fgSizer4.Add( bSizer91, 1, wx.EXPAND, 5 )
		
		self.m_panel4.SetSizer( fgSizer4 )
		self.m_panel4.Layout()
		fgSizer4.Fit( self.m_panel4 )
		self.m_notebook2.AddPage( self.m_panel4, u"Ring Mask", False )
		self.m_panel5 = wx.Panel( self.m_notebook2, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		fgSizer41 = wx.FlexGridSizer( 2, 1, 0, 0 )
		fgSizer41.SetFlexibleDirection( wx.HORIZONTAL )
		fgSizer41.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		gSizer82 = wx.GridSizer( 2, 4, 0, 0 )
		
		self.m_staticText352 = wx.StaticText( self.m_panel5, wx.ID_ANY, u"inner Radius", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText352.Wrap( -1 )
		gSizer82.Add( self.m_staticText352, 0, wx.ALL, 5 )
		
		self.tc_randomCircMaskInnerRadius = wx.TextCtrl( self.m_panel5, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer82.Add( self.tc_randomCircMaskInnerRadius, 0, wx.ALL, 5 )
		
		fgSizer41.Add( gSizer82, 1, wx.EXPAND, 5 )
		
		bSizer92 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer92.SetMinSize( wx.Size( 450,-1 ) ) 
		self.sl_ringmaskInnerRadius1 = wx.Slider( self.m_panel5, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		bSizer92.Add( self.sl_ringmaskInnerRadius1, 0, wx.ALL|wx.EXPAND, 5 )
		
		fgSizer41.Add( bSizer92, 1, wx.EXPAND, 5 )
		
		gSizer811 = wx.GridSizer( 2, 4, 0, 0 )
		
		self.m_staticText3511 = wx.StaticText( self.m_panel5, wx.ID_ANY, u"outer Radius", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText3511.Wrap( -1 )
		gSizer811.Add( self.m_staticText3511, 0, wx.ALL, 5 )
		
		self.tc_randomCircMaskOuterRadius = wx.TextCtrl( self.m_panel5, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer811.Add( self.tc_randomCircMaskOuterRadius, 0, wx.ALL, 5 )
		
		self.m_staticText311 = wx.StaticText( self.m_panel5, wx.ID_ANY, u"lp", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText311.Wrap( -1 )
		gSizer811.Add( self.m_staticText311, 0, wx.ALL, 5 )
		
		self.tc_randomCircMaskLp = wx.TextCtrl( self.m_panel5, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		gSizer811.Add( self.tc_randomCircMaskLp, 0, wx.ALL, 5 )
		
		fgSizer41.Add( gSizer811, 1, wx.EXPAND, 5 )
		
		bSizer911 = wx.BoxSizer( wx.VERTICAL )
		
		bSizer911.SetMinSize( wx.Size( 330,-1 ) ) 
		self.sl_ringmaskOuterRadius1 = wx.Slider( self.m_panel5, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.DefaultSize, wx.SL_HORIZONTAL )
		bSizer911.Add( self.sl_ringmaskOuterRadius1, 0, wx.ALL|wx.EXPAND, 5 )
		
		fgSizer41.Add( bSizer911, 1, wx.EXPAND, 5 )
		
		self.m_panel5.SetSizer( fgSizer41 )
		self.m_panel5.Layout()
		fgSizer41.Fit( self.m_panel5 )
		self.m_notebook2.AddPage( self.m_panel5, u"random Circ Mask", True )
		
		fgSizer2.Add( self.m_notebook2, 1, wx.EXPAND |wx.ALL, 5 )
		
		gSizer17 = wx.GridSizer( 2, 3, 0, 0 )
		
		self.bt_generateHologram = wx.Button( self.m_panel1, wx.ID_ANY, u"generate Hologram", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer17.Add( self.bt_generateHologram, 0, wx.ALL, 5 )
		
		self.cb_liveGeneration = wx.CheckBox( self.m_panel1, wx.ID_ANY, u"live Generation", wx.DefaultPosition, wx.DefaultSize, wx.CHK_2STATE )
		gSizer17.Add( self.cb_liveGeneration, 0, wx.ALL, 5 )
		
		self.bt_addHologramToList = wx.Button( self.m_panel1, wx.ID_ANY, u"add Hologram to List", wx.DefaultPosition, wx.DefaultSize, 0 )
		gSizer17.Add( self.bt_addHologramToList, 0, wx.ALL, 5 )
		
		fgSizer2.Add( gSizer17, 1, wx.EXPAND, 5 )
		
		self.m_panel1.SetSizer( fgSizer2 )
		self.m_panel1.Layout()
		fgSizer2.Fit( self.m_panel1 )
		self.m_notebook1.AddPage( self.m_panel1, u"generate a Hologram", True )
		self.m_panel3 = wx.Panel( self.m_notebook1, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		self.m_notebook1.AddPage( self.m_panel3, u"managing the holograms", False )
		
		self.mainSizer.Add( self.m_notebook1, 1, wx.EXPAND |wx.ALL, 5 )
		
		self.SetSizer( self.mainSizer )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.tc_grating488_period.Bind( wx.EVT_KILL_FOCUS, self.onTcGrating488 )
		self.tc_grating488_period.Bind( wx.EVT_TEXT_ENTER, self.onTcGrating488 )
		self.tc_grating488_angle.Bind( wx.EVT_KILL_FOCUS, self.onTcGrating488 )
		self.tc_grating488_angle.Bind( wx.EVT_TEXT_ENTER, self.onTcGrating488 )
		self.tc_grating543_period.Bind( wx.EVT_KILL_FOCUS, self.onTcGrating543 )
		self.tc_grating543_period.Bind( wx.EVT_TEXT_ENTER, self.onTcGrating543 )
		self.tc_grating543_angle.Bind( wx.EVT_KILL_FOCUS, self.onTcGrating543 )
		self.tc_grating543_angle.Bind( wx.EVT_TEXT_ENTER, self.onTcGrating543 )
		self.tc_grating633_period.Bind( wx.EVT_KILL_FOCUS, self.onTcGrating633 )
		self.tc_grating633_period.Bind( wx.EVT_TEXT_ENTER, self.onTcGrating633 )
		self.tc_grating633_angle.Bind( wx.EVT_KILL_FOCUS, self.onTcGrating633 )
		self.tc_grating633_angle.Bind( wx.EVT_TEXT_ENTER, self.onTcGrating633 )
		self.tc_gratingXXX_period.Bind( wx.EVT_KILL_FOCUS, self.onTcGratingXXX )
		self.tc_gratingXXX_period.Bind( wx.EVT_TEXT_ENTER, self.onTcGratingXXX )
		self.tc_gratingXXX_angle.Bind( wx.EVT_KILL_FOCUS, self.onTcGratingXXX )
		self.tc_gratingXXX_angle.Bind( wx.EVT_TEXT_ENTER, self.onTcGratingXXX )
		self.tc_maxLut488.Bind( wx.EVT_KILL_FOCUS, self.onTcMaxLut488 )
		self.tc_maxLut488.Bind( wx.EVT_TEXT_ENTER, self.onTcMaxLut488 )
		self.tc_maxLut543.Bind( wx.EVT_KILL_FOCUS, self.onTcMaxLut543 )
		self.tc_maxLut543.Bind( wx.EVT_TEXT_ENTER, self.onTcMaxLut543 )
		self.tc_maxLut633.Bind( wx.EVT_KILL_FOCUS, self.onTcMaxLut633 )
		self.tc_maxLut633.Bind( wx.EVT_TEXT_ENTER, self.onTcMaxLut633 )
		self.tc_maxLutXXX.Bind( wx.EVT_KILL_FOCUS, self.onTcMaxLutXXX )
		self.tc_maxLutXXX.Bind( wx.EVT_TEXT_ENTER, self.onTcMaxLutXXX )
		self.tc_axiconPeriod.Bind( wx.EVT_KILL_FOCUS, self.onTcAxiconPeriod )
		self.tc_axiconPeriod.Bind( wx.EVT_TEXT_ENTER, self.onTcAxiconPeriod )
		self.sl_axiconPeriod.Bind( wx.EVT_COMMAND_SCROLL_THUMBTRACK, self.onSlAxiconPeriod )
		self.tc_sphericallensRadius.Bind( wx.EVT_KILL_FOCUS, self.onTcSphericalLens )
		self.tc_sphericallensRadius.Bind( wx.EVT_TEXT_ENTER, self.onTcSphericalLens )
		self.tc_sphericallensRmax.Bind( wx.EVT_KILL_FOCUS, self.onTcSphericalLens )
		self.tc_sphericallensRmax.Bind( wx.EVT_TEXT_ENTER, self.onTcSphericalLens )
		self.sl_sphericallensRadius.Bind( wx.EVT_COMMAND_SCROLL_THUMBTRACK, self.onSlSphericaLensRadius )
		self.tc_ringmaskInnerRadius.Bind( wx.EVT_KILL_FOCUS, self.onTcRingMask )
		self.tc_ringmaskInnerRadius.Bind( wx.EVT_TEXT_ENTER, self.onTcRingMask )
		self.sl_ringmaskInnerRadius.Bind( wx.EVT_COMMAND_SCROLL_THUMBTRACK, self.onSlRingmaskInnerRadius )
		self.tc_ringmaskOuterRadius.Bind( wx.EVT_KILL_FOCUS, self.onTcRingMask )
		self.tc_ringmaskOuterRadius.Bind( wx.EVT_TEXT_ENTER, self.onTcRingMask )
		self.sl_ringmaskOuterRadius.Bind( wx.EVT_COMMAND_SCROLL_THUMBTRACK, self.onSlRingmaskOuterRadius )
		self.tc_randomCircMaskInnerRadius.Bind( wx.EVT_KILL_FOCUS, self.onTcRandCircMask )
		self.tc_randomCircMaskInnerRadius.Bind( wx.EVT_TEXT_ENTER, self.onTcRandCircMask )
		self.sl_ringmaskInnerRadius1.Bind( wx.EVT_COMMAND_SCROLL_THUMBTRACK, self.onSlRingmaskInnerRadius )
		self.tc_randomCircMaskOuterRadius.Bind( wx.EVT_KILL_FOCUS, self.onTcRandCircMask )
		self.tc_randomCircMaskOuterRadius.Bind( wx.EVT_TEXT_ENTER, self.onTcRandCircMask )
		self.tc_randomCircMaskLp.Bind( wx.EVT_KILL_FOCUS, self.onTcRandCircMask )
		self.tc_randomCircMaskLp.Bind( wx.EVT_TEXT_ENTER, self.onTcRandCircMask )
		self.sl_ringmaskOuterRadius1.Bind( wx.EVT_COMMAND_SCROLL_THUMBTRACK, self.onSlRingmaskOuterRadius )
		self.bt_generateHologram.Bind( wx.EVT_BUTTON, self.onBtGenerateHologram )
		self.cb_liveGeneration.Bind( wx.EVT_CHECKBOX, self.onCbLiveGeneration )
		self.bt_addHologramToList.Bind( wx.EVT_BUTTON, self.onBtAddHologramToList )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onTcGrating488( self, event ):
		event.Skip()
	
	
	
	
	def onTcGrating543( self, event ):
		event.Skip()
	
	
	
	
	def onTcGrating633( self, event ):
		event.Skip()
	
	
	
	
	def onTcGratingXXX( self, event ):
		event.Skip()
	
	
	
	
	def onTcMaxLut488( self, event ):
		event.Skip()
	
	
	def onTcMaxLut543( self, event ):
		event.Skip()
	
	
	def onTcMaxLut633( self, event ):
		event.Skip()
	
	
	def onTcMaxLutXXX( self, event ):
		event.Skip()
	
	
	def onTcAxiconPeriod( self, event ):
		event.Skip()
	
	
	def onSlAxiconPeriod( self, event ):
		event.Skip()
	
	def onTcSphericalLens( self, event ):
		event.Skip()
	
	
	
	
	def onSlSphericaLensRadius( self, event ):
		event.Skip()
	
	def onTcRingMask( self, event ):
		event.Skip()
	
	
	def onSlRingmaskInnerRadius( self, event ):
		event.Skip()
	
	
	
	def onSlRingmaskOuterRadius( self, event ):
		event.Skip()
	
	def onTcRandCircMask( self, event ):
		event.Skip()
	
	
	
	
	
	
	
	
	def onBtGenerateHologram( self, event ):
		event.Skip()
	
	def onCbLiveGeneration( self, event ):
		event.Skip()
	
	def onBtAddHologramToList( self, event ):
		event.Skip()
	

