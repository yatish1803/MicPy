from MicroscopyPython.Displays import Direct2dWindow

from MicroscopyPython import Holograms
from MicroscopyPython import Utilities

import MicroscopyPython.CoordinateTransforms as ct
from MicroscopyPython.DataStructures import Wave
from MicroscopyPython.Displays.Autoplot import autoPlot 

from External import fitEllipse

import matplotlib.pyplot as plt
from scipy import ndimage, stats

from time import sleep, time

from multiprocessing.pool import ThreadPool

import numpy as N
import MicroscopyPython as M

#import sys, traceback






class HoloPar:
	"""
	Class storing hologram parameters, not data arrays or bitmaps.
	This allows a flexible variation of single hologram parameters,
	while keeping other parameters untouched.
	
	Supports so far:
		grating:		type='grating'
		miserbAxicon: 	type='miserbAxicon'
		miserbLens:		type='miserbLens'
	"""
	
	def __init__(self, slm, holo):
		"""
		@param slm: 	SLM class
		@type slm:  	STED_MISERB_SLM_D2D orSTED_MISERB_SLM_WxGl
		
		@param holo: 	'491' or '560', depending which hologram these parameters
						shall be applied to
		@type holo:		string
		"""
		self.slm 	= slm
		self.holo 	= holo
		
		self.type = 0
		
		#needed for all supported holograms so far
		self.px = 0
		self.py = 0	
		
		#needed for miserbAxicon and miserbLens
		self.center = (0,0)
		self.charge = 0
		self.rLP = 0
		
		#needed for miserbAxicon
		self.pAx = 0	#axicon period
		self.rI = 0
		self.rO = 0
		
		#needed for miserbLens
		self.phase = 0
		self.rLens = 0
		self.rMask = 0
		
		self.offset = 0
		
		
	def genHolo(self):
		
		if self.holo == '491':
			holo = self.slm.H491
		elif self.holo == '560':
			holo = self.slm.H560
		else:
			M.application.warning("HoloPar: Target hologram '%s' not supported. \Abort!" %(self.holo))
			return None
		
		if self.type == 'constant':
			holo.setPhase(self.offset)
		elif self.type == 'grating':
			holo.genGrating(self.px, self.py)
		elif self.type == 'miserbAxicon':
			holo.miserbAxicon(self.pAx, self.rI, self.rO, self.rLP,\
				self.px, self.py, center = self.center, charge = self.charge)
		elif self.type == 'miserbLens':
			holo.miserbLens(self.phase, self.rLens, self.rMask, self.rLP, \
				self.px, self.py, center = self.center, charge = self.charge)
		else:
			M.application.warning("HoloPar: Type of Hologram '%s' not supported. Abort!" %(self.type))
			return None
		
		
	def printPar(self):
		M.application.info("HoloPar info: \n\t" + \
			 "Type: " + str(self.type) + "\n\t" + \
			 "Grating period px: " + str(self.px) + "\n\t" + \
			 "Grating period py: " + str(self.py) + "\n\t" + \
			 "Center: " + str(self.center) + "\n\t" + \
			 "Charge: " + str(self.charge) + "\n\t" + \
			 "Radius LP mask: " + str(self.rLP) + "\n\t" + \
			 "Axicon period: " + str(self.pAx) + "\n\t" + \
			 "Axicon inner radius: " + str(self.rI) + "\n\t" + \
			 "Axicon outer radius: " + str(self.rO) + "\n\t" + \
			 "Lens phase: " + str(self.phase) + "\n\t" + \
			 "Lens radius: " + str(self.rLens) + "\n\t" + \
			 "Lens mask radius: " + str(self.rMask))



class STED_MISERB:
	"""
	STED MISERB Microscope
	"""

	def __init__(self, settings, cmFluo, cmScat, stage, rotator, galvoPos,\
				excLaser, stedLaser, slm, holoCtrl):
		
		self.settings = settings
		self.cmFluo = cmFluo			#camera manager of camera used for fluorescence detection (currently Andor Neo)
		self.camFluo = cmFluo.camera	#camera used for fluorescence detection (currently Andor Neo)
		self.cmScat = cmScat			#camera manager of camera used for detection of scattered light (currently PhotonFocus)
		self.camScat = cmScat.camera	#camera used for detection of scattered light (currently PhotonFocus)
		self.stage = stage
		self.rotator = rotator
		self.galvoPos = galvoPos
		self.excLaser = excLaser		
		self.stedLaser = stedLaser
		self.slm = slm
		self.holoCtrl = holoCtrl
		
		#contrlWindow
		self.updateGui = False
		self.controlWindow = None
		
		#hologram parameters
		self.hpEx 			= HoloPar(self.slm, '491')
		self.hpEx.type 		= 'miserbAxicon'
		self.hpEx.pAx 		= 36
		self.hpEx.rI		= 20
		self.hpEx.rO		= 180
		self.hpEx.rLP		= 20
		self.hpEx.rLens		= 180
		self.hpEx.px		= self.settings.hpExPx
		self.hpEx.py		= self.settings.hpExPy
		self.hpEx.center	= self.settings.hpExCenter
		self.hpEx.charge	= 0
		
		self.hpSted			= HoloPar(self.slm, '560')
		self.hpSted.type 	= 'miserbAxicon'
		self.hpSted.pAx	 	= 36
		self.hpSted.rI		= 20
		self.hpSted.rO		= 180
		self.hpSted.rLP		= 20
		self.hpSted.rLens	= 180
		self.hpSted.px		= self.settings.hpStedPx
		self.hpSted.py		= self.settings.hpStedPy
		self.hpSted.center	= self.settings.hpStedCenter
		self.hpSted.charge	= 0
		
		#grating period used for fast blocking of illumination beams by SLM
		self.hpBlockPx			= 2
		self.hpBlockPy			= 2
		self.hpBlockType		= 'grating'
		
		self.hpExSlmBlocked 	= False
		self.hpStedSlmBlocked 	= False
		self.hpExPxOld 			= 0
		self.hpExPyOld			= 0
		self.hpExTypeOld		= 0
		self.hpStedPxOld 		= 0
		self.hpStedPyOld 		= 0
		self.hpStedTypeOld		= 0
		
		
		#variables for autoAlignment procedures
		self.stopAutoAlign = False
		
		self.autoAlignXZPar = {	"avgFrames":5, \
								"avgForMapping":5, \
								"maxIterations":20, \
								"intThresh":0.8,\
								"alignmentRunning":False,\
								"getTCRunning":False,\
								"deltaPyMapping":0.1,\
								"oldPy":None, \
								"frame":None,\
								"slopeSted":None,\
								"slopeEx":None,\
								"centSted":None,\
								"centEx":None,\
								"x0Sted":None,\
								"x0Ex":None,\
								"mappingSted":None,\
								"mappingEx":None,\
								"figList":[],\
								"figIt":0,\
								"thrPool":None,\
								"asyncRes":None	}

		self.autoAlignYZPar = {	"avgFrames":5, \
								"avgForMapping":1, \
								"maxIterations":10, \
								"contrastThresh":0.5,\
								"fMin":1/30.,\
								"fMax":1/8.,\
								"alignmentRunning":False,\
								"getTCRunning":False,\
								"deltaPxMapping":0.1,\
								"oldPx":None, \
								"oldCenter":None, \
								"yScanRange":1.5,\
								"yCentArray":None,\
								"yImgStack":None,\
								"yContrastProj":None,\
								"slopeSted":None,\
								"slopeEx":None,\
								"centSted":None,\
								"centEx":None,\
								"y0Sted":None,\
								"y0Ex":None,\
								"mappingSted":None,\
								"mappingEx":None,\
								"figList":[],\
								"figIt":0,\
								"thrPool":None,\
								"asyncRes":None	}

		
		#scat. camera ellipse fitting parameters
		self.cmScatEllFitThresh = 0.5
		self.cmScatEllFitKey = "cmScatEllipse"
		self.cmScatEllFitRun = False
		self.cmScatEllFitShowEll = True
		
		#scat. camera BFP finding parameters
		self.cmScatBFPFitThresh = 0.2
		self.cmScatBFPFitRun = False
		self.cmScatBFPFitShowEll = True
		self.cmScatBFPFitKeepDrawingOnClose = True
		
	
	
	#----------------- Laser Controls -----------------#
	
	def setLaserOpen(self, laser, state):
		if laser.lower() == "sted":
			if state:
				self.stedLaser.open()
			else:
				self.stedLaser.close()
		elif laser.lower() == "ex":
			if state:
				self.excLaser.open()
			else:
				self.excLaser.close()
		self.updateControlWindow('Laser')
		
	def setLaserOn(self, laser, state):
		if laser.lower() == "sted":
			if state:
				self.stedLaser.setLaserOnWaitForPower()
			else:
				self.stedLaser.setLaserOffWaitForPower()
		elif laser.lower() == "ex":
			if state:
				self.excLaser.setLaserOnWaitForPower()
			else:
				self.excLaser.setLaserOffWaitForPower()
		self.updateControlWindow('Laser')	
	
	def setLaserPower(self, laser, value):
		if laser.lower() == "sted":
			self.stedLaser.setLaserPower(value)
		elif laser.lower() == "ex":
			self.excLaser.setLaserPower(value)
		self.updateControlWindow('Laser')	
	
	def setLaserLineExclusive(self, laser):
		"""set one laser line, turn the other off
		"""
		if laser.lower() == "sted":
			self.excLaser.setLaserOff()
			self.stedLaser.setLaserOnWaitForPower()
		elif laser.lower() == "ex":
			self.excLaser.setLaserOnWaitForPower()
			self.stedLaser.setLaserOff()
		else:
			M.Core.error("Choose a valid laser line")
			return
		
		self.updateControlWindow('Laser')
			
	
	#----------------- Auto Alignment XZ -----------------#
	def setAutoAlignPar(self, plane, par, value):
		"""
		set a autoAlignmentParameter parameter for a given plane
		
		@param plane: 	plane the alignment parameter should be applied for ('xz' or 'yz')
		@type plane:	string
		
		@param par:		parameter to be set. must be contained in the dictionaries
						self.autoAlignXZPar or autoAlignYZPar
		@type par:		string
		
		@param value:	value to set the parameter to
		@type value:	string, int or float 
		"""
		if plane.lower() == "xz":
			if self.autoAlignXZPar.has_key(par): 
				self.autoAlignXZPar[par] = value
			else:
				M.application.info("AutoAlignment for '" + plane.upper() + \
						"'-plane: parameter '" + par + "' not known")
		elif plane.lower() == "yz":
			if self.autoAlignYZPar.has_key(par): 
				self.autoAlignYZPar[par] = value
			else:
				M.application.info("AutoAlignment for '" + plane.upper() + \
						"'-plane: parameter '" + par + "' not known")
		else:
			M.application.info("AutoAlignment: plane '" + plane.upper() + "' not known.")
	
		self.updateControlWindow('AutoAlign')
	
	
	def autoAlignXZTilt(self, laser, showPlots=True):
		"""
		wrapper calling the _autoAlignXZTilt in an own thread and preparing the
		plotting of the results
		""" 
		
		#it's important to create the figures we will plot to in the main thread if they
		#are to survive the worker thread.
		if showPlots:
			
			self.autoAlignXZPar["figList"] = []
			self.autoAlignXZPar["figIt"] = 0
			
			for _ in range(6):
				self.autoAlignXZPar["figList"].append(plt.figure())
				
		self.autoAlignXZPar["thrPool"] = pool = ThreadPool(processes=1)
		self.autoAlignXZPar["asyncRes"] = pool.apply_async(self._autoAlignXZTilt, \
							(laser, showPlots), callback=self._cbAutoAlignXZDone) # run function and don't wait for return
		
	
	def _cbAutoAlignXZDone(self,results):
		self.autoAlignXZPar["alignmentRunning"] = False
		self.autoAlignXZPar["getTCRunning"] = False
		self.updateControlWindow('AutoAlign')
	
	
	def _restoreAutoAlignXZ(self, laser):
		if self.autoAlignXZPar["oldPy"] is not None:
			if laser.lower() == "sted":
				self.hpSted.py = self.autoAlignXZPar["oldPy"]
				self.hpSted.genHolo()
				self.slm.updateSLM()
			elif laser.lower() == "ex":
				self.hpEx.py = self.autoAlignXZPar["oldPy"]
				self.hpEx.genHolo()
				self.slm.updateSLM()
			self.updateControlWindow('Holograms')
		self.autoAlignXZPar["oldPy"] = None
		self.stopAutoAlign = False
		M.getApp().info("Alignment Aborted")
		self._cbAutoAlignXZDone(None)
			
	
	def _autoAlignXZTilt(self, laser, showPlots=True):
		"""
		procedure for auto alignment of beam in xz-plane
		best done in fluorescein or any medium that produces a proper beam
		profile
		
		@param laser:	String denoting which laser to align. "sted" or "ex"
		@type laser: 	String
		
		@param showPlots: Plot some results or not?
		@type showPlots:	boolean
		"""
		
		try:
			
			self.autoAlignXZPar["alignmentRunning"] = True
			self.updateControlWindow('AutoAlign')
			
			#set one laser line, turn the other off
			self.setLaserLineExclusive(laser)
			
			#store current value of py and generate alignment hologram
			if laser.lower() == "sted":
				self.autoAlignXZPar["oldPy"] = self.hpSted.py
			elif laser.lower() == "ex":
				self.autoAlignXZPar["oldPy"] = self.hpEx.py
			
			#Get tilt in xz plane
			res = self._autoAlignXZGetTiltAndCent(laser,showPlots)
			if res is None or self.stopAutoAlign:
				M.application.warning("Error in determining XZ tilt. Abort!")
				self.stopAutoAlign = False
				return		
			
			slope = res[0]
			
			#check whether refinement needs to be performed based on length of current
			#frame, no further action needs to be taken if the misalignment is less
			#then 1 pixel over the length of the current frame
			dz = self.camFluo.frame.shape[1]
			dx = slope*dz
			
			#Get Mapping if refinement necessary
			if abs(dx) >= 1:
				if laser.lower() == "sted" or laser.lower() == "ex": 
					if self._autoAlignXZGetMapping(laser) is None or self.stopAutoAlign:
						M.application.warning("Error determining the XZ Mapping. Return.")
						self._restoreAutoAlignXZ(laser)
						return
				else:
					M.application.warning("Choose a valid laser line")
					return
			
			#Start refinement loop
			it = 1
			while abs(dx) >= 1 and it <= self.autoAlignXZPar["maxIterations"] :
				M.application.info("!!Beam misaligned. dx=%.2f px over dz=%.3g px!!" % (dx,dz))
				
				#Perform refinement on correction hologram
				if laser.lower() == "sted":
					self.hpSted.py -= slope*self.autoAlignXZPar["mappingSted"]
					self.hpSted.genHolo()
					self.slm.updateSLM()
				elif laser.lower() == "ex":
					self.hpEx.py -= slope*self.autoAlignXZPar["mappingEx"]
					self.hpEx.genHolo()
					self.slm.updateSLM()
				sleep(0.2)
				
				#Get tilt in xz plane
				res = self._autoAlignXZGetTiltAndCent(laser, False)
				if res is None or self.stopAutoAlign:
					M.application.warning("Error in determining XZ tilt. Abort!")
					self._restoreAutoAlignXZ(laser)
					return
				slope = res[0]
				
				dx = slope*dz
				it += 1
			
			if it <= self.autoAlignXZPar["maxIterations"]:
				self._autoAlignXZGetTiltAndCent(laser, showPlots)
				self.autoAlignXZPar["oldPy"] = None
				M.application.info("Beam aligned in xz-plane in %g iterations. dx=%.2f px over dz=%.3g px" % (it-1,dx,dz))
			else:
				self._restoreAutoAlignXZ(laser)
				M.application.warning("!! Beam alignment in xz plane unsuccessful in %g iterations !!" % self.autoAlignXZPar["maxIterations"])
			
			self.stopAutoAlign = False
			self.updateControlWindow('Holograms')
			
		except:
			M.Core.logError()
	
	
	def autoAlignXZGetTiltAndCent(self, laser, showPlots=True):
		"""
		wrapper calling the _autoAlignXZGetTiltAndCent in an own thread and preparing the
		plotting of the results
		""" 
		
		#it's important to create the figures we will plot to in the main thread if they
		#are to survive the worker thread.
		if showPlots:
			
			self.autoAlignXZPar["figList"] = []
			self.autoAlignXZPar["figIt"] = 0
			
			for _ in range(3):
				fig = plt.figure()
				self.autoAlignXZPar["figList"].append(fig)
				
		self.autoAlignXZPar["thrPool"] = pool = ThreadPool(processes=1)
		self.autoAlignXZPar["asyncRes"] = pool.apply_async(self._autoAlignXZGetTiltAndCent, \
							(laser, showPlots), callback=self._cbAutoAlignXZDone) # run function and don't wait for return	
			
			
	def _autoAlignXZGetTiltAndCent(self, laser, showPlots=True):
		"""
		Get the tilt and the x-coordinate of the center of the beam in the xz plane
		from an image averaged over self.autoAlignAvgFramesPerImage frames.
		
		The x-coordinate of the center of the beam is detremined by extracting the
		maximum position over z and averaging. This is of course only valid if
		the tilt of the beam is negligible. 
		
		@param laser:	String denoting which laser to align. "sted" or "ex"
		@type laser: 	String
		"""
		
		try:
				
			self.autoAlignXZPar["getTCRunning"] = True
			self.updateControlWindow('AutoAlign')
			
			images = []
			# get current frame
			images.append(self.cmFluo.frame)
			for _ in range(self.autoAlignXZPar["avgFrames"]-1):
				sleep(1.5*self.camFluo.expTime)
				images.append(self.cmFluo.frame)
				if self.stopAutoAlign:
					if not self.autoAlignXZPar["alignmentRunning"]:
						self._restoreAutoAlignXZ(laser)
					return
			#img = N.asarray(images).mean(0)
			img = N.asarray(images).min(0)
			
			
			#find the largest connected region around the maximum, after thresholding
			imgThresh = img > self.autoAlignXZPar["intThresh"]*img.max()
			imgLabels = ndimage.label(imgThresh)
			imgObjects = ndimage.find_objects(imgLabels[0])
			maxInd = N.argmax(ndimage.maximum(img, imgLabels[0], index=range(1,imgLabels[1]+1)))
			
			slice_x, slice_y = imgObjects[maxInd]
			roi = img[slice_x,slice_y]
			
			#center of the beam
			xCent = img[:,slice_y].argmax(axis=0).mean()
			
			if showPlots:
				
				currFig = self.autoAlignXZPar["figList"][self.autoAlignXZPar["figIt"]]
				currFig.set_label('XZ Image+Center')
				self.autoAlignXZPar["figIt"] =self.autoAlignXZPar["figIt"] + 1 
				plt.figure(currFig.number)
				ax = currFig.add_subplot(111)
				ax.plot(xCent*N.ones(img.shape[1]),'k', linewidth=2)
				ax.axvline(slice_y.start,0,img.shape[0],color='k')
				ax.axvline(slice_y.stop,0,img.shape[0],color='k')
				im = ax.imshow(img)
				ax.set_title("Image + x-Center")
				#draw colobar manually
				currFig.subplots_adjust(right=0.8)
				cbar_ax = currFig.add_axes([0.85, 0.1, 0.05, 0.8])
				currFig.colorbar(im, cax=cbar_ax)
				plt.draw()
				
				currFig = self.autoAlignXZPar["figList"][self.autoAlignXZPar["figIt"]]
				currFig.set_label('XZ Image cropped')
				self.autoAlignXZPar["figIt"] =self.autoAlignXZPar["figIt"] + 1
				plt.figure(currFig.number);
				ax = currFig.add_subplot(111)
				im = ax.imshow(roi,aspect='auto')
				#draw colobar manually
				currFig.subplots_adjust(right=0.8)
				cbar_ax = currFig.add_axes([0.85, 0.1, 0.05, 0.8])
				currFig.colorbar(im, cax=cbar_ax)
				ax.set_title("Image, cropped, (thresh=%.3g)" % (self.autoAlignXZPar["intThresh"]))
				plt.draw()
			
			
			if self.stopAutoAlign:
				if not self.autoAlignXZPar["alignmentRunning"]:
						self._restoreAutoAlignXZ(laser)
				return
			
			#extract position of maxima in roi
			roimax = roi.argmax(axis=0)
			
			#create linear fit to max positions
			m,b,r,_,stderr=stats.linregress(range(roimax.shape[0]),roimax)		
			
			#xPosition at start of the frame (for comparison between ex and sted)
			x0 = b-m*slice_y.start
			
			
			roimaxfit = m*N.array(range(roimax.shape[0]))+b
			roiMaxFitStdFluct = (roimax-roimaxfit).std()
			
			if showPlots:
				currFig = self.autoAlignXZPar["figList"][self.autoAlignXZPar["figIt"]]
				currFig.set_label('XZ Image croped, fitted')
				self.autoAlignXZPar["figIt"] =self.autoAlignXZPar["figIt"] + 1
				
				plt.figure(currFig.number);
				ax = currFig.add_subplot(111)
				ax.plot(roimax, 'k.')
				ax.plot(roimaxfit,'k',linewidth=2)
				im = ax.imshow(roi, aspect='auto');
				#draw colobar manually
				currFig.subplots_adjust(right=0.8)
				cbar_ax = currFig.add_axes([0.85, 0.1, 0.05, 0.8])
				currFig.colorbar(im, cax=cbar_ax)
				ax.set_title("Image (cropped), with max. pos + fit")
				ax.text(10,0.2*roi.shape[0],"R^2=%.5f\nstderr=%.5f\nmaxFitFluctStd=%.2f"\
					%(r**2,stderr,roiMaxFitStdFluct),backgroundcolor='w')
				plt.draw()
			
			#use the standard deviation of the fluctuation of the maxima found inside the roi
			#from the fit as a measure for the validity
			if roiMaxFitStdFluct > 5:
				M.application.warning("Std. Dev. of the fluctuation of the max. positions around the fit too high: %.3g > 5 px. Refine intensity threshold." % (roiMaxFitStdFluct))
			
			#set results
			self.autoAlignXZPar["frame"] = img
			if laser.lower() == "sted":
				self.autoAlignXZPar["slopeSted"] = m
				self.autoAlignXZPar["centSted"] = xCent
				self.autoAlignXZPar["x0Sted"] = x0
			elif laser.lower() == "ex":
				self.autoAlignXZPar["slopeEx"] = m
				self.autoAlignXZPar["centEx"] = xCent
				self.autoAlignXZPar["x0Ex"] = x0
			
			self.updateControlWindow('AutoAlign')
			return (m, xCent)	
		
		except:
			M.Core.logError()
				

	def _autoAlignXZGetMapping(self, laser):
		"""
		Determine the change of the slope in the xz-plane associated with a
		change in grating period py  (in the hologram function creating a grating
		it is the py period that governs beam deflection ion x-direction!)
		
		@param laser:	String denoting which laser to align. "sted" or "ex"
		@type laser: 	String
		"""
		
		try:
			
			deltaPy = self.autoAlignXZPar["deltaPyMapping"]
			mapping = N.zeros(self.autoAlignXZPar["avgForMapping"])
			
			
			#set one laser line, turn the other off
			self.setLaserLineExclusive(laser)
				
			
			if laser.lower() == "sted":
				
				for rep in range(self.autoAlignXZPar["avgForMapping"]):
					
					self._autoAlignXZGetTiltAndCent(laser, False)
					if self.autoAlignXZPar["slopeSted"] is None or self.stopAutoAlign:
						M.application.warning("Error in determining XZ tilt. Abort!")
						return None
					else:
						m1 = self.autoAlignXZPar["slopeSted"]
					
					self.hpSted.py += deltaPy
					self.hpSted.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					self._autoAlignXZGetTiltAndCent(laser, False)
					if self.autoAlignXZPar["slopeSted"] is None or self.stopAutoAlign:
						M.application.warning("Error in determining XZ tilt. Abort!")
						return None
					else:
						m2 = self.autoAlignXZPar["slopeSted"]
					
					self.hpSted.py -= deltaPy
					self.hpSted.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					mapping[rep] = deltaPy/(m2-m1)
					
				self.autoAlignXZPar["mappingSted"] = mapping.mean()
			
			elif laser.lower() == "ex":
				
				for rep in range(self.autoAlignXZPar["avgForMapping"]):
					
					self._autoAlignXZGetTiltAndCent(laser, False)
					if self.autoAlignXZPar["slopeEx"] is None or self.stopAutoAlign:
						M.application.warning("Error in determining XZ tilt. Abort!")
						return None
					else:
						m1 = self.autoAlignXZPar["slopeEx"]
					
					self.hpEx.py += deltaPy
					self.hpEx.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					self._autoAlignXZGetTiltAndCent(laser, False)
					if self.autoAlignXZPar["slopeEx"] is None or self.stopAutoAlign:
						M.application.warning("Error in determining XZ tilt. Abort!")
						return None
					else:
						m2 = self.autoAlignXZPar["slopeEx"]
					
					self.hpEx.py -= deltaPy
					self.hpEx.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					mapping[rep] = deltaPy/(m2-m1)
					
				self.autoAlignXZPar["mappingEx"] = mapping.mean()
				
			return True
		
		except:
			M.Core.logError()
			
	
#----------------- Auto Alignment YZ -----------------#		
	
	def autoAlignYZTilt(self, laser, showPlots=True):
		"""
		wrapper calling the _autoAlignYZTilt in an own thread and preparing the
		plotting of the results
		""" 
		
		#it's important to create the figures we will plot to in the main thread if they
		#are to survive the worker thread.
		if showPlots:
			
			self.autoAlignYZPar["figList"] = []
			self.autoAlignYZPar["figIt"] = 0
			
			for _ in range(6):
				fig = plt.figure()
				self.autoAlignYZPar["figList"].append(fig)
				
		self.autoAlignYZPar["thrPool"] = pool = ThreadPool(processes=1)
		self.autoAlignYZPar["asyncRes"] = pool.apply_async(self._autoAlignYZTilt, \
							(laser, showPlots), callback=self._cbAutoAlignYZDone) # run function and don't wait for return
		
		
	def _cbAutoAlignYZDone(self,results):
		self.autoAlignYZPar["alignmentRunning"] = False
		self.autoAlignYZPar["getTCRunning"] = False
		self.updateControlWindow('AutoAlign')
		
	def _restoreAutoAlignYZ(self, laser):
		self.autoAlignYZPar["oldCenter"]
		if laser.lower() == "sted":
			if self.autoAlignYZPar["oldPx"] is not None:
				self.hpSted.px = self.autoAlignYZPar["oldPx"]
			if self.autoAlignYZPar["oldCenter"] is not None:
				self.hpSted.center = self.autoAlignYZPar["oldCenter"] 	
			self.hpSted.genHolo()
			self.slm.updateSLM()
		elif laser.lower() == "ex":
			if self.autoAlignYZPar["oldPx"] is not None:
				self.hpEx.px = self.autoAlignYZPar["oldPx"]
			if self.autoAlignYZPar["oldCenter"] is not None:
				self.hpEx.center = self.autoAlignYZPar["oldCenter"]
			self.hpEx.genHolo()
			self.slm.updateSLM()
		self.updateControlWindow('Holograms')
		self.autoAlignYZPar["oldPx"] = None
		self.autoAlignYZPar["oldCenter"] = None
		self.stopAutoAlign = False
		M.getApp().info("Alignment Aborted")
		self._cbAutoAlignYZDone(None)	
			

	def _autoAlignYZTilt(self, laser, showPlots=True):
		"""
		procedure for auto alignment of beam in yz-plane
		best done in fluorescein or any medium that produces a homogeneous line
		profile
		
		@param laser:	String denoting which laser to align. "sted" or "ex"
		@type laser: 	String
		"""
		
		try:
			
			self.autoAlignYZPar["alignmentRunning"] = True
			self.updateControlWindow('AutoAlign')
			
			#set one laser line, turn the other off
			self.setLaserLineExclusive(laser)
			
			#store current value of px and generate alignment hologram
			if laser.lower() == "sted":
				self.autoAlignYZPar["oldPx"] = self.hpSted.px
			elif laser.lower() == "ex":
				self.autoAlignYZPar["oldPx"] = self.hpEx.px
			
			#Get tilt in xz plane
			res = self._autoAlignYZGetTiltAndCent(laser, showPlots)
			if res is None or self.stopAutoAlign:
				M.Core.error("Error in determining YZ tilt. Abort!")
				return
			slope = res[0]
			
			#check whether refinement needs to be performed based on length of current
			#frame, no further action needs to be taken if the misalignment is less
			#then 1 pixel over the length of the current frame
			dz = self.camFluo.frame.shape[1]
			dy = slope*dz
			
	
			#Get Mapping if refinement necessary
			if abs(dy) >= 1:
				if laser.lower() == "sted" or laser.lower() == "ex":
					if self._autoAlignYZGetMapping(laser) is None or self.stopAutoAlign:
						M.Core.error("Error determining the YZ Mapping. Return.")
						self._restoreAutoAlignYZ(laser)
						return
				else:
					M.Core.error("Choose a valid laser line")
					return
			
			
			#Start refinement loop
			it = 1
			while abs(dy) >= 1 and it <= self.autoAlignYZPar["maxIterations"] :
				M.Core.info("!!Beam misaligned. dy=%.2f px over dz=%.3g px!!" % (dy,dz))
				
				#Perform refinement on correction hologram
				if laser.lower() == "sted":
					self.hpSted.px -= slope*self.autoAlignYZPar["mappingSted"]
					self.hpSted.genHolo()
					self.slm.updateSLM()
				elif laser.lower() == "ex":
					self.hpEx.px -= slope*self.autoAlignYZPar["mappingEx"]
					self.hpEx.genHolo()
					self.slm.updateSLM()
				sleep(0.2)
				
				#Get tilt in xz plane
				res = self._autoAlignYZGetTiltAndCent(laser, False)
				if res is None or self.stopAutoAlign:
					M.Core.error("Error in determining XY tilt. Abort!")
					self._restoreAutoAlignYZ(laser)
					self.updateControlWindow('Holograms')
					return
				slope = res[0]
				
				dy = slope*dz
				it += 1
			
			if it <= self.autoAlignYZPar["maxIterations"]:
				self._autoAlignYZGetTiltAndCent(laser, showPlots)
				self.autoAlignYZPar["oldPx"] = None
				M.Core.info("Beam aligned in yz-plane in %g iterations. dy=%.2f px over dz=%.3g px" % (it-1,dy,dz))
			else:
				self._restoreAutoAlignYZ(laser)					
				M.Core.error("!! Beam alignment in yz plane unsuccessful in %g iterations !!" % \
									self.autoAlignYZPar["maxIterations"])
			
			self.stopAutoAlign = False
			self.updateControlWindow('Holograms')
			
		except:
			M.Core.logError()
		
		
	def autoAlignYZGetTiltAndCent(self, laser, showPlots=True, compNewHolos=True):
		"""
		wrapper calling the _autoAlignYZGetTiltAndCent in an own thread and preparing the
		plotting of the results
		""" 
		
		#it's important to create the figures we will plot to in the main thread if they
		#are to survive the worker thread.
		if showPlots:
			
			self.autoAlignYZPar["figList"] = []
			self.autoAlignYZPar["figIt"] = 0
			
			for _ in range(3):
				fig = plt.figure()
				self.autoAlignYZPar["figList"].append(fig)
				
		self.autoAlignYZPar["thrPool"] = pool = ThreadPool(processes=1)
		self.autoAlignYZPar["asyncRes"] = pool.apply_async(self._autoAlignYZGetTiltAndCent, \
							(laser, showPlots, compNewHolos), callback=self._cbAutoAlignYZDone) # run function and don't wait for return	
		
		
	def _autoAlignYZGetTiltAndCent(self, laser, showPlots=True, compNewHolos=True):
		"""	
		Get the tilt and the y-coordinate of the center of the beam in the yz plane
		from a series of images with the beam shifted the y-direction.
		
		Induce the beam shift by shifting the center of the hologram on the SLM
		(CAUTION: this might induce unwanted distortions of the beam profile!
		See also automatic alignment of hologram center on the SLM.)
		Ideal would be to shift either the detection objective or the beam via a 
		x-y-scan mirror. Both is not at hand in the current STED MISERB setup.
		
		Extracts the tilt and center from a line-by-line analysis of the image contrast in
		x-direction, for each plane of the image stack.
		This is necessary because the maximum intensity of the beam is not sensitive
		enough to a shift of the Bessel beam after convolution with the detection PSF.
		
		@param laser:	String denoting which laser to align. "sted" or "ex"
		@type laser: 	String
		
		@param showPlots:		Optional parameter indicating whether to show
								plots for user feedback or not (default True)
		@type showPlots:		boolean
		
		@param compNewHolos:	compute new alignment Holograms or not? In most cases 
								its necessary, in some you can save time if using the
								old ones
		@type compNewHolos:		boolean 
		"""
		
		try:
		
			self.autoAlignYZPar["getTCRunning"] = True
			self.updateControlWindow('AutoAlign')
			
			measTime = True
			
			#store original hologram center
			if laser.lower() == "sted":
				self.autoAlignYZPar["oldCenter"] = self.hpSted.center
			elif laser.lower() == "ex":
				self.autoAlignYZPar["oldCenter"] = self.hpEx.center
			
			# create alignment holograms if not already done
			if measTime: startGenHol = time()
			if compNewHolos: self._autoAlignYZCreateAlignmentHolos(laser)
			if measTime: M.Core.info("Duration of creation of alignment holos (s): " + \
							str(time()-startGenHol))
			if self.stopAutoAlign:
				if not self.autoAlignYZPar["alignmentRunning"]:				
					self._restoreAutoAlignYZ(laser)
				return
			
			#acquire image stack and wait for acquisition of complete stack
			if measTime: startStackAcq = time()
			self.autoAlignYZPar["yImgStack"] = []
			if laser.lower() == "sted":
				self.holoCtrl.displayHologramList("autoAlignYZStedHolos", 0.2, \
							callbackFunc=self._cbAutoAlignYZGetTiltStack)
			elif laser.lower() == "ex":
				self.holoCtrl.displayHologramList("autoAlignYZExHolos", 0.2, \
							callbackFunc=self._cbAutoAlignYZGetTiltStack)
			self.holoCtrl.thread.join()
			self.autoAlignYZPar["yImgStack"] = N.asarray(self.autoAlignYZPar["yImgStack"])
			if measTime: M.Core.info("Duration of stack Acquisition (s): " + \
							str(time()-startStackAcq))
						
			#reset original hologram
			if laser.lower() == "sted":
				self.hpSted.center = self.autoAlignYZPar["oldCenter"]
				self.hpSted.genHolo()
			elif laser.lower() == "ex":
				self.hpEx.center = self.autoAlignYZPar["oldCenter"]
				self.hpEx.genHolo()
			self.slm.updateSLM()
			self.autoAlignYZPar["oldCenter"] = None
			
			if self.stopAutoAlign:
				if not self.autoAlignYZPar["alignmentRunning"]:				
					self._restoreAutoAlignYZ(laser)
				return
			
			
			#extract the ratio of the power in desired-frequency components to total
			#power for each x-linescan in each y/z point -> see also "useful contrast" 
			#in Truong-paper
			
			#refine min and max freq components
			df = 1/float(self.autoAlignYZPar["yImgStack"].shape[1]-1)
			fMinRnd = round(self.autoAlignYZPar["fMin"]/df)*df
			fMaxRnd = round(self.autoAlignYZPar["fMax"]/df)*df
			f0 = N.floor(1/df/2.) 	# index of 0-freq after fftshift
			
			self.autoAlignYZPar["yContrastProj"] = N.zeros(self.autoAlignYZPar["yImgStack"].shape[::2])
			for yIt in range(self.autoAlignYZPar["yImgStack"].shape[0]):
				for zIt in range(self.autoAlignYZPar["yImgStack"].shape[2]):
					spec = N.abs(N.fft.fftshift(N.fft.fft(self.autoAlignYZPar["yImgStack"][yIt,:,zIt])))
					spec_filt = spec.copy()
					spec_filt[0:f0-fMaxRnd/df] = 0
					spec_filt[f0-fMinRnd/df+1:f0+fMinRnd/df] = 0
					spec_filt[f0+fMaxRnd/df+1:] = 0
					self.autoAlignYZPar["yContrastProj"][yIt, zIt] = N.sum(spec_filt)/N.sum(spec)
					if self.stopAutoAlign:
						return
			
			contrastProj = self.autoAlignYZPar["yContrastProj"]
					
			#lineNormalize the contrast projection (for plotting later)
			contrastProjMax = N.max(contrastProj,axis=0)
			contrastProjLineNorm = contrastProj /contrastProjMax[N.newaxis,:]
				
			#find the largest connected region around the maximum, after thresholding
			cpThresh = contrastProj > self.autoAlignYZPar["contrastThresh"]* \
				(contrastProj.max()-contrastProj.min()) + contrastProj.min()
			cpLabels = ndimage.label(cpThresh)
			cpObjects = ndimage.find_objects(cpLabels[0])
			maxInd = N.argmax(ndimage.maximum(contrastProj, cpLabels[0], index=range(1,cpLabels[1]+1)))
			
			_, slice_y = cpObjects[maxInd]
			roi = contrastProj[:,slice_y]
			
			#extract position of maxima in roi
			roimax = roi.argmax(axis=0)
			
			#center of the beam
			yCent = roimax.mean()
			yCentArray = self.autoAlignYZPar["yCentArray"]
			
			if showPlots:
				#plot 1
				currFig = self.autoAlignYZPar["figList"][self.autoAlignYZPar["figIt"]]
				currFig.set_label('YZ ContrastProj.')
				self.autoAlignYZPar["figIt"] =self.autoAlignYZPar["figIt"] + 1 
				plt.figure(currFig.number)
				ax1 = currFig.add_subplot(211)
				im1 = ax1.imshow( contrastProj, aspect='auto', \
						extent=[0,contrastProj.shape[1]-1,\
								self.autoAlignYZPar["yCentArray"].max(),self.autoAlignYZPar["yCentArray"].min()] )
				ax1.axvline(slice_y.start,0,contrastProj.shape[0],color='k')
				ax1.axvline(slice_y.stop,0,contrastProj.shape[0],color='k')
				ax1.set_title('Contrast Projection')
				
				ax2 = currFig.add_subplot(212)
				im2 = ax2.imshow(contrastProjLineNorm,aspect = 'auto', \
						extent=[0,contrastProj.shape[1]-1,\
								self.autoAlignYZPar["yCentArray"].max(),self.autoAlignYZPar["yCentArray"].min()] )
				ax2.axvline(slice_y.start,0,contrastProj.shape[0],color='k')
				ax2.axvline(slice_y.stop,0,contrastProj.shape[0],color='k')
				ax2.set_title('Contrast Projection, line normalized')
				#draw colobar manually
				currFig.subplots_adjust(right=0.8)
				cbar_ax1 = currFig.add_axes([0.85, 0.5364, 0.05, 0.3636])
				currFig.colorbar(im1, cax=cbar_ax1)
				cbar_ax2 = currFig.add_axes([0.85, 0.1, 0.05, 0.3636])
				currFig.colorbar(im2, cax=cbar_ax2)
				plt.draw()
				
				#plot 2
				currFig = self.autoAlignYZPar["figList"][self.autoAlignYZPar["figIt"]]
				currFig.set_label('YZ ContrastProj. cropped + Center')
				self.autoAlignYZPar["figIt"] =self.autoAlignYZPar["figIt"] + 1 
				plt.figure(currFig.number)
				ax = currFig.add_subplot(111)
				ax.plot((yCent+yCentArray.min())*N.ones(roi.shape[1]),'k', linewidth=2)
				im = ax.imshow(roi, aspect='auto', \
						extent=[0,roi.shape[1]-1,\
						yCentArray.max(),yCentArray.min()] )
				ax.set_title('Contrast Projection, cropped (thresh=%.3g) + y-Center' % \
						(self.autoAlignYZPar["contrastThresh"]))
				#draw colobar manually
				currFig.subplots_adjust(right=0.8)
				cbar_ax = currFig.add_axes([0.85, 0.1, 0.05, 0.8])
				currFig.colorbar(im, cax=cbar_ax)
				plt.draw()
				
			if self.stopAutoAlign:
				if not self.autoAlignYZPar["alignmentRunning"]:				
					self._restoreAutoAlignYZ(laser)
				return
			
			#create linear fit to max positions
			m,b,r,_,stderr=stats.linregress(range(roimax.shape[0]),roimax)	
			
			#xPosition at start of the frame (for comparison between ex and sted)
			y0 = b-m*slice_y.start 	
			
			roimaxfit = m*N.array(range(roimax.shape[0]))+b
			roiMaxFitStdFluct = (roimax-roimaxfit).std()
			
			if showPlots:
				#plot 3
				currFig = self.autoAlignYZPar["figList"][self.autoAlignYZPar["figIt"]]
				currFig.set_label('YZ ContrastProj. cropped, fitted')
				self.autoAlignYZPar["figIt"] =self.autoAlignYZPar["figIt"] + 1 
				plt.figure(currFig.number)
				ax = currFig.add_subplot(111)
				ax.plot(roimax+yCentArray.min(), 'k.')
				ax.plot(roimaxfit+yCentArray.min(),'k', linewidth=2)
				im = ax.imshow(roi, aspect='auto', \
						extent=[0,roi.shape[1]-1,\
						yCentArray.max(),yCentArray.min()] )
				plt.title('Contrast Projection (cropped) with max. pos + fits')
				plt.text(10,yCentArray.min()+5,"R^2=%.5f\nstderr=%.5f\nmaxFitFluctStd=%.2f"\
						%(r**2,stderr,roiMaxFitStdFluct),backgroundcolor='w')
				#draw colobar manually
				currFig.subplots_adjust(right=0.8)
				cbar_ax = currFig.add_axes([0.85, 0.1, 0.05, 0.8])
				currFig.colorbar(im, cax=cbar_ax)
				plt.draw()
			
				
			#use the standard deviation of the fluctuation of the maxima found inside the roi
			#from the fit as a measure for the validity
			if roiMaxFitStdFluct > 5:
				M.Core.warning("Std. Dev. of the fluctuation of the max. positions around the fit too high: %.3g > 5 px. Refine threshold." % (roiMaxFitStdFluct))
			
			#set results
			yCentInterp = N.interp(yCent, range(len(yCentArray)), yCentArray)
			if laser.lower() == "sted":
				self.autoAlignYZPar["slopeSted"] = m
				self.autoAlignYZPar["centSted"] = yCentInterp
				self.autoAlignXZPar["y0Sted"] = y0
			elif laser.lower() == "ex":
				self.autoAlignYZPar["slopeEx"] = m
				self.autoAlignYZPar["centEx"] = yCentInterp
				self.autoAlignXZPar["y0Ex"] = y0
				
			
			self.updateControlWindow('AutoAlign')
			return (m, yCentInterp)
		
		except:
			M.Core.logError()
	
	
	def _autoAlignYZCreateAlignmentHolos(self, laser):
		"""
		Create a list of holograms with their center shifted in the y-direction. 
		
		@param laser:	String denoting which laser to align. "sted" or "ex"
		@type laser: 	String
		"""
		
		try:
			
			yShiftMax = N.round(self.autoAlignYZPar["yScanRange"]*1E-6/ \
							(self.slm.settings.pixelSize*self.settings.illMag))	
			yScanArray = N.arange(int(-yShiftMax),int(yShiftMax+1))
			
			alignmentHolos = []
			
			if laser.lower() == "sted":
				oldCenter = self.hpSted.center
				self.autoAlignYZPar["yCentArray"] = yScanArray + self.hpSted.center[1]
				for yIt in range(len(yScanArray)):
					self.hpSted.center = (self.hpSted.center[0],self.autoAlignYZPar["yCentArray"][yIt]) 
					self.hpSted.genHolo()
					alignmentHolos.append(self.slm.getHologramObject())
					if self.stopAutoAlign:
						return
				self.hpSted.center = oldCenter
				self.holoCtrl.addHologram("autoAlignYZStedHolos", alignmentHolos, True)
			elif laser.lower() == "ex":
				oldCenter = self.hpEx.center
				self.autoAlignYZPar["yCentArray"] = yScanArray + self.hpEx.center[1]
				for yIt in range(len(yScanArray)):
					self.hpEx.center = (self.hpEx.center[0],self.autoAlignYZPar["yCentArray"][yIt]) 
					self.hpEx.genHolo()
					alignmentHolos.append(self.slm.getHologramObject())
					if self.stopAutoAlign:
						return
				self.hpEx.center = oldCenter
				self.holoCtrl.addHologram("autoAlignYZExHolos", alignmentHolos, True)
			
			
		
		except:
			M.Core.logError()

		
	def _cbAutoAlignYZGetTiltStack(self):
		
		if self.stopAutoAlign:
			return
		
		try:
			
			images = []
			images.append(self.cmFluo.frame)
			for _ in range(self.autoAlignYZPar["avgFrames"]-1):
				sleep(1.5*self.camFluo.expTime)
				images.append(self.cmFluo.frame)
				if self.stopAutoAlign:
					return
						
			#self.autoAlignYZImgStack.append(N.asarray(images).mean(0))
			#test min projection in order to minimze influence of dirt
			self.autoAlignYZPar["yImgStack"].append(N.asarray(images).min(0))
			
		except:
			M.Core.logError()
		
	
	def _autoAlignYZGetMapping(self, laser):
		"""
		Determine the change of the slope in the yz-plane associated with a
		change in grating period px  (in the hologram function creating a grating
		it is the px period that governs beam deflection in y-direction!)
		
		@param laser:	String denoting which laser to align. "sted" or "ex"
		@type laser: 	String
		"""
		
		try:
			
			avg = self.autoAlignYZPar["avgForMapping"]
			mapping = N.zeros(avg)
			
			#set one laser line, turn the other off
			self.setLaserLineExclusive(laser)
			
			M.Core.info("Start slope mapping.")	
			
			if laser.lower() == "sted":
				
				for rep in range(avg):
					
					res = self._autoAlignYZGetTiltAndCent(laser, False)
					if res is None or self.stopAutoAlign:
						M.Core.error("Error in determining YZ tilt. Abort!")
						return None
					m1 = res[0]
					
					self.hpSted.px += self.autoAlignYZPar["deltaPxMapping"]
					self.hpSted.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					res = self._autoAlignYZGetTiltAndCent(laser, False)
					if res is None or self.stopAutoAlign:
						M.Core.error("Error in determining YZ tilt. Abort!")
						return None
					m2 = res[0]
					
					self.hpSted.px -= self.autoAlignYZPar["deltaPxMapping"]
					self.hpSted.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					mapping[rep] = self.autoAlignYZPar["deltaPxMapping"]/(m2-m1)
					
				self.autoAlignYZPar["mappingSted"] = mapping.mean()
			
			elif laser.lower() == "ex":
				
				for rep in range(avg):
					
					res = self._autoAlignYZGetTiltAndCent(laser, False)
					if res is None or self.stopAutoAlign:
						M.Core.error("Error in determining YZ tilt. Abort!")
						return None
					m1 = res[0]
					
					self.hpEx.px += self.autoAlignYZPar["deltaPxMapping"]
					self.hpEx.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					res = self._autoAlignYZGetTiltAndCent(laser, False)
					if res is None or self.stopAutoAlign:
						M.Core.error("Error in determining YZ tilt. Abort!")
						return None
					m2 = res[0]
					
					self.hpEx.px -= self.autoAlignYZPar["deltaPxMapping"]
					self.hpEx.genHolo()
					self.slm.updateSLM()
					sleep(0.2)
					
					mapping[rep] = self.autoAlignYZPar["deltaPxMapping"]/(m2-m1)
					
				self.autoAlignYZPar["mappingEx"] = mapping.mean()
				
			M.Core.info("Slope mapping successfully finished.")
			return True
		
		except:
			M.Core.logError()
			
			
	def autoAlignYZSliceImgStack(self):
		
		if self.autoAlignYZPar["yImgStack"] is not None:
			w = Wave.easyWave(data=[self.autoAlignYZPar["yImgStack"]])
			autoPlot(w,0)
		else:
			M.Core.warning("No image stack to plot.")
	
		
	#----------------- Hologram Controls -----------------#
	def setHoloPar(self, holo, par, value, genHolo = True, applyCorr=True):
		"""
		set a hologram parameter for a given hologram
		
		@param holo: 	hologram the prameter should be applied for ('sted' or 'ex')
		@type holo:		string
		
		@param par:		parameter to be set. must be a member variable of a HoloPar
						object
		@type par:		string
		
		@param value:	value to set the parameter to
		@type value:	string, int or float 
		
		@param genHolo:	Immediately generate new hologram
		@type genHolo:	boolean
		
		@param applyCorr:	apply correction hologram or not?
		@type applyCorr:	boolean
		"""
		holoChanged = False
		if holo.lower() == "sted":
			if hasattr(self.hpSted, par): 
				setattr(self.hpSted, par, value)
				holoChanged = True
			else:
				M.application.info(holo + " hologram: parameter '" + par + "' not known")
		elif holo.lower() == "ex":
			if hasattr(self.hpEx, par): 
				setattr(self.hpEx, par, value)
				holoChanged = True
			else:
				M.application.info(holo + " hologram: parameter '" + par + "' not known")
		else:
			M.application.info("Hologram '" + holo + "' not known.")
	
		if genHolo and holoChanged:
			self.genHolos(True, applyCorr)
		
		self.updateControlWindow('Holograms')
			
			
	def setBlockLaserBySLM(self, blockEx, blockSted, applyCorr = True):
		"""
		send laser lines to be blocked by the pinhole after the scan mirror
		by applying apropiate grating to the SLM
		
		@param blockEx: block excitation beam or not?
		@type blockEx:	boolean
		
		@param blockSted: 	block sted beam or not?
		@type blockSted:	boolean
		
		@param applyCorr:	apply correction hologram or not when updating SLM?
		@type applyCorr:	boolean (default = True)   
		"""
		
		blockSted = bool(blockSted)
		blockEx = bool(blockEx)
		
		if blockSted and not self.hpStedSlmBlocked:
			self.hpStedTypeOld		= self.hpSted.type
			self.hpStedPxOld 		= self.hpSted.px
			self.hpStedPyOld 		= self.hpSted.py
			self.hpSted.type		= self.hpBlockType
			self.hpSted.px			= self.hpBlockPx
			self.hpSted.py			= self.hpBlockPy
			self.hpStedSlmBlocked 	= True
		
		if blockEx and not self.hpExSlmBlocked:
			self.hpExTypeOld		= self.hpEx.type
			self.hpExPxOld 			= self.hpEx.px
			self.hpExPyOld 			= self.hpEx.py
			self.hpEx.type			= self.hpBlockType
			self.hpEx.px			= self.hpBlockPx
			self.hpEx.py			= self.hpBlockPy
			self.hpExSlmBlocked 	= True
		
		if not blockSted and self.hpStedSlmBlocked:
			self.hpSted.type		= self.hpStedTypeOld
			self.hpSted.px			= self.hpStedPxOld
			self.hpSted.py			= self.hpStedPyOld
			self.hpStedSlmBlocked 	= False
			
		if not blockEx and self.hpExSlmBlocked:
			self.hpEx.type			= self.hpExTypeOld
			self.hpEx.px			= self.hpExPxOld
			self.hpEx.py			= self.hpExPyOld
			self.hpExSlmBlocked 	= False
			
		self.genHolos(True, applyCorr)
		
		self.updateControlWindow('Holograms')
		
		
	def genHolos(self, updateSLM=True, applyCorr=True):
		"""
		generate holograms and update SLM if desired
		
		@param updateSLM:	show holograms on SLM or not? 
		@type updateSLM: 	bool
		
		@param applyCorr:	when showing hologram, apply correction or not?
		@type applyCorr: 	bool
		"""
		self.hpEx.genHolo()
		self.hpSted.genHolo()
		if updateSLM:
			self.slm.updateSLM(applyCorr)
			self.holoCtrl.addHologram("activeHolo", self.slm.getHologramObject(),True)
			
				
	#----------------- scat. Cam BFP Alignment Helpers -----------------#
	def startCamScatEllipseFit(self):
		"""
		Start Ellipse Fitting routine on camera Manager of ScatCam 
		"""
		if not self.cmScat.todoItems.has_key("BFPEllipseFit"):
			self.cmScat.insertTodoItem("BFPEllipseFit", None, function=self._camScatEllipseFit)
		self.cmScat.switchOnTodoItems("BFPEllipseFit")
		self.cmScatEllFitRun = True
		
	def stopCamScatEllipseFit(self):
		"""
		Stop Ellipse Fitting routine on camera Manager of ScatCam
		"""
		self.cmScat.switchOnTodoItems("BFPEllipseFit", on=False)
		sleep(self.camScat.expTime)
		self.cmScatEllFitRun = False
		
		txtkey = self.cmScatEllFitKey + "Text"
		txtell = self.cmScatEllFitKey + "Ell"
		txtellcent = self.cmScatEllFitKey + "EllCent"
		txtellcm = self.cmScatEllFitKey + "EllCM"
		
		#delete ellipse
		if self.cmScat.cameraWindow.lines.has_key(txtell):
			self.cmScat.cameraWindow.showLine(txtell, show=False)
		#delete center cross
		if self.cmScat.cameraWindow.lines.has_key(txtellcent):
			self.cmScat.cameraWindow.showLine(txtellcent, show=False) 
		#delete cross for center of mass
		if self.cmScat.cameraWindow.lines.has_key(txtellcm):
			self.cmScat.cameraWindow.showLine(txtellcm, show=False)
		#delete text
		if self.cmScat.cameraWindow.textDict.has_key(txtkey):
			for r in self.cmScat.cameraWindow.textDict[txtkey]:
				self.cmScat.cameraWindow.ren.RemoveActor(r)
			self.cmScat.cameraWindow.textDict.pop(txtkey)
					
	def _camScatEllipseFit(self):
		"""
		a function performing an ellipse fit to the BFP intensity distribution
		of a Bessel beam and showing an appropiate mark up in the camera window
		
		also shows the center of the fitted ellipse (red cross) and the center of
		mass of the masked 
		"""
		
		if self.cmScatEllFitRun:
			
			camWin = self.cmScat.cameraWindow
			camWinMag = camWin.getMagnification()[0]
			
			frame = self.cmScat.frame
			frameMask = frame > self.cmScatEllFitThresh * N.max(frame)
			
			ptList = N.where(frameMask != 0) #list of point to inlcude in ellipse fit
			
			fitOK = True
			try:
				[z, a, b, alpha] = fitEllipse.fitellipse(ptList, 'linear')
			except:
				fitOK = False
			
			#update text information
			txtkey = self.cmScatEllFitKey + "Text"
			txtell = self.cmScatEllFitKey + "Ell"
			txtellcent = self.cmScatEllFitKey + "EllCent"
			txtellcm = self.cmScatEllFitKey + "EllCM"
			
			
			if fitOK:
				
				#draw ellipse
				centerCoord = ct.frameIndicesToVtkIndices(self.camScat, camWin, z)
				if self.cmScatEllFitShowEll:
					camWin.generateEllipse(centerCoord[:,N.newaxis], \
						a*camWinMag, b*camWinMag, alpha*N.pi/180.+N.pi/2, \
						txtell, segments=100, color=(1,0,0))
				
				#draw center cross
				camWin.generateCross(centerCoord[:,N.newaxis], 20, txtellcent, color=(1, 0, 0))
				
				#draw center of mass of masked ellipse
				cmCoord = ndimage.center_of_mass(frame*frameMask)
				cmVTKCoord = ct.frameIndicesToVtkIndices(self.camScat, camWin, cmCoord)
				camWin.generateCross(cmVTKCoord[:,N.newaxis], 20, txtellcm, color=(1, 1, 0))
				
				#text ellipse stats
				infoText = "z = " + str(N.round(self.camScat.frameIndicesToCoordinates(z)*1E6,1)) + " um \n" + \
					"cm = " + str(N.round(self.camScat.frameIndicesToCoordinates(cmCoord)*1E6,1)) + " um \n" + \
					"a = " + str(N.round(a*self.camScat.magnification[0]*1E6,1)) + " um \n" + \
					"b = " + str(N.round(b*self.camScat.magnification[1]*1E6,1)) + " um \n" + \
					"a/b = " + str(N.round(a/b,3)) + "\n" + \
					"alpha = " + str(N.round(alpha,2))
			else:
				#delete ellipse
				if txtell in self.cmScat.cameraWindow.lines.keys():
					self.cmScat.cameraWindow.showLine(txtell, show=False)
				#delete center cross
				if txtellcent in self.cmScat.cameraWindow.lines.keys():
					self.cmScat.cameraWindow.showLine(txtellcent, show=False) 
				#delete cross for center of mass
				if txtellcm in self.cmScat.cameraWindow.lines.keys():
					self.cmScat.cameraWindow.showLine(txtellcm, show=False) 
				infoText = "ellipseFitFailed"
						
			if self.cmScat.cameraWindow.textDict.has_key(txtkey):
				self.cmScat.cameraWindow.textDict[txtkey][0].SetInput(infoText)
			else:
				self.cmScat.cameraWindow.displayText(txtkey, text=infoText )
				
			
			if self.cmScat.cameraWindow.lines.has_key(txtell) and not self.cmScatEllFitShowEll:
				self.cmScat.cameraWindow.showLine(txtell, show=False)
				
				
	def startCamScatBFPFit(self):
		"""
		Start BFP Fitting routine on camera Manager of ScatCam 
		"""
		if not self.cmScat.todoItems.has_key("BFPFit"):
			self.cmScat.insertTodoItem("BFPFit", None, function=self._camScatBFPFit)
		self.cmScat.switchOnTodoItems("BFPFit")
		self.cmScatBFPFitRun = True		
				
	def stopCamScatBFPFit(self):
		"""
		Stop BFP Fitting routine on camera Manager of ScatCam
		"""
		self.cmScat.switchOnTodoItems("BFPFit", on=False)
		sleep(self.camScat.expTime)
		self.cmScatBFPFitRun = False
				
		if not self.cmScatBFPFitKeepDrawingOnClose:
			#delete ellipse
			if self.cmScat.cameraWindow.lines.has_key("cmScatBFPFitEllipse"):
				self.cmScat.cameraWindow.showLine("cmScatBFPFitEllipse", show=False)
			#delete center cross
			if self.cmScat.cameraWindow.lines.has_key("cmScatBFPFitCenter"):
				self.cmScat.cameraWindow.showLine("cmScatBFPFitCenter", show=False) 
		
		#delete text
		if self.cmScat.cameraWindow.textDict.has_key("cmScatBFPFitText"):
			for r in self.cmScat.cameraWindow.textDict["cmScatBFPFitText"]:
				self.cmScat.cameraWindow.ren.RemoveActor(r)
			self.cmScat.cameraWindow.textDict.pop("cmScatBFPFitText")	
			
	def _camScatBFPFit(self):
		"""
		a function performing an ellipse fit to the BFP intensity distribution
		aiming on finding the borders of the BFP, e.g. when the BFP is illuminated
		by a high NA Gaussian beam with the cobolt laser.
		Shall help to properly position the MPB laser in the center of the BFP
		
		Also shows the center of the fitted ellipse (green cross)
		"""
		
		if self.cmScatBFPFitRun:
			
			camWin = self.cmScat.cameraWindow
			camWinMag = camWin.getMagnification()[0]
			
			frame = self.cmScat.frame
			frameMask = frame > self.cmScatBFPFitThresh * N.max(frame)
			
			#fill holes and apply sobel filter for edge detection
			frameMaskFillSob = ndimage.sobel(ndimage.binary_fill_holes(frameMask))
			
			ptList = N.where(frameMaskFillSob != 0) #list of point to inlcude in ellipse fit
			
			fitOK = True
			try:
				[z, a, b, alpha] = fitEllipse.fitellipse(ptList, 'linear')
			except:
				fitOK = False
			
			
			if fitOK:
				
				#draw ellipse
				centerCoord = ct.frameIndicesToVtkIndices(self.camScat, camWin, z)
				if self.cmScatEllFitShowEll:
					camWin.generateEllipse(centerCoord[:,N.newaxis], \
						a*camWinMag, b*camWinMag, alpha*N.pi/180.+N.pi/2, \
						"cmScatBFPFitEllipse", segments=100, color=(0.75,0,1))
				
				#draw center cross
				camWin.generateCross(centerCoord[:,N.newaxis], 20, \
						"cmScatBFPFitCenter", color=(0.75, 0, 1))
				
				infoText = "BFP Fit OK"
				
			else:
				#delete ellipse
				if "cmScatBFPFitEllipse" in self.cmScat.cameraWindow.lines.keys():
					self.cmScat.cameraWindow.showLine("cmScatBFPFitEllipse", show=False)
				#delete center cross
				if "cmScatBFPFitCenter" in self.cmScat.cameraWindow.lines.keys():
					self.cmScat.cameraWindow.showLine("cmScatBFPFitCenter", show=False) 
				infoText = "BFP Fit Failed"
						
			if self.cmScat.cameraWindow.textDict.has_key("cmScatBFPFitText"):
				self.cmScat.cameraWindow.textDict["cmScatBFPFitText"][0].SetInput(infoText)
			else:
				self.cmScat.cameraWindow.displayText("cmScatBFPFitText", text=infoText )
				
			
			if self.cmScat.cameraWindow.lines.has_key("cmScatBFPFitEllipse") \
				and not self.cmScatEllFitShowEll:
				self.cmScat.cameraWindow.showLine("cmScatBFPFitEllipse", show=False)
		
		
	#----------------- Control Window -----------------#
	def updateControlWindow(self, *args):
		"""Calls the update function of its GUI-controlWindow.
		
		@param *args: optional; specifies which part of the GUI to update
		@type *args: string -> list of strings"""
		if self.controlWindow and self.updateGUI and \
		  hasattr(self.controlWindow, 'update'):
			self.controlWindow.update(*args)
	
	

class STED_MISERB_SLM_D2D:
	"""
	Class combining the SLM window and 2 holograms for simultaneous creation of 
	Exc. beam and STED beam one next to the other on the SLM
		
	SLM Windows are Direct2D Windows as the python packages 'pyglet' needed by
	the preferred WxGlFrames does not support Windows 7 64bit so far.
	'pyglet' version 1.2 will support 64bit systems, it however it exists only as
	alpha version so far (31.01.13)
	"""
	def __init__(self, settings):
		
		self.settings = settings
		self.holoSize = self.settings.dimensions
		
		#SLM window
		self.slmWindow = Direct2dWindow.Direct2dWindow('slmScreen', \
								settings.position, settings.screenSize)
	
		#Check Window
		self.checkWindow = Direct2dWindow.Direct2dWindow('SLM Check Screen', \
									(3032,0), settings.screenSize)
		

		#initialize dataArray
		self.dataArray = N.uint8(N.ones(self.holoSize))
		
		#mask Computing Object
		self.maskObj491 = Holograms.Mask(self.holoSize, self.settings.angleToNormal, \
								self.settings.center491nm)
		#actual mask determining the region of the 491nm beam on the SLM
		self.mask491 = self.maskObj491.rect(self.settings.regionSize491nm[0], \
								self.settings.regionSize491nm[1])
		
		
		#create the two hologram objects, one for each beam, and initialize
		self.H491 = Holograms.MiserbHologram(self.holoSize, self.settings.center491nm, \
						self.settings.angleToNormal, self.settings.maxPhase491nm)
						#self.settings.angleToNormal, self.settings.maxPhase491nm+1)
		
		self.H560 = Holograms.MiserbHologram(self.holoSize, self.settings.center560nm, \
						self.settings.angleToNormal, self.settings.maxPhase560nm)
						#self.settings.angleToNormal, self.settings.maxPhase560nm+1)
		
		self.H491.setZero()
		self.H560.setZero()
		
		#create Correction Hologram for 491nm
		corr491 = Utilities.load(self.settings.correctionHologramPath + \
								self.settings.correction491nm, format = 'TIFF8bit')
		
		self.H491corr = self.H491.copy()
		self.H491corr.setDataFlex(N.uint8(corr491/255.0*self.H491.maxLUT), \
								center=(self.holoSize[0]/2, self.holoSize[1]/2))
		
		#create Correction Hologram for 560nm
		""" OLD- loading wrong correction hologram
		corr560 = Utilities.load(self.settings.correctionHologramPath + \
								self.settings.correction491nm, format = 'TIFF8bit')
		"""
		corr560 = Utilities.load(self.settings.correctionHologramPath + \
								self.settings.correction560nm, format = 'TIFF8bit')
		
		
		self.H560corr = self.H560.copy()
		self.H560corr.setDataFlex(N.uint8(corr560/255.0*self.H560.maxLUT), \
								center=(self.holoSize[0]/2, self.holoSize[1]/2))		

		
	
	def resetHolograms(self):
		"""
		reset both holograms
		"""
		self.H491.setZero()
		self.H560.setZero()
	
	
	def updateDataArray(self, applyCorr = True):
		"""
		Extracts the dataArrays from the 2 holograms, applies the appropriate correction
		hologram to them, clips them with self.mask491 and saves the result to self.dataArray 
		
		@param applyCorr: Flag stating whether to apply the correction hologram
						  prior to updating or not
		@type applyCorr: Bool
		"""
		
		H491show = self.H491.copy()
		H560show = self.H560.copy()
		
		if applyCorr:
			H491show.add(self.H491corr)
			H560show.add(self.H560corr)
				
		H491show.convertToGreyValues()
		H560show.convertToGreyValues()
		
		self.dataArray = N.uint8( H491show.dataArray*self.mask491 + \
							H560show.dataArray*(1-self.mask491) )
		
	
	def updateSLM(self, applyCorr = True):
		"""
		Shows the current dataArray on the SLM and on the checkWindow if this is
		not	hidden
		
		@param applyCorr: Flag stating whether to apply the correction hologram
						  prior to updating or not
		@type applyCorr: Bool
		"""
		
		self.updateDataArray(applyCorr)
		self.slmWindow.displayArray(self.dataArray)
		if self.checkWindow.Shown:
			self.checkWindow.displayArray(self.dataArray)
		
	def updateCheckWindow(self, applyCorr = True):
		"""
		Updates the CheckWindow Only
		
		@param applyCorr: Flag stating whether to apply the correction hologram
						  prior to updating or not
		@type applyCorr: Bool
		"""
		if self.checkWindow.Shown:
			self.updateDataArray(applyCorr)
			self.checkWindow.displayArray(self.dataArray)
	
	
	def showCheckWindow(self):
		"""
		Shows the slm checkWindow, only if checkWindow is shown its content will
		be updated
		"""
		self.checkWindow.Show()
		
	def hideCheckWindow(self):
		"""
		Hides the slm checkWindow, only if checkWindow is shown its content will
		be updated
		"""
		self.checkWindow.Hide()


	def getCheckWindowShown(self):
		""" Return if CheckWindow is Shown (True) or not (False) """
		return self.checkWindow.Shown
	
	
	def setMaskSmoothTransition(self, rLP):
		"""
		Smoothen the transition between the 560nm hologram and the 491nm hologram
		by low pass filtering and random mask encoding the regular rectangular
		mask used for separating the two holograms
		
		@param rLP: radius of the guassian low pass filter to be applied to the
					mask in pixel
		@type rLP:  int
		"""
		
		self.maskObj491.lowPass(self.maskObj491.maskRectArray, rLP)
		self.maskObj491.random(self.maskObj491.maskLowPassArray)
		
		self.mask491 = self.maskObj491.maskRandomArray
		self.mask491[:,0:self.settings.regionSize491nm[1]-rLP] = 0
		self.mask491[:,self.settings.regionSize491nm[1]+rLP:800] = 1
		
	def setMaskHarshTransition(self):
		"""
		Restore the harsh transition between the two holograms
		"""
		self.mask491 = self.maskObj491.maskRectArray
		
		
	def getHologramObject(self, applyCorr = True):
		"""
		Return a hologram object with the current dataArray
		
		@param applyCorr: Flag stating whether to apply the correction hologram
						  prior to updating or not
		@type applyCorr: Bool
		"""
		self.updateDataArray(applyCorr)
		holo = Holograms.MiserbHologram(tuple(self.holoSize), N.asarray(self.holoSize)/2, \
						self.settings.angleToNormal, 255)
		holo.setData(self.dataArray)
		return holo
	

class STED_MISERB_SLM_WxGl:
	"""
	Class combining the SLM window and 2 holograms for simultaneous creation of 
	Exc. beam and STED beam one next to the other on the SLM
	
	Development with WxGlFrames stopped due to missing 64bit support of 'pyglet'
	(see above)
	
	
	SLM Windows are Direct2D Windows as the python packages 'pyglet' needed by
	the preferred WxGlFrames does not support Windows 7 64bit so far.
	'pyglet' version 1.2 will support 64bit systems, it however it exists only as
	alpha version so far (31.01.13)
	"""
	def __init__(self, settings):
		
		from MicroscopyPython.Displays.WxGlFrame import SimpleWxGlFrame, \
			MinimalWxGlFrame
		import wx
		
		self.settings = settings
		self.holoSize = self.settings.dimensions
		
		#SLM window
		self.slmWindow = MinimalWxGlFrame(M.getShell(), frameSize=self.holoSize, \
						pos=settings.position, title='SLM Window', \
						style=wx.BORDER_DOUBLE|wx.STAY_ON_TOP)
		
		a = self.holoSize[0] + self.settings.ClientSizeOffset[0]
		b = self.holoSize[1] + self.settings.ClientSizeOffset[1]
		self.slmWindow.SetClientSize((b,a))
		
		#Check Window
		self.checkWindow = SimpleWxGlFrame(M.getShell(), \
								self.holoSize, title = 'Actual Hologram')
		
		self.checkWindow.SetPosition((1920,0))	
		self.checkWindow.SetClientSize((b, a)) 
		
		#initialize dataArray
		self.dataArray = N.uint8(N.ones(self.holoSize))
		
		#mask Computing Object
		self.maskObj491 = Holograms.Mask(self.holoSize, self.settings.angleToNormal, \
								self.settings.center491nm)
		#actual mask determining the region of the 491nm beam on the SLM
		self.mask491 = self.maskObj491.rect(self.holoSize[0], self.holoSize[1]) 
		
		
		#create the two hologram objects, one for each beam
		self.H491 = Holograms.Hologram(self.holoSize, self.settings.center491nm, \
						self.settings.angleToNormal, self.settings.maxPhase491nm+1)
		
		self.H560 = Holograms.Hologram(self.holoSize, self.settings.center560nm, \
						self.settings.angleToNormal, self.settings.maxPhase560nm+1)
		
		
		#load the 2 correction holograms for each wavelength
		#TODO: only 600x792px, values from 0..255 -> rescaling neccessary!!
		self.corr491 = Utilities.load(self.settings.correctionHologramPath + \
								self.settings.correction491nm, format = 'TIFF8bit')
		self.corr560 = Utilities.load(self.settings.correctionHologramPath + \
								self.settings.correction560nm, format = 'TIFF8bit')
		
		
	def updateDataArray(self):
		"""
		Extracts the dataArrays from the 2 holograms, applies the appropriate correction
		hologram to them, clips them with self.mask491 and saves the result to self.dataArray 
		
		TODO:
		"""
		pass
	
	
	def updateSLM(self):
		"""
		Shows the current dataArray in the SLM
		"""
		self.updateDataArray()
		if self.checkWindow.Shown:
			self.slmWindow.postDisplayEvent(self.dataArray, redirect=[self.checkWindow])
		else:
			self.slmWindow.postDisplayEvent(self.dataArray)
			
		pass
		
		
	def updateCheckWindow(self):
		"""
		Updates the CheckWindow Only
		"""
		if self.checkWindow.Shown:
			self.updateDataArray()
			self.checkWindow.postDisplayEvent(self.dataArray)
	
	
	def showCheckWindow(self):
		"""
		Shows the slm checkWindow, only if checkWindow is shown its content will be updated
		"""
		self.checkWindow.Show()
		
	def hideCheckWindow(self):
		"""
		Hides the slm checkWindow, only if checkWindow is shown its content will be updated
		"""
		self.checkWindow.Hide()
