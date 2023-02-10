import wx
import numpy as N

###########################################################################
## Class _MiserbBeamControlWindow
###########################################################################

class MyTextEntryDialog(wx.Dialog):
	def __init__(self, parent, title, caption):
		style = wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER
		super(MyTextEntryDialog, self).__init__(parent, -1, title, style=style)
		text = wx.StaticText(self, -1, caption)
		input = wx.TextCtrl(self, -1)
		buttons = self.CreateButtonSizer(wx.OK|wx.CANCEL)
		sizer = wx.BoxSizer(wx.VERTICAL)
		sizer.Add(text, 0, wx.ALL, 5)
		sizer.Add(input, 1, wx.EXPAND|wx.ALL, 5)
		sizer.Add(buttons, 0, wx.EXPAND|wx.ALL, 5)
		self.SetSizerAndFit(sizer)
		self.input = input
	def SetValue(self, value):
		self.input.SetValue(value)
	def GetValue(self):
		return self.input.GetValue()

class My2TextEntryDialog(wx.Dialog):
	def __init__(self, parent, title, caption1, caption2):
		style = wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER
		super(My2TextEntryDialog, self).__init__(parent, -1, title, style=style)
		text1 = wx.StaticText(self, -1, caption1)
		text2 = wx.StaticText(self, -1, caption2)
		input1 = wx.TextCtrl(self, -1)
		input2 = wx.TextCtrl(self, -1)
		buttons = self.CreateButtonSizer(wx.OK|wx.CANCEL)
		sizer = wx.BoxSizer(wx.VERTICAL)
		sizer.Add(text1, 0, wx.ALL, 5)
		sizer.Add(input1, 1, wx.EXPAND|wx.ALL, 5)
		sizer.Add(text2, 0, wx.ALL, 5)
		sizer.Add(input2, 1, wx.EXPAND|wx.ALL, 5)
		sizer.Add(buttons, 0, wx.EXPAND|wx.ALL, 5)
		self.SetSizerAndFit(sizer)
		self.input1 = input1
		self.input2 = input2
	def SetValue1(self, value):
		self.input1.SetValue(value)
	def GetValue1(self):
		return self.input1.GetValue()
	def SetValue2(self, value):
		self.input2.SetValue(value)
	def GetValue2(self):
		return self.input2.GetValue()

class My3TextEntryDialog(wx.Dialog):
	def __init__(self, parent, title, caption1, caption2, caption3):
		style = wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER
		super(My3TextEntryDialog, self).__init__(parent, -1, title, style=style)
		text1 = wx.StaticText(self, -1, caption1)
		text2 = wx.StaticText(self, -1, caption2)
		text3 = wx.StaticText(self, -1, caption1)
		input1 = wx.TextCtrl(self, -1)
		input2 = wx.TextCtrl(self, -1)
		input3 = wx.TextCtrl(self, -1)
		buttons = self.CreateButtonSizer(wx.OK|wx.CANCEL)
		sizer = wx.BoxSizer(wx.VERTICAL)
		sizer.Add(text1, 0, wx.ALL, 5)
		sizer.Add(input1, 1, wx.EXPAND|wx.ALL, 5)
		sizer.Add(text2, 0, wx.ALL, 5)
		sizer.Add(input2, 1, wx.EXPAND|wx.ALL, 5)
		sizer.Add(text3, 0, wx.ALL, 5)
		sizer.Add(input3, 1, wx.EXPAND|wx.ALL, 5)
		sizer.Add(buttons, 0, wx.EXPAND|wx.ALL, 5)
		self.SetSizerAndFit(sizer)
		self.input1 = input1
		self.input2 = input2
		self.input3 = input3
	def SetValue1(self, value):
		self.input1.SetValue(value)
	def GetValue1(self):
		return self.input1.GetValue()
	def SetValue2(self, value):
		self.input2.SetValue(value)
	def GetValue2(self):
		return self.input2.GetValue()
	def SetValue3(self, value):
		self.input3.SetValue(value)
	def GetValue3(self):
		return self.input3.GetValue()
	
class MyTextEntryItemSelectDialog(wx.Dialog):
	def __init__(self, parent, title, caption, itemList):
		style = wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER
		super(MyTextEntryItemSelectDialog, self).__init__(parent, -1, title, style=style)
		text = wx.StaticText(self, -1, caption)
		input = wx.TextCtrl(self, -1)
		choice=wx.Choice(self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, choices=itemList)
		buttons = self.CreateButtonSizer(wx.OK|wx.CANCEL)
		sizer = wx.BoxSizer(wx.VERTICAL)
		sizer.Add(text, 0, wx.ALL, 5)
		sizer.Add(input, 1, wx.EXPAND|wx.ALL, 5)
		sizer.Add(choice, 1, wx.EXPAND|wx.ALL, 5)
		sizer.Add(buttons, 0, wx.EXPAND|wx.ALL, 5)
		self.SetSizerAndFit(sizer)
		self.input = input
		self.choice=choice
		self.imtemList=itemList
	def SetValue(self, value):
		self.input.SetValue(value)
	def GetValue(self):
		return self.input.GetValue()
	def GetChoice(self):
		return self.imtemList[self.choice.GetCurrentSelection()]


class MyQuestionDialog(wx.Dialog):
	def __init__(self, parent, title, caption):
		style = wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER
		super(MyQuestionDialog, self).__init__(parent, -1, title, style=style)
		text = wx.StaticText(self, -1, caption)
		buttons = self.CreateButtonSizer(wx.OK|wx.CANCEL)
		sizer = wx.BoxSizer(wx.VERTICAL)
		sizer.Add(text, 0, wx.ALL, 5)
		sizer.Add(buttons, 0, wx.EXPAND|wx.ALL, 5)
		self.SetSizerAndFit(sizer)
			

class _MiserbBeamControlWindow ( wx.Frame ):
	
	def __init__( self, parent ):
		wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = wx.EmptyString, pos = wx.DefaultPosition, size = wx.Size( 772,754 ), style = wx.DEFAULT_FRAME_STYLE|wx.TAB_TRAVERSAL )
		
		self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
		
		self.mainSizer = wx.BoxSizer( wx.VERTICAL )
		
		self.m_panel1 = wx.Panel( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
		bSizer2 = wx.BoxSizer( wx.VERTICAL )
		
		self.overallSizer_1 = wx.FlexGridSizer( 2, 2, 0, 0 )
		self.overallSizer_1.SetFlexibleDirection( wx.BOTH )
		self.overallSizer_1.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.overallSizer_1_1 = wx.FlexGridSizer( 2, 2, 0, 0 )
		self.overallSizer_1_1.SetFlexibleDirection( wx.BOTH )
		self.overallSizer_1_1.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.overallSizer_1_2 = wx.FlexGridSizer( 2, 1, 0, 0 )
		self.overallSizer_1_2.SetFlexibleDirection( wx.BOTH )
		self.overallSizer_1_2.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.folderList=wx.ListBox(self.m_panel1, wx.ID_ANY, wx.DefaultPosition, wx.Size( 160,380 ), [], 0)
		self.overallSizer_1_1.Add( self.folderList, 0, wx.ALL, 5 )
		
		self.beamList=wx.ListBox(self.m_panel1, wx.ID_ANY, wx.DefaultPosition, wx.Size( 160,380 ), [], 0)
		self.overallSizer_1_1.Add( self.beamList, 0, wx.ALL, 5 )
		
		self.beamParamSizer = wx.FlexGridSizer( 2, 1, 0, 0 )
		self.beamParamSizer.SetFlexibleDirection( wx.BOTH )
		self.beamParamSizer.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.beamParamSizer_1 = wx.FlexGridSizer( 2, 3, 0, 0 )
		self.beamParamSizer_1.SetFlexibleDirection( wx.BOTH )
		self.beamParamSizer_1.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.beamParamSizer_2 = wx.FlexGridSizer( 3, 3, 0, 0 )
		self.beamParamSizer_2.SetFlexibleDirection( wx.BOTH )
		self.beamParamSizer_2.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.NASizer = wx.BoxSizer(wx.VERTICAL)
		self.beamParamSizer_2.Add( self.NASizer, 0, wx.ALL, 5 )
		self.secSizer = wx.BoxSizer(wx.VERTICAL)
		self.beamParamSizer_2.Add( self.secSizer, 0, wx.ALL, 5 )
		self.secRotateSizer = wx.BoxSizer(wx.VERTICAL)
		self.beamParamSizer_2.Add( self.secRotateSizer, 0, wx.ALL, 5 )
		self.zSizer = wx.BoxSizer(wx.VERTICAL)
		self.beamParamSizer_2.Add( self.zSizer, 0, wx.ALL, 5 )
		self.zLengthSizer = wx.BoxSizer(wx.VERTICAL)
		self.beamParamSizer_2.Add( self.zLengthSizer, 0, wx.ALL, 5 )
		self.gaussFilterSizer = wx.BoxSizer(wx.VERTICAL)
		self.beamParamSizer_2.Add( self.gaussFilterSizer, 0, wx.ALL, 5 )
		self.wavelenghtSizer = wx.BoxSizer(wx.VERTICAL)
		self.beamParamSizer_2.Add( self.wavelenghtSizer, 0, wx.ALL, 5 )
		self.corrWavelenghtSizer = wx.BoxSizer(wx.VERTICAL)
		self.beamParamSizer_2.Add( self.corrWavelenghtSizer, 0, wx.ALL, 5 )
		
		self.beamParamSizer_3 = wx.FlexGridSizer( 2, 4, 0, 0 )
		self.beamParamSizer_3.SetFlexibleDirection( wx.BOTH )
		self.beamParamSizer_3.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
				
				
		self.beamNameText=wx.StaticText( self.m_panel1, wx.ID_ANY, u"Name", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT)
		self.beamNameText.Wrap( -1 )
		self.beamParamSizer_1.Add( self.beamNameText, 0, wx.ALL, 5 )
		
		self.beamNameControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (74,-1),wx.TE_PROCESS_ENTER )
		self.beamNameControl.SetBackgroundColour('light grey')
		self.beamParamSizer_1.Add( self.beamNameControl, 0, wx.ALL, 5 )
				
		self.updateShowButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Update/Show", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.beamParamSizer_1.Add( self.updateShowButton, 0, wx.ALL, 5 )
		
		self.beamListText=wx.StaticText( self.m_panel1, wx.ID_ANY, u"List", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT)
		self.beamListText.Wrap( -1 )
		self.beamParamSizer_1.Add( self.beamListText, 0, wx.ALL, 5 )
				
		self.beamListControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (74,-1),wx.TE_PROCESS_ENTER )
		self.beamListControl.SetBackgroundColour('light grey')
		self.beamParamSizer_1.Add( self.beamListControl, 0, wx.ALL, 5 )
					
		self.updateButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Update", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.beamParamSizer_1.Add( self.updateButton, 0, wx.ALL, 5 )
		
		self.beamTypeText=wx.StaticText( self.m_panel1, wx.ID_ANY, u"Type", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT)
		self.beamTypeText.Wrap( -1 )
		self.beamParamSizer_1.Add( self.beamTypeText, 0, wx.ALL, 5 )
				
		self.beamTypeControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (74,-1),wx.TE_PROCESS_ENTER )
		self.beamTypeControl.SetBackgroundColour('light grey')
		self.beamParamSizer_1.Add( self.beamTypeControl, 0, wx.ALL, 5 )
				
		self.showButton = wx.Button( self.m_panel1, wx.ID_ANY, u"show", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.beamParamSizer_1.Add( self.showButton, 0, wx.ALL, 5 )
				
		self.NAText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"NA", wx.DefaultPosition, (60,-1), wx.ALIGN_LEFT)
		self.NAText.Wrap( -1 )
		self.NASizer.Add( self.NAText, 0, 0, 0  )	
		self.NAControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
		self.NASizer.Add( self.NAControl, 0, 0, 0  )
		
		self.secText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Sectioning", wx.DefaultPosition, (60,-1), wx.ALIGN_LEFT)
		self.secText.Wrap( -1 )
		self.secSizer.Add( self.secText, 0, 0, 0  )	
		self.secControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
		self.secSizer.Add( self.secControl, 0, 0, 0  )
		
		self.secRotateText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Sec. Rotate", wx.DefaultPosition, (60,-1), wx.ALIGN_LEFT)
		self.secRotateText.Wrap( -1 )
		self.secRotateSizer.Add( self.secRotateText, 0, 0, 0  )	
		self.secRotateControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
		self.secRotateSizer.Add( self.secRotateControl, 0, 0, 0  )
		
		self.zText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"z", wx.DefaultPosition, (60,-1), wx.ALIGN_LEFT)
		self.zText.Wrap( -1 )
		self.zSizer.Add( self.zText, 0, 0, 0  )	
		self.zControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
		self.zSizer.Add( self.zControl, 0, 0, 0  )
		
		self.zLengthText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"zLength", wx.DefaultPosition, (60,-1), wx.ALIGN_LEFT)
		self.zLengthText.Wrap( -1 )
		self.zLengthSizer.Add( self.zLengthText, 0, 0, 0  )	
		self.zLengthControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
		self.zLengthSizer.Add( self.zLengthControl, 0, 0, 0  )
		
		self.gaussFilterText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Gauss Filter", wx.DefaultPosition, (60,-1), wx.ALIGN_LEFT)
		self.gaussFilterText.Wrap( -1 )
		self.gaussFilterSizer.Add( self.gaussFilterText, 0, 0, 0  )	
		self.gaussFilterControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
		self.gaussFilterSizer.Add( self.gaussFilterControl, 0, 0, 0  )
		
		self.wavelengthText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"Wavelength", wx.DefaultPosition, (60,-1), wx.ALIGN_LEFT)
		self.wavelengthText.Wrap( -1 )
		self.wavelenghtSizer.Add( self.wavelengthText, 0, 0, 0  )	
		self.wavelengthControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
		self.wavelenghtSizer.Add( self.wavelengthControl, 0, 0, 0  )
		
		self.corrWavelengthText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"corr. Wav.len.", wx.DefaultPosition, (70,-1), wx.ALIGN_LEFT)
		self.corrWavelengthText.Wrap( -1 )
		self.corrWavelenghtSizer.Add( self.corrWavelengthText, 0, 0, 0  )	
		self.corrWavelengthControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (70,-1),wx.TE_PROCESS_ENTER )
		self.corrWavelenghtSizer.Add( self.corrWavelengthControl, 0, 0, 0  )
		
		self.plotHoloButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Plot\nHolo", wx.DefaultPosition, (60,-1), 0 )
		self.beamParamSizer_2.Add( self.plotHoloButton, 0, wx.ALL, 5 )
		
		self.xText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"x", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT)
		self.xText.Wrap( -1 )
		self.beamParamSizer_3.Add( self.xText, 0, wx.ALL, 5 )	
		self.xControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (69,-1),wx.TE_PROCESS_ENTER )
		self.beamParamSizer_3.Add( self.xControl, 0, wx.ALL, 5 )
		
		self.yText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"y", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT)
		self.yText.Wrap( -1 )
		self.beamParamSizer_3.Add( self.yText, 0, wx.ALL, 5 )	
		self.yControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (69,-1),wx.TE_PROCESS_ENTER )
		self.beamParamSizer_3.Add( self.yControl, 0, wx.ALL, 5 )
		
		self.xTiltText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"xTilt", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT)
		self.xTiltText.Wrap( -1 )
		self.beamParamSizer_3.Add( self.xTiltText, 0, wx.ALL, 5 )	
		self.xTiltControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (69,-1),wx.TE_PROCESS_ENTER )
		self.beamParamSizer_3.Add( self.xTiltControl, 0, wx.ALL, 5 )
		
		self.yTiltText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"yTilt", wx.DefaultPosition, wx.DefaultSize, wx.ALIGN_RIGHT)
		self.yTiltText.Wrap( -1 )
		self.beamParamSizer_3.Add( self.yTiltText, 0, wx.ALL, 5 )	
		self.yTiltControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (69,-1),wx.TE_PROCESS_ENTER )
		self.beamParamSizer_3.Add( self.yTiltControl, 0, wx.ALL, 5 )
		
		self.beamParamSizer.Add( self.beamParamSizer_1, 0, wx.ALL, 5 )
		self.beamParamSizer.Add( self.beamParamSizer_2, 0, wx.ALL, 5 )
		self.beamParamSizer.Add( self.beamParamSizer_3, 0, wx.ALL, 5 )
			
		self.overallSizer_1_2.Add( self.beamParamSizer, 0, wx.ALL, 5 )
		
		self.listFuncSizer = wx.FlexGridSizer( 2, 1, 0, 0 )
		self.listFuncSizer.SetFlexibleDirection( wx.BOTH )
		self.listFuncSizer.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.newFolderButton = wx.Button( self.m_panel1, wx.ID_ANY, u"New Folder", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.listFuncSizer.Add( self.newFolderButton, 0, wx.ALL, 5 )
		
		self.deleteFolderButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Delete Folder", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.listFuncSizer.Add( self.deleteFolderButton, 0, wx.ALL, 5 )
		
		self.saveFolderButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Save Folder", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.listFuncSizer.Add( self.saveFolderButton, 0, wx.ALL, 5 )
		
		self.changeFolderNameButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Change Folder Name", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.listFuncSizer.Add( self.changeFolderNameButton, 0, wx.ALL, 5 )
		
		self.saveAllButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Save All", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.listFuncSizer.Add( self.saveAllButton, 0, wx.ALL, 5 )
		
		self.overallSizer_1_1.Add( self.listFuncSizer, 0, wx.ALL, 5 )
		
		self.beamFuncSizer = wx.FlexGridSizer( 2, 1, 0, 0 )
		self.beamFuncSizer.SetFlexibleDirection( wx.BOTH )
		self.beamFuncSizer.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.newBeamButton = wx.Button( self.m_panel1, wx.ID_ANY, u"New Beam", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.beamFuncSizer.Add( self.newBeamButton, 0, wx.ALL, 5 )
		
		self.deleteBeamButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Delete Beam", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.beamFuncSizer.Add( self.deleteBeamButton, 0, wx.ALL, 5 )
		
		self.saveBeamButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Save Beam", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.beamFuncSizer.Add( self.saveBeamButton, 0, wx.ALL, 5 )
		
		self.changeBeamNameButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Change Beam Name", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.beamFuncSizer.Add( self.changeBeamNameButton, 0, wx.ALL, 5 )
		
		self.copyBeamButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Copy Beam", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.beamFuncSizer.Add( self.copyBeamButton, 0, wx.ALL, 5 )
				
		self.overallSizer_1_1.Add( self.beamFuncSizer, 0, wx.ALL, 5 )
		
		self.allignFuncSizer = wx.FlexGridSizer( 2, 2, 0, 0 )
		self.allignFuncSizer.SetFlexibleDirection( wx.BOTH )
		self.allignFuncSizer.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
		
		self.allignAllButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Align All", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.allignFuncSizer.Add( self.allignAllButton, 0, wx.ALL, 5 )
		
		self.storeAllignDataButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Store Align Data", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.allignFuncSizer.Add( self.storeAllignDataButton, 0, wx.ALL, 5 )
					
		self.allignxPosButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Align x-Pos", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.allignFuncSizer.Add( self.allignxPosButton, 0, wx.ALL, 5 )
		
		self.allignyPosButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Align y-Pos", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.allignFuncSizer.Add( self.allignyPosButton, 0, wx.ALL, 5 )
		
		self.allignxTiltButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Align x-Tilt", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.allignFuncSizer.Add( self.allignxTiltButton, 0, wx.ALL, 5 )
		
		self.allignyTiltButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Align y-Tilt", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.allignFuncSizer.Add( self.allignyTiltButton, 0, wx.ALL, 5 )
		
		self.ceckLatProfButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Lat. Prof.", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.allignFuncSizer.Add( self.ceckLatProfButton, 0, wx.ALL, 5 )
		
		self.ceckAxProfButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Ax. Prof.", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.allignFuncSizer.Add( self.ceckAxProfButton, 0, wx.ALL, 5 )
		
		self.stopAlignButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Stop Align", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.allignFuncSizer.Add( self.stopAlignButton, 0, wx.ALL, 5 )
		
		self.showAlignDataButton = wx.Button( self.m_panel1, wx.ID_ANY, u"Show Align Data", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.allignFuncSizer.Add( self.showAlignDataButton, 0, wx.ALL, 5 )
				
		self.overallSizer_1_2.Add( self.allignFuncSizer, 0, wx.ALL, 5 )
		
		self.allignFuncSizer_2 = wx.FlexGridSizer( 2, 1, 0, 0 )
		self.allignFuncSizer.SetFlexibleDirection( wx.BOTH )
		self.allignFuncSizer.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED ) 	
		
		self.allignXParamSizer = wx.BoxSizer(wx.HORIZONTAL)
		self.allignYParamSizer = wx.BoxSizer(wx.HORIZONTAL)
		
		self.allignFuncSizer_2.Add( self.allignXParamSizer, 0, wx.ALL, 5 )
		self.allignFuncSizer_2.Add( self.allignYParamSizer, 0, wx.ALL, 5 )
		
		self.allignXPosText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"XPos", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
		self.allignXPosText.Wrap( -1 )
		self.allignXParamSizer.Add( self.allignXPosText, 0, 0, 0  )	
		self.allignXPosControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (70,-1),wx.TE_PROCESS_ENTER )
		self.allignXParamSizer.Add( self.allignXPosControl, 0, 0, 0  )
		self.allignXAngleText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"XAngle", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
		self.allignXAngleText.Wrap( -1 )
		self.allignXParamSizer.Add( self.allignXAngleText, 0, 0, 0  )	
		self.allignXAngleControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (70,-1),wx.TE_PROCESS_ENTER )
		self.allignXParamSizer.Add( self.allignXAngleControl, 0, 0, 0  )
		
		self.allignYPosText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"YPos", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
		self.allignYPosText.Wrap( -1 )
		self.allignYParamSizer.Add( self.allignYPosText, 0, 0, 0  )	
		self.allignYPosControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (70,-1),wx.TE_PROCESS_ENTER )
		self.allignYParamSizer.Add( self.allignYPosControl, 0, 0, 0  )
		self.allignYAngleText = wx.StaticText( self.m_panel1, wx.ID_ANY, u"YAngle", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
		self.allignYAngleText.Wrap( -1 )
		self.allignYParamSizer.Add( self.allignYAngleText, 0, 0, 0  )	
		self.allignYAngleControl=wx.TextCtrl( self.m_panel1, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (70,-1),wx.TE_PROCESS_ENTER )
		self.allignYParamSizer.Add( self.allignYAngleControl, 0, 0, 0  )
		
		self.overallSizer_1_2.Add( self.allignFuncSizer_2, 0, wx.ALL, 5 )
		
		self.overallSizer_1.Add( self.overallSizer_1_1, 0, wx.ALL, 5 )
		self.overallSizer_1.Add( self.overallSizer_1_2, 0, wx.ALL, 5 )
		
		bSizer2.Add( self.overallSizer_1, 1, wx.EXPAND, 5 )
		
		
		
		
		self.m_panel1.SetSizer( bSizer2 )
		self.m_panel1.Layout()
		bSizer2.Fit( self.m_panel1 )
		self.mainSizer.Add( self.m_panel1, 1, wx.EXPAND |wx.ALL, 5 )
		
		self.SetSizer( self.mainSizer )
		self.Layout()
		
		self.Centre( wx.BOTH )
		
		self.mainSizer.Fit(self)
		
		self.askFolderNameBox=MyTextEntryDialog(None,"New folder","Enter folder name:")
		self.askFolderChangeNameBox=MyTextEntryDialog(None,"Change folder name","Enter folder name:")
		self.askDeleteFolderBox=MyQuestionDialog(None,"Delete folder","Are you sure you wont to delete this folder?")
		self.askBeamNameBeamTypeBox=MyTextEntryItemSelectDialog(None,"New beam","Enter beam Name",[ u"bessel", u"rectBessel", u"gauss", u"gaussLS", u"plane" ])
		self.askDeleteBeamBox=MyQuestionDialog(None,"Delete beam","Are you sure you wont to delete this beam?")
		self.askBeamChangeNameBox=MyTextEntryDialog(None,"Change beam name","Enter beam name:")
		self.askAllignAllBox=MyTextEntryDialog(None,"Align All","Tolerance angle:")
		self.askAllignAllBox.SetValue("{:.7f}".format(0.05))
		self.askAllignXZAngleBox=MyTextEntryDialog(None,"Align XZ Angle","Tolerance angle:")
		self.askAllignXZAngleBox.SetValue("{:.7f}".format(0.05))
		self.askAllignYZAngleBox=MyTextEntryDialog(None,"Align YZ Angle","Tolerance angle:")
		self.askAllignYZAngleBox.SetValue("{:.7f}".format(0.05))
		self.askCeckAxProfBox=My3TextEntryDialog(None,"Check axial Profile","DOF:","Multi photone:","Noise Ellimination")
		self.askCeckAxProfBox.SetValue1("{:.7f}".format(600*10**-6))
		self.askCeckAxProfBox.SetValue2(str(int(1)))
		self.askCeckAxProfBox.SetValue3("{:.2f}".format(0.97))
		
		# Connect Events
		self.folderList.Bind( wx.EVT_LISTBOX_DCLICK, self.setActualFolder )
		self.beamList.Bind( wx.EVT_LISTBOX_DCLICK, self.setActualBeam )
		self.beamNameControl.Bind( wx.EVT_KILL_FOCUS, self.doNotChangeBeamProp )
		self.beamNameControl.Bind( wx.EVT_TEXT_ENTER, self.doNotChangeBeamProp )
		self.beamTypeControl.Bind( wx.EVT_KILL_FOCUS, self.doNotChangeBeamProp )
		self.beamTypeControl.Bind( wx.EVT_TEXT_ENTER, self.doNotChangeBeamProp )
		self.beamListControl.Bind( wx.EVT_KILL_FOCUS, self.doNotChangeBeamProp )
		self.beamListControl.Bind( wx.EVT_TEXT_ENTER, self.doNotChangeBeamProp )
		self.updateButton.Bind( wx.EVT_BUTTON, self.updateBeam )
		self.updateShowButton.Bind( wx.EVT_BUTTON, self.updateShowBeam )
		self.showButton.Bind( wx.EVT_BUTTON, self.showBeam )
		self.NAControl.Bind( wx.EVT_KILL_FOCUS, self.changeBeamProp )
		self.NAControl.Bind( wx.EVT_TEXT_ENTER, self.changeBeamProp )
		self.secControl.Bind( wx.EVT_KILL_FOCUS, self.changeBeamProp )
		self.secControl.Bind( wx.EVT_TEXT_ENTER, self.changeBeamProp )
		self.secRotateControl.Bind( wx.EVT_KILL_FOCUS, self.changeBeamProp )
		self.secRotateControl.Bind( wx.EVT_TEXT_ENTER, self.changeBeamProp )
		self.xControl.Bind( wx.EVT_KILL_FOCUS, self.changeBeamProp )
		self.xControl.Bind( wx.EVT_TEXT_ENTER, self.changeBeamProp )
		self.yControl.Bind( wx.EVT_KILL_FOCUS, self.changeBeamProp )
		self.yControl.Bind( wx.EVT_TEXT_ENTER, self.changeBeamProp )
		self.xTiltControl.Bind( wx.EVT_KILL_FOCUS, self.changeBeamProp )
		self.xTiltControl.Bind( wx.EVT_TEXT_ENTER, self.changeBeamProp )
		self.yTiltControl.Bind( wx.EVT_KILL_FOCUS, self.changeBeamProp )
		self.yTiltControl.Bind( wx.EVT_TEXT_ENTER, self.changeBeamProp )
		self.zControl.Bind( wx.EVT_KILL_FOCUS, self.changeBeamProp )
		self.zControl.Bind( wx.EVT_TEXT_ENTER, self.changeBeamProp )
		self.zLengthControl.Bind( wx.EVT_KILL_FOCUS, self.changeBeamProp )
		self.zLengthControl.Bind( wx.EVT_TEXT_ENTER, self.changeBeamProp )
		self.gaussFilterControl.Bind( wx.EVT_KILL_FOCUS, self.changeBeamProp )
		self.gaussFilterControl.Bind( wx.EVT_TEXT_ENTER, self.changeBeamProp )
		self.wavelengthControl.Bind( wx.EVT_KILL_FOCUS, self.changeBeamProp )
		self.wavelengthControl.Bind( wx.EVT_TEXT_ENTER, self.changeBeamProp )
		self.corrWavelengthControl.Bind( wx.EVT_KILL_FOCUS, self.changeBeamProp )
		self.corrWavelengthControl.Bind( wx.EVT_TEXT_ENTER, self.changeBeamProp )
		self.plotHoloButton.Bind( wx.EVT_BUTTON, self.plotHolo )
		self.newFolderButton.Bind( wx.EVT_BUTTON, self.openNewFolderDialog )
		self.askFolderNameBox.Bind(wx.EVT_BUTTON, self.newFolder, id=wx.ID_OK)
		self.deleteFolderButton.Bind( wx.EVT_BUTTON, self.openDeleteFolderDialog )
		self.askDeleteFolderBox.Bind(wx.EVT_BUTTON, self.deleteFolder, id=wx.ID_OK)
		self.saveFolderButton.Bind( wx.EVT_BUTTON, self.saveFolder )
		self.changeFolderNameButton.Bind( wx.EVT_BUTTON, self.openChangeFolderNameDialog )
		self.askFolderChangeNameBox.Bind(wx.EVT_BUTTON, self.changeFolderName, id=wx.ID_OK)
		self.saveAllButton.Bind( wx.EVT_BUTTON, self.saveAll )
		self.newBeamButton.Bind( wx.EVT_BUTTON, self.openNewBeamDialog )
		self.askBeamNameBeamTypeBox.Bind(wx.EVT_BUTTON, self.newBeam, id=wx.ID_OK)
		self.deleteBeamButton.Bind( wx.EVT_BUTTON, self.openDeleteBeamDialog )
		self.askDeleteBeamBox.Bind(wx.EVT_BUTTON, self.deleteBeam, id=wx.ID_OK)
		self.saveBeamButton.Bind( wx.EVT_BUTTON, self.saveFolder )
		self.changeBeamNameButton.Bind( wx.EVT_BUTTON, self.openChangeBeamNameDialog )
		self.askBeamChangeNameBox.Bind(wx.EVT_BUTTON, self.changeBeamName, id=wx.ID_OK)
		self.copyBeamButton.Bind( wx.EVT_BUTTON, self.copyBeam )
		self.allignAllButton.Bind( wx.EVT_BUTTON, self.openAllignAllDialog )
		self.askAllignAllBox.Bind(wx.EVT_BUTTON, self.allignAll, id=wx.ID_OK)
		self.storeAllignDataButton.Bind( wx.EVT_BUTTON, self.storeAllignData )
		self.allignxPosButton.Bind( wx.EVT_BUTTON, self.allignxPos )
		self.allignyPosButton.Bind( wx.EVT_BUTTON, self.allignyPos )
		self.allignxTiltButton.Bind( wx.EVT_BUTTON, self.openAllignXZAngleDialog )
		self.askAllignXZAngleBox.Bind(wx.EVT_BUTTON, self.allignXZAngle, id=wx.ID_OK)
		self.allignyTiltButton.Bind( wx.EVT_BUTTON, self.openAllignYZAngleDialog )
		self.askAllignYZAngleBox.Bind(wx.EVT_BUTTON, self.allignYZAngle, id=wx.ID_OK)
		self.stopAlignButton.Bind( wx.EVT_BUTTON, self.stopAlign )
		self.ceckAxProfButton.Bind( wx.EVT_BUTTON, self.openCeckAxProfDialog )
		self.askCeckAxProfBox.Bind(wx.EVT_BUTTON, self.ceckAxProf, id=wx.ID_OK)
		self.ceckLatProfButton.Bind( wx.EVT_BUTTON, self.ceckLatProf )
		self.showAlignDataButton.Bind( wx.EVT_BUTTON, self.showAlignData )
		self.allignXPosControl.Bind( wx.EVT_KILL_FOCUS, self.setAllignXPosData )
		self.allignXPosControl.Bind( wx.EVT_TEXT_ENTER, self.setAllignXPosData )
		self.allignYPosControl.Bind( wx.EVT_KILL_FOCUS, self.setAllignYPosData )
		self.allignYPosControl.Bind( wx.EVT_TEXT_ENTER, self.setAllignYPosData )
		self.allignXAngleControl.Bind( wx.EVT_KILL_FOCUS, self.setAllignXAngleData )
		self.allignXAngleControl.Bind( wx.EVT_TEXT_ENTER, self.setAllignXAngleData )
		self.allignYAngleControl.Bind( wx.EVT_KILL_FOCUS, self.setAllignYAngleData )
		self.allignYAngleControl.Bind( wx.EVT_TEXT_ENTER, self.setAllignYAngleData )
		
		
		
	def __del__( self ):
		pass
	
	
	def refreshDialogs(self):
		self.askFolderNameBox=MyTextEntryDialog(None,"New folder","Enter folder name:")
		self.askFolderNameBox.Bind(wx.EVT_BUTTON, self.newFolder, id=wx.ID_OK)
		self.askFolderChangeNameBox=MyTextEntryDialog(None,"Change folder name","Enter folder name:")
		self.askFolderChangeNameBox.Bind(wx.EVT_BUTTON, self.changeFolderName, id=wx.ID_OK)
		self.askDeleteFolderBox=MyQuestionDialog(None,"Delete folder","Are you sure you wont to delete this folder?")
		self.askDeleteFolderBox.Bind(wx.EVT_BUTTON, self.deleteFolder, id=wx.ID_OK)
		self.askBeamNameBeamTypeBox=MyTextEntryItemSelectDialog(None,"New beam","Enter beam Name",[ u"bessel", u"rectBessel", u"gauss", u"gaussLS", u"plane" ])
		self.askBeamNameBeamTypeBox.Bind(wx.EVT_BUTTON, self.newBeam, id=wx.ID_OK)
		self.askDeleteBeamBox=MyQuestionDialog(None,"Delete beam","Are you sure you wont to delete this beam?")
		self.askDeleteBeamBox.Bind(wx.EVT_BUTTON, self.deleteBeam, id=wx.ID_OK)
		self.askBeamChangeNameBox=MyTextEntryDialog(None,"Change beam name","Enter beam name:")
		self.askBeamChangeNameBox.Bind(wx.EVT_BUTTON, self.changeBeamName, id=wx.ID_OK)
		self.askAllignAllBox=MyTextEntryDialog(None,"Align All","Tolerance angle:")
		self.askAllignAllBox.SetValue("{:.7f}".format(0.05))
		self.askAllignAllBox.Bind(wx.EVT_BUTTON, self.allignAll, id=wx.ID_OK)
		self.askAllignXZAngleBox=MyTextEntryDialog(None,"Align XZ Angle","Tolerance angle:")
		self.askAllignXZAngleBox.SetValue("{:.7f}".format(0.05))
		self.askAllignXZAngleBox.Bind(wx.EVT_BUTTON, self.allignXZAngle, id=wx.ID_OK)
		self.askAllignYZAngleBox=MyTextEntryDialog(None,"Align YZ Angle","Tolerance angle:")
		self.askAllignYZAngleBox.SetValue("{:.7f}".format(0.05))
		self.askAllignYZAngleBox.Bind(wx.EVT_BUTTON, self.allignYZAngle, id=wx.ID_OK)
		self.askCeckAxProfBox=My3TextEntryDialog(None,"Check axial Profile","DOF:","Multi photone:","Noise Ellimination")
		self.askCeckAxProfBox.SetValue1("{:.7f}".format(600*10**-6))
		self.askCeckAxProfBox.SetValue2(str(int(1)))
		self.askCeckAxProfBox.SetValue3("{:.2f}".format(0.97))
		self.askCeckAxProfBox.Bind(wx.EVT_BUTTON, self.ceckAxProf, id=wx.ID_OK)
		
	# Virtual event handlers, overide them in your derived class
			
	def setActualFolder( self, event ):
		event.Skip()
			
	def setActualBeam( self, event ):
		event.Skip()
		
	def doNotChangeBeamProp( self, event ):
		event.Skip()
		
	def updateBeam( self, event ):
		event.Skip()
		
	def updateShowBeam( self, event ):
		event.Skip()
		
	def showBeam( self, event ):
		event.Skip()

	def changeBeamProp( self, event ):
		event.Skip()
	
	def plotHolo( self, event ):
		event.Skip()
		
	def openNewFolderDialog( self, event ):
		event.Skip()
		
	def newFolder( self, event ):
		event.Skip()
		
	def openDeleteFolderDialog( self, event ):
		event.Skip()
		
	def deleteFolder( self, event ):
		event.Skip()
		
	def saveFolder( self, event ):
		event.Skip()

	def openChangeFolderNameDialog( self, event ):
		event.Skip()
		
	def changeFolderName( self, event ):
		event.Skip()

	def saveAll( self, event ):
		event.Skip()
	
	def openNewBeamDialog( self, event ):
		event.Skip()
		
	def newBeam( self, event ):
		event.Skip()
		
	def openDeleteBeamDialog( self, event ):
		event.Skip()
		
	def deleteBeam( self, event ):
		event.Skip()
		
	def saveBeam( self, event ):
		event.Skip()
		
	def openChangeBeamNameDialog( self, event ):
		event.Skip()
		
	def changeBeamName( self, event ):
		event.Skip()
		
	def copyBeam( self, event ):
		event.Skip()
	
	def openAllignAllDialog( self, event ):
		event.Skip()
		
	def allignAll( self, event ):
		event.Skip()
		
	def storeAllignData( self, event ):
		event.Skip()
		
	def allignxPos( self, event ):
		event.Skip()
		
	def allignyPos( self, event ):
		event.Skip()
		
	def openAllignXZAngleDialog( self, event ):
		event.Skip()
		
	def allignXZAngle( self, event ):
		event.Skip()
		
	def openAllignYZAngleDialog( self, event ):
		event.Skip()
		
	def allignYZAngle( self, event ):
		event.Skip()
		
	def stopAlign( self, event ):
		event.Skip()
		
	def openCeckAxProfDialog( self, event ):
		event.Skip()
		
	def ceckAxProf( self, event ):
		event.Skip()
		
	def ceckLatProf( self, event ):
		event.Skip()
		
	def showAlignData( self, event ):
		event.Skip()
		
	def setAllignXPosData( self, event ):
		event.Skip()
		
	def setAllignYPosData( self, event ):
		event.Skip()
		
	def setAllignXAngleData( self, event ):
		event.Skip()
		
	def setAllignYAngleData( self, event ):
		event.Skip()