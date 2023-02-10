from MicroscopyPython.Utilities import log
from _ParticleSorterControlWindow import _ParticleSorterControlWindow
import MicroscopyPython as M
import wx

(UpdateGuiEvent, EVT_UPDATE_GUI) = wx.lib.newevent.NewEvent()

class ParticleSorterControlWindow(_ParticleSorterControlWindow):
	def __init__(self, particleSorter, pos):
		_ParticleSorterControlWindow.__init__(self, \
		parent = M.getShell(), pos = pos)
			
		self.particleSorter = particleSorter
		self.particleSorter.controlWindow = self
		
		self.Bind(EVT_UPDATE_GUI, self.OnUpdate)
		
		self.Show()
		self.update()
	
	def update(self, *args):
		"""Updates those parts of the GUI specified in *args. 
			
			@param *args: arguments, that control, which part of the gui
			is updated! If no arguments are passed, every part is updated.
			
			Update is not called directly, but via an UpdateGuiEvent. This is 
			essential when update is called from another thread and the main 
			thread is waiting for this thread to join()."""
		wx.PostEvent(self, UpdateGuiEvent(args = args))
	
	def OnUpdate(self, evt):
		args = evt.args 
		"""Updates the parts of the GUI specified in *args. """
		if 'setImageProcessing' in args or not args:
			self.imageProcessingButton.SetValue( \
				self.particleSorter._isImageProcessing)
		if 'setClassification' in args or not args:
			self.classifyParticleButton.SetValue( \
				self.particleSorter._isClassifying)
		if 'setLocalization' in args or not args:
			self.localizeParticleButton.SetValue( \
				self.particleSorter._isLocalizing)
		if 'setManipulation' in args or not args:
			self.manipulateButton.SetValue( \
				self.particleSorter._isManipulating)
		if 'setRegisterParticle' in args or not args:
			pass
		if 'setBrightfieldThreshold' in args or not args:
			self.brightfieldThresholdTextCtrl.Clear()
			self.brightfieldThresholdTextCtrl.write(str( \
				self.particleSorter.brightfieldThreshold))
			self.brightfieldThresholdSlider.SetValue( \
				self.particleSorter.brightfieldThreshold)
		if 'setFluorescenceThreshold' in args or not args:
			self.fluorescenceThresholdTextCtrl.Clear()
			self.fluorescenceThresholdTextCtrl.write(str( \
				self.particleSorter.fluorescenceThreshold))
			self.fluorescenceThresholdSlider.SetValue( \
				self.particleSorter.fluorescenceThreshold)
		if 'setBrightfieldSizeThreshold' in args or not args:
			self.brightfieldSizeThresholdTextCtrl.Clear()
			self.brightfieldSizeThresholdTextCtrl.write(str( \
				self.particleSorter.brightfieldSizeThreshold))
			self.brightfieldSizeThresholdSlider.SetValue( \
				self.particleSorter.brightfieldSizeThreshold)
		if 'setFluorescenceSizeThreshold' in args or not args:
			self.fluorescenceSizeThresholdTextCtrl.Clear()
			self.fluorescenceSizeThresholdTextCtrl.write(str( \
				self.particleSorter.fluorescenceSizeThreshold))
			self.fluorescenceSizeThresholdSlider.SetValue( \
				self.particleSorter.fluorescenceSizeThreshold)
		if 'setSortingMode' in args or not args:
			self.sortingModeRadioBox.SetSelection( \
				{'B':0, 'F':1, 'FB':2}[self.particleSorter.sortingMode])
		if 'setDragDirection' in args or not args:
			direction = self.particleSorter.dragDirection
			if direction == 1:
				self.dragDirectionRadioBox.SetSelection(0)
			elif direction ==-1:
				self.dragDirectionRadioBox.SetSelection(1)
		if 'setDragVelocities' in args or not args:
			velocities = self.particleSorter.dragVelocities
			self.minDragVelocityTextCtrl.Clear()
			if len(velocities)>=1:
				self.minDragVelocityTextCtrl.write('{0:.1f}'.format( \
				velocities[0]*1e6))
			self.maxDragVelocityTextCtrl.Clear()
			if len(velocities)>=2:
				self.maxDragVelocityTextCtrl.write('{0:.1f}'.format( \
				velocities[1]*1e6))
			self.accDragVelocityTextCtrl.Clear()
			if len(velocities)==3:
				self.accDragVelocityTextCtrl.write('{0:.1f}'.format( \
				velocities[2]*1e6))
		if 'setFlowVelocity' in args or not args:
			textCtrl = self.flowVelocityTextCtrl
			checkBox = self.autoFlowVelocityCheckBox
			if self.particleSorter.autoFlowVelocity == True:
				checkBox.Set3StateValue(1)
				textCtrl.Disable()
			else:
				textCtrl.Enable()
				checkBox.Set3StateValue(0)
			textCtrl.Clear()
			textCtrl.write('{0:.1f}'.format( \
				self.particleSorter.flowVelocity * 1e6))
		if 'setDragHandle' in args or not args:
			center = self.particleSorter.isDraggingAtCenter
			if center:
				self.dragAtRadioBox.SetSelection(0)
			else:
				self.dragAtRadioBox.SetSelection(1)
	
	def onDragAtChange(self, event):
		newState = self.dragAtRadioBox.GetItemLabel( \
			self.dragAtRadioBox.GetSelection())
		if newState == 'center':
			center = True
		elif newState == 'contour':
			center = False
		self.particleSorter.setDragHandle(center)
	
	def onDefineSortingRegion(self, event):
		regions = self.particleSorter.cameraManager.regions
		self.particleSorter.setSortingRegion(regions['Sorting'])
		self.particleSorter.setImageProcessingRegion(regions['Image Processing'])
	
	def onSetBackground(self, event):
		self.particleSorter.cameraManager.setBackground()
	
	def onChangeDragDirection(self, event):
		newState = self.dragDirectionRadioBox.GetItemLabel( \
			self.dragDirectionRadioBox.GetSelection())
		if newState=='up':
			direction = 1
		elif newState=='down':
			direction = -1
		self.particleSorter.setDragDirection(direction)
		log('DragDirection set')
	
	def onChangeDragVelocities(self, event):
		vel = []
		text = self.minDragVelocityTextCtrl.GetLineText(0)
		if not text=='':
			vel.append(float(text)*1e-6)
		text = self.maxDragVelocityTextCtrl.GetLineText(0)
		if not text=='':
			vel.append(float(text)*1e-6)
		text = self.accDragVelocityTextCtrl.GetLineText(0)
		if not text=='':
			vel.append(float(text)*1e-6)
		self.particleSorter.setDragVelocities(vel)
	
	def onChangeFlowVelocity(self, event):
		text = self.flowVelocityTextCtrl.GetLineText(0)
		self.particleSorter.setFlowVelocity(float(text)*1e-6)
	
	def onAutoFlowVelocity(self, event):
		if self.autoFlowVelocityCheckBox.Get3StateValue() == 1:
			self.particleSorter.setFlowVelocity(None)
		else:
			self.particleSorter.setFlowVelocity(self.particleSorter.flowVelocity)
	
	def onImageProcessing(self, event):
		self.particleSorter.setImageProcessing( \
			on = self.imageProcessingButton.GetValue())
	
	def onClassifyParticle(self, event): 
		self.particleSorter.setClassification( \
			on = self.classifyParticleButton.GetValue())
		
	def onLocalizeParticle(self, event): 
		self.particleSorter.setLocalization( \
			on = self.localizeParticleButton.GetValue())
	
	def onDragParticles(self, event):
		self.particleSorter.setManipulation( \
			self.manipulateButton.GetValue())
	
	def onBrightfieldThresholdChange(self, event):
		type = event.GetEventType()
		if type == wx.wxEVT_COMMAND_TEXT_ENTER:
			self.particleSorter.setBrightfieldThreshold( \
				int(self.brightfieldThresholdTextCtrl.GetLineText(0)))
		elif type == wx.wxEVT_SCROLL_THUMBTRACK:
			self.particleSorter.setBrightfieldThreshold( \
				self.brightfieldThresholdSlider.GetValue())
	
	def onFluorescenceThresholdChange(self, event):
		type = event.GetEventType()
		if type == wx.wxEVT_COMMAND_TEXT_ENTER:
			self.particleSorter.setFluorescenceThreshold( \
				int(self.fluorescenceThresholdTextCtrl.GetLineText(0)))
		elif type == wx.wxEVT_SCROLL_THUMBTRACK:
			self.particleSorter.setFluorescenceThreshold( \
				self.fluorescenceThresholdSlider.GetValue())
	
	def onBrightfieldSizeThresholdChange(self, event):
		type = event.GetEventType()
		if type == wx.wxEVT_COMMAND_TEXT_ENTER:
			self.particleSorter.setBrightfieldSizeThreshold( \
				int(self.brightfieldSizeThresholdTextCtrl.GetLineText(0)))
		elif type == wx.wxEVT_SCROLL_THUMBTRACK:
			self.particleSorter.setBrightfieldSizeThreshold( \
				self.brightfieldSizeThresholdSlider.GetValue())
	
	def onFluorescenceSizeThresholdChange(self, event):
		type = event.GetEventType()
		if type == wx.wxEVT_COMMAND_TEXT_ENTER:
			self.particleSorter.setFluorescenceSizeThreshold( \
				int(self.fluorescenceSizeThresholdTextCtrl.GetLineText(0)))
		elif type == wx.wxEVT_SCROLL_THUMBTRACK:
			self.particleSorter.setFluorescenceSizeThreshold( \
				self.fluorescenceSizeThresholdSlider.GetValue())
	
	def onModeChange(self, evt):
		state = self.sortingModeRadioBox.GetSelection()
		if state == 0:
			self.particleSorter.setSortingMode('B')
		elif state == 1:
			self.particleSorter.setSortingMode('F')
		elif state == 2:
			self.particleSorter.setSortingMode('FB')
	
	def updateCounter(self):
		self.labelCount00.SetLabel(str( \
			self.particleSorter.particleCounter[0,0]))
		self.labelCount01.SetLabel(str( \
			self.particleSorter.particleCounter[0,1]))
		self.labelCount10.SetLabel(str( \
			self.particleSorter.particleCounter[1,0]))
		self.labelCount11.SetLabel(str( \
			self.particleSorter.particleCounter[1,1]))
	
	def onResetCounter(self, evt):
		self.particleSorter.resetParticleCounter()