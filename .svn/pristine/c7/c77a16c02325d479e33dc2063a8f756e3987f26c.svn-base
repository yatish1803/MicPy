
from MicroscopyPython.wxGlade._StatisticsControlWindow import \
	_StatisticsControlWindow
import MicroscopyPython as M
import numpy as N

		
class StatisticsControlWindow(_StatisticsControlWindow):
	def __init__(self, statisticsManager, pos):
		_StatisticsControlWindow.__init__(self, \
			parent = M.getShell(), pos = pos)
		
		self.statisticsManager = statisticsManager
		self.statisticsManager.controlWindow = self
		
		self.updateHistogram2dSetupsList()
		
		self.histogram2dSetupNameComboBox.SetSelection(0)
		
		self.updateHistogram2dParameters()
		self.updatePsdParams()
		
		self.Show()
		
		from MicroscopyPython.wxGlade.SharedDialogs import setupTodoItemsListCtrl
		setupTodoItemsListCtrl(self.todoItemsListCtrl)
		self.rebuildTodoItemsListCtrl()
	
	def onStateChange(self, evt):
		newState = self.stateRadioBox.GetItemLabel( \
			self.stateRadioBox.GetSelection())
		self.statisticsManager.setState(newState, \
			waitForStateReached = False, \
			updateGUI = False)
	
	def onActionSelection(self, evt):
		state = self.scalarCheckBox.Get3StateValue() == 1
		self.statisticsManager.switchOnTodoItems( \
			['generateScalarStatistics', 'displayScalarStatistics'], \
			state)
		
		for control, item in [
		 [self.computeHistogramCheckBox, 'generateHistograms2d'],
		 [self.displayHistogramCheckBox, 'displayHistograms2d'],
		 [self.computeSpectraCheckBox, 'generateSpectra'],
		 [self.displaySpectraCheckBox, 'displaySpectra']]:
			state = control.Get3StateValue() == 1
			self.statisticsManager.switchOnTodoItems([item], state)
	
	def onLongTermChange(self, evt):
		longTerm = float(self.longTermTextCtrl.GetValue())
		self.statisticsManager.setLongTerm(longTerm, updateGUI = False)	
	
	def updateHistogram2dSetupsList(self):
		self.histogram2dSetupNameComboBox.AppendItems( \
			self.statisticsManager.histogramSetups2d.keys())
	
	def updateHistogram2dParameters(self):
		name = self.histogram2dSetupNameComboBox.GetValue()
		if name == "":
			return
		
		setup = self.statisticsManager.histogramSetups2d[name]
		
		updateList = [
			[self.histogram2dSetupCh0TextCtrl, setup['channels'][0]],
			[self.histogram2dSetupCh1TextCtrl, setup['channels'][1]],
			[self.histogram2dSetupBinsTextCtrl, setup['bins']],
			[self.histogram2dSetupRangeLow0TextCtrl, \
			'%.3f' % setup['ranges'][0][0]],
			[self.histogram2dSetupRangeHigh0TextCtrl, \
			'%.3f' % setup['ranges'][0][1]],
			[self.histogram2dSetupRangeLow1TextCtrl, \
			'%.3f' % setup['ranges'][1][0]],
			[self.histogram2dSetupRangeHigh1TextCtrl, \
			'%.3f' % setup['ranges'][1][1]],
			[self.histogram2dSetupAveragingTextCtrl, \
			'%.3f' % setup['averaging']]]
		
		for element, content in updateList:
			element.Clear()
			element.write(str(content))
	
	def onSelectHistogram2dSetup(self, evt):
		self.updateHistogram2dParameters()
	
	def onChangeHistogram2dSetup(self, evt):
		name = self.histogram2dSetupNameComboBox.GetValue()
		
		channels = [ \
			int(self.histogram2dSetupCh0TextCtrl.GetLineText(0)),
			int(self.histogram2dSetupCh1TextCtrl.GetLineText(0))]
		
		bins = int(self.histogram2dSetupBinsTextCtrl.GetLineText(0))
		
		ranges = [[float( \
			self.histogram2dSetupRangeLow0TextCtrl.GetLineText(0)), 
			float( \
			self.histogram2dSetupRangeHigh0TextCtrl.GetLineText(0))],
			[float( \
			self.histogram2dSetupRangeLow1TextCtrl.GetLineText(0)),
			float( \
			self.histogram2dSetupRangeHigh1TextCtrl.GetLineText(0))]]
		
		averaging = \
			float(self.histogram2dSetupAveragingTextCtrl.GetLineText(0))
		
		self.statisticsManager.setHistogram2d(name, updateGUI = False, \
			channels = channels, bins = bins, ranges = ranges, \
			averaging = averaging)
	
	def onHistogram2dAutorange(self, evt):
		name = self.histogram2dSetupNameComboBox.GetValue()
		self.statisticsManager.autoRangeHistogram2d(name, \
			updateGUI = True)
	
	def onExpandFirstChannel(self, evt):
		name = self.histogram2dSetupNameComboBox.GetValue()
		self.statisticsManager.expandHistogramRanges2d(name, 0, \
			updateGUI = True)
	
	def onExpandSecondChannel(self, evt):
		name = self.histogram2dSetupNameComboBox.GetValue()
		self.statisticsManager.expandHistogramRanges2d(name, 1, \
			updateGUI = True)
	
	def onSetPsdParams(self, evt):
		nFFT = 2 ** self.psdNFFTSpinCtrl.GetValue() 
		averaging = float(self.psdAveragingTextCtrl.GetLineText(0))
		
		self.statisticsManager.setPsdParams(nFFT = nFFT, \
			averaging = averaging, updateGUI = False)
	
	def updatePsdParams(self):
		nFFT = self.statisticsManager.psdSetup['nFFT']
		log = N.round(N.log2(nFFT))
		self.psdNFFTSpinCtrl.SetValue(log)
		
		averaging = self.statisticsManager.psdSetup['averaging']
		self.psdAveragingTextCtrl.Clear()
		self.psdAveragingTextCtrl.write(str(averaging))
	
	def rebuildTodoItemsListCtrl(self):
		self.todoItemsListCtrl.ClearAll()
		for i, item, image in self.statisticsManager.iterTodoOftenList():
			self.todoItemsListCtrl.InsertStringItem(i, item, image)
