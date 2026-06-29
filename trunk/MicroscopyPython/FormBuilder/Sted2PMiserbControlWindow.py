from _Sted2PMiserbControlWindow import _Sted2PMiserbControlWindow
import decimal
import numpy as N
import wx
from MicroscopyPython.Core import info

class Sted2PMiserbControlWindow(_Sted2PMiserbControlWindow):
	
	def __init__(self, parent, microscope, pos = wx.DefaultPosition):
		
		_Sted2PMiserbControlWindow.__init__(self, parent)
		
		self.mic = microscope
		self.mic.controlWindow = self
		self.mic.measHoloCtrl.controlWindow = self
		self.mic.updateGUI = True
		
		#Init Laser Control
		self.sl_smLaserExPower.SetMin(int(self.mic.excLaser.minPower*1E3))
		self.sl_smLaserExPower.SetMax(int(self.mic.excLaser.maxPower*1E3))
		self.sl_smLaserStedPower.SetMin(int(self.mic.stedLaser.minCurrent))
		self.sl_smLaserStedPower.SetMax(int(self.mic.stedLaser.maxCurrent))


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
		self.mic.setLaserPower('sted', self.sl_smLaserStedPower.GetValue())#*1E-3)
				
	def onSmLaserStedPowerText(self, event):
		self.mic.setLaserPower('sted', float(self.tc_smLaserStedPower.GetValue()))#*1E-3)
		
	def onToggelShutter(self, event):
		if not self.mic.shutter._isOpen:
			self.mic.shutter.open()
			self.m_ShutterInfo.SetLabel(' --- Shutter open ---')
		elif self.mic.shutter._isOpen:
			self.mic.shutter.close()
			self.m_ShutterInfo.SetLabel('--- Shutter closed ---')
		
	
	#----------------- Hologram Control -----------------#
	
	def onSmHpExBlockbySLM(self, event):
		self.mic.setBlockLaserBySLM(self.cb_smHpExBlockbySLM.GetValue(), \
				self.cb_smHpStedBlockbySLM.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
		
	def onSmHpStedBlockbySLM(self, event):
		self.mic.setBlockLaserBySLM(self.cb_smHpExBlockbySLM.GetValue(), \
				self.cb_smHpStedBlockbySLM.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
		
	def onSmHp2PBlockbySLM(self, event):
		self.mic.setBlock2PLaserBySLM(self.cb_smHp2PBlockbySLM.GetValue(), \
				self.cb_smApplyCorrHoloHo.GetValue())
		
	def onSmHpExType(self, event):
		self.mic.setHoloPar('ex','type', self.c_smHpExType.GetStringSelection(), \
			self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
		
	def onSmHpStedType(self, event):
		self.mic.setHoloPar('sted','type', self.c_smHpStedType.GetStringSelection(), \
			self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
		
	def onSmHp2PType(self, event):
		self.mic.setHoloPar('TwoP','type', self.c_smHp2PType.GetStringSelection(), \
			self.cb_smHpAutoApplyHo.GetValue(),self.cb_smApplyCorrHoloHo.GetValue())
		
	def onSmHpExCenterX(self, event):
		try:
			"""
			center = [ int(self.tc_smHpExCenterX.GetValue()), \
					int(self.tc_smHpExCenterY.GetValue()) ]"""
			center = [ float(self.tc_smHpExCenterX.GetValue()), \
					float(self.tc_smHpExCenterY.GetValue()) ]
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','center',center, \
						self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','center',center, False)
		except ValueError:
			self.update('HoloPars')
		
	def onSmHpExCenterY(self, event):
		try:
			"""
			center = [ int(self.tc_smHpExCenterX.GetValue()), \
					int(self.tc_smHpExCenterY.GetValue()) ]"""
			center = [ float(self.tc_smHpExCenterX.GetValue()), \
					float(self.tc_smHpExCenterY.GetValue()) ]
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','center',center, \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','center',center, False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpStedCenterX(self, event):
		try:
			"""
			center = [ int(self.tc_smHpStedCenterX.GetValue()), \
					int(self.tc_smHpStedCenterY.GetValue()) ]"""
			center = [ float(self.tc_smHpStedCenterX.GetValue()), \
					float(self.tc_smHpStedCenterY.GetValue()) ]
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','center',center,\
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','center',center, False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpStedCenterY(self, event):
		try:
			"""center = [ int(self.tc_smHpStedCenterX.GetValue()), \
					int(self.tc_smHpStedCenterY.GetValue()) ]"""
			center = [ float(self.tc_smHpStedCenterX.GetValue()), \
					float(self.tc_smHpStedCenterY.GetValue()) ]
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','center',center,\
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','center',center, False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHp2PCenterX(self, event):
		try:
			center = [ float(self.tc_smHp2PCenterX.GetValue()), \
					float(self.tc_smHp2PCenterY.GetValue()) ]
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('TwoP','center',center, \
						self.cb_smHpAutoApplyHo.GetValue(),self.cb_smApplyCorrHoloHo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('TwoP','center',center, False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHp2PCenterY(self, event):
		try:
			center = [ float(self.tc_smHp2PCenterX.GetValue()), \
					float(self.tc_smHp2PCenterY.GetValue()) ]
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('TwoP','center',center, \
						self.cb_smHpAutoApplyHo.GetValue(),self.cb_smApplyCorrHoloHo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('TwoP','center',center, False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpExPx(self, event):
		try:
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','px', float(self.tc_smHpExPx.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','px', float(self.tc_smHpExPx.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
		
	def onSmHpExPy(self, event):
		try:
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','py', float(self.tc_smHpExPy.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','py', float(self.tc_smHpExPy.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
		
	def onSmHpStedPx(self, event):
		try:
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','px', float(self.tc_smHpStedPx.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','px', float(self.tc_smHpStedPx.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
		
	def onSmHpStedPy(self, event):
		try:
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','py', float(self.tc_smHpStedPy.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','py', float(self.tc_smHpStedPy.GetValue()), \
					False)			
		except ValueError:
			self.update('HoloPars')
			
	def onSmHp2PPx(self, event):
		try:
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('TwoP','px', float(self.tc_smHp2PPx.GetValue()), \
					self.cb_smHpAutoApplyHo.GetValue(),self.cb_smApplyCorrHoloHo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('TwoP','px', float(self.tc_smHp2PPx.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
		
	def onSmHp2PPy(self, event):
		try:
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('TwoP','py', float(self.tc_smHp2PPy.GetValue()), \
					self.cb_smHpAutoApplyHo.GetValue(),self.cb_smApplyCorrHoloHo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('TwoP','py', float(self.tc_smHp2PPy.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpExOffset(self, event):
		try:
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','offset', float(self.tc_smHpExOffset.GetValue())*N.pi, \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','offset', float(self.tc_smHpExOffset.GetValue())*N.pi, \
					False)	
		except ValueError:
			self.update('HoloPars')
		
	def onSmHpStedOffset(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','offset', float(self.tc_smHpStedOffset.GetValue())*N.pi, \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','offset', float(self.tc_smHpStedOffset.GetValue())*N.pi, \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHp2POffset(self, event):
		try:
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('TwoP','offset', float(self.tc_smHp2POffset.GetValue())*N.pi, \
					self.cb_smHpAutoApplyHo.GetValue(),self.cb_smApplyCorrHoloHo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('TwoP','offset', float(self.tc_smHp2POffset.GetValue())*N.pi, \
					False)	
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpExPAx(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','pAx', float(self.tc_smHpExPAx.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','pAx', float(self.tc_smHpExPAx.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			#################edit yatish
	"""def onSmHpExNAex(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','NAex', float(self.tc_smHpExNAex.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','NAex', float(self.tc_smHpExNAex.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')"""
			#########
	def onSmHpExGaussFilt(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','gaussFilter', float(self.tc_smHpExGaussFilt.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','gaussFilter', float(self.tc_smHpExGaussFilt.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
	
	
	def onSmHpExBeamCentre(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','zCentre', float(self.tc_smHpExBeamCentre.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','zCentre', float(self.tc_smHpExBeamCentre.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpExBeamLength(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','zLength', float(self.tc_smHpExBeamLength.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','zLength', float(self.tc_smHpExBeamLength.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
						
	def onSmHpStedPAx(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','pAx', float(self.tc_smHpStedPAx.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','pAx', float(self.tc_smHpStedPAx.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHp2PPAx(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('TwoP','pAx', float(self.tc_smHp2PPAx.GetValue()), \
					self.cb_smHpAutoApplyHo.GetValue(),self.cb_smApplyCorrHoloHo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('TwoP','pAx', float(self.tc_smHp2PPAx.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpStedPAlpha(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','alpha', float(self.tc_smHpStedAlpha.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','alpha', float(self.tc_smHpStedAlpha.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpExRi(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','rI', int(self.tc_smHpExRi.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','rI', int(self.tc_smHpExRi.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
		
	def onSmHpExRo(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','rO', int(self.tc_smHpExRo.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','rO', int(self.tc_smHpExRo.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpStedRi(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','rI', int(self.tc_smHpStedRi.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','rI', int(self.tc_smHpStedRi.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
		
	def onSmHpStedRo(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','rO', int(self.tc_smHpStedRo.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','rO', int(self.tc_smHpStedRo.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHp2PRi(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('TwoP','rI', int(self.tc_smHp2PRi.GetValue()), \
					self.cb_smHpAutoApplyHo.GetValue(),self.cb_smApplyCorrHoloHo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('TwoP','rI', int(self.tc_smHp2PRi.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
		
	def onSmHp2PRo(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('TwoP','rO', int(self.tc_smHp2PRo.GetValue()), \
					self.cb_smHpAutoApplyHo.GetValue(),self.cb_smApplyCorrHoloHo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('TwoP','rO', int(self.tc_smHp2PRo.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpExCharge(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','charge', int(self.tc_smHpExCharge.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','charge', int(self.tc_smHpExCharge.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
	
	def onSmHpStedCharge(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','charge', int(self.tc_smHpStedCharge.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','charge', int(self.tc_smHpStedCharge.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHp2PCharge(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('TwoP','charge', int(self.tc_smHp2PCharge.GetValue()), \
					self.cb_smHpAutoApplyHo.GetValue(),self.cb_smApplyCorrHoloHo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('TwoP','charge', int(self.tc_smHp2PCharge.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpExLensPhase(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','phase', float(self.tc_smHpExLensPhase.GetValue())*N.pi, \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','phase', float(self.tc_smHpExLensPhase.GetValue())*N.pi, \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpStedLensPhase(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','phase', float(self.tc_smHpStedLensPhase.GetValue())*N.pi, \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','phase', float(self.tc_smHpStedLensPhase.GetValue())*N.pi, \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHp2PLensPhase(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('TwoP','phase', float(self.tc_smHp2PLensPhase.GetValue())*N.pi, \
					self.cb_smHpAutoApplyHo.GetValue(),self.cb_smApplyCorrHoloHo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('TwoP','phase', float(self.tc_smHp2PLensPhase.GetValue())*N.pi, \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpExRLens(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','rLens', int(self.tc_smHpExRLens.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','rLens', int(self.tc_smHpExRLens.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
						
	def onSmHpStedRLens(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','rLens', int(self.tc_smHpStedRLens.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','rLens', int(self.tc_smHpStedRLens.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHp2PRLens(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('TwoP','rLens', int(self.tc_smHp2PRLens.GetValue()), \
					self.cb_smHpAutoApplyHo.GetValue(),self.cb_smApplyCorrHoloHo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('TwoP','rLens', int(self.tc_smHp2PRLens.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpExRMask(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','rMask', int(self.tc_smHpExRMask.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','rMask', int(self.tc_smHpExRMask.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpStedRMask(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','rMask', int(self.tc_smHpStedRMask.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','rMask', int(self.tc_smHpStedRMask.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHp2PRMask(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('TwoP','rMask', int(self.tc_smHp2PRMask.GetValue()), \
					self.cb_smHpAutoApplyHo.GetValue(),self.cb_smApplyCorrHoloHo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('TwoP','rMask', int(self.tc_smHp2PRMask.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpExRlp(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('ex','rLP', int(self.tc_smHpExRlp.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('ex','rLP', int(self.tc_smHpExRlp.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpStedRlp(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('sted','rLP', int(self.tc_smHpStedRlp.GetValue()), \
					self.cb_smHpAutoApplyHa.GetValue(),self.cb_smApplyCorrHoloHa.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('sted','rLP', int(self.tc_smHpStedRlp.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHp2PRlp(self, event):
		try: 
			if event.GetEventType() == wx.wxEVT_COMMAND_TEXT_ENTER:
				self.mic.setHoloPar('TwoP','rLP', int(self.tc_smHp2PRlp.GetValue()), \
					self.cb_smHpAutoApplyHo.GetValue(),self.cb_smApplyCorrHoloHo.GetValue())
			elif event.GetEventType() == wx.wxEVT_KILL_FOCUS:
				self.mic.setHoloPar('TwoP','rLP', int(self.tc_smHp2PRlp.GetValue()), \
					False)
		except ValueError:
			self.update('HoloPars')
			
	def onSmHpGenerateHa(self, event):
		self.mic.genHoloHa(True, self.cb_smApplyCorrHoloHa.GetValue())		
	
	def onSmHpGenerateHo(self, event):
		self.mic.genHoloHo(True, self.cb_smApplyCorrHoloHo.GetValue())		
	
	
	#----------------- Alignment Fluo -----------------#
	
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
		
	def onAlXZGetCM2P(self, event):
		self.mic.autoAlignXZGetTiltAndCent('2p')
		
	def onAlXZAutoAlEx(self, event):
		self.mic.autoAlignXZTilt('ex')
		
	def onAlXZAutoAlSted(self, event):
		self.mic.autoAlignXZTilt('Sted')
		
	def onAlXZAutoAl2P(self, event):
		self.mic.autoAlignXZTilt('2p')
		
	def onAlYZGetCMEx(self, event):
		self.mic.autoAlignYZGetTiltAndCent('ex')
		
	def onAlYZGetCMSted(self, event):
		self.mic.autoAlignYZGetTiltAndCent('sted')
		
	def onAlYZGetCM2P(self, event):
		self.mic.autoAlignYZGetTiltAndCent('2p')
		
	def onAlYZAutoAlEx(self, event):
		self.mic.autoAlignYZTilt('ex')
		
	def onAlYZAutoAlSted(self, event):
		self.mic.autoAlignYZTilt('Sted')
		
	def onAlYZAutoAl2P(self, event):
		self.mic.autoAlignYZTilt('2p')
		
	def onAlYZSliceStack(self, event):
		self.mic.autoAlignYZSliceImgStack()
		
	def onAlAbort(self, event):
		self.mic.stopAutoAlign = True
			
	def onSaveAlignedRing(self, event):
		self.mic.saveAlignedRing()
		
	def onAlignRing(self, event):
		self.mic.alignRing()

	def onSetRingAvgFrames(self, event):
		try: 
			self.mic.setAutoAlignPar('bfp', 'ringAvgFrames', \
									int(self.tc_ringAvgFrames.GetValue()))
		except ValueError:
			self.update('AutoAlign')		
			
	def onSetRingThreshold(self, event):
		try: 
			self.mic.setAutoAlignPar('bfp', 'ringThreshold', \
									float(self.tc_ringThreshold.GetValue()))
		except ValueError:
			self.update('AutoAlign')		
	#----------------- CamScat -----------------#
	
	def onCsBFPFitThresh(self, event):
		try: 
			self.mic.setEllFitPar('bfp', 'fitThresh', \
						float(self.tc_csBFPIntThresh.GetValue()) )
		except ValueError:
			self.update('CamScat')
			
	def onCsBFPShowEll(self, event):
		self.mic.setEllFitPar('bfp', 'showEll', self.cb_csBFPShowEll.GetValue() )
		
	def onCsBFPKeepEll(self, event):
		self.mic.setEllFitPar('bfp', 'keepDrawing', self.cb_csBFPKeepEll.GetValue() )
		
	def onCsBFPFitStart(self, event):
		self.mic.startEllFit('bfp')
		
	def onCsBFPFitStop(self, event):
		self.mic.stopEllFit('bfp')
			
	
	def onCsBFPExShowEll(self, event):
		self.mic.setEllFitPar('ex', 'showEll', self.cb_csBFPExShowEll.GetValue() )
		
	def onCsBFPExKeepEll(self, event):
		self.mic.setEllFitPar('ex', 'keepDrawing', self.cb_csBFPExKeepEll.GetValue() )
			
	def onCsBFPExFitThresh(self, event):
		try: 
			self.mic.setEllFitPar('ex', 'fitThresh', \
						float(self.tc_csBFPExIntThresh.GetValue()) )
		except ValueError:
			self.update('CamScat')
			
	def onCsBFPExFitStart(self, event):
		self.mic.startEllFit('ex')
		
	def onCsBFPExFitStop(self, event):
		self.mic.stopEllFit('ex')
		
	def onCsBFPExStoreRef(self, event):
		self.mic.storeEllFitRef('ex')
		
	def onCsBFPExKeepRef(self, event):
		self.mic.setEllFitPar('ex', 'keepRefCross', self.cb_csBFPExKeepRef.GetValue() )
		
		
	
	def onCsBFPStedShowEll(self, event):
		self.mic.setEllFitPar('sted', 'showEll', self.cb_csBFPStedShowEll.GetValue() )
		
	def onCsBFPStedKeepEll(self, event):
		self.mic.setEllFitPar('sted', 'keepDrawing', self.cb_csBFPStedKeepEll.GetValue() )
			
	def onCsBFPStedFitThresh(self, event):
		try: 
			self.mic.setEllFitPar('sted', 'fitThresh', \
						float(self.tc_csBFPStedIntThresh.GetValue()) )
		except ValueError:
			self.update('CamScat')
			
	def onCsBFPStedFitStart(self, event):
		self.mic.startEllFit('sted')
		
	def onCsBFPStedFitStop(self, event):
		self.mic.stopEllFit('sted')	
	
	def onCsBFPStedStoreRef(self, event):
		self.mic.storeEllFitRef('sted')
		
	def onCsBFPStedKeepRef(self, event):
		self.mic.setEllFitPar('sted', 'keepRefCross', self.cb_csBFPStedKeepRef.GetValue() )
	
	#----------------- Measurement -----------------#
	
	def onStageStart(self, event):
#		x = decimal.Decimal(self.tc_stageStopX.GetValue()) / decimal.Decimal('1000000')
#		y = decimal.Decimal(self.tc_stageStopY.GetValue()) / decimal.Decimal('1000000')
#		z = decimal.Decimal(self.tc_stageStopZ.GetValue()) / decimal.Decimal('1000000')
#		
#		pos = N.array([x, y, z])
		pos = N.array([ round(float(self.tc_stageStartX.GetValue()),2)*1E-6, \
				round(float(self.tc_stageStartY.GetValue()),2)*1E-6,\
				round(float(self.tc_stageStartZ.GetValue()),2)*1E-6 ])
		try: 
			self.mic.setMeasPar( 'startPos', pos )
		except ValueError:
			self.update('Measurement')
			
	def onStageStop(self, event):
		pos = N.array([ round(float(self.tc_stageStopX.GetValue()),2)*1E-6, \
				round(float(self.tc_stageStopY.GetValue()),2)*1E-6,\
				round(float(self.tc_stageStopZ.GetValue()),2)*1E-6 ])
		try: 
			self.mic.setMeasPar( 'stopPos', pos )
		except ValueError:
			self.update('Measurement')
			
	def onStageDelta(self, event):
		pos = N.array([ float(self.tc_stageDeltaX.GetValue())*1E-6, \
				float(self.tc_stageDeltaY.GetValue())*1E-6,\
				float(self.tc_stageDeltaZ.GetValue())*1E-6 ])
		try: 
			self.mic.setMeasPar( 'deltaPos', pos )
		except ValueError:
			self.update('Measurement')
		
	def onStageSteps(self, event):
		try: 
			self.mic.setMeasPar( 'numSteps', float(self.tc_stageSteps.GetValue()) )
		except ValueError:
			self.update('Measurement')
			
	def onStageTakeStart(self, event):
		self.mic.getMeasStagePos('start')
		
	def onStageTakeStop(self, event):
		self.mic.getMeasStagePos('stop')
		
		
#	def onGalvoStart(self, event):
#		try: 
#			self.mic.setMeasPar( 'galvoStart', [float(self.tc_galvoStart.GetValue())*1E-6] )
#		except ValueError:
#			self.update('Measurement')
#			
#	def onGalvoStop(self, event):
#		try: 
#			self.mic.setMeasPar( 'galvoStop', [float(self.tc_galvoStop.GetValue())*1E-6] )
#		except ValueError:
#			self.update('Measurement')
#	
#	def onGalvoTakeStart(self, event):
#		self.mic.getMeasGalvoPos('start')
#		
#	def onGalvoTakeStop(self, event):
#		self.mic.getMeasGalvoPos('stop')
#		
#	def onGalvoDeltaSteps(self, event):
#		try: 
#			self.mic.setMeasPar( 'galvoDeltaSteps', [float(self.tc_galvoDeltaSteps.GetValue())*1E-6] )
#		except ValueError:
#			self.update('Measurement')
#			
#	def onGalvoBPI(self, event):
#		try: 
#			self.mic.setMeasPar( 'galvoBPI', int(self.tc_galvoBPI.GetValue()))
#		except ValueError:
#			self.update('Measurement')		
		
	def onFluoCamExpF(self, event):
		try: 
			self.mic.setMeasPar( 'tExp', float(self.tc_fluoCamExpF.GetValue())*1E-3)
		except ValueError:
			self.update('Measurement')

	def onFluoCamExpS(self, event):
		try: 
			self.mic.setMeasPar( 'tExpScat', float(self.tc_fluoCamExpS.GetValue())*1E-3)
		except ValueError:
			self.update('Measurement')
			
	##edit 19.04
	def onFlirCamExp(self, event):
		try: 
			self.mic.setMeasPar( 'tExpFlir', float(self.tc_flirCamExp.GetValue())*1E+3)
		except ValueError:
			self.update('Measurement')
	
	#####
	##edit 4.11.25
	def onFluoCamExpF_slow(self, event):
		try: 
			self.mic.setMeasPar( 'tExp_slow', float(self.tc_fluoCamExpF_slow.GetValue())*1E-3)
		except ValueError:
			self.update('Measurement')	

	def onReadSwTrigger(self, event):
		self.mic.readFlirTriggerMode('software')

	def onReadHwTrigger(self, event):
		self.mic.readFlirTriggerMode('hardware')
		
	def onUseFlir(self, event):
		self.mic.useFlir(self.cb_useFlir.GetValue())
		
	def onRecordFlirAvg(self, event):
		self.mic.recordFlirAvgStack(self.cb_recordFlirAvg.GetValue())
		
	def onRecordBeadsFlirStack(self, event):
		self.mic.recordBeadsFlirStack(self.cb_recordBeadsFlirStack.GetValue())
	##edit 16.11.23
	def onNumStacks(self, event):
		try: 
			self.mic.setMeasPar( 'numStack', int(self.tc_numStacks.GetValue()))
		except ValueError:
			self.update('Measurement')

	def ondtStacks(self, event):
		try: 
			self.mic.setMeasPar( 'dtStacks', int(self.tc_dtStacks.GetValue()))
		except ValueError:
			self.update('Measurement')	
	#####
	
	def onNumCycles(self, event):
		try: 
			self.mic.setMeasPar( 'numCycles', int(self.tc_numCycles.GetValue()))
		except ValueError:
			self.update('Measurement')
			
	def onStartCleaning(self, event):
		self.mic.startCleaning()
		
			
	def onMeasUseExc(self, event):
		try: 
			self.mic.setMeasPar( 'useExc', bool(self.cb_measUseExc.GetValue()))
		except ValueError:
			self.update('Measurement')
	
	def onSetAnaMod(self, event):
		self.mic.setCoboltAnaMod(self.cb_CoboltAnaMod.GetValue())
		
	def onUseBothLasers(self, event):
		self.mic.useBothLasers(self.cb_useBothLasers.GetValue())
		
	def onSlitWidth(self, event):
		try: 
			self.mic.setMeasPar( 'slitWidth', float(self.tc_slitWidth.GetValue()))
		except ValueError:
			self.update('Measurement')
			
	def onMeasUseSted(self, event):
		try: 
			self.mic.setMeasPar( 'useSTED', bool(self.cb_measUseSTED.GetValue()))
		except ValueError:
			self.update('Measurement')
			
	def onPowerExc(self, event):
		try: 
			self.mic.setMeasPar( 'powerExc', float(self.tc_powerExc.GetValue())*1E-3 )
		except ValueError:
			self.update('Measurement')
			
	def onPowerSted(self, event):
		try: 
			self.mic.setMeasPar( 'powerSTED', float(self.tc_powerSTED.GetValue())*1E-3 )
		except ValueError:
			self.update('Measurement')
	
	def onExcTakePower(self, event):
		self.mic.getMeasExcPower()
	
	def onStedTakePower(self, event):
		self.mic.getMeasStedPower()	
		
	def onMeasAreaMode(self, event):
		self.mic.setMeasMode('areamode')
		
	def onMeasLightSheet(self, event):
		self.mic.setMeasMode('lightsheetmode')
	
	def onMeasCustom(self, event):
		self.mic.setMeasMode('customareamode')
			
	def onMeasStart(self, event):
		self.mic.startMeasurement()
		
	def onMeasAbort(self, event):
		self.mic.abortMeasurement()
		
	def onMeasShowStack(self, event):
		self.mic.showMeasStack()
		
	def onAddHolo(self, event):
		if self.mic.mp.useHoloStack:
			self.mic.addMeasHoloStack()
		else:
			self.mic.addMeasHolo()
		
	def onRemHolo(self, event):
		remLabels = []
		for ind in self.lb_HoloCtrlList.GetSelections(): 
			remLabels.append(self.lb_HoloCtrlList.GetString(ind))
		self.mic.removeMeasHolo(remLabels)
		
	def onHoloPrio(self, event):
		if self.rb_HoloPrio.GetSelection() == 0:
			self.mic.mp.changeHoloAfterEachFrame = True
		else:
			self.mic.mp.changeHoloAfterEachFrame = False
	
	def onHoloStackChoice(self, event):
		if self.rb_HoloStack.GetSelection() == 0:
			self.mic.mp.useHoloStack = True
		else:
			self.mic.mp.useHoloStack = False

	def onReadFlirTrigger(self, event):
		if self.rb_HoloStack.GetSelection() == 0:
			self.mic.readFlirTriggerMode('software')
		else:
			self.mic.readFlirTriggerMode('hardware')
						
	def onChooseFluoPos(self, event):
		try: 
			self.mic.setMeasPar( 'fluoPos', int(self.tc_fluoPos.GetValue()))
			self.mic.setWheelPos(int(self.tc_fluoPos.GetValue()))
		except ValueError:
			self.update('Measurement')
			
	def onModeChoice(self, event):
		if self.rb_Mode.GetSelection() == 0:
			self.mic.setWheelPos(self.mic.mp.fluoPos)
			info('....filter at pos '+ str(self.mic.mp.fluoPos))
			self.mic.mp.inFluoMode = True
		elif self.rb_Mode.GetSelection() == 1:
			self.mic.setWheelPos((self.mic.mp.fluoPos+1)%8)
			info('....filter at pos '+ str(self.mic.mp.fluoPos+1))
			self.mic.mp.inFluoMode = False
		else:
			self.mic.mp.inTandemMode = True
	

	#----------------- Update -----------------#
	
	def update(self, *args):
				
		if 'Laser' in args or args==():			
			self.cb_smLaserExOpen.SetValue(self.mic.excLaser.serOpen)
			#self.cb_smLaserExOn.SetValue(bool(self.mic.excLaser.getLaserOnOffState()))
			self.cb_smLaserExOn.SetValue(bool(self.mic.excLaser.state))
			self.sl_smLaserExPower.SetValue(int(float(self.mic.excLaser.power)*1E3))
			self.tc_smLaserExPower.ChangeValue(str(float(self.mic.excLaser.power)*1E3))
			self.cb_smLaserExOn.Enable(self.mic.excLaser.serOpen)
			self.sl_smLaserExPower.Enable(bool(self.mic.excLaser.state))
			self.tc_smLaserExPower.Enable(bool(self.mic.excLaser.state))
			
			self.cb_smLaserStedOpen.SetValue(self.mic.stedLaser.serOpen)
			self.cb_smLaserStedOn.SetValue(bool(self.mic.stedLaser.state))
			self.sl_smLaserStedPower.SetValue(int(self.mic.stedLaser.current))
			self.tc_smLaserStedPower.ChangeValue(str(self.mic.stedLaser.current))
			self.cb_smLaserStedOn.Enable(self.mic.stedLaser.serOpen)
			self.sl_smLaserStedPower.Enable(bool(self.mic.stedLaser.state))
			self.tc_smLaserStedPower.Enable(bool(self.mic.stedLaser.state))
			self.cb_CoboltAnaMod.SetValue(self.mic.mp.laserModulation)
			
		if 'HoloPars' in args or args==(): 
			self.cb_smHpExBlockbySLM.SetValue(self.mic.hpExSlmBlocked)
			self.c_smHpExType.SetStringSelection(self.mic.hpEx.type)
			self.tc_smHpExCenterX.ChangeValue(str(self.mic.hpEx.center[0]))
			self.tc_smHpExCenterY.ChangeValue(str(self.mic.hpEx.center[1]))
			self.tc_smHpExPx.ChangeValue(str(self.mic.hpEx.px))
			self.tc_smHpExPy.ChangeValue(str(self.mic.hpEx.py))
			self.tc_smHpExOffset.ChangeValue(str(self.mic.hpEx.offset/N.pi))
			self.tc_smHpExPAx.ChangeValue(str(self.mic.hpEx.pAx))
			self.tc_smHpExBeamCentre.ChangeValue(str(self.mic.hpEx.zCentre))
			self.tc_smHpExBeamLength.ChangeValue(str(self.mic.hpEx.zLength))
			self.tc_smHpExGaussFilt.ChangeValue(str(self.mic.hpEx.gaussFilter))
			#edit yatish
			self.tc_smHpExNAex.SetValue(str(self.mic.getBeamNAex()))
			###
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
			self.tc_smHpStedAlpha.ChangeValue(str(self.mic.hpSted.alpha))
			self.tc_smHpStedRi.ChangeValue(str(self.mic.hpSted.rI))
			self.tc_smHpStedRo.ChangeValue(str(self.mic.hpSted.rO))
			self.tc_smHpStedCharge.ChangeValue(str(self.mic.hpSted.charge))
			self.tc_smHpStedLensPhase.ChangeValue(str(self.mic.hpSted.phase/N.pi))
			self.tc_smHpStedRLens.ChangeValue(str(self.mic.hpSted.rLens))
			self.tc_smHpStedRMask.ChangeValue(str(self.mic.hpSted.rMask))
			self.tc_smHpStedRlp.ChangeValue(str(self.mic.hpSted.rLP))
			
			self.cb_smHp2PBlockbySLM.SetValue(self.mic.hp2PSlmBlocked)
			self.c_smHp2PType.SetStringSelection(self.mic.hp2P.type)
			self.tc_smHp2PCenterX.ChangeValue(str(self.mic.hp2P.center[0]))
			self.tc_smHp2PCenterY.ChangeValue(str(self.mic.hp2P.center[1]))
			self.tc_smHp2PPx.ChangeValue(str(self.mic.hp2P.px))
			self.tc_smHp2PPy.ChangeValue(str(self.mic.hp2P.py))
			self.tc_smHp2POffset.ChangeValue(str(self.mic.hp2P.offset/N.pi))
			self.tc_smHp2PPAx.ChangeValue(str(self.mic.hp2P.pAx))
			self.tc_smHp2PRi.ChangeValue(str(self.mic.hp2P.rI))
			self.tc_smHp2PRo.ChangeValue(str(self.mic.hp2P.rO))
			self.tc_smHp2PCharge.ChangeValue(str(self.mic.hp2P.charge))
			self.tc_smHp2PLensPhase.ChangeValue(str(self.mic.hp2P.phase/N.pi))
			self.tc_smHp2PRLens.ChangeValue(str(self.mic.hp2P.rLens))
			self.tc_smHp2PRMask.ChangeValue(str(self.mic.hp2P.rMask))
			self.tc_smHp2PRlp.ChangeValue(str(self.mic.hp2P.rLP))
			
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
			self.tc_smAlXZCentEx.SetValue(str(self.mic.autoAlignXZPar["x0Ex"]))
			self.tc_smAlXZCentSted.SetValue(str(self.mic.autoAlignXZPar["x0Sted"]))
			self.tc_smAlXZCent2P.SetValue(str(self.mic.autoAlignXZPar["x02P"]))
			if self.mic.autoAlignXZPar["slopeEx"] is not None:
				self.tc_smAlXZSlopeEx.SetValue(str(self.mic.autoAlignXZPar["slopeEx"]*1E3))
			else:
				self.tc_smAlXZSlopeEx.SetValue(str(None))
			if self.mic.autoAlignXZPar["slopeSted"] is not None:
				self.tc_smAlXZSlopeSted.SetValue(str(self.mic.autoAlignXZPar["slopeSted"]*1E3))
			else:
				self.tc_smAlXZSlopeSted.SetValue(str(None))
			if self.mic.autoAlignXZPar["slope2P"] is not None:
				self.tc_smAlXZSlope2P.SetValue(str(self.mic.autoAlignXZPar["slope2P"]*1E3))
			else:
				self.tc_smAlXZSlope2P.SetValue(str(None))
				
			self.tc_smAlYZAvgFrames.SetValue(str(self.mic.autoAlignYZPar["avgFrames"]))
			self.tc_smAlYZAvgMapping.SetValue(str(self.mic.autoAlignYZPar["avgForMapping"]))
			self.tc_smAlYZIterations.SetValue(str(self.mic.autoAlignYZPar["maxIterations"]))
			self.tc_smAlYZyScanRange.SetValue(str(self.mic.autoAlignYZPar["yScanRange"]))
			self.tc_smAlYZfMin.SetValue(str(1/self.mic.autoAlignYZPar["fMin"]))
			self.tc_smAlYZfMax.SetValue(str(1/self.mic.autoAlignYZPar["fMax"]))
			self.tc_smAlYZContThresh.SetValue(str(self.mic.autoAlignYZPar["contrastThresh"]))
			self.tc_smAlYZCentEx.SetValue(str(self.mic.autoAlignYZPar["y0Ex"]))
			self.tc_smAlYZCentSted.SetValue(str(self.mic.autoAlignYZPar["y0Sted"]))
			self.tc_smAlYZCent2P.SetValue(str(self.mic.autoAlignYZPar["y02P"]))
			if self.mic.autoAlignYZPar["slopeEx"] is not None:
				self.tc_smAlYZSlopeEx.SetValue(str(self.mic.autoAlignYZPar["slopeEx"]*1E3))
			else:
				self.tc_smAlYZSlopeEx.SetValue(str(None))
			if self.mic.autoAlignYZPar["slopeSted"] is not None:
				self.tc_smAlYZSlopeSted.SetValue(str(self.mic.autoAlignYZPar["slopeSted"]*1E3))
			else:
				self.tc_smAlYZSlopeSted.SetValue(str(None))
			if self.mic.autoAlignYZPar["slope2P"] is not None:
				self.tc_smAlYZSlope2P.SetValue(str(self.mic.autoAlignYZPar["slope2P"]*1E3))
			else:
				self.tc_smAlYZSlope2P.SetValue(str(None))
				
			self.tc_ringThreshold.SetValue(str(self.mic.autoAlignRingPar["ringThreshold"]))	
			self.tc_ringAvgFrames.SetValue(str(self.mic.autoAlignRingPar["ringAvgFrames"]))	
#		if 'CamScat' in args or args==():
#			#BFP.
#			self.cb_csBFPShowEll.SetValue(bool(self.mic.csBFP.showEll))
#			self.cb_csBFPKeepEll.SetValue(bool(self.mic.csBFP.keepDrawing))
#			self.tc_csBFPIntThresh.SetValue(str(self.mic.csBFP.fitThresh))
#			
#			if self.mic.csBFP.fitRunning:
#				if self.mic.csBFP.fitOK:
#					self.t_csBFPState.SetLabel('Fit OK')
#					self.t_csBFPState.SetBackgroundColour((0,255,0))
#				else:
#					self.t_csBFPState.SetLabel('Fit PROBLEM')
#					self.t_csBFPState.SetBackgroundColour((255,0,0))
#			else:
#				self.t_csBFPState.SetLabel('Fit not active')
#				self.t_csBFPState.SetBackgroundColour((218,208,200))
#			
#			
#			#Exc.
#			self.cb_csBFPExShowEll.SetValue(bool(self.mic.csBFPEllEx.showEll))
#			self.cb_csBFPExKeepEll.SetValue(bool(self.mic.csBFPEllEx.keepDrawing))
#			self.tc_csBFPExIntThresh.SetValue(str(self.mic.csBFPEllEx.fitThresh))		
#			
#			if self.mic.csBFPEllEx.fitRunning:
#				if self.mic.csBFPEllEx.fitOK:
#					self.t_csBFPExState.SetLabel('Fit OK')
#					self.t_csBFPExState.SetBackgroundColour((0,255,0))
#				else:
#					self.t_csBFPExState.SetLabel('Fit PROBLEM')
#					self.t_csBFPExState.SetBackgroundColour((255,0,0))
#			else:
#				self.t_csBFPExState.SetLabel('Fit not active')
#				self.t_csBFPExState.SetBackgroundColour((218,208,200))
#				
#				
#			#STED
#			self.cb_csBFPStedShowEll.SetValue(bool(self.mic.csBFPEllSTED.showEll))
#			self.cb_csBFPStedKeepEll.SetValue(bool(self.mic.csBFPEllSTED.keepDrawing))
#			self.tc_csBFPStedIntThresh.SetValue(str(self.mic.csBFPEllSTED.fitThresh))		
#			
#			if self.mic.csBFPEllSTED.fitRunning:
#				if self.mic.csBFPEllSTED.fitOK:
#					self.t_csBFPStedState.SetLabel('Fit OK')
#					self.t_csBFPStedState.SetBackgroundColour((0,255,0))
#				else:
#					self.t_csBFPStedState.SetLabel('Fit PROBLEM')
#					self.t_csBFPStedState.SetBackgroundColour((255,0,0))
#			else:
#				self.t_csBFPStedState.SetLabel('Fit not active')
#				self.t_csBFPStedState.SetBackgroundColour((218,208,200))
#
#		
#		if 'CamScatFitRes' in args or args==():	
#			#BFP.			
#			info = "center=(%.2f, %.2f); "  %tuple(self.mic.csBFP.center) + \
#					"cm=(%.2f, %.2f); " %tuple(self.mic.csBFP.centerOfMass) + \
#					"a=%.2f; " %(self.mic.csBFP.a) + \
#					"b=%.2f; " %(self.mic.csBFP.b) + \
#					"a/b=%.2f; " %(self.mic.csBFP.ellipticity) + \
#					"alpha=%.2f; " %(self.mic.csBFP.alpha)						
#			self.tc_csBFPResInfo.SetValue(info)	
#			
#			if self.mic.csBFP.fitRunning:
#				if self.mic.csBFP.fitOK:
#					self.t_csBFPState.SetLabel('Fit OK')
#					self.t_csBFPState.SetBackgroundColour((0,255,0))
#				else:
#					self.t_csBFPState.SetLabel('Fit PROBLEM')
#					self.t_csBFPState.SetBackgroundColour((255,0,0))
#			else:
#				self.t_csBFPState.SetLabel('Fit not active')
#				self.t_csBFPState.SetBackgroundColour((218,208,200))
#			
#			#Exc.	
#			info = "center=(%.2f, %.2f); "  %tuple(self.mic.csBFPEllEx.refCenter) + \
#					"cm=(%.2f, %.2f); " %tuple(self.mic.csBFPEllEx.refCenterOfMass) + \
#					"a=%.2f; " %(self.mic.csBFPEllEx.refA) + \
#					"b=%.2f; " %(self.mic.csBFPEllEx.refB) + \
#					"a/b=%.2f; " %(self.mic.csBFPEllEx.refEllipticity) + \
#					"alpha=%.2f; " %(self.mic.csBFPEllEx.refAlpha)	
#			self.tc_csBFPExResRefInfo.SetValue(info)
#												
#			info = "center=(%.2f, %.2f); "  %tuple(self.mic.csBFPEllEx.center) + \
#					"cm=(%.2f, %.2f); " %tuple(self.mic.csBFPEllEx.centerOfMass) + \
#					"a=%.2f; " %(self.mic.csBFPEllEx.a) + \
#					"b=%.2f; " %(self.mic.csBFPEllEx.b) + \
#					"a/b=%.2f; " %(self.mic.csBFPEllEx.ellipticity) + \
#					"alpha=%.2f; " %(self.mic.csBFPEllEx.alpha)
#			self.tc_csBFPExResInfo.SetValue(info)
#			
#			if self.mic.csBFPEllEx.fitRunning:
#				if self.mic.csBFPEllEx.fitOK:
#					self.t_csBFPExState.SetLabel('Fit OK')
#					self.t_csBFPExState.SetBackgroundColour((0,255,0))
#				else:
#					self.t_csBFPExState.SetLabel('Fit PROBLEM')
#					self.t_csBFPExState.SetBackgroundColour((255,0,0))
#			else:
#				self.t_csBFPExState.SetLabel('Fit not active')
#				self.t_csBFPExState.SetBackgroundColour((218,208,200))
#				
#				
#			#STED
#			info = "center=(%.2f, %.2f); "  %tuple(self.mic.csBFPEllSTED.refCenter) + \
#					"cm=(%.2f, %.2f); " %tuple(self.mic.csBFPEllSTED.refCenterOfMass) + \
#					"a=%.2f; " %(self.mic.csBFPEllSTED.refA) + \
#					"b=%.2f; " %(self.mic.csBFPEllSTED.refB) + \
#					"a/b=%.2f; " %(self.mic.csBFPEllSTED.refEllipticity) + \
#					"alpha=%.2f; " %(self.mic.csBFPEllSTED.refAlpha)	
#			self.tc_csBFPStedResRefInfo.SetValue(info)
#												
#			info = "center=(%.2f, %.2f); "  %tuple(self.mic.csBFPEllSTED.center) + \
#					"cm=(%.2f, %.2f); " %tuple(self.mic.csBFPEllSTED.centerOfMass) + \
#					"a=%.2f; " %(self.mic.csBFPEllSTED.a) + \
#					"b=%.2f; " %(self.mic.csBFPEllSTED.b) + \
#					"a/b=%.2f; " %(self.mic.csBFPEllSTED.ellipticity) + \
#					"alpha=%.2f; " %(self.mic.csBFPEllSTED.alpha)
#			self.tc_csBFPStedResInfo.SetValue(info)
#			
#			if self.mic.csBFPEllSTED.fitRunning:
#				if self.mic.csBFPEllSTED.fitOK:
#					self.t_csBFPStedState.SetLabel('Fit OK')
#					self.t_csBFPStedState.SetBackgroundColour((0,255,0))
#				else:
#					self.t_csBFPStedState.SetLabel('Fit PROBLEM')
#					self.t_csBFPStedState.SetBackgroundColour((255,0,0))
#			else:
#				self.t_csBFPStedState.SetLabel('Fit not active')
#				self.t_csBFPStedState.SetBackgroundColour((218,208,200))
			
		
		if 'Measurement' in args or args==():	
			self.tc_stageStartX.SetValue(str(self.mic.mp.startPos[0]*1E6))
			self.tc_stageStartY.SetValue(str(self.mic.mp.startPos[1]*1E6))
			self.tc_stageStartZ.SetValue(str(self.mic.mp.startPos[2]*1E6))
			
#			self.tc_stageStartX.SetValue(str(decimal.Decimal(str(self.mic.mp.startPos[0])).quantize(decimal.Decimal('0.00001')) * decimal.Decimal('1000000')))
#			self.tc_stageStartY.SetValue(str(decimal.Decimal(str(self.mic.mp.startPos[1])).quantize(decimal.Decimal('0.00001')) * decimal.Decimal('1000000')))
#			self.tc_stageStartZ.SetValue(str(decimal.Decimal(str(self.mic.mp.startPos[2])).quantize(decimal.Decimal('0.00001')) * decimal.Decimal('1000000')))

			self.tc_stageStopX.SetValue(str(self.mic.mp.stopPos[0]*1E6))
			self.tc_stageStopY.SetValue(str(self.mic.mp.stopPos[1]*1E6))
			self.tc_stageStopZ.SetValue(str(self.mic.mp.stopPos[2]*1E6))
			self.tc_stageDeltaX.SetValue(str(self.mic.mp.deltaPos[0]*1E6))
			self.tc_stageDeltaY.SetValue(str(self.mic.mp.deltaPos[1]*1E6))
			self.tc_stageDeltaZ.SetValue(str(self.mic.mp.deltaPos[2]*1E6))
			self.tc_stageSteps.SetValue(str(self.mic.mp.numSteps))
			
#			self.tc_galvoStart.SetValue(str(self.mic.mp.galvoStart[0]*1E6))
#			self.tc_galvoStop.SetValue(str(self.mic.mp.galvoStop[0]*1E6))
#			self.tc_galvoDeltaSteps.SetValue(str(self.mic.mp.galvoDeltaSteps[0]*1E6))
#			self.tc_galvoDeltaBeams.SetValue(str(self.mic.mp.galvoDeltaBeams[0]*1E6))
#			self.tc_galvoIPP.SetValue(str(self.mic.mp.galvoIPP))
#			self.tc_galvoBPI.SetValue(str(self.mic.mp.galvoBPI))
			
			self.tc_fluoCamExpF.SetValue(str(self.mic.mp.tExp*1E3))
			self.tc_fluoCamExpS.SetValue(str(self.mic.mp.tExpScat*1E3))
			#edit 19.04
			self.tc_flirCamExp.SetValue(str(self.mic.mp.tExpFlir*1E-3))
			###
			self.tc_fluoCamExpF_slow.SetValue(str(self.mic.mp.tExp_slow*1E3))
			self.cb_measUseExc.SetValue(bool(self.mic.mp.useExc))
			self.tc_powerExc.SetValue(str(self.mic.mp.powerExc*1E3))
			self.tc_slitWidth.SetValue(str(self.mic.mp.slitWidth))			
			self.tc_dtStacks.SetValue(str(self.mic.mp.dtStacks))			
			self.tc_numStacks.SetValue(str(self.mic.mp.numStack))			
			self.cb_measUseSTED.SetValue(bool(self.mic.mp.useSTED))
			self.tc_powerSTED.SetValue(str(self.mic.mp.powerSTED*1E3))
			
			if self.mic.mp.measMode.lower() == 'scan':
				self.r_measScan.SetValue(True)
				self.r_measConfocal.SetValue(False)
				
			if self.mic.mp.measMode.lower() == 'confocal':
				self.r_measScan.SetValue(False)
				self.r_measConfocal.SetValue(True)
				
					
				
			if self.mic.mp.measurementRunning:
				self.t_measInfo.SetLabel('-- Measurement Running --'.upper())
				self.t_measInfo.SetBackgroundColour((255,100,0))
				self.t_measInfo.SetForegroundColour((255,255,255))
				font = self.t_measInfo.GetFont()
				font.SetWeight(wx.BOLD)
				self.t_measInfo.SetFont(font)
			else:
				self.t_measInfo.SetLabel('-- Measurement not Running --'.lower())
				self.t_measInfo.SetBackgroundColour((218,208,200))
				self.t_measInfo.SetForegroundColour((0,0,0))
				font = self.t_measInfo.GetFont()
				font.SetWeight(wx.NORMAL)
				self.t_measInfo.SetFont(font)
				
			if self.mic.mp.abortMeasurement:
				self.t_measInfo.SetLabel('-- Abort Measurement --'.upper())
				self.t_measInfo.SetBackgroundColour((255,0,0))
				self.t_measInfo.SetForegroundColour((0,0,0))
				font = self.t_measInfo.GetFont()
				font.SetWeight(wx.NORMAL)
				self.t_measInfo.SetFont(font)
				
			self.t_measInfo.Refresh()
			
#			self.tc_fluoPos.SetValue(str(int(self.mic.mp.fluoPos)))
			
			self.t_stackInfo.SetLabel(self.mic.mp.lastStackState)
			
			if self.mic.mp.changeHoloAfterEachFrame:
				self.rb_HoloPrio.SetSelection(0)
			else:
				self.rb_HoloPrio.SetSelection(1)
			
		#update of hologram Controller 
		if 'Holograms' in args or args==():
			self.lb_HoloCtrlList.Clear()
			self.lb_HoloCtrlList.AppendItems(self.mic.mp.holoLabels)
			