# -*- coding: utf-8 -*- 

###########################################################################
## Python code generated with wxFormBuilder (version Sep  8 2010)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx

###########################################################################
## Class _Sted2PMiserbControlWindow
###########################################################################

class _Sted2PMiserbControlWindow ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = u"LSFM Control Window", pos = wx.DefaultPosition, size = wx.Size( 700,600 ), style = wx.CAPTION|wx.MINIMIZE_BOX|wx.SYSTEM_MENU|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.Size( 780,580 ), wx.Size( 780,-1 ) )
		
		smMainSizer = wx.BoxSizer( wx.VERTICAL )
		
		self.smMainNotebook = wx.Notebook( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, 0 )
		self.smBeamCtrlPanel = wx.Panel( self.smMainNotebook, wx.ID_ANY, wx.DefaultPosition, wx.Size( -1,-1 ), wx.TAB_TRAVERSAL )
		fgSizer1 = wx.FlexGridSizer( 2, 1, 0, 0 )
		fgSizer1.SetFlexibleDirection( wx.BOTH )
		fgSizer1.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticline2 = wx.StaticLine( self.smBeamCtrlPanel, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer1.Add( self.m_staticline2, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.m_staticText1 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Laser Control", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText1.Wrap( -1 )
		self.m_staticText1.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer1.Add( self.m_staticText1, 0, wx.ALL, 5 )
		
		fgSizer2 = wx.FlexGridSizer( 2, 8, 0, 0 )
		fgSizer2.SetFlexibleDirection( wx.BOTH )
		fgSizer2.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText2 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Cobolt (491nm)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText2.Wrap( -1 )
		fgSizer2.Add( self.m_staticText2, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.cb_smLaserExOpen = wx.CheckBox( self.smBeamCtrlPanel, wx.ID_ANY, u"Open", wx.DefaultPosition, wx.Size( 50,-1 ), 0 )
		fgSizer2.Add( self.cb_smLaserExOpen, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.cb_smLaserExOn = wx.CheckBox( self.smBeamCtrlPanel, wx.ID_ANY, u"On", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer2.Add( self.cb_smLaserExOn, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.sl_smLaserExPower = wx.Slider( self.smBeamCtrlPanel, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.Size( 125,22 ), wx.SL_HORIZONTAL )
		fgSizer2.Add( self.sl_smLaserExPower, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.tc_smLaserExPower = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		self.tc_smLaserExPower.SetMinSize( wx.Size( 75,-1 ) )
		
		fgSizer2.Add( self.tc_smLaserExPower, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.m_staticText4 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"mW", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText4.Wrap( -1 )
		fgSizer2.Add( self.m_staticText4, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		
		fgSizer2.AddSpacer( ( 120, 0), 1, wx.EXPAND, 5 )
		
		self.m_Shutter = wx.Button( self.smBeamCtrlPanel, wx.ID_ANY, u"Shutter", wx.DefaultPosition, wx.Size( 100,-1 ), 0 )
		fgSizer2.Add( self.m_Shutter, 0, wx.ALL, 5 )
		
		self.m_staticText3 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Katana (592nm)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText3.Wrap( -1 )
		fgSizer2.Add( self.m_staticText3, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.cb_smLaserStedOpen = wx.CheckBox( self.smBeamCtrlPanel, wx.ID_ANY, u"Open", wx.DefaultPosition, wx.Size( 50,-1 ), 0 )
		fgSizer2.Add( self.cb_smLaserStedOpen, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.cb_smLaserStedOn = wx.CheckBox( self.smBeamCtrlPanel, wx.ID_ANY, u"On", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer2.Add( self.cb_smLaserStedOn, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.sl_smLaserStedPower = wx.Slider( self.smBeamCtrlPanel, wx.ID_ANY, 50, 0, 100, wx.DefaultPosition, wx.Size( 125,22 ), wx.SL_HORIZONTAL )
		fgSizer2.Add( self.sl_smLaserStedPower, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.tc_smLaserStedPower = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( -1,20 ), wx.TE_PROCESS_ENTER|wx.TE_RIGHT )
		self.tc_smLaserStedPower.SetMinSize( wx.Size( 75,-1 ) )
		
		fgSizer2.Add( self.tc_smLaserStedPower, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.m_staticText5 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Amp", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText5.Wrap( -1 )
		fgSizer2.Add( self.m_staticText5, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		
		fgSizer2.AddSpacer( ( 120, 0), 1, wx.EXPAND, 5 )
		
		self.m_ShutterInfo = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"--- Shutter closed ---", wx.DefaultPosition, wx.Size( 100,-1 ), 0 )
		self.m_ShutterInfo.Wrap( -1 )
		fgSizer2.Add( self.m_ShutterInfo, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		fgSizer1.Add( fgSizer2, 1, wx.EXPAND, 5 )
		
		self.m_staticline1 = wx.StaticLine( self.smBeamCtrlPanel, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer1.Add( self.m_staticline1, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.m_staticText6 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Hologram Control Hamamatsu", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText6.Wrap( -1 )
		self.m_staticText6.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer1.Add( self.m_staticText6, 0, wx.ALL, 5 )
		
		fgSizer3 = wx.FlexGridSizer( 5, 11, 0, 0 )
		fgSizer3.SetFlexibleDirection( wx.BOTH )
		fgSizer3.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText10 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Block", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText10.Wrap( -1 )
		fgSizer3.Add( self.m_staticText10, 0, wx.ALL, 5 )
		
		self.m_staticText9 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Type", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText9.Wrap( -1 )
		fgSizer3.Add( self.m_staticText9, 0, wx.ALIGN_CENTER_HORIZONTAL|wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText7 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Cobolt", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText7.Wrap( -1 )
		fgSizer3.Add( self.m_staticText7, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.cb_smHpExBlockbySLM = wx.CheckBox( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer3.Add( self.cb_smHpExBlockbySLM, 0, wx.ALIGN_CENTER_HORIZONTAL|wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		######edit yatish
		c_smHpExTypeChoices = [ u"constant", u"grating", u"miserbAxicon", u"miserbLens", u"miserbLGLens", u"miserbSectBesselLP", u"rectBessel", u"Bessel" ]
		######
		self.c_smHpExType = wx.Choice( self.smBeamCtrlPanel, wx.ID_ANY, wx.DefaultPosition, wx.Size( 100,-1 ), c_smHpExTypeChoices, 0 )
		self.c_smHpExType.SetSelection( 2 )
		fgSizer3.Add( self.c_smHpExType, 0, wx.ALIGN_CENTER|wx.ALIGN_CENTER_VERTICAL|wx.ALL|wx.EXPAND, 0 )
		
		self.m_staticText11 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Center (x/y)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText11.Wrap( -1 )
		fgSizer3.Add( self.m_staticText11, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpExCenterX = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExCenterX, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.tc_smHpExCenterY = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExCenterY, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.m_staticText12 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Wedge Period (px/py)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText12.Wrap( -1 )
		fgSizer3.Add( self.m_staticText12, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpExPx = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExPx, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.tc_smHpExPy = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExPy, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.m_staticText13 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Offset (·Pi)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText13.Wrap( -1 )
		fgSizer3.Add( self.m_staticText13, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpExOffset = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExOffset, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText1411 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Axicon Parameters:", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText1411.Wrap( -1 )
		fgSizer3.Add( self.m_staticText1411, 0, wx.ALL, 5 )
		
		self.m_staticText15 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Period / NA", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText15.Wrap( -1 )
		fgSizer3.Add( self.m_staticText15, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpExPAx = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExPAx, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		#edit yatish
		self.tc_smHpExNAex = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_READONLY )
		self.tc_smHpExNAex.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_ACTIVEBORDER ) )
		fgSizer3.Add( self.tc_smHpExNAex, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		#edit yatish
		#fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText16 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Mask Radii (rI/rO)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText16.Wrap( -1 )
		fgSizer3.Add( self.m_staticText16, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpExRi = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExRi, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.tc_smHpExRo = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExRo, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.m_staticText17 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Charge", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText17.Wrap( -1 )
		fgSizer3.Add( self.m_staticText17, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpExCharge = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExCharge, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText18 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Lens Parameters:", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText18.Wrap( -1 )
		fgSizer3.Add( self.m_staticText18, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.m_staticText19 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Max. Phase (·Pi)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText19.Wrap( -1 )
		fgSizer3.Add( self.m_staticText19, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpExLensPhase = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExLensPhase, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText21 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Lens / Mask Radius", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText21.Wrap( -1 )
		fgSizer3.Add( self.m_staticText21, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpExRLens = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExRLens, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.tc_smHpExRMask = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExRMask, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText20 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"LP Radius", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText20.Wrap( -1 )
		fgSizer3.Add( self.m_staticText20, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpExRlp = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExRlp, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
#		self.m_staticText22 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Gauss-Filt", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
#		self.m_staticText22.Wrap( -1 )
#		fgSizer3.Add( self.m_staticText22, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
#		
#		self.tc_smHpExGaussFilt = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
#		fgSizer3.Add( self.tc_smHpExGaussFilt, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticline3 = wx.StaticLine( self.smBeamCtrlPanel, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer3.Add( self.m_staticline3, 0, wx.BOTTOM|wx.EXPAND|wx.TOP, 5 )
		
		self.m_staticText8 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"STED", wx.Point( -1,-1 ), wx.DefaultSize, 0 )
		self.m_staticText8.Wrap( -1 )
		fgSizer3.Add( self.m_staticText8, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL|wx.TOP, 5 )
		
		self.cb_smHpStedBlockbySLM = wx.CheckBox( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer3.Add( self.cb_smHpStedBlockbySLM, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		c_smHpStedTypeChoices = [ u"constant", u"grating", u"miserbAxicon", u"miserbLens", u"miserbLGLens", u"miserbSectBesselLP" ]
		self.c_smHpStedType = wx.Choice( self.smBeamCtrlPanel, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, c_smHpStedTypeChoices, 0 )
		self.c_smHpStedType.SetSelection( 2 )
		fgSizer3.Add( self.c_smHpStedType, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL|wx.EXPAND, 0 )
		
		self.m_staticText111 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Center (x/y)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText111.Wrap( -1 )
		fgSizer3.Add( self.m_staticText111, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpStedCenterX = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpStedCenterX, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.tc_smHpStedCenterY = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpStedCenterY, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.m_staticText121 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Grating (px/py)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText121.Wrap( -1 )
		fgSizer3.Add( self.m_staticText121, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpStedPx = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpStedPx, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.tc_smHpStedPy = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpStedPy, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText131 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Offset (·Pi)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText131.Wrap( -1 )
		fgSizer3.Add( self.m_staticText131, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpStedOffset = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpStedOffset, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText141 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Axicon Parameters:", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText141.Wrap( -1 )
		fgSizer3.Add( self.m_staticText141, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.m_staticText151 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Period / Alpha", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText151.Wrap( -1 )
		fgSizer3.Add( self.m_staticText151, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpStedPAx = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpStedPAx, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.tc_smHpStedAlpha = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpStedAlpha, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText161 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Mask Radii (rI/rO)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText161.Wrap( -1 )
		fgSizer3.Add( self.m_staticText161, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpStedRi = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpStedRi, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.tc_smHpStedRo = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpStedRo, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.m_staticText171 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Charge", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText171.Wrap( -1 )
		fgSizer3.Add( self.m_staticText171, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpStedCharge = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpStedCharge, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText181 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Lens Parameters:", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText181.Wrap( -1 )
		fgSizer3.Add( self.m_staticText181, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.m_staticText191 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Max. Phase (·Pi)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText191.Wrap( -1 )
		fgSizer3.Add( self.m_staticText191, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpStedLensPhase = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpStedLensPhase, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText211 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Lens / Mask Radius", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText211.Wrap( -1 )
		fgSizer3.Add( self.m_staticText211, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpStedRLens = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpStedRLens, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.tc_smHpStedRMask = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpStedRMask, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText201 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"LP Radius", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText201.Wrap( -1 )
		fgSizer3.Add( self.m_staticText201, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpStedRlp = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpStedRlp, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		fgSizer1.Add( fgSizer3, 1, wx.EXPAND, 5 )
		
		fgSizer4 = wx.FlexGridSizer( 1, 5, 0, 0 )
		fgSizer4.SetFlexibleDirection( wx.BOTH )
		fgSizer4.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		
		fgSizer4.AddSpacer( ( 41, 0), 1, wx.EXPAND, 5 )
		
		self.cb_smApplyCorrHoloHa = wx.CheckBox( self.smBeamCtrlPanel, wx.ID_ANY, u"Apply Correction", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.cb_smApplyCorrHoloHa.SetValue(True) 
		fgSizer4.Add( self.cb_smApplyCorrHoloHa, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		
		fgSizer4.AddSpacer( ( 280, 0), 1, wx.EXPAND, 5 )
		
		self.cb_smHpAutoApplyHa = wx.CheckBox( self.smBeamCtrlPanel, wx.ID_ANY, u"Apply on 'Enter' key", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.cb_smHpAutoApplyHa.SetValue(True) 
		fgSizer4.Add( self.cb_smHpAutoApplyHa, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.b_smHpGenerateHa = wx.Button( self.smBeamCtrlPanel, wx.ID_ANY, u"Generate", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer4.Add( self.b_smHpGenerateHa, 0, wx.ALL, 5 )
		
		fgSizer1.Add( fgSizer4, 1, wx.EXPAND, 5 )
		###########edit yatish start
		self.m_staticText22 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Gauss-Filt", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText22.Wrap( -1 )
		fgSizer3.Add( self.m_staticText22, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpExGaussFilt = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExGaussFilt, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText23 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Beam-Centre / Beam-Length", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText23.Wrap( -1 )
		fgSizer3.Add( self.m_staticText23, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpExBeamCentre = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExBeamCentre, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.tc_smHpExBeamLength = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExBeamLength, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		###############edit yatish end
		bSizer2 = wx.BoxSizer( wx.VERTICAL )
		
		self.b_AddHolo2 = wx.Button( self.smBeamCtrlPanel, wx.ID_ANY, u"Add to Measurement", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer2.Add( self.b_AddHolo2, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		fgSizer1.Add( bSizer2, 1, wx.EXPAND, 5 )
		
		self.smBeamCtrlPanel.SetSizer( fgSizer1 )
		self.smBeamCtrlPanel.Layout()
		fgSizer1.Fit( self.smBeamCtrlPanel )
		self.smMainNotebook.AddPage( self.smBeamCtrlPanel, u"Beam Control", True )
		self.smHoloeyePluto = wx.Panel( self.smMainNotebook, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		fgSizer28 = wx.FlexGridSizer( 2, 1, 0, 0 )
		fgSizer28.SetFlexibleDirection( wx.BOTH )
		fgSizer28.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticline22 = wx.StaticLine( self.smHoloeyePluto, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer28.Add( self.m_staticline22, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.m_staticText61 = wx.StaticText( self.smHoloeyePluto, wx.ID_ANY, u"Hologram Control Holoeye Pluto", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText61.Wrap( -1 )
		self.m_staticText61.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer28.Add( self.m_staticText61, 0, wx.ALL, 5 )
		
		fgSizer31 = wx.FlexGridSizer( 5, 11, 0, 0 )
		fgSizer31.SetFlexibleDirection( wx.BOTH )
		fgSizer31.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		
		fgSizer31.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText101 = wx.StaticText( self.smHoloeyePluto, wx.ID_ANY, u"Block", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText101.Wrap( -1 )
		fgSizer31.Add( self.m_staticText101, 0, wx.ALL, 5 )
		
		self.m_staticText91 = wx.StaticText( self.smHoloeyePluto, wx.ID_ANY, u"Type", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText91.Wrap( -1 )
		fgSizer31.Add( self.m_staticText91, 0, wx.ALIGN_CENTER_HORIZONTAL|wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		
		fgSizer31.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer31.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer31.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer31.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer31.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer31.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer31.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer31.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText71 = wx.StaticText( self.smHoloeyePluto, wx.ID_ANY, u"2P Exc.", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText71.Wrap( -1 )
		fgSizer31.Add( self.m_staticText71, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.cb_smHp2PBlockbySLM = wx.CheckBox( self.smHoloeyePluto, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer31.Add( self.cb_smHp2PBlockbySLM, 0, wx.ALIGN_CENTER_HORIZONTAL|wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		c_smHp2PTypeChoices = [ u"constant", u"grating", u"miserbAxicon", u"miserbLens", u"miserbLGLens", u"miserbSectBesselLP" ]
		self.c_smHp2PType = wx.Choice( self.smHoloeyePluto, wx.ID_ANY, wx.DefaultPosition, wx.Size( 100,-1 ), c_smHp2PTypeChoices, 0 )
		self.c_smHp2PType.SetSelection( 2 )
		fgSizer31.Add( self.c_smHp2PType, 0, wx.ALIGN_CENTER|wx.ALIGN_CENTER_VERTICAL|wx.ALL|wx.EXPAND, 0 )
		
		self.m_staticText112 = wx.StaticText( self.smHoloeyePluto, wx.ID_ANY, u"Center (x/y)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText112.Wrap( -1 )
		fgSizer31.Add( self.m_staticText112, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHp2PCenterX = wx.TextCtrl( self.smHoloeyePluto, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer31.Add( self.tc_smHp2PCenterX, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.tc_smHp2PCenterY = wx.TextCtrl( self.smHoloeyePluto, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer31.Add( self.tc_smHp2PCenterY, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.m_staticText122 = wx.StaticText( self.smHoloeyePluto, wx.ID_ANY, u"Grating (px/py)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText122.Wrap( -1 )
		fgSizer31.Add( self.m_staticText122, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHp2PPx = wx.TextCtrl( self.smHoloeyePluto, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer31.Add( self.tc_smHp2PPx, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.tc_smHp2PPy = wx.TextCtrl( self.smHoloeyePluto, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer31.Add( self.tc_smHp2PPy, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.m_staticText132 = wx.StaticText( self.smHoloeyePluto, wx.ID_ANY, u"Offset (·Pi)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText132.Wrap( -1 )
		fgSizer31.Add( self.m_staticText132, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHp2POffset = wx.TextCtrl( self.smHoloeyePluto, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer31.Add( self.tc_smHp2POffset, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		
		fgSizer31.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer31.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText14111 = wx.StaticText( self.smHoloeyePluto, wx.ID_ANY, u"Axicon Parameters:", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText14111.Wrap( -1 )
		fgSizer31.Add( self.m_staticText14111, 0, wx.ALL, 5 )
		
		self.m_staticText152 = wx.StaticText( self.smHoloeyePluto, wx.ID_ANY, u"Period", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText152.Wrap( -1 )
		fgSizer31.Add( self.m_staticText152, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHp2PPAx = wx.TextCtrl( self.smHoloeyePluto, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer31.Add( self.tc_smHp2PPAx, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		
		fgSizer31.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText162 = wx.StaticText( self.smHoloeyePluto, wx.ID_ANY, u"Mask Radii (rI/rO)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText162.Wrap( -1 )
		fgSizer31.Add( self.m_staticText162, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHp2PRi = wx.TextCtrl( self.smHoloeyePluto, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer31.Add( self.tc_smHp2PRi, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.tc_smHp2PRo = wx.TextCtrl( self.smHoloeyePluto, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer31.Add( self.tc_smHp2PRo, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.m_staticText172 = wx.StaticText( self.smHoloeyePluto, wx.ID_ANY, u"Charge", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText172.Wrap( -1 )
		fgSizer31.Add( self.m_staticText172, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHp2PCharge = wx.TextCtrl( self.smHoloeyePluto, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer31.Add( self.tc_smHp2PCharge, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		
		fgSizer31.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer31.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText182 = wx.StaticText( self.smHoloeyePluto, wx.ID_ANY, u"Lens Parameters:", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText182.Wrap( -1 )
		fgSizer31.Add( self.m_staticText182, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.m_staticText192 = wx.StaticText( self.smHoloeyePluto, wx.ID_ANY, u"Max. Phase (·Pi)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText192.Wrap( -1 )
		fgSizer31.Add( self.m_staticText192, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHp2PLensPhase = wx.TextCtrl( self.smHoloeyePluto, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer31.Add( self.tc_smHp2PLensPhase, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		
		fgSizer31.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText212 = wx.StaticText( self.smHoloeyePluto, wx.ID_ANY, u"Lens / Mask Radius", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText212.Wrap( -1 )
		fgSizer31.Add( self.m_staticText212, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHp2PRLens = wx.TextCtrl( self.smHoloeyePluto, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer31.Add( self.tc_smHp2PRLens, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.tc_smHp2PRMask = wx.TextCtrl( self.smHoloeyePluto, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer31.Add( self.tc_smHp2PRMask, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText202 = wx.StaticText( self.smHoloeyePluto, wx.ID_ANY, u"LP Radius", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText202.Wrap( -1 )
		fgSizer31.Add( self.m_staticText202, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHp2PRlp = wx.TextCtrl( self.smHoloeyePluto, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer31.Add( self.tc_smHp2PRlp, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		fgSizer28.Add( fgSizer31, 1, wx.EXPAND, 5 )
		
		fgSizer41 = wx.FlexGridSizer( 1, 5, 0, 0 )
		fgSizer41.SetFlexibleDirection( wx.BOTH )
		fgSizer41.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		
		fgSizer41.AddSpacer( ( 52, 0), 1, wx.EXPAND, 5 )
		
		self.cb_smApplyCorrHoloHo = wx.CheckBox( self.smHoloeyePluto, wx.ID_ANY, u"Apply Correction", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer41.Add( self.cb_smApplyCorrHoloHo, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		
		fgSizer41.AddSpacer( ( 280, 0), 1, wx.EXPAND, 5 )
		
		self.cb_smHpAutoApplyHo = wx.CheckBox( self.smHoloeyePluto, wx.ID_ANY, u"Apply on 'Enter' key", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.cb_smHpAutoApplyHo.SetValue(True) 
		fgSizer41.Add( self.cb_smHpAutoApplyHo, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.b_smHpGenerateHo = wx.Button( self.smHoloeyePluto, wx.ID_ANY, u"Generate", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer41.Add( self.b_smHpGenerateHo, 0, wx.ALL, 5 )
		
		fgSizer28.Add( fgSizer41, 1, wx.EXPAND, 5 )
		
		bSizer21 = wx.BoxSizer( wx.VERTICAL )
		
		self.b_AddHolo21 = wx.Button( self.smHoloeyePluto, wx.ID_ANY, u"Add to Measurement", wx.DefaultPosition, wx.DefaultSize, 0 )
		bSizer21.Add( self.b_AddHolo21, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		fgSizer28.Add( bSizer21, 1, wx.EXPAND, 5 )
		
		self.smHoloeyePluto.SetSizer( fgSizer28 )
		self.smHoloeyePluto.Layout()
		fgSizer28.Fit( self.smHoloeyePluto )
		self.smMainNotebook.AddPage( self.smHoloeyePluto, u"Holoeye Pluto", False )
		self.smAlignmentPanel = wx.Panel( self.smMainNotebook, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		fgSizer5 = wx.FlexGridSizer( 2, 1, 0, 0 )
		fgSizer5.SetFlexibleDirection( wx.BOTH )
		fgSizer5.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticline21 = wx.StaticLine( self.smAlignmentPanel, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer5.Add( self.m_staticline21, 0, wx.BOTTOM|wx.EXPAND|wx.TOP, 5 )
		
		self.m_staticText14 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"XZ-Plane", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText14.Wrap( -1 )
		self.m_staticText14.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer5.Add( self.m_staticText14, 0, wx.ALL, 5 )
		
		fgSizer6 = wx.FlexGridSizer( 2, 8, 0, 0 )
		fgSizer6.SetFlexibleDirection( wx.BOTH )
		fgSizer6.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText42 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Avg. Frames", wx.DefaultPosition, wx.Size( 70,-1 ), wx.ALIGN_RIGHT )
		self.m_staticText42.Wrap( -1 )
		fgSizer6.Add( self.m_staticText42, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlXZAvgFrames = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer6.Add( self.tc_smAlXZAvgFrames, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText43 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Avg. Mapping", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText43.Wrap( -1 )
		fgSizer6.Add( self.m_staticText43, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlXZAvgMapping = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer6.Add( self.tc_smAlXZAvgMapping, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText44 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Iterations", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText44.Wrap( -1 )
		fgSizer6.Add( self.m_staticText44, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlXZIterations = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer6.Add( self.tc_smAlXZIterations, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText45 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Int. Threshold", wx.DefaultPosition, wx.Size( 70,-1 ), 0 )
		self.m_staticText45.Wrap( -1 )
		fgSizer6.Add( self.m_staticText45, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlXZIntThresh = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer6.Add( self.tc_smAlXZIntThresh, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText81 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Results:", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText81.Wrap( -1 )
		self.m_staticText81.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer6.Add( self.m_staticText81, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.m_staticText49 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Exc.:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText49.Wrap( -1 )
		self.m_staticText49.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer6.Add( self.m_staticText49, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.m_staticText46 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Center x0 (px)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText46.Wrap( -1 )
		fgSizer6.Add( self.m_staticText46, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlXZCentEx = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_READONLY )
		fgSizer6.Add( self.tc_smAlXZCentEx, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText47 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Slope m (·1e-3)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText47.Wrap( -1 )
		fgSizer6.Add( self.m_staticText47, 0, wx.ALL, 5 )
		
		self.tc_smAlXZSlopeEx = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_READONLY )
		fgSizer6.Add( self.tc_smAlXZSlopeEx, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.b_smAlXZGetCMEx = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Get c+m", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer6.Add( self.b_smAlXZGetCMEx, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.b_smAlXZAutoAlEx = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Auto Align", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer6.Add( self.b_smAlXZAutoAlEx, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		
		fgSizer6.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText491 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"STED:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText491.Wrap( -1 )
		self.m_staticText491.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer6.Add( self.m_staticText491, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.m_staticText461 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Center x0 (px)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText461.Wrap( -1 )
		fgSizer6.Add( self.m_staticText461, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlXZCentSted = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_READONLY )
		fgSizer6.Add( self.tc_smAlXZCentSted, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText471 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Slope m (·1e-3)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText471.Wrap( -1 )
		fgSizer6.Add( self.m_staticText471, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlXZSlopeSted = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_READONLY )
		fgSizer6.Add( self.tc_smAlXZSlopeSted, 0, wx.ALL, 0 )
		
		self.b_smAlXZGetCMSted = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Get c+m", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer6.Add( self.b_smAlXZGetCMSted, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.b_smAlXZAutoAlSted = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Auto Align", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer6.Add( self.b_smAlXZAutoAlSted, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		
		fgSizer6.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText4912 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"2P:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText4912.Wrap( -1 )
		self.m_staticText4912.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer6.Add( self.m_staticText4912, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.m_staticText4612 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Center x0 (px)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText4612.Wrap( -1 )
		fgSizer6.Add( self.m_staticText4612, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlXZCent2P = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_READONLY )
		fgSizer6.Add( self.tc_smAlXZCent2P, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText4712 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Slope m (·1e-3)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText4712.Wrap( -1 )
		fgSizer6.Add( self.m_staticText4712, 0, wx.ALIGN_CENTER|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlXZSlope2P = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_READONLY )
		fgSizer6.Add( self.tc_smAlXZSlope2P, 0, wx.ALL, 0 )
		
		self.b_smAlXZGetCM2P = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Get c+m", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer6.Add( self.b_smAlXZGetCM2P, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.b_smAlXZAutoAl2P = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Auto Align", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer6.Add( self.b_smAlXZAutoAl2P, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		fgSizer5.Add( fgSizer6, 1, wx.EXPAND, 5 )
		
		self.m_staticline211 = wx.StaticLine( self.smAlignmentPanel, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer5.Add( self.m_staticline211, 0, wx.BOTTOM|wx.EXPAND|wx.TOP, 5 )
		
		self.m_staticText142 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"YZ-Plane", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText142.Wrap( -1 )
		self.m_staticText142.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer5.Add( self.m_staticText142, 0, wx.ALL, 5 )
		
		fgSizer62 = wx.FlexGridSizer( 2, 8, 0, 0 )
		fgSizer62.SetFlexibleDirection( wx.BOTH )
		fgSizer62.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText421 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Avg. Frames", wx.DefaultPosition, wx.Size( 70,-1 ), wx.ALIGN_RIGHT )
		self.m_staticText421.Wrap( -1 )
		fgSizer62.Add( self.m_staticText421, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlYZAvgFrames = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer62.Add( self.tc_smAlYZAvgFrames, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText431 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Avg. Mapping", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText431.Wrap( -1 )
		fgSizer62.Add( self.m_staticText431, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlYZAvgMapping = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer62.Add( self.tc_smAlYZAvgMapping, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText441 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Iterations", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText441.Wrap( -1 )
		fgSizer62.Add( self.m_staticText441, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlYZIterations = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer62.Add( self.tc_smAlYZIterations, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		
		fgSizer62.AddSpacer( ( 80, 0), 1, wx.EXPAND, 5 )
		
		self.b_smAlYZSliceStack = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Slice Stack", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer62.Add( self.b_smAlYZSliceStack, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText79 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Scan (+/- um)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText79.Wrap( -1 )
		fgSizer62.Add( self.m_staticText79, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlYZyScanRange = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer62.Add( self.tc_smAlYZyScanRange, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText791 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"1/fMin (px)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText791.Wrap( -1 )
		fgSizer62.Add( self.m_staticText791, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlYZfMin = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer62.Add( self.tc_smAlYZfMin, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText80 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"1/fMax (px)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText80.Wrap( -1 )
		fgSizer62.Add( self.m_staticText80, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlYZfMax = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer62.Add( self.tc_smAlYZfMax, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText451 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Cont. Thresh.", wx.DefaultPosition, wx.Size( -1,-1 ), wx.ALIGN_RIGHT )
		self.m_staticText451.Wrap( -1 )
		fgSizer62.Add( self.m_staticText451, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlYZContThresh = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer62.Add( self.tc_smAlYZContThresh, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText811 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Results:", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText811.Wrap( -1 )
		self.m_staticText811.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer62.Add( self.m_staticText811, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.m_staticText492 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Exc.:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText492.Wrap( -1 )
		self.m_staticText492.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer62.Add( self.m_staticText492, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.m_staticText462 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Center y0 (px)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText462.Wrap( -1 )
		fgSizer62.Add( self.m_staticText462, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlYZCentEx = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_READONLY )
		fgSizer62.Add( self.tc_smAlYZCentEx, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText472 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Slope m (·1e-3)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText472.Wrap( -1 )
		fgSizer62.Add( self.m_staticText472, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlYZSlopeEx = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_READONLY )
		fgSizer62.Add( self.tc_smAlYZSlopeEx, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.b_smAlYZGetCMEx = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Get c+m", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer62.Add( self.b_smAlYZGetCMEx, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.b_smAlYZAutoAlEx = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Auto Align", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer62.Add( self.b_smAlYZAutoAlEx, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		
		fgSizer62.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText4911 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"STED:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText4911.Wrap( -1 )
		self.m_staticText4911.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer62.Add( self.m_staticText4911, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.m_staticText4611 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Center y0 (px)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText4611.Wrap( -1 )
		fgSizer62.Add( self.m_staticText4611, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlYZCentSted = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_READONLY )
		fgSizer62.Add( self.tc_smAlYZCentSted, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText4711 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Slope m (·1e-3)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText4711.Wrap( -1 )
		fgSizer62.Add( self.m_staticText4711, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smAlYZSlopeSted = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_READONLY )
		fgSizer62.Add( self.tc_smAlYZSlopeSted, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.b_smAlYZGetCMSted = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Get c+m", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer62.Add( self.b_smAlYZGetCMSted, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.b_smAlYZAutoAlSted = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Auto Align", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer62.Add( self.b_smAlYZAutoAlSted, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		
		fgSizer62.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText49111 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"2P:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText49111.Wrap( -1 )
		self.m_staticText49111.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer62.Add( self.m_staticText49111, 0, wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.m_staticText46111 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Center y0 (px)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText46111.Wrap( -1 )
		fgSizer62.Add( self.m_staticText46111, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.tc_smAlYZCent2P = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_READONLY )
		fgSizer62.Add( self.tc_smAlYZCent2P, 0, wx.ALIGN_CENTER|wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.m_staticText47111 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Slope m (·1e-3)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText47111.Wrap( -1 )
		fgSizer62.Add( self.m_staticText47111, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.tc_smAlYZSlope2P = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_READONLY )
		fgSizer62.Add( self.tc_smAlYZSlope2P, 0, wx.ALIGN_CENTER|wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.b_smAlYZGetCM2P = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Get c+m", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer62.Add( self.b_smAlYZGetCM2P, 0, wx.ALIGN_CENTER|wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.b_smAlYZAutoAl2P = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Auto Align", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer62.Add( self.b_smAlYZAutoAl2P, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
	##########	
		fgSizer5.Add( fgSizer62, 1, wx.EXPAND, 5 )
		
		self.m_staticline2111 = wx.StaticLine( self.smAlignmentPanel, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer5.Add( self.m_staticline2111, 0, wx.BOTTOM|wx.EXPAND|wx.TOP, 5 )
		
		self.m_staticText1421 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"BFP-Ring", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText1421.Wrap( -1 )
		self.m_staticText1421.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer5.Add( self.m_staticText1421, 0, wx.ALL, 5 )
		
		fgSizer62 = wx.FlexGridSizer( 2, 8, 0, 0 )
		fgSizer62.SetFlexibleDirection( wx.BOTH )
		fgSizer62.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		
		self.m_staticText422 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Avg. Ring Frames", wx.DefaultPosition, wx.Size( 70,-1 ), wx.ALIGN_RIGHT )
		self.m_staticText422.Wrap( -1 )
		fgSizer62.Add( self.m_staticText422, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_ringAvgFrames = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer62.Add( self.tc_ringAvgFrames, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText421 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Int. Threshold", wx.DefaultPosition, wx.Size( 70,-1 ), wx.ALIGN_RIGHT )
		self.m_staticText421.Wrap( -1 )
		fgSizer62.Add( self.m_staticText421, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_ringThreshold = wx.TextCtrl( self.smAlignmentPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer62.Add( self.tc_ringThreshold, 0, wx.ALIGN_CENTER|wx.ALL, 0 )

		self.b_smSaveAlignedRing = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Get Aligned Ring", wx.DefaultPosition, wx.Size( 120,-1 ), 0 )
		fgSizer62.Add( self.b_smSaveAlignedRing, 0, wx.ALIGN_CENTER|wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.b_smAlignRing = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Start Ring Alignment", wx.DefaultPosition, wx.Size( 120,-1 ), 0 )
		fgSizer62.Add( self.b_smAlignRing, 0, wx.ALIGN_CENTER|wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
				
	#############
		fgSizer5.Add( fgSizer62, 1, wx.EXPAND, 5 )
		
		self.m_staticline2111 = wx.StaticLine( self.smAlignmentPanel, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer5.Add( self.m_staticline2111, 0, wx.BOTTOM|wx.EXPAND|wx.TOP, 5 )
		
		fgSizer8 = wx.FlexGridSizer( 2, 2, 0, 0 )
		fgSizer8.SetFlexibleDirection( wx.BOTH )
		fgSizer8.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.t_smAlRunning = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"alignment not running", wx.DefaultPosition, wx.Size( 457,-1 ), wx.ALIGN_CENTRE|wx.ST_NO_AUTORESIZE )
		self.t_smAlRunning.Wrap( -1 )
		self.t_smAlRunning.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 90, False, wx.EmptyString ) )
		
		fgSizer8.Add( self.t_smAlRunning, 0, wx.ALIGN_CENTER|wx.ALIGN_CENTER_HORIZONTAL|wx.ALL|wx.EXPAND, 5 )
		
		self.b_smAlAbort = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Abort AutoAlign", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer8.Add( self.b_smAlAbort, 0, wx.ALIGN_RIGHT|wx.ALL, 0 )
		
		fgSizer5.Add( fgSizer8, 1, wx.EXPAND, 5 )
		
		self.m_staticline21111 = wx.StaticLine( self.smAlignmentPanel, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer5.Add( self.m_staticline21111, 0, wx.BOTTOM|wx.EXPAND|wx.TOP, 5 )
		
		self.smAlignmentPanel.SetSizer( fgSizer5 )
		self.smAlignmentPanel.Layout()
		fgSizer5.Fit( self.smAlignmentPanel )
		self.smMainNotebook.AddPage( self.smAlignmentPanel, u"Alignment Fluo", False )
		self.m_panel4 = wx.Panel( self.smMainNotebook, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		fgSizer9 = wx.FlexGridSizer( 2, 1, 0, 0 )
		fgSizer9.SetFlexibleDirection( wx.BOTH )
		fgSizer9.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticline212 = wx.StaticLine( self.m_panel4, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer9.Add( self.m_staticline212, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.m_staticText143 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"BFP Outline", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText143.Wrap( -1 )
		self.m_staticText143.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer9.Add( self.m_staticText143, 0, wx.ALL, 5 )
		
		fgSizer61 = wx.FlexGridSizer( 2, 8, 0, 0 )
		fgSizer61.SetFlexibleDirection( wx.BOTH )
		fgSizer61.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.cb_csBFPShowEll = wx.CheckBox( self.m_panel4, wx.ID_ANY, u"Show Ellipse", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.cb_csBFPShowEll.SetValue(True) 
		fgSizer61.Add( self.cb_csBFPShowEll, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.cb_csBFPKeepEll = wx.CheckBox( self.m_panel4, wx.ID_ANY, u"Keep Outline", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.cb_csBFPKeepEll.SetValue(True) 
		fgSizer61.Add( self.cb_csBFPKeepEll, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		
		fgSizer61.AddSpacer( ( 77, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText422 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Int. Threshold", wx.DefaultPosition, wx.Size( 70,-1 ), wx.ALIGN_RIGHT )
		self.m_staticText422.Wrap( -1 )
		fgSizer61.Add( self.m_staticText422, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_csBFPIntThresh = wx.TextCtrl( self.m_panel4, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer61.Add( self.tc_csBFPIntThresh, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.b_csBFPFitStart = wx.Button( self.m_panel4, wx.ID_ANY, u"Start Fit", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer61.Add( self.b_csBFPFitStart, 0, wx.RIGHT, 5 )
		
		self.b_csBFPFitStop = wx.Button( self.m_panel4, wx.ID_ANY, u"Stop Fit", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer61.Add( self.b_csBFPFitStop, 0, wx.ALIGN_CENTER|wx.RIGHT, 5 )
		
		self.t_csBFPState = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Fit not active", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_CENTRE|wx.ST_NO_AUTORESIZE )
		self.t_csBFPState.Wrap( -1 )
		fgSizer61.Add( self.t_csBFPState, 0, wx.ALIGN_CENTER|wx.ALIGN_CENTER_HORIZONTAL|wx.ALL|wx.EXPAND, 5 )
		
		fgSizer9.Add( fgSizer61, 1, wx.EXPAND, 5 )
		
		fgSizer38 = wx.FlexGridSizer( 2, 2, 0, 0 )
		fgSizer38.SetFlexibleDirection( wx.BOTH )
		fgSizer38.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText8812 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Last results:", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		self.m_staticText8812.Wrap( -1 )
		fgSizer38.Add( self.m_staticText8812, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tc_csBFPResInfo = wx.TextCtrl( self.m_panel4, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 510,-1 ), wx.TE_READONLY )
		self.tc_csBFPResInfo.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_ACTIVEBORDER ) )
		
		fgSizer38.Add( self.tc_csBFPResInfo, 0, wx.ALIGN_CENTER|wx.LEFT|wx.RIGHT, 5 )
		
		fgSizer9.Add( fgSizer38, 1, wx.EXPAND, 5 )
		
		self.m_staticline2121 = wx.StaticLine( self.m_panel4, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer9.Add( self.m_staticline2121, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.m_staticText1431 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Ellipse Fit, Excitation", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText1431.Wrap( -1 )
		self.m_staticText1431.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer9.Add( self.m_staticText1431, 0, wx.ALL, 5 )
		
		fgSizer611 = wx.FlexGridSizer( 2, 8, 0, 0 )
		fgSizer611.SetFlexibleDirection( wx.BOTH )
		fgSizer611.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.cb_csBFPExShowEll = wx.CheckBox( self.m_panel4, wx.ID_ANY, u"Show Ellipse", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.cb_csBFPExShowEll.SetValue(True) 
		fgSizer611.Add( self.cb_csBFPExShowEll, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.cb_csBFPExKeepEll = wx.CheckBox( self.m_panel4, wx.ID_ANY, u"Keep Outline", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.cb_csBFPExKeepEll.SetValue(True) 
		fgSizer611.Add( self.cb_csBFPExKeepEll, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.cb_csBFPExKeepRef = wx.CheckBox( self.m_panel4, wx.ID_ANY, u"Keep Ref.", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.cb_csBFPExKeepRef.SetValue(True) 
		fgSizer611.Add( self.cb_csBFPExKeepRef, 0, wx.ALL, 5 )
		
		self.m_staticText4221 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Int. Threshold", wx.DefaultPosition, wx.Size( 70,-1 ), wx.ALIGN_RIGHT )
		self.m_staticText4221.Wrap( -1 )
		fgSizer611.Add( self.m_staticText4221, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_csBFPExIntThresh = wx.TextCtrl( self.m_panel4, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer611.Add( self.tc_csBFPExIntThresh, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.b_csBFPExFitStart = wx.Button( self.m_panel4, wx.ID_ANY, u"Start Fit", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer611.Add( self.b_csBFPExFitStart, 0, wx.RIGHT, 5 )
		
		self.b_csBFPExFitStop = wx.Button( self.m_panel4, wx.ID_ANY, u"Stop Fit", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer611.Add( self.b_csBFPExFitStop, 0, wx.RIGHT, 5 )
		
		self.t_csBFPExState = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Fit not active", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_CENTRE|wx.ST_NO_AUTORESIZE )
		self.t_csBFPExState.Wrap( -1 )
		fgSizer611.Add( self.t_csBFPExState, 0, wx.ALIGN_CENTER|wx.ALL|wx.EXPAND, 5 )
		
		
		fgSizer611.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		fgSizer9.Add( fgSizer611, 1, wx.EXPAND, 5 )
		
		fgSizer39 = wx.FlexGridSizer( 2, 3, 0, 0 )
		fgSizer39.SetFlexibleDirection( wx.BOTH )
		fgSizer39.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText88112 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Reference:", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		self.m_staticText88112.Wrap( -1 )
		fgSizer39.Add( self.m_staticText88112, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tc_csBFPExResRefInfo = wx.TextCtrl( self.m_panel4, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 510,-1 ), wx.TE_READONLY )
		self.tc_csBFPExResRefInfo.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_ACTIVEBORDER ) )
		
		fgSizer39.Add( self.tc_csBFPExResRefInfo, 0, wx.ALIGN_CENTER|wx.LEFT|wx.RIGHT, 5 )
		
		self.b_csBFPExStoreRef = wx.Button( self.m_panel4, wx.ID_ANY, u"Store", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer39.Add( self.b_csBFPExStoreRef, 0, wx.ALIGN_CENTER, 5 )
		
		fgSizer9.Add( fgSizer39, 1, wx.EXPAND, 5 )
		
		fgSizer40 = wx.FlexGridSizer( 2, 2, 0, 0 )
		fgSizer40.SetFlexibleDirection( wx.BOTH )
		fgSizer40.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText881111 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Last results:", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		self.m_staticText881111.Wrap( -1 )
		fgSizer40.Add( self.m_staticText881111, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tc_csBFPExResInfo = wx.TextCtrl( self.m_panel4, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 510,-1 ), wx.TE_READONLY )
		self.tc_csBFPExResInfo.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_ACTIVEBORDER ) )
		
		fgSizer40.Add( self.tc_csBFPExResInfo, 0, wx.ALIGN_CENTER|wx.LEFT|wx.RIGHT, 5 )
		
		fgSizer9.Add( fgSizer40, 1, wx.EXPAND, 5 )
		
		self.m_staticline2122 = wx.StaticLine( self.m_panel4, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer9.Add( self.m_staticline2122, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.m_staticText14311 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Ellipse Fit, STED", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText14311.Wrap( -1 )
		self.m_staticText14311.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer9.Add( self.m_staticText14311, 0, wx.ALL, 5 )
		
		fgSizer6111 = wx.FlexGridSizer( 2, 8, 0, 0 )
		fgSizer6111.SetFlexibleDirection( wx.BOTH )
		fgSizer6111.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.cb_csBFPStedShowEll = wx.CheckBox( self.m_panel4, wx.ID_ANY, u"Show Ellipse", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.cb_csBFPStedShowEll.SetValue(True) 
		fgSizer6111.Add( self.cb_csBFPStedShowEll, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.cb_csBFPStedKeepEll = wx.CheckBox( self.m_panel4, wx.ID_ANY, u"Keep Outline", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.cb_csBFPStedKeepEll.SetValue(True) 
		fgSizer6111.Add( self.cb_csBFPStedKeepEll, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.cb_csBFPStedKeepRef = wx.CheckBox( self.m_panel4, wx.ID_ANY, u"Keep Ref.", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.cb_csBFPStedKeepRef.SetValue(True) 
		fgSizer6111.Add( self.cb_csBFPStedKeepRef, 0, wx.ALL, 5 )
		
		self.m_staticText42211 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Int. Threshold", wx.DefaultPosition, wx.Size( 70,-1 ), wx.ALIGN_RIGHT )
		self.m_staticText42211.Wrap( -1 )
		fgSizer6111.Add( self.m_staticText42211, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_csBFPStedIntThresh = wx.TextCtrl( self.m_panel4, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer6111.Add( self.tc_csBFPStedIntThresh, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.b_csBFPStedFitStart = wx.Button( self.m_panel4, wx.ID_ANY, u"Start Fit", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer6111.Add( self.b_csBFPStedFitStart, 0, wx.RIGHT, 5 )
		
		self.b_csBFPStedFitStop = wx.Button( self.m_panel4, wx.ID_ANY, u"Stop Fit", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer6111.Add( self.b_csBFPStedFitStop, 0, wx.RIGHT, 5 )
		
		self.t_csBFPStedState = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Fit not active", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_CENTRE|wx.ST_NO_AUTORESIZE )
		self.t_csBFPStedState.Wrap( -1 )
		fgSizer6111.Add( self.t_csBFPStedState, 0, wx.ALIGN_CENTER|wx.ALL|wx.EXPAND, 5 )
		
		
		fgSizer6111.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		fgSizer9.Add( fgSizer6111, 1, wx.EXPAND, 5 )
		
		fgSizer391 = wx.FlexGridSizer( 2, 3, 0, 0 )
		fgSizer391.SetFlexibleDirection( wx.BOTH )
		fgSizer391.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText881121 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Reference:", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		self.m_staticText881121.Wrap( -1 )
		fgSizer391.Add( self.m_staticText881121, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tc_csBFPStedResRefInfo = wx.TextCtrl( self.m_panel4, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 510,-1 ), wx.TE_READONLY )
		self.tc_csBFPStedResRefInfo.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_ACTIVEBORDER ) )
		
		fgSizer391.Add( self.tc_csBFPStedResRefInfo, 0, wx.ALIGN_CENTER|wx.LEFT|wx.RIGHT, 5 )
		
		self.b_csBFPStedStoreRef = wx.Button( self.m_panel4, wx.ID_ANY, u"Store", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		fgSizer391.Add( self.b_csBFPStedStoreRef, 0, wx.ALIGN_CENTER, 5 )
		
		fgSizer9.Add( fgSizer391, 1, wx.EXPAND, 5 )
		
		fgSizer401 = wx.FlexGridSizer( 2, 2, 0, 0 )
		fgSizer401.SetFlexibleDirection( wx.BOTH )
		fgSizer401.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText8811111 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"Last results:", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		self.m_staticText8811111.Wrap( -1 )
		fgSizer401.Add( self.m_staticText8811111, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tc_csBFPStedResInfo = wx.TextCtrl( self.m_panel4, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 510,-1 ), wx.TE_READONLY )
		self.tc_csBFPStedResInfo.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_ACTIVEBORDER ) )
		
		fgSizer401.Add( self.tc_csBFPStedResInfo, 0, wx.ALIGN_CENTER|wx.LEFT|wx.RIGHT, 5 )
		
		fgSizer9.Add( fgSizer401, 1, wx.EXPAND, 5 )
		
		self.m_panel4.SetSizer( fgSizer9 )
		self.m_panel4.Layout()
		fgSizer9.Fit( self.m_panel4 )
		self.smMainNotebook.AddPage( self.m_panel4, u"CamScat BFP", False )
		self.smMeasCtrl = wx.Panel( self.smMainNotebook, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		fgSizer181 = wx.FlexGridSizer( 1, 2, 0, 0 )
		fgSizer181.SetFlexibleDirection( wx.BOTH )
		fgSizer181.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		fgSizer18 = wx.FlexGridSizer( 2, 1, 0, 0 )
		fgSizer18.SetFlexibleDirection( wx.BOTH )
		fgSizer18.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticline2123 = wx.StaticLine( self.smMeasCtrl, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer18.Add( self.m_staticline2123, 0, wx.BOTTOM|wx.EXPAND|wx.TOP, 5 )
		
		self.m_staticText144 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Translation Stage Control", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText144.Wrap( -1 )
		self.m_staticText144.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer18.Add( self.m_staticText144, 0, wx.ALL, 5 )
		
		fgSizer612 = wx.FlexGridSizer( 2, 6, 0, 0 )
		fgSizer612.SetFlexibleDirection( wx.BOTH )
		fgSizer612.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		
		fgSizer612.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText4222 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"y (µm)", wx.DefaultPosition, wx.Size( 70,-1 ), wx.ALIGN_CENTRE|wx.ALIGN_RIGHT )
		self.m_staticText4222.Wrap( -1 )
		fgSizer612.Add( self.m_staticText4222, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.m_staticText42221 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"z (µm)", wx.DefaultPosition, wx.Size( 70,-1 ), wx.ALIGN_CENTRE|wx.ALIGN_RIGHT )
		self.m_staticText42221.Wrap( -1 )
		fgSizer612.Add( self.m_staticText42221, 0, wx.ALL, 5 )
		
		self.m_staticText42222 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"x (µm)", wx.DefaultPosition, wx.Size( 70,-1 ), wx.ALIGN_CENTRE|wx.ALIGN_RIGHT )
		self.m_staticText42222.Wrap( -1 )
		fgSizer612.Add( self.m_staticText42222, 0, wx.ALL, 5 )
		
		
		fgSizer612.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		
		fgSizer612.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText104 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Start", wx.DefaultPosition, wx.Size( 55,-1 ), wx.ALIGN_RIGHT )
		self.m_staticText104.Wrap( -1 )
		fgSizer612.Add( self.m_staticText104, 0, wx.ALIGN_CENTER|wx.LEFT|wx.RIGHT, 5 )
		
		self.tc_stageStartX = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 80,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer612.Add( self.tc_stageStartX, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.tc_stageStartY = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 80,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer612.Add( self.tc_stageStartY, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.tc_stageStartZ = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 80,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer612.Add( self.tc_stageStartZ, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.b_stageTakeStart = wx.Button( self.smMeasCtrl, wx.ID_ANY, u"Take Start", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer612.Add( self.b_stageTakeStart, 0, wx.ALIGN_CENTER|wx.LEFT|wx.RIGHT, 5 )
		
		
		fgSizer612.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText105 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Stop", wx.DefaultPosition, wx.Size( 55,-1 ), wx.ALIGN_RIGHT )
		self.m_staticText105.Wrap( -1 )
		fgSizer612.Add( self.m_staticText105, 0, wx.ALIGN_CENTER|wx.LEFT|wx.RIGHT, 5 )
		
		self.tc_stageStopX = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 80,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer612.Add( self.tc_stageStopX, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.tc_stageStopY = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 80,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer612.Add( self.tc_stageStopY, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.tc_stageStopZ = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 80,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer612.Add( self.tc_stageStopZ, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.b_stageTakeStop = wx.Button( self.smMeasCtrl, wx.ID_ANY, u"Take Stop", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer612.Add( self.b_stageTakeStop, 0, wx.ALIGN_CENTER|wx.LEFT|wx.RIGHT, 5 )
		
		
		fgSizer612.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText106 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Delta", wx.DefaultPosition, wx.Size( 55,-1 ), wx.ALIGN_RIGHT )
		self.m_staticText106.Wrap( -1 )
		fgSizer612.Add( self.m_staticText106, 0, wx.ALIGN_CENTER|wx.LEFT|wx.RIGHT, 5 )
		
		self.tc_stageDeltaX = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 80,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer612.Add( self.tc_stageDeltaX, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.tc_stageDeltaY = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 80,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer612.Add( self.tc_stageDeltaY, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.tc_stageDeltaZ = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 80,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer612.Add( self.tc_stageDeltaZ, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.m_staticText107 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"# Steps", wx.DefaultPosition, wx.Size( 60,-1 ), wx.ALIGN_RIGHT )
		self.m_staticText107.Wrap( -1 )
		fgSizer612.Add( self.m_staticText107, 0, wx.ALIGN_CENTER|wx.RIGHT, 5 )
		
		self.tc_stageSteps = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer612.Add( self.tc_stageSteps, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		fgSizer18.Add( fgSizer612, 1, wx.EXPAND, 5 )
		
		self.m_staticline21231 = wx.StaticLine( self.smMeasCtrl, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer18.Add( self.m_staticline21231, 0, wx.BOTTOM|wx.EXPAND|wx.TOP, 5 )
		
#		self.m_staticText1441 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Galvo Control", wx.DefaultPosition, wx.DefaultSize, 0 )
#		self.m_staticText1441.Wrap( -1 )
#		self.m_staticText1441.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
#		
#		fgSizer18.Add( self.m_staticText1441, 0, wx.ALL, 5 )
#		
		fgSizer6121 = wx.FlexGridSizer( 2, 6, 0, 0 )
		fgSizer6121.SetFlexibleDirection( wx.BOTH )
		fgSizer6121.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
#		
#		self.m_staticText1041 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Start (µm)", wx.DefaultPosition, wx.Size( 55,-1 ), wx.ALIGN_RIGHT )
#		self.m_staticText1041.Wrap( -1 )
#		fgSizer6121.Add( self.m_staticText1041, 0, wx.ALIGN_CENTER|wx.LEFT|wx.RIGHT, 5 )
#		
#		self.tc_galvoStart = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 80,-1 ), wx.TE_PROCESS_ENTER )
#		fgSizer6121.Add( self.tc_galvoStart, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
#		
#		self.b_galvoTakeStart = wx.Button( self.smMeasCtrl, wx.ID_ANY, u"Take Start", wx.DefaultPosition, wx.DefaultSize, 0 )
#		fgSizer6121.Add( self.b_galvoTakeStart, 0, wx.ALIGN_CENTER|wx.LEFT|wx.RIGHT, 5 )
#		
#		self.m_staticText85 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Step Width (µm)", wx.DefaultPosition, wx.DefaultSize, 0 )
#		self.m_staticText85.Wrap( -1 )
#		fgSizer6121.Add( self.m_staticText85, 0, wx.ALL, 5 )
#		
#		self.tc_galvoDeltaSteps = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
#		fgSizer6121.Add( self.tc_galvoDeltaSteps, 0, wx.ALL, 0 )
#		
#		
#		fgSizer6121.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
#		
#		self.m_staticText1051 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Stop (µm)", wx.DefaultPosition, wx.Size( 55,-1 ), wx.ALIGN_RIGHT )
#		self.m_staticText1051.Wrap( -1 )
#		fgSizer6121.Add( self.m_staticText1051, 0, wx.ALIGN_CENTER|wx.LEFT|wx.RIGHT, 5 )
#		
#		self.tc_galvoStop = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 80,-1 ), wx.TE_PROCESS_ENTER )
#		fgSizer6121.Add( self.tc_galvoStop, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
#		
#		self.b_galvoTakeStop = wx.Button( self.smMeasCtrl, wx.ID_ANY, u"Take Stop", wx.DefaultPosition, wx.DefaultSize, 0 )
#		fgSizer6121.Add( self.b_galvoTakeStop, 0, wx.ALIGN_CENTER|wx.LEFT|wx.RIGHT, 5 )
#		
#		self.m_staticText126 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Beams / Image", wx.DefaultPosition, wx.DefaultSize, 0 )
#		self.m_staticText126.Wrap( -1 )
#		fgSizer6121.Add( self.m_staticText126, 0, wx.ALIGN_CENTER|wx.LEFT|wx.RIGHT, 5 )
#		
#		self.tc_galvoBPI = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
#		fgSizer6121.Add( self.tc_galvoBPI, 0, wx.ALL, 0 )
#		
#		
#		fgSizer6121.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
#		
#		
#		fgSizer6121.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
#		
#		self.m_staticText86 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Images / Plane", wx.DefaultPosition, wx.DefaultSize, 0 )
#		self.m_staticText86.Wrap( -1 )
#		fgSizer6121.Add( self.m_staticText86, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
#		
#		self.tc_galvoIPP = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_READONLY )
#		self.tc_galvoIPP.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_ACTIVEBORDER ) )
#		
#		fgSizer6121.Add( self.tc_galvoIPP, 0, wx.ALIGN_CENTER|wx.BOTTOM|wx.TOP, 5 )
#		
#		self.m_staticText87 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Beam Gap (µm)", wx.DefaultPosition, wx.DefaultSize, 0 )
#		self.m_staticText87.Wrap( -1 )
#		fgSizer6121.Add( self.m_staticText87, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
#		
#		self.tc_galvoDeltaBeams = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_READONLY )
#		self.tc_galvoDeltaBeams.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_ACTIVEBORDER ) )
#		
#		fgSizer6121.Add( self.tc_galvoDeltaBeams, 0, wx.BOTTOM|wx.TOP, 5 )
#		
#		fgSizer18.Add( fgSizer6121, 1, wx.EXPAND, 5 )
#		
#		self.m_staticline21232 = wx.StaticLine( self.smMeasCtrl, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
#		fgSizer18.Add( self.m_staticline21232, 0, wx.BOTTOM|wx.EXPAND|wx.TOP, 5 )
		
		self.m_staticText14411 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Camera and Laser Control", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText14411.Wrap( -1 )
		self.m_staticText14411.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer18.Add( self.m_staticText14411, 0, wx.ALL, 5 )
		
		fgSizer61211 = wx.FlexGridSizer( 6, 5, 0, 0 )
		fgSizer61211.SetFlexibleDirection( wx.BOTH )
		fgSizer61211.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText10411 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"t_Exp-488nm (ms)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText10411.Wrap( -1 )
		fgSizer61211.Add( self.m_staticText10411, 0, wx.ALL, 5 )
		
		self.tc_fluoCamExpF = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer61211.Add( self.tc_fluoCamExpF, 0, wx.ALL, 0 )
		
		self.tc_fluoCamExpF_slow = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer61211.Add( self.tc_fluoCamExpF_slow, 0, wx.ALL, 0 )
		
		self.m_staticText104111 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"t_Exp-592nm (ms)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText104111.Wrap( -1 )
		fgSizer61211.Add( self.m_staticText104111, 0, wx.ALL, 5 )
		
		self.tc_fluoCamExpS = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer61211.Add( self.tc_fluoCamExpS, 0, wx.ALL, 0 )
		
		self.m_staticText15411 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Slit-width (px)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText15411.Wrap( -1 )
		fgSizer61211.Add( self.m_staticText15411, 0, wx.ALL, 5 )

		self.tc_slitWidth = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer61211.Add( self.tc_slitWidth, 0, wx.ALL, 5 )

		self.m_staticText15411 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u" ", wx.DefaultPosition, wx.Size( 55,-1 ), wx.ALIGN_RIGHT )
		self.m_staticText15411.Wrap( -1 )
		fgSizer61211.Add( self.m_staticText15411, 0, wx.ALL, 5 )
				
		self.m_staticText15411 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u" ", wx.DefaultPosition, wx.Size( 55,-1 ), wx.ALIGN_RIGHT )
		self.m_staticText15411.Wrap( -1 )
		fgSizer61211.Add( self.m_staticText15411, 0, wx.ALL, 5 )

		self.m_staticText15411 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u" ", wx.DefaultPosition, wx.Size( 55,-1 ), wx.ALIGN_RIGHT )
		self.m_staticText15411.Wrap( -1 )
		fgSizer61211.Add( self.m_staticText15411, 0, wx.ALL, 5 )
		
#		self.m_staticText104111 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u" ", wx.DefaultPosition, wx.DefaultSize, 0 )
#		self.m_staticText104111.Wrap( -1 )
#		fgSizer61211.Add( self.m_staticText104111, 0, wx.ALL, 5 )
		
		self.cb_measUseExc = wx.CheckBox( self.smMeasCtrl, wx.ID_ANY, u"Use 488nm Laser", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer61211.Add( self.cb_measUseExc, 0, wx.ALL, 5 )
		
		self.m_staticText138 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Power-488nm (mW)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText138.Wrap( -1 )
		fgSizer61211.Add( self.m_staticText138, 0, wx.ALL, 5 )
		
		self.tc_powerExc = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer61211.Add( self.tc_powerExc, 0, wx.ALL, 0 )
		
		self.b_excTakePower = wx.Button( self.smMeasCtrl, wx.ID_ANY, u"Take Power", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer61211.Add( self.b_excTakePower, 0, wx.LEFT|wx.RIGHT, 5 )
		

		
#		self.m_staticText1391 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"For 592nm laser:", wx.DefaultPosition, wx.DefaultSize, 0 )
#		self.m_staticText1391.Wrap( -1 )
#		fgSizer61211.Add( self.m_staticText1391, 0, wx.ALL|wx.LEFT|wx.RIGHT, 5 )
		
		self.cb_measUseSTED = wx.CheckBox( self.smMeasCtrl, wx.ID_ANY, u"Use 592nm Laser", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer61211.Add( self.cb_measUseSTED, 0, wx.ALL, 5 )
		
		self.m_staticText139 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Power-592nm (mW)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText139.Wrap( -1 )
		fgSizer61211.Add( self.m_staticText139, 0, wx.ALL|wx.LEFT|wx.RIGHT, 5 )
		
		self.tc_powerSTED = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 60,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer61211.Add( self.tc_powerSTED, 0, wx.ALL, 0 )
		
		self.b_stedTakePower = wx.Button( self.smMeasCtrl, wx.ID_ANY, u"Take Power", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer61211.Add( self.b_stedTakePower, 0, wx.LEFT|wx.RIGHT, 5 )
		#edit on 19.04.23
#		fgSizer6121.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.cb_useBothLasers = wx.CheckBox( self.smMeasCtrl, wx.ID_ANY, u"Use Both lasers", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer61211.Add( self.cb_useBothLasers, 0, wx.ALIGN_CENTER|wx.ALL, 5 )

		self.m_staticText139 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u" ", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText139.Wrap( -1 )
		fgSizer61211.Add( self.m_staticText139, 0, wx.ALL|wx.LEFT|wx.RIGHT, 5 )
		
		self.cb_useFlir = wx.CheckBox( self.smMeasCtrl, wx.ID_ANY, u"FLIR-t_Exp (ms)", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer61211.Add( self.cb_useFlir, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
#		self.m_staticText10412 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"FLIR-t_exp (ms)", wx.DefaultPosition, wx.DefaultSize, 0 )
#		self.m_staticText10412.Wrap( -1 )
#		fgSizer61211.Add( self.m_staticText10412, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tc_flirCamExp = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 80,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer61211.Add( self.tc_flirCamExp, 0, wx.ALIGN_CENTER|wx.ALL, 0 )



#		self.m_staticText139 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u" ", wx.DefaultPosition, wx.DefaultSize, 0 )
#		self.m_staticText139.Wrap( -1 )
#		fgSizer61211.Add( self.m_staticText139, 0, wx.ALL|wx.LEFT|wx.RIGHT, 5 )
		
		self.m_staticText139 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Choose experiment:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText139.Wrap( -1 )
		fgSizer61211.Add( self.m_staticText139, 0, wx.ALL|wx.LEFT|wx.RIGHT, 5 )
		
		self.cb_recordFlirAvg = wx.CheckBox( self.smMeasCtrl, wx.ID_ANY, u"FLIR-64x64", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer61211.Add( self.cb_recordFlirAvg, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.cb_recordBeadsFlirStack = wx.CheckBox( self.smMeasCtrl, wx.ID_ANY, u"FLIR-12-Pos", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer61211.Add( self.cb_recordBeadsFlirStack, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		

		
		########
		#edit on 16.11.23
		#fgSizer6121.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.m_staticText1042 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Number of Time-stacks", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText1042.Wrap( -1 )
		fgSizer61211.Add( self.m_staticText1042, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tc_numStacks = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer61211.Add( self.tc_numStacks, 0, wx.ALIGN_CENTER|wx.ALL, 0 )

		self.m_staticText1049 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Wait time", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText1049.Wrap( -1 )
		fgSizer61211.Add( self.m_staticText1049, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tc_dtStacks = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer61211.Add( self.tc_dtStacks, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		########
		self.cb_CoboltAnaMod = wx.CheckBox( self.smMeasCtrl, wx.ID_ANY, u"Laser Analog Mod", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer61211.Add( self.cb_CoboltAnaMod, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
#		self.cb_useBothLasers = wx.CheckBox( self.smMeasCtrl, wx.ID_ANY, u"Use Both lasers", wx.DefaultPosition, wx.DefaultSize, 0 )
#		fgSizer61211.Add( self.cb_useBothLasers, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		fgSizer61211.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		fgSizer18.Add( fgSizer61211, 1, wx.EXPAND, 5 )
		
		self.m_staticline212321 = wx.StaticLine( self.smMeasCtrl, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer18.Add( self.m_staticline212321, 0, wx.BOTTOM|wx.EXPAND|wx.TOP, 5 )
		
		fgSizer29 = wx.FlexGridSizer( 2, 5, 0, 0 )
		fgSizer29.SetFlexibleDirection( wx.BOTH )
		fgSizer29.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.r_measCustom = wx.RadioButton( self.smMeasCtrl, wx.ID_ANY, u"Custom AreaMode", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer29.Add( self.r_measCustom, 0, wx.ALL, 5 )	
			
		self.r_measAreaMode = wx.RadioButton( self.smMeasCtrl, wx.ID_ANY, u"Area Mode", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer29.Add( self.r_measAreaMode, 0, wx.ALL, 5 )
		
		self.r_measLightSheet = wx.RadioButton( self.smMeasCtrl, wx.ID_ANY, u"Light Sheet", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.r_measLightSheet.SetValue( True ) 
		fgSizer29.Add( self.r_measLightSheet, 0, wx.ALL, 5 )
		
		self.b_measStart = wx.Button( self.smMeasCtrl, wx.ID_ANY, u"Start", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer29.Add( self.b_measStart, 0, wx.LEFT|wx.RIGHT, 5 )
		
		self.b_measAbort = wx.Button( self.smMeasCtrl, wx.ID_ANY, u"Abort", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer29.Add( self.b_measAbort, 0, wx.LEFT|wx.RIGHT, 5 )
		
#		fgSizer29.AddSpacer( ( 1, 0), 1, wx.EXPAND, 5 )
		
		self.b_measShowStack = wx.Button( self.smMeasCtrl, wx.ID_ANY, u"Show Last Stack", wx.DefaultPosition, wx.Size( 120,-1 ), 0 )
		fgSizer29.Add( self.b_measShowStack, 0, wx.ALL|wx.LEFT|wx.RIGHT, 5 )
		
		self.t_stackInfo = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Last Stack OK", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.t_stackInfo.Wrap( -1 )
		fgSizer29.Add( self.t_stackInfo, 0, wx.ALIGN_CENTER|wx.ALL, 5 )

		self.t_measInfo = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"-- Measurement not Running --", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.t_measInfo.Wrap( -1 )
		fgSizer29.Add( self.t_measInfo, 0, wx.ALL, 5 )
		
		fgSizer18.Add( fgSizer29, 1, wx.EXPAND, 5 )
		

		
#		self.r_flirSwTrigger = wx.RadioButton( self.smMeasCtrl, wx.ID_ANY, u"Sw Trigger", wx.DefaultPosition, wx.DefaultSize, 0 )
#		fgSizer29.Add( self.r_flirSwTrigger, 0, wx.ALL, 5 )
#		
#		self.r_flirHwTrigger = wx.RadioButton( self.smMeasCtrl, wx.ID_ANY, u"Hw Trigger", wx.DefaultPosition, wx.DefaultSize, 0 )
#		self.r_flirHwTrigger.SetValue( True ) 
#		fgSizer29.Add( self.r_flirHwTrigger, 0, wx.ALL, 5 )
		

						
		fgSizer30 = wx.FlexGridSizer( 2, 3, 0, 0 )
		fgSizer30.SetFlexibleDirection( wx.BOTH )
		fgSizer30.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )

#		fgSizer30.AddSpacer( ( 123, 0), 1, wx.EXPAND, 5 )
#		
#		self.b_measShowStack = wx.Button( self.smMeasCtrl, wx.ID_ANY, u"Show Last Stack", wx.DefaultPosition, wx.Size( 160,-1 ), 0 )
#		fgSizer30.Add( self.b_measShowStack, 0, wx.ALL|wx.LEFT|wx.RIGHT, 5 )
#		
#		self.t_stackInfo = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Last Stack OK", wx.DefaultPosition, wx.DefaultSize, 0 )
#		self.t_stackInfo.Wrap( -1 )
#		fgSizer30.Add( self.t_stackInfo, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.m_staticText1043 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Cleaning Cycles(0 to empty)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText1043.Wrap( -1 )
		fgSizer30.Add( self.m_staticText1043, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tc_numCycles = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer30.Add( self.tc_numCycles, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.b_startCleaning = wx.Button( self.smMeasCtrl, wx.ID_ANY, u"Clean", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer30.Add( self.b_startCleaning, 0, wx.LEFT|wx.RIGHT, 5 )
		
		self.m_staticText1044 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Filter Pos (0-7)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText1044.Wrap( -1 )
		fgSizer30.Add( self.m_staticText1044, 0, wx.ALIGN_CENTER|wx.ALL, 5 )

		self.tc_fluoPos = wx.TextCtrl( self.smMeasCtrl, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer30.Add( self.tc_fluoPos, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
#		self.cb_useBothLasers = wx.CheckBox( self.smMeasCtrl, wx.ID_ANY, u"Use Both lasers", wx.DefaultPosition, wx.DefaultSize, 0 )
#		fgSizer30.Add( self.cb_useBothLasers, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		fgSizer18.Add( fgSizer30, 1, wx.EXPAND, 5 )
		
		rb_FlirTriggerChoice = [ u"Software", u"Hardware" ]
		self.rb_FlirTrigger = wx.RadioBox( self.smMeasCtrl, wx.ID_ANY, u"FLIR Trigger Source", wx.DefaultPosition, wx.DefaultSize, rb_FlirTriggerChoice, 1, wx.RA_SPECIFY_COLS )
		self.rb_FlirTrigger.SetSelection( 1 )
		fgSizer30.Add( self.rb_FlirTrigger, 0, wx.ALL, 5 )
		fgSizer30 = wx.FlexGridSizer( 1, 5, 0, 0 )
		fgSizer30.SetFlexibleDirection( wx.BOTH )
		fgSizer30.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )	
			
		fgSizer181.Add( fgSizer18, 1, wx.EXPAND, 5 )
		
		fgSizer21 = wx.FlexGridSizer( 2, 1, 0, 0 )
		fgSizer21.SetFlexibleDirection( wx.BOTH )
		fgSizer21.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticline21233 = wx.StaticLine( self.smMeasCtrl, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer21.Add( self.m_staticline21233, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.m_staticText1442 = wx.StaticText( self.smMeasCtrl, wx.ID_ANY, u"Hologram Control", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText1442.Wrap( -1 )
		self.m_staticText1442.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer21.Add( self.m_staticText1442, 0, wx.ALL, 5 )
		
		self.m_panel5 = wx.Panel( self.smMeasCtrl, wx.ID_ANY, wx.DefaultPosition, wx.Size( -1,-1 ), wx.STATIC_BORDER|wx.TAB_TRAVERSAL )
		fgSizer22 = wx.FlexGridSizer( 2, 1, 0, 0 )
		fgSizer22.SetFlexibleDirection( wx.BOTH )
		fgSizer22.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText89 = wx.StaticText( self.m_panel5, wx.ID_ANY, u"Hologram List", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText89.Wrap( -1 )
		fgSizer22.Add( self.m_staticText89, 0, wx.LEFT|wx.RIGHT|wx.TOP, 5 )
		
		lb_HoloCtrlListChoices = []
		self.lb_HoloCtrlList = wx.ListBox( self.m_panel5, wx.ID_ANY, wx.DefaultPosition, wx.Size( 182,150 ), lb_HoloCtrlListChoices, wx.LB_EXTENDED|wx.LB_HSCROLL )
		self.lb_HoloCtrlList.SetFont( wx.Font( 8, 70, 90, 90, False, wx.EmptyString ) )
		
		fgSizer22.Add( self.lb_HoloCtrlList, 0, wx.ALL, 5 )
		
		fgSizer23 = wx.FlexGridSizer( 2, 2, 0, 0 )
		fgSizer23.SetFlexibleDirection( wx.BOTH )
		fgSizer23.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.b_AddHolo = wx.Button( self.m_panel5, wx.ID_ANY, u"Add Holo", wx.DefaultPosition, wx.Size( 90,-1 ), 0 )
		fgSizer23.Add( self.b_AddHolo, 0, wx.ALL, 5 )
		
		self.b_RemHolo = wx.Button( self.m_panel5, wx.ID_ANY, u"Remove Holo", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer23.Add( self.b_RemHolo, 0, wx.ALL, 5 )
		
		fgSizer22.Add( fgSizer23, 1, wx.EXPAND, 5 )
		
		rb_HoloPrioChoices = [ u"Change holo before beam/stage", u"Change beam/stage before holo" ]
		self.rb_HoloPrio = wx.RadioBox( self.m_panel5, wx.ID_ANY, u"Hologram Priority", wx.DefaultPosition, wx.DefaultSize, rb_HoloPrioChoices, 1, wx.RA_SPECIFY_COLS )
		self.rb_HoloPrio.SetSelection( 0 )
		fgSizer22.Add( self.rb_HoloPrio, 0, wx.ALL, 5 )
		
		rb_HoloStackChoice = [ u"Use Chosen Holo", u"Use Holo Stack" ]
		self.rb_HoloStack = wx.RadioBox( self.m_panel5, wx.ID_ANY, u"Hologram Stack Choice", wx.DefaultPosition, wx.DefaultSize, rb_HoloStackChoice, 1, wx.RA_SPECIFY_COLS )
		self.rb_HoloStack.SetSelection( 0 )
		fgSizer22.Add( self.rb_HoloStack, 0, wx.ALL, 5 )
		
		rb_ModeChoice = [ u"Fluo Mode", u"Scat Mode", u"Tandem Mode" ]
		self.rb_Mode = wx.RadioBox( self.m_panel5, wx.ID_ANY, u"Imaging Mode", wx.DefaultPosition, wx.DefaultSize, rb_ModeChoice, 1, wx.RA_SPECIFY_COLS )
		self.rb_Mode.SetSelection( 0 )
		fgSizer22.Add( self.rb_Mode, 0, wx.ALL, 5 )
		#rb_HoloStackChoice
		
		self.m_panel5.SetSizer( fgSizer22 )
		self.m_panel5.Layout()
		fgSizer22.Fit( self.m_panel5 )
		fgSizer21.Add( self.m_panel5, 1, wx.EXPAND |wx.ALL, 5 )
		
		fgSizer181.Add( fgSizer21, 1, wx.EXPAND, 5 )
		
		self.smMeasCtrl.SetSizer( fgSizer181 )
		self.smMeasCtrl.Layout()
		fgSizer181.Fit( self.smMeasCtrl )
		self.smMainNotebook.AddPage( self.smMeasCtrl, u"Measurement", False )
		
		smMainSizer.Add( self.smMainNotebook, 1, wx.EXPAND |wx.ALL, 0 )
		
		self.SetSizer( smMainSizer )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.cb_smLaserExOpen.Bind( wx.EVT_CHECKBOX, self.onSmLaserExOpen )
		self.cb_smLaserExOn.Bind( wx.EVT_CHECKBOX, self.onSmLaserExOn )
		self.sl_smLaserExPower.Bind( wx.EVT_SCROLL_CHANGED, self.onSmLaserExPowerSlide )
		self.tc_smLaserExPower.Bind( wx.EVT_TEXT_ENTER, self.onSmLaserExPowerText )
		self.m_Shutter.Bind( wx.EVT_BUTTON, self.onToggelShutter )
		self.cb_smLaserStedOpen.Bind( wx.EVT_CHECKBOX, self.onSmLaserStedOpen )
		self.cb_smLaserStedOn.Bind( wx.EVT_CHECKBOX, self.onSmLaserStedOn )
		self.sl_smLaserStedPower.Bind( wx.EVT_SCROLL_CHANGED, self.onSmLaserStedPowerSlide )
		self.tc_smLaserStedPower.Bind( wx.EVT_TEXT_ENTER, self.onSmLaserStedPowerText )
		self.cb_smHpExBlockbySLM.Bind( wx.EVT_CHECKBOX, self.onSmHpExBlockbySLM )
		self.c_smHpExType.Bind( wx.EVT_CHOICE, self.onSmHpExType )
		self.tc_smHpExCenterX.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExCenterX )
		self.tc_smHpExCenterX.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExCenterX )
		self.tc_smHpExCenterY.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExCenterY )
		self.tc_smHpExCenterY.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExCenterY )
		self.tc_smHpExPx.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExPx )
		self.tc_smHpExPx.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExPx )
		self.tc_smHpExPy.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExPy )
		self.tc_smHpExPy.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExPy )
		self.tc_smHpExOffset.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExOffset )
		self.tc_smHpExOffset.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExOffset )
		self.tc_smHpExPAx.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExPAx )
		self.tc_smHpExPAx.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExPAx )
		self.tc_smHpExGaussFilt.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExGaussFilt )
		self.tc_smHpExGaussFilt.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExGaussFilt )
		self.tc_smHpExBeamCentre.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExBeamCentre )
		self.tc_smHpExBeamCentre.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExBeamCentre )
		self.tc_smHpExBeamLength.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExBeamLength )
		self.tc_smHpExBeamLength.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExBeamLength )
		self.tc_smHpExRi.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExRi )
		self.tc_smHpExRi.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExRi )
		self.tc_smHpExRo.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExRo )
		self.tc_smHpExRo.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExRo )
		self.tc_smHpExCharge.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExCharge )
		self.tc_smHpExCharge.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExCharge )
		self.tc_smHpExLensPhase.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExLensPhase )
		self.tc_smHpExLensPhase.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExLensPhase )
		self.tc_smHpExRLens.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExRLens )
		self.tc_smHpExRLens.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExRLens )
		self.tc_smHpExRMask.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExRMask )
		self.tc_smHpExRMask.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExRMask )
		self.tc_smHpExRlp.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExRlp )
		self.tc_smHpExRlp.Bind( wx.EVT_TEXT_ENTER, self.onSmHpExRlp )
		self.cb_smHpStedBlockbySLM.Bind( wx.EVT_CHECKBOX, self.onSmHpStedBlockbySLM )
		self.c_smHpStedType.Bind( wx.EVT_CHOICE, self.onSmHpStedType )
		self.tc_smHpStedCenterX.Bind( wx.EVT_KILL_FOCUS, self.onSmHpStedCenterX )
		self.tc_smHpStedCenterX.Bind( wx.EVT_TEXT_ENTER, self.onSmHpStedCenterX )
		self.tc_smHpStedCenterY.Bind( wx.EVT_KILL_FOCUS, self.onSmHpStedCenterY )
		self.tc_smHpStedCenterY.Bind( wx.EVT_TEXT_ENTER, self.onSmHpStedCenterY )
		self.tc_smHpStedPx.Bind( wx.EVT_KILL_FOCUS, self.onSmHpStedPx )
		self.tc_smHpStedPx.Bind( wx.EVT_TEXT_ENTER, self.onSmHpStedPx )
		self.tc_smHpStedPy.Bind( wx.EVT_KILL_FOCUS, self.onSmHpStedPy )
		self.tc_smHpStedPy.Bind( wx.EVT_TEXT_ENTER, self.onSmHpStedPy )
		self.tc_smHpStedOffset.Bind( wx.EVT_KILL_FOCUS, self.onSmHpStedOffset )
		self.tc_smHpStedOffset.Bind( wx.EVT_TEXT_ENTER, self.onSmHpStedOffset )
		self.tc_smHpStedPAx.Bind( wx.EVT_KILL_FOCUS, self.onSmHpStedPAx )
		self.tc_smHpStedPAx.Bind( wx.EVT_TEXT_ENTER, self.onSmHpStedPAx )
		self.tc_smHpStedAlpha.Bind( wx.EVT_KILL_FOCUS, self.onSmHpStedPAx )
		self.tc_smHpStedAlpha.Bind( wx.EVT_TEXT_ENTER, self.onSmHpStedPAlpha )
		self.tc_smHpStedRi.Bind( wx.EVT_KILL_FOCUS, self.onSmHpStedRi )
		self.tc_smHpStedRi.Bind( wx.EVT_TEXT_ENTER, self.onSmHpStedRi )
		self.tc_smHpStedRo.Bind( wx.EVT_KILL_FOCUS, self.onSmHpStedRo )
		self.tc_smHpStedRo.Bind( wx.EVT_TEXT_ENTER, self.onSmHpStedRo )
		self.tc_smHpStedCharge.Bind( wx.EVT_KILL_FOCUS, self.onSmHpStedCharge )
		self.tc_smHpStedCharge.Bind( wx.EVT_TEXT_ENTER, self.onSmHpStedCharge )
		self.tc_smHpStedLensPhase.Bind( wx.EVT_KILL_FOCUS, self.onSmHpStedLensPhase )
		self.tc_smHpStedLensPhase.Bind( wx.EVT_TEXT_ENTER, self.onSmHpStedLensPhase )
		self.tc_smHpStedRLens.Bind( wx.EVT_KILL_FOCUS, self.onSmHpStedRLens )
		self.tc_smHpStedRLens.Bind( wx.EVT_TEXT_ENTER, self.onSmHpStedRLens )
		self.tc_smHpStedRMask.Bind( wx.EVT_KILL_FOCUS, self.onSmHpStedRMask )
		self.tc_smHpStedRMask.Bind( wx.EVT_TEXT_ENTER, self.onSmHpStedRMask )
		self.tc_smHpStedRlp.Bind( wx.EVT_KILL_FOCUS, self.onSmHpStedRlp )
		self.tc_smHpStedRlp.Bind( wx.EVT_TEXT_ENTER, self.onSmHpStedRlp )
		self.b_smHpGenerateHa.Bind( wx.EVT_BUTTON, self.onSmHpGenerateHa )
		self.b_AddHolo2.Bind( wx.EVT_BUTTON, self.onAddHolo )
		self.cb_smHp2PBlockbySLM.Bind( wx.EVT_CHECKBOX, self.onSmHp2PBlockbySLM )
		self.c_smHp2PType.Bind( wx.EVT_CHOICE, self.onSmHp2PType )
		self.tc_smHp2PCenterX.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExCenterX )
		self.tc_smHp2PCenterX.Bind( wx.EVT_TEXT_ENTER, self.onSmHp2PCenterX )
		self.tc_smHp2PCenterY.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExCenterY )
		self.tc_smHp2PCenterY.Bind( wx.EVT_TEXT_ENTER, self.onSmHp2PCenterY )
		self.tc_smHp2PPx.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExPx )
		self.tc_smHp2PPx.Bind( wx.EVT_TEXT_ENTER, self.onSmHp2PPx )
		self.tc_smHp2PPy.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExPy )
		self.tc_smHp2PPy.Bind( wx.EVT_TEXT_ENTER, self.onSmHp2PPy )
		self.tc_smHp2POffset.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExOffset )
		self.tc_smHp2POffset.Bind( wx.EVT_TEXT_ENTER, self.onSmHp2POffset )
		self.tc_smHp2PPAx.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExPAx )
		self.tc_smHp2PPAx.Bind( wx.EVT_TEXT_ENTER, self.onSmHp2PPAx )
		self.tc_smHp2PRi.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExRi )
		self.tc_smHp2PRi.Bind( wx.EVT_TEXT_ENTER, self.onSmHp2PRi )
		self.tc_smHp2PRo.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExRo )
		self.tc_smHp2PRo.Bind( wx.EVT_TEXT_ENTER, self.onSmHp2PRo )
		self.tc_smHp2PCharge.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExCharge )
		self.tc_smHp2PCharge.Bind( wx.EVT_TEXT_ENTER, self.onSmHp2PCharge )
		self.tc_smHp2PLensPhase.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExLensPhase )
		self.tc_smHp2PLensPhase.Bind( wx.EVT_TEXT_ENTER, self.onSmHp2PLensPhase )
		self.tc_smHp2PRLens.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExRLens )
		self.tc_smHp2PRLens.Bind( wx.EVT_TEXT_ENTER, self.onSmHp2PRLens )
		self.tc_smHp2PRMask.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExRMask )
		self.tc_smHp2PRMask.Bind( wx.EVT_TEXT_ENTER, self.onSmHp2PRMask )
		self.tc_smHp2PRlp.Bind( wx.EVT_KILL_FOCUS, self.onSmHpExRlp )
		self.tc_smHp2PRlp.Bind( wx.EVT_TEXT_ENTER, self.onSmHp2PRlp )
		self.b_smHpGenerateHo.Bind( wx.EVT_BUTTON, self.onSmHpGenerateHo )
		self.b_AddHolo21.Bind( wx.EVT_BUTTON, self.onAddHolo )
		self.tc_smAlXZAvgFrames.Bind( wx.EVT_KILL_FOCUS, self.onAlXZAvgFrames )
		self.tc_smAlXZAvgFrames.Bind( wx.EVT_TEXT_ENTER, self.onAlXZAvgFrames )
		self.tc_smAlXZAvgMapping.Bind( wx.EVT_KILL_FOCUS, self.onAlXZAvgMapping )
		self.tc_smAlXZAvgMapping.Bind( wx.EVT_TEXT_ENTER, self.onAlXZAvgMapping )
		self.tc_smAlXZIterations.Bind( wx.EVT_KILL_FOCUS, self.onAlXZIterations )
		self.tc_smAlXZIterations.Bind( wx.EVT_TEXT_ENTER, self.onAlXZIterations )
		self.tc_smAlXZIntThresh.Bind( wx.EVT_KILL_FOCUS, self.onAlXZIntThresh )
		self.tc_smAlXZIntThresh.Bind( wx.EVT_TEXT_ENTER, self.onAlXZIntThresh )
		self.b_smAlXZGetCMEx.Bind( wx.EVT_BUTTON, self.onAlXZGetCMEx )
		self.b_smAlXZAutoAlEx.Bind( wx.EVT_BUTTON, self.onAlXZAutoAlEx )
		self.b_smAlXZGetCMSted.Bind( wx.EVT_BUTTON, self.onAlXZGetCMSted )
		self.b_smAlXZAutoAlSted.Bind( wx.EVT_BUTTON, self.onAlXZAutoAlSted )
		self.b_smAlXZGetCM2P.Bind( wx.EVT_BUTTON, self.onAlXZGetCM2P )
		self.b_smAlXZAutoAl2P.Bind( wx.EVT_BUTTON, self.onAlXZAutoAl2P )
		self.tc_smAlYZAvgFrames.Bind( wx.EVT_KILL_FOCUS, self.onAlYZAvgFrames )
		self.tc_smAlYZAvgFrames.Bind( wx.EVT_TEXT_ENTER, self.onAlYZAvgFrames )
		###
		self.tc_ringThreshold.Bind( wx.EVT_KILL_FOCUS, self.onSetRingThreshold )
		self.tc_ringThreshold.Bind( wx.EVT_TEXT_ENTER, self.onSetRingThreshold )
		self.tc_ringAvgFrames.Bind( wx.EVT_KILL_FOCUS, self.onSetRingAvgFrames )
		self.tc_ringAvgFrames.Bind( wx.EVT_TEXT_ENTER, self.onSetRingAvgFrames )
		####
		self.tc_smAlYZAvgMapping.Bind( wx.EVT_KILL_FOCUS, self.onAlYZAvgMapping )
		self.tc_smAlYZAvgMapping.Bind( wx.EVT_TEXT_ENTER, self.onAlYZAvgMapping )
		self.tc_smAlYZIterations.Bind( wx.EVT_KILL_FOCUS, self.onAlYZIterations )
		self.tc_smAlYZIterations.Bind( wx.EVT_TEXT_ENTER, self.onAlYZIterations )
		self.b_smAlYZSliceStack.Bind( wx.EVT_BUTTON, self.onAlYZSliceStack )
		self.tc_smAlYZyScanRange.Bind( wx.EVT_KILL_FOCUS, self.onAlYZyScanRange )
		self.tc_smAlYZyScanRange.Bind( wx.EVT_TEXT_ENTER, self.onAlYZyScanRange )
		self.tc_smAlYZfMin.Bind( wx.EVT_KILL_FOCUS, self.onAlYZfMin )
		self.tc_smAlYZfMin.Bind( wx.EVT_TEXT_ENTER, self.onAlYZfMin )
		self.tc_smAlYZfMax.Bind( wx.EVT_KILL_FOCUS, self.onAlYZfMax )
		self.tc_smAlYZfMax.Bind( wx.EVT_TEXT_ENTER, self.onAlYZfMax )
		self.tc_smAlYZContThresh.Bind( wx.EVT_KILL_FOCUS, self.onAlYZContThresh )
		self.tc_smAlYZContThresh.Bind( wx.EVT_TEXT_ENTER, self.onAlYZContThresh )
		self.b_smAlYZGetCMEx.Bind( wx.EVT_BUTTON, self.onAlYZGetCMEx )
		self.b_smAlYZAutoAlEx.Bind( wx.EVT_BUTTON, self.onAlYZAutoAlEx )
		self.b_smAlYZGetCMSted.Bind( wx.EVT_BUTTON, self.onAlYZGetCMSted )
		self.b_smAlYZAutoAlSted.Bind( wx.EVT_BUTTON, self.onAlYZAutoAlSted )
		self.b_smAlYZGetCM2P.Bind( wx.EVT_BUTTON, self.onAlYZGetCM2P )
		####
		self.b_smSaveAlignedRing.Bind( wx.EVT_BUTTON, self.onSaveAlignedRing )
		self.b_smAlignRing.Bind( wx.EVT_BUTTON, self.onAlignRing )
		######
		self.b_smAlYZAutoAl2P.Bind( wx.EVT_BUTTON, self.onAlYZAutoAlSted )
		self.b_smAlAbort.Bind( wx.EVT_BUTTON, self.onAlAbort )
		self.cb_csBFPShowEll.Bind( wx.EVT_CHECKBOX, self.onCsBFPShowEll )
		self.cb_csBFPKeepEll.Bind( wx.EVT_CHECKBOX, self.onCsBFPKeepEll )
		self.tc_csBFPIntThresh.Bind( wx.EVT_KILL_FOCUS, self.onAlXZAvgFrames )
		self.tc_csBFPIntThresh.Bind( wx.EVT_TEXT_ENTER, self.onCsBFPFitThresh )
		self.b_csBFPFitStart.Bind( wx.EVT_BUTTON, self.onCsBFPFitStart )
		self.b_csBFPFitStop.Bind( wx.EVT_BUTTON, self.onCsBFPFitStop )
		self.cb_csBFPExShowEll.Bind( wx.EVT_CHECKBOX, self.onCsBFPExShowEll )
		self.cb_csBFPExKeepEll.Bind( wx.EVT_CHECKBOX, self.onCsBFPExKeepEll )
		self.cb_csBFPExKeepRef.Bind( wx.EVT_CHECKBOX, self.onCsBFPExKeepRef )
		self.tc_csBFPExIntThresh.Bind( wx.EVT_KILL_FOCUS, self.onAlXZAvgFrames )
		self.tc_csBFPExIntThresh.Bind( wx.EVT_TEXT_ENTER, self.onCsBFPExFitThresh )
		self.b_csBFPExFitStart.Bind( wx.EVT_BUTTON, self.onCsBFPExFitStart )
		self.b_csBFPExFitStop.Bind( wx.EVT_BUTTON, self.onCsBFPExFitStop )
		self.b_csBFPExStoreRef.Bind( wx.EVT_BUTTON, self.onCsBFPExStoreRef )
		self.cb_csBFPStedShowEll.Bind( wx.EVT_CHECKBOX, self.onCsBFPStedShowEll )
		self.cb_csBFPStedKeepEll.Bind( wx.EVT_CHECKBOX, self.onCsBFPStedKeepEll )
		self.cb_csBFPStedKeepRef.Bind( wx.EVT_CHECKBOX, self.onCsBFPStedKeepRef )
		self.tc_csBFPStedIntThresh.Bind( wx.EVT_KILL_FOCUS, self.onAlXZAvgFrames )
		self.tc_csBFPStedIntThresh.Bind( wx.EVT_TEXT_ENTER, self.onCsBFPStedFitThresh )
		self.b_csBFPStedFitStart.Bind( wx.EVT_BUTTON, self.onCsBFPStedFitStart )
		self.b_csBFPStedFitStop.Bind( wx.EVT_BUTTON, self.onCsBFPStedFitStop )
		self.b_csBFPStedStoreRef.Bind( wx.EVT_BUTTON, self.onCsBFPStedStoreRef )
		self.tc_stageStartX.Bind( wx.EVT_KILL_FOCUS, self.onStageStart )
		self.tc_stageStartX.Bind( wx.EVT_TEXT_ENTER, self.onStageStart )
		self.tc_stageStartY.Bind( wx.EVT_KILL_FOCUS, self.onStageStart )
		self.tc_stageStartY.Bind( wx.EVT_TEXT_ENTER, self.onStageStart )
		self.tc_stageStartZ.Bind( wx.EVT_KILL_FOCUS, self.onStageStart )
		self.tc_stageStartZ.Bind( wx.EVT_TEXT_ENTER, self.onStageStart )
		self.b_stageTakeStart.Bind( wx.EVT_BUTTON, self.onStageTakeStart )
		self.tc_stageStopX.Bind( wx.EVT_KILL_FOCUS, self.onStageStop )
		self.tc_stageStopX.Bind( wx.EVT_TEXT_ENTER, self.onStageStop )
		self.tc_stageStopY.Bind( wx.EVT_KILL_FOCUS, self.onStageStop )
		self.tc_stageStopY.Bind( wx.EVT_TEXT_ENTER, self.onStageStop )
		self.tc_stageStopZ.Bind( wx.EVT_KILL_FOCUS, self.onStageStop )
		self.tc_stageStopZ.Bind( wx.EVT_TEXT_ENTER, self.onStageStop )
		self.b_stageTakeStop.Bind( wx.EVT_BUTTON, self.onStageTakeStop )
		self.tc_stageDeltaX.Bind( wx.EVT_KILL_FOCUS, self.onStageDelta )
		self.tc_stageDeltaX.Bind( wx.EVT_TEXT_ENTER, self.onStageDelta )
		self.tc_stageDeltaY.Bind( wx.EVT_KILL_FOCUS, self.onStageDelta )
		self.tc_stageDeltaY.Bind( wx.EVT_TEXT_ENTER, self.onStageDelta )
		self.tc_stageDeltaZ.Bind( wx.EVT_KILL_FOCUS, self.onStageDelta )
		self.tc_stageDeltaZ.Bind( wx.EVT_TEXT_ENTER, self.onStageDelta )
		self.tc_stageSteps.Bind( wx.EVT_KILL_FOCUS, self.onStageSteps )
		self.tc_stageSteps.Bind( wx.EVT_TEXT_ENTER, self.onStageSteps )
#		self.tc_galvoStart.Bind( wx.EVT_KILL_FOCUS, self.onGalvoStart )
#		self.tc_galvoStart.Bind( wx.EVT_TEXT_ENTER, self.onGalvoStart )
#		self.b_galvoTakeStart.Bind( wx.EVT_BUTTON, self.onGalvoTakeStart )
#		self.tc_galvoDeltaSteps.Bind( wx.EVT_KILL_FOCUS, self.onGalvoDeltaSteps )
#		self.tc_galvoDeltaSteps.Bind( wx.EVT_TEXT_ENTER, self.onGalvoDeltaSteps )
#		self.tc_galvoStop.Bind( wx.EVT_KILL_FOCUS, self.onGalvoStop )
#		self.tc_galvoStop.Bind( wx.EVT_TEXT_ENTER, self.onGalvoStop )
#		self.b_galvoTakeStop.Bind( wx.EVT_BUTTON, self.onGalvoTakeStop )
#		self.tc_galvoBPI.Bind( wx.EVT_KILL_FOCUS, self.onGalvoBPI )
#		self.tc_galvoBPI.Bind( wx.EVT_TEXT_ENTER, self.onGalvoBPI )
		self.tc_fluoCamExpF.Bind( wx.EVT_KILL_FOCUS, self.onFluoCamExpF )
		self.tc_fluoCamExpF.Bind( wx.EVT_TEXT_ENTER, self.onFluoCamExpF )
		self.tc_fluoCamExpF_slow.Bind( wx.EVT_KILL_FOCUS, self.onFluoCamExpF_slow )
		self.tc_fluoCamExpF_slow.Bind( wx.EVT_TEXT_ENTER, self.onFluoCamExpF_slow )
		
		self.tc_fluoCamExpS.Bind( wx.EVT_KILL_FOCUS, self.onFluoCamExpS )
		self.tc_fluoCamExpS.Bind( wx.EVT_TEXT_ENTER, self.onFluoCamExpS )
		#edited 19.04
#		self.tc_flirCamExp.Bind( wx.EVT_KILL_FOCUS, self.onFlirCamExp )
		self.tc_flirCamExp.Bind( wx.EVT_TEXT_ENTER, self.onFlirCamExp )
		self.cb_useFlir.Bind( wx.EVT_CHECKBOX, self.onUseFlir )
		self.cb_recordFlirAvg.Bind( wx.EVT_CHECKBOX, self.onRecordFlirAvg )
		self.cb_recordBeadsFlirStack.Bind( wx.EVT_CHECKBOX, self.onRecordBeadsFlirStack )
		self.rb_FlirTrigger.Bind( wx.EVT_RADIOBOX, self.onReadFlirTrigger )
#		self.r_flirSwTrigger.Bind( wx.EVT_RADIOBUTTON, self.onReadSwTrigger )
#		self.r_flirHwTrigger.Bind( wx.EVT_RADIOBUTTON, self.onReadHwTrigger )
		####
		#edited 16.11.23
		self.tc_numStacks.Bind( wx.EVT_TEXT_ENTER, self.onNumStacks )
		self.tc_dtStacks.Bind( wx.EVT_TEXT_ENTER, self.ondtStacks )
		self.cb_CoboltAnaMod.Bind( wx.EVT_CHECKBOX, self.onSetAnaMod )
		self.cb_useBothLasers.Bind( wx.EVT_CHECKBOX, self.onUseBothLasers )
		####
		self.cb_measUseExc.Bind( wx.EVT_CHECKBOX, self.onMeasUseExc )
		self.tc_powerExc.Bind( wx.EVT_KILL_FOCUS, self.onPowerExc )
		self.tc_powerExc.Bind( wx.EVT_TEXT_ENTER, self.onPowerExc )
		self.b_excTakePower.Bind( wx.EVT_BUTTON, self.onExcTakePower )
		self.tc_slitWidth.Bind( wx.EVT_KILL_FOCUS, self.onSlitWidth )
		self.tc_slitWidth.Bind( wx.EVT_TEXT_ENTER, self.onSlitWidth )
		self.cb_measUseSTED.Bind( wx.EVT_CHECKBOX, self.onMeasUseSted )
		self.tc_powerSTED.Bind( wx.EVT_KILL_FOCUS, self.onPowerSted )
		self.tc_powerSTED.Bind( wx.EVT_TEXT_ENTER, self.onPowerSted )
		self.b_stedTakePower.Bind( wx.EVT_BUTTON, self.onStedTakePower )
		self.r_measAreaMode.Bind( wx.EVT_RADIOBUTTON, self.onMeasAreaMode )
		self.r_measLightSheet.Bind( wx.EVT_RADIOBUTTON, self.onMeasLightSheet )
		self.r_measCustom.Bind( wx.EVT_RADIOBUTTON, self.onMeasCustom )
		self.b_measStart.Bind( wx.EVT_BUTTON, self.onMeasStart )
		self.b_measAbort.Bind( wx.EVT_BUTTON, self.onMeasAbort )
		
		self.tc_numCycles.Bind( wx.EVT_TEXT_ENTER, self.onNumCycles )
		self.b_startCleaning.Bind( wx.EVT_BUTTON, self.onStartCleaning )
		
		self.b_measShowStack.Bind( wx.EVT_BUTTON, self.onMeasShowStack )
		self.b_AddHolo.Bind( wx.EVT_BUTTON, self.onAddHolo )
		self.b_RemHolo.Bind( wx.EVT_BUTTON, self.onRemHolo )
		self.rb_HoloPrio.Bind( wx.EVT_RADIOBOX, self.onHoloPrio )
		self.rb_HoloStack.Bind( wx.EVT_RADIOBOX, self.onHoloStackChoice )
		self.tc_fluoPos.Bind( wx.EVT_TEXT_ENTER, self.onChooseFluoPos )
		self.rb_Mode.Bind( wx.EVT_RADIOBOX, self.onModeChoice )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onSmLaserExOpen( self, event ):
		event.Skip()
	
	def onSmLaserExOn( self, event ):
		event.Skip()
	
	def onSmLaserExPowerSlide( self, event ):
		event.Skip()
	
	def onSmLaserExPowerText( self, event ):
		event.Skip()
	
	def onToggelShutter( self, event ):
		event.Skip()
	
	def onSmLaserStedOpen( self, event ):
		event.Skip()
	
	def onSmLaserStedOn( self, event ):
		event.Skip()
	
	def onSmLaserStedPowerSlide( self, event ):
		event.Skip()
	
	def onSmLaserStedPowerText( self, event ):
		event.Skip()
	
	def onSmHpExBlockbySLM( self, event ):
		event.Skip()
	
	def onSmHpExType( self, event ):
		event.Skip()
	
	def onSmHpExCenterX( self, event ):
		event.Skip()
	
	
	def onSmHpExCenterY( self, event ):
		event.Skip()
	
	
	def onSmHpExPx( self, event ):
		event.Skip()
	
	
	def onSmHpExPy( self, event ):
		event.Skip()
	
	
	def onSmHpExOffset( self, event ):
		event.Skip()
	
	
	def onSmHpExPAx( self, event ):
		event.Skip()
	
	
	def onSmHpExGaussFilt(self, event):
		event.Skip()
		
	
	def onSmHpExBeamCentre(self, event):
		event.Skip()
	
	
	def onSmHpExBeamLength(self, event):
		event.Skip()
		
		
	def onSmHpExRi( self, event ):
		event.Skip()
	
	
	def onSmHpExRo( self, event ):
		event.Skip()
	
	
	def onSmHpExCharge( self, event ):
		event.Skip()
	
	
	def onSmHpExLensPhase( self, event ):
		event.Skip()
	
	
	def onSmHpExRLens( self, event ):
		event.Skip()
	
	
	def onSmHpExRMask( self, event ):
		event.Skip()
	
	
	def onSmHpExRlp( self, event ):
		event.Skip()
	
	
	def onSmHpStedBlockbySLM( self, event ):
		event.Skip()
	
	def onSmHpStedType( self, event ):
		event.Skip()
	
	def onSmHpStedCenterX( self, event ):
		event.Skip()
	
	
	def onSmHpStedCenterY( self, event ):
		event.Skip()
	
	
	def onSmHpStedPx( self, event ):
		event.Skip()
	
	
	def onSmHpStedPy( self, event ):
		event.Skip()
	
	
	def onSmHpStedOffset( self, event ):
		event.Skip()
	
	
	def onSmHpStedPAx( self, event ):
		event.Skip()
	
	
	
	def onSmHpStedPAlpha( self, event ):
		event.Skip()
	
	def onSmHpStedRi( self, event ):
		event.Skip()
	
	
	def onSmHpStedRo( self, event ):
		event.Skip()
	
	
	def onSmHpStedCharge( self, event ):
		event.Skip()
	
	
	def onSmHpStedLensPhase( self, event ):
		event.Skip()
	
	
	def onSmHpStedRLens( self, event ):
		event.Skip()
	
	
	def onSmHpStedRMask( self, event ):
		event.Skip()
	
	
	def onSmHpStedRlp( self, event ):
		event.Skip()
	
	
	def onSmHpGenerateHa( self, event ):
		event.Skip()
	
	def onAddHolo( self, event ):
		event.Skip()
	
	def onSmHp2PBlockbySLM( self, event ):
		event.Skip()
	
	def onSmHp2PType( self, event ):
		event.Skip()
	
	
	def onSmHp2PCenterX( self, event ):
		event.Skip()
	
	
	def onSmHp2PCenterY( self, event ):
		event.Skip()
	
	
	def onSmHp2PPx( self, event ):
		event.Skip()
	
	
	def onSmHp2PPy( self, event ):
		event.Skip()
	
	
	def onSmHp2POffset( self, event ):
		event.Skip()
	
	
	def onSmHp2PPAx( self, event ):
		event.Skip()
	
	
	def onSmHp2PRi( self, event ):
		event.Skip()
	
	
	def onSmHp2PRo( self, event ):
		event.Skip()
	
	
	def onSmHp2PCharge( self, event ):
		event.Skip()
	
	
	def onSmHp2PLensPhase( self, event ):
		event.Skip()
	
	
	def onSmHp2PRLens( self, event ):
		event.Skip()
	
	
	def onSmHp2PRMask( self, event ):
		event.Skip()
	
	
	def onSmHp2PRlp( self, event ):
		event.Skip()
	
	def onSmHpGenerateHo( self, event ):
		event.Skip()
	
	
	def onAlXZAvgFrames( self, event ):
		event.Skip()
	
	
	def onAlXZAvgMapping( self, event ):
		event.Skip()
	
	
	def onAlXZIterations( self, event ):
		event.Skip()
	
	
	def onAlXZIntThresh( self, event ):
		event.Skip()
	
	
	def onAlXZGetCMEx( self, event ):
		event.Skip()
	
	def onAlXZAutoAlEx( self, event ):
		event.Skip()
	
	def onAlXZGetCMSted( self, event ):
		event.Skip()
	
	def onAlXZAutoAlSted( self, event ):
		event.Skip()
	
	def onAlXZGetCM2P( self, event ):
		event.Skip()
	
	def onAlXZAutoAl2P( self, event ):
		event.Skip()
	
	def onAlYZAvgFrames( self, event ):
		event.Skip()
	
	def onSetRingThreshold(self, event):
		event.Skip()
	
	def onSetRingAvgFrames(self, event):
		event.Skip()
		
	def onSaveAlignedRing(self, event):
		event.Skip()
		
	def onAlignRing(self, event):
		event.Skip()
		
	def onAlYZAvgMapping( self, event ):
		event.Skip()
	
	
	def onAlYZIterations( self, event ):
		event.Skip()
	
	
	def onAlYZSliceStack( self, event ):
		event.Skip()
	
	def onAlYZyScanRange( self, event ):
		event.Skip()
	
	
	def onAlYZfMin( self, event ):
		event.Skip()
	
	
	def onAlYZfMax( self, event ):
		event.Skip()
	
	
	def onAlYZContThresh( self, event ):
		event.Skip()
	
	
	def onAlYZGetCMEx( self, event ):
		event.Skip()
	
	def onAlYZAutoAlEx( self, event ):
		event.Skip()
	
	def onAlYZGetCMSted( self, event ):
		event.Skip()
	
	def onAlYZAutoAlSted( self, event ):
		event.Skip()
	
	def onAlYZGetCM2P( self, event ):
		event.Skip()
	
	
	def onAlAbort( self, event ):
		event.Skip()
	
	def onCsBFPShowEll( self, event ):
		event.Skip()
	
	def onCsBFPKeepEll( self, event ):
		event.Skip()
	
	
	def onCsBFPFitThresh( self, event ):
		event.Skip()
	
	def onCsBFPFitStart( self, event ):
		event.Skip()
	
	def onCsBFPFitStop( self, event ):
		event.Skip()
	
	def onCsBFPExShowEll( self, event ):
		event.Skip()
	
	def onCsBFPExKeepEll( self, event ):
		event.Skip()
	
	def onCsBFPExKeepRef( self, event ):
		event.Skip()
	
	
	def onCsBFPExFitThresh( self, event ):
		event.Skip()
	
	def onCsBFPExFitStart( self, event ):
		event.Skip()
	
	def onCsBFPExFitStop( self, event ):
		event.Skip()
	
	def onCsBFPExStoreRef( self, event ):
		event.Skip()
	
	def onCsBFPStedShowEll( self, event ):
		event.Skip()
	
	def onCsBFPStedKeepEll( self, event ):
		event.Skip()
	
	def onCsBFPStedKeepRef( self, event ):
		event.Skip()
	
	
	def onCsBFPStedFitThresh( self, event ):
		event.Skip()
	
	def onCsBFPStedFitStart( self, event ):
		event.Skip()
	
	def onCsBFPStedFitStop( self, event ):
		event.Skip()
	
	def onCsBFPStedStoreRef( self, event ):
		event.Skip()
	
	def onStageStart( self, event ):
		event.Skip()
	
	
	
	
	
	
	def onStageTakeStart( self, event ):
		event.Skip()
	
	def onStageStop( self, event ):
		event.Skip()
	
	
	
	
	
	
	def onStageTakeStop( self, event ):
		event.Skip()
	
	def onStageDelta( self, event ):
		event.Skip()
	
	
	
	
	
	
	def onStageSteps( self, event ):
		event.Skip()
	
	
	def onGalvoStart( self, event ):
		event.Skip()
	
	
	def onGalvoTakeStart( self, event ):
		event.Skip()
	
	def onGalvoDeltaSteps( self, event ):
		event.Skip()
	
	
	def onGalvoStop( self, event ):
		event.Skip()
	
	
	def onGalvoTakeStop( self, event ):
		event.Skip()
	
	def onGalvoBPI( self, event ):
		event.Skip()
	
	
	def onFluoCamExpF( self, event ):
		event.Skip()
		
	def onFluoCamExpF_slow( self, event ):
		event.Skip()

	def onFluoCamExpS( self, event ):
		event.Skip()
		
	#edited 19.04.23
	def onFlirCamExp( self, event ):
		event.Skip()
	#######
	def onReadSwTrigger(self, event ):
		event.Skip()
			
	def onReadHwTrigger(self, event ):
		event.Skip()
		
	def onUseFlir(self, event):
		event.Skip()
		
	def onRecordFlirAvg(self, event):
		event.Skip()
		
	def onRecordBeadsFlirStack(self, event):
		event.Skip()
	#edited 16.11.23
	def onNumStacks( self, event ):
		event.Skip()
	#######

	def ondtStacks( self, event ):
		event.Skip()
			
	def onNumCycles( self, event ):
		event.Skip()
		
	def onSetAnaMod(self, event):
		event.Skip()
		
	def onUseBothLasers(self, event):
		event.Skip()
		
	def onMeasUseExc( self, event ):
		event.Skip()
	
	def onPowerExc( self, event ):
		event.Skip()
	
	
	def onExcTakePower( self, event ):
		event.Skip()
	
	def onSlitWidth( self, event ):
		event.Skip()
	
	
	def onMeasUseSted( self, event ):
		event.Skip()
	
	def onPowerSted( self, event ):
		event.Skip()
	
	
	def onStedTakePower( self, event ):
		event.Skip()
	
	def onMeasAreaMode( self, event ):
		event.Skip()
	
	def onMeasLightSheet( self, event ):
		event.Skip()

	def onMeasCustom( self, event ):
		event.Skip()
		
	def onMeasStart( self, event ):
		event.Skip()
	
	def onMeasAbort( self, event ):
		event.Skip()
		
	def onStartCleaning( self, event ):
		event.Skip()
		
	def onMeasShowStack( self, event ):
		event.Skip()
	
	
	def onRemHolo( self, event ):
		event.Skip()
	
	def onHoloPrio( self, event ):
		event.Skip()
		
	def onHoloStackChoice( self, event ):
		event.Skip()

	def onChooseFluoPos(self, event):
		event.Skip()
			
	def onModeChoice( self, event ):
		event.Skip()
	

