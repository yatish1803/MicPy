#!/usr/bin/env python
# -*- coding: iso-8859-1 -*-

from MicroscopyPython.FormBuilder._NIDAQmxPositioner import _TrapControl, \
	_Settings, _Tools
#import wx
import wx.lib.newevent
#import wx.lib.scrolledpanel as scrolled
import copy
import MicroscopyPython as M
import numpy as N
import os
from MicroscopyPython.MultiPositioners.NIDAQmxPositioner import Trap

(UpdateGuiEvent, EVT_UPDATE_GUI) = wx.lib.newevent.NewEvent()

def setPositionerKeyTable(window, controlWindow):
	"""Set the hotkeys for positioner movement.
	
	This function will set hotkeys for the wx.Frame window. The
	hotkeys are defined in Definitions.Positioners.keyMapping. It is
	possible to set the same hotkeys for different windows so
	that the positioner can be controlled even if the focus is not on
	the positionerControlWindow."""
	keyTable = []
	keyMapping = {'right' : wx.WXK_NUMPAD6,
			'left' : wx.WXK_NUMPAD4,
			'front' : wx.WXK_NUMPAD8,
			'back' : wx.WXK_NUMPAD2}
	for movement, ID in controlWindow.movementIds.items():
		keyTable.append((wx.ACCEL_NORMAL, keyMapping[movement], ID))
		func = lambda evt, movement = movement : \
			controlWindow.step(movement, evt)
		window.Bind(wx.EVT_MENU, func, id = ID)
	
	wxKeyTable = wx.AcceleratorTable(keyTable)
	window.SetAcceleratorTable(wxKeyTable)
	

class TrapControl(_TrapControl):
	def __init__(self, positioner, maxHeight = 500):
		"""Window to control a NIDAQmxPositioner which can control an arbitrary number
		of single positioners on an arbitrary number of NIDAQ cards and simultaneously
		handle an arbitrary number of arbitrary shaped traps.
		
		@param positioner: NIDAQmxPositioner
		@type positioner: NIDAQmxPositioner
		
		@param maxHeight: maximum Height of panel displaying the current traps. If
						this value is exceeded (there are too much traps)
						scrollbars appear.
		@type maxHeight: int."""
		
		self.positioner = positioner
		self.positioner.trapControlWindow = self
		
		self.maxHeight = maxHeight
		
		wx.Frame.__init__(self, style = wx.DEFAULT_FRAME_STYLE|wx.TAB_TRAVERSAL, \
			parent = M.getShell(), title = u"NIDAQmxPositioner - Trap control")
		self.Bind(EVT_UPDATE_GUI, self.OnUpdate)
		
		self.trapSets = [[]]
		# 10 trap sets should be enough. If not, just increase this number here.
		for i in range(10 - 1):
			self.trapSets.append([])
		
		# Some dictionaries and lists
		
		self.trapChoices = [u"Point trap", u"Line trap", u"Sine trap", u"Circ trap", u"Meander trap"]
		self.positionerChoices = []
		self.trapDict = { \
			'pointTrap' : u"Point trap", \
			'lineTrap' : u"Line trap", \
			'sineTrap' : u"Sine trap", \
			'circTrap' : u"Circ trap", 
			'meanderTrap' : u"Meander trap"}
		self.positionerDict = {}
		for dev, i in zip(self.positioner.settings.guiLabels, \
			range(len(self.positioner.settings.guiLabels))):
			for pos, j in zip(dev, range(len(dev))):
				self.positionerDict[(i, j)] = pos
				self.positionerChoices.append(pos)
		
		self.pointTrapList = ['Center', 'StayTime', 'LaserPower', \
			'LaserPowerShape', 'Repeats']
		self.lineTrapList = ['Center', 'Length', 'Frequency', 'Phi', 'LaserPower', \
			'LaserPowerShape', 'LaserPowerWidth', 'Repeats', 'StayTime', 'dx']
		self.sineTrapList = ['Center', 'Length', 'Frequency', 'Phi', 'LaserPower', \
			'LaserPowerShape', 'LaserPowerWidth', 'Repeats', 'StayTime', 'dx']
		self.circTrapList = ['Center', 'Dx', 'Dy', 'Frequency', \
			'LaserPower', 'LaserPowerShape', 'LaserPowerWidth', 'Repeats', \
			'StayTime', 'dx']
		self.meanderTrapList = ['Center', 'Dx', 'Dy', 'dx', 'dy', \
			'Frequency', 'Phi', 'LaserPower', 'LaserPowerShape', \
			'LaserPowerWidth', 'Repeats', 'StayTime']
		self.unitsDict = {
			'Center' : u"µm",
			'StayTime' : u"µs",
			'LaserPower' : 'mW',
			'LaserPowerShape' : '',
			'LaserPowerWidth' :u"µm",
			'Length' : u"µm",
			'Frequency' : 'Hz',
			'Dx' : u"µm",
			'Dy' : u"µm",
			'dx' : u"µm",
			'dy' : u"µm",
			'Repeats' : '',
			'Phi' : u"°"}
			
		self.staticTextDict = { \
			'pointTrap' : self.pointTrapList,
			'lineTrap' : self.lineTrapList,
			'sineTrap' : self.sineTrapList,
			'circTrap' : self.circTrapList,
			'meanderTrap' : self.meanderTrapList}
		
		self.oldNotebook = 0
		self.liveTrap = None
		self.started = False
		self.liveUpdate = False
		self.liveUpdateScope = False
		
		self.liveTraps = (N.ones(len(self.trapSets), dtype = N.int) * -1).tolist()
		self.multiplexingModes = N.repeat(True, len(self.trapSets)).tolist()
		
		self._buildSettingsWindow()
		self._buildWindow()
		self.showSettingsCheckBox.SetValue(True)
		
		self.toolsWindow = ToolsWindow(M.getShell(), self)
		
		self.movementIds = {
			'right' : wx.NewId(),
			'left' : wx.NewId(),
			'front' : wx.NewId(),
			'back' : wx.NewId()}
		
		
		self.positioner.directions = {'right' : (0, -1, 0), \
									'left' : (0, 1, 0), \
									'front' : (1, 0, 0), \
									'back' : (-1 ,0 ,0)}
		setPositionerKeyTable(self, self)		
		
		if self.positioner.cameraManager:
			self.positioner.activateSelectTrapByCtrlLeftDown()
			setPositionerKeyTable(self.positioner.cameraManager.cameraWindow, self)
			#self.positioner.changeTrapByMouseWheel()

	def step(self, movement, evt):
		"""Event handler for key events.
		
		This method is called when one of the special keys
		in keyMapping is pressed. The
		function setPositionerKeyTable makes sure that the correct
		movement is passed."""

		direction = N.array(self.positioner.directions[movement])
		displacement = self.stepSize * direction
		
		currentPos = N.array(self.positioner.traps[self.positioner.activeTrap][0].parameters['Center'])
		kwargs = {'Center' : (currentPos + displacement).tolist()}
		self.positioner.changeTrap(**kwargs)
		self._updateTraps()
		
					
	def _buildSettingsWindow(self):
		self.settingsWindow = SettingsWindow(M.getShell(), self)
		sW = self.settingsWindow
		nDevices = len(self.positioner.settings.guiLabels)
		
		sW.sampleRatesTextCtrls = []
		sW.numberOfSamplesTextCtrls = []
		sW.numberOfSamplesRadioBtns = []
		
		sW.parametersTextCtrlsDict = { \
			'x' : sW.textCtrl_x,
			'y' : sW.textCtrl_y,
			'z' : sW.textCtrl_z,
			'LaserPower' : sW.textCtrl_I,
			'LaserPowerWidth' : sW.textCtrl_dI,
			'StayTime' : sW.textCtrl_stayTime,
			'Frequency' : sW.textCtrl_Frequency,
			'Phi' : sW.textCtrl_Phi,
			'Dx' : sW.textCtrl_Dx,
			'Length' : sW.textCtrl_Length,
			'Dy' : sW.textCtrl_Dy,
			'dx' : sW.textCtrl_dx,
			'dy' : sW.textCtrl_dy,
			'Repeats' : sW.textCtrl_Repeats}
		
		sampleRatesSizer = wx.FlexGridSizer(nDevices, 3, 0, 0)
		numberOfSamplesSizer = wx.FlexGridSizer(nDevices, 3, 0, 0)
		
		sampleRatesSizer.SetFlexibleDirection(wx.BOTH)
		numberOfSamplesSizer.SetFlexibleDirection(wx.BOTH)
		sampleRatesSizer.SetNonFlexibleGrowMode(wx.FLEX_GROWMODE_SPECIFIED)
		numberOfSamplesSizer.SetNonFlexibleGrowMode(wx.FLEX_GROWMODE_SPECIFIED)
		
		for _ in range(nDevices):
			sampleRatesDeviceStaticText = wx.StaticText(sW.m_panel7, wx.ID_ANY, \
				u"Device " + str(self.positioner.settings.devices[_]), \
				wx.DefaultPosition, wx.DefaultSize, 0)
			sampleRatesDeviceStaticText.Wrap(-1)
			sampleRatesTextCtrl = wx.TextCtrl(sW.m_panel7, wx.ID_ANY, \
				u"" + str(self.positioner.sampleRates[_] / 1000), wx.DefaultPosition, \
				wx.Size(60, -1), wx.TE_PROCESS_ENTER|wx.TE_RIGHT)
			sampleRatesUnitStaticText = wx.StaticText(sW.m_panel7, wx.ID_ANY, \
				u"kHz", wx.DefaultPosition, wx.DefaultSize, 0)
			sampleRatesUnitStaticText.Wrap(-1)
			
			sampleRatesSizer.AddMany([
				(sampleRatesDeviceStaticText, 0, wx.RIGHT|wx.TOP|wx.ALIGN_CENTER_VERTICAL, 5),
				(sampleRatesTextCtrl, 0, wx.LEFT|wx.RIGHT|wx.TOP, 5 ),
				(sampleRatesUnitStaticText, 0, \
					wx.ALIGN_CENTER_VERTICAL|wx.TOP|wx.RIGHT, 5)])
			
			numberOfSamplesDeviceStaticText = wx.StaticText(sW.m_panel7, wx.ID_ANY, \
				u"Device " + str(self.positioner.settings.devices[_]), \
				wx.DefaultPosition, wx.DefaultSize, 0)
			numberOfSamplesDeviceStaticText.Wrap(-1)
			numberOfSamplesTextCtrl = wx.TextCtrl(sW.m_panel7, wx.ID_ANY, \
				u"" + str(self.positioner.numberOfSamples[_]), wx.DefaultPosition, \
				wx.Size(60, -1), wx.TE_RIGHT)
			numberOfSamplesRadioBtn = wx.RadioButton(sW.m_panel7, wx.ID_ANY, \
				wx.EmptyString, wx.DefaultPosition, wx.DefaultSize, 0)
			
			numberOfSamplesSizer.AddMany([ \
				(numberOfSamplesDeviceStaticText, 0, wx.ALIGN_CENTER_VERTICAL|wx.TOP|wx.RIGHT, 5),
				(numberOfSamplesTextCtrl, 0, wx.LEFT|wx.TOP|wx.RIGHT, 5),
				(numberOfSamplesRadioBtn, 0, wx.ALIGN_CENTER_VERTICAL|wx.TOP|wx.LEFT, 5)])
			
			sW.sampleRatesTextCtrls.append(sampleRatesTextCtrl)
			sW.numberOfSamplesTextCtrls.append(numberOfSamplesTextCtrl)	
			sW.numberOfSamplesRadioBtns.append(numberOfSamplesRadioBtn)
			
			sampleRatesTextCtrl.Bind( wx.EVT_TEXT_ENTER, sW.onSampleRatesTextEnter )
		
		sW.numberOfSamplesRadioBtns[0].SetValue(True)
		
		sW.sbSizer10.Add(sampleRatesSizer, 1, wx.EXPAND, 5)
		sW.sbSizer11.Add(numberOfSamplesSizer, 1, wx.EXPAND, 5)
		
		self.showSettingsWindow()
		sW.Fit()
		sW.bSizer88.Layout()
		
	
	def showSettingsWindow(self, show = True):
		self.settingsWindow.Show(show)
		
	def showToolsWindow(self, show = True):
		self.toolsWindow.Show(show)

	def _buildWindow(self):
		""" Intended to be used on startup by __init__ and thru self.rebuildWindow()
			only! """
		self._setPanels = []
		self._scrolledPanels = []
		self._setSizers = []
		#self._addByRadioButtons = []
		self._addByClickButtons = []
		self._trapMultiplexingRadioButtons = []
		self._timeMultiplexingRadioButtons = []
		
		self._liveTrapButtons = []
		self._deleteButtons = []
		self._upButtons = []
		self._downButtons = []
		self._trapTypeDropDownMenus = []
		self._positionerDropDownMenus = []
		self._trapParameterTexts = []
			
		for i in range(len(self.trapSets)):
			self._liveTrapButtons.append([])
			self._deleteButtons.append([])
			self._upButtons.append([])
			self._downButtons.append([])
			self._trapTypeDropDownMenus.append([])
			self._positionerDropDownMenus.append([])
			self._trapParameterTexts.append([])
		
		self.frameSizer = wx.BoxSizer(wx.VERTICAL)	# 3
		self.mainSizer = wx.BoxSizer(wx.VERTICAL)	# 28
		
	## Top row with start button
		
		topPanel = wx.Panel(self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, \
			wx.TAB_TRAVERSAL)
		topSizerMain = wx.BoxSizer(wx.VERTICAL)	# 75
		topSizer1 = wx.BoxSizer(wx.HORIZONTAL)	# 17
		topSizer2 = wx.BoxSizer(wx.HORIZONTAL)	# 81
		
		startStopButtonSizer = wx.BoxSizer(wx.HORIZONTAL)	# 25
		updateButtonSizer = wx.BoxSizer(wx.HORIZONTAL)	# 82
		liveUpdateSizer = wx.BoxSizer(wx.HORIZONTAL)	# 83
		updateScopeButtonSizer = wx.BoxSizer(wx.HORIZONTAL)
		liveUpdateScopeSizer = wx.BoxSizer(wx.HORIZONTAL)
		showTrapMarkersSizer = wx.BoxSizer(wx.HORIZONTAL)	# 27
		showOutputWindowsSizer = wx.BoxSizer(wx.HORIZONTAL)	# 26
		showSettingsSizer = wx.BoxSizer(wx.HORIZONTAL)	# 23
		showToolsSizer = wx.BoxSizer(wx.HORIZONTAL)	
		
		self.startStopButton = wx.ToggleButton(topPanel, wx.ID_ANY, u"Start", \
			wx.DefaultPosition, wx.Size(60, -1), 0)
		self.updateButton = wx.Button(topPanel, wx.ID_ANY, u"Update", \
			wx.DefaultPosition, wx.Size(60, -1), 0 )
		self.liveUpdateCheckBox = wx.CheckBox(topPanel, wx.ID_ANY, \
			u"Live update", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.updateScopeButton = wx.Button(topPanel, wx.ID_ANY, u"Update scope", \
			wx.DefaultPosition, wx.Size(90, -1), 0 )
		self.liveUpdateScopeCheckBox = wx.CheckBox(topPanel, wx.ID_ANY, \
			u"Live update scope", wx.DefaultPosition, wx.DefaultSize, 0 )
		self.showTrapMarkersCheckBox = wx.CheckBox(topPanel, wx.ID_ANY, \
			u"Show trap markers", wx.DefaultPosition, wx.DefaultSize, 0)
		self.showOutputWindowsCheckBox = wx.CheckBox(topPanel, wx.ID_ANY, \
			u"Show output windows", wx.DefaultPosition, wx.DefaultSize, 0)
		self.showSettingsCheckBox = wx.CheckBox(topPanel, wx.ID_ANY, \
			u"Show settings", wx.DefaultPosition, wx.DefaultSize, 0)
		self.showToolsCheckBox = wx.CheckBox(topPanel, wx.ID_ANY, \
			u"Show tools", wx.DefaultPosition, wx.DefaultSize, 0)
		
		self.startStopButton.Bind(wx.EVT_TOGGLEBUTTON, self.onStartStopButton)
		self.updateButton.Bind(wx.EVT_BUTTON, self.onUpdateButton)
		self.liveUpdateCheckBox.Bind(wx.EVT_CHECKBOX, self.onLiveUpdateCheckBox)
		self.updateScopeButton.Bind(wx.EVT_BUTTON, self.onUpdateScopeButton)
		self.liveUpdateScopeCheckBox.Bind(wx.EVT_CHECKBOX, self.onLiveUpdateScopeCheckBox)
		self.showTrapMarkersCheckBox.Bind(wx.EVT_CHECKBOX, self.onShowTrapMarkersCheckBox)
		self.showOutputWindowsCheckBox.Bind(wx.EVT_CHECKBOX, self.onShowOutputWindowsCheckBox)
		self.showSettingsCheckBox.Bind(wx.EVT_CHECKBOX, self.onShowSettingsCheckBox)
		self.showToolsCheckBox.Bind(wx.EVT_CHECKBOX, self.onShowToolsCheckBox)
		
		startStopButtonSizer.Add(self.startStopButton, 0, wx.ALL, 5)
		updateButtonSizer.Add(self.updateButton, 0, wx.ALL, 5 )
		liveUpdateSizer.Add(self.liveUpdateCheckBox, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5)
		updateScopeButtonSizer.Add(self.updateScopeButton, 0, wx.ALL, 5 )
		liveUpdateScopeSizer.Add(self.liveUpdateScopeCheckBox, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5)
		showTrapMarkersSizer.Add(self.showTrapMarkersCheckBox, 1, wx.ALL, 5)
		showOutputWindowsSizer.Add(self.showOutputWindowsCheckBox, 1, wx.ALL, 5)
		showSettingsSizer.Add(self.showSettingsCheckBox, 1, wx.ALL, 5)
		showToolsSizer.Add(self.showToolsCheckBox, 1, wx.ALL, 5)
		
		topSizer1.AddMany([ \
			(startStopButtonSizer, 0, wx.EXPAND, 5), \
			(updateButtonSizer, 0, wx.EXPAND, 5), \
			(liveUpdateSizer, 0, wx.EXPAND, 5), \
			(updateScopeButtonSizer, 0, wx.EXPAND, 5), \
			(liveUpdateScopeSizer, 0, wx.EXPAND, 5)])
		topSizer2.AddMany([ \
			(showTrapMarkersSizer, 0, wx.EXPAND, 5), \
			(showOutputWindowsSizer, 0, wx.EXPAND, 5), \
			(showSettingsSizer, 0, wx.EXPAND, 5), \
			(showToolsSizer, 0, wx.EXPAND, 5)])
		
		topSizerMain.AddMany([ \
			(topSizer1, 0, 0, 5), \
			(topSizer2, 0, 0, 5)])
			
		topPanel.SetSizer(topSizerMain)
		topPanel.Layout()
		topSizerMain.Fit(topPanel)	
		self.mainSizer.Add(topPanel, 1, wx.EXPAND, 5)
		
	## Main part
		
		bottomSizer = wx.BoxSizer(wx.VERTICAL)	# 24
		
		## Notebook for different trap sets
		
		self.setNotebook = wx.Notebook(self, wx.ID_ANY, wx.DefaultPosition, \
				wx.DefaultSize, 0)
		
		for tset in range(len(self.trapSets)):
			setPanel = wx.Panel(self.setNotebook, wx.ID_ANY, wx.DefaultPosition, \
				(-1,100), wx.TAB_TRAVERSAL)
			self._setPanels.append(setPanel)
			
			setSizer = wx.BoxSizer(wx.VERTICAL)		# 32
			self._setSizers.append(setSizer)
			
			## Top row for multiplexing mode
				
			multiplexingModeSizer = wx.BoxSizer(wx.HORIZONTAL)	# 33
			timeMultiplexingSizer = wx.BoxSizer(wx.VERTICAL)	# 37
			trapMultiplexingSizer = wx.BoxSizer(wx.VERTICAL)	# 39
			
			timeMultiplexingRadioButton = wx.RadioButton(setPanel, wx.ID_ANY, \
				u"Time multiplexing", wx.DefaultPosition, wx.DefaultSize, wx.RB_GROUP)
			trapMultiplexingRadioButton = wx.RadioButton(setPanel, wx.ID_ANY, \
				u"Trap multiplexing", wx.DefaultPosition, wx.DefaultSize, 0)
			
			self._trapMultiplexingRadioButtons.append(trapMultiplexingRadioButton)
			self._timeMultiplexingRadioButtons.append(timeMultiplexingRadioButton)
			trapMultiplexingRadioButton.SetValue(self.multiplexingModes[tset])
			
			trapMultiplexingRadioButton.Bind(wx.EVT_RADIOBUTTON, \
				self.onMultiplexingMode)
			timeMultiplexingRadioButton.Bind(wx.EVT_RADIOBUTTON, \
				self.onMultiplexingMode)
			
			timeMultiplexingSizer.Add(timeMultiplexingRadioButton, 0, wx.ALL, 5)
			trapMultiplexingSizer.Add(trapMultiplexingRadioButton, 0, wx.ALL, 5)
			
			multiplexingModeSizer.AddMany([ \
				(timeMultiplexingSizer, 0, 0, 5), \
				(trapMultiplexingSizer, 0, 0, 5)])
			setSizer.Add(multiplexingModeSizer, 0, wx.SHAPED, 5)
			
			## List all traps in current trap tset
			
			## the scrolled panel is bitchy diva and needs carefull size settings...
	
			heightDict = {'pointTrap' : 87, 'lineTrap' : 152, 'sineTrap' : 152, \
				'circTrap' : 160, 'meanderTrap' : 176}
			height = 20	# height of horizontal scrollbar that can't be hidden
			maxHeight = self.maxHeight
			
			if self.trapSets[tset]:		# if there are any traps in the tset
				for trap in self.trapSets[tset]:
					height += heightDict[trap[0]._type]
			
			if height > maxHeight:
				minHeight = maxHeight
			else:
				minHeight = height
				
			m_scrolledWindow2 = wx.ScrolledWindow(setPanel, wx.ID_ANY, \
				wx.DefaultPosition, wx.Size(-1, -1), wx.ALWAYS_SHOW_SB|wx.VSCROLL)
			self._scrolledPanels.append(m_scrolledWindow2)
			m_scrolledWindow2.SetScrollRate(5, 10)
			m_scrolledWindow2.SetMinSize(wx.Size(510, minHeight))
			m_scrolledWindow2.SetMaxSize(wx.Size(-1, maxHeight))
			trapSetSizer = wx.BoxSizer(wx.VERTICAL)	# 74
			
			if self.trapSets[tset]:		# if there are any traps in the tset
				for trap in self.trapSets[tset]:
								
					trapSizer = wx.StaticBoxSizer(wx.StaticBox(m_scrolledWindow2, \
						wx.ID_ANY, u"Trap " + str(self.trapSets[tset].index(trap))), \
						wx.HORIZONTAL)
					trapSizerLeft = wx.BoxSizer(wx.VERTICAL)		# 52
					trapSizerMiddle = wx.BoxSizer(wx.VERTICAL)		# 53
					trapSizerRight = wx.BoxSizer(wx.HORIZONTAL)		# 54
					
				## left part
					
					liveTrapDeleteSizer = wx.BoxSizer(wx.HORIZONTAL)	# 55
					liveTrapSizer = wx.BoxSizer(wx.VERTICAL)		# 84
					deleteButtonSizer = wx.BoxSizer(wx.VERTICAL)	# 85
					
					style = 0
					if self.trapSets[tset].index(trap) == 0:
						style = wx.RB_GROUP
						
					liveTrapButton = wx.RadioButton(m_scrolledWindow2, wx.ID_ANY, \
						u"Live trap", wx.DefaultPosition, wx.DefaultSize, style)
					liveTrapSizer.Add(liveTrapButton, 0, \
						wx.ALL|wx.ALIGN_CENTER_HORIZONTAL, 5)
					deleteButton = wx.Button(m_scrolledWindow2, wx.ID_ANY, u"Delete", \
						wx.DefaultPosition, wx.DefaultSize, 0)
					deleteButtonSizer.Add(deleteButton, 0, 0, 5)
					liveTrapDeleteSizer.AddMany([ \
						(liveTrapSizer, 1, wx.EXPAND, 5),
						(deleteButtonSizer, 1, wx.EXPAND, 5)])
					
					self._liveTrapButtons[tset].append(liveTrapButton)
					self._deleteButtons[tset].append(deleteButton)
					deleteButton.Bind(wx.EVT_BUTTON, self.onDeleteButton)
					liveTrapButton.Bind(wx.EVT_RADIOBUTTON, self.onLiveTrapRadioButton)
					
					upDownSizer = wx.BoxSizer(wx.HORIZONTAL)	# 56
					upSizer = wx.BoxSizer(wx.VERTICAL)			# 57
					downSizer = wx.BoxSizer(wx.VERTICAL)		# 58
					upButton = wx.Button(m_scrolledWindow2, wx.ID_ANY, u"Up", \
						wx.DefaultPosition, wx.DefaultSize, 0)
					downButton = wx.Button(m_scrolledWindow2, wx.ID_ANY, u"Down", \
						wx.DefaultPosition, wx.DefaultSize, 0)
					upSizer.Add(upButton, 1, wx.ALL|wx.EXPAND, 0)
					downSizer.Add(downButton, 1, wx.ALL|wx.EXPAND, 0)
					upDownSizer.AddMany([ \
						(upSizer, 0, 0, 5),
						(downSizer, 0, 0, 5)])
					if self.trapSets[tset].index(trap) == 0:
						upButton.Enable(False)
					if self.trapSets[tset].index(trap) == len(self.trapSets[tset]) - 1:
						downButton.Enable(False)
					
					self._upButtons[tset].append(upButton)
					self._downButtons[tset].append(downButton)
					upButton.Bind(wx.EVT_BUTTON, self.onUpButton)
					downButton.Bind(wx.EVT_BUTTON, self.onDownButton)
					
					trapSizerLeft.AddMany([ \
						(liveTrapDeleteSizer, 0, wx.ALIGN_TOP, 5),
						(upDownSizer, 0, wx.ALIGN_BOTTOM, 5)])
					trapSizer.Add(trapSizerLeft, 0, wx.ALIGN_BOTTOM, 5)
				
				## middle part
				
					trapTypeDropDownMenuSizer = wx.BoxSizer(wx.VERTICAL)		# 59
					positionerDropDownMenuSizer = wx.BoxSizer(wx.VERTICAL)		# 60
					trapTypeDropDownMenu = wx.Choice(m_scrolledWindow2, wx.ID_ANY, \
						wx.DefaultPosition, wx.DefaultSize, self.trapChoices, 0)
					positionerDropDownMenu = wx.Choice(m_scrolledWindow2, wx.ID_ANY, \
						wx.DefaultPosition, wx.DefaultSize, self.positionerChoices, 0)
					trapTypeDropDownMenuSizer.Add(trapTypeDropDownMenu, 0, \
						wx.LEFT|wx.RIGHT|wx.BOTTOM|wx.EXPAND, 5)
					positionerDropDownMenuSizer.Add(positionerDropDownMenu, 0, \
						wx.LEFT|wx.RIGHT|wx.EXPAND, 5)
					
					trapTypeDropDownMenu.SetSelection(self.trapChoices.index( \
						self.trapDict[trap[0]._type]))
					positionerDropDownMenu.SetSelection( \
						self.positionerChoices.index(self.positionerDict[trap[1]]))
					
					self._trapTypeDropDownMenus[tset].append(trapTypeDropDownMenu)
					self._positionerDropDownMenus[tset].append(positionerDropDownMenu)
					
					trapTypeDropDownMenu.Bind(wx.EVT_CHOICE, self.onTrapTypeDropDown)
					positionerDropDownMenu.Bind(wx.EVT_CHOICE, self.onPositionerDropDown)

					trapSizerMiddle.AddMany([ \
						(trapTypeDropDownMenuSizer, 0, wx.EXPAND, 5),
						(positionerDropDownMenuSizer, 0, wx.EXPAND, 5)])
					trapSizer.Add(trapSizerMiddle, 0, 0, 5)
				
				## right part
				
					leftStaticTextSizer = wx.BoxSizer(wx.VERTICAL)		# 61
					rightStaticTextSizer = wx.BoxSizer(wx.VERTICAL)		# 62
					
					leftText = u""
					for entry in self.staticTextDict[trap[0]._type]:
						leftText += entry + ":\n"
					leftText = leftText[:-1]
					rightText = self._getTrapParameterTexts(trap)
					
					leftStaticText = wx.StaticText(m_scrolledWindow2, wx.ID_ANY, \
						leftText, wx.DefaultPosition, wx.Size( 95,-1 ), 0)
					rightStaticText = wx.StaticText(m_scrolledWindow2, wx.ID_ANY, \
						rightText, wx.DefaultPosition, wx.Size(110, -1), \
						wx.ALIGN_RIGHT|wx.ST_NO_AUTORESIZE)
					
					self._trapParameterTexts[tset].append(rightStaticText)
					
					leftStaticText.Wrap(-1)
					rightStaticText.Wrap(-1)
					leftStaticTextSizer.Add(leftStaticText, 0, wx.LEFT|wx.RIGHT, 5)
					rightStaticTextSizer.Add(rightStaticText, 0, wx.LEFT|wx.RIGHT, 5)
					
					trapSizerRight.AddMany([ \
						(leftStaticTextSizer, 1, 0, 5),
						(rightStaticTextSizer, 0, wx.EXPAND, 5)])
					trapSizer.Add(trapSizerRight, 0, 0, 5)
					trapSetSizer.Add(trapSizer, 0, wx.EXPAND, 5 )
				
			m_scrolledWindow2.SetSizer(trapSetSizer)
			m_scrolledWindow2.Layout()
			trapSetSizer.Fit(m_scrolledWindow2)
			setSizer.Add(m_scrolledWindow2, 0, wx.EXPAND, 5)
			
			## Last row for creating a new trap
			
			newTrapSizer = wx.StaticBoxSizer(wx.StaticBox(setPanel, wx.ID_ANY, \
				u"Trap " + str(len(self.trapSets[tset]))), wx.HORIZONTAL)
			
			newTrapLeftSizer = wx.BoxSizer(wx.VERTICAL)		# 63
			newTrapRightSizer = wx.BoxSizer(wx.HORIZONTAL)	# 64
			
				## Left side
			newTrapSelectionSizer = wx.BoxSizer(wx.VERTICAL)	# 65
			choices = copy.deepcopy(self.trapChoices)
			choices.insert(0, u"New trap...")
			newTrapDropDownMenu = wx.Choice(setPanel, wx.ID_ANY, \
				wx.DefaultPosition, wx.DefaultSize, choices, 0)
			newTrapDropDownMenu.SetSelection(0)
			newTrapSelectionSizer.Add(newTrapDropDownMenu, 0, wx.ALL, 5)
			
			newTrapDropDownMenu.Bind(wx.EVT_CHOICE, self.onNewTrap)
			
			newTrapSelectionModeSizer = wx.BoxSizer(wx.HORIZONTAL)	# 66
			addByClickButton = wx.Button(setPanel, wx.ID_ANY, u"Add trap by click", \
				wx.DefaultPosition, wx.DefaultSize, 0)
			newTrapSelectionModeSizer.Add(addByClickButton, 0, 0, 5)
			self._addByClickButtons.append(addByClickButton)
			addByClickButton.Bind(wx.EVT_BUTTON, self.onAddByClick)
			
			newTrapLeftSizer.Add(newTrapSelectionSizer, 0, 0, 5)
			newTrapLeftSizer.Add(newTrapSelectionModeSizer, 0, 0, 5)
			newTrapSizer.Add(newTrapLeftSizer, 0, 0, 5)
			
				## Right side
#			enterPathSizer = wx.BoxSizer(wx.VERTICAL)	# 69
#			enterPathTextCtrl = wx.TextCtrl(setPanel, wx.ID_ANY, \
#				u"Enter path here...", wx.DefaultPosition, wx.Size( 205,-1 ), 0 )
#			enterPathSizer.Add(enterPathTextCtrl, 0, wx.ALL, 0)
			
			loadSaveSizer = wx.BoxSizer(wx.VERTICAL)	# 70
			loadSizer = wx.BoxSizer(wx.VERTICAL)		# 71
			saveSizer = wx.BoxSizer(wx.VERTICAL)		# 72
			self.loadButton = wx.Button(setPanel, wx.ID_ANY, u"Load trap set", \
				wx.DefaultPosition, wx.DefaultSize, 0)
			self.saveButton = wx.Button(setPanel, wx.ID_ANY, u"Save trap set", \
				wx.DefaultPosition, wx.DefaultSize, 0)
			loadSizer.Add(self.loadButton, 0, wx.ALL, 0)
			saveSizer.Add(self.saveButton, 0, wx.ALL, 0)
			loadSaveSizer.AddMany([ \
				(loadSizer, 1, 0, 5), \
				(saveSizer, 1, 0 ,5)])
			
			self.loadButton.Bind(wx.EVT_BUTTON, self.onLoadButton)
			self.saveButton.Bind(wx.EVT_BUTTON, self.onSaveButton)
			
			newTrapRightSizer.AddMany([ \
#				(enterPathSizer, 1, wx.EXPAND, 5), \
				(loadSaveSizer, 0, 0, 5)])
			
			newTrapSizer.Add(newTrapRightSizer, 1, wx.EXPAND, 5)
			
			setSizer.Add(newTrapSizer, 0, wx.EXPAND, 5)
			
			setPanel.SetSizer(setSizer)
			setPanel.Layout()
			setSizer.Fit(setPanel)
			
			self.setNotebook.AddPage(setPanel, u"set " + str(tset), True)
			
		bottomSizer.Add(self.setNotebook, 0, wx.ALL, 0)
		self.mainSizer.Add(bottomSizer, 0, wx.EXPAND, 5)
		
	## Put all together
	
		self.frameSizer.Add(self.mainSizer, 0, 0, 5)
		self.SetSizer(self.frameSizer)
		self.Layout()
		self.Fit()
		#self.Centre(wx.BOTH)
		self.Show()
		self.setNotebook.SetSelection(0)
		self.setNotebook.Bind(wx.EVT_NOTEBOOK_PAGE_CHANGED, self.onNotebookChanged)

	def _getTrapParameterTexts(self, trap):
		rightText = u""
		multiList = ['StayTime', 'Length', 'LaserPowerWidth', \
			'Dx', 'Dy', 'dx', 'dy']
		for entry in self.staticTextDict[trap[0]._type]:
			param = trap[0].parameters[entry]
			if entry in multiList:
				param *= 1e6
			if entry == 'LaserPower':
				param *= 1e3
			if entry == 'Center':
				param = (N.round(N.array(param) * 1e6, 1)).tolist()
			rightText += str(param) + " " + \
				self.unitsDict[entry] + "\n"
		
		return rightText[:-1]
	
	def _updateTrapParameterTexts(self, setNumber, trapNumber):
		text = self._getTrapParameterTexts(self.trapSets[setNumber][trapNumber])
		staticText = self._trapParameterTexts[setNumber][trapNumber]
		
		staticText.SetLabel(text)

	def rebuildWindow(self):
		""" If new traps are added or deleted, this method should be called
			to updated the window."""
			
		self.oldNotebook = self.setNotebook.GetSelection()
		showLiveSettings = self.showSettingsCheckBox.GetValue()
		showTrapMarkers = self.showTrapMarkersCheckBox.GetValue()
		showOutputWindows = self.showOutputWindowsCheckBox.GetValue()
		trapMultiplexing = [a.GetValue() for a in self._trapMultiplexingRadioButtons]
		#addBy = [(a[0].GetValue(), a[1].GetValue()) for a in self._addByRadioButtons]
		
		self.frameSizer.Hide(self.mainSizer, True)
		self.frameSizer.Remove(self.mainSizer)
		
		self._buildWindow()
		
		if self.started:	
			self.startStopButton.SetValue(True)
			self.startStopButton.SetLabel('Stop')
		self.liveUpdateCheckBox.SetValue(self.liveUpdate)
		self.liveUpdateScopeCheckBox.SetValue(self.liveUpdateScope)
		self.showTrapMarkersCheckBox.SetValue(showTrapMarkers)
		self.showOutputWindowsCheckBox.SetValue(showOutputWindows)
		self.showSettingsCheckBox.SetValue(showLiveSettings)
		self.setNotebook.SetSelection(self.oldNotebook)
		
		for a, b in zip(self._trapMultiplexingRadioButtons, \
			self._timeMultiplexingRadioButtons):
			
			a.SetValue(trapMultiplexing[self._trapMultiplexingRadioButtons.index(a)])
			b.SetValue(not trapMultiplexing[self._trapMultiplexingRadioButtons.index(a)])
				
		for tset in range(len(self.trapSets)):
			if len(self.trapSets[tset]) > 0:
				self._liveTrapButtons[tset][self.liveTraps[tset]].SetValue(True)
	
	def onNotebookChanged(self, event):
		i = event.GetSelection()
		self.setNotebook.ChangeSelection(i)
		size = self._setSizers[i].Fit(self._setPanels[i]) + (15, 115)
		self.SetSize(size)
		self.settingsWindow.setSliderRanges()
		
		if self.liveUpdate and self.started:
			self._updateTraps()
	
	def onShowSettingsCheckBox(self, event):
		self.settingsWindow.Show(self.showSettingsCheckBox.GetValue())

	def onShowToolsCheckBox(self, event):
		self.toolsWindow.Show(self.showToolsCheckBox.GetValue())

	def onUpdateScopeButton(self, event):
		self._onUpdateScopeButton()
		event.Skip()
		
	def _onUpdateScopeButton(self):
		if self.positioner.scopeManager:
			a = [e.GetValue() for e in self.settingsWindow.numberOfSamplesRadioBtns]
			i = a.index(True)
			sampleRate = self.positioner.sampleRates[i]
			numberOfSamples = self.positioner.numberOfSamples[i]
			timeToDisplay = 1 / sampleRate * numberOfSamples
			downsampling = self.positioner.scopeManager.getAutoDownsampling(timeToDisplay)
			
			if numberOfSamples / sampleRate < 0.001:
				numberOfSamples *= 100
			if numberOfSamples / sampleRate < 0.01:
				numberOfSamples *= 10
			if numberOfSamples / sampleRate < 0.05:
				numberOfSamples *= 5
				
			if numberOfSamples / sampleRate > 0.6:
				numberOfSamples /= 10
			if numberOfSamples / sampleRate > 6:
				numberOfSamples /= 100
			
			self.positioner.scopeManager.setTiming(sampleRate, numberOfSamples)
			self.positioner.scopeManager.todoOnce.append(lambda : \
				self.positioner.scopeManager.setDisplayParameters( \
				timeToDisplay, downsampling))
		
	def onLiveUpdateScopeCheckBox(self, event):
		self.liveUpdateScope = self.liveUpdateScopeCheckBox.GetValue()
		event.Skip()

	def onLiveTrapRadioButton(self, event):
		tset, trap = self._returnIndices(event, self._liveTrapButtons)
		self.liveTrap = [tset, trap]
		self.liveTraps[tset] = trap
		self.positioner.activeTrap = trap
		self.settingsWindow.setSliderRanges()
		self.settingsWindow.setTextCtrls(self.trapSets[tset][trap][0])
		self.settingsWindow.setSliders()

	def onDeleteButton(self, event):
		tset, trap = self._returnIndices(event, self._deleteButtons)
		self.trapSets[tset].pop(trap)
		
		if tset == self.liveTrap[0]:
			#if trap == self.liveTrap[1]:
			#	self.liveTrap[1] = 0
			#elif trap < self.liveTrap[1]:
			self.liveTrap[1] -= 1
		
		self.liveTraps[tset] = self.liveTrap[1]
		self.rebuildWindow()
		self.settingsWindow.setSliderRanges()
		
		if self.liveUpdate and self.started:
			self._updateTraps()
	
	def onNewTrap(self, event):
		
		#mode = tuple( \
		#	(entry.GetValue() for entry in self._addByRadioButtons[set])).index(True)
		
		o = event.GetEventObject()
	
		tset = self._getSelectedNotebook()
		_type = o.GetItems()[o.GetSelection()]
		for entry in self.trapDict:
			if self.trapDict[entry] == _type:
				_type = entry
		
		settings = self._getSettingsTextCtrls()
		
		if _type == 'New trap...':
			return
		
		#if mode == 0:
		#	a = 0 # get next click coordinates and process.
		self._onNewTrap(tset, _type, **settings)
	
	def _onNewTrap(self, tset, _type, **kwargs):
		self.trapSets[tset].append([Trap(_type, 0, **kwargs), (0, 0)])

		self.liveTrap = [tset, len(self.trapSets[tset]) - 1]
		self.liveTraps[tset] = len(self.trapSets[tset]) - 1
		self.positioner.activeTrap = len(self.trapSets[tset]) - 1
		self.rebuildWindow()
		self.settingsWindow.setSliderRanges()
		
		if self.liveUpdate and self.started:
			self._updateTraps()
	
	def onAddByClick(self, event):
		settings = self._getSettingsTextCtrls()
		self.positioner.addTrapByClick(**settings)
	
	def onUpButton(self, event):
		tset, trap = self._returnIndices(event, self._upButtons)
		self.trapSets[set].insert(trap - 1, self.trapSets[tset].pop(trap))
		
		if self.liveTraps[tset] == trap:
			self.liveTraps[tset] -= 1
		elif self.liveTraps[tset] == trap - 1:
			self.liveTraps[tset] = trap
		
		self.rebuildWindow()
		
		if self.liveUpdate and self.started:
			self._updateTraps()
		
	def onDownButton(self, event):
		tset, trap = self._returnIndices(event, self._downButtons)
		self.trapSets[tset].insert(trap + 1, self.trapSets[tset].pop(trap))
		
		if self.liveTraps[tset] == trap:
			self.liveTraps[tset] += 1
		elif self.liveTraps[tset] == trap + 1:
			self.liveTraps[tset] = trap
		
		self.rebuildWindow()
		
		if self.liveUpdate and self.started:
			self._updateTraps()

	def onMultiplexingMode(self, event):
		o = event.GetEventObject()
		if o in self._trapMultiplexingRadioButtons:
			index = self._trapMultiplexingRadioButtons.index(o)
			mode = True
		else:
			index = self._timeMultiplexingRadioButtons.index(o)
			mode = False
			
		self.multiplexingModes[index] = mode
		
		self.positioner.setMultiplexing(mode)
		
		if self.liveUpdate and self.started:
			self._updateTraps()
	
	def onTrapTypeDropDown(self, event):
		o = event.GetEventObject()
		_type = o.GetItems()[o.GetSelection()]
		
		for entry in self.trapDict:
			if self.trapDict[entry] == _type:
				_type = entry
		
		tset, trap = self._returnIndices(event, self._trapTypeDropDownMenus)
		oldParams = self.trapSets[tset][trap][0].parameters.copy()
		oldParams.pop('index')
		settings = self._getSettingsTextCtrls()
		for s in settings:
			if not s in oldParams:
				oldParams[s] = settings[s]		
		
		self.trapSets[tset][trap][0] = Trap(_type, 0, **oldParams)
		self.rebuildWindow()
		
		if self.liveUpdate and self.started:
			self._updateTraps()
		
	def onPositionerDropDown(self, event):
		o = event.GetEventObject()
		tset, trap = self._returnIndices(event, self._positionerDropDownMenus)
		label = o.GetItems()[o.GetSelection()]
		
		for entry in self.positioner.settings.guiLabels:
			if label in entry:
				pos = self.positioner.settings.guiLabels.index(entry)
				index = entry.index(label)
		# pos = position in settings.devices, thus representing the device
		# index = position in settings.guiLabels[pos], thus representing the channels
		
		self.trapSets[tset][trap][1] = (pos, index)
		self.settingsWindow.setSliderRanges()
		
		if self.liveUpdate and self.started:
			self._updateTraps()
	
	def onStartStopButton(self, event):		
		if self.startStopButton.GetValue():
			self._updateTraps()			
			self.startStopButton.SetLabel('Stop')
			self.started = True
			if self.positioner.cameraManager:
				# this can't be started on __init__ because there needs to be at least
				# one trap positioner.traps.
				self.positioner.changeTrapByMouseWheel()
			
		else:	## label == 'Stop'
			self.positioner.stopTasks()
			self.startStopButton.SetLabel('Start')
			self.started = False
		
		event.Skip()
	
	def onUpdateButton(self, event):
		self._updateTraps()
		event.Skip()
	
	def _updateTraps(self):
		p = self.positioner
		p.traps = []
		
		nb = self.setNotebook.GetSelection()
		for trap in self.trapSets[nb]:
			i = self.trapSets[nb].index(trap)
			posLabel = self._positionerDropDownMenus[nb][i].GetLabel()
			for _ in p.settings.guiLabels:
				if posLabel in _:
					device = p.settings.devices[p.settings.guiLabels.index(_)]
					pos = _.index(posLabel)
			
			kwargs = trap[0].parameters
			
			p.addTrap(_type = trap[0]._type, device = device, pos = pos, **kwargs)
		
		p.setMultiplexing(self.multiplexingModes[nb])
		p.activeTrap = self.liveTrap[1]
		p.updateData(nb = nb)
		for i in range(len(self.positioner.settings.devices)):
			self.settingsWindow.numberOfSamplesTextCtrls[i].SetValue( \
				str(self.positioner.tasks[i].numberOfSamples))
			self.settingsWindow.sampleRatesTextCtrls[i].SetValue( \
				str(self.positioner.tasks[i].sampleRate / 1000.))
		if self.liveUpdateScope:
			self._onUpdateScopeButton()

	def OnUpdate(self, event):
		event.Skip()

	def onLiveUpdateCheckBox(self, event):
		self.liveUpdate = self.liveUpdateCheckBox.GetValue()
		event.Skip()
	
	def onShowTrapMarkersCheckBox(self, event):
		if self.showTrapMarkersCheckBox.GetValue():
			self.positioner.showTrapMarkers()
		else:
			self.positioner.hideTrapMarkers()
		event.Skip()

	def onShowOutputWindowsCheckBox(self, event):
		self.positioner.showScopeWindows(self.showOutputWindowsCheckBox.GetValue())		
		event.Skip()
		
	def changeTrap(self, softRebuild = False):
		settings = self._getSettingsTextCtrls()
		nb = self._getSelectedNotebook()
		_type = self.trapSets[nb][self.liveTraps[nb]][0]._type
		self.trapSets[nb][self.liveTraps[nb]][0] = Trap(_type, 0, **settings)
		if not softRebuild:
			self.rebuildWindow()
		else:
			self._updateTrapParameterTexts(nb, self.liveTrap[1])
		
	
	def onSaveButton(self, event):
		event.Skip()
		fileDialog = wx.FileDialog(self, '', '', '', \
			'NIDAQmxPositioner trap sets (*.nidaqTrapSet)|*.nidaqTrapSet', \
			wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT)
		fileDialog.ShowModal()
		filepath = fileDialog.GetPath()
		outfile = M.getApp().openCheckOverwrite(filepath, 'wb')
		
		traps = self.trapSets[self._getSelectedNotebook()]
		
		for item in traps:
			out = item[0].parameters
			try:
				out.pop('clickPos')
			except:
				pass
			out['type'] = item[0]._type
			out['device'] = self.positioner.settings.devices[item[1][0]]
			out['channel'] = item[1][1]
			
			outfile.writelines(repr(out) + os.linesep)
		
		outfile.close()
	
	def onLoadButton(self, event):
		event.Skip()
		fileDialog = wx.FileDialog(self, '', '', '', \
			'NIDAQmxPositioner trap sets (*.nidaqTrapSet)|*.nidaqTrapSet', \
			wx.FD_OPEN | wx.FD_FILE_MUST_EXIST)
		fileDialog.ShowModal()
		filepath = fileDialog.GetPath()
		infile = open(filepath, 'r')
		
		_set = self._getSelectedNotebook()
		
		for trap in infile:
			trap = eval(trap)
			device = self.positioner.settings.devices.index(trap.pop('device'))
			channel = trap.pop('channel')
			_type = trap.pop('type')
			trap.pop('index')
			kwargs = trap
			
			self.trapSets[_set].append([Trap(_type, 0, **kwargs), (device, channel)])
			self.liveTrap = [_set, len(self.trapSets[_set]) - 1]
			self.liveTraps[_set] = len(self.trapSets[_set]) - 1
			self.positioner.activeTrap = len(self.trapSets[_set]) - 1
		
		infile.close()
		self.rebuildWindow()
		self.settingsWindow.setSliderRanges()		
		
	def _getSettingsTextCtrls(self):
		settings = {}
		textCtrls = self.settingsWindow.parametersTextCtrlsDict
		multiList = ['StayTime', 'Length', 'LaserPowerWidth', \
						'Dx', 'Dy', 'x', 'y', 'z', 'dx', 'dy']
						
		for entry in textCtrls:
			settings[entry] = eval(textCtrls[entry].GetValue())
			if entry in multiList:
				settings[entry] = eval(str(settings[entry] * 1e-6))
			if entry == 'LaserPower':
				settings[entry] = eval(str(settings[entry] * 1e-3))
		
		settings['Center'] = (settings.pop('x'), settings.pop('y'), settings.pop('z'))
		
		mod = self.settingsWindow.choice_Modulation
		label = mod.GetItems()[mod.GetSelection()]
		settings['LaserPowerShape'] = label
		
		return settings

	def _getSelectedNotebook(self):
		return self.setNotebook.GetSelection()

	def _returnIndices(self, event, liste):
		"""Returns the correct set and trap index for the given event."""
		tset = self._getSelectedNotebook()
		index = liste[tset].index(event.GetEventObject())
		
		return tset, index
		
class SettingsWindow(_Settings):
	def __init__(self, parent, trapControlWindow):
		_Settings.__init__(self, parent = M.getShell())
		
		self.trapControlWindow = trapControlWindow
		self.positioner = self.trapControlWindow.positioner
		
		self.thumbTrack = False
		self.trapControlWindow.stepSize = int(self.m_textCtrl20.GetValue()) * 1e-9
	
	def onSampleRatesTextEnter(self, event):
		dev = self.sampleRatesTextCtrls.index(event.GetEventObject())
		sampleRate = float(self.sampleRatesTextCtrls[dev].GetValue()) * 1000
		
		self.positioner.setTiming(dev, sampleRate, 500)
	
	def setSliderRanges(self):
		tW = self.trapControlWindow
		nb = tW._getSelectedNotebook()
		
		if tW.liveTraps[nb] == -1:
			trap = (0, 0)
		else:
			trap = tW.trapSets[nb][tW.liveTraps[nb]][1]
		
		ranges = self.positioner.settings.positionsRanges[trap[0]][trap[1]]
		sliderDict = { \
			'x' : [self.slider_x, self.slider_Dx, self.slider_Length],
			'y' : [self.slider_y, self.slider_Dy],
			'z' : [self.slider_z],
			'I' : [self.slider_I]}
		
		labels = ['x', 'y', 'z', 'I']
		chLabels = self.positioner.settings.channelLabels[trap[0]][trap[1]]
		for _ in labels:
			if _ in chLabels:
				for e in sliderDict[_]:
					#e.Enable(True)
					if _ == 'I':
						_min = ranges[0][chLabels.index(_)] * 1e3
						_max = ranges[1][chLabels.index(_)] * 1e3
					else:
						if sliderDict[_].index(e) == 0:
							_min = ranges[0][chLabels.index(_)] * 1e6 * 10
							_max = ranges[1][chLabels.index(_)] * 1e6 * 10
						else:
							_min = 0
							_max = ranges[1][chLabels.index(_)] - \
								ranges[0][chLabels.index(_)] * 1e6 * 10
					e.SetRange(_min, _max)
			else:
				for e in sliderDict[_]:
					pass
					#e.Enable(False)
		
		self.slider_dx.SetRange(1, 100)
		self.slider_dy.SetRange(1, 100)
		self.slider_dI.SetRange(0, 100 * 10)
		self.slider_stayTime.SetRange(1, 100)
		self.slider_Frequency.SetRange(10, 1000)
		self.slider_Phi.SetRange(-90, 90)
		self.slider_Repeats.SetRange(1, 100)
		
		self.setSliders()

	def setSliders(self):
		self.slider_x.SetValue(int(round(float(self.textCtrl_x.GetValue()) * 10)))
		self.slider_y.SetValue(int(round(float(self.textCtrl_y.GetValue()) * 10)))
		self.slider_z.SetValue(int(round(float(self.textCtrl_z.GetValue()) * 10)))
		self.slider_I.SetValue(int(float(self.textCtrl_I.GetValue())))
		self.slider_dI.SetValue(int(round(float(self.textCtrl_dI.GetValue()) * 10)))
		self.slider_stayTime.SetValue(int(float(self.textCtrl_stayTime.GetValue())))
		self.slider_Frequency.SetValue(int(float(self.textCtrl_Frequency.GetValue())))
		self.slider_Phi.SetValue(int(float(self.textCtrl_Phi.GetValue())))
		self.slider_Dx.SetValue(int(round(float(self.textCtrl_Dx.GetValue()) * 10)))
		self.slider_Dy.SetValue(int(round(float(self.textCtrl_Dy.GetValue()) * 10)))
		self.slider_Length.SetValue(int(round(float(self.textCtrl_Length.GetValue()) * 10)))
		self.slider_dx.SetValue(int(round(float(self.textCtrl_dx.GetValue()) * 100)))
		self.slider_dy.SetValue(int(round(float(self.textCtrl_dy.GetValue()) * 100)))
		self.slider_Repeats.SetValue(int(float(self.textCtrl_Repeats.GetValue())))
	
	def setTextCtrls(self, trap = None):
		if not trap:
			self.textCtrl_x.SetValue(str(self.slider_x.GetValue() / 10.0))
			self.textCtrl_y.SetValue(str(self.slider_y.GetValue() / 10.0))
			self.textCtrl_z.SetValue(str(self.slider_z.GetValue() / 10.0))
			self.textCtrl_I.SetValue(str(self.slider_I.GetValue()))
			self.textCtrl_dI.SetValue(str(self.slider_dI.GetValue() / 10.0))
			self.textCtrl_stayTime.SetValue(str(self.slider_stayTime.GetValue()))
			self.textCtrl_Frequency.SetValue(str(self.slider_Frequency.GetValue()))
			self.textCtrl_Phi.SetValue(str(self.slider_Phi.GetValue()))
			self.textCtrl_Dx.SetValue(str(self.slider_Dx.GetValue() / 10.0))
			self.textCtrl_Dy.SetValue(str(self.slider_Dy.GetValue() / 10.0))
			self.textCtrl_Length.SetValue(str(self.slider_Length.GetValue() / 10.0))
			self.textCtrl_dx.SetValue(str(self.slider_dx.GetValue() / 100.0))
			self.textCtrl_dy.SetValue(str(self.slider_dy.GetValue() / 100.0))
			self.textCtrl_Repeats.SetValue(str(self.slider_Repeats.GetValue()))
		else:
			param = trap.parameters
			self.textCtrl_x.SetValue(str(param['Center'][0] * 1.e6))
			self.textCtrl_y.SetValue(str(param['Center'][1] * 1.e6))
			self.textCtrl_z.SetValue(str(param['Center'][2] * 1.e6))
			self.textCtrl_I.SetValue(str(param['LaserPower'] * 1.e3))
			self.textCtrl_stayTime.SetValue(str(param['StayTime'] * 1.e6))
			self.textCtrl_Repeats.SetValue(str(param['Repeats']))
			if param.has_key('LaserPowerWidth'):
				self.textCtrl_dI.SetValue(str(param['LaserPowerWidth'] * 1.e6))
			if param.has_key('Frequency'):
				self.textCtrl_Frequency.SetValue(str(param['Frequency']))
			if param.has_key('Phi'):
				self.textCtrl_Phi.SetValue(str(param['Phi']))
			if param.has_key('Length'):
				self.textCtrl_Length.SetValue(str(param['Length'] * 1.e6))
			if param.has_key('Dx'):
				self.textCtrl_Dx.SetValue(str(param['Dx'] * 1.e6))
			if param.has_key('dx'):
				self.textCtrl_dx.SetValue(str(param['dx'] * 1.e6))
			if param.has_key('dy'):
				self.textCtrl_dy.SetValue(str(param['dy'] * 1.e6))
			if param.has_key('Dy'):
				self.textCtrl_Dy.SetValue(str(param['Dy'] * 1.e6))
			i = self.choice_Modulation.GetItems().index(param['LaserPowerShape'])
			self.choice_Modulation.SetSelection(i)			
			
	def onSettingsTextEnter(self, event):
		self.setSliders()
		self.trapControlWindow.changeTrap(softRebuild = True)
		
		
		if self.trapControlWindow.liveUpdate and self.trapControlWindow.started:
			self.trapControlWindow._updateTraps()
			
		event.Skip()
	
	def onSettingsSliderThumbTrack(self, event):
		self.thumbTrack = True
		self._onSlider()
			
		event.Skip()
	
	def onSettingsSliderThumbRelease(self, event):
		self.thumbTrack = False
		self._onSlider()
	
		event.Skip()
	
	def _onSlider(self):
		self.setTextCtrls()
		self.trapControlWindow.changeTrap(softRebuild = True)
		
		if self.trapControlWindow.liveUpdate and self.trapControlWindow.started:
			self.trapControlWindow._updateTraps()
	
	def onSettingsMouseWheelTextEnter(self, event):
		o = event.GetEventObject()
		phi = int(o.GetValue())
		self.positioner.setMouseWheelStepSize(phi)
	
	def onSettingsStepSizeTextEnter(self, event):
		o = event.GetEventObject()
		self.trapControlWindow.stepSize = int(o.GetValue()) * 1e-9
		event.Skip()
	
	def onLiveParameterLogging(self, event):
		pass
	
	def onZeroCenter(self, event):
		self.textCtrl_x.SetValue("0")
		self.textCtrl_y.SetValue("0")
		self.textCtrl_z.SetValue("0")
		self.trapControlWindow.changeTrap(softRebuild = True)
		if self.trapControlWindow.liveUpdate and self.trapControlWindow.started:
			self.trapControlWindow._updateTraps()
		event.Skip()
		
class ToolsWindow(_Tools):
	def __init__(self, parent, trapControlWindow):
		_Tools.__init__(self, parent = M.getShell())
		
		self.trapControlWindow = trapControlWindow
		self.positioner = self.trapControlWindow.positioner
		
		self.Fit()

	def onStartAndStream(self, event):
		event.Skip()
		fileName = self.m_textCtrl17.GetValue()
		mTime = N.float(self.m_textCtrl18.GetValue())
		streamToWave = self.m_checkBox6.GetValue()
		streamCamera = self.m_checkBox8.GetValue()
		scanPiezo = self.m_checkBox9.GetValue()
		
		cameraRegion = None
		movieFormat = None
		piezoScanWave = None
		
		if streamCamera:
			cameraControlWindow = self.positioner.cameraManager.controlWindow
			cameraRegion = cameraControlWindow.getSelectedRegion()
			if cameraRegion == None:
				cameraRegion = self.positioner.cameraManager.getRegionFromFullFrame()
			movieFormat = cameraControlWindow.streamFormatRadioBox.GetItemLabel( \
				cameraControlWindow.streamFormatRadioBox.GetSelection())
		
		if scanPiezo:
			assert self.positioner.pfm != None
			piezoScanWave = self.positioner.pfm.controlWindow.getSelectedScanWaveName()
				
		self.positioner.startOutputAndStream(fileName, mTime, cameraRegion = cameraRegion,\
			movieFormat = movieFormat, piezoScanWave = piezoScanWave, streamToWave = streamToWave)	