from MicroscopyPython.wxGlade.Misc import WaveContextMenu
from _MicroscopeControlWindow import _MicroscopeControlWindow
import MicroscopyPython as M
import numpy as N
import wx


class MicroscopeControlWindow(_MicroscopeControlWindow):
	def __init__(self, microscope, pos=(-1,-1)):
		_MicroscopeControlWindow.__init__(self, \
			parent = M.getShell(), pos = pos)
		
		self.microscope = microscope
		self.Show()
		
		microscope.microscopeControlWindow = self
		self.updateMagnificationDisplay()
		
		self.stackWaveListBox.Bind(wx.EVT_CHAR, self.onWaveListChar)
		
		self.waveContextMenu = WaveContextMenu( \
			parent = self, \
			waveList = self.microscope.stackWaves, \
			waveNameGetFunction = self.getSelectedStackWaveName, \
			scalarCut = True, save = True, waveSlice = True, \
			writeToTifs = True, saveHDF5 = True)
		
		self.stackWaveListBox.Bind(wx.EVT_CONTEXT_MENU, \
			self.waveContextMenu.onWaveContextMenu)
	
		self.stackAveragingSpinCtrl.SetValue(1)
		
	def onCalibrateCamera(self, evt):
		plotResults = [False, True] \
			[self.plotCalibrationResultsCheckBox.Get3StateValue()]
		
		self.microscope.calibrateCamera(plotResults)
	
	def updateMagnificationDisplay(self):
		mag = N.round(1e6 * self.microscope.camera.magnification, \
			decimals = 5)
		
		self.xMagnificationLabel.SetLabel(str(mag[0]))
		self.yMagnificationLabel.SetLabel(str(mag[1]))
	
	def onStackWaveGeneration(self, evt):
		# find out which region should be used to generate stack wave:
		region = self.microscope.cameraManager. \
			controlWindow.getSelectedRegion()
		
		if not region:	# no selection
			return
		
		# get the name of the new stack wave:		
		nameOfStackWave = self.stackWaveNameTextCtrl.GetLineText(0)
		
		# generate the wave
		self.microscope.generateStackAcquisitionWaves(region, \
			nameOfStackWave)
	
	def updateStackWaveList(self):
		self.stackWaveListBox.Clear()
		
		for name in self.microscope.stackWaves.keys():
			description = name + ': start '
			for coord in self.microscope.stackWaves[name].x0:
				description += \
					str(N.round(coord * 1e6, decimals = 6)) + ' '
			
			self.stackWaveListBox.Append(description)
	
	def onWaveListChar(self, evt):
		if evt.GetKeyCode() == wx.WXK_DELETE:
			name = self.getSelectedStackWaveName()
			if name:
				self.microscope.stackWaves.pop(name)
				self.microscope.stackScanWaves.pop(name)
				
				self.updateStackWaveList()
	
	def onStackAcquisition(self, evt):
		name = self.getSelectedStackWaveName()
		average = self.stackAveragingSpinCtrl.GetValue()
		if name:
			self.microscope.acquireStack(name, average)
	
	def getSelectedStackWaveName(self):
		"""Returns the name of current stack wave.
		
		This method returns the name of the wave that is currently
		selected in the stackWaveListCtrl.
		
		@return:	A key of the Microscope.stackWaves dictionary
		@rtype:	String"""
		
		id = self.stackWaveListBox.GetSelection()
		if id == -1:
			return
		
		description = self.stackWaveListBox.GetString(id)
		name = description.split(':')[0]
		
		return name
	
	def onGenerateCameraScanWave(self, evt):
		region = self.microscope.cameraManager. \
			controlWindow.getSelectedRegion()
		name = self.cameraScanNameTextCtrl.GetValue()
		self.microscope.generateCameraScanWave(region, name)
	
	def updateCameraScanWaveList(self):
		names = self.microscope.cameraScanWaves.keys()
		names.sort()
		self.cameraScanListBox.SetItems(names)
	
	def onCameraScan(self, evt):
		name = self.cameraScanListBox.GetStringSelection()
		streamRegion = self.microscope.cameraManager. \
			controlWindow.getSelectedRegion()
		self.microscope.cameraScan(name, streamRegion)
