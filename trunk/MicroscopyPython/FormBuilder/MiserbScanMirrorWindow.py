from MicroscopyPython.FormBuilder._MiserbScanMirrorWindow import _MiserbScanMirrorWindow
from MicroscopyPython.DataStructures import Wave 
from MicroscopyPython import Core
import numpy as N
#class for controlling the Miserb Scanning Process

class MiserbScanMirrorWindow(_MiserbScanMirrorWindow):
	def __init__(self,mirror,pos,mirrorGui = 0,title = 'Scan Control'):
		_MiserbScanMirrorWindow.__init__(self,None)
		
		#super class, to execute functions that are overwritten
		#e.g. self.Hide
		self._MiserbScanMirrorWindow = _MiserbScanMirrorWindow 
		
		if (type(pos)==type(())) and len(pos) == 2:
			self.Move(pos)
		
		self.SetTitle(title)
		
		self.mirror = mirror
		self.mirrorGui = mirrorGui
		self.numberOfAxes = self.mirror.numberOfAxes
		#setting startValues
		self.tc_frequencyValue = 1
		
		self.tc_startPointValues = [0,0]
		self.tc_endPointValues = [1,1]
		
		self.tc_frequency.SetValue(str(self.tc_frequencyValue ))
		
		self.tc_startPoints = [self.tc_startPoint_x,self.tc_startPoint_y]
		self.tc_endPoints	= [self.tc_endPoint_x,  self.tc_endPoint_y]
		
		for indx in range(self.numberOfAxes):
			self.tc_startPoints[indx].Enable()
			self.tc_endPoints[indx].Enable()
			self.tc_startPoints[indx].SetValue(str(self.tc_startPointValues[indx]))
			self.tc_endPoints[indx].SetValue(str(self.tc_endPointValues[indx]))
		#if self.mirrorGui:
			#self.bt_takeStartPoint.Enable()
			#self.bt_takeEndPoint.Enable()
				
		#self.tc_startPoint.SetValue(str(self.tc_startPointValue))
		#self.tc_endPoint.SetValue(str(self.tc_endPointValue))
		
			self.Show()
		
	def _changeValueIfFloat(self,oldValue,newValue):
		"""returns new Value as Float, if Possible"""
		try:
			return float(newValue)
		except:
			return oldValue
		
	def _setStartPoint(self,indx):
		value = self.tc_startPoints[indx].GetValue()
		self.tc_startPointValues[indx] = self._changeValueIfFloat(self.tc_startPointValues[indx],value)
		self.tc_startPoints[indx].SetValue(str(self.tc_startPointValues[indx]))
	
	def _setEndPoint(self,indx):
		value = self.tc_endPoints[indx].GetValue()
		self.tc_endPointValues[indx] = self._changeValueIfFloat(self.tc_endPointValues[indx],value)
		self.tc_endPoints[indx].SetValue(str(self.tc_endPointValues[indx]))
	
	
	def onScanFrequency( self, event ):
		value = self.tc_frequency.GetValue()
		self.tc_frequencyValue = self._changeValueIfFloat(self.tc_frequencyValue,value)
		self.tc_frequency.SetValue(str(self.tc_frequencyValue ))
		
	def onStartPoint_x( self, event ):
		self._setStartPoint(0)
	
	def onStartPoint_y( self, event ):
		self._setStartPoint(1)
		
	def onEndPoint_x( self, event ):
		self._setEndPoint(0)
	
	def onEndPoint_y( self, event ):
		self._setEndPoint(1)
		
	def onStart( self, event ):
		"""start Scan, if Mirror is open0
			at the moment only lineary scans are supported"""
		
		Core.info("Start Scan")
		
		if self.mirror.opened:
			self.mirror.stopWaveForm()
			# conversion into m
			amplitude = N.array([[(self.tc_endPointValues[0] - self.tc_startPointValues[0])/2/1.e6],\
						[(self.tc_endPointValues[1] - self.tc_startPointValues[1])/2/1.e6]])
			offset = N.array([[(self.tc_endPointValues[0] + self.tc_startPointValues[0])/2/1.e6],\
						[(self.tc_endPointValues[1] + self.tc_startPointValues[1])/2/1.e6]])
			self.scanPositioner(self.tc_frequencyValue, amplitude, offset, fun='linear')
		#return
	
	def onStop( self, event ):
		"""stops Scan"""
		
		Core.info("Start Scan")
		self.mirror.stopWaveForm()
		#execfile('D:/Programming/__MicPy_Scripts/stopGalvoScan.pys')
		#return
	
	def Disable(self):
		"""executes the Gui.Hide function, but also stops any mirror-moving 
			initiated by this gui-window!"""
		self.mirror.stopWaveForm()
		self._MiserbScanMirrorWindow.Disable(self)
		
	def onTakeStartPoint( self, event ):
		"""takes as StartPoint actual mirror Position"""
		startValues = self.mirrorGui.getPositionValues()
		if len(startValues)>= self.numberOfAxes:
			for indx in range(self.numberOfAxes):
				self.tc_startPointValues[indx] = self._changeValueIfFloat(self.tc_startPointValues[indx],startValues[indx])
				self.tc_startPoints[indx].SetValue(str(self.tc_startPointValues[indx]))
				
	def onTakeEndPoint( self, event ):
		"""takes as EndPoint actual mirror Position"""
		endValues = self.mirrorGui.getPositionValues()
		if len(endValues)>= self.numberOfAxes:
			for indx in range(self.numberOfAxes):
				self.tc_endPointValues[indx] = self._changeValueIfFloat(self.tc_endPointValues[indx],endValues[indx])
				self.tc_endPoints[indx].SetValue(str(self.tc_endPointValues[indx]))
	
	

	def scanPositioner(self, frequency, amplitude, offset, fun='linear'):
		""" Scans the mirror sinusoidally
		Units:
		frequency in Hz
		amplitude in m
		offset in m
		"""
		
		PositionerToScan = self.mirror
		
		
		"""
		# OLD ->  may result in errors when stopping ScanWindow
		
		sampleNum=1000
		dt=1/float(frequency)/sampleNum
		
		if (fun=='linear'):
			step = (N.arange(sampleNum) / (sampleNum/2) - 0.5) * 2.0 * amplitude
			scanData = N.array(step * (N.mod(N.arange(sampleNum)/float(sampleNum/2.),1.)*2.-1.) + offset)
		elif (fun=='sinusoidal'):
			scanData = N.array(N.sin(N.arange(sampleNum)/float(sampleNum)*2*N.pi) * amplitude + offset)
		
		
		scanDataWave = Wave.Wave(scanData, ['x','y'], [0.0], [dt], ['t'])
		PositionerToScan.outputWave(scanDataWave)
		"""
		
		#Core.info('amplitude: ' + str(amplitude) + 'offset: ' + str(offset) )
		
		
		sampleNum = PositionerToScan.sampleRate # num of samples for 1 second
		
		if (fun=='linear'):	#triangle wave
			
			sampleNum = PositionerToScan.sampleRate/float(frequency)
			scanData = (N.arange(sampleNum)/float(sampleNum) - 0.5 )*2*N.abs(amplitude) + offset
			
			"""
			dT = sampleNum/float(frequency)	# num of samples per period
			scanData = N.abs(N.mod(N.arange(sampleNum),dT)/float(dT) - 0.5)*4*amplitude \
						- amplitude + offset
			"""					
		elif (fun=='sinusoidal'): #sinus wave
			scanData  = N.array(amplitude * N.sin(N.arange(sampleNum)/ \
												sampleNum*2*N.pi*frequency) + offset)
				
		if scanData.shape[0] > PositionerToScan.numberOfAxes:
			PositionerToScan.setWaveForm(scanData[0:scanData.shape[0]-PositionerToScan.numberOfAxes])
		else:
			PositionerToScan.setWaveForm(scanData)
		
	
	def update(self,*args):
		"""dummy function, that provides no functionality besides being there for compatibilty issues with
		other GUI-Window. In the Control-Elements of this GUI is nothing, that has to be up to date..."""
		return
			
			