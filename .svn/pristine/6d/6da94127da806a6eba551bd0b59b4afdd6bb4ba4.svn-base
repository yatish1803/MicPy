# -*- coding: utf-8 -*- 

###########################################################################
## Python code generated with wxFormBuilder (version Sep  8 2010)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx

###########################################################################
## Class _StedMiserbControlWindow
###########################################################################

class _StedMiserbControlWindow ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = u"STED-MISERB Control Window", pos = wx.DefaultPosition, size = wx.Size( 665,405 ), style = wx.CAPTION|wx.MINIMIZE_BOX|wx.SYSTEM_MENU|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.Size( 665,405 ), wx.Size( 665,-1 ) )
		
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
		
		fgSizer2 = wx.FlexGridSizer( 2, 6, 0, 0 )
		fgSizer2.SetFlexibleDirection( wx.BOTH )
		fgSizer2.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticText2 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Exc. (491nm)", wx.DefaultPosition, wx.DefaultSize, 0 )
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
		
		self.m_staticText3 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"STED (560nm)", wx.DefaultPosition, wx.DefaultSize, 0 )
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
		
		self.m_staticText5 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"mW", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText5.Wrap( -1 )
		fgSizer2.Add( self.m_staticText5, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		fgSizer1.Add( fgSizer2, 1, wx.EXPAND, 5 )
		
		self.m_staticline1 = wx.StaticLine( self.smBeamCtrlPanel, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer1.Add( self.m_staticline1, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.m_staticText6 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Hologram Control", wx.DefaultPosition, wx.DefaultSize, 0 )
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
		
		self.m_staticText7 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Exc.", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText7.Wrap( -1 )
		fgSizer3.Add( self.m_staticText7, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.cb_smHpExBlockbySLM = wx.CheckBox( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer3.Add( self.cb_smHpExBlockbySLM, 0, wx.ALIGN_CENTER_HORIZONTAL|wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		c_smHpExTypeChoices = [ u"constant", u"grating", u"miserbAxicon", u"miserbLens" ]
		self.c_smHpExType = wx.Choice( self.smBeamCtrlPanel, wx.ID_ANY, wx.DefaultPosition, wx.Size( 100,-1 ), c_smHpExTypeChoices, 0 )
		self.c_smHpExType.SetSelection( 0 )
		fgSizer3.Add( self.c_smHpExType, 0, wx.ALIGN_CENTER|wx.ALIGN_CENTER_VERTICAL|wx.ALL|wx.EXPAND, 0 )
		
		self.m_staticText11 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Center (x/y)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText11.Wrap( -1 )
		fgSizer3.Add( self.m_staticText11, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpExCenterX = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExCenterX, 0, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.tc_smHpExCenterY = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExCenterY, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		self.m_staticText12 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Grating (px/py)", wx.DefaultPosition, wx.DefaultSize, 0 )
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
		
		self.m_staticText15 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Period", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText15.Wrap( -1 )
		fgSizer3.Add( self.m_staticText15, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpExPAx = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpExPAx, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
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
		fgSizer3.Add( self.m_staticline3, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.m_staticText8 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"STED", wx.Point( -1,-1 ), wx.DefaultSize, 0 )
		self.m_staticText8.Wrap( -1 )
		fgSizer3.Add( self.m_staticText8, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL|wx.TOP, 5 )
		
		self.cb_smHpStedBlockbySLM = wx.CheckBox( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer3.Add( self.cb_smHpStedBlockbySLM, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		c_smHpStedTypeChoices = [ u"constant", u"grating", u"miserbAxicon", u"miserbLens" ]
		self.c_smHpStedType = wx.Choice( self.smBeamCtrlPanel, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, c_smHpStedTypeChoices, 0 )
		self.c_smHpStedType.SetSelection( 0 )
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
		
		self.m_staticText151 = wx.StaticText( self.smBeamCtrlPanel, wx.ID_ANY, u"Period", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.m_staticText151.Wrap( -1 )
		fgSizer3.Add( self.m_staticText151, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_RIGHT|wx.ALL, 5 )
		
		self.tc_smHpStedPAx = wx.TextCtrl( self.smBeamCtrlPanel, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		fgSizer3.Add( self.tc_smHpStedPAx, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 0 )
		
		
		fgSizer3.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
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
		
		self.cb_smApplyCorrHolo = wx.CheckBox( self.smBeamCtrlPanel, wx.ID_ANY, u"Apply Correction", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.cb_smApplyCorrHolo.SetValue(True) 
		fgSizer4.Add( self.cb_smApplyCorrHolo, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		
		fgSizer4.AddSpacer( ( 280, 0), 1, wx.EXPAND, 5 )
		
		self.cb_smHpAutoApply = wx.CheckBox( self.smBeamCtrlPanel, wx.ID_ANY, u"Apply on 'Enter' key", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.cb_smHpAutoApply.SetValue(True) 
		fgSizer4.Add( self.cb_smHpAutoApply, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.b_smHpGenerate = wx.Button( self.smBeamCtrlPanel, wx.ID_ANY, u"Generate", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer4.Add( self.b_smHpGenerate, 0, wx.ALL, 5 )
		
		fgSizer1.Add( fgSizer4, 1, wx.EXPAND, 5 )
		
		self.smBeamCtrlPanel.SetSizer( fgSizer1 )
		self.smBeamCtrlPanel.Layout()
		fgSizer1.Fit( self.smBeamCtrlPanel )
		self.smMainNotebook.AddPage( self.smBeamCtrlPanel, u"Beam Control", True )
		self.smAlignmentPanel = wx.Panel( self.smMainNotebook, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		fgSizer5 = wx.FlexGridSizer( 2, 1, 0, 0 )
		fgSizer5.SetFlexibleDirection( wx.BOTH )
		fgSizer5.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.m_staticline21 = wx.StaticLine( self.smAlignmentPanel, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer5.Add( self.m_staticline21, 0, wx.EXPAND |wx.ALL, 5 )
		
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
		
		fgSizer6.Add( self.m_staticText49, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.m_staticText46 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Center c (px)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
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
		
		fgSizer6.Add( self.m_staticText491, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.m_staticText461 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Center c (px)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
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
		
		fgSizer5.Add( fgSizer6, 1, wx.EXPAND, 5 )
		
		self.m_staticline211 = wx.StaticLine( self.smAlignmentPanel, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer5.Add( self.m_staticline211, 0, wx.EXPAND |wx.ALL, 5 )
		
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
		
		fgSizer62.Add( self.m_staticText492, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.m_staticText462 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Center c (px)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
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
		
		fgSizer62.Add( self.m_staticText4911, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.m_staticText4611 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"Center c (px)", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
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
		
		fgSizer5.Add( fgSizer62, 1, wx.EXPAND, 5 )
		
		self.m_staticline2111 = wx.StaticLine( self.smAlignmentPanel, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer5.Add( self.m_staticline2111, 0, wx.EXPAND |wx.ALL, 5 )
		
		fgSizer8 = wx.FlexGridSizer( 2, 2, 0, 0 )
		fgSizer8.SetFlexibleDirection( wx.BOTH )
		fgSizer8.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.t_smAlRunning = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"alignment not running", wx.DefaultPosition, wx.Size( 457,-1 ), wx.ALIGN_CENTRE )
		self.t_smAlRunning.Wrap( -1 )
		self.t_smAlRunning.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 90, False, wx.EmptyString ) )
		
		fgSizer8.Add( self.t_smAlRunning, 0, wx.ALIGN_CENTER_HORIZONTAL|wx.ALL, 5 )
		
		self.b_smAlAbort = wx.Button( self.smAlignmentPanel, wx.ID_ANY, u"Abort AutoAlign", wx.DefaultPosition, wx.DefaultSize, 0 )
		fgSizer8.Add( self.b_smAlAbort, 0, wx.ALIGN_RIGHT|wx.ALL, 0 )
		
		fgSizer5.Add( fgSizer8, 1, wx.EXPAND, 5 )
		
		self.m_staticline21111 = wx.StaticLine( self.smAlignmentPanel, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		fgSizer5.Add( self.m_staticline21111, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.m_staticText1422 = wx.StaticText( self.smAlignmentPanel, wx.ID_ANY, u"BFP Ellipse Fitting", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.m_staticText1422.Wrap( -1 )
		self.m_staticText1422.SetFont( wx.Font( wx.NORMAL_FONT.GetPointSize(), 70, 90, 92, False, wx.EmptyString ) )
		
		fgSizer5.Add( self.m_staticText1422, 0, wx.ALL, 5 )
		
		self.smAlignmentPanel.SetSizer( fgSizer5 )
		self.smAlignmentPanel.Layout()
		fgSizer5.Fit( self.smAlignmentPanel )
		self.smMainNotebook.AddPage( self.smAlignmentPanel, u"Alignment", False )
		self.smMeasCtrl = wx.Panel( self.smMainNotebook, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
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
		self.cb_smApplyCorrHolo.Bind( wx.EVT_CHECKBOX, self.onSmApplyCorrHolo )
		self.b_smHpGenerate.Bind( wx.EVT_BUTTON, self.onSmHpGenerate )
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
		self.tc_smAlYZAvgFrames.Bind( wx.EVT_KILL_FOCUS, self.onAlYZAvgFrames )
		self.tc_smAlYZAvgFrames.Bind( wx.EVT_TEXT_ENTER, self.onAlYZAvgFrames )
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
		self.b_smAlAbort.Bind( wx.EVT_BUTTON, self.onAlAbort )
	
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
	
	
	def onSmApplyCorrHolo( self, event ):
		event.Skip()
	
	def onSmHpGenerate( self, event ):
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
	
	def onAlYZAvgFrames( self, event ):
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
	
	def onAlAbort( self, event ):
		event.Skip()
	

