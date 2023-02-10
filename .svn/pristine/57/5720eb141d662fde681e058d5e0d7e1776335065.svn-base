'''
Created on 03.05.2016

@author: Dominic

This microscope bases on the kSelect microscope from Leo and is used to couple managers for the camera, 
piezo and galvos to process multiple tasks and record 3D stacks automatically.

Although I do not advice to use these functions, one can assign two different jobs that 
either set parameters and acquire an image or save all recorded images to one stack. 
For job definitions please have a look at the information given in __init__(params)

A job list can be generated best via the function Stack3D(params) which will generate
all necessary jobs to record and save the wanted stack. Params doesnt cover all parameters 
needed for the trajectory. Constant ones like SampleRate and frequency can be set within 
__init__(params)

For multiple stacks one can use the function stdExperiment(params).

Issues:
- All settings are defined within this class, after starting the thread you can only access 
them via the shell, typing smth. like "rocs.tSampleRate = 100000" setting local 
variables directly

- functions to only acquire a frame for a specific region - handled by the cameraManager - 
are not implemented yet. Have a look in _acquieFrame(). I would advise to implement a 
function to manually set the wanted region, so _acquireFrame() directly can access a local
variable not to complicate the parameters passed to _acquireFrame()
'''
# Import
from MicroscopyPython.Core import info
import threading
import MicroscopyPython as M
from MicroscopyPython.DataStructures.Convert.Tiff import waveToTIFFStack
import Theory
import numpy as N
import datetime
import time
import os
import wx
from MicroscopyPython.Devices.Laser import Laser
import matlab.engine

# Class for the Question Dialog
class MyQuestionDialog(wx.Dialog):
	def __init__(self, parent, title, caption):
		style = wx.DEFAULT_FRAME_STYLE^(wx.CLOSE_BOX|wx.MAXIMIZE_BOX)
		super(MyQuestionDialog, self).__init__(parent, -1, title, style=style)
		text = wx.StaticText(self, -1, caption)
		buttons = self.CreateButtonSizer(wx.OK)
		sizer = wx.BoxSizer(wx.VERTICAL)
		sizer.Add(text, 0, wx.ALL, 5)
		sizer.Add(buttons, 0, wx.EXPAND|wx.ALL, 5)
		self.SetSizerAndFit(sizer)


class rocs(threading.Thread):
	def __init__(self, cameraManager, GalvoPositioner, TrajectoryController, piezoManager, laserBlue, workingdirectory = None):
		"""		
		@param cameraManager: The CameraManager to be used by this
		Microscope object.
		@type cameraManager: L{FlowControl.CameraManager}
		
		@param GalvoPositioner: The Positioner to move the sample.
		@type positioner:  L{Positioners.Positioner}
		
		@param polRotatorPositioner: The Positioner to move the sample.
		@type positioner:  L{Positioners.Positioner}
		"""
		threading.Thread.__init__(self)
		info("Initializing Microscope")
		self.cameraManager = cameraManager
		self.galvo = GalvoPositioner
		self.TrajectoryController = TrajectoryController
		self.piezo = piezoManager
		self.laser = laserBlue
				
		self.joblist = [] #this list contains all positions/commands to generate the wanted stacks
		'''
		job[0] := z-position
		job[1] := radius
		job[2] := with (noBG=0) or without (noBG=1) Background substraction
		job[3] := checks if we record the first image (firstImage = 1) or not (firstImage = 0). 
				  In case its the first image we have to setup galvo and mipos 
		'''
		
		self.images = []
		self.state = 'Idle'		
		
		self.dt = self.cameraManager.camera.expTime*10 
		self.tSampleRate = self.galvo.sampleRate #sampleRate for trajectory
		self.tfrequency = 100 #frequency for trajectory
		self.tx = 0.0e-6 # x-offset
		self.ty = 0.0e-6 # y-offset
		self.runvar = 0
		self.currentRadius = N.NaN
		self.zPosition = N.NaN
		self.numberOfMovie = 0
		
		self.askProceedPower=MyQuestionDialog(None, "Ready?","Power adjusted?")
		self.askProceedPower.Bind(wx.EVT_BUTTON, self.askProceedMessagePower, id=wx.ID_OK)
		
		self.askProceedBG=MyQuestionDialog(None,"Ready?","Record BG image?")
		self.askProceedBG.Bind(wx.EVT_BUTTON, self.askProceedMessageBG, id=wx.ID_OK)
		
		self.askProceedImage=MyQuestionDialog(None,"Ready?","Record real image?")
		self.askProceedImage.Bind(wx.EVT_BUTTON, self.askProceedMessageImage, id=wx.ID_OK)
		
		self.micStateEvents = {'proceedPower' : threading.Event(), 'proceedBG' : threading.Event(), 'proceedImage' : threading.Event()}
		self.micStateEvents['proceedPower'].clear()
		self.micStateEvents['proceedBG'].clear()
		self.micStateEvents['proceedImage'].clear()
		
		self.startSonyCam()

	def startSonyCam(self):
		os.system("taskkill /f /im  Matlab.exe")
		time.sleep(.5)
		self.eng = matlab.engine.start_matlab()
		time.sleep(3)
		self.eng.addpath('D:\Dropbox\Programs\sonyCamera','-end')
		self.eng.SonyCam(nargout = 0)
		
	def run(self):
		'''
		standard thread function that keeps thread alive. It checks whether there are 
		new jobs and processes these. It might seem to be coded too complicated but 
		this will allow you to add feedback or new functions without changing 
		existing methods. Please use "Idle" and "Working" as identifiers.
		'''		
		while True:			
			if self.state == 'Idle':
				if len(self.joblist) == 0:
					pass
				else:
					self.state = 'Working'					

			if self.state == 'Working':
				if len(self.joblist) == 0:
					self.state = 'Idle'
					info("All jobs processed - You are a great person!");
				else:
					self._processJob()
					if len(self.joblist) == 0:
						self.state = 'Idle'
						info("All jobs processed - You are a great person!");

	def addJob(self, job):
		'''
		not needed but might be useful for debugging or manual access to job list
		'''
		self.joblist.append(job)
		
	def addJobs(self, jobs):
		'''
		adds all wanted jobs to process one stack. Saving of the stack is 
		added automatically
		'''
		i = 0
		while i<len(jobs):
			self.addJob(jobs[i])
			i = i+1
		
	def clearJobs(self, saveStack = False):
		'''
		empties the job list and the list of images. Images will be saved 
		first if saveStack is set to True
		'''
		if saveStack:
			self._saveStack(self.joblist[0][1])
		while len(self.joblist) != 0:
			self.joblist.pop(0)
		self.images = []
			
	def Stack3D(self, dz = 0.0, numberOfImages = 1, radius = 600, noBG = 1):
		'''
		Adds all jobs to record and save a stack of images for one radius and 
		multiple z-Positions of the piezo. Be sure to focus on object first as 
		all z-Positions will be arranged symmetrically around the current position.
		dz (um): Separation of the z-Slices
		numberofimages (): number of z-Slices
		radius (mV) rocs Radius
		
		'''
		if N.isnan(self.zPosition):
			self.zPosition = self.piezo.position
			zPosition = self.zPosition
		else:
			zPosition = self.zPosition
			
		zpositions = (N.arange(numberOfImages)-numberOfImages/2.)*dz*1E-6+zPosition
		info(zpositions)
		jobs = []
		i = 0
		while i<numberOfImages:
			if i==0:
				firstImage = 1
			else:
				firstImage = 0
				
			jobs.append([zpositions[i], radius, noBG, firstImage])
			i = i+1		
		self.addJobs(jobs)
		
		
	def stdExperiment(self, dz = 0.05, numberOfImages = 50, radii = N.array([ 20,  40,  60,\
																			80, 100, 120, 140,\
																			 160, 180, 200, 220,\
																			  240, 260, 280, 300,\
																			   320, 340, 360, 380,\
																			    400, 420, 440, 460,\
																			     480, 500, 520, 540,\
																			      560, 580, 600, 620,\
																			       640, 660, 680, 700]), noBG = 1):
		'''
		Generates multiple Stack3D jobslist according to the given list of radii
		'''
		i = 0
		while i<len(radii):
			self.Stack3D(dz, numberOfImages, radii[i], noBG)
			i = i+1

	def startRocsFluo(self, radius = 650, expTime = 0.1, tau = 200):
		#tau  maximum stream time to not fill the RAM. Theoretically 500s should be possible: 
						#One frame in MATLABs mj2 format requires 0.8MB (@ 1280 x 960, 12bit) \ 
						# Since MATLAB/Sony cam are too slow to write all data directly to disk the maximum amount of RAM is filled after 40GB/0.8MB = 50000 frames \
						# 100fps the maximum duration of 500s is calculated.
						# Since  the Orca Flash streams also into RAM only 200s were possible
		
		# setup all parameters for the startStream function
		region = self.cameraManager.getRegionFromFullFrame()
		filename = 'Movie_' + str(int(self.numberOfMovie)) + '__fluo_radius_' + str(int(radius)) + '_mV_' \
							+ 'ms_expTime_' + str(int(expTime*1000)) + '_ms'

		self.currentDir = os.getcwd()
		self.expTime = expTime
		self.cameraManager.setExpTime (expTime)
		self.numberOfMovie += 1
		self.cameraManager.startStream(region, filename, skip=0, average=1, \
									duration=tau, totalNrOfImages = None, timeStep=0.0, \
									streamAcquisitionTime='end', format='HDF5ImageStack', framesPerFile=None, \
									postProcessing=self._stopRocsFluo())
		self.eng.start_Movie(nargout = 0)		

	def _stopRocsFluo(self):
		# This function is called by the startstream postprocessing function after 500s.
		self.eng.stop_Movie(nargout = 0)	
		self.cameraManager.stopStream()
		os.chdir(self.currentDir)
		
		
	def startlongTimeFluo(self, radius = 650, offTime = 1., expTime = 0.1):
		
		self.currentDir = os.getcwd()
		
		self.maxRecordingTime = 5*60 # We only record 2min Videos at max!
		self.radius = radius
		self.offTime = offTime
		self.expTime = expTime
		self.lastCurrentTime = self.beginTime

		self._setRadius(radius)
		self.cameraManager.setExpTime (expTime)
		self.region = self.cameraManager.getRegionFromFullFrame()
		
		self.numberOfMovie = 0
		self.numberOfImages = 0			
		path = 'Movie_' + str(int(self.numberOfMovie)) + '__fluo_radius_' + str(int(radius)) + '_mV_offTime_' + \
							 str(int(offTime*1000)) + 'ms_expTime_' + str(int(expTime*1000)) + '_ms'

		if not os.path.exists(path):
			os.makedirs(path)
			os.chdir(path)
		else:
			info('Path already exists!!!')
			return		
		self.cameraManager.insertTodoItem('longTimeFluo', 4, self._longTimeFluo, True)		
		self.eng.start_Movie(nargout = 0)		
		self.beginTime = time.clock()
		self.cameraManager.switchOnTodoItems('longTimeFluo')
		self.f = open("timeLine.txt", "w")		

	def stoplongTimeFluo(self):
		self.eng.stop_Movie(nargout = 0)	
		self.cameraManager.switchOnTodoItems('longTimeFluo', False)
		self.f.close()
		os.chdir(self.currentDir)					
	
	def _longTimeFluo(self):	
		self.currentTime = time.clock()
		
		if self.currentTime - self.beginTime < self.maxRecordingTime:
			if self.currentTime - self.lastCurrentTime > self.offTime:
				self.laser.setState('on')
				name = 'image' + str(self.numberOfImages)
				self.cameraManager.acquireRegion(self.region, name)
				waveToTIFFStack(self.cameraManager.images[name], 0, name)
				del self.cameraManager.images[name]	
				self.f.write(str(self.currentTime) + "\n")
				self.lastCurrentTime = self.currentTime
				self.numberOfImages += 1
			else:
				self.laser.setState('off')
				return
		else:
			self.stoplongTimeFluo()
			
	def stopStreamOrca(self):
		self.cameraManager.stopStream()

	def askProceedMessageImage( self, event ):		
		self.micStateEvents['proceedImage'].set()
		self.askProceedImage.Close()
	
	def askProceedMessageBG( self, event ):		
		self.micStateEvents['proceedBG'].set()
		self.askProceedBG.Close()

	def askProceedMessagePower( self, event ):		
		self.micStateEvents['proceedPower'].set()	
		self.askProceedPower.Close()

	def _processJob(self):
		job = self.joblist[0]	
				
		if job[3]==1:
			self._setRadius(job[1])
			self.askProceedPower.Show()
			self.micStateEvents['proceedPower'].wait()
			self.micStateEvents['proceedPower'].clear()
				
		self._moveToPosition(job)
		time.sleep(self.dt)
		
		if (job[2]==0):
			self.askProceedBG.Show()
			self.micStateEvents['proceedBG'].wait()
			self.micStateEvents['proceedBG'].clear()
			self._acquireFrame(job)

			self.askProceedImage.Show()
			self.micStateEvents['proceedImage'].wait()
			self.micStateEvents['proceedImage'].clear()
		
			self._acquireFrame(job)
			self.joblist.pop(0)
			self.piezo.moveAbs([self.zPosition[0]])
		
		else:
			self._acquireFrame(job)
			time.sleep(self.dt)
			self.joblist.pop(0)
			time.sleep(self.dt)
			self.piezo.moveAbs([self.zPosition[0]])
			
	def _moveToPosition(self, job):
		'''
		good access point for debugging
		'''
		zPosition = job[0]
		self.piezo.moveAbs([zPosition])
		self._setRadius(job[1])
		
	def _setRadius(self, radius):
		
		if radius == 0:
			self._stopGalvo()
					
		else:
			if N.isnan(self.currentRadius):
				trajectory = self._generateTrajectory(radius)
				self.currentRadius = radius
				self.galvo.outputWave(trajectory)
			else:
				if self.currentRadius == radius and not self.galvo.checkWaveFormDone():
					return
				else:
					trajectory = self._generateTrajectory(radius)
					self.currentRadius = radius
					self.galvo.outputWave(trajectory)
				
					
	def _generateTrajectory(self, radius):
		'''
		Copied from trajectory controller
		'''
		
		x = self.tx
		y = self.ty
		d1 = 1e-6 * radius
		d2 = 1e-6 * radius
		phi = 0
		frequency = self.tfrequency
		sampleRate = self.tSampleRate
		laserPower = 0.0
		
		trajectory = Theory.generateEllipse([x, y], d1, d2, phi, \
				frequency, sampleRate, laserPower)
	
		return trajectory
		
	def _stopGalvo(self):
		'''
		unnecessary but stop annoying sound of galvo
		'''
		self.galvo.center()
	
	def _acquireFrame(self, job):
		if job[2]==0:
			name = 'z'+str(int(job[0]*1E9))+'_BG'

		else:
			name = 'z'+str(int(job[0]*1E9))
		path = 'radius_' + str(int(job[1])) + '(mV)_'
		region = self.cameraManager.getRegionFromFullFrame()
		self.cameraManager.acquireRegion(region, name)


		waveToTIFFStack(self.cameraManager.images[name], 0, path+name)
		del self.cameraManager.images[name]	
