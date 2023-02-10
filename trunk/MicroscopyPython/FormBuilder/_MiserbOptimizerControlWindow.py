import wx

###########################################################################
## Class _MiserbOptimizerControlWindow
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

class MyNewTargetElementDialog(wx.Dialog):
    def __init__(self, parent, title, nameText, shapeText, shapeItemList, posXText, posYText, dim1Text, dim2Text, dim3Text, dim4Text, weightText):
        style = wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER
        super(MyNewTargetElementDialog, self).__init__(parent, -1, title, style=style)
        
        self.nameTextBox = wx.StaticText(self, -1, nameText)
        self.nameTextControl = wx.TextCtrl(self, -1)
           
        self.shapeTextBox = wx.StaticText(self, -1, shapeText)
        self.shapeChoice=wx.Choice(self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, choices=shapeItemList)
        
        self.posXTextBox = wx.StaticText(self, -1, posXText)
        self.posXTextControl = wx.TextCtrl(self, -1)
        
        self.posYTextBox = wx.StaticText(self, -1, posYText)
        self.posYTextControl = wx.TextCtrl(self, -1)
        
        self.dim1TextBox = wx.StaticText(self, -1, dim1Text)
        self.dim1TextControl = wx.TextCtrl(self, -1)
        
        self.dim2TextBox = wx.StaticText(self, -1, dim2Text)
        self.dim2TextControl = wx.TextCtrl(self, -1)
        
        self.dim3TextBox = wx.StaticText(self, -1, dim3Text)
        self.dim3TextControl = wx.TextCtrl(self, -1)
        
        self.dim4TextBox = wx.StaticText(self, -1, dim4Text)
        self.dim4TextControl = wx.TextCtrl(self, -1)
        
        self.weightTextBox = wx.StaticText(self, -1, weightText)
        self.weightTextControl = wx.TextCtrl(self, -1)
       
        
        buttons = self.CreateButtonSizer(wx.OK|wx.CANCEL)
        
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(self.nameTextBox, 0, wx.ALL, 5)
        sizer.Add(self.nameTextControl, 0, wx.ALL, 5)
        sizer.Add(self.shapeTextBox, 0, wx.ALL, 5)
        sizer.Add(self.shapeChoice, 0, wx.ALL, 5)
        sizer.Add(self.posXTextBox, 0, wx.ALL, 5)
        sizer.Add(self.posXTextControl, 0, wx.ALL, 5)
        sizer.Add(self.posYTextBox, 0, wx.ALL, 5)
        sizer.Add(self.posYTextControl, 0, wx.ALL, 5)
        sizer.Add(self.dim1TextBox, 0, wx.ALL, 5)
        sizer.Add(self.dim1TextControl, 0, wx.ALL, 5)
        sizer.Add(self.dim2TextBox, 0, wx.ALL, 5)
        sizer.Add(self.dim2TextControl, 0, wx.ALL, 5)
        sizer.Add(self.dim3TextBox, 0, wx.ALL, 5)
        sizer.Add(self.dim3TextControl, 0, wx.ALL, 5)
        sizer.Add(self.dim4TextBox, 0, wx.ALL, 5)
        sizer.Add(self.dim4TextControl, 0, wx.ALL, 5)
        sizer.Add(self.weightTextBox, 0, wx.ALL, 5)
        sizer.Add(self.weightTextControl, 0, wx.ALL, 5)
        
        sizer.Add(buttons, 0, wx.EXPAND|wx.ALL, 5)
        
        self.SetSizerAndFit(sizer)
        
        self.shapeItemList=shapeItemList
        
    def SetValueName(self, value):
        self.nameTextControl.SetValue(value)
    def GetValueName(self):
        return self.nameTextControl.GetValue()
    def GetChoiceShape(self):
        return self.shapeItemList[self.shapeChoice.GetCurrentSelection()]
    def SetValuePosX(self, value):
        self.posXTextControl.SetValue(value)
    def GetValuePosX(self):
        return self.posXTextControl.GetValue()
    def SetValuePosY(self, value):
        self.posYTextControl.SetValue(value)
    def GetValuePosY(self):
        return self.posYTextControl.GetValue()
    def SetValueDim1(self, value):
        self.dim1TextControl.SetValue(value)
    def GetValueDim1(self):
        return self.dim1TextControl.GetValue()
    def SetValueDim2(self, value):
        self.dim2TextControl.SetValue(value)
    def GetValueDim2(self):
        return self.dim2TextControl.GetValue()
    def SetValueDim3(self, value):
        self.dim3TextControl.SetValue(value)
    def GetValueDim3(self):
        return self.dim3TextControl.GetValue()
    def SetValueDim4(self, value):
        self.dim4TextControl.SetValue(value)
    def GetValueDim4(self):
        return self.dim4TextControl.GetValue()
    def SetValueWeight(self, value):
        self.weightTextControl.SetValue(value)
    def GetValueWeight(self):
        return self.weightTextControl.GetValue()

class _MiserbOptimizerControlWindow( wx.Frame ):
      
    def __init__( self, parent ):
        wx.Frame.__init__ ( self, parent, id = wx.ID_ANY, title = wx.EmptyString, pos = wx.DefaultPosition, size = wx.Size( 772,754 ), style = wx.DEFAULT_FRAME_STYLE|wx.TAB_TRAVERSAL )
        
        self.SetSizeHintsSz( wx.DefaultSize, wx.DefaultSize )
        
        self.mainSizer = wx.BoxSizer( wx.VERTICAL )
        
        self.mainNotebook = wx.Notebook( self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, 0 )
        
        
        #### optimizerPanal
        
        self.optimizerPanal = wx.Panel( self.mainNotebook, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
        optimizerPanalSizer = wx.BoxSizer( wx.VERTICAL )
        
        self.overallSizerOptimizer = wx.FlexGridSizer( 2, 1, 0, 0 )
        self.overallSizerOptimizer.SetFlexibleDirection( wx.BOTH )
        self.overallSizerOptimizer.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.startStopOptimizerSizer = wx.FlexGridSizer( 1, 5, 0, 0 )
        self.startStopOptimizerSizer.SetFlexibleDirection( wx.BOTH )
        self.startStopOptimizerSizer.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.startButton = wx.Button( self.optimizerPanal, wx.ID_ANY, u"Start", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.startStopOptimizerSizer.Add( self.startButton, 0, wx.ALL, 5 )
        
        self.stopButton = wx.Button( self.optimizerPanal, wx.ID_ANY, u"Stop", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.startStopOptimizerSizer.Add( self.stopButton, 0, wx.ALL, 5 )
        
        self.nameText = wx.StaticText( self.optimizerPanal, wx.ID_ANY, u"Name:", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
        self.nameText.Wrap( -1 )
        self.startStopOptimizerSizer.Add( self.nameText, 0, wx.ALL, 5 )      
        
        self.nameControl=wx.TextCtrl( self.optimizerPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (80,-1),wx.TE_PROCESS_ENTER )
        self.startStopOptimizerSizer.Add( self.nameControl, 0, wx.ALL, 5 )
        
        self.testModeCheckBox = wx.CheckBox(self.optimizerPanal, -1, "Test Mode")
        self.startStopOptimizerSizer.Add( self.testModeCheckBox, 0, wx.ALL, 5 )
        
        self.settingsOptimizerSizer = wx.FlexGridSizer( 1, 2, 0, 0 )
        self.settingsOptimizerSizer.SetFlexibleDirection( wx.BOTH )
        self.settingsOptimizerSizer.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.settingsValuesOptimizerSizer = wx.FlexGridSizer( 5, 2, 0, 0 )
        self.settingsValuesOptimizerSizer.SetFlexibleDirection( wx.BOTH )
        self.settingsValuesOptimizerSizer.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.superPixelSizeText = wx.StaticText( self.optimizerPanal, wx.ID_ANY, u"Super pixel size:", wx.DefaultPosition, (120,-1), wx.ALIGN_LEFT)
        self.superPixelSizeText.Wrap( -1 )
        self.settingsValuesOptimizerSizer.Add( self.superPixelSizeText, 0, wx.ALL, 5 )      
        
        self.superPixelSizeControl=wx.TextCtrl( self.optimizerPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.settingsValuesOptimizerSizer.Add( self.superPixelSizeControl, 0, wx.ALL, 5 )
                
        self.phaseStepsText = wx.StaticText( self.optimizerPanal, wx.ID_ANY, u"Phase steps:", wx.DefaultPosition, (120,-1), wx.ALIGN_LEFT)
        self.phaseStepsText.Wrap( -1 )
        self.settingsValuesOptimizerSizer.Add( self.phaseStepsText, 0, wx.ALL, 5 )
        
        self.phaseStepsControl=wx.TextCtrl( self.optimizerPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.settingsValuesOptimizerSizer.Add( self.phaseStepsControl, 0, wx.ALL, 5 )
        
        self.waitSLMTimeText = wx.StaticText( self.optimizerPanal, wx.ID_ANY, u"Wait for SLM time (s):", wx.DefaultPosition, (120,-1), wx.ALIGN_LEFT)
        self.waitSLMTimeText.Wrap( -1 )
        self.settingsValuesOptimizerSizer.Add( self.waitSLMTimeText, 0, wx.ALL, 5 )
        
        self.waitSLMTimeControl=wx.TextCtrl( self.optimizerPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.settingsValuesOptimizerSizer.Add( self.waitSLMTimeControl, 0, wx.ALL, 5 )
        
        self.wavelengthText = wx.StaticText( self.optimizerPanal, wx.ID_ANY, u"Wavelength (nm):", wx.DefaultPosition, (120,-1), wx.ALIGN_LEFT)
        self.wavelengthText.Wrap( -1 )
        self.settingsValuesOptimizerSizer.Add( self.wavelengthText, 0, wx.ALL, 5 )
        
        self.wavelengthControl=wx.TextCtrl( self.optimizerPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.settingsValuesOptimizerSizer.Add( self.wavelengthControl, 0, wx.ALL, 5 )
        
        self.corrWavelengthText = wx.StaticText( self.optimizerPanal, wx.ID_ANY, u"Corr. wavelength (nm):", wx.DefaultPosition, (120,-1), wx.ALIGN_LEFT)
        self.corrWavelengthText.Wrap( -1 )
        self.settingsValuesOptimizerSizer.Add( self.corrWavelengthText, 0, wx.ALL, 5 )
        
        self.corrWavelengthControl=wx.TextCtrl( self.optimizerPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.settingsValuesOptimizerSizer.Add( self.corrWavelengthControl, 0, wx.ALL, 5 )
        
        self.proccesedPixelInfoStepsText = wx.StaticText( self.optimizerPanal, wx.ID_ANY, u"Progress info step:", wx.DefaultPosition, (120,-1), wx.ALIGN_LEFT)
        self.proccesedPixelInfoStepsText.Wrap( -1 )
        self.settingsValuesOptimizerSizer.Add( self.proccesedPixelInfoStepsText, 0, wx.ALL, 5 )
        
        self.proccesedPixelInfoStepsControl=wx.TextCtrl( self.optimizerPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.settingsValuesOptimizerSizer.Add( self.proccesedPixelInfoStepsControl, 0, wx.ALL, 5 )
        
        self.settingsCheckBoxOptimizerSizer = wx.FlexGridSizer( 2, 1, 0, 0 )
        self.settingsCheckBoxOptimizerSizer.SetFlexibleDirection( wx.BOTH )
        self.settingsCheckBoxOptimizerSizer.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.storeTargetsCheckBox = wx.CheckBox(self.optimizerPanal, -1, "Store targets")
        self.settingsCheckBoxOptimizerSizer.Add( self.storeTargetsCheckBox, 0, wx.ALL, 5 )
        
        self.storeBFPCameraDataCheckBox = wx.CheckBox(self.optimizerPanal, -1, "Store BFP camera data")
        self.settingsCheckBoxOptimizerSizer.Add( self.storeBFPCameraDataCheckBox, 0, wx.ALL, 5 )
        
        self.storeFPCameraDataCheckBox = wx.CheckBox(self.optimizerPanal, -1, "Store FP camera data")
        self.settingsCheckBoxOptimizerSizer.Add( self.storeFPCameraDataCheckBox, 0, wx.ALL, 5 )
        
        self.storeDetectionCameraDataCheckBox = wx.CheckBox(self.optimizerPanal, -1, "Store detection camera data")
        self.settingsCheckBoxOptimizerSizer.Add( self.storeDetectionCameraDataCheckBox, 0, wx.ALL, 5 )
        
        self.settingsOptimizerSizer.Add( self.settingsValuesOptimizerSizer, 0, wx.ALL, 3 )
        self.settingsOptimizerSizer.Add( self.settingsCheckBoxOptimizerSizer, 0, wx.ALL, 3 )
        
        self.overallSizerOptimizer.Add( self.startStopOptimizerSizer, 0, wx.ALL, 3 )
        self.overallSizerOptimizer.Add( self.settingsOptimizerSizer, 0, wx.ALL, 3 )
                
        optimizerPanalSizer.Add( self.overallSizerOptimizer, 1, wx.EXPAND, 5 )
        self.optimizerPanal.SetSizer( optimizerPanalSizer )
        self.optimizerPanal.Layout()
        optimizerPanalSizer.Fit( self.optimizerPanal )
        
        self.mainNotebook.AddPage( self.optimizerPanal, u"Optimizer", False )
        
        
        
        #### targetPanal

        self.targetPanal = wx.Panel( self.mainNotebook, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
        targetPanalSizer = wx.BoxSizer( wx.VERTICAL )
        
        self.overallSizerTarget = wx.FlexGridSizer( 3, 1, 0, 0 )
        self.overallSizerTarget.SetFlexibleDirection( wx.BOTH )
        self.overallSizerTarget.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.targetSizer1 = wx.FlexGridSizer( 1, 2, 0, 0 )
        self.targetSizer1.SetFlexibleDirection( wx.BOTH )
        self.targetSizer1.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.targetSizer1Lists = wx.FlexGridSizer( 2, 2, 0, 0 )
        self.targetSizer1Lists.SetFlexibleDirection( wx.BOTH )
        self.targetSizer1Lists.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.targetSizer1Buttons = wx.FlexGridSizer( 4, 1, 0, 0 )
        self.targetSizer1Buttons.SetFlexibleDirection( wx.BOTH )
        self.targetSizer1Buttons.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.targetSizer1.Add( self.targetSizer1Lists, 0, wx.ALL, 3 )
        self.targetSizer1.Add( self.targetSizer1Buttons, 0, wx.ALL, 3 )
        
        self.allTargetsListText = wx.StaticText( self.targetPanal, wx.ID_ANY, u"All targets:", wx.DefaultPosition, (120,-1), wx.ALIGN_LEFT)
        self.allTargetsListText.Wrap( -1 )
        self.targetSizer1Lists.Add( self.allTargetsListText, 0, wx.ALL, 5 )
        
        self.activeTargetsListText = wx.StaticText( self.targetPanal, wx.ID_ANY, u"Active targets:", wx.DefaultPosition, (120,-1), wx.ALIGN_LEFT)
        self.activeTargetsListText.Wrap( -1 )
        self.targetSizer1Lists.Add( self.activeTargetsListText, 0, wx.ALL, 5 )
        
        self.allTargetsList=wx.ListBox(self.targetPanal, wx.ID_ANY, wx.DefaultPosition, wx.Size( 130,130 ), [], 0)
        self.targetSizer1Lists.Add( self.allTargetsList, 0, wx.ALL, 5 )
        
        self.activeTargetsList=wx.ListBox(self.targetPanal, wx.ID_ANY, wx.DefaultPosition, wx.Size( 130,130 ), [], 0)
        self.targetSizer1Lists.Add( self.activeTargetsList, 0, wx.ALL, 5 )
        
        self.newTargetButton = wx.Button( self.targetPanal, wx.ID_ANY, u"New target", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.targetSizer1Buttons.Add( self.newTargetButton, 0, wx.ALL, 5 )
        
        self.deleteTargetButton = wx.Button( self.targetPanal, wx.ID_ANY, u"Delete target", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.targetSizer1Buttons.Add( self.deleteTargetButton, 0, wx.ALL, 5 )
        
        self.saveTargetButton = wx.Button( self.targetPanal, wx.ID_ANY, u"Save target", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.targetSizer1Buttons.Add( self.saveTargetButton, 0, wx.ALL, 5 )
        
        self.saveAllTargetsButton = wx.Button( self.targetPanal, wx.ID_ANY, u"Save all targets", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.targetSizer1Buttons.Add( self.saveAllTargetsButton, 0, wx.ALL, 5 )
        
        self.targetActiveCheckBox = wx.CheckBox(self.targetPanal, -1, "Target active")
        self.targetSizer1Buttons.Add( self.targetActiveCheckBox, 0, wx.ALL, 5 )
               
        
        self.targetSizer2 = wx.FlexGridSizer( 2, 1, 0, 0 )
        self.targetSizer2.SetFlexibleDirection( wx.BOTH )
        self.targetSizer2.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.targetSizer2Name = wx.FlexGridSizer( 1, 3, 0, 0 )
        self.targetSizer2Name.SetFlexibleDirection( wx.BOTH )
        self.targetSizer2Name.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.targetSizer2ListsAndButtons = wx.FlexGridSizer( 4, 3, 0, 0 )
        self.targetSizer2ListsAndButtons.SetFlexibleDirection( wx.BOTH )
        self.targetSizer2ListsAndButtons.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.targetSizer2.Add( self.targetSizer2Name, 0, wx.ALL, 3 )
        self.targetSizer2.Add( self.targetSizer2ListsAndButtons, 0, wx.ALL, 3 )
        
        self.targetNameText = wx.StaticText( self.targetPanal, wx.ID_ANY, u"Target name:", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
        self.targetNameText.Wrap( -1 )
        self.targetSizer2Name.Add( self.targetNameText, 0, wx.ALL, 5 )
        
        self.targetNameControl=wx.TextCtrl( self.targetPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (100,-1),wx.TE_PROCESS_ENTER )
        self.targetSizer2Name.Add( self.targetNameControl, 0, wx.ALL, 5 )
        
        self.showTargetWavefrontButton = wx.Button( self.targetPanal, wx.ID_ANY, u"Show target wavefront", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.targetSizer2Name.Add( self.showTargetWavefrontButton, 0, wx.ALL, 5 )
        
        self.bfpTargetElementListText = wx.StaticText( self.targetPanal, wx.ID_ANY, u"BFP elemets:", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
        self.bfpTargetElementListText.Wrap( -1 )
        self.targetSizer2ListsAndButtons.Add( self.bfpTargetElementListText, 0, wx.ALL, 5 )
        
        self.fpTargetElementListText = wx.StaticText( self.targetPanal, wx.ID_ANY, u"FP elemets:", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
        self.fpTargetElementListText.Wrap( -1 )
        self.targetSizer2ListsAndButtons.Add( self.fpTargetElementListText, 0, wx.ALL, 5 )
        
        self.detectionTargetElementListText = wx.StaticText( self.targetPanal, wx.ID_ANY, u"Detection elemets:", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
        self.detectionTargetElementListText.Wrap( -1 )
        self.targetSizer2ListsAndButtons.Add( self.detectionTargetElementListText, 0, wx.ALL, 5 )
        
        self.bfpTargetElementList=wx.ListBox(self.targetPanal, wx.ID_ANY, wx.DefaultPosition, wx.Size( 130,136 ), [], 0)
        self.targetSizer2ListsAndButtons.Add( self.bfpTargetElementList, 0, wx.ALL, 5 )
        
        self.fpTargetElementList=wx.ListBox(self.targetPanal, wx.ID_ANY, wx.DefaultPosition, wx.Size( 130,136 ), [], 0)
        self.targetSizer2ListsAndButtons.Add( self.fpTargetElementList, 0, wx.ALL, 5 )
        
        self.detectionTargetElementList=wx.ListBox(self.targetPanal, wx.ID_ANY, wx.DefaultPosition, wx.Size( 130,136 ), [], 0)
        self.targetSizer2ListsAndButtons.Add( self.detectionTargetElementList, 0, wx.ALL, 5 )
        
        self.newBFPElementButton = wx.Button( self.targetPanal, wx.ID_ANY, u"New BFP element", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.targetSizer2ListsAndButtons.Add( self.newBFPElementButton, 0, wx.ALL, 5 )
        
        self.newFPElementButton = wx.Button( self.targetPanal, wx.ID_ANY, u"New FP element", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.targetSizer2ListsAndButtons.Add( self.newFPElementButton, 0, wx.ALL, 5 )
        
        self.newDetectionElementButton = wx.Button( self.targetPanal, wx.ID_ANY, u"New detection element", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.targetSizer2ListsAndButtons.Add( self.newDetectionElementButton, 0, wx.ALL, 5 )
        
        self.plotBFPAreaButton = wx.Button( self.targetPanal, wx.ID_ANY, u"Plot BFP area", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.targetSizer2ListsAndButtons.Add( self.plotBFPAreaButton, 0, wx.ALL, 5 )
        
        self.plotFPAreaButton = wx.Button( self.targetPanal, wx.ID_ANY, u"Plot FP area", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.targetSizer2ListsAndButtons.Add( self.plotFPAreaButton, 0, wx.ALL, 5 )
        
        self.plotDetectionAreaButton = wx.Button( self.targetPanal, wx.ID_ANY, u"Plot detection area", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.targetSizer2ListsAndButtons.Add( self.plotDetectionAreaButton, 0, wx.ALL, 5 )
        
        
        
        
        self.targetSizer3 = wx.FlexGridSizer( 1, 5, 0, 0 )
        self.targetSizer3.SetFlexibleDirection( wx.BOTH )
        self.targetSizer3.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.elmentNameText = wx.StaticText( self.targetPanal, wx.ID_ANY, u"Element name:", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
        self.elmentNameText.Wrap( -1 )
        self.targetSizer3.Add( self.elmentNameText, 0, wx.ALL, 5 )
        
        self.elmentNameControl=wx.TextCtrl( self.targetPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.targetSizer3.Add( self.elmentNameControl, 0, wx.ALL, 5 )
        
        self.elmentCameraText = wx.StaticText( self.targetPanal, wx.ID_ANY, u"Element camera:", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
        self.elmentCameraText.Wrap( -1 )
        self.targetSizer3.Add( self.elmentCameraText, 0, wx.ALL, 5 )
        
        self.elmentCameraControl=wx.TextCtrl( self.targetPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.elmentCameraControl.SetBackgroundColour('light grey')
        self.targetSizer3.Add( self.elmentCameraControl, 0, wx.ALL, 5 )
        
        self.deleteElementButton = wx.Button( self.targetPanal, wx.ID_ANY, u"Delete this element", wx.DefaultPosition, wx.DefaultSize, 0 )
        self.targetSizer3.Add( self.deleteElementButton, 0, wx.ALL, 5 )

        self.targetSizer4 = wx.FlexGridSizer( 2, 8, 0, 0 )
        self.targetSizer4.SetFlexibleDirection( wx.BOTH )
        self.targetSizer4.SetNonFlexibleGrowMode( wx.FLEX_GROWMODE_SPECIFIED )
        
        self.shapeText = wx.StaticText( self.targetPanal, wx.ID_ANY, u"Shape:", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
        self.shapeText.Wrap( -1 )
        self.targetSizer4.Add( self.shapeText, 0, wx.ALL, 5 )
        
        self.shapeControl=wx.TextCtrl( self.targetPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.targetSizer4.Add( self.shapeControl, 0, wx.ALL, 5 )
        
        self.posXText = wx.StaticText( self.targetPanal, wx.ID_ANY, u"Pos X:", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
        self.posXText.Wrap( -1 )
        self.targetSizer4.Add( self.posXText, 0, wx.ALL, 5 )
        
        self.posXControl=wx.TextCtrl( self.targetPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.targetSizer4.Add( self.posXControl, 0, wx.ALL, 5 )
        
        self.posYText = wx.StaticText( self.targetPanal, wx.ID_ANY, u"Pos Y:", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
        self.posYText.Wrap( -1 )
        self.targetSizer4.Add( self.posYText, 0, wx.ALL, 5 )
        
        self.posYControl=wx.TextCtrl( self.targetPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.targetSizer4.Add( self.posYControl, 0, wx.ALL, 5 )
        
        self.weightText = wx.StaticText( self.targetPanal, wx.ID_ANY, u"Weight:", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
        self.weightText.Wrap( -1 )
        self.targetSizer4.Add( self.weightText, 0, wx.ALL, 5 )
        
        self.weightControl=wx.TextCtrl( self.targetPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.targetSizer4.Add( self.weightControl, 0, wx.ALL, 5 )
        
        self.dim1Text = wx.StaticText( self.targetPanal, wx.ID_ANY, u"Dim 1:", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
        self.dim1Text.Wrap( -1 )
        self.targetSizer4.Add( self.dim1Text, 0, wx.ALL, 5 )
        
        self.dim1Control=wx.TextCtrl( self.targetPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.targetSizer4.Add( self.dim1Control, 0, wx.ALL, 5 )
        
        self.dim2Text = wx.StaticText( self.targetPanal, wx.ID_ANY, u"Dim 2:", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
        self.dim2Text.Wrap( -1 )
        self.targetSizer4.Add( self.dim2Text, 0, wx.ALL, 5 )
        
        self.dim2Control=wx.TextCtrl( self.targetPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.targetSizer4.Add( self.dim2Control, 0, wx.ALL, 5 )
        
        self.dim3Text = wx.StaticText( self.targetPanal, wx.ID_ANY, u"Dim 3:", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
        self.dim3Text.Wrap( -1 )
        self.targetSizer4.Add( self.dim3Text, 0, wx.ALL, 5 )
        
        self.dim3Control=wx.TextCtrl( self.targetPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.targetSizer4.Add( self.dim3Control, 0, wx.ALL, 5 )
        
        self.dim4Text = wx.StaticText( self.targetPanal, wx.ID_ANY, u"Dim 4:", wx.DefaultPosition, (-1,-1), wx.ALIGN_LEFT)
        self.dim4Text.Wrap( -1 )
        self.targetSizer4.Add( self.dim4Text, 0, wx.ALL, 5 )
        
        self.dim4Control=wx.TextCtrl( self.targetPanal, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, (60,-1),wx.TE_PROCESS_ENTER )
        self.targetSizer4.Add( self.dim4Control, 0, wx.ALL, 5 )
        
        self.overallSizerTarget.Add( self.targetSizer1, 0, wx.ALL, 3 )
        self.overallSizerTarget.Add( self.targetSizer2, 0, wx.ALL, 3 )
        self.overallSizerTarget.Add( self.targetSizer3, 0, wx.ALL, 3 )
        self.overallSizerTarget.Add( self.targetSizer4, 0, wx.ALL, 3 )
        
                
        targetPanalSizer.Add( self.overallSizerTarget, 1, wx.EXPAND, 5 )                   
        self.targetPanal.SetSizer( targetPanalSizer )
        self.targetPanal.Layout()
        targetPanalSizer.Fit( self.targetPanal )
        
        self.mainNotebook.AddPage( self.targetPanal, u"Targets", False )
        
        
        
        #### final settings
 
        self.mainSizer.Add( self.mainNotebook, 1, wx.EXPAND |wx.ALL, 5 )
        
        self.SetSizer( self.mainSizer )
        self.Layout()
        
        self.Centre( wx.BOTH )
        
        self.mainSizer.Fit(self) 
        
        self.refreshDialogs()
        
        ### binding
        
        self.startButton.Bind( wx.EVT_BUTTON, self.startOptimization )
        self.stopButton.Bind( wx.EVT_BUTTON, self.stopOptimization )
        self.nameControl.Bind( wx.EVT_KILL_FOCUS, self.setName )
        self.nameControl.Bind( wx.EVT_TEXT_ENTER, self.setName )
        self.testModeCheckBox.Bind( wx.EVT_CHECKBOX, self.setTestMode )
        
        self.superPixelSizeControl.Bind( wx.EVT_KILL_FOCUS, self.setSuperPixelSize )
        self.superPixelSizeControl.Bind( wx.EVT_TEXT_ENTER, self.setSuperPixelSize )
        self.phaseStepsControl.Bind( wx.EVT_KILL_FOCUS, self.setPhaseSteps )
        self.phaseStepsControl.Bind( wx.EVT_TEXT_ENTER, self.setPhaseSteps )
        self.waitSLMTimeControl.Bind( wx.EVT_KILL_FOCUS, self.setWaitSLMTime )
        self.waitSLMTimeControl.Bind( wx.EVT_TEXT_ENTER, self.setWaitSLMTime )
        self.wavelengthControl.Bind( wx.EVT_KILL_FOCUS, self.setWavelength )
        self.wavelengthControl.Bind( wx.EVT_TEXT_ENTER, self.setWavelength )
        self.corrWavelengthControl.Bind( wx.EVT_KILL_FOCUS, self.setCorrWavelength )
        self.corrWavelengthControl.Bind( wx.EVT_TEXT_ENTER, self.setCorrWavelength )
        self.proccesedPixelInfoStepsControl.Bind( wx.EVT_KILL_FOCUS, self.setProccesedPixelInfoSteps )
        self.proccesedPixelInfoStepsControl.Bind( wx.EVT_TEXT_ENTER, self.setProccesedPixelInfoSteps )
        
        self.storeTargetsCheckBox.Bind( wx.EVT_CHECKBOX, self.setStoreTargets )
        self.storeBFPCameraDataCheckBox.Bind( wx.EVT_CHECKBOX, self.setStoreBFPCameraData )
        self.storeFPCameraDataCheckBox.Bind( wx.EVT_CHECKBOX, self.setStoreFPCameraData )
        self.storeDetectionCameraDataCheckBox.Bind( wx.EVT_CHECKBOX, self.setStoreDetectionCameraData )
        
        
        self.allTargetsList.Bind( wx.EVT_LISTBOX, self.setActualTargetByAllTargetsList )
        self.activeTargetsList.Bind( wx.EVT_LISTBOX, self.setActualTargetByActiveTargetsList )
        self.newTargetButton.Bind( wx.EVT_BUTTON, self.showNewTargetNameBox )
        self.deleteTargetButton.Bind( wx.EVT_BUTTON, self.showDeleteTargetBox )
        self.saveTargetButton.Bind( wx.EVT_BUTTON, self.saveTarget )
        self.saveAllTargetsButton.Bind( wx.EVT_BUTTON, self.saveAllTargets )
        self.targetActiveCheckBox.Bind( wx.EVT_CHECKBOX, self.setTargetActive )
        
        self.targetNameControl.Bind( wx.EVT_KILL_FOCUS, self.setTargeName )
        self.targetNameControl.Bind( wx.EVT_TEXT_ENTER, self.setTargeName )
        self.showTargetWavefrontButton.Bind( wx.EVT_BUTTON, self.showTargetWavefront )
        self.bfpTargetElementList.Bind( wx.EVT_LISTBOX, self.setActualTargetElementByBFPTargetElementList )
        self.fpTargetElementList.Bind( wx.EVT_LISTBOX, self.setActualTargetElementByFPTargetElementList )
        self.detectionTargetElementList.Bind( wx.EVT_LISTBOX, self.setActualTargetElementByDetectionTargetElementList )
        self.newBFPElementButton.Bind( wx.EVT_BUTTON, self.showNewBFPElementDataDialog )
        self.newFPElementButton.Bind( wx.EVT_BUTTON, self.showNewFPElementDataDialog )
        self.newDetectionElementButton.Bind( wx.EVT_BUTTON, self.showNewDetectionElementDataDialog )
        self.plotBFPAreaButton.Bind( wx.EVT_BUTTON, self.plotBFPArea )
        self.plotFPAreaButton.Bind( wx.EVT_BUTTON, self.plotFPArea )
        self.plotDetectionAreaButton.Bind( wx.EVT_BUTTON, self.plotDetectionArea )
        
        self.elmentNameControl.Bind( wx.EVT_KILL_FOCUS, self.setElementName )
        self.elmentNameControl.Bind( wx.EVT_TEXT_ENTER, self.setElementName )
        self.deleteElementButton.Bind( wx.EVT_BUTTON, self.deleteElement )
        
        self.shapeControl.Bind( wx.EVT_KILL_FOCUS, self.changeElement )
        self.shapeControl.Bind( wx.EVT_TEXT_ENTER, self.changeElement )
        self.posXControl.Bind( wx.EVT_KILL_FOCUS, self.changeElement )
        self.posXControl.Bind( wx.EVT_TEXT_ENTER, self.changeElement )
        self.posYControl.Bind( wx.EVT_KILL_FOCUS, self.changeElement )
        self.posYControl.Bind( wx.EVT_TEXT_ENTER, self.changeElement )
        self.weightControl.Bind( wx.EVT_KILL_FOCUS, self.changeElement )
        self.weightControl.Bind( wx.EVT_TEXT_ENTER, self.changeElement )
        self.dim1Control.Bind( wx.EVT_KILL_FOCUS, self.changeElement )
        self.dim1Control.Bind( wx.EVT_TEXT_ENTER, self.changeElement )
        self.dim2Control.Bind( wx.EVT_KILL_FOCUS, self.changeElement )
        self.dim2Control.Bind( wx.EVT_TEXT_ENTER, self.changeElement )
        self.dim3Control.Bind( wx.EVT_KILL_FOCUS, self.changeElement )
        self.dim3Control.Bind( wx.EVT_TEXT_ENTER, self.changeElement )
        self.dim4Control.Bind( wx.EVT_KILL_FOCUS, self.changeElement )
        self.dim4Control.Bind( wx.EVT_TEXT_ENTER, self.changeElement )
        
        
    def __del__( self ):
        pass
    
    def refreshDialogs(self):
        self.askNewTargetNameBox=MyTextEntryDialog(None,"New target","Enter target name:")
        self.askNewTargetNameBox.Bind(wx.EVT_BUTTON, self.newTarget, id=wx.ID_OK)
        self.askDeleteTargetBox=MyQuestionDialog(None,"Delete target","Are you sure you wont to delete this target?")
        self.askDeleteTargetBox.Bind(wx.EVT_BUTTON, self.deleteTarget, id=wx.ID_OK)
        self.askNewBFPElementDataDialog=MyNewTargetElementDialog(None, "New BFP element","Element name:", 'Shape:', [ u"circle",  u"ring", u"data"], 'PosX:', 'PosY:', 'Dim1:', 'Dim2:', 'Dim3:', 'Dim4:', 'Weight:')
        self.askNewBFPElementDataDialog.Bind(wx.EVT_BUTTON,  self.newTargetBFPElement, id=wx.ID_OK)
        self.askNewFPElementDataDialog=MyNewTargetElementDialog(None, "New FP element","Element name:", 'Shape:', [ u"circle", u"ring", u"data"], 'PosX:', 'PosY:', 'Dim1:', 'Dim2:', 'Dim3:', 'Dim4:', 'Weight:')
        self.askNewFPElementDataDialog.Bind(wx.EVT_BUTTON,  self.newTargetFPElement, id=wx.ID_OK)
        self.askNewDetectionElementDataDialog=MyNewTargetElementDialog(None, "New detection element","Element name:", 'Shape:', [ u"circle", u"ring", u"data"], 'PosX:', 'PosY:', 'Dim1:', 'Dim2:', 'Dim3:', 'Dim4:', 'Weight:')
        self.askNewDetectionElementDataDialog.Bind(wx.EVT_BUTTON,  self.newTargetDetectionElement, id=wx.ID_OK)
        
    
    # Virtual event handlers, overide them in your derived class
    
    def startOptimization( self, event ):
        event.Skip()
        
    def stopOptimization( self, event ):
        event.Skip()
        
    def setName(self, event ):
        event.Skip()
    
    def setTestMode( self, event ):
        event.Skip()
        
    def setSuperPixelSize( self, event ):
        event.Skip()
    
    def setPhaseSteps( self, event ):
        event.Skip()
    
    def setWaitSLMTime( self, event ):
        event.Skip()
        
    def setWavelength( self, event ):
        event.Skip()
        
    def setCorrWavelength( self, event ):
        event.Skip()
    
    def setProccesedPixelInfoSteps( self, event ):
        event.Skip()
        
    def setStoreTargets( self, event ):
        event.Skip()
        
    def setStoreBFPCameraData( self, event ):
        event.Skip()
                   
    def setStoreFPCameraData( self, event ):
        event.Skip()
                   
    def setStoreDetectionCameraData( self, event ):
        event.Skip()
        
    def setActualTargetByAllTargetsList( self, event ):
        event.Skip()
        
    def setActualTargetByActiveTargetsList( self, event ):
        event.Skip()
    
    def newTarget( self, event ):
        event.Skip()
    
    def showNewTargetNameBox( self, event ):
        event.Skip()
        
    def deleteTarget( self, event ):
        event.Skip() 
    
    def showDeleteTargetBox( self, event ):
        event.Skip() 
            
    def saveTarget( self, event ):
        event.Skip() 
        
    def saveAllTargets( self, event ):
        event.Skip()
    
    def setTargetActive( self, event ):
        event.Skip() 
    
    def setTargeName( self, event ):
        event.Skip()
        
    def showTargetWavefront( self, event ):
        event.Skip()
        
    def setActualTargetElementByBFPTargetElementList( self, event ):
        event.Skip() 
        
    def setActualTargetElementByFPTargetElementList( self, event ):
        event.Skip() 
        
    def setActualTargetElementByDetectionTargetElementList( self, event ):
        event.Skip()
    
    def showNewBFPElementDataDialog( self, event ):
        event.Skip() 
    
    def newTargetBFPElement( self, event ):
        event.Skip() 
        
    def newTargetFPElement( self, event ):
        event.Skip()
        
    def showNewFPElementDataDialog( self, event ):
        event.Skip() 
        
    def newTargetDetectionElement( self, event ):
        event.Skip()
        
    def showNewDetectionElementDataDialog( self, event ):
        event.Skip()  
    
    def plotBFPArea( self, event ):
        event.Skip() 
        
    def plotFPArea( self, event ):
        event.Skip() 
        
    def plotDetectionArea( self, event ):
        event.Skip()   
     
    def setElementName( self, event ):
        event.Skip()   
        
    def deleteElement( self, event ):
        event.Skip()   
    
    def changeElement( self, event ):
        event.Skip()  
