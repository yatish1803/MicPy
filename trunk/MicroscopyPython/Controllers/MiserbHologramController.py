import numpy as N
import time as T
from pylab import * 
import scipy
from scipy import ndimage, stats
import csv
import types
import inspect
import threading as thr
from MicroscopyPython import 	Holograms
from MicroscopyPython import 	Utilities
from MicroscopyPython.Core import info, warning,error
import matplotlib.pyplot as P
import os
import shutil


from MicroscopyPython.Displays.Direct2dWindow import numpyArrayToBitmap
from MicroscopyPython.Controllers.HologramController import HologramController

class MiserbBeamController():
	"""
	MiserbBeamController controls Beams (gaussBeam and besselBeam). Beams can be sorted in lists, Stored for next day use, showen and manipulated.    
	"""
	def __init__(self, hologramSettings, hologramControllerSettings, slmWindow, AU):
				
		self.hologramControllerSettings=hologramControllerSettings
		self.hologramSettings=hologramSettings
		self.slmWindow=slmWindow
		self.AU=AU
		
		self.lastOperation='Done'
		
		# this List contains all beam Lists
		self.mainBeamList={}
		
		self.loadAllBeams()
		
	def newBeamList(self, listName):
		if isinstance(listName,basestring) == False:
			info('MiserbBeamController: listName has to be string input!')
			self.lastOperation='Failed'
			return
		if self.mainBeamList.has_key(listName):
			info('MiserbBeamController: List name already exists!')
			self.lastOperation='Failed'
		else:
			self.mainBeamList[listName]={}
			self.lastOperation='Done'
	
	def newBesselBeam(self, listName, beamName):
		if (isinstance(listName,basestring) and isinstance(beamName,basestring)) == False:
			info('MiserbBeamController: listName and beamName have to be string input!')
			self.lastOperation='Failed'
			return
		if self.mainBeamList.has_key(listName):
			if self.mainBeamList[listName].has_key(beamName):
				info('MiserbBeamController: Beam name already exists!')
				self.lastOperation='Failed'
			else:
				self.mainBeamList[listName][beamName] = Holograms.BesselBeam(self.hologramSettings.defaultWavelength, self.hologramSettings.defaultCorrectionWavelength, self.hologramSettings, self.slmWindow, self.AU)
				self.defineBeam(listName, beamName, 0.1, 0, 0, 0, 0, 350*10**-6, 700*10**-6, 120, 0, 0, 491.5, '488',False)
				self.lastOperation='Done'
		else:
			info('MiserbBeamController: List does not exist!')
			self.lastOperation='Failed'
			
	def newGaussBeam(self, listName, beamName):
		if (isinstance(listName,basestring) and isinstance(beamName,basestring)) == False:
			info('MiserbBeamController: listName and beamName have to be string input!')
			self.lastOperation='Failed'
			return
		if self.mainBeamList.has_key(listName):
			if self.mainBeamList[listName].has_key(beamName):
				info('MiserbBeamController: Beam name already exists!')
				self.lastOperation='Failed'
			else:
				self.mainBeamList[listName][beamName] = Holograms.GaussBeam(self.hologramSettings.defaultWavelength, self.hologramSettings.defaultCorrectionWavelength, self.hologramSettings, self.slmWindow, self.AU)
				self.defineBeam(listName, beamName, 0.1, 0, 0, 0, 0, 350*10**-6, 700*10**-6, 120, 491.5, 0, 0, '488',False)
				self.lastOperation='Done'
		else:
			info('MiserbBeamController: List does not exist!')
			self.lastOperation='Failed'
	
	def defineBeam(self, listName, beamName, NA, x, y, xTilt, yTilt, z, zLength, gaussFilter, sec, secRotate, wavelength, correctionWavelength, dataGenerated):
		if (isinstance(listName,basestring) and isinstance(beamName,basestring)) == False:
			info('MiserbBeamController: listName and beamName have to be string input!')
			self.lastOperation='Failed'
			return
		if self.hologramSettings.correctionLUTDatapath.has_key(correctionWavelength) == False:
			info('MiserbBeamController: Correction wavelength not supported!')
			self.lastOperation='Failed'
			return
		if self.mainBeamList[listName][beamName].beamInfo['beamType']=='bessel':
			self.mainBeamList[listName][beamName].defineBeam(NA, x, y, xTilt, yTilt, z, zLength, gaussFilter, sec, secRotate)
			self.mainBeamList[listName][beamName].changeWavelength(wavelength)
			self.mainBeamList[listName][beamName].changeCorrectionWavelength(correctionWavelength)
			self.mainBeamList[listName][beamName].beamInfo['dataGenerated']=dataGenerated
			self.lastOperation='Done'
		elif self.mainBeamList[listName][beamName].beamInfo['beamType']=='gauss': 
			self.mainBeamList[listName][beamName].defineBeam(NA, x, y, xTilt, yTilt, z)
			self.mainBeamList[listName][beamName].changeWavelength(wavelength)
			self.mainBeamList[listName][beamName].changeCorrectionWavelength(correctionWavelength)
			self.mainBeamList[listName][beamName].beamInfo['dataGenerated']=dataGenerated
			self.lastOperation='Done'
		else:
			info('MiserbBeamController: beam type not supported!')
			self.lastOperation='Failed'
			
	def changeBeamName(self, listName, oldBeamName, newBeamName):
		if (isinstance(listName,basestring) and isinstance(oldBeamName,basestring) and isinstance(newBeamName,basestring)) == False:
			info('MiserbBeamController: listName, oldBeamName and newBeamName have to be string input!')
			self.lastOperation='Failed'
			return
		if self.mainBeamList.has_key(listName):
			if self.mainBeamList[listName].has_key(newBeamName):
				info('MiserbBeamController: New beam name already exists!')
				self.lastOperation='Failed'
			else:
				if self.mainBeamList[listName].has_key(oldBeamName):
					beamList=self.mainBeamList[listName].copy()
					self.mainBeamList[listName][newBeamName]=beamList[oldBeamName]
					self.delBeam(listName,oldBeamName)
					self.saveBeam(listName, newBeamName) 
					self.lastOperation='Done'
				else:
					info('MiserbBeamController: Old beam name does not exists!')
					self.lastOperation='Failed'
		else:
			info('MiserbBeamController: List does not exist!')
			self.lastOperation='Failed'
	
	def changeBeamListName(self, oldListName, newListName):
		if (isinstance(oldListName,basestring) and isinstance(newListName,basestring)) == False:
			info('MiserbBeamController: oldlistName and newListName have to be string input!')
			self.lastOperation='Failed'
			return
		if self.mainBeamList.has_key(oldListName):
			if self.mainBeamList.has_key(newListName):
				info('MiserbBeamController: New list name already exists!')
				self.lastOperation='Failed'
			else:
				if self.mainBeamList.has_key(oldListName):
					self.mainBeamList[newListName]=self.mainBeamList[oldListName].copy()
					self.delList(oldListName) 
					self.saveBeamList(newListName)
					self.lastOperation='Done'
				else:
					info('MiserbBeamController: Old list name does not exists!')
					self.lastOperation='Failed'
		else:
			info('MiserbBeamController: List does not exist!')
			self.lastOperation='Failed'
	
	def copyBeam(self, oldListName, beamName, newListName):
		if (isinstance(oldListName,basestring) and isinstance(newListName,basestring) and isinstance(beamName,basestring)) == False:
			info('MiserbBeamController: oldlistName, beamName and newListName have to be string input!')
			self.lastOperation='Failed'
			return
		if self.mainBeamList.has_key(newListName):
			if self.mainBeamList.has_key(oldListName):
				if newListName == oldListName:
					info('Old and new List identical')
					return
				else:
					if self.mainBeamList[oldListName].has_key(beamName):
						self.mainBeamList[newListName][beamName]=self.mainBeamList[oldListName][beamName]
						self.saveBeam(newListName, beamName) 
					else:
						info('MiserbBeamController: Original beam does not exists!')
						self.lastOperation='Failed'
			else:
				info('MiserbBeamController: Original list does not exists!')
				self.lastOperation='Failed'
		else:
			info('MiserbBeamController: Destination list does not exists!')
			self.lastOperation='Failed'
	
	def delBeam(self, listName, beamName):
		if (isinstance(listName,basestring) and isinstance(beamName,basestring)) == False:
			info('MiserbBeamController: listName and beamName have to be string input!')
			self.lastOperation='Failed'
			return
		
		del self.mainBeamList[listName][beamName]
		
		path=self.hologramControllerSettings.beamFilePath + '\\' + listName	
		keyList=self.mainBeamList[listName].keys()
		self._writeStrListToFile(keyList, 'beamList', path)
		
		path=self.hologramControllerSettings.beamFilePath + '\\' + listName	+ '\\' + beamName
		if os.path.isfile(path + '/holo.npy'):
			os.remove(path + '/holo.npy')
		if os.path.isfile(path + '/Log_' + 'beamInfo.txt'):
			os.remove(path + '/Log_' + 'beamInfo.txt')
		if os.path.isdir(path):
			os.rmdir(path)
	
	def delList(self, listName):
		if isinstance(listName,basestring) == False:
			info('MiserbBeamController: listName has to be string input!')
			self.lastOperation='Failed'
			return
		
		keyList=self.mainBeamList[listName].keys()
						
		for i in range(len(keyList)):
			self.delBeam(listName, keyList[i])
				
		path=self.hologramControllerSettings.beamFilePath + '\\' + listName
		
		if os.path.isfile(path + '/Log_' + 'beamList' + '.txt'):
			os.remove(path + '/Log_' + 'beamList' + '.txt')
		
		if os.path.isdir(path):
			os.rmdir(path)
		
		del self.mainBeamList[listName]
		
		path=self.hologramControllerSettings.beamFilePath
		keyList=self.mainBeamList.keys()
		self._writeStrListToFile(keyList, 'mainBeamList', path)		
	
	def saveAllBeams(self):
		path=self.hologramControllerSettings.beamFilePath
		if not os.path.isdir(path):
			os.mkdir(path)
		
		keyList=self.mainBeamList.keys()
		self._writeStrListToFile(keyList, 'mainBeamList', path)
				
		for i in range(len(keyList)):
			self.saveBeamList(keyList[i])
			
		info('MiserbBeamController: All beams saved!')
	
	def saveBeamList(self, listName):
		if isinstance(listName,basestring) == False:
			info('MiserbBeamController: listName has to be string input!')
			self.lastOperation='Failed'
			return
		
		path=self.hologramControllerSettings.beamFilePath + '\\' + listName
		if not os.path.isdir(path):
			os.mkdir(path)
		
		keyList=self.mainBeamList[listName].keys()
		self._writeStrListToFile(keyList, 'beamList', path)
				
		for i in range(len(keyList)):
			self.saveBeam(listName, keyList[i])
		
		path=self.hologramControllerSettings.beamFilePath	
		keyList=self.mainBeamList.keys()
		self._writeStrListToFile(keyList, 'mainBeamList', path)
	
	def saveBeam(self, listName, beamName):
		if (isinstance(listName,basestring) and isinstance(beamName,basestring)) == False:
			info('MiserbBeamController: listName and beamName have to be string input!')
			self.lastOperation='Failed'
			return
		
		path=self.hologramControllerSettings.beamFilePath + '\\' + listName	
		keyList=self.mainBeamList[listName].keys()
		self._writeStrListToFile(keyList, 'beamList', path)
		
		path=self.hologramControllerSettings.beamFilePath + '\\' + listName	+ '\\' + beamName
		if not os.path.isdir(path):
			os.mkdir(path)
		
		if hasattr(self.mainBeamList[listName][beamName],'dataCorr'):
			N.save((path + '/holo'), self.mainBeamList[listName][beamName].dataCorr)
		
		beamInfoString=self._getBeamInfoString(listName, beamName)
		
		if os.path.isfile(path + '/Log_beamInfo.txt'):
			os.remove(path + '/Log_beamInfo.txt')
		Utilities.outputAssistant(beamInfoString, 'beamInfo', 0,1,0,folder=path,fileType='txt',time=False,gui=None)	
				
	
	def loadAllBeams(self):
		path=self.hologramControllerSettings.beamFilePath
		if os.path.isfile((path + '\\Log_mainBeamList.txt')):
			mainBeamList=Utilities.load((path + '\\Log_mainBeamList.txt'),'txt')
			for i in range(1,len(mainBeamList)):
				self.newBeamList(mainBeamList[i])
		
			keyList=self.mainBeamList.keys()
			for i in range(len(keyList)):
				self.loadBeamList(keyList[i])
	
	def loadBeamList(self, listName):	
		if isinstance(listName,basestring) == False:
			info('MiserbBeamController: listName has to be string input!')
			self.lastOperation='Failed'
			return
		
		path=self.hologramControllerSettings.beamFilePath + '\\' + listName
		beamList=Utilities.load((path + '\\Log_beamList.txt'),'txt')
		for i in range(1,len(beamList)):
			self.loadBeam(listName, beamList[i])
	
	def loadBeam(self, listName, beamName):
		if (isinstance(listName,basestring) and isinstance(beamName,basestring)) == False:
			info('MiserbBeamController: listName and beamName have to be string input!')
			self.lastOperation='Failed'
			return
		
		path=self.hologramControllerSettings.beamFilePath + '\\' + listName + '\\' + beamName
		beamInfoList=Utilities.load((path + '\\Log_beamInfo.txt'),'txt')
				
		beamInfo={}
		possibleKeyswithNumber=['xTilt', 'yTilt', 'NA', 'gaussFilter', 'x', 'y', 'wavelength', 'z', 'zLength', 'section', 'sectionRotate']
		for i in range(len(possibleKeyswithNumber)):
			if (beamInfoList[i+1]=='')==False:
				beamInfo[possibleKeyswithNumber[i]]=N.double(beamInfoList[i+1])
			else:
				beamInfo[possibleKeyswithNumber[i]]=None
		possibleKeyswithBoolean=['dataSet','dataGenerated']
		for i in range(len(possibleKeyswithBoolean)):
			if (beamInfoList[i+1+len(possibleKeyswithNumber)]=='')==False:
				if beamInfoList[i+1+len(possibleKeyswithNumber)]=='True':
					beamInfo[possibleKeyswithBoolean[i]]=True
				elif beamInfoList[i+1+len(possibleKeyswithNumber)]=='False':
					beamInfo[possibleKeyswithBoolean[i]]=False
				else:
					beamInfo[possibleKeyswithBoolean[i]]=None
			else:
				beamInfo[possibleKeyswithBoolean[i]]=None
		possibleKeyswithString=['beamType', 'correctionWavelength']
		for i in range(len(possibleKeyswithString)):
			if (beamInfoList[i+1+len(possibleKeyswithString)+len(possibleKeyswithString)]=='')==False:
				beamInfo[possibleKeyswithString[i]]=beamInfoList[i+1+len(possibleKeyswithNumber)+len(possibleKeyswithBoolean)]
			else:
				beamInfo[possibleKeyswithString[i]]=None
		
		if beamInfo['beamType']=='bessel':
			self.newBesselBeam(listName,beamName)
		elif beamInfo['beamType']=='gauss':
			self.newGaussBeam(listName,beamName)
		
		if beamInfo['dataSet']==True:
			self.defineBeam(listName, beamName, beamInfo['NA'], beamInfo['x'], beamInfo['y'], beamInfo['xTilt'], beamInfo['yTilt'], beamInfo['z'], beamInfo['zLength'], beamInfo['gaussFilter'], beamInfo['section'], beamInfo['sectionRotate'], beamInfo['wavelength'], beamInfo['correctionWavelength'], beamInfo['dataGenerated'])
		
		if os.path.isfile(path + '\\holo.npy'):
			dataArray=N.load((path + '\\holo.npy'))
			self.mainBeamList[listName][beamName].SLMBitmap=numpyArrayToBitmap(dataArray.copy())
			self.mainBeamList[listName][beamName].dataCorr=dataArray.copy()
				
	def getFolders(self):
		return list(self.mainBeamList.keys())
	
	def getBeamsInFolder(self,folderName):
		return list(self.mainBeamList[folderName].keys())
	
	def getBeam(self, folderName, beamName):
		return self.mainBeamList[folderName][beamName]
			
	def _getBeamInfoString(self, listName, beamName):
		if (isinstance(listName,basestring) and isinstance(beamName,basestring)) == False:
			info('MiserbBeamController: listName and beamName have to be string input!')
			self.lastOperation='Failed'
			return
		
		string=''
		possibleKeyswithNumber=['xTilt', 'yTilt', 'NA', 'gaussFilter', 'x', 'y', 'wavelength', 'z', 'zLength', 'section', 'sectionRotate']
		for i in range(len(possibleKeyswithNumber)):		
			if self.mainBeamList[listName][beamName].beamInfo.has_key(possibleKeyswithNumber[i]):
				string=string+str(self.mainBeamList[listName][beamName].beamInfo[possibleKeyswithNumber[i]])+'\n'
			else:
				string=string+''+'\n'
		possibleKeyswithBoolean=['dataSet','dataGenerated']
		for i in range(len(possibleKeyswithBoolean)):		
			if self.mainBeamList[listName][beamName].beamInfo.has_key(possibleKeyswithBoolean[i]):
				string=string+str(self.mainBeamList[listName][beamName].beamInfo[possibleKeyswithBoolean[i]])+'\n'
			else:
				string=string+''+'\n'
		possibleKeyswithString=['beamType', 'correctionWavelength']
		for i in range(len(possibleKeyswithString)):		
			if self.mainBeamList[listName][beamName].beamInfo.has_key(possibleKeyswithString[i]):
				string=string+self.mainBeamList[listName][beamName].beamInfo[possibleKeyswithString[i]]+'\n'
			else:
				string=string+''+'\n'
				
		return string		
	
	def _writeStrListToFile(self, listToWrite, fileName, folder):
		string=''
		for i in range(len(listToWrite)):
			string=string+listToWrite[i]+'\n'
		if os.path.isfile(folder + '/Log_' + fileName + '.txt'):
			os.remove(folder + '/Log_' + fileName + '.txt')
		Utilities.outputAssistant(string, fileName, 0,1,0,folder=folder,fileType='txt',time=False,gui=None)		
	
	def alignAll(self, listName, beamName, angleTolerance):
		
		if (isinstance(listName,basestring) and isinstance(beamName,basestring)) == False:
			info('MiserbBeamController: listName and beamName have to be string input!')
			self.lastOperation='Failed'
			return
		
		if self.mainBeamList.has_key(listName):
			if self.mainBeamList[listName].has_key(beamName):
			
				beamInfo=self.getBeam(listName, beamName).beamInfo
			
				if beamInfo['beamType']=='bessel':
					self.AU.alignAll(beamInfo['NA'], angleTolerance, beamInfo['wavelength'], beamInfo['correctionWavelength'], beamInfo['z'], beamInfo['zLength'], beamInfo['gaussFilter'])
				else:
					info('MiserbBeamController: Alignment not possible for this kind of beam!')
					self.lastOperation='Failed'
				
			else:
				info('MiserbBeamController: Beam does not exists!')
				self.lastOperation='Failed'
		else:
			info('MiserbBeamController: List does not exists!')
			self.lastOperation='Failed'
		
	def alignxPos(self, listName, beamName):
		
		if (isinstance(listName,basestring) and isinstance(beamName,basestring)) == False:
			info('MiserbBeamController: listName and beamName have to be string input!')
			self.lastOperation='Failed'
			return
		
		if self.mainBeamList.has_key(listName):
			if self.mainBeamList[listName].has_key(beamName):
			
				beamInfo=self.getBeam(listName, beamName).beamInfo
			
				if beamInfo['beamType']=='bessel':
					self.AU.measureXPos(beamInfo['NA'], beamInfo['wavelength'], beamInfo['correctionWavelength'], beamInfo['z'], beamInfo['zLength'], beamInfo['gaussFilter'])
				else:
					info('MiserbBeamController: Alignment not possible for this kind of beam!')
					self.lastOperation='Failed'
				
			else:
				info('MiserbBeamController: Beam does not exists!')
				self.lastOperation='Failed'
		else:
			info('MiserbBeamController: List does not exists!')
			self.lastOperation='Failed'
	
	def alignxzAngle(self, listName, beamName, angleTolerance):
		
		if (isinstance(listName,basestring) and isinstance(beamName,basestring)) == False:
			info('MiserbBeamController: listName and beamName have to be string input!')
			self.lastOperation='Failed'
			return
		
		if self.mainBeamList.has_key(listName):
			if self.mainBeamList[listName].has_key(beamName):
			
				beamInfo=self.getBeam(listName, beamName).beamInfo
			
				if beamInfo['beamType']=='bessel':
					self.AU.measureXZAngle(beamInfo['NA'], angleTolerance, beamInfo['wavelength'], beamInfo['correctionWavelength'], beamInfo['z'], beamInfo['zLength'], beamInfo['gaussFilter'])
				else:
					info('MiserbBeamController: Alignment not possible for this kind of beam!')
					self.lastOperation='Failed'
				
			else:
				info('MiserbBeamController: Beam does not exists!')
				self.lastOperation='Failed'
		else:
			info('MiserbBeamController: List does not exists!')
			self.lastOperation='Failed'
	
	def alignyPos(self, listName, beamName):
		
		if (isinstance(listName,basestring) and isinstance(beamName,basestring)) == False:
			info('MiserbBeamController: listName and beamName have to be string input!')
			self.lastOperation='Failed'
			return
		
		if self.mainBeamList.has_key(listName):
			if self.mainBeamList[listName].has_key(beamName):
			
				beamInfo=self.getBeam(listName, beamName).beamInfo
			
				if beamInfo['beamType']=='bessel':
					self.AU.measureYPos(beamInfo['NA'], beamInfo['wavelength'], beamInfo['correctionWavelength'], beamInfo['z'], beamInfo['zLength'], beamInfo['gaussFilter'])
				else:
					info('MiserbBeamController: Alignment not possible for this kind of beam!')
					self.lastOperation='Failed'
				
			else:
				info('MiserbBeamController: Beam does not exists!')
				self.lastOperation='Failed'
		else:
			info('MiserbBeamController: List does not exists!')
			self.lastOperation='Failed'
	
	def alignyzAngle(self, listName, beamName, angleTolerance):
		
		if (isinstance(listName,basestring) and isinstance(beamName,basestring)) == False:
			info('MiserbBeamController: listName and beamName have to be string input!')
			self.lastOperation='Failed'
			return
		
		if self.mainBeamList.has_key(listName):
			if self.mainBeamList[listName].has_key(beamName):
			
				beamInfo=self.getBeam(listName, beamName).beamInfo
			
				if beamInfo['beamType']=='bessel':
					self.AU.measureYZAngle(beamInfo['NA'], angleTolerance, beamInfo['wavelength'], beamInfo['correctionWavelength'], beamInfo['z'], beamInfo['zLength'], beamInfo['gaussFilter'])
				else:
					info('MiserbBeamController: Alignment not possible for this kind of beam!')
					self.lastOperation='Failed'
				
			else:
				info('MiserbBeamController: Beam does not exists!')
				self.lastOperation='Failed'
		else:
			info('MiserbBeamController: List does not exists!')
			self.lastOperation='Failed'
		
class AlignUnit:
	"""A AllignUnit contains tools to align BesselBeam and GaussBeam"""
	
	def __init__(self, hologramSettings, hologramControllerSettings, cameraManager, slmWindow):
		self.hologramControllerSettings=hologramControllerSettings
		self.hologramSettings=hologramSettings
		self.cameraManager=cameraManager
		self.cam=self.cameraManager.camera
		self.slmWindow=slmWindow
			
		self.XZAngle={}
		self.XPos={}
		self.YZAngle={}
		self.YPos={}
		self.loadAlignmentData()
		
		self.outputData=[]
		self.outputData2=[]
		
		self.alignUnitControlEvents = {
		'yDataCalculated' : thr.Event(),
		'xzAngleMeasured' : thr.Event(),
		'yzAngleMeasured' : thr.Event(),
		'xPosMeasured' : thr.Event(),
		'yPosMeasured' : thr.Event(),
		'auWorking' : thr.Event()}
				
		self.alignUnitControlEvents['yDataCalculated'].set()
		self.alignUnitControlEvents['xzAngleMeasured'].set()
		self.alignUnitControlEvents['yzAngleMeasured'].set()
		self.alignUnitControlEvents['xPosMeasured'].set()
		self.alignUnitControlEvents['yPosMeasured'].set()
		self.alignUnitControlEvents['auWorking'].clear()
		
		self.yDataAngle=None
		self.yDataPos=None
		
	def alignAll(self, probeNA, angleTolerance, wavelength, correctionWavelength, z, zLength, gaussFilter):
		
		if self.alignUnitControlEvents['auWorking'].isSet():
			info('AlignUnit: Can not start! AlignUnit is working')
			return
		
		self.running=True
		self.alignAllThread = alignAllThread(self, probeNA, angleTolerance, wavelength, correctionWavelength, z, zLength, gaussFilter)
		self.alignAllThread.start()	
	
	def stop(self):
		self.running=False
		info('AlignUnit: Stoped!') 		
				
	def measureXZAngle(self, probeNA, angleTolerance, wavelength, correctionWavelength, z, zLength, gaussFilter):
		
		if self.alignUnitControlEvents['auWorking'].isSet():
			info('AlignUnit: Can not start! AlignUnit is working')
			return
		
		self.alignUnitControlEvents['auWorking'].set()
		
		self.running=True
		self.measureXZAngleThread = measureXZAngleThread(self, probeNA, angleTolerance, wavelength, correctionWavelength, z, zLength, gaussFilter)
		self.measureXZAngleThread.start()
	
	def measureYZAngle(self, probeNA, angleTolerance, wavelength, correctionWavelength, z, zLength, gaussFilter):
		
		if self.alignUnitControlEvents['auWorking'].isSet():
			info('AlignUnit: Can not start! AlignUnit is working')
			return
		
		self.alignUnitControlEvents['auWorking'].set()
		
		self.running=True
		self.measureYZAngleThread = measureYZAngleThread(self, probeNA, angleTolerance, wavelength, correctionWavelength, z, zLength, gaussFilter)
		self.measureYZAngleThread.start()
	
	def measureXPos(self, probeNA, wavelength, correctionWavelength, z, zLength, gaussFilter):
		
		if self.alignUnitControlEvents['auWorking'].isSet():
			info('AlignUnit: Can not start! AlignUnit is working')
			return
		
		self.alignUnitControlEvents['auWorking'].set()
		
		self.running=True
		self.measureXPosThread = measureXPosThread(self, probeNA, wavelength, correctionWavelength, z, zLength, gaussFilter)
		self.measureXPosThread.start()
	
	def measureYPos(self, probeNA, wavelength, correctionWavelength, z, zLength, gaussFilter):
		
		if self.alignUnitControlEvents['auWorking'].isSet():
			info('AlignUnit: Can not start! AlignUnit is working')
			return
		
		self.alignUnitControlEvents['auWorking'].set()
		
		self.running=True
		self.measureYPosThread = measureYPosThread(self, probeNA, wavelength, correctionWavelength, z, zLength, gaussFilter)
		self.measureYPosThread.start()
		
	def ceckLateralBeamProfile(self, NA, wavelength):
		
		f0=1.0/(0.4*491.5*10**-9/NA)/1.45
		if wavelength > 600.0:
			f0=1.0/(0.4*491.5*10**-9/NA)/(1.45*1.6)
		
		fmax=1.2*f0
		fmin=0.8*f0

		frame = self.cam.frame

		specF = N.abs(N.fft.fftshift(N.fft.fft(frame[:,N.int(frame.shape[0]/2)])))

		x=(N.arange(N.int(-frame.shape[0]/2),N.int(frame.shape[0]/2))+1)*self.cam.magnification[0]

		df=1/(x.max()-x.min())
		fx=(N.arange(-len(x)/2,len(x)/2)+1)*df

		filter=N.zeros(len(fx))
		filter[fx>-fmax]=1
		filter[fx>-fmin]=0
		filter[fx>fmin]=1
		filter[fx>fmax]=0

		P.figure()
		P.plot(fx,frame[:,N.int(frame.shape[0]/2)])
		P.figure()
		P.plot(fx,N.log(specF)/N.log(specF).max())
		P.plot(fx,filter)
	
	def ceckAxialBeamProfile(self,dof,beamShape,multiPhoton=1,noiseElimination=0.97):
		
		"""
		dof: wanted depth of field [um]
		beamShape: 'gauss' or 'bessel'
		"""
		
		#z-profile 
		imag=self.cam.frame #getData()
		maxProjection=imag.max(axis=0)
		
		maxProjectionIndex=imag.argmax(axis=0)
				
		xindex=maxProjectionIndex[maxProjection.argmax(axis=0)]


		#wanted profile
		magnification=self.cam.magnification[1]
		maxvalue=noiseElimination*maxProjection.max()
		x=(N.arange(N.int(-imag.shape[1]/2),N.int(imag.shape[1]/2))+1)*self.cam.magnification[1]
		
		shape_ideal_bessel=maxvalue*N.e**(-(x**2/(dof/1.6651)**2))
		shape_ideal_bessel_2p=maxvalue*(N.e**(-(x**2/(dof/1.6651)**2)))**1
		shape_ideal_gauss=maxvalue*(1/(1+(x)**2/(dof/2)**2))
		shape_ideal_gauss_2p=maxvalue*(1/(1+(x)**2/(dof/1.28719)**2))**2

		P.figure()
		P.plot(x,maxvalue/2*N.ones(len(maxProjection)))
		P.plot(x,maxProjection)
				
		if beamShape=='gauss':
			if multiPhoton==1:
				P.plot(x,shape_ideal_gauss)
			elif multiPhoton==2:
				P.plot(x,shape_ideal_gauss_2p)
				
		if beamShape=='bessel':
			if multiPhoton==1:
				P.plot(x,shape_ideal_bessel)
			elif multiPhoton==2:
				P.plot(x,shape_ideal_bessel_2p)
		
	
	def getXData(self, zRange=0.5):
		"""
		zRange: ratio of used z range to total z range (not used areas left and right have same size)
		"""
		#im=self.cutBeamArea(self.cameraManager.frame, 0.8)
		lenX=N.int(self.cameraManager.frame.shape[1])
		cutArea=(1.0-zRange)/2
		im=self.cameraManager.frame[:,cutArea*lenX:(cutArea+zRange)*lenX]
		maxPosX=(im.argmax(axis=0)-(self.cam.getFrameSize()[0]/2.0-0.5))*self.cam.magnification[0]
		z=N.array(range(-len(maxPosX)/2+1,len(maxPosX)/2+1))*self.cam.magnification[1]
		m,b = polyfit(z, maxPosX, 1)
		
		self.outputData.append(maxPosX)
		self.outputData2.append(im)
				
		return N.arctan(m) , b
					
	def calcYData(self, hologram, zRange=0.5):
		
		if self.alignUnitControlEvents['auWorking'].isSet():
			info('AlignUnit: Can not start! AlignUnit is working')
			return
		
		self.alignUnitControlEvents['auWorking'].set()
		
		self.running=True
		self.calcYDataThread = calcYDataThread(self, hologram, zRange)
		self.calcYDataThread.start()
	
	def getYData(self):
		
		return self.yDataAngle, self.yDataPos
	
	def loadAlignmentData(self):
		
		dataList=[]
		with open(self.hologramControllerSettings.alignmentDataXZAnglePath,'rb') as f:
			w = csv.reader(f)
			for row in w:
				dataList.append(row)
				
		for i in range(len(dataList[0])):
			self.XZAngle[dataList[0][i]]=N.float(dataList[1][i])
			
		dataList=[]
		with open(self.hologramControllerSettings.alignmentDataYZAnglePath,'rb') as f:
			w = csv.reader(f)
			for row in w:
				dataList.append(row)
				
		for i in range(len(dataList[0])):
			self.YZAngle[dataList[0][i]]=N.float(dataList[1][i])
			
		dataList=[]
		with open(self.hologramControllerSettings.alignmentDataXPosPath,'rb') as f:
			w = csv.reader(f)
			for row in w:
				dataList.append(row)
				
		for i in range(len(dataList[0])):
			self.XPos[dataList[0][i]]=N.float(dataList[1][i])	
			
		dataList=[]
		with open(self.hologramControllerSettings.alignmentDataYPosPath,'rb') as f:
			w = csv.reader(f)
			for row in w:
				dataList.append(row)
				
		for i in range(len(dataList[0])):
			self.YPos[dataList[0][i]]=N.float(dataList[1][i])	
				
	def storeAlignmentData(self):
			
		with open(self.hologramControllerSettings.alignmentDataXZAnglePath,'wb') as f:
			w = csv.writer(f)
			w.writerow(self.XZAngle.keys())
			w.writerow(self.XZAngle.values())
		
		with open(self.hologramControllerSettings.alignmentDataYZAnglePath,'wb') as f:
			w = csv.writer(f)
			w.writerow(self.YZAngle.keys())
			w.writerow(self.YZAngle.values())
		
		with open(self.hologramControllerSettings.alignmentDataXPosPath,'wb') as f:
			w = csv.writer(f)
			w.writerow(self.XPos.keys())
			w.writerow(self.XPos.values())
		
		with open(self.hologramControllerSettings.alignmentDataYPosPath,'wb') as f:
			w = csv.writer(f)
			w.writerow(self.YPos.keys())
			w.writerow(self.YPos.values())		
	
	def setAlignmentDataZero(self, wavelength):
		
		self.XZAngle[format(wavelength, "g")]=0
		self.YZAngle[format(wavelength, "g")]=0
		self.XPos[format(wavelength, "g")]=0
		self.YPos[format(wavelength, "g")]=0
				
	def getAlignmentData(self, wavelength):
				
		AlignmentData = {"XZAngle": self.XZAngle[format(wavelength, "g")],\
						"YZAngle":	self.YZAngle[format(wavelength, "g")],\
						"XPos":self.XPos[format(wavelength, "g")],\
						"YPos":		self.YPos[format(wavelength, "g")]}
		return AlignmentData
				
	def cutBeamArea(self, image, threshold=0.8):
		"""
		Takes image of the beam and cuts the left and right area there the intensity drops to threshold.
		Returns the middle part of the image.
		"""
		
		maxProjection = N.max(image,axis=0)
		maxProjectionThreshold = maxProjection > threshold*maxProjection.max()	
		imgLabels = ndimage.label(maxProjectionThreshold)
		maxInd = N.argmax(ndimage.maximum(maxProjection, imgLabels[0], index=range(1,imgLabels[1]+1)))+1
		
		return image[:,imgLabels[0]==maxInd]	

class alignAllThread(thr.Thread):
	
	def __init__(self, AU, probeNA, angleTolerance, wavelength, correctionWavelength, z, zLength, gaussFilter):
		thr.Thread.__init__(self)
		self.AU=AU
		self.probeNA=probeNA
		self.angleTolerance=angleTolerance
		self.wavelength=wavelength
		self.correctionWavelength=correctionWavelength
		self.z=z
		self.zLength=zLength
		self.gaussFilter=gaussFilter
	
	def run(self):
		
		if self.AU.running==True:
			self.AU.alignUnitControlEvents['xzAngleMeasured'].clear()
			self.AU.measureXZAngle(self.probeNA, self.angleTolerance, self.wavelength, self.correctionWavelength, self.z, self.zLength, self.gaussFilter)
			self.AU.alignUnitControlEvents['xzAngleMeasured'].wait()
		
		if self.AU.running==True:
			self.AU.alignUnitControlEvents['yzAngleMeasured'].clear()
			self.AU.measureYZAngle(self.probeNA, self.angleTolerance, self.wavelength, self.correctionWavelength, self.z, self.zLength, self.gaussFilter)
			self.AU.alignUnitControlEvents['yzAngleMeasured'].wait()
		
		if self.AU.running==True:
			self.AU.alignUnitControlEvents['xPosMeasured'].clear()
			self.AU.measureXPos(self.probeNA, self.wavelength, self.correctionWavelength, self.z, self.zLength, self.gaussFilter)
			self.AU.alignUnitControlEvents['xPosMeasured'].wait()
		
		if self.AU.running==True:
			self.AU.alignUnitControlEvents['yPosMeasured'].clear()
			self.AU.measureYPos(self.probeNA, self.wavelength, self.correctionWavelength, self.z, self.zLength, self.gaussFilter)
			self.AU.alignUnitControlEvents['yPosMeasured'].wait()
					
class measureXZAngleThread(thr.Thread):
	
	def __init__(self, AU, probeNA, angleTolerance, wavelength, correctionWavelength, z, zLength, gaussFilter):
		thr.Thread.__init__(self)
		self.AU=AU
		self.probeNA=probeNA
		self.angleTolerance=angleTolerance
		self.wavelength=wavelength
		self.correctionWavelength=correctionWavelength
		self.z=z
		self.zLength=zLength
		self.gaussFilter=gaussFilter
	
	def run(self):
		
		if self.AU.YZAngle.has_key(format(self.wavelength, "g")):
			yTilt=self.AU.YZAngle[format(self.wavelength, "g")]
		else:
			yTilt=0
		if self.AU.YPos.has_key(format(self.wavelength, "g")):
			yPos=self.AU.YPos[format(self.wavelength, "g")]
		else:
			yPos=0
		if self.AU.XZAngle.has_key(format(self.wavelength, "g")):
			correctionAngle=self.AU.XZAngle[format(self.wavelength, "g")]
		else:
			correctionAngle=0
				
		besselBeam = Holograms.BesselBeam(self.wavelength, self.correctionWavelength, self.AU.hologramSettings, self.AU.slmWindow)
		besselBeam.defineBeam(self.probeNA, 0, -yPos, correctionAngle, yTilt, self.z, self.zLength, self.gaussFilter)
		besselBeam.update(prepareShow=True, doTiltPositionCorrection=False)
		besselBeam.show()
		besselBeam.waitTillShowen()
		T.sleep(1)
		
		actualAngle, actualPos=self.AU.getXData()
		
		maxIterations=5
		i=0
		while N.abs(actualAngle)>self.angleTolerance and i<maxIterations and self.AU.running==True:
			i=i+1
			#info('AlignUnit: Iterration:' + format(i, "g"))
			correctionAngle=correctionAngle+actualAngle	
			besselBeam.defineBeam(self.probeNA, 0, -yPos, correctionAngle, yTilt, self.z, self.zLength, self.gaussFilter)
			besselBeam.update(prepareShow=True, doTiltPositionCorrection=False)
			besselBeam.show()
			besselBeam.waitTillShowen()
			T.sleep(1)
			actualAngle, actualPos=self.AU.getXData()
			#info(str(actualAngle))
		
		if self.AU.running==True:
		
			if maxIterations==i:
				info('AlignUnit: XZAngle measurement stopped after maximum number of iterations!') 
			else:
				info('AlignUnit: XZAngle measurement successful!') 	
				self.AU.XZAngle[format(self.wavelength, "g")]=correctionAngle
		
		self.AU.alignUnitControlEvents['auWorking'].clear()
		self.AU.alignUnitControlEvents['xzAngleMeasured'].set()
		
		
class measureYZAngleThread(thr.Thread):
	
	def __init__(self, AU, probeNA, angleTolerance, wavelength, correctionWavelength, z, zLength, gaussFilter):
		thr.Thread.__init__(self)
		self.AU=AU
		self.probeNA=probeNA
		self.angleTolerance=angleTolerance
		self.wavelength=wavelength
		self.correctionWavelength=correctionWavelength
		self.z=z
		self.zLength=zLength
		self.gaussFilter=gaussFilter
	
	def run(self):
		
		if self.AU.XZAngle.has_key(format(self.wavelength, "g")):
			xTilt=self.AU.XZAngle[format(self.wavelength, "g")]
		else:
			xTilt=0
		if self.AU.YPos.has_key(format(self.wavelength, "g")):
			yPos=self.AU.YPos[format(self.wavelength, "g")]
		else:
			yPos=0
		if self.AU.YZAngle.has_key(format(self.wavelength, "g")):
			correctionAngle=self.AU.YZAngle[format(self.wavelength, "g")]
		else:
			correctionAngle=0
		

		
		besselBeam = Holograms.BesselBeam(self.wavelength, self.correctionWavelength, self.AU.hologramSettings, self.AU.slmWindow)
		besselBeam.defineBeam(self.probeNA, 0, -yPos, xTilt, correctionAngle, self.z, self.zLength, self.gaussFilter)
		besselBeam.update(prepareShow=True, doTiltPositionCorrection=False)
		besselBeam.show()
		besselBeam.waitTillShowen()
		T.sleep(1)
		info('AlignUnit: Correction Angel is:' + format(correctionAngle,'1.4f')) 
		
		self.AU.alignUnitControlEvents['yDataCalculated'].clear()
		self.AU.alignUnitControlEvents['auWorking'].clear()
		self.AU.calcYData(besselBeam)
		self.AU.alignUnitControlEvents['yDataCalculated'].wait()
		self.AU.alignUnitControlEvents['auWorking'].set()
		actualAngle, actualPos=self.AU.getYData()
		
		maxIterations=5
		i=0
		while N.abs(actualAngle)>self.angleTolerance and i<maxIterations and self.AU.running==True:
			i=i+1
			#info('AlignUnit: Iterration:' + format(i, "g"))
			correctionAngle=correctionAngle-actualAngle	
			besselBeam.defineBeam(self.probeNA, 0, 0, xTilt, correctionAngle, self.z, self.zLength, self.gaussFilter)
			besselBeam.update(prepareShow=True, doTiltPositionCorrection=False)
			besselBeam.show()
			besselBeam.waitTillShowen()
			T.sleep(1)
			info('AlignUnit: Correction Angel is:' + format(correctionAngle,'1.4f')) 	
			
			self.AU.alignUnitControlEvents['yDataCalculated'].clear()
			self.AU.alignUnitControlEvents['auWorking'].clear()
			self.AU.calcYData(besselBeam)
			self.AU.alignUnitControlEvents['yDataCalculated'].wait()
			self.AU.alignUnitControlEvents['auWorking'].set()
			actualAngle, actualPos=self.AU.getYData()
		
		if self.AU.running==True:
		
			if maxIterations==i:
				info('AlignUnit: YZAngle measurement stopped after maximum number of iterations!') 
			else:
				info('AlignUnit: YZAngle measurement successful!') 	
				self.AU.YZAngle[format(self.wavelength, "g")]=correctionAngle
		
		self.AU.alignUnitControlEvents['auWorking'].clear()
		self.AU.alignUnitControlEvents['yzAngleMeasured'].set()
		
		
class measureXPosThread(thr.Thread):
	
	def __init__(self, AU, probeNA, wavelength, correctionWavelength, z, zLength, gaussFilter):
		thr.Thread.__init__(self)
		self.AU=AU
		self.probeNA=probeNA
		self.wavelength=wavelength
		self.correctionWavelength=correctionWavelength
		self.z=z
		self.zLength=zLength
		self.gaussFilter=gaussFilter
	
	def run(self):
		
		if self.AU.XZAngle.has_key(format(self.wavelength, "g")):
			xTilt=self.AU.XZAngle[format(self.wavelength, "g")]
		else:
			xTilt=0
		if self.AU.YZAngle.has_key(format(self.wavelength, "g")):
			yTilt=self.AU.YZAngle[format(self.wavelength, "g")]
		else:
			yTilt=0
		if self.AU.YPos.has_key(format(self.wavelength, "g")):
			yPos=self.AU.YPos[format(self.wavelength, "g")]
		else:
			yPos=0
			
		besselBeam = Holograms.BesselBeam(self.wavelength, self.correctionWavelength, self.AU.hologramSettings, self.AU.slmWindow)
		besselBeam.defineBeam(self.probeNA, 0, -yPos, xTilt, yTilt, self.z, self.zLength, self.gaussFilter)
		besselBeam.update(prepareShow=True, doTiltPositionCorrection=False)
		besselBeam.show()
		besselBeam.waitTillShowen()
		T.sleep(1)
		
		actualAngle, actualPos=self.AU.getXData()
		
		info('AlignUnit: XPos measurement successful!') 	
		
		self.AU.XPos[format(self.wavelength, "g")]=actualPos
		
		self.AU.alignUnitControlEvents['auWorking'].clear()
		self.AU.alignUnitControlEvents['xPosMeasured'].set()
		
class measureYPosThread(thr.Thread):
	
	def __init__(self, AU, probeNA, wavelength, correctionWavelength, z, zLength, gaussFilter):
		thr.Thread.__init__(self)
		self.AU=AU
		self.probeNA=probeNA
		self.wavelength=wavelength
		self.correctionWavelength=correctionWavelength
		self.z=z
		self.zLength=zLength
		self.gaussFilter=gaussFilter
	
	def run(self):
		
		if self.AU.XZAngle.has_key(format(self.wavelength, "g")):
			xTilt=self.AU.XZAngle[format(self.wavelength, "g")]
		else:
			xTilt=0
		if self.AU.YZAngle.has_key(format(self.wavelength, "g")):
			yTilt=self.AU.YZAngle[format(self.wavelength, "g")]
		else:
			yTilt=0
			
		besselBeam = Holograms.BesselBeam(self.wavelength, self.correctionWavelength, self.AU.hologramSettings, self.AU.slmWindow)
		besselBeam.defineBeam(self.probeNA, 0, 0, xTilt, yTilt, self.z, self.zLength, self.gaussFilter)
		besselBeam.update(prepareShow=True, doTiltPositionCorrection=False)
		besselBeam.show()
		besselBeam.waitTillShowen()
		T.sleep(1)
		
		self.AU.alignUnitControlEvents['yDataCalculated'].clear()
		self.AU.alignUnitControlEvents['auWorking'].clear()
		self.AU.calcYData(besselBeam)
		self.AU.alignUnitControlEvents['yDataCalculated'].wait()
		self.AU.alignUnitControlEvents['auWorking'].set()
		actualAngle, actualPos=self.AU.getYData()
		
		if self.AU.running==True:
		
			info('AlignUnit: YPos measurement successful!') 	
		
			self.AU.YPos[format(self.wavelength, "g")]=actualPos
		
		self.AU.alignUnitControlEvents['auWorking'].clear()
		self.AU.alignUnitControlEvents['yPosMeasured'].set()
		
class calcYDataThread(thr.Thread):
	
	def __init__(self, AU, hologram, zRange):
		thr.Thread.__init__(self)
		self.AU=AU
		self.hologram=hologram
		self.zRange=zRange
					
	def run(self):
		
		start=-10*10**-6
		stop=10*10**-6
		step=0.3*10**-6
		
		NA=self.hologram.beamInfo['NA']
		f0=1.0/(0.4*491.5*10**-9/NA)/1.45
		if self.hologram.wavelength > 600.0:
			f0=1.0/(0.4*491.5*10**-9/NA)/(1.45*1.6) #factor 1.6 is experience
		fmax=1.2*f0
		fmin=0.8*f0
		
		y=N.arange(start,stop,step)
		x=(N.arange(N.int(-self.AU.cam.getData().shape[0]/2),N.int(self.AU.cam.getData().shape[0]/2))+1)*self.AU.cam.magnification[0]
		z=(N.arange(N.int(-self.AU.cam.getData().shape[1]/2),N.int(self.AU.cam.getData().shape[1]/2))+1)*self.AU.cam.magnification[1]
				
		
		df=1/(x.max()-x.min())
		fx=(N.arange(-len(x)/2,len(x)/2)+1)*df
		filter=N.zeros((len(x),len(z)))
		filter[fx>-fmax,:]=1
		filter[fx>-fmin,:]=0
		filter[fx>fmin,:]=1
		filter[fx>fmax,:]=0
		
		self.contrastProj = N.zeros((len(y),len(z)))
		
		ySLMPixel = N.array(N.round(y/(self.AU.hologramSettings.magnification*self.AU.hologramSettings.pixelPitch)),dtype=int)
				
		shiftedHologramList=self.generateShiftedBitmapList(self.hologram.dataCorr, ySLMPixel)
		
		self.AU.slmWindow.displayBitmap(shiftedHologramList[0])
		T.sleep(0.25)
		T.sleep(1.0/self.AU.cameraManager.getFrameRate())
					
		for i in range(len(shiftedHologramList)):
			if self.AU.running==True:
				if N.mod(i,10)==0:
					info('AlignUnit: yData calculation: ' + format(N.float(i)/len(shiftedHologramList)*100,'2.0f') + ' % ')
				lineIm=self.AU.cam.getData()
				if i < len(shiftedHologramList)-1: 
					self.AU.slmWindow.displayBitmap(shiftedHologramList[i+1])
				else:
					self.AU.slmWindow.displayBitmap(self.hologram.SLMBitmap)
				lineSpec = N.abs(N.fft.fftshift(N.fft.fft(lineIm,axis=0),axes=0))
				lineSpec_filt = filter.copy()*lineSpec.copy()
				lineContrast = lineSpec_filt.sum(axis=0)/lineSpec.sum(axis=0)
				self.contrastProj[i,:]=lineContrast
		
		if self.AU.running==True:
						
			self.AU.outputData.append(self.contrastProj)
					
			lenX=N.int(self.contrastProj.shape[1])
			cutArea=(1.0-self.zRange)/2
			im=self.contrastProj[:,cutArea*lenX:(cutArea+self.zRange)*lenX]
						
			maxPosY=y[im.argmax(axis=0)]
			z=N.array(range(-len(maxPosY)/2+1,len(maxPosY)/2+1))*self.AU.cam.magnification[1]
			m,b = polyfit(z, maxPosY, 1)
		
			self.AU.yDataAngle=-N.arctan(m)
			self.AU.yDataPos=-b
		
			self.AU.slmWindow.displayBitmap(self.hologram.SLMBitmap)
		
			info('AlignUnit: yz angel and y pos determined!')
		
		self.AU.alignUnitControlEvents['auWorking'].clear()
		self.AU.alignUnitControlEvents['yDataCalculated'].set()
									
	def get3DBeamImageSLMShift(self, y, hologram):
			
		ySLMPixel = N.array(N.round(y/(self.AU.hologramSettings.magnification*self.AU.hologramSettings.pixelPitch)),dtype=int)
				
		shiftedHologramList=self.generateShiftedBitmapList(self.hologram.dataCorr, ySLMPixel)
						
		image3D=N.zeros([len(shiftedHologramList),self.AU.cam.getData().shape[0],self.AU.cam.getData().shape[1]])
		
		for i in range(len(shiftedHologramList)):
			self.AU.slmWindow.displayBitmap(shiftedHologramList[i])
			T.sleep(0.25)
			T.sleep(1.0/self.AU.cameraManager.getFrameRate())
			image3D[i,:,:]=self.AU.cam.getData()
		
		info('AlignUnit: 3D Image of beam captured!')
		
		return image3D	
				
	def generateShiftedBitmapList(self, array, y): 
		"""
		Returns a List of bitmaps. First bitmap in List is shifted by n1 pixel (n1=start)
		Second bitmap in List is shifted by n1-step pixel
		Last bitmap in list is shifted by n2 pixel (n2=stop)  
		Input has to be a Numpy array 
		"""
		
		shiftedBitmapList=[]
		for i in range(len(y)):
			shiftedBitmapList.append(numpyArrayToBitmap(self.shiftArrayFillZero(array,y[i])))
		
		info('AlignUnit: ShiftedBitmapList calculated!')
			
		return shiftedBitmapList
	
	def shiftArrayFillZero(self, array, shift):
		
		hight=len(array[:,1])
		width=len(array[1,:])
		
		if shift<0:
			return N.concatenate((N.zeros((abs(shift),width)),array[0:hight-abs(shift),:]),axis=0)
		elif shift==0:
			return array
		else:
			return N.concatenate((array[abs(shift):hight,:],N.zeros((abs(shift),width))),axis=0)
	

# class MiserbHologramController(HologramController):
# 		
# 	def __init__(self, slmWindow, miserbConfig, cameraManager=None):
# 	
# 		"""Subclass of the HologramController class that needs a instance of
# 		the Microscoopes.Miserb.MiserbConfig
# 		
# 		Parameters:
# 		
# 		slmWindow:	window
# 					slmWindow: Window for displaying holograms. It must provide a
# 					method displayData(array) which can take a 2D NumPy array of uint8 values. 
# 					It can provide a method displayBitmap() which takes a wx.Bitmap as 
# 					argument.
# 		miserbConfig:	instance
# 					instance of the Microscoopes.Miserb.MiserbConfig class
# 		cameraManager:	see HologramController
# 		"""
# 				
# 		HologramController.__init__(self,slmWindow, cameraManager)
# 		self.miserbConfig = miserbConfig
# 		
# 		
# 	def generateHolologram(self,method,section,name, calculateBitmap=True, add=True, **kw):
# 		""" this function generates a hologram according to "method" and
# 		stores it in the "methods"-instance, the parameters are taken from
# 		"section" and can be overwritten by using "**kw"
# 		
# 		Parameters
# 		------------
# 		method: 	method of the hologram class
# 					use as method of an instance of the hologram class or one of its
# 					subclasses e.g. H = Hologram(...) -> use H.genAxicon
# 		section:	section
# 					the section must be from miserbConfig and be containing all 
# 					arguments needed for the method, MAY ALSO BE NONE
# 		name:		str
# 					name of the hologram
# 		calcBitmap:	boolean
# 					if True the Bitmap is calculated after the hologram is added to the Ctrl
# 		add:		boolean
# 					if False hologram wont be added to hologram controller 
# 		**kw:		dict
# 					the arguments in section may be overwritten and completed 
# 					by the use of **kw
# 		
# 		
# 		CAUTION: the items of **kw are not iterated, so e.g. functions will not
# 				 work
# 		"""
# 		
# 		if not type(method) == types.MethodType:
# 			return "%s is not a method"%(str(method))
# 	
# 		allargs = inspect.getargspec(method)
# 		
# 		defaultsNames = allargs[0][-len(allargs[3]):]
# 		defaults = allargs[3]
# 				
# 		argsNames = allargs[0][1:-len(allargs[3])]
# 		args = []
# 		parameters ={}
# 		
# 		try:		
# 			parameters	= self.miserbConfig.getDict(section)
# 		except:
# 			pass
# 		
# 		for i in kw:
# 			parameters[i]=kw[i]
# 			
# 		for i in xrange(len(argsNames)):
# 			if not parameters.has_key(argsNames[i]):
# 				raise ValueError, "'%s is needed in the method but \
# 					not set in given section, nor as kw'"%(argsNames[i])
# 			args.append(parameters.get(argsNames[i]))
# 			
# 		for i in xrange(len(defaultsNames)):
# 			if parameters.has_key(defaultsNames[i]):
# 				args.append(parameters.get(defaultsNames[i]))
# 			else:
# 				args.append(defaults[i])
# 		
# 		names=argsNames+defaultsNames
# 		ctrlMetaInfo=dict(zip(names,args))
# 		ctrlMetaInfo.update({"name":name})
# 		ctrlMetaInfo.update({"method":method.__name__})
# 		method.im_self.metaInfo.update({"ctrl":ctrlMetaInfo})
# 		
# 		method(*args)
# 		if add:
# 			self.addHologram(name, method.im_self.copy(), calculateBitmap)
# 	
# 	def changeHologram(self,name,index=0,args={},relative=False,calculateBitmap=True):
# 		"""changes a hologram in self.holograms if the bitmap is not calculated the hologram
# 		wont have one (it will not be copied)
# 		
# 		NOTE: only works if hologram was generated by this class (genrerateHolograms)
# 		
# 		Parameters:	
# 		-----------
# 		name:		string
# 					name of hologram
# 		index:		int
# 					number of hologram in list, -1 means all in list
# 		args:		dict
# 					Arguments which are to be changed in hologram,
# 		relative:	boolean
# 					if True the args are not changed to absolute value given but
# 					changed relative to prior value
# 					e.g. if p=3 and you want p=4 write:
# 					args={"p":4 },relative=False OR args={"p":1 },relative=True					 
# 		"""
# 		
# 		if index == -1:
# 			num = len(self.holograms[name])
# 			index = [i for i in range(num)]
# 			names = [name+repr(i) for i in index]
# 		else:
# 			index =[index]
# 				
# 		for i in index:
# 			holo = self.holograms[name][index]
# 			info = holo.metaInfo["ctrl"]
# 			for i in args:
# 				if relative:
# 					info[i]=info[i]+args[i]
# 				else:
# 					info[i]=args[i]
# 										
# 			method=holo.__getattribute__(info["method"])
# 			
# 			try: 
# 				self.miserbConfig.get(method,)
# 			except:
# 				pass
# 			if len(index)==1:
# 				self.generateHololograms(method, None, name, calculateBitmap=calculateBitmap,**info)
# 			else:
# 				self.generateHololograms(method, None, names[i], False,**info)
# 		
# 		if len(index)!=1:
# 			self.generateStackFromHolograms(names, name, True, calculateBitmap=calculateBitmap)
# 			
# 		
# 	def generateStackFromHolograms(self,hologramNames,stackName,removeHolograms=True,calculateBitmap=True):
# 		""" generates a Stack from Holograms in self.holograms and adds it to self.holograms
# 		
# 		Parameters 
# 		-----------------
# 		hologramNames:	list
# 						names of holograms to add to stack
# 		stackName:		str
# 						newName of the stack
# 		removeHolograms:boolean
# 						if True the holograms are removed from self.holograms 
# 						after been added to the stack
# 		"""	
# 		stack=[]
# 		
# 		for i in hologramNames:
# 			stack.append(self.holograms[i].copy())
# 			if removeHolograms:
# 				self.removeHologram(i)
# 		stack = [holo for hololist in stack for holo in hololist]
# 		self.addHologram(stackName, stack, calculateBitmap)		
# 						
# 			
# 	def generateHologramsFromStack(self,stackName,hologramNames=None,removeStack=False,calculateBitmap=True):
# 		""" spilts a stack of holograms to single holograms and adds them to self.holograms 
# 		
# 		Parameters
# 		--------------
# 		stackName:		str
# 						name of the new stack, wont be saved to any metaInfo
# 		hologramsName:	list or None
# 						names of the holograms to be generated, if None is given the names
# 						are retrieved from holograms.metaInfo['ctrl']['name']
# 		removeStack:	boolean
# 						if True the stack will be deleted from the hologram manager
# 		"""
# 		
# 		holos=self.holograms[stackName]
# 		if not hologramNames:
# 			try:
# 				hologramNames = [holo.metaInfo["ctrl"]["name"] for holo in holos]
# 			except:
# 				error("the holograms do not have a name given in metaInfo['ctrl']['name']")
# 					
# 		for name in zip(hologramNames,holos):
# 			self.addHologram(name[0], name[1], True)
# 		
# 		if removeStack:
# 			self.removeHologram(stackName)
# 			
# 				
# 	def saveHolograms(self, hologramNames, namePrefix='', nameSuffix='', metaData={}):
# 		"""Saves the given holograms or stacks as single files in the current 
# 		working folder.
# 		
# 		based on Holograms.saveHolograms2
# 		
# 		Parameters
# 		---------------
# 		hologramNames: 	list
# 						[name1,name2,name3,...] -> names of the holograms or stacks to be saved 
# 						names of the holograms or stacks in self.holograms each name is saved to 
# 						its own file
# 		namePrefix:		string
# 						prefix of the filename(s)
# 		nameSuffix:		string
# 						suffix of the filename(s)
# 		metaData: 		list of dicts
# 						insert properties in this scheme metaData=[{"0":metaDataName0_Holo0},{"0":metaDataName1_Holo0,"1":...}]
# 						depending on howMany holograms the "name" contains and which one you want to address
# 						metaDataNameX_HoloY has to be a dict""" 
# 		if type(hologramNames)!=type([]):	hologramNames = [hologramNames]
# 		if type(metaData) !=type([]):	metaData = [metaData]	
# 		
# 		fileName = [namePrefix + name + nameSuffix for name in hologramNames]
# 		for iHolo in range(len(fileName)): 
# 			Holograms.saveHologram2(fileName[iHolo], hologramNames[iHolo], self.holograms[hologramNames[iHolo]],1, metaData[iHolo])
# 	
# 	
# 	def loadHolograms(self, fileNames, path, namePrefix='', nameSuffix='',calculateBitmap = True):
# 		"""Loads a list of saved files from the current folder of path to 
# 		the hologram dictionary 
# 				
# 		based on Holograms.loadHologram2
# 		
# 		Parameters
# 		----------------
# 		
# 		fileNames:	list 
# 					names of the holograms to be loaded, 
# 					if an element in the list represents a stack of 
# 					holograms it will be loaded as such
# 		path:		str
# 					absolute path to the folder containing the hologram files
# 		filePrefix:	str
# 					if the hologram does not have a name or is a stack
# 					the filename will be chosen as name WITHOUT namePrefix
# 		filePrefix:	str
# 					if the hologram does not have a name or is a stack
# 					the filename will be chosen as name WITHOUT nameSuffix
# 		"""
# 		
# 		for name in fileNames:
# 			filePath = path + '\\' + name 
# 			holo = Holograms.loadHologram2(filePath)
# 			if len(holo) == 1:
# 				try:
# 					name = holo [0].metaInfo["ctrl"]["name"]
# 				except:
# 					pass
# 				try:
# 					name = holo[0].metaInfo["name"]
# 					holo[0].metaInfo["ctrl"]["name"] = name
# 					holo[0].metaInfo.pop("name")
# 				except:
# 					name = name.rstrip(nameSuffix).lstip(namePrefix)
# 					holo[0].metaInfo["ctrl"]["name"] = name
# 			else:
# 				name = name.rstrip(nameSuffix).lstip(namePrefix)
# 				holo[0].metaInfo["ctrl"]["name"] = name
# 			
# 			self.addHologram(name, holo, calculateBitmap)
# 		
# 				
# 	def updateControlWindow(self, *args):
# 		"""Calls the update function of its GUI-controlWindow.
# 		
# 		@param *args: optional; specifies which part of the GUI to update
# 		@type *args: string -> list of strings"""
# 		if self.controlWindow and self.updateGUI and \
# 		  hasattr(self.controlWindow, 'update'):
# 			self.controlWindow.update(*args)


		