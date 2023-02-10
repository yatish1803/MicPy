from _StedMiserbControlWindow import _StedMiserbControlWindow
import numpy as N
import wx


class StedMiserbControlWindow(_StedMiserbControlWindow):
	
	def __init__(self, parent, microscope, pos = wx.DefaultPosition):
		
		_StedMiserbControlWindow.__init__(self, parent)
		
		self.mic = microscope
		self.mic.controlWindow = self
		self.mic.updateGUI = True
		
		#Init Laser Control
		self.sl_smLaserExPower.SetMin(int(self.mic.excLaser.minPower*1E3))
		self.sl_smLaserExPower.SetMax(int(self.mic.excLaser.maxPower*1E3))
		self.sl_smLaserStedPower.SetMin(int(self.mic.stedLaser.minPower*1E3))
		self.sl_smLaserStedPower.SetMax(int(self.mic.stedLaser.maxPower*1E3))


		self.SetPosition(pos)
		self.Show()
		self.update()
		
	#----------------- Laser Controls -----------------#
	def onSmLaserExOpen(self, event):
		self.mic.setLaserOpen('ex', self.cb_smLaserExOpen.GetValue())
		
	def onSmLaserExOn(self, event):
		self.mic.setLaserOn('ex', self.cb_smLaserExOn.GetValue())
		
	def onSmLaserStedOpen(self, event):
		self.mic.setLaserOpen('sted', self.cb_smLaserStedOpen.GetValue())
		
	def onSmLaserStedOn(self, event):
		self.mic.setLaserOn('sted', self.cb_smLaserStedOn.GetValue())
		
	def onSmLaserExPowerSlide(self, event):
		self.mic.setLaserPower('ex', self.sl_smLaserExPower.GetValue()*1E-3)
		
	def onSmLaserExPowerText(self, event):
		self.mic.setLaserPower('ex', float(self.tc_smLaserExPower.GetValue())*1E-3)
		
	def onSmLaserStedPowerSlide(self, event):
		self.mic.setLaserPower('sted', self.sl_smLaserStedPower.GetValue()*1E-3)
				
	def onSmLaserStedPowerText(self, event):
		self.mic.setLaserPower('sted', float(self.tc_smLaserStedPower.GetValue())*1E-3)
		
	
	#----------------- Hologram Control -----------------#
	
	def onSmHpExBlockbySLM(self, event):
		self.mic.setBlockLaserBySLM(self.cb_smHpExBlockbySLM.GetValue(), \
				self.cb_smHpStedBlockbySLM.GetValue(),self.cb_smApplyCorrHolo.GetValue())
		
	def onSmHpStedBlockbySLM(self, event):
		self.mic.setBlockLaserBySLM(self.cb_smHpExBlockbySLM.GetValue(), \
				self.cb_smHpStedBlockbySLM.GetValue(),self.cb_smApplyCorrHolo.GetValue())
		
	def onSmHpExType(self, event):
		self.mic.setHoloPar('ex','type', self.c_smHpExType.GetStringSelection(), \
			self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
		
	def onSmHpStedType(self, event):
		self.mic.setHoloPar('sted','type', self.c_smHpStedType.GetStringSelection(), \
			self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
		
	def onSmHpExCenterX(self, event):
		try:
			center = (int(self.tc_smHpExCenterX.GetValue()), \
					int(self.tc_smHpExCenterY.GetValue()) )
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','center',center, \
						self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','center',center, False)
		except ValueError:
			self.update('Holograms')
		
	def onSmHpExCenterY(self, event):
		try:
			center = (int(self.tc_smHpExCenterX.GetValue()), \
					int(self.tc_smHpExCenterY.GetValue()) )
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','center',center, \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','center',center, False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpStedCenterX(self, event):
		try:
			center = (int(self.tc_smHpStedCenterX.GetValue()), \
					int(self.tc_smHpStedCenterY.GetValue()) )
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','center',center,\
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','center',center, False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpStedCenterY(self, event):
		try:
			center = (int(self.tc_smHpStedCenterX.GetValue()), \
					int(self.tc_smHpStedCenterY.GetValue()) )
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','center',center,\
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','center',center, False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpExPx(self, event):
		try:
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','px', float(self.tc_smHpExPx.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','px', float(self.tc_smHpExPx.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
		
	def onSmHpExPy(self, event):
		try:
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','py', float(self.tc_smHpExPy.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','py', float(self.tc_smHpExPy.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
		
	def onSmHpStedPx(self, event):
		try:
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','px', float(self.tc_smHpStedPx.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','px', float(self.tc_smHpStedPx.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
		
	def onSmHpStedPy(self, event):
		try:
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','py', float(self.tc_smHpStedPy.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','py', float(self.tc_smHpStedPy.GetValue()), \
					False)			
		except ValueError:
			self.update('Holograms')
			
	def onSmHpExOffset(self, event):
		try:
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','offset', float(self.tc_smHpExOffset.GetValue())*N.pi, \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','offset', float(self.tc_smHpExOffset.GetValue())*N.pi, \
					False)	
		except ValueError:
			self.update('Holograms')
		
	def onSmHpStedOffset(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','offset', float(self.tc_smHpStedOffset.GetValue())*N.pi, \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','offset', float(self.tc_smHpStedOffset.GetValue())*N.pi, \
					False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpExPAx(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','pAx', int(self.tc_smHpExPAx.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','pAx', int(self.tc_smHpExPAx.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpStedPAx(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','pAx', int(self.tc_smHpStedPAx.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','pAx', int(self.tc_smHpStedPAx.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpExRi(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','rI', int(self.tc_smHpExRi.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','rI', int(self.tc_smHpExRi.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
		
	def onSmHpExRo(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','rO', int(self.tc_smHpExRo.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','rO', int(self.tc_smHpExRo.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpStedRi(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','rI', int(self.tc_smHpStedRi.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','rI', int(self.tc_smHpStedRi.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
		
	def onSmHpStedRo(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','rO', int(self.tc_smHpStedRo.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','rO', int(self.tc_smHpStedRo.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpExCharge(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','charge', int(self.tc_smHpExCharge.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','charge', int(self.tc_smHpExCharge.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
	
	def onSmHpStedCharge(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','charge', int(self.tc_smHpStedCharge.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','charge', int(self.tc_smHpStedCharge.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpExLensPhase(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','phase', float(self.tc_smHpExLensPhase.GetValue())*N.pi, \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','phase', float(self.tc_smHpExLensPhase.GetValue())*N.pi, \
					False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpStedLensPhase(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','phase', float(self.tc_smHpStedLensPhase.GetValue())*N.pi, \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','phase', float(self.tc_smHpStedLensPhase.GetValue())*N.pi, \
					False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpExRLens(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','rLens', float(self.tc_smHpExRLens.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','rLens', float(self.tc_smHpExRLens.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
						
	def onSmHpStedRLens(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','rLens', float(self.tc_smHpStedRLens.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','rLens', float(self.tc_smHpStedRLens.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpExRMask(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','rMask', float(self.tc_smHpExRMask.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','rMask', float(self.tc_smHpExRMask.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpStedRMask(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','rMask', float(self.tc_smHpStedRMask.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','rMask', float(self.tc_smHpStedRMask.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpExRlp(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','rLP', float(self.tc_smHpExRlp.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','rLP', float(self.tc_smHpExRlp.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpStedRlp(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','rLP', float(self.tc_smHpStedRlp.GetValue()), \
					self.cb_smHpAutoApply.GetValue(),self.cb_smApplyCorrHolo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','rLP', float(self.tc_smHpStedRlp.GetValue()), \
					False)
		except ValueError:
			self.update('Holograms')
			
	def onSmHpGenerate(self, event):
		self.mic.genHolos(True, self.cb_smApplyCorrHolo.GetValue())		
	
	
	#----------------- Alignment -----------------#
	
	def onAlXZAvgFrames(self, event):
		try: 
			self.mic.setAutoAlignPar('xz', 'avgFrames', \
						int(self.tc_smAlXZAvgFrames.GetValue()))
		except ValueError:
			self.update('AutoAlign')
			
	def onAlYZAvgFrames(self, event):
		try: 
			self.mic.setAutoAlignPar('yz', 'avgFrames', \
						int(self.tc_smAlYZAvgFrames.GetValue()))
		except ValueError:
			self.update('AutoAlign')
			
	def onAlXZAvgMapping(self, event):
		try: 
			self.mic.setAutoAlignPar('xz', 'avgForMapping', \
						int(self.tc_smAlXZAvgMapping.GetValue()))
		except:
			self.update('AutoAlign')
			
	def onAlYZAvgMapping(self, event):
		try: 
			self.mic.setAutoAlignPar('yz', 'avgForMapping', \
						int(self.tc_smAlYZAvgMapping.GetValue()))
		except:
			self.update('AutoAlign')
			
	def onAlXZIterations(self, event):
		try: 
			self.mic.setAutoAlignPar('xz', 'maxIterations', \
						int(self.tc_smAlXZIterations.GetValue()))
		except:
			self.update('AutoAlign')
			
	def onAlYZIterations(self, event):
		try: 
			self.mic.setAutoAlignPar('yz', 'maxIterations', \
						int(self.tc_smAlYZIterations.GetValue()))
		except:
			self.update('AutoAlign')
			
	def onAlXZIntThresh(self, event):
		try: 
			self.mic.setAutoAlignPar('xz', 'intThresh', \
						float(self.tc_smAlXZIntThresh.GetValue()))
		except:
			self.update('AutoAlign')
			
	def onAlYZContThresh(self, event):
		try: 
			self.mic.setAutoAlignPar('yz', 'contrastThresh', \
						float(self.tc_smAlYZContThresh.GetValue()))
		except:
			self.update('AutoAlign')
			
	def onAlYZfMin(self, event):
		try: 
			self.mic.setAutoAlignPar('yz', 'fMin', \
						1/float(self.tc_smAlYZfMin.GetValue()))
		except:
			self.update('AutoAlign')
	
	def onAlYZyScanRange(self, event):
		try: 
			self.mic.setAutoAlignPar('yz', 'yScanRange', \
						float(self.tc_smAlYZyScanRange.GetValue()))
		except:
			self.update('AutoAlign')
			
	def onAlYZfMax(self, event):
		try: 
			self.mic.setAutoAlignPar('yz', 'fMax', \
						1/float(self.tc_smAlYZfMax.GetValue()))
		except:
			self.update('AutoAlign')
			
	def onAlXZGetCMEx(self, event):
		self.mic.autoAlignXZGetTiltAndCent('ex')
		
	def onAlXZGetCMSted(self, event):
		self.mic.autoAlignXZGetTiltAndCent('sted')
		
	def onAlXZAutoAlEx(self, event):
		self.mic.autoAlignXZTilt('ex')
		
	def onAlXZAutoAlSted(self, event):
		self.mic.autoAlignXZTilt('Sted')
		
		
	def onAlYZGetCMEx(self, event):
		self.mic.autoAlignYZGetTiltAndCent('ex')
		
	def onAlYZGetCMSted(self, event):
		self.mic.autoAlignYZGetTiltAndCent('sted')
		
	def onAlYZAutoAlEx(self, event):
		self.mic.autoAlignYZTilt('ex')
		
	def onAlYZAutoAlSted(self, event):
		self.mic.autoAlignYZTilt('Sted')
		
	def onAlYZSliceStack(self, event):
		self.mic.autoAlignYZSliceImgStack()
		
	def onAlAbort(self, event):
		self.mic.stopAutoAlign = True
			
	
	

	#----------------- Update -----------------#
	
	def update(self, *args):
				
		if 'Laser' in args or args==():			
			self.cb_smLaserExOpen.SetValue(self.mic.excLaser.serOpen)
			self.cb_smLaserExOn.SetValue(bool(self.mic.excLaser.getLaserOnOffState()))
			self.sl_smLaserExPower.SetValue(int(self.mic.excLaser.getLaserPower()*1E3))
			self.tc_smLaserExPower.ChangeValue(str(self.mic.excLaser.getLaserPower()*1E3))
			self.cb_smLaserExOn.Enable(self.mic.excLaser.serOpen)
			self.sl_smLaserExPower.Enable(bool(self.mic.excLaser.getLaserOnOffState()))
			self.tc_smLaserExPower.Enable(bool(self.mic.excLaser.getLaserOnOffState()))
			
			self.cb_smLaserStedOpen.SetValue(self.mic.stedLaser.serOpen)
			self.cb_smLaserStedOn.SetValue(bool(self.mic.stedLaser.getLaserOnOffState()))
			self.sl_smLaserStedPower.SetValue(int(self.mic.stedLaser.getLaserPower()*1E3))
			self.tc_smLaserStedPower.ChangeValue(str(self.mic.stedLaser.getLaserPower()*1E3))
			self.cb_smLaserStedOn.Enable(self.mic.stedLaser.serOpen)
			self.sl_smLaserStedPower.Enable(bool(self.mic.stedLaser.getLaserOnOffState()))
			self.tc_smLaserStedPower.Enable(bool(self.mic.stedLaser.getLaserOnOffState()))
			
		if 'Holograms' in args or args==(): 
			self.cb_smHpExBlockbySLM.SetValue(self.mic.hpExSlmBlocked)
			self.c_smHpExType.SetStringSelection(self.mic.hpEx.type)
			self.tc_smHpExCenterX.ChangeValue(str(self.mic.hpEx.center[0]))
			self.tc_smHpExCenterY.ChangeValue(str(self.mic.hpEx.center[1]))
			self.tc_smHpExPx.ChangeValue(str(self.mic.hpEx.px))
			self.tc_smHpExPy.ChangeValue(str(self.mic.hpEx.py))
			self.tc_smHpExOffset.ChangeValue(str(self.mic.hpEx.offset/N.pi))
			self.tc_smHpExPAx.ChangeValue(str(self.mic.hpEx.pAx))
			self.tc_smHpExRi.ChangeValue(str(self.mic.hpEx.rI))
			self.tc_smHpExRo.ChangeValue(str(self.mic.hpEx.rO))
			self.tc_smHpExCharge.ChangeValue(str(self.mic.hpEx.charge))
			self.tc_smHpExLensPhase.ChangeValue(str(self.mic.hpEx.phase/N.pi))
			self.tc_smHpExRLens.ChangeValue(str(self.mic.hpEx.rLens))
			self.tc_smHpExRMask.ChangeValue(str(self.mic.hpEx.rMask))
			self.tc_smHpExRlp.ChangeValue(str(self.mic.hpEx.rLP))
			
			self.cb_smHpStedBlockbySLM.SetValue(self.mic.hpStedSlmBlocked)
			self.c_smHpStedType.SetStringSelection(self.mic.hpSted.type)
			self.tc_smHpStedCenterX.ChangeValue(str(self.mic.hpSted.center[0]))
			self.tc_smHpStedCenterY.ChangeValue(str(self.mic.hpSted.center[1]))
			self.tc_smHpStedPx.ChangeValue(str(self.mic.hpSted.px))
			self.tc_smHpStedPy.ChangeValue(str(self.mic.hpSted.py))
			self.tc_smHpStedOffset.ChangeValue(str(self.mic.hpSted.offset/N.pi))
			self.tc_smHpStedPAx.ChangeValue(str(self.mic.hpSted.pAx))
			self.tc_smHpStedRi.ChangeValue(str(self.mic.hpSted.rI))
			self.tc_smHpStedRo.ChangeValue(str(self.mic.hpSted.rO))
			self.tc_smHpStedCharge.ChangeValue(str(self.mic.hpSted.charge))
			self.tc_smHpStedLensPhase.ChangeValue(str(self.mic.hpSted.phase/N.pi))
			self.tc_smHpStedRLens.ChangeValue(str(self.mic.hpSted.rLens))
			self.tc_smHpStedRMask.ChangeValue(str(self.mic.hpSted.rMask))
			self.tc_smHpStedRlp.ChangeValue(str(self.mic.hpSted.rLP))
			
		if 'AutoAlign' in args or args==():
			if self.mic.autoAlignXZPar["alignmentRunning"] or self.mic.autoAlignYZPar["alignmentRunning"] \
				or self.mic.autoAlignXZPar["getTCRunning"] or self.mic.autoAlignYZPar["getTCRunning"]:
				self.t_smAlRunning.SetLabel("!! Alignment Running !!".upper())
				self.t_smAlRunning.SetBackgroundColour((255,100,0))
				self.t_smAlRunning.SetForegroundColour((255,255,255))
				font = self.t_smAlRunning.GetFont()
				font.SetWeight(wx.BOLD)
				self.t_smAlRunning.SetFont(font)
			else:
				self.t_smAlRunning.SetLabel("Alignment not Running".lower())  
				self.t_smAlRunning.SetBackgroundColour((218,208,200))
				self.t_smAlRunning.SetForegroundColour((0,0,0))
				font = self.t_smAlRunning.GetFont()
				font.SetWeight(wx.NORMAL)
				self.t_smAlRunning.SetFont(font)
			self.t_smAlRunning.Refresh()
						
			self.tc_smAlXZAvgFrames.SetValue(str(self.mic.autoAlignXZPar["avgFrames"]))
			self.tc_smAlXZAvgMapping.SetValue(str(self.mic.autoAlignXZPar["avgForMapping"]))
			self.tc_smAlXZIterations.SetValue(str(self.mic.autoAlignXZPar["maxIterations"]))
			self.tc_smAlXZIntThresh.SetValue(str(self.mic.autoAlignXZPar["intThresh"]))
			self.tc_smAlXZCentEx.SetValue(str(self.mic.autoAlignXZPar["centEx"]))
			self.tc_smAlXZCentSted.SetValue(str(self.mic.autoAlignXZPar["centSted"]))
			if self.mic.autoAlignXZPar["slopeEx"] is not None:
				self.tc_smAlXZSlopeEx.SetValue(str(self.mic.autoAlignXZPar["slopeEx"]*1E3))
			else:
				self.tc_smAlXZSlopeEx.SetValue(str(None))
			if self.mic.autoAlignXZPar["slopeSted"] is not None:
				self.tc_smAlXZSlopeSted.SetValue(str(self.mic.autoAlignXZPar["slopeSted"]*1E3))
			else:
				self.tc_smAlXZSlopeSted.SetValue(str(None))
				
			self.tc_smAlYZAvgFrames.SetValue(str(self.mic.autoAlignYZPar["avgFrames"]))
			self.tc_smAlYZAvgMapping.SetValue(str(self.mic.autoAlignYZPar["avgForMapping"]))
			self.tc_smAlYZIterations.SetValue(str(self.mic.autoAlignYZPar["maxIterations"]))
			self.tc_smAlYZyScanRange.SetValue(str(self.mic.autoAlignYZPar["yScanRange"]))
			self.tc_smAlYZfMin.SetValue(str(1/self.mic.autoAlignYZPar["fMin"]))
			self.tc_smAlYZfMax.SetValue(str(1/self.mic.autoAlignYZPar["fMax"]))
			self.tc_smAlYZContThresh.SetValue(str(self.mic.autoAlignYZPar["contrastThresh"]))
			self.tc_smAlYZCentEx.SetValue(str(self.mic.autoAlignYZPar["centEx"]))
			self.tc_smAlYZCentSted.SetValue(str(self.mic.autoAlignYZPar["centSted"]))
			if self.mic.autoAlignYZPar["slopeEx"] is not None:
				self.tc_smAlYZSlopeEx.SetValue(str(self.mic.autoAlignYZPar["slopeEx"]*1E3))
			else:
				self.tc_smAlYZSlopeEx.SetValue(str(None))
			if self.mic.autoAlignYZPar["slopeSted"] is not None:
				self.tc_smAlYZSlopeSted.SetValue(str(self.mic.autoAlignYZPar["slopeSted"]*1E3))
			else:
				self.tc_smAlYZSlopeSted.SetValue(str(None))
				
			
			
			