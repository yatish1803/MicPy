import numpy as N
import wx

from _TrajectoryControlWindow import _TrajectoryControlWindow

from MicroscopyPython import Theory
from MicroscopyPython.GUIElements import WaveContextMenu
import MicroscopyPython as M

class TrajectoryControlWindow(_TrajectoryControlWindow):
	
	def __init__(self, trajectoryController, pos):
		_TrajectoryControlWindow.__init__(self, \
		 parent = M.getShell(), pos = pos)
		self.trajectoryController = trajectoryController
		trajectoryController.controlWindow = self
		
		self.waveContextMenu = WaveContextMenu(parent = self, \
				waveList = self.trajectoryController.trajectories, \
				waveNameGetFunction = \
				self.trajectoryListBox.GetStringSelection, \
				linePlot = True, save = True)
		self.trajectoryListBox.Bind(wx.EVT_CONTEXT_MENU, \
			self.waveContextMenu.onWaveContextMenu)
		self.Show()
		
		self.trajectoryParameters = {}
		
		self.ellipseTextControls = {
			'x' : self.ellipseXTextCtrl,
			'y' : self.ellipseYTextCtrl, 
			'd1' : self.ellipsed1TextCtrl,
			'd2' : self.ellipsed2TextCtrl,
			'phi' : self.ellipsePhiTextCtrl,
			'frequency' : self.ellipseFrequencyTextCtrl,
			'sampleRate' : self.ellipseSampleRateTextCtrl,
			'clockwise' : self.ellipseClockwiseCheckBox,
			'laserPower': self.ellipseLaserPowerTextCtrl}
		
		self.stairsTextControls = {
			'baseLevel' : self.stairsBaseLevelTextCtrl,
			'maximum' : self.stairsMaximumTextCtrl,
			'steps' : self.stairsNStepsSpinCtrl,
			'stepTime' : self.stairsStepTimeTextCtrl, 
			'sampleRate' : self.stairsSampleRateTextCtrl}
		
	def onGenerate(self, evt):
		typeSelection = self.trajectoryTypeNotebook.GetSelection()
		
		if typeSelection == 0:
			self.generateEllipse()
		elif typeSelection == 2:
			self.generateLine2()
		elif typeSelection == 3:
			self.generateStairs()
		elif typeSelection == 4:
			self.generateRaceTrack()
		else:
			raise NotImplementedError
	
	def generateEllipse(self):
		params = {'type' : 'ellipse'}
		for key in self.ellipseTextControls:
			params[key] = self.ellipseTextControls[key].GetValue()
		
		x = 1e-6 * float(params['x'])
		y = 1e-6 * float(params['y'])
		d1 = 1e-6 * float(params['d1'])
		d2 = 1e-6 * float(params['d2'])
		phi = N.pi * float(params['phi']) / 180
		frequency = float(params['frequency'])
		sampleRate = float(params['sampleRate'])
		clockwise = params['clockwise']
		laserPower = 1e-3*float(params['laserPower'])
		
		trajectory = Theory.generateEllipse([x, y], d1, d2, phi, \
				frequency, sampleRate, laserPower, clockwise)
		
		name = self.nameTextCtrl.GetValue()
		self.trajectoryParameters[name] = params
		self.trajectoryController.addTrajectory(trajectory, name)
	
	def generateLine2(self):
		x = 1e-6 * float(self.lineTrap2xTextCtrl.GetValue())
		y = 1e-6 * float(self.lineTrap2yTextCtrl.GetValue())
		length = 1e-6 * float(self.lineTrap2lengthTextCtrl.GetValue())
		phi = float(self.lineTrap2phiTextCtrl.GetValue())
		sampleRate = float(self.lineTrap2sampleRateTextCtrl.GetValue())
		frequency = float(self.lineTrap2frequencyTextCtrl.GetValue())
		laserPowerMax = 1e-3 *float(self.lineTrap2laserPowerMaxTextCtrl.GetValue())
		gaussianWidth = 1e-6 *float(self.lineTrap2widthTextCtrl.GetValue())
		mode = self.lineTrap2ShapeChoice.GetStringSelection()
		line = Theory.generateLine([x,y], length, phi, frequency, \
				sampleRate, laserPowerMax, mode, gaussianWidth)
		name = self.nameTextCtrl.GetValue()
		
		self.trajectoryController.addTrajectory(line, name)
		
	def generateRaceTrack(self):
		x = 1e-6 * float(self.raceTrackXTextCtrl.GetValue())
		y = 1e-6 * float(self.raceTrackYTextCtrl.GetValue())
		lengthX = 1e-6 * float(self.raceTrackLengthXTextCtrl.GetValue())
		lengthY = 1e-6 * float(self.raceTrackLengthYTextCtrl.GetValue())
		phi = 2 * N.pi / 360 * float(self.raceTrackPhiTextCtrl.GetValue())
		frequency = float(self.raceTrackFrequencyTextCtrl.GetValue())
		sampleRate = float(self.raceTrackSampleRateTextCtrl.GetValue())
		laserPowerMin = 1e-3 * float(self.raceTrackLaserPowerMinTextCtrl.GetValue())
		laserPowerMax = 1e-3 * float(self.raceTrackLaserPowerMaxTextCtrl.GetValue())
		mode = self.raceTrackShapeChoice.GetStringSelection()
		clockwise = self.raceTrackClockwiseCheckbox.IsChecked()
		name = self.nameTextCtrl.GetValue()
		
		raceTrack = Theory.generateRaceTrack([x, y], lengthX, lengthY, phi,\
			frequency, sampleRate, laserPowerMin, laserPowerMax, clockwise, mode)
		
		self.trajectoryController.addTrajectory(raceTrack, name)
		
	def generateStairs(self):
		params = {'type' : 'stairs'}
		for key in self.stairsTextControls:
			params[key] = self.stairsTextControls[key].GetValue()
		
		baseLevel = 1e-3 * float(params['baseLevel'])
		maximum = 1e-3 * float(params['maximum'])
		steps = params['steps']
		stepTime = 1e-3 * float(params['stepTime'])
		sampleRate = float(params['sampleRate'])
		
		stairs = Theory.generateStairCase(baseLevel, maximum, steps, \
			stepTime, sampleRate)
		
		name = self.nameTextCtrl.GetValue()
		self.trajectoryParameters[name] = params		
		self.trajectoryController.addTrajectory(stairs, name)

	def onTrajectorySelection(self, evt):
		trajectoryName = self.trajectoryListBox.GetStringSelection()
		try:
			parameters = self.trajectoryParameters[trajectoryName]
			self.updateTrajectorySettings(parameters)
		except:
			pass
		self.nameTextCtrl.SetValue(trajectoryName)
	
	def onPositionerSelection(self, evt):
		self.updateAssignedTrajectories()
		
	def onAssign(self, evt):
		trajectoryName = self.trajectoryListBox.GetStringSelection()
		positionerName = self.positionersComboBox.GetStringSelection()
		
		self.trajectoryController.assignTrajectory( \
		 trajectoryName, positionerName)
				
	def onStop(self, evt):
		positionerName = self.positionersComboBox.GetStringSelection()
		self.trajectoryController.stopTrajectoryOutput(positionerName)
	
	def updateTrajectoryList(self):
		list = self.trajectoryController.trajectories.keys()
		list.sort()
		self.trajectoryListBox.SetItems(list)
	
	def updateTrajectorySettings(self, parameters):
		p = parameters
		if p['type'] == 'ellipse':
			for key in self.ellipseTextControls:
				self.ellipseTextControls[key].SetValue(p[key])
		elif p['type'] == 'stairs':
			for key in self.stairsTextControls:
				self.stairsTextControls[key].SetValue(p[key])
	
	def updatePositionerList(self):
		list = self.trajectoryController.positioners.keys()
		list.sort()
		self.positionersComboBox.SetItems(list)
		self.positionersComboBox.SetSelection(0)
	
	def updateAssignedTrajectories(self):
		positionerName = self.positionersComboBox.GetStringSelection()
		
		if positionerName == '':
			return
		
		trajectoryName = \
		 self.trajectoryController.positioners[positionerName][1]
		
		if trajectoryName == None:
			trajectoryName = 'none'
		
		self.currentTrajectoryLabel.SetLabel(trajectoryName)
	
