# -*- coding: utf-8 -*- 

###########################################################################
## Python code generated with wxFormBuilder (version Sep  8 2010)
## http://www.wxformbuilder.org/
##
## PLEASE DO "NOT" EDIT THIS FILE!
###########################################################################

import wx
import wx.aui

wx.ID_ANY = 1000

###########################################################################
## Class _MiserbControlWindow
###########################################################################

class _MiserbControlWindow ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = u"Miserb Control beta", pos = wx.DefaultPosition, size = wx.Size( 800,460 ), style = wx.CAPTION|wx.MINIMIZE|wx.MINIMIZE_BOX|wx.SYSTEM_MENU|wx.NO_BORDER|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.Size( -1,-1 ), wx.DefaultSize )
		self.SetExtraStyle( wx.FRAME_EX_CONTEXTHELP )
		
		siz_0 = wx.BoxSizer( wx.VERTICAL )
		
		self.nbo_all = wx.aui.AuiNotebook( self, wx.ID_ANY, wx.DefaultPosition, wx.Size( -1,-1 ), 0 )
		self.nbo_all.SetMinSize( wx.Size( 800,470 ) )
		
		self.pan_holo = wx.Panel( self.nbo_all, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		siz_0_1 = wx.FlexGridSizer( 2, 2, 0, 0 )
		siz_0_1.SetFlexibleDirection( wx.BOTH )
		siz_0_1.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.nbo_holo = wx.Notebook( self.pan_holo, wx.ID_ANY, wx.DefaultPosition, wx.Size( 550,-1 ), wx.NB_LEFT )
		self.pan_holo_load = wx.Panel( self.nbo_holo, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		siz_0_1_0 = wx.BoxSizer( wx.HORIZONTAL )
		
		siz_0_1_0_0 = wx.BoxSizer( wx.VERTICAL )
		
		self.tex_load_sections_loaded = wx.StaticText( self.pan_holo_load, wx.ID_ANY, u"sections", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_load_sections_loaded.Wrap( -1 )
		siz_0_1_0_0.Add( self.tex_load_sections_loaded, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		lib_load_sections_loadedChoices = []
		self.lib_load_sections_loaded = wx.ListBox( self.pan_holo_load, wx.ID_ANY, wx.DefaultPosition, wx.Size( 200,-1 ), lib_load_sections_loadedChoices, wx.LB_ALWAYS_SB|wx.LB_HSCROLL|wx.LB_SINGLE|wx.LB_SORT|wx.ALWAYS_SHOW_SB|wx.HSCROLL|wx.NO_BORDER|wx.VSCROLL )
		siz_0_1_0_0.Add( self.lib_load_sections_loaded, 1, wx.EXPAND, 5 )
		
		self.but_load_sections_toggle = wx.ToggleButton( self.pan_holo_load, wx.ID_ANY, u"select / deselect", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_1_0_0.Add( self.but_load_sections_toggle, 0, wx.EXPAND|wx.TOP, 5 )
		
		self.tex_load_sections_selected = wx.StaticText( self.pan_holo_load, wx.ID_ANY, u"selected:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_load_sections_selected.Wrap( -1 )
		siz_0_1_0_0.Add( self.tex_load_sections_selected, 0, wx.ALIGN_CENTER, 5 )
		
		self.tec_load_sections_selected = wx.TextCtrl( self.pan_holo_load, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( -1,-1 ), wx.TE_READONLY|wx.NO_BORDER )
		self.tec_load_sections_selected.SetForegroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_BTNTEXT ) )
		self.tec_load_sections_selected.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_BTNHIGHLIGHT ) )
		
		siz_0_1_0_0.Add( self.tec_load_sections_selected, 0, wx.EXPAND, 5 )
		
		self.but_load_sections_delete = wx.Button( self.pan_holo_load, wx.ID_ANY, u"remove selected (not delete)", wx.DefaultPosition, wx.Size( -1,-1 ), 0 )
		siz_0_1_0_0.Add( self.but_load_sections_delete, 0, wx.EXPAND|wx.TOP, 5 )
		
		self.but_load_sections_savechanges = wx.Button( self.pan_holo_load, wx.ID_ANY, u"SAVE CHANGES TO FILE", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_1_0_0.Add( self.but_load_sections_savechanges, 0, wx.ALIGN_CENTER|wx.EXPAND|wx.TOP, 5 )
		
		siz_0_1_0.Add( siz_0_1_0_0, 0, wx.EXPAND, 5 )
		
		self.lin_holo_load_0 = wx.StaticLine( self.pan_holo_load, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_1_0.Add( self.lin_holo_load_0, 0, wx.EXPAND|wx.LEFT|wx.RIGHT, 5 )
		
		siz_0_1_0_1 = wx.BoxSizer( wx.VERTICAL )
		
		self.tex_load_sections_edit = wx.StaticText( self.pan_holo_load, wx.ID_ANY, u"maniplute selected section:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_load_sections_edit.Wrap( -1 )
		siz_0_1_0_1.Add( self.tex_load_sections_edit, 0, wx.ALL, 5 )
		
		siz_0_1_0_1_0 = wx.BoxSizer( wx.HORIZONTAL )
		
		cbo_load_sections_optionsChoices = []
		self.cbo_load_sections_options = wx.ComboBox( self.pan_holo_load, wx.ID_ANY, u"choose property", wx.DefaultPosition, wx.Size( -1,-1 ), cbo_load_sections_optionsChoices, wx.CB_DROPDOWN|wx.CB_READONLY|wx.CB_SORT|wx.TE_PROCESS_ENTER )
		siz_0_1_0_1_0.Add( self.cbo_load_sections_options, 2, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		self.tex_load_sections_func = wx.StaticText( self.pan_holo_load, wx.ID_ANY, u"hidden funct:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_load_sections_func.Wrap( -1 )
		siz_0_1_0_1_0.Add( self.tex_load_sections_func, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_1_0_1.Add( siz_0_1_0_1_0, 1, wx.EXPAND, 5 )
		
		self.tec_load_sections_func = wx.TextCtrl( self.pan_holo_load, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( -1,-1 ), wx.TE_READONLY|wx.NO_BORDER )
		self.tec_load_sections_func.SetForegroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_BTNTEXT ) )
		self.tec_load_sections_func.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_BTNHIGHLIGHT ) )
		
		siz_0_1_0_1.Add( self.tec_load_sections_func, 0, wx.ALIGN_CENTER|wx.ALL|wx.EXPAND, 5 )
		
		siz_0_1_0_1_1 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_load_sections_val = wx.StaticText( self.pan_holo_load, wx.ID_ANY, u"value:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_load_sections_val.Wrap( -1 )
		siz_0_1_0_1_1.Add( self.tex_load_sections_val, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_load_sections_val = wx.TextCtrl( self.pan_holo_load, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( -1,-1 ), wx.TE_READONLY|wx.NO_BORDER )
		self.tec_load_sections_val.SetForegroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_BTNTEXT ) )
		self.tec_load_sections_val.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_BTNHIGHLIGHT ) )
		
		siz_0_1_0_1_1.Add( self.tec_load_sections_val, 1, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_load_sections_1 = wx.StaticLine( self.pan_holo_load, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_1_0_1_1.Add( self.lin_load_sections_1, 0, wx.ALL|wx.EXPAND, 5 )
		
		self.but_load_sections_rename = wx.Button( self.pan_holo_load, wx.ID_ANY, u"rename:", wx.DefaultPosition, wx.Size( 80,-1 ), 0 )
		siz_0_1_0_1_1.Add( self.but_load_sections_rename, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_1_0_1.Add( siz_0_1_0_1_1, 1, wx.EXPAND, 5 )
		
		siz_0_1_0_1_2 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.but_load_sections_changeval = wx.Button( self.pan_holo_load, wx.ID_ANY, u"change value:", wx.DefaultPosition, wx.Size( -1,-1 ), 0 )
		siz_0_1_0_1_2.Add( self.but_load_sections_changeval, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_load_sections_changeval = wx.TextCtrl( self.pan_holo_load, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( -1,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_0_1_2.Add( self.tec_load_sections_changeval, 1, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_load_sections2 = wx.StaticLine( self.pan_holo_load, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_1_0_1_2.Add( self.lin_load_sections2, 0, wx.ALL|wx.EXPAND, 5 )
		
		self.tec_load_sections_rename = wx.TextCtrl( self.pan_holo_load, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 80,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_0_1_2.Add( self.tec_load_sections_rename, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_1_0_1.Add( siz_0_1_0_1_2, 1, wx.EXPAND, 5 )
		
		self.lin_holo_load_2 = wx.StaticLine( self.pan_holo_load, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		siz_0_1_0_1.Add( self.lin_holo_load_2, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.tex_load_holo_gen = wx.StaticText( self.pan_holo_load, wx.ID_ANY, u"generate hologram with selected section:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_load_holo_gen.Wrap( -1 )
		siz_0_1_0_1.Add( self.tex_load_holo_gen, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		siz_0_1_0_1_3 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.cbx_load_holo_gen = wx.CheckBox( self.pan_holo_load, wx.ID_ANY, u"uncorrected", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_1_0_1_3.Add( self.cbx_load_holo_gen, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		cbo_load_holo_genChoices = []
		self.cbo_load_holo_gen = wx.ComboBox( self.pan_holo_load, wx.ID_ANY, u"choose hologram type", wx.DefaultPosition, wx.Size( -1,-1 ), cbo_load_holo_genChoices, wx.CB_DROPDOWN|wx.CB_READONLY|wx.CB_SORT )
		siz_0_1_0_1_3.Add( self.cbo_load_holo_gen, 1, wx.ALIGN_CENTER|wx.ALL, 0 )
		
		siz_0_1_0_1.Add( siz_0_1_0_1_3, 1, wx.EXPAND, 5 )
		
		siz_0_1_0_1_4 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_load_holo_genname = wx.StaticText( self.pan_holo_load, wx.ID_ANY, u"name: ", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_load_holo_genname.Wrap( -1 )
		siz_0_1_0_1_4.Add( self.tex_load_holo_genname, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_load_holo_genname = wx.TextCtrl( self.pan_holo_load, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( -1,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_0_1_4.Add( self.tec_load_holo_genname, 1, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.but_hologenname = wx.Button( self.pan_holo_load, wx.ID_ANY, u"generate", wx.DefaultPosition, wx.Size( -1,-1 ), 0 )
		siz_0_1_0_1_4.Add( self.but_hologenname, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_1_0_1.Add( siz_0_1_0_1_4, 1, wx.EXPAND, 5 )
		
		self.lin_holo_load_3 = wx.StaticLine( self.pan_holo_load, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		siz_0_1_0_1.Add( self.lin_holo_load_3, 0, wx.ALL|wx.EXPAND, 5 )
		
		self.tex_load_holo_loadholo = wx.StaticText( self.pan_holo_load, wx.ID_ANY, u"load holograms:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_load_holo_loadholo.Wrap( -1 )
		siz_0_1_0_1.Add( self.tex_load_holo_loadholo, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.fop_load_holo_getdir = wx.DirPickerCtrl( self.pan_holo_load, wx.ID_ANY, u"folder of holograms", u"Select a folder", wx.DefaultPosition, wx.DefaultSize, wx.DIRP_DEFAULT_STYLE|wx.DIRP_DIR_MUST_EXIST|wx.DIRP_USE_TEXTCTRL )
		siz_0_1_0_1.Add( self.fop_load_holo_getdir, 0, wx.ALIGN_CENTER|wx.ALL|wx.EXPAND, 5 )
		
		siz_0_1_0_1_5 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_load_holo_holoname = wx.StaticText( self.pan_holo_load, wx.ID_ANY, u"name prefix: ", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_load_holo_holoname.Wrap( -1 )
		siz_0_1_0_1_5.Add( self.tex_load_holo_holoname, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_load_holo_holoname = wx.TextCtrl( self.pan_holo_load, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( -1,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_0_1_5.Add( self.tec_load_holo_holoname, 1, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_1_0_1.Add( siz_0_1_0_1_5, 1, wx.EXPAND, 5 )
		
		self.tex_load_holo_load_name = wx.StaticText( self.pan_holo_load, wx.ID_ANY, u"name = 'name' in metaInfo  or if not given filename ", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_load_holo_load_name.Wrap( -1 )
		siz_0_1_0_1.Add( self.tex_load_holo_load_name, 0, wx.ALL, 5 )
		
		siz_0_1_0_1_6 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_load_holo_load_load = wx.StaticText( self.pan_holo_load, wx.ID_ANY, u"load:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_load_holo_load_load.Wrap( -1 )
		siz_0_1_0_1_6.Add( self.tex_load_holo_load_load, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.but_load_holo_load_asis = wx.Button( self.pan_holo_load, wx.ID_ANY, u"as is", wx.DefaultPosition, wx.Size( -1,-1 ), 0 )
		siz_0_1_0_1_6.Add( self.but_load_holo_load_asis, 1, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.but_load_holo_load_assingle = wx.Button( self.pan_holo_load, wx.ID_ANY, u"as single holograms", wx.DefaultPosition, wx.Size( -1,-1 ), 0 )
		siz_0_1_0_1_6.Add( self.but_load_holo_load_assingle, 0, wx.ALL, 5 )
		
		self.but_load_holo_load_asstack = wx.Button( self.pan_holo_load, wx.ID_ANY, u"as one stack", wx.DefaultPosition, wx.Size( -1,-1 ), 0 )
		siz_0_1_0_1_6.Add( self.but_load_holo_load_asstack, 0, wx.ALL, 5 )
		
		siz_0_1_0_1.Add( siz_0_1_0_1_6, 1, wx.EXPAND, 5 )
		
		siz_0_1_0.Add( siz_0_1_0_1, 1, wx.EXPAND, 5 )
		
		self.pan_holo_load.SetSizer( siz_0_1_0 )
		self.pan_holo_load.Layout()
		siz_0_1_0.Fit( self.pan_holo_load )
		self.nbo_holo.AddPage( self.pan_holo_load, u"load", True )
		self.pan_holo_edit = wx.Panel( self.nbo_holo, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		siz_0_1_1 = wx.BoxSizer( wx.VERTICAL )
		
		siz_0_1_1_0 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.but_edit_holo_active = wx.Button( self.pan_holo_edit, wx.ID_ANY, u"get active hologram", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_1_1_0.Add( self.but_edit_holo_active, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_slm = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_READONLY|wx.NO_BORDER )
		self.tec_edit_holo_slm.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_BTNHIGHLIGHT ) )
		
		siz_0_1_1_0.Add( self.tec_edit_holo_slm, 1, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tex_edit_holo_slmstackpos = wx.StaticText( self.pan_holo_edit, wx.ID_ANY, u"position in stack:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_edit_holo_slmstackpos.Wrap( -1 )
		siz_0_1_1_0.Add( self.tex_edit_holo_slmstackpos, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_edit_holo_slmstackpos = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 50,-1 ), wx.TE_READONLY|wx.NO_BORDER )
		self.tec_edit_holo_slmstackpos.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_BTNHIGHLIGHT ) )
		
		siz_0_1_1_0.Add( self.tec_edit_holo_slmstackpos, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_1_1.Add( siz_0_1_1_0, 0, wx.EXPAND, 5 )
		
		self.lin_edit_0 = wx.StaticLine( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		siz_0_1_1.Add( self.lin_edit_0, 0, wx.EXPAND |wx.ALL, 5 )
		
		siz_0_1_1_1 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_edit_holo_selected = wx.StaticText( self.pan_holo_edit, wx.ID_ANY, u"selected hologram:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_edit_holo_selected.Wrap( -1 )
		siz_0_1_1_1.Add( self.tex_edit_holo_selected, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_edit_holo_selected = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_READONLY|wx.NO_BORDER )
		self.tec_edit_holo_selected.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_BTNHIGHLIGHT ) )
		
		siz_0_1_1_1.Add( self.tec_edit_holo_selected, 1, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_1_1.Add( siz_0_1_1_1, 0, wx.EXPAND, 5 )
		
		self.lin_edit_1 = wx.StaticLine( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		siz_0_1_1.Add( self.lin_edit_1, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.tex_edit_holo_properties = wx.StaticText( self.pan_holo_edit, wx.ID_ANY, u"Properties of selected hologram (instanly applied to selected hologram)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_edit_holo_properties.Wrap( -1 )
		siz_0_1_1.Add( self.tex_edit_holo_properties, 0, wx.ALL, 5 )
		
		siz_0_1_1_2 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_edit_holo_name = wx.StaticText( self.pan_holo_edit, wx.ID_ANY, u"name", wx.DefaultPosition, wx.Size( 40,-1 ), 0 )
		self.tex_edit_holo_name.Wrap( -1 )
		siz_0_1_1_2.Add( self.tex_edit_holo_name, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		cbo_edit_holo_0Choices = []
		self.cbo_edit_holo_0 = wx.Choice( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,-1 ), cbo_edit_holo_0Choices, 0 )
		self.cbo_edit_holo_0.SetSelection( 0 )
		siz_0_1_1_2.Add( self.cbo_edit_holo_0, 0, wx.ALL, 5 )
		
		cbo_edit_holo_1Choices = []
		self.cbo_edit_holo_1 = wx.Choice( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,-1 ), cbo_edit_holo_1Choices, 0 )
		self.cbo_edit_holo_1.SetSelection( 0 )
		siz_0_1_1_2.Add( self.cbo_edit_holo_1, 0, wx.ALL, 5 )
		
		cbo_edit_holo_2Choices = []
		self.cbo_edit_holo_2 = wx.Choice( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,-1 ), cbo_edit_holo_2Choices, 0 )
		self.cbo_edit_holo_2.SetSelection( 0 )
		siz_0_1_1_2.Add( self.cbo_edit_holo_2, 0, wx.ALL, 5 )
		
		cbo_edit_holo_3Choices = []
		self.cbo_edit_holo_3 = wx.Choice( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,-1 ), cbo_edit_holo_3Choices, 0 )
		self.cbo_edit_holo_3.SetSelection( 0 )
		siz_0_1_1_2.Add( self.cbo_edit_holo_3, 0, wx.ALL, 5 )
		
		cbo_edit_holo_4Choices = []
		self.cbo_edit_holo_4 = wx.Choice( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,-1 ), cbo_edit_holo_4Choices, 0 )
		self.cbo_edit_holo_4.SetSelection( 0 )
		siz_0_1_1_2.Add( self.cbo_edit_holo_4, 0, wx.ALL, 5 )
		
		cbo_edit_holo_5Choices = []
		self.cbo_edit_holo_5 = wx.Choice( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,-1 ), cbo_edit_holo_5Choices, 0 )
		self.cbo_edit_holo_5.SetSelection( 0 )
		siz_0_1_1_2.Add( self.cbo_edit_holo_5, 0, wx.ALL, 5 )
		
		cbo_edit_holo_6Choices = []
		self.cbo_edit_holo_6 = wx.Choice( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,-1 ), cbo_edit_holo_6Choices, 0 )
		self.cbo_edit_holo_6.SetSelection( 0 )
		siz_0_1_1_2.Add( self.cbo_edit_holo_6, 0, wx.ALL, 5 )
		
		cbo_edit_holo_7Choices = []
		self.cbo_edit_holo_7 = wx.Choice( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,-1 ), cbo_edit_holo_7Choices, 0 )
		self.cbo_edit_holo_7.SetSelection( 0 )
		siz_0_1_1_2.Add( self.cbo_edit_holo_7, 0, wx.ALL, 5 )
		
		cbo_edit_holo_8Choices = []
		self.cbo_edit_holo_8 = wx.Choice( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,-1 ), cbo_edit_holo_8Choices, 0 )
		self.cbo_edit_holo_8.SetSelection( 0 )
		siz_0_1_1_2.Add( self.cbo_edit_holo_8, 0, wx.ALL, 5 )
		
		siz_0_1_1.Add( siz_0_1_1_2, 0, wx.EXPAND, 5 )
		
		siz_0_1_1_3 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_edit_holo_value = wx.StaticText( self.pan_holo_edit, wx.ID_ANY, u"value", wx.DefaultPosition, wx.Size( 40,-1 ), 0 )
		self.tex_edit_holo_value.Wrap( -1 )
		siz_0_1_1_3.Add( self.tex_edit_holo_value, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_edit_holo_value_0 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_3.Add( self.tec_edit_holo_value_0, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_value_1 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_3.Add( self.tec_edit_holo_value_1, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_value_2 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_3.Add( self.tec_edit_holo_value_2, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_value_3 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_3.Add( self.tec_edit_holo_value_3, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_value_4 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_3.Add( self.tec_edit_holo_value_4, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_value_5 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_3.Add( self.tec_edit_holo_value_5, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_value_6 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_3.Add( self.tec_edit_holo_value_6, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_value_7 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_3.Add( self.tec_edit_holo_value_7, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_value_8 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_3.Add( self.tec_edit_holo_value_8, 0, wx.ALL, 5 )
		
		siz_0_1_1.Add( siz_0_1_1_3, 0, wx.EXPAND, 5 )
		
		siz_0_1_1_4 = wx.BoxSizer( wx.HORIZONTAL )
		
		
		siz_0_1_1_4.AddSpacer( ( 40, 0), 0, wx.ALL, 5 )
		
		self.spb_edit_holo_0 = wx.SpinButton( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,30 ), 0 )
		siz_0_1_1_4.Add( self.spb_edit_holo_0, 0, wx.ALL, 5 )
		
		self.spb_edit_holo_1 = wx.SpinButton( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,30 ), 0 )
		siz_0_1_1_4.Add( self.spb_edit_holo_1, 0, wx.ALL, 5 )
		
		self.spb_edit_holo_2 = wx.SpinButton( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,30 ), 0 )
		siz_0_1_1_4.Add( self.spb_edit_holo_2, 0, wx.ALL, 5 )
		
		self.spb_edit_holo_3 = wx.SpinButton( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,30 ), 0 )
		siz_0_1_1_4.Add( self.spb_edit_holo_3, 0, wx.ALL, 5 )
		
		self.spb_edit_holo_4 = wx.SpinButton( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,30 ), 0 )
		siz_0_1_1_4.Add( self.spb_edit_holo_4, 0, wx.ALL, 5 )
		
		self.spb_edit_holo_5 = wx.SpinButton( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,30 ), 0 )
		siz_0_1_1_4.Add( self.spb_edit_holo_5, 0, wx.ALL, 5 )
		
		self.spb_edit_holo_6 = wx.SpinButton( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,30 ), 0 )
		siz_0_1_1_4.Add( self.spb_edit_holo_6, 0, wx.ALL, 5 )
		
		self.spb_edit_holo_7 = wx.SpinButton( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,30 ), 0 )
		siz_0_1_1_4.Add( self.spb_edit_holo_7, 0, wx.ALL, 5 )
		
		self.spb_edit_holo_8 = wx.SpinButton( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.Size( 40,30 ), 0 )
		siz_0_1_1_4.Add( self.spb_edit_holo_8, 0, wx.ALL, 5 )
		
		siz_0_1_1.Add( siz_0_1_1_4, 0, wx.EXPAND, 5 )
		
		siz_0_1_1_5 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_edit_holo_change = wx.StaticText( self.pan_holo_edit, wx.ID_ANY, u"change", wx.DefaultPosition, wx.Size( 40,-1 ), 0 )
		self.tex_edit_holo_change.Wrap( -1 )
		siz_0_1_1_5.Add( self.tex_edit_holo_change, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_edit_holo_change_0 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, u"0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_5.Add( self.tec_edit_holo_change_0, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_change_1 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, u"0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_5.Add( self.tec_edit_holo_change_1, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_change_2 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, u"0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_5.Add( self.tec_edit_holo_change_2, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_change_3 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, u"0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_5.Add( self.tec_edit_holo_change_3, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_change_4 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, u"0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_5.Add( self.tec_edit_holo_change_4, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_change_5 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, u"0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_5.Add( self.tec_edit_holo_change_5, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_change_6 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, u"0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_5.Add( self.tec_edit_holo_change_6, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_change_7 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, u"0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_5.Add( self.tec_edit_holo_change_7, 0, wx.ALL, 5 )
		
		self.tec_edit_holo_change_8 = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, u"0", wx.DefaultPosition, wx.Size( 40,-1 ), wx.TE_PROCESS_ENTER )
		siz_0_1_1_5.Add( self.tec_edit_holo_change_8, 0, wx.ALL, 5 )
		
		siz_0_1_1.Add( siz_0_1_1_5, 0, wx.EXPAND, 5 )
		
		siz_0_1_1_6 = wx.BoxSizer( wx.HORIZONTAL )
		
		
		siz_0_1_1_6.AddSpacer( ( 40, 0), 0, wx.ALL|wx.EXPAND, 5 )
		
		self.cbx_edit_holo_live = wx.CheckBox( self.pan_holo_edit, wx.ID_ANY, u"show directy (live)", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_1_1_6.Add( self.cbx_edit_holo_live, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.but_edit_holo_plusall = wx.Button( self.pan_holo_edit, wx.ID_ANY, u"+ all", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_1_1_6.Add( self.but_edit_holo_plusall, 0, wx.ALL, 5 )
		
		self.but_edit_holo_minusall = wx.Button( self.pan_holo_edit, wx.ID_ANY, u"- all", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_1_1_6.Add( self.but_edit_holo_minusall, 0, wx.ALL, 5 )
		
		siz_0_1_1.Add( siz_0_1_1_6, 0, wx.EXPAND, 5 )
		
		self.lin_edit_2 = wx.StaticLine( self.pan_holo_edit, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		siz_0_1_1.Add( self.lin_edit_2, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.tex_edit_holo_save = wx.StaticText( self.pan_holo_edit, wx.ID_ANY, u"Save Hologram", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_edit_holo_save.Wrap( -1 )
		siz_0_1_1.Add( self.tex_edit_holo_save, 0, wx.ALL, 5 )
		
		siz_0_1_1_7 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_edit_holo_saveselected = wx.StaticText( self.pan_holo_edit, wx.ID_ANY, u"save selected to file:", wx.DefaultPosition, wx.Size( 130,-1 ), 0 )
		self.tex_edit_holo_saveselected.Wrap( -1 )
		siz_0_1_1_7.Add( self.tex_edit_holo_saveselected, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.fop_edit_holo_saveselected = wx.DirPickerCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, u"Select a folder", wx.DefaultPosition, wx.DefaultSize, wx.DIRP_DIR_MUST_EXIST )
		siz_0_1_1_7.Add( self.fop_edit_holo_saveselected, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tex_edit_holo_saveselectedname = wx.StaticText( self.pan_holo_edit, wx.ID_ANY, u"filename:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_edit_holo_saveselectedname.Wrap( -1 )
		siz_0_1_1_7.Add( self.tex_edit_holo_saveselectedname, 0, wx.ALIGN_CENTER|wx.ALL|wx.LEFT, 5 )
		
		self.tec_edit_holo_saveselectedname = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		siz_0_1_1_7.Add( self.tec_edit_holo_saveselectedname, 1, wx.ALIGN_CENTER|wx.LEFT, 5 )
		
		self.but_edit_holo_saveselected = wx.Button( self.pan_holo_edit, wx.ID_ANY, u"save as .h5", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_1_1_7.Add( self.but_edit_holo_saveselected, 0, wx.ALIGN_BOTTOM|wx.ALL, 5 )
		
		siz_0_1_1.Add( siz_0_1_1_7, 0, wx.EXPAND, 5 )
		
		siz_0_1_1_8 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_edit_holo_saveall = wx.StaticText( self.pan_holo_edit, wx.ID_ANY, u"save all loaded to folder:", wx.DefaultPosition, wx.Size( 130,-1 ), 0 )
		self.tex_edit_holo_saveall.Wrap( -1 )
		siz_0_1_1_8.Add( self.tex_edit_holo_saveall, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.fop_edit_holo_saveall = wx.DirPickerCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, u"Select a folder", wx.DefaultPosition, wx.DefaultSize, wx.DIRP_DIR_MUST_EXIST )
		siz_0_1_1_8.Add( self.fop_edit_holo_saveall, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tex_edit_holo_saveallname = wx.StaticText( self.pan_holo_edit, wx.ID_ANY, u"filename prefix:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_edit_holo_saveallname.Wrap( -1 )
		siz_0_1_1_8.Add( self.tex_edit_holo_saveallname, 0, wx.ALIGN_CENTER|wx.LEFT, 5 )
		
		self.tec_edit_holo_saveallname = wx.TextCtrl( self.pan_holo_edit, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		siz_0_1_1_8.Add( self.tec_edit_holo_saveallname, 1, wx.ALIGN_CENTER|wx.LEFT, 5 )
		
		self.but_edit_holo_saveall = wx.Button( self.pan_holo_edit, wx.ID_ANY, u"save as .h5", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_1_1_8.Add( self.but_edit_holo_saveall, 0, wx.ALIGN_BOTTOM|wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_1_1.Add( siz_0_1_1_8, 0, wx.EXPAND, 5 )
		
		self.pan_holo_edit.SetSizer( siz_0_1_1 )
		self.pan_holo_edit.Layout()
		siz_0_1_1.Fit( self.pan_holo_edit )
		self.nbo_holo.AddPage( self.pan_holo_edit, u"edit loaded holograms", False )
		
		siz_0_1.Add( self.nbo_holo, 1, wx.EXPAND, 5 )
		
		self.pan_holo_loaded = wx.Panel( self.pan_holo, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		siz_0_1_2 = wx.BoxSizer( wx.VERTICAL )
		
		self.tex_loaded_holo_loaded = wx.StaticText( self.pan_holo_loaded, wx.ID_ANY, u"loaded holograms and stacks", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_loaded_holo_loaded.Wrap( -1 )
		siz_0_1_2.Add( self.tex_loaded_holo_loaded, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lic_loaded_holo_loaded = wx.ListCtrl( self.pan_holo_loaded, wx.ID_ANY, wx.DefaultPosition, wx.Size( 260,-1 ), wx.LC_AUTOARRANGE|wx.LC_HRULES|wx.LC_REPORT|wx.LC_SINGLE_SEL|wx.SIMPLE_BORDER|wx.VSCROLL )
		siz_0_1_2.Add( self.lic_loaded_holo_loaded, 1, wx.EXPAND, 5 )
		
		siz_0_1_2_0 = wx.BoxSizer( wx.HORIZONTAL )
		
		siz_0_1_2_0_0 = wx.BoxSizer( wx.VERTICAL )
		
		self.tex_loaded_holo_stackpos = wx.StaticText( self.pan_holo_loaded, wx.ID_ANY, u"position in stack", wx.DefaultPosition, wx.Size( 80,-1 ), 0 )
		self.tex_loaded_holo_stackpos.Wrap( -1 )
		siz_0_1_2_0_0.Add( self.tex_loaded_holo_stackpos, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.spi_loaded_holo_stackpos = wx.SpinCtrl( self.pan_holo_loaded, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( 80,-1 ), wx.SP_ARROW_KEYS, 0, 99, 0 )
		siz_0_1_2_0_0.Add( self.spi_loaded_holo_stackpos, 1, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_1_2_0.Add( siz_0_1_2_0_0, 0, 0, 5 )
		
		self.but_loaded_holo_select = wx.ToggleButton( self.pan_holo_loaded, wx.ID_ANY, u"select / deselect", wx.DefaultPosition, wx.Size( -1,50 ), 0 )
		siz_0_1_2_0.Add( self.but_loaded_holo_select, 1, wx.ALL, 5 )
		
		siz_0_1_2.Add( siz_0_1_2_0, 0, wx.EXPAND, 5 )
		
		siz_0_1_2_1 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.but_loaded_holo_show = wx.Button( self.pan_holo_loaded, wx.ID_ANY, u"show", wx.DefaultPosition, wx.Size( -1,30 ), 0 )
		siz_0_1_2_1.Add( self.but_loaded_holo_show, 1, wx.ALIGN_CENTER|wx.ALL|wx.EXPAND, 5 )
		
		siz_0_1_2.Add( siz_0_1_2_1, 0, wx.EXPAND, 5 )
		
		self.lin_loaded_holo_0 = wx.StaticLine( self.pan_holo_loaded, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		siz_0_1_2.Add( self.lin_loaded_holo_0, 0, wx.EXPAND |wx.ALL, 5 )
		
		siz_0_1_2_2 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.but_loaded_holo_remove = wx.Button( self.pan_holo_loaded, wx.ID_ANY, u"remove", wx.DefaultPosition, wx.Size( 60,-1 ), 0 )
		siz_0_1_2_2.Add( self.but_loaded_holo_remove, 0, wx.ALIGN_CENTER|wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
		
		self.but_loaded_holo_showcorr = wx.Button( self.pan_holo_loaded, wx.ID_ANY, u"show UNcorrected", wx.DefaultPosition, wx.Size( -1,-1 ), 0 )
		siz_0_1_2_2.Add( self.but_loaded_holo_showcorr, 1, wx.ALIGN_CENTER|wx.ALL|wx.EXPAND, 5 )
		
		siz_0_1_2.Add( siz_0_1_2_2, 0, wx.BOTTOM|wx.EXPAND, 5 )
		
		self.pan_holo_loaded.SetSizer( siz_0_1_2 )
		self.pan_holo_loaded.Layout()
		siz_0_1_2.Fit( self.pan_holo_loaded )
		siz_0_1.Add( self.pan_holo_loaded, 1, wx.EXPAND |wx.ALL, 5 )
		
		self.pan_holo.SetSizer( siz_0_1 )
		self.pan_holo.Layout()
		siz_0_1.Fit( self.pan_holo )
		self.nbo_all.AddPage( self.pan_holo, u"holograms", True, wx.NullBitmap )
		self.pan_slmp = wx.Panel( self.nbo_all, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		siz_0_2 = wx.BoxSizer( wx.VERTICAL )
		
		siz_0_2_0 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_notyet = wx.StaticText( self.pan_slmp, wx.ID_ANY, u"not implemented yet", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_notyet.Wrap( -1 )
		siz_0_2_0.Add( self.tex_notyet, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_2.Add( siz_0_2_0, 1, wx.ALIGN_CENTER, 5 )
		
		self.pan_slmp.SetSizer( siz_0_2 )
		self.pan_slmp.Layout()
		siz_0_2.Fit( self.pan_slmp )
		self.nbo_all.AddPage( self.pan_slmp, u"SLM Properties", False, wx.NullBitmap )
		self.pan_meas = wx.Panel( self.nbo_all, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		siz_0_3 = wx.FlexGridSizer( 2, 2, 0, 0 )
		siz_0_3.SetFlexibleDirection( wx.HORIZONTAL )
		siz_0_3.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.nbo_meas = wx.Notebook( self.pan_meas, wx.ID_ANY, wx.DefaultPosition, wx.Size( 550,-1 ), wx.NB_LEFT )
		self.pan_meas_mise = wx.Panel( self.nbo_meas, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		siz_0_3_0 = wx.BoxSizer( wx.VERTICAL )
		
		self.tex_mise_gen_instance = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"generate Miserb instance", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_gen_instance.Wrap( -1 )
		siz_0_3_0.Add( self.tex_mise_gen_instance, 0, 0, 5 )
		
		self.lin_mise_0 = wx.StaticLine( self.pan_meas_mise, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		siz_0_3_0.Add( self.lin_mise_0, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.tex_mise_init_val = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"initial vaules:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_init_val.Wrap( -1 )
		siz_0_3_0.Add( self.tex_mise_init_val, 0, wx.BOTTOM|wx.TOP, 5 )
		
		siz_0_3_0_0 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_mise_init_name = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"name", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_init_name.Wrap( -1 )
		siz_0_3_0_0.Add( self.tex_mise_init_name, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_mise_init_name = wx.TextCtrl( self.pan_meas_mise, wx.ID_ANY, u"mic", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_0.Add( self.tec_mise_init_name, 1, wx.ALL|wx.EXPAND, 5 )
		
		self.lin_mise_init_1 = wx.StaticLine( self.pan_meas_mise, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_0_0.Add( self.lin_mise_init_1, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.cbx_mise_init_cam2 = wx.CheckBox( self.pan_meas_mise, wx.ID_ANY, u"use 2. camera", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		self.cbx_mise_init_cam2.Enable( False )
		
		siz_0_3_0_0.Add( self.cbx_mise_init_cam2, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_mise_init_2 = wx.StaticLine( self.pan_meas_mise, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_0_0.Add( self.lin_mise_init_2, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.but_mise_init_gen = wx.Button( self.pan_meas_mise, wx.ID_ANY, u"generate", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_0.Add( self.but_mise_init_gen, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_0.Add( siz_0_3_0_0, 1, wx.EXPAND, 5 )
		
		self.lin_mise_1 = wx.StaticLine( self.pan_meas_mise, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		siz_0_3_0.Add( self.lin_mise_1, 0, wx.EXPAND |wx.ALL, 5 )
		
		siz_0_3_0_1 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_mise_prop_set = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"set of properties", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_set.Wrap( -1 )
		siz_0_3_0_1.Add( self.tex_mise_prop_set, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_mise_prop_0 = wx.StaticLine( self.pan_meas_mise, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_0_1.Add( self.lin_mise_prop_0, 0, wx.ALIGN_CENTER|wx.ALL|wx.EXPAND, 5 )
		
		self.tex_mise_prop_instance = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"selected instance:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_instance.Wrap( -1 )
		siz_0_3_0_1.Add( self.tex_mise_prop_instance, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_mise_prop_instance = wx.TextCtrl( self.pan_meas_mise, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_READONLY|wx.NO_BORDER )
		self.tec_mise_prop_instance.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_BTNHIGHLIGHT ) )
		
		siz_0_3_0_1.Add( self.tec_mise_prop_instance, 1, wx.ALIGN_CENTER, 5 )
		
		siz_0_3_0.Add( siz_0_3_0_1, 1, wx.EXPAND, 5 )
		
		siz_0_3_0_2 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_mise_prop_name = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"name", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_name.Wrap( -1 )
		siz_0_3_0_2.Add( self.tex_mise_prop_name, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		
		siz_0_3_0_2.AddSpacer( ( 38, 0), 0, 0, 5 )
		
		self.tec_mise_prop_name = wx.TextCtrl( self.pan_meas_mise, wx.ID_ANY, u"default", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_2.Add( self.tec_mise_prop_name, 0, wx.ALL, 5 )
		
		self.lin_mise_prop_1 = wx.StaticLine( self.pan_meas_mise, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_0_2.Add( self.lin_mise_prop_1, 0, wx.ALIGN_CENTER|wx.ALL|wx.EXPAND, 5 )
		
		self.rbu_mise_prop_single = wx.RadioButton( self.pan_meas_mise, wx.ID_ANY, u"single", wx.DefaultPosition, wx.DefaultSize, wx.RB_GROUP )
		self.rbu_mise_prop_single.SetValue( True ) 
		siz_0_3_0_2.Add( self.rbu_mise_prop_single, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_mise_prop_stack = wx.RadioButton( self.pan_meas_mise, wx.ID_ANY, u"stack", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_2.Add( self.rbu_mise_prop_stack, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_mise_prop_2 = wx.StaticLine( self.pan_meas_mise, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_0_2.Add( self.lin_mise_prop_2, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.tex_mise_prop_filename = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"filename prefix", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_filename.Wrap( -1 )
		siz_0_3_0_2.Add( self.tex_mise_prop_filename, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		
		siz_0_3_0_2.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.tec_mise_prop_filename = wx.TextCtrl( self.pan_meas_mise, wx.ID_ANY, u"default", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_2.Add( self.tec_mise_prop_filename, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_0.Add( siz_0_3_0_2, 1, wx.EXPAND, 5 )
		
		siz_0_3_0_3 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_mise_prop_folder = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"output folder", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_folder.Wrap( -1 )
		siz_0_3_0_3.Add( self.tex_mise_prop_folder, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.fop_mise_prop_folder = wx.DirPickerCtrl( self.pan_meas_mise, wx.ID_ANY, u"\\", u"Select a folder", wx.DefaultPosition, wx.DefaultSize, wx.DIRP_DEFAULT_STYLE|wx.DIRP_DIR_MUST_EXIST|wx.DIRP_USE_TEXTCTRL )
		siz_0_3_0_3.Add( self.fop_mise_prop_folder, 1, wx.ALL|wx.EXPAND, 5 )
		
		
		siz_0_3_0_3.AddSpacer( ( 20, 0), 0, 0, 5 )
		
		self.tex_mise_prop_subfolder = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"subfolder", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_subfolder.Wrap( -1 )
		siz_0_3_0_3.Add( self.tex_mise_prop_subfolder, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_mise_prop_subfolder = wx.TextCtrl( self.pan_meas_mise, wx.ID_ANY, u"default", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_3.Add( self.tec_mise_prop_subfolder, 0, wx.ALL, 5 )
		
		siz_0_3_0.Add( siz_0_3_0_3, 0, wx.EXPAND, 5 )
		
		siz_0_3_0_4 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_mise_prop_holo = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"hologram:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_holo.Wrap( -1 )
		siz_0_3_0_4.Add( self.tex_mise_prop_holo, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		
		siz_0_3_0_4.AddSpacer( ( 15, 0), 0, 0, 5 )
		
		cbo_mise_prop_holoChoices = [ u"add loadedholograms here" ]
		self.cbo_mise_prop_holo = wx.ComboBox( self.pan_meas_mise, wx.ID_ANY, u"from loaded holograms", wx.DefaultPosition, wx.Size( 230,-1 ), cbo_mise_prop_holoChoices, wx.CB_DROPDOWN|wx.CB_READONLY|wx.CB_SORT )
		siz_0_3_0_4.Add( self.cbo_mise_prop_holo, 1, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_0.Add( siz_0_3_0_4, 1, wx.EXPAND, 5 )
		
		siz_0_3_0_5 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_mise_prop_laserpower = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"laser power", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_laserpower.Wrap( -1 )
		siz_0_3_0_5.Add( self.tex_mise_prop_laserpower, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		
		siz_0_3_0_5.AddSpacer( ( 6, 0), 0, wx.EXPAND, 5 )
		
		self.tec_mise_prop_laserpower = wx.TextCtrl( self.pan_meas_mise, wx.ID_ANY, u"8.0", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_5.Add( self.tec_mise_prop_laserpower, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_mise_prop_3 = wx.StaticLine( self.pan_meas_mise, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_0_5.Add( self.lin_mise_prop_3, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.tex_mise_prop_lasercolor = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"lasercolor:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_lasercolor.Wrap( -1 )
		siz_0_3_0_5.Add( self.tex_mise_prop_lasercolor, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_mise_prop_lasercolor491 = wx.RadioButton( self.pan_meas_mise, wx.ID_ANY, u"491", wx.DefaultPosition, wx.DefaultSize, wx.RB_GROUP )
		self.rbu_mise_prop_lasercolor491.SetValue( True ) 
		siz_0_3_0_5.Add( self.rbu_mise_prop_lasercolor491, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_mise_prop_lasercolor800 = wx.RadioButton( self.pan_meas_mise, wx.ID_ANY, u"800", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_5.Add( self.rbu_mise_prop_lasercolor800, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_mise_prop_lasercolor000 = wx.RadioButton( self.pan_meas_mise, wx.ID_ANY, u"other:", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_5.Add( self.rbu_mise_prop_lasercolor000, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		
		siz_0_3_0_5.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.tec_mise_prop_lasercolor000 = wx.TextCtrl( self.pan_meas_mise, wx.ID_ANY, u"840", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_5.Add( self.tec_mise_prop_lasercolor000, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_0.Add( siz_0_3_0_5, 1, wx.EXPAND, 5 )
		
		siz_0_3_0_6 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_mise_prop_slitwidth = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"slitwidth(um)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_slitwidth.Wrap( -1 )
		siz_0_3_0_6.Add( self.tex_mise_prop_slitwidth, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_mise_prop_slitwidth = wx.TextCtrl( self.pan_meas_mise, wx.ID_ANY, u"10", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_6.Add( self.tec_mise_prop_slitwidth, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_mise_prop_4 = wx.StaticLine( self.pan_meas_mise, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_0_6.Add( self.lin_mise_prop_4, 0, wx.ALIGN_CENTER|wx.ALL|wx.EXPAND, 5 )
		
		self.tex_mise_prop_galvooff = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"galvo offset (um)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_galvooff.Wrap( -1 )
		siz_0_3_0_6.Add( self.tex_mise_prop_galvooff, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		
		siz_0_3_0_6.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.tec_mise_prop_galvooff = wx.TextCtrl( self.pan_meas_mise, wx.ID_ANY, u"0", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_6.Add( self.tec_mise_prop_galvooff, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_0.Add( siz_0_3_0_6, 1, wx.EXPAND, 5 )
		
		siz_0_3_0_7 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_mise_prop_yRegion = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"yRegion as [start,stop,step] (um)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_yRegion.Wrap( -1 )
		siz_0_3_0_7.Add( self.tex_mise_prop_yRegion, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_mise_prop_yRegion = wx.TextCtrl( self.pan_meas_mise, wx.ID_ANY, u"[0,50,10]", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_7.Add( self.tec_mise_prop_yRegion, 1, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_0.Add( siz_0_3_0_7, 1, wx.EXPAND, 5 )
		
		siz_0_3_0_8 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_mise_prop_cam1 = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"cam1", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_cam1.Wrap( -1 )
		siz_0_3_0_8.Add( self.tex_mise_prop_cam1, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tex_mise_prop_cam1expt = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"exposure (ms)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_cam1expt.Wrap( -1 )
		siz_0_3_0_8.Add( self.tex_mise_prop_cam1expt, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_mise_prop_cam1expt = wx.TextCtrl( self.pan_meas_mise, wx.ID_ANY, u"8333", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_8.Add( self.tec_mise_prop_cam1expt, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_mise_prop_5 = wx.StaticLine( self.pan_meas_mise, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_0_8.Add( self.lin_mise_prop_5, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.tex_mise_prop_measmode = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"measurement mode:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_measmode.Wrap( -1 )
		siz_0_3_0_8.Add( self.tex_mise_prop_measmode, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_mise_prop_measmode1 = wx.RadioButton( self.pan_meas_mise, wx.ID_ANY, u"1", wx.DefaultPosition, wx.DefaultSize, wx.RB_GROUP )
		self.rbu_mise_prop_measmode1.SetValue( True ) 
		siz_0_3_0_8.Add( self.rbu_mise_prop_measmode1, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_mise_prop_measmode2 = wx.RadioButton( self.pan_meas_mise, wx.ID_ANY, u"2", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_8.Add( self.rbu_mise_prop_measmode2, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_mise_prop_measmode3 = wx.RadioButton( self.pan_meas_mise, wx.ID_ANY, u"3", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_8.Add( self.rbu_mise_prop_measmode3, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_0.Add( siz_0_3_0_8, 1, wx.EXPAND, 5 )
		
		siz_0_3_0_9 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_mise_prop_cam2 = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"cam2", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_cam2.Wrap( -1 )
		self.tex_mise_prop_cam2.Enable( False )
		
		siz_0_3_0_9.Add( self.tex_mise_prop_cam2, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tex_mise_prop_cam2expt = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"exposure (ms)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_cam2expt.Wrap( -1 )
		self.tex_mise_prop_cam2expt.Enable( False )
		
		siz_0_3_0_9.Add( self.tex_mise_prop_cam2expt, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_mise_prop_cam2expt = wx.TextCtrl( self.pan_meas_mise, wx.ID_ANY, u"1", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tec_mise_prop_cam2expt.Enable( False )
		
		siz_0_3_0_9.Add( self.tec_mise_prop_cam2expt, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_mise_prop_6 = wx.StaticLine( self.pan_meas_mise, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_0_9.Add( self.lin_mise_prop_6, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.tex_mise_prop_cam2trigger = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"trigger:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_cam2trigger.Wrap( -1 )
		self.tex_mise_prop_cam2trigger.Enable( False )
		
		siz_0_3_0_9.Add( self.tex_mise_prop_cam2trigger, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_mise_prop_cam2trigger0 = wx.RadioButton( self.pan_meas_mise, wx.ID_ANY, u"none", wx.DefaultPosition, wx.DefaultSize, wx.RB_GROUP )
		self.rbu_mise_prop_cam2trigger0.Enable( False )
		
		siz_0_3_0_9.Add( self.rbu_mise_prop_cam2trigger0, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_mise_prop_cam2trigger1 = wx.RadioButton( self.pan_meas_mise, wx.ID_ANY, u"framegraber", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.rbu_mise_prop_cam2trigger1.Enable( False )
		
		siz_0_3_0_9.Add( self.rbu_mise_prop_cam2trigger1, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_mise_prop_cam2trigger2 = wx.RadioButton( self.pan_meas_mise, wx.ID_ANY, u"NIDAQmx", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.rbu_mise_prop_cam2trigger2.SetValue( True ) 
		self.rbu_mise_prop_cam2trigger2.Enable( False )
		
		siz_0_3_0_9.Add( self.rbu_mise_prop_cam2trigger2, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_0.Add( siz_0_3_0_9, 1, wx.EXPAND, 5 )
		
		siz_0_3_0_10 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_mise_prop_storedata = wx.StaticText( self.pan_meas_mise, wx.ID_ANY, u"store data:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_mise_prop_storedata.Wrap( -1 )
		siz_0_3_0_10.Add( self.tex_mise_prop_storedata, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_mise_prop_storedata1 = wx.RadioButton( self.pan_meas_mise, wx.ID_ANY, u"Y", wx.DefaultPosition, wx.DefaultSize, wx.RB_GROUP )
		self.rbu_mise_prop_storedata1.SetValue( True ) 
		siz_0_3_0_10.Add( self.rbu_mise_prop_storedata1, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_mise_prop_storedata0 = wx.RadioButton( self.pan_meas_mise, wx.ID_ANY, u"N", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_10.Add( self.rbu_mise_prop_storedata0, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_mise_prop_7 = wx.StaticLine( self.pan_meas_mise, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_0_10.Add( self.lin_mise_prop_7, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.but_mise_prop_addset = wx.Button( self.pan_meas_mise, wx.ID_ANY, u"ADD SET TO INSTANCE", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_0_10.Add( self.but_mise_prop_addset, 1, wx.ALIGN_CENTER|wx.ALL|wx.EXPAND, 5 )
		
		siz_0_3_0.Add( siz_0_3_0_10, 1, wx.EXPAND, 5 )
		
		self.pan_meas_mise.SetSizer( siz_0_3_0 )
		self.pan_meas_mise.Layout()
		siz_0_3_0.Fit( self.pan_meas_mise )
		self.nbo_meas.AddPage( self.pan_meas_mise, u"miserb", False )
		self.pan_meas_misf = wx.Panel( self.nbo_meas, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		siz_0_3_1 = wx.BoxSizer( wx.VERTICAL )
		
		self.tex_misf_gen_instance = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"generate Miserb instance", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_gen_instance.Wrap( -1 )
		siz_0_3_1.Add( self.tex_misf_gen_instance, 0, 0, 5 )
		
		self.lin_misf_0 = wx.StaticLine( self.pan_meas_misf, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		siz_0_3_1.Add( self.lin_misf_0, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.tex_misf_init_val = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"initial vaules:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_init_val.Wrap( -1 )
		siz_0_3_1.Add( self.tex_misf_init_val, 0, wx.BOTTOM|wx.TOP, 5 )
		
		siz_0_3_1_0 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_misf_init_name = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"name", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_init_name.Wrap( -1 )
		siz_0_3_1_0.Add( self.tex_misf_init_name, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_misf_init_name = wx.TextCtrl( self.pan_meas_misf, wx.ID_ANY, u"micFast", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_0.Add( self.tec_misf_init_name, 1, wx.ALL|wx.EXPAND, 5 )
		
		self.lin_misf_init_1 = wx.StaticLine( self.pan_meas_misf, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_1_0.Add( self.lin_misf_init_1, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.cbx_misf_init_cam2 = wx.CheckBox( self.pan_meas_misf, wx.ID_ANY, u"use 2. camera", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT )
		siz_0_3_1_0.Add( self.cbx_misf_init_cam2, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_misf_init_2 = wx.StaticLine( self.pan_meas_misf, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_1_0.Add( self.lin_misf_init_2, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.but_misf_init_gen = wx.Button( self.pan_meas_misf, wx.ID_ANY, u"generate", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_0.Add( self.but_misf_init_gen, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_1.Add( siz_0_3_1_0, 1, wx.EXPAND, 5 )
		
		self.lin_misf_1 = wx.StaticLine( self.pan_meas_misf, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		siz_0_3_1.Add( self.lin_misf_1, 0, wx.EXPAND |wx.ALL, 5 )
		
		siz_0_3_1_1 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_misf_prop_set = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"set of properties", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_set.Wrap( -1 )
		siz_0_3_1_1.Add( self.tex_misf_prop_set, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_misf_prop_0 = wx.StaticLine( self.pan_meas_misf, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_1_1.Add( self.lin_misf_prop_0, 0, wx.ALIGN_CENTER|wx.ALL|wx.EXPAND, 5 )
		
		self.tex_misf_prop_instance = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"selected instance:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_instance.Wrap( -1 )
		siz_0_3_1_1.Add( self.tex_misf_prop_instance, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_misf_prop_instance = wx.TextCtrl( self.pan_meas_misf, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_READONLY|wx.NO_BORDER )
		self.tec_misf_prop_instance.SetBackgroundColour( wx.SystemSettings.GetColour( wx.SYS_COLOUR_BTNHIGHLIGHT ) )
		
		siz_0_3_1_1.Add( self.tec_misf_prop_instance, 1, wx.ALIGN_CENTER, 5 )
		
		siz_0_3_1.Add( siz_0_3_1_1, 1, wx.EXPAND, 5 )
		
		siz_0_3_1_2 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_misf_prop_name = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"name", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_name.Wrap( -1 )
		siz_0_3_1_2.Add( self.tex_misf_prop_name, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		
		siz_0_3_1_2.AddSpacer( ( 38, 0), 0, 0, 5 )
		
		self.tec_misf_prop_name = wx.TextCtrl( self.pan_meas_misf, wx.ID_ANY, u"default", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_2.Add( self.tec_misf_prop_name, 0, wx.ALL, 5 )
		
		self.lin_misf_prop_1 = wx.StaticLine( self.pan_meas_misf, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_1_2.Add( self.lin_misf_prop_1, 0, wx.ALIGN_CENTER|wx.ALL|wx.EXPAND, 5 )
		
		self.rbu_misf_prop_single = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"single", wx.DefaultPosition, wx.DefaultSize, wx.RB_GROUP )
		self.rbu_misf_prop_single.SetValue( True ) 
		siz_0_3_1_2.Add( self.rbu_misf_prop_single, 0, wx.ALIGN_CENTER, 5 )
		
		self.rbu_misf_prop_stack = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"stack", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_2.Add( self.rbu_misf_prop_stack, 0, wx.ALIGN_CENTER, 5 )
		
		self.rbu_misf_prop_serial = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"serial", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_2.Add( self.rbu_misf_prop_serial, 0, wx.ALIGN_CENTER, 5 )
		
		self.lin_misf_prop_2 = wx.StaticLine( self.pan_meas_misf, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_1_2.Add( self.lin_misf_prop_2, 0, wx.EXPAND |wx.ALL, 5 )
		
		
		siz_0_3_1_2.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.tex_misf_prop_filename = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"filename pre", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_filename.Wrap( -1 )
		siz_0_3_1_2.Add( self.tex_misf_prop_filename, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_misf_prop_filename = wx.TextCtrl( self.pan_meas_misf, wx.ID_ANY, u"default", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_2.Add( self.tec_misf_prop_filename, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_1.Add( siz_0_3_1_2, 1, wx.EXPAND, 5 )
		
		siz_0_3_1_3 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_misf_prop_folder = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"output folder", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_folder.Wrap( -1 )
		siz_0_3_1_3.Add( self.tex_misf_prop_folder, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.fop_misf_prop_folder = wx.DirPickerCtrl( self.pan_meas_misf, wx.ID_ANY, u"G:\\", u"Select a folder", wx.DefaultPosition, wx.DefaultSize, wx.DIRP_DEFAULT_STYLE )
		siz_0_3_1_3.Add( self.fop_misf_prop_folder, 1, wx.ALL|wx.EXPAND, 5 )
		
		
		siz_0_3_1_3.AddSpacer( ( 20, 0), 0, 0, 5 )
		
		self.tex_misf_prop_subfolder = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"subfolder", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_subfolder.Wrap( -1 )
		siz_0_3_1_3.Add( self.tex_misf_prop_subfolder, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_misf_prop_subfolder = wx.TextCtrl( self.pan_meas_misf, wx.ID_ANY, u"default", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_3.Add( self.tec_misf_prop_subfolder, 0, wx.ALL, 5 )
		
		siz_0_3_1.Add( siz_0_3_1_3, 0, wx.EXPAND, 5 )
		
		siz_0_3_1_4 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_misf_prop_holo = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"hologram:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_holo.Wrap( -1 )
		siz_0_3_1_4.Add( self.tex_misf_prop_holo, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		
		siz_0_3_1_4.AddSpacer( ( 15, 0), 0, 0, 5 )
		
		cbo_misf_prop_holoChoices = [ u"add loaded holograms here" ]
		self.cbo_misf_prop_holo = wx.ComboBox( self.pan_meas_misf, wx.ID_ANY, u"from loaded holograms", wx.DefaultPosition, wx.Size( 230,-1 ), cbo_misf_prop_holoChoices, wx.CB_DROPDOWN|wx.CB_READONLY|wx.CB_SORT )
		siz_0_3_1_4.Add( self.cbo_misf_prop_holo, 1, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tex_misf_prop_or = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"OR", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_or.Wrap( -1 )
		siz_0_3_1_4.Add( self.tex_misf_prop_or, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		cbo_misf_prop_stackChoices = [ u"add loaded stacks here" ]
		self.cbo_misf_prop_stack = wx.ComboBox( self.pan_meas_misf, wx.ID_ANY, u"from loaded stacks", wx.DefaultPosition, wx.DefaultSize, cbo_misf_prop_stackChoices, wx.CB_DROPDOWN|wx.CB_READONLY|wx.CB_SORT )
		siz_0_3_1_4.Add( self.cbo_misf_prop_stack, 0, wx.ALL, 5 )
		
		siz_0_3_1.Add( siz_0_3_1_4, 1, wx.EXPAND, 5 )
		
		siz_0_3_1_5 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_misf_prop_laserpower = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"laser power [p0,p1,...]", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_laserpower.Wrap( -1 )
		siz_0_3_1_5.Add( self.tex_misf_prop_laserpower, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		
		siz_0_3_1_5.AddSpacer( ( 6, 0), 0, wx.EXPAND, 5 )
		
		self.tec_misf_prop_laserpower = wx.TextCtrl( self.pan_meas_misf, wx.ID_ANY, u"[8]", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_5.Add( self.tec_misf_prop_laserpower, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_misf_prop_3 = wx.StaticLine( self.pan_meas_misf, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_1_5.Add( self.lin_misf_prop_3, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.tex_misf_prop_lasercolor = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"lasercolor:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_lasercolor.Wrap( -1 )
		siz_0_3_1_5.Add( self.tex_misf_prop_lasercolor, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_misf_prop_lasercolor491 = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"491", wx.DefaultPosition, wx.DefaultSize, wx.RB_GROUP )
		self.rbu_misf_prop_lasercolor491.SetValue( True ) 
		siz_0_3_1_5.Add( self.rbu_misf_prop_lasercolor491, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_misf_prop_lasercolor800 = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"800", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_5.Add( self.rbu_misf_prop_lasercolor800, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_misf_prop_lasercolor000 = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"other:", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_5.Add( self.rbu_misf_prop_lasercolor000, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_misf_prop_lasercolor000 = wx.TextCtrl( self.pan_meas_misf, wx.ID_ANY, u"840", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_5.Add( self.tec_misf_prop_lasercolor000, 1, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_1.Add( siz_0_3_1_5, 1, wx.EXPAND, 5 )
		
		siz_0_3_1_6 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_misf_prop_slitwidth = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"slitwidth [s0,s1,...] (um)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_slitwidth.Wrap( -1 )
		siz_0_3_1_6.Add( self.tex_misf_prop_slitwidth, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_misf_prop_slitwidth = wx.TextCtrl( self.pan_meas_misf, wx.ID_ANY, u"[10]", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_6.Add( self.tec_misf_prop_slitwidth, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_misf_prop_4 = wx.StaticLine( self.pan_meas_misf, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_1_6.Add( self.lin_misf_prop_4, 0, wx.ALIGN_CENTER|wx.ALL|wx.EXPAND, 5 )
		
		self.tex_misf_prop_galvooff = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"galvo offset [o0,o1,...] (um)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_galvooff.Wrap( -1 )
		siz_0_3_1_6.Add( self.tex_misf_prop_galvooff, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		
		siz_0_3_1_6.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.tec_misf_prop_galvooff = wx.TextCtrl( self.pan_meas_misf, wx.ID_ANY, u"[0]", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_6.Add( self.tec_misf_prop_galvooff, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_1.Add( siz_0_3_1_6, 1, wx.EXPAND, 5 )
		
		siz_0_3_1_7 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_misf_prop_yRegion = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"yRegion as [[start0,stop0,step0],...] (um)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_yRegion.Wrap( -1 )
		siz_0_3_1_7.Add( self.tex_misf_prop_yRegion, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_misf_prop_yRegion = wx.TextCtrl( self.pan_meas_misf, wx.ID_ANY, u"[[0,50,10]]", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_7.Add( self.tec_misf_prop_yRegion, 1, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_1.Add( siz_0_3_1_7, 1, wx.EXPAND, 5 )
		
		siz_0_3_1_8 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_misf_prop_cam1 = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"cam1", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_cam1.Wrap( -1 )
		siz_0_3_1_8.Add( self.tex_misf_prop_cam1, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tex_misf_prop_cam1expt = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"exposure (ms)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_cam1expt.Wrap( -1 )
		siz_0_3_1_8.Add( self.tex_misf_prop_cam1expt, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_misf_prop_cam1expt = wx.TextCtrl( self.pan_meas_misf, wx.ID_ANY, u"8333", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_8.Add( self.tec_misf_prop_cam1expt, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_misf_prop_5 = wx.StaticLine( self.pan_meas_misf, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_1_8.Add( self.lin_misf_prop_5, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.tex_misf_prop_measmode = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"measurement mode:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_measmode.Wrap( -1 )
		siz_0_3_1_8.Add( self.tex_misf_prop_measmode, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_misf_prop_measmode1 = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"1", wx.DefaultPosition, wx.DefaultSize, wx.RB_GROUP )
		self.rbu_misf_prop_measmode1.SetValue( True ) 
		siz_0_3_1_8.Add( self.rbu_misf_prop_measmode1, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_misf_prop_measmode2 = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"2", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_8.Add( self.rbu_misf_prop_measmode2, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_misf_prop_measmode3 = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"3", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_8.Add( self.rbu_misf_prop_measmode3, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_1.Add( siz_0_3_1_8, 1, wx.EXPAND, 5 )
		
		siz_0_3_1_9 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_misf_prop_cam2 = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"cam2", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_cam2.Wrap( -1 )
		siz_0_3_1_9.Add( self.tex_misf_prop_cam2, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tex_misf_prop_cam2expt = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"exposure (ms)", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_cam2expt.Wrap( -1 )
		siz_0_3_1_9.Add( self.tex_misf_prop_cam2expt, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tec_misf_prop_cam2expt = wx.TextCtrl( self.pan_meas_misf, wx.ID_ANY, u"0.1", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_9.Add( self.tec_misf_prop_cam2expt, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_misf_prop_6 = wx.StaticLine( self.pan_meas_misf, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_1_9.Add( self.lin_misf_prop_6, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.tex_misf_prop_cam2trigger = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"trigger:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_cam2trigger.Wrap( -1 )
		siz_0_3_1_9.Add( self.tex_misf_prop_cam2trigger, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_misf_prop_cam2trigger0 = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"none", wx.DefaultPosition, wx.DefaultSize, wx.RB_GROUP )
		siz_0_3_1_9.Add( self.rbu_misf_prop_cam2trigger0, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_misf_prop_cam2trigger1 = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"framegraber", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.rbu_misf_prop_cam2trigger1.Enable( False )
		
		siz_0_3_1_9.Add( self.rbu_misf_prop_cam2trigger1, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_misf_prop_cam2trigger2 = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"NIDAQmx", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.rbu_misf_prop_cam2trigger2.SetValue( True ) 
		siz_0_3_1_9.Add( self.rbu_misf_prop_cam2trigger2, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_1.Add( siz_0_3_1_9, 1, wx.EXPAND, 5 )
		
		siz_0_3_1_10 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_misf_prop_storedata = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"store data:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_storedata.Wrap( -1 )
		siz_0_3_1_10.Add( self.tex_misf_prop_storedata, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_misf_prop_storedata1 = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"Y", wx.DefaultPosition, wx.DefaultSize, wx.RB_GROUP )
		self.rbu_misf_prop_storedata1.SetValue( True ) 
		siz_0_3_1_10.Add( self.rbu_misf_prop_storedata1, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.rbu_misf_prop_storedata0 = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"N", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_10.Add( self.rbu_misf_prop_storedata0, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_misf_prop_7 = wx.StaticLine( self.pan_meas_misf, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_1_10.Add( self.lin_misf_prop_7, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.tex_misf_prop_saveimages = wx.StaticText( self.pan_meas_misf, wx.ID_ANY, u"save images", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_misf_prop_saveimages.Wrap( -1 )
		siz_0_3_1_10.Add( self.tex_misf_prop_saveimages, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tex_misf_prop_saveimages0 = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"N", wx.DefaultPosition, wx.DefaultSize, wx.RB_GROUP )
		self.tex_misf_prop_saveimages0.SetValue( True ) 
		siz_0_3_1_10.Add( self.tex_misf_prop_saveimages0, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.tex_misf_prop_saveimages1 = wx.RadioButton( self.pan_meas_misf, wx.ID_ANY, u"Y", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_10.Add( self.tex_misf_prop_saveimages1, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lin_misf_prop_8 = wx.StaticLine( self.pan_meas_misf, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_VERTICAL )
		siz_0_3_1_10.Add( self.lin_misf_prop_8, 0, wx.EXPAND |wx.ALL, 5 )
		
		self.but_misf_prop_addset = wx.Button( self.pan_meas_misf, wx.ID_ANY, u"ADD SET TO INSTANCE", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_1_10.Add( self.but_misf_prop_addset, 1, wx.ALIGN_CENTER|wx.ALL|wx.EXPAND, 5 )
		
		siz_0_3_1.Add( siz_0_3_1_10, 1, wx.EXPAND, 5 )
		
		self.pan_meas_misf.SetSizer( siz_0_3_1 )
		self.pan_meas_misf.Layout()
		siz_0_3_1.Fit( self.pan_meas_misf )
		self.nbo_meas.AddPage( self.pan_meas_misf, u"miserbFAST", True )
		self.pan_meas_auto = wx.Panel( self.nbo_meas, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		siz_0_3_2 = wx.BoxSizer( wx.VERTICAL )
		
		siz_0_3_2_0 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_notyet = wx.StaticText( self.pan_meas_auto, wx.ID_ANY, u"not implemented yet", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_notyet.Wrap( -1 )
		siz_0_3_2_0.Add( self.tex_notyet, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_2.Add( siz_0_3_2_0, 1, wx.ALIGN_CENTER, 5 )
		
		self.pan_meas_auto.SetSizer( siz_0_3_2 )
		self.pan_meas_auto.Layout()
		siz_0_3_2.Fit( self.pan_meas_auto )
		self.nbo_meas.AddPage( self.pan_meas_auto, u"AutoAlignBeam", False )
		self.pan_meas_autx = wx.Panel( self.nbo_meas, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		siz_0_3_3 = wx.BoxSizer( wx.VERTICAL )
		
		siz_0_3_3_0 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_notyet = wx.StaticText( self.pan_meas_autx, wx.ID_ANY, u"not implemented yet", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_notyet.Wrap( -1 )
		siz_0_3_3_0.Add( self.tex_notyet, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_3.Add( siz_0_3_3_0, 1, wx.ALIGN_CENTER, 5 )
		
		self.pan_meas_autx.SetSizer( siz_0_3_3 )
		self.pan_meas_autx.Layout()
		siz_0_3_3.Fit( self.pan_meas_autx )
		self.nbo_meas.AddPage( self.pan_meas_autx, u"AutoAlignXZ", False )
		self.pan_meas_auty = wx.Panel( self.nbo_meas, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		siz_0_3_4 = wx.BoxSizer( wx.VERTICAL )
		
		siz_0_3_4_0 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_notyet = wx.StaticText( self.pan_meas_auty, wx.ID_ANY, u"not implemented yet", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_notyet.Wrap( -1 )
		siz_0_3_4_0.Add( self.tex_notyet, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		siz_0_3_4.Add( siz_0_3_4_0, 1, wx.ALIGN_CENTER, 5 )
		
		self.pan_meas_auty.SetSizer( siz_0_3_4 )
		self.pan_meas_auty.Layout()
		siz_0_3_4.Fit( self.pan_meas_auty )
		self.nbo_meas.AddPage( self.pan_meas_auty, u"AutoAlignYZ", False )
		
		siz_0_3.Add( self.nbo_meas, 1, wx.EXPAND, 5 )
		
		self.meas_loaded = wx.Panel( self.pan_meas, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		siz_0_3_5 = wx.BoxSizer( wx.VERTICAL )
		
		self.tex_loaded_meas_loaded = wx.StaticText( self.meas_loaded, wx.ID_ANY, u"loaded measurements", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_loaded_meas_loaded.Wrap( -1 )
		siz_0_3_5.Add( self.tex_loaded_meas_loaded, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		self.lic_loaded_meas_loaded = wx.ListCtrl( self.meas_loaded, wx.ID_ANY, wx.DefaultPosition, wx.Size( 260,-1 ), wx.LC_AUTOARRANGE|wx.LC_HRULES|wx.LC_REPORT|wx.LC_SINGLE_SEL|wx.SIMPLE_BORDER|wx.VSCROLL )
		siz_0_3_5.Add( self.lic_loaded_meas_loaded, 1, wx.EXPAND, 5 )
		
		siz_0_3_5_0 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.but_loaded_meas_remove = wx.Button( self.meas_loaded, wx.ID_ANY, u"remove", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_5_0.Add( self.but_loaded_meas_remove, 0, wx.ALIGN_CENTER|wx.ALL, 5 )
		
		
		siz_0_3_5_0.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.tex_loaded_meas_run = wx.Button( self.meas_loaded, wx.ID_ANY, u"RUN", wx.DefaultPosition, wx.Size( 125,50 ), 0 )
		siz_0_3_5_0.Add( self.tex_loaded_meas_run, 0, wx.EXPAND|wx.TOP, 5 )
		
		siz_0_3_5.Add( siz_0_3_5_0, 0, wx.EXPAND, 5 )
		
		self.lin_loaded_0 = wx.StaticLine( self.meas_loaded, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		siz_0_3_5.Add( self.lin_loaded_0, 0, wx.EXPAND |wx.ALL, 5 )
		
		siz_0_3_5_1 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_loaded_meas_loadfile = wx.StaticText( self.meas_loaded, wx.ID_ANY, u"load file", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_loaded_meas_loadfile.Wrap( -1 )
		siz_0_3_5_1.Add( self.tex_loaded_meas_loadfile, 0, wx.ALIGN_CENTER, 5 )
		
		
		siz_0_3_5_1.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.fip_loaded_meas_loadfile = wx.FilePickerCtrl( self.meas_loaded, wx.ID_ANY, wx.EmptyString, u"Select a file", u"*.*", wx.DefaultPosition, wx.DefaultSize, wx.FLP_FILE_MUST_EXIST|wx.FLP_OPEN|wx.FLP_OVERWRITE_PROMPT )
		siz_0_3_5_1.Add( self.fip_loaded_meas_loadfile, 0, wx.ALIGN_CENTER, 5 )
		
		
		siz_0_3_5_1.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.but_loaded_meas_loadfile = wx.Button( self.meas_loaded, wx.ID_ANY, u"load", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_5_1.Add( self.but_loaded_meas_loadfile, 0, wx.ALIGN_CENTER, 5 )
		
		siz_0_3_5.Add( siz_0_3_5_1, 0, wx.EXPAND, 5 )
		
		self.lin_measloaded1 = wx.StaticLine( self.meas_loaded, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.LI_HORIZONTAL )
		siz_0_3_5.Add( self.lin_measloaded1, 0, wx.EXPAND |wx.ALL, 5 )
		
		siz_0_3_5_2 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_loaded_meas_savefile = wx.StaticText( self.meas_loaded, wx.ID_ANY, u"save as file", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_loaded_meas_savefile.Wrap( -1 )
		siz_0_3_5_2.Add( self.tex_loaded_meas_savefile, 0, wx.ALIGN_CENTER, 5 )
		
		
		siz_0_3_5_2.AddSpacer( ( 0, 0), 1, wx.EXPAND, 5 )
		
		self.fop_loaded_meas_savefile = wx.DirPickerCtrl( self.meas_loaded, wx.ID_ANY, wx.EmptyString, u"Select a folder", wx.DefaultPosition, wx.DefaultSize, wx.DIRP_DIR_MUST_EXIST )
		siz_0_3_5_2.Add( self.fop_loaded_meas_savefile, 0, 0, 5 )
		
		siz_0_3_5.Add( siz_0_3_5_2, 0, wx.BOTTOM|wx.EXPAND, 5 )
		
		siz_0_3_5_3 = wx.BoxSizer( wx.HORIZONTAL )
		
		self.tex_loaded_meas_savefilename = wx.StaticText( self.meas_loaded, wx.ID_ANY, u"filename:", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.tex_loaded_meas_savefilename.Wrap( -1 )
		siz_0_3_5_3.Add( self.tex_loaded_meas_savefilename, 0, wx.ALIGN_CENTER, 5 )
		
		self.tec_loaded_meas_savefilename = wx.TextCtrl( self.meas_loaded, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, wx.TE_PROCESS_ENTER )
		siz_0_3_5_3.Add( self.tec_loaded_meas_savefilename, 1, wx.ALIGN_CENTER, 5 )
		
		self.but_loaded_meas_savefile = wx.Button( self.meas_loaded, wx.ID_ANY, u"save", wx.DefaultPosition, wx.DefaultSize, 0 )
		siz_0_3_5_3.Add( self.but_loaded_meas_savefile, 0, 0, 5 )
		
		siz_0_3_5.Add( siz_0_3_5_3, 0, wx.EXPAND, 5 )
		
		self.meas_loaded.SetSizer( siz_0_3_5 )
		self.meas_loaded.Layout()
		siz_0_3_5.Fit( self.meas_loaded )
		siz_0_3.Add( self.meas_loaded, 1, wx.EXPAND |wx.ALL, 5 )
		
		self.pan_meas.SetSizer( siz_0_3 )
		self.pan_meas.Layout()
		siz_0_3.Fit( self.pan_meas )
		self.nbo_all.AddPage( self.pan_meas, u"measurements", False, wx.NullBitmap )
		
		siz_0.Add( self.nbo_all, 1, wx.EXPAND, 5 )
		
		self.SetSizer( siz_0 )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		# Connect Events
		self.lib_load_sections_loaded.Bind( wx.EVT_LEFT_DCLICK, self.onLoadSectionsToggle )
		self.but_load_sections_toggle.Bind( wx.EVT_TOGGLEBUTTON, self.onLoadSectionsToggle )
		self.but_load_sections_delete.Bind( wx.EVT_BUTTON, self.onLoadSectionRemove )
		self.but_load_sections_savechanges.Bind( wx.EVT_BUTTON, self.onLoadSectionSave )
		self.cbo_load_sections_options.Bind( wx.EVT_COMBOBOX, self.onLoadSectionsGetProp )
		self.but_load_sections_rename.Bind( wx.EVT_BUTTON, self.onLoadSectionsSetPropName )
		self.but_load_sections_changeval.Bind( wx.EVT_BUTTON, self.onLoadSectionsSetPropVal )
		self.tec_load_sections_changeval.Bind( wx.EVT_TEXT_ENTER, self.onLoadSectionsSetPropVal )
		self.tec_load_sections_rename.Bind( wx.EVT_TEXT_ENTER, self.onLoadSectionsSetPropName )
		self.tec_load_holo_genname.Bind( wx.EVT_TEXT_ENTER, self.onLoadHoloGenholo )
		self.but_hologenname.Bind( wx.EVT_BUTTON, self.onLoadHoloGenholo )
		self.fop_load_holo_getdir.Bind( wx.EVT_DIRPICKER_CHANGED, self.onLoadHoloGetDir )
		self.tec_load_holo_holoname.Bind( wx.EVT_TEXT_ENTER, self.onLoadHoloLoadholo )
		self.but_load_holo_load_asis.Bind( wx.EVT_BUTTON, self.onLoadHoloLoadholoAsIs )
		self.but_load_holo_load_assingle.Bind( wx.EVT_BUTTON, self.onLoadHoloLoadholoAsSingle )
		self.but_load_holo_load_asstack.Bind( wx.EVT_BUTTON, self.onLoadHoloLoadholoAsStack )
		self.but_edit_holo_active.Bind( wx.EVT_BUTTON, self.onEditHoloActive )
		self.cbo_edit_holo_0.Bind( wx.EVT_CHOICE, self.onEditHoloName0 )
		self.cbo_edit_holo_1.Bind( wx.EVT_CHOICE, self.onEditHoloName1 )
		self.cbo_edit_holo_2.Bind( wx.EVT_CHOICE, self.onEditHoloName2 )
		self.cbo_edit_holo_3.Bind( wx.EVT_CHOICE, self.onEditHoloName3 )
		self.cbo_edit_holo_4.Bind( wx.EVT_CHOICE, self.onEditHoloName4 )
		self.cbo_edit_holo_5.Bind( wx.EVT_CHOICE, self.onEditHoloName5 )
		self.cbo_edit_holo_6.Bind( wx.EVT_CHOICE, self.onEditHoloName6 )
		self.cbo_edit_holo_7.Bind( wx.EVT_CHOICE, self.onEditHoloName7 )
		self.cbo_edit_holo_8.Bind( wx.EVT_CHOICE, self.onEditHoloName8 )
		self.tec_edit_holo_value_0.Bind( wx.EVT_TEXT_ENTER, self.onEditHoloValue0 )
		self.tec_edit_holo_value_1.Bind( wx.EVT_TEXT_ENTER, self.onEditHoloValue1 )
		self.tec_edit_holo_value_2.Bind( wx.EVT_TEXT_ENTER, self.onEditHoloValue2 )
		self.tec_edit_holo_value_3.Bind( wx.EVT_TEXT_ENTER, self.onEditHoloValue3 )
		self.tec_edit_holo_value_4.Bind( wx.EVT_TEXT_ENTER, self.onEditHoloValue4 )
		self.tec_edit_holo_value_5.Bind( wx.EVT_TEXT_ENTER, self.onEditHoloValue5 )
		self.tec_edit_holo_value_6.Bind( wx.EVT_TEXT_ENTER, self.onEditHoloValue6 )
		self.tec_edit_holo_value_7.Bind( wx.EVT_TEXT_ENTER, self.onEditHoloValue7 )
		self.tec_edit_holo_value_8.Bind( wx.EVT_TEXT_ENTER, self.onEditHoloValue8 )
		self.spb_edit_holo_0.Bind( wx.EVT_SPIN_DOWN, self.onEditHoloDown0 )
		self.spb_edit_holo_0.Bind( wx.EVT_SPIN_UP, self.onEditHoloUp0 )
		self.spb_edit_holo_1.Bind( wx.EVT_SPIN_DOWN, self.onEditHoloDown1 )
		self.spb_edit_holo_1.Bind( wx.EVT_SPIN_UP, self.onEditHoloUp1 )
		self.spb_edit_holo_2.Bind( wx.EVT_SPIN_DOWN, self.onEditHoloDown2 )
		self.spb_edit_holo_2.Bind( wx.EVT_SPIN_UP, self.onEditHoloUp2 )
		self.spb_edit_holo_3.Bind( wx.EVT_SPIN_DOWN, self.onEditHoloDown3 )
		self.spb_edit_holo_3.Bind( wx.EVT_SPIN_UP, self.onEditHoloUp3 )
		self.spb_edit_holo_4.Bind( wx.EVT_SPIN_DOWN, self.onEditHoloDown4 )
		self.spb_edit_holo_4.Bind( wx.EVT_SPIN_UP, self.onEditHoloUp4 )
		self.spb_edit_holo_5.Bind( wx.EVT_SPIN_DOWN, self.onEditHoloDown5 )
		self.spb_edit_holo_5.Bind( wx.EVT_SPIN_UP, self.onEditHoloUp5 )
		self.spb_edit_holo_6.Bind( wx.EVT_SPIN_DOWN, self.onEditHoloDown6 )
		self.spb_edit_holo_6.Bind( wx.EVT_SPIN_UP, self.onEditHoloUp6 )
		self.spb_edit_holo_7.Bind( wx.EVT_SPIN_DOWN, self.onEditHoloDown7 )
		self.spb_edit_holo_7.Bind( wx.EVT_SPIN_UP, self.onEditHoloUp7 )
		self.spb_edit_holo_8.Bind( wx.EVT_SPIN_DOWN, self.onEditHoloDown8 )
		self.spb_edit_holo_8.Bind( wx.EVT_SPIN_UP, self.onEditHoloUp8 )
		self.tec_edit_holo_change_0.Bind( wx.EVT_TEXT_ENTER, self.onEdtiHoloChange0 )
		self.tec_edit_holo_change_1.Bind( wx.EVT_TEXT_ENTER, self.onEdtiHoloChange1 )
		self.tec_edit_holo_change_2.Bind( wx.EVT_TEXT_ENTER, self.onEdtiHoloChange2 )
		self.tec_edit_holo_change_3.Bind( wx.EVT_TEXT_ENTER, self.onEdtiHoloChange3 )
		self.tec_edit_holo_change_4.Bind( wx.EVT_TEXT_ENTER, self.onEdtiHoloChange4 )
		self.tec_edit_holo_change_5.Bind( wx.EVT_TEXT_ENTER, self.onEdtiHoloChange5 )
		self.tec_edit_holo_change_6.Bind( wx.EVT_TEXT_ENTER, self.onEdtiHoloChange6 )
		self.tec_edit_holo_change_7.Bind( wx.EVT_TEXT_ENTER, self.onEdtiHoloChange7 )
		self.tec_edit_holo_change_8.Bind( wx.EVT_TEXT_ENTER, self.onEditHoloChange8 )
		self.cbx_edit_holo_live.Bind( wx.EVT_CHECKBOX, self.onEditHoloLive )
		self.but_edit_holo_plusall.Bind( wx.EVT_BUTTON, self.onEditHoloPlusAll )
		self.but_edit_holo_minusall.Bind( wx.EVT_BUTTON, self.onEditHoloMinusAll )
		self.tec_edit_holo_saveselectedname.Bind( wx.EVT_TEXT_ENTER, self.onEditHoloSaveSelected )
		self.but_edit_holo_saveselected.Bind( wx.EVT_BUTTON, self.onEditHoloSaveSelected )
		self.tec_edit_holo_saveallname.Bind( wx.EVT_TEXT_ENTER, self.onEditHoloSaveAll )
		self.but_edit_holo_saveall.Bind( wx.EVT_BUTTON, self.onEditHoloSaveAll )
		self.lic_loaded_holo_loaded.Bind( wx.EVT_MIDDLE_DCLICK, self.onLoadedHoloSelect )
		self.but_loaded_holo_select.Bind( wx.EVT_TOGGLEBUTTON, self.onLoadedHoloSelect )
		self.but_loaded_holo_show.Bind( wx.EVT_BUTTON, self.onLoadedHoloShow )
		self.but_loaded_holo_remove.Bind( wx.EVT_BUTTON, self.onLoadedHoloRemove )
		self.but_loaded_holo_showcorr.Bind( wx.EVT_BUTTON, self.onLoadedHoloShowCorr )
		self.but_mise_init_gen.Bind( wx.EVT_BUTTON, self.onMiseInitGen )
		self.rbu_mise_prop_single.Bind( wx.EVT_RADIOBUTTON, self.onMisePropSingle )
		self.rbu_mise_prop_stack.Bind( wx.EVT_RADIOBUTTON, self.onMisePropStack )
		self.but_mise_prop_addset.Bind( wx.EVT_BUTTON, self.onMisePropAddSetToInstance )
		self.but_misf_init_gen.Bind( wx.EVT_BUTTON, self.onMisfInitGen )
		self.rbu_misf_prop_single.Bind( wx.EVT_RADIOBUTTON, self.onMisfPropSingle )
		self.rbu_misf_prop_stack.Bind( wx.EVT_RADIOBUTTON, self.onMisfPropStack )
		self.rbu_misf_prop_serial.Bind( wx.EVT_RADIOBUTTON, self.onMisfPropSerial )
		self.but_misf_prop_addset.Bind( wx.EVT_BUTTON, self.onMisfPropAddsetToInstance )
		self.but_loaded_meas_remove.Bind( wx.EVT_BUTTON, self.onLoadedMeasRemove )
		self.tex_loaded_meas_run.Bind( wx.EVT_BUTTON, self.onLoadedMeasRun )
		self.but_loaded_meas_loadfile.Bind( wx.EVT_BUTTON, self.onLoadedMeasLoadfile )
		self.tec_loaded_meas_savefilename.Bind( wx.EVT_TEXT_ENTER, self.onLoadedMeasSavefile )
		self.but_loaded_meas_savefile.Bind( wx.EVT_BUTTON, self.onLoadedMeasSavefile )
	
	def __del__( self ):
		pass
	
	
	# Virtual event handlers, overide them in your derived class
	def onLoadSectionsToggle( self, event ):
		event.Skip()
	
	
	def onLoadSectionRemove( self, event ):
		event.Skip()
	
	def onLoadSectionSave( self, event ):
		event.Skip()
	
	def onLoadSectionsGetProp( self, event ):
		event.Skip()
	
	def onLoadSectionsSetPropName( self, event ):
		event.Skip()
	
	def onLoadSectionsSetPropVal( self, event ):
		event.Skip()
	
	
	
	def onLoadHoloGenholo( self, event ):
		event.Skip()
	
	
	def onLoadHoloGetDir( self, event ):
		event.Skip()
	
	def onLoadHoloLoadholo( self, event ):
		event.Skip()
	
	def onLoadHoloLoadholoAsIs( self, event ):
		event.Skip()
	
	def onLoadHoloLoadholoAsSingle( self, event ):
		event.Skip()
	
	def onLoadHoloLoadholoAsStack( self, event ):
		event.Skip()
	
	def onEditHoloActive( self, event ):
		event.Skip()
	
	def onEditHoloName0( self, event ):
		event.Skip()
	
	def onEditHoloName1( self, event ):
		event.Skip()
	
	def onEditHoloName2( self, event ):
		event.Skip()
	
	def onEditHoloName3( self, event ):
		event.Skip()
	
	def onEditHoloName4( self, event ):
		event.Skip()
	
	def onEditHoloName5( self, event ):
		event.Skip()
	
	def onEditHoloName6( self, event ):
		event.Skip()
	
	def onEditHoloName7( self, event ):
		event.Skip()
	
	def onEditHoloName8( self, event ):
		event.Skip()
	
	def onEditHoloValue0( self, event ):
		event.Skip()
	
	def onEditHoloValue1( self, event ):
		event.Skip()
	
	def onEditHoloValue2( self, event ):
		event.Skip()
	
	def onEditHoloValue3( self, event ):
		event.Skip()
	
	def onEditHoloValue4( self, event ):
		event.Skip()
	
	def onEditHoloValue5( self, event ):
		event.Skip()
	
	def onEditHoloValue6( self, event ):
		event.Skip()
	
	def onEditHoloValue7( self, event ):
		event.Skip()
	
	def onEditHoloValue8( self, event ):
		event.Skip()
	
	def onEditHoloDown0( self, event ):
		event.Skip()
	
	def onEditHoloUp0( self, event ):
		event.Skip()
	
	def onEditHoloDown1( self, event ):
		event.Skip()
	
	def onEditHoloUp1( self, event ):
		event.Skip()
	
	def onEditHoloDown2( self, event ):
		event.Skip()
	
	def onEditHoloUp2( self, event ):
		event.Skip()
	
	def onEditHoloDown3( self, event ):
		event.Skip()
	
	def onEditHoloUp3( self, event ):
		event.Skip()
	
	def onEditHoloDown4( self, event ):
		event.Skip()
	
	def onEditHoloUp4( self, event ):
		event.Skip()
	
	def onEditHoloDown5( self, event ):
		event.Skip()
	
	def onEditHoloUp5( self, event ):
		event.Skip()
	
	def onEditHoloDown6( self, event ):
		event.Skip()
	
	def onEditHoloUp6( self, event ):
		event.Skip()
	
	def onEditHoloDown7( self, event ):
		event.Skip()
	
	def onEditHoloUp7( self, event ):
		event.Skip()
	
	def onEditHoloDown8( self, event ):
		event.Skip()
	
	def onEditHoloUp8( self, event ):
		event.Skip()
	
	def onEdtiHoloChange0( self, event ):
		event.Skip()
	
	def onEdtiHoloChange1( self, event ):
		event.Skip()
	
	def onEdtiHoloChange2( self, event ):
		event.Skip()
	
	def onEdtiHoloChange3( self, event ):
		event.Skip()
	
	def onEdtiHoloChange4( self, event ):
		event.Skip()
	
	def onEdtiHoloChange5( self, event ):
		event.Skip()
	
	def onEdtiHoloChange6( self, event ):
		event.Skip()
	
	def onEdtiHoloChange7( self, event ):
		event.Skip()
	
	def onEditHoloChange8( self, event ):
		event.Skip()
	
	def onEditHoloLive( self, event ):
		event.Skip()
	
	def onEditHoloPlusAll( self, event ):
		event.Skip()
	
	def onEditHoloMinusAll( self, event ):
		event.Skip()
	
	def onEditHoloSaveSelected( self, event ):
		event.Skip()
	
	
	def onEditHoloSaveAll( self, event ):
		event.Skip()
	
	
	def onLoadedHoloSelect( self, event ):
		event.Skip()
	
	
	def onLoadedHoloShow( self, event ):
		event.Skip()
	
	def onLoadedHoloRemove( self, event ):
		event.Skip()
	
	def onLoadedHoloShowCorr( self, event ):
		event.Skip()
	
	def onMiseInitGen( self, event ):
		event.Skip()
	
	def onMisePropSingle( self, event ):
		event.Skip()
	
	def onMisePropStack( self, event ):
		event.Skip()
	
	def onMisePropAddSetToInstance( self, event ):
		event.Skip()
	
	def onMisfInitGen( self, event ):
		event.Skip()
	
	def onMisfPropSingle( self, event ):
		event.Skip()
	
	def onMisfPropStack( self, event ):
		event.Skip()
	
	def onMisfPropSerial( self, event ):
		event.Skip()
	
	def onMisfPropAddsetToInstance( self, event ):
		event.Skip()
	
	def onLoadedMeasRemove( self, event ):
		event.Skip()
	
	def onLoadedMeasRun( self, event ):
		event.Skip()
	
	def onLoadedMeasLoadfile( self, event ):
		event.Skip()
	
	def onLoadedMeasSavefile( self, event ):
		event.Skip()
	
	

