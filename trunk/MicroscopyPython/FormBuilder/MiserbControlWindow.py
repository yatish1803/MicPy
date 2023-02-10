'''
Created on 04.03.2014

@author: BAlex
'''
from _MiserbControlWindow import _MiserbControlWindow
import MicroscopyPython as M
import MicroscopyPython.Microscopes.Miserb as Miserb

#
#import MicroscopyPython.Microscopes.Miserb.MiserbConfig as MiserbConfig
import MicroscopyPython.Holograms.Hologram as H
import MicroscopyPython.Controllers.HologramController.HologramController as holoCtrl
#################################################################################

import wx
from wx import aui
import inspect
import sys, os
import types
import glob




class MiserbControlWindow(_MiserbControlWindow):
		
		def __init__(self,pos,gui,Hologram,miserbConfig,holoCtrl,**kw):
					
			_MiserbControlWindow.__init__(self, None)
			
			
			self.nbo_all.SetSelection(0)
			self.nbo_holo.SetSelection(0)
			self.Show()
			self.SetPosition(pos)
		
			# disable stuff, that doesn t work yet:	
			
			#
			
			self.H = Hologram
			self.miserbConfig = miserbConfig
			self.holoCtrl = holoCtrl
			self.miserbConfig.Mmeas = Miserb.MiserbMeas
			self.miserbConfig.Minfo = Miserb.MiserbInfo
			
						
			# init stuff
			self.lic_loaded_holo_loaded.InsertColumn(0,"name")
			self.lic_loaded_holo_loaded.InsertColumn(1,"params")
			self.lic_loaded_holo_loaded.SetColumnWidth(0,100)
			self.lic_loaded_holo_loaded.SetColumnWidth(1,200)
			
			
				
							
		# Sections
		
		def onLoadSectionsToggle( self,event ):
			
			state = self.but_load_sections_toggle.GetValue()
			
			if state:
				pos = self.lib_load_sections_loaded.GetSelection()
				name = str(self.lib_load_sections_loaded.GetItems()[pos])
				self.lib_load_sections_loaded.Enable(False)
				self.tec_load_sections_selected.SetValue(name)
				options = self.miserbConfig.options(name)
				self.cbo_load_sections_options.Clear()
				self.cbo_load_sections_options.AppendItems(options)
				self.cbo_load_sections_options.Append("_INSERT NEW ITEM_")
				
				#add holograms to cbx				
				holograms=[i[0] for i in inspect.getmembers(self.H) if "mise" in i[0] or "gen" in i[0]]
				self.cbo_load_holo_gen.AppendItems(holograms)
								
			else:
				self.tec_load_sections_selected.SetValue("")
				self.cbo_load_sections_options.Clear()
				self.lib_load_sections_loaded.Enable()
				self.tec_load_sections_func.SetValue("")
				self.tec_load_sections_val.SetValue("")
				self.cbo_load_holo_gen.Clear()
		
		def onLoadSectionRemove( self,event ):
			
			state = self.but_load_sections_toggle.GetValue()
			
			if state: 
				a = self.lib_load_sections_loaded.GetSelection()
				self.lib_load_sections_loaded.Delete(a)
				self.lib_load_sections_loaded.Enable(True)
				self.but_load_sections_toggle.SetValue(False)
				self.onLoadSectionsToggle(event)
		
		def onLoadSectionSave( self,event ):
			
			state = self.but_load_sections_toggle.GetValue()
			
			if state:
				self.miserbConfig.saveConfigFile()
					
		# Loaded Section
					
		def onLoadSectionsGetProp( self,event ):
			
			option = str(self.cbo_load_sections_options.GetValue())			
			
			if option == "_INSERT NEW ITEM_":
				func = "undefined"
				value = "0"
			else:	
				section = str(self.tec_load_sections_selected.Value)
				func = self.miserbConfig._sections[section][option]
				value = str(self.miserbConfig.get(section,option)[0])
			
			self.tec_load_sections_func.SetValue(func)
			self.tec_load_sections_val.SetValue(value)
						
		
		def onLoadSectionsSetPropName( self,event ):
			
			section = str(self.tec_load_sections_selected.Value)
			newName = str(self.tec_load_sections_rename.GetValue())
			option = str(self.cbo_load_sections_options.GetValue())
			
			
			if option != "_INSERT NEW ITEM_" :
				func = self.miserbConfig._sections[section][option]
				self.miserbConfig.remove_option(section, option)
				self.miserbConfig._sections[section][newName] = func
			else :
				self.miserbConfig._sections[section][newName] = "0"
				
			newPlace = self.cbo_load_sections_options.Append(newName)
			self.cbo_load_sections_options.SetSelection(newPlace)
			oldPlace=self.cbo_load_sections_options.FindString(option)
			self.cbo_load_sections_options.Delete(oldPlace)
			
			if option == "_INSERT NEW ITEM_" :
				self.cbo_load_sections_options.Append("_INSERT NEW ITEM_")
					
		def onLoadSectionsSetPropVal( self,event ):
			
			section = str(self.tec_load_sections_selected.Value)
			newVal = str(self.tec_load_sections_changeval.GetValue())
			option = str(self.cbo_load_sections_options.GetValue())
			
			if option != "_INSERT NEW ITEM_" :
				self.miserbConfig.set(section,**{option:newVal})
			self.onLoadSectionsGetProp(event)
		
		# Generate hologram from loaded section
		
		def onLoadHoloGenholo( self,event ):
			
			holo = str(self.cbo_load_holo_gen.GetValue())
			name = str(self.tec_load_holo_genname.GetValue())
			if name in self.holoCtrl.holograms.keys():
				M.Core.error("name already given, choose other")
			if holo != "" and name != "":
				section = str(self.tec_load_sections_selected.Value)
				method = self.H.__getattribute__(holo)
			else:
				M.Core.error("name or type not given")
				
			self.miserbConfig.genHolo(method,section)
				
			if self.cbx_load_holo_gen.GetValue() == 1:
				self.H.correction = False
			else:						
				self.H.correction = True
						
			self.holoName = name
			self.holoCtrl.addHologram(name, self.H.copy(), True)
			
			a = self.holoCtrl.updateGUI
			self.holoCtrl.updateGUI = False
			self.lic_loaded_holo_loaded.Append([name,str(self.holoCtrl.holograms[name].metaInfo)])
			self.holoCtrl.updateGUI = a
				
		def getHolosInDir( self,event ):
		
			folder = str(self.fop_load_holo_getdir.TextCtrlValue)
			names = glob.glob1(folder,"*h5")
			
			self.miserbConfig.Minfo.files = [folder+"\\"+i for i in names]
			names = [i[:-3] for i in names]
			self.cbo_load_holo_holo.Clear()
			self.cbo_load_holo_stack.Clear()
			if self.miserbConfig.Minfo.files != []:
				self.cbo_load_holo_holo.AppendItems(names)
				self.cbo_load_holo_stack.AppendItems(names)
			else:
				M.Core.info("Folder has no .h5 files")			
	
		def onLoadHoloLoadholoAsIs( self, event ):
			
			folder = str(self.fop_load_holo_getdir.TextCtrlValue)
			holoFiles = [i[:-3] for i in glob.glob1(folder,"*.h5")]
			if holoFiles ==[]:
				M.Core.error("Folder has no .h5 files")
						
			for i in holoFiles: 
				a = self.holoCtrl.updateGUI
				self.holoCtrl.updateGUI = False
				self.holoCtrl.loadHolograms2asList(i, folder, True)
				self.lic_loaded_holo_loaded.Append([i,str(self.holoCtrl.holograms[i].metaInfo)])
				self.holoCtrl.updateGUI = a				
	
		def onLoadHoloLoadholoAsSingle( self, event ):
			folder = str(self.fop_load_holo_getdir.TextCtrlValue)
			holoFiles = [i[:-3] for i in glob.glob1(folder,"*.h5")]
			if holoFiles ==[]:
				M.Core.error("Folder has no .h5 files")
						
			for i in holoFiles: 
				self.holoCtrl.loadHolograms2(i, folder, True)
	
		def onLoadHoloLoadholoAsStack( self, event ):
			folder = str(self.fop_load_holo_getdir.TextCtrlValue)
			holoFiles = [i[:-3] for i in glob.glob1(folder,"*.h5")]
			if holoFiles ==[]:
				M.Core.error("Folder has no .h5 files")
			names =[]
			holos = []	
			for i in holoFiles:
				self.H.loadHolograms2(i, folder, True)
				self.holoCtrl.loadHolograms2(i, folder, True)
			
			
			event.Skip()
						
		#edit loaded holograms
			
		def onEditHoloActive( self, event ):
			event.Skip()
		
		def onEditHoloName0( self, event ):
			event.Skip()
		
		def onEditHoloName1( self, event ):
			event.Skip()
		
		def onEditHoloName2( self, event ):
			event.Skip()
		
		def onEditHoloName3( self, event ):
			event.Skip()
		
		def onEditHoloName4( self, event ):
			event.Skip()
		
		def onEditHoloName5( self, event ):
			event.Skip()
		
		def onEditHoloName6( self, event ):
			event.Skip()
		
		def onEditHoloName7( self, event ):
			event.Skip()
		
		def onEditHoloName8( self, event ):
			event.Skip()
		
		def onEditHoloValue0( self, event ):
			event.Skip()
		
		def onEditHoloValue1( self, event ):
			event.Skip()
		
		def onEditHoloValue2( self, event ):
			event.Skip()
		
		def onEditHoloValue3( self, event ):
			event.Skip()
		
		def onEditHoloValue4( self, event ):
			event.Skip()
		
		def onEditHoloValue5( self, event ):
			event.Skip()
		
		def onEditHoloValue6( self, event ):
			event.Skip()
		
		def onEditHoloValue7( self, event ):
			event.Skip()
		
		def onEditHoloValue8( self, event ):
			event.Skip()
		
		def onEditHoloDown0( self, event ):
			event.Skip()
		
		def onEditHoloUp0( self, event ):
			event.Skip()
		
		def onEditHoloDown1( self, event ):
			event.Skip()
		
		def onEditHoloUp1( self, event ):
			event.Skip()
		
		def onEditHoloDown2( self, event ):
			event.Skip()
		
		def onEditHoloUp2( self, event ):
			event.Skip()
		
		def onEditHoloDown3( self, event ):
			event.Skip()
		
		def onEditHoloUp3( self, event ):
			event.Skip()
		
		def onEditHoloDown4( self, event ):
			event.Skip()
		
		def onEditHoloUp4( self, event ):
			event.Skip()
		
		def onEditHoloDown5( self, event ):
			event.Skip()
		
		def onEditHoloUp5( self, event ):
			event.Skip()
		
		def onEditHoloDown6( self, event ):
			event.Skip()
		
		def onEditHoloUp6( self, event ):
			event.Skip()
		
		def onEditHoloDown7( self, event ):
			event.Skip()
		
		def onEditHoloUp7( self, event ):
			event.Skip()
		
		def onEditHoloDown8( self, event ):
			event.Skip()
		
		def onEditHoloUp8( self, event ):
			event.Skip()
		
		def onEdtiHoloChange0( self, event ):
			event.Skip()
		
		def onEdtiHoloChange1( self, event ):
			event.Skip()
		
		def onEdtiHoloChange2( self, event ):
			event.Skip()
		
		def onEdtiHoloChange3( self, event ):
			event.Skip()
		
		def onEdtiHoloChange4( self, event ):
			event.Skip()
		
		def onEdtiHoloChange5( self, event ):
			event.Skip()
		
		def onEdtiHoloChange6( self, event ):
			event.Skip()
		
		def onEdtiHoloChange7( self, event ):
			event.Skip()
		
		def onEditHoloChange8( self, event ):
			event.Skip()
		
		def onEditHoloLive( self, event ):
			event.Skip()
		
		def onEditHoloPlusAll( self, event ):
			event.Skip()
		
		def onEditHoloMinusAll( self, event ):
			event.Skip()
		
		def onEditHoloSaveSelected( self, event ):
			event.Skip()
		
		def onEditHoloSaveAll( self, event ):
			event.Skip()
			
		def onEditHoloGetHoloSLM( self,event ):
					event.Skip()
		
		def onEditHoloGenCorr( self,event ):
					event.Skip()
		
		
		def onEditHoloAddStack( self,event ):
					event.Skip()
		
		
		def onEditHoloAddEmptyStack( self,event ):
					event.Skip()
		
		def onEditHoloExportVar( self,event ):
					event.Skip()
		
		
		def onEditHoloSaveHolo( self,event ):
					event.Skip()
		
		
		def onEditHoloSaveHoloAll( self,event ):
					event.Skip()
					
		# Loaded holograms
					
		def onLoadedHoloShow( self,event ):
					event.Skip()
		
		def onLoadedHoloShowCorr( self,event ):
					event.Skip()
		
		def onLoadedHoloRemove( self,event ):
					event.Skip()
		
		def onLoadedHoloUpdate( self,event ):
					event.Skip()
		
		def onLoadedHoloUpdateAll( self,event ):
					event.Skip()
		
		# Miserb part
					
		def onMiseInitGen( self,event ):
					event.Skip()
		
		def onMisePropSingle( self,event ):
					event.Skip()
		
		def onMisePropStack( self,event ):
					event.Skip()
		
		def onMisePropAddSetToInstance( self,event ):
					event.Skip()
		
		# Miserb-fast part
		
		def onMisfInitGen( self,event ):
					event.Skip()
		
		def onMisfPropSingle( self,event ):
					event.Skip()
		
		def onMisfPropStack( self,event ):
					event.Skip()
		
		def onMisfPropSerial( self,event ):
					event.Skip()
		
		def onMisfPropAddsetToInstance( self,event ):
					event.Skip()
					
		# Loaded measurements
		
		def onLoadedMeasRemove( self,event ):
					event.Skip()
		
		def onLoadedMeasRun( self,event ):
					event.Skip()
		
		def onLoadedMeasLoadfile( self,event ):
					event.Skip()
		
		def onLoadedMeasSavefile( self,event ):
					event.Skip()
					
					
		def update(self,*args):		
				
			if "holograms" in args:
				self.lic_loaded_holo_loaded.ClearAll()
				for name in self.holoCtrl.holograms.items():
					self.lib_load_sections_loaded.Append(name[0], name[1].metaInfo)
