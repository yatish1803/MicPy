from MicroscopyPython.DataStructures import Wave
import Theory
import numpy as N
import pylab as P


class TrajectoryController:
	"""Controls trajectory waves and objects that can use them.
	
	This class manages a list of Waves that represent trajectories.
	These trajectories can be assigned to one or more positioners that
	are listed in self.positioners. These positioners need to provide
	the outputWave method."""
	
	def __init__(self, scopeManager = None, cameraManager = None):
		"""Constructor."""
		self.trajectories = {}
		self.positioners = {}
		self.scopeManager = scopeManager
		self.cameraManager = cameraManager
		
		self.controlWindow = None
	
	def addTrajectory(self, trajectory, name):
		"""Add a new trajectory to self.trajectories.
		
		@param trajectory: A wave object that has one dataset for each 
		dimension of the trajectory.
		@type trajectory: 1d-{Wave.Wave}
		
		@param name: The name for the given trajectory.
		@type name: String"""
		self.trajectories[name] = trajectory
		# if a trajectory was overwritten and is currently active, the
		# output has to be refreshed:
		for item in self.positioners.keys():
			positioner, trajectoryName = self.positioners[item]
			if trajectoryName == name:
				positioner.outputWave(trajectory)
		
		if self.controlWindow:
			self.controlWindow.updateTrajectoryList()
	
	def addPositioner(self, positioner, name):
		assignedTrajectory = None
		self.positioners[name] = [positioner, assignedTrajectory]
		
		if self.controlWindow:
			self.controlWindow.updatePositionerList()
	
	def assignTrajectory(self, trajectoryName, positionerName):
		trajectory = self.trajectories[trajectoryName]
		positioner = self.positioners[positionerName][0]
		positioner.outputWave(trajectory)
		self.positioners[positionerName][1] = trajectoryName
		self.displayTrajectory(trajectoryName, True)
		if self.controlWindow:
			self.controlWindow.updateAssignedTrajectories()
	
	def assignTrajectoryAndStream(self, trajectoryName, \
		positionerName, name, time, streamToWave = False, \
		postProcessing = lambda : None):
		"""Starts streaming synchronously with data output."""
		outTask = self.positioners[positionerName][0].waveFormOutput
		self.scopeManager.synchronizedStream(name, time, \
			outTask.device, streamToWave = streamToWave, \
			postProcessing = postProcessing)
		self.scopeManager.todoOnce.append(lambda : \
			self.assignTrajectory(trajectoryName, positionerName))

	def stopTrajectoryOutput(self, positionerName):
		positioner = self.positioners[positionerName][0]
		positioner.stopWaveForm()
		self.displayTrajectory(self.positioners[positionerName][1], False)
		self.positioners[positionerName][1] = None
		if self.controlWindow:
			self.controlWindow.updateAssignedTrajectories()
	
	def displayTrajectory(self, trajectoryName, show=True, color=(0,0.5,0.5,0.5)):
		if self.cameraManager != None:
			self.cameraManager.showWave(self.trajectories[trajectoryName], \
				trajectoryName, 'line', show, color)

class MultiTrap:
	def __init__(self, sampleRate, power2, trajectoryName = 'MultiTrap', \
		trajectoryController = None, cameraManager = None):
		"""Constructor.
		
		@param sampleRate:
		@type sampleRate: Float"""
		
		self.sampleRate = sampleRate
		self.trajectoryName = trajectoryName
		self.trajectoryController = trajectoryController
		self.cameraManager = cameraManager
		self.coords = N.array([[],[]])
		self.times = N.array([])
		self.intensities = N.array([])
		self.power2 = power2
		
	def updateTrajectory(self):
		self.clearCrosses()
		self.trajectory = generateMultiTrap(self.coords, self.times, \
			self.intensities, self.sampleRate, self.power2)
		self.generateCrosses()
		if self.trajectoryController != None:
			self.trajectoryController.addTrajectory( \
				self.trajectory, self.trajectoryName)
			
	def cloneTrajectory(self):
		clone = self.trajectory
		if self.trajectoryController != None:
			self.trajectoryController.addTrajectory( \
				clone, self.trajectoryName + 'Clone')
			
	def changePower2(self, newPower2):
		self.power2 = newPower2
		self.updateTrajectory()		
		
	def addPoint(self, coords, intensity, time = 20e-6):
		"""
		@param coords: [x, y]
		@type coords: 2-element list of Float"""
		
		coords = N.array(coords).reshape(2, 1)
		self.coords = N.hstack((self.coords, coords))
		self.times = N.append(self.times, time)
		self.intensities = N.append(self.intensities,intensity)
		self.updateTrajectory()
		
	def changePoint(self, index, newCoords, newPower):
		self.coords[:, index] = newCoords
		self.intensities[index] = newPower
		self.updateTrajectory()

	def addPointByClick(self, time = 20e-6, intensity = 0.1):
		self.stopChangePointByDrag()
		self.cameraManager.cameraWindow.appendToTodoOnLeftDown( \
		lambda clickPos : self.addPoint( \
			self.cameraManager.camera.wxIndicesToCoordinates(clickPos), \
			intensity, time))

	def changePointByDrag(self, index):
		self.stopChangePointByDrag()
		self.cameraManager.cameraWindow.appendToTodoOnDrag( \
			lambda clickPos : self.changePoint(index, \
			self.cameraManager.camera.wxIndicesToCoordinates(clickPos),\
			self.intensities[index]))

	def stopChangePointByDrag(self):
		self.cameraManager.cameraWindow.clearTodoOnDrag()

	def selectPointByCtrlLeftDown(self, clickPos):
		pos = self.cameraManager.camera.wxIndicesToCoordinates(clickPos)
		dist = N.sqrt( (pos[0] - self.coords[0])**2 + \
        	(pos[1] - self.coords[1])**2 )
		self.changePointByDrag(dist.argmin(0))
		self.activateSelectPointByCtrlLeftDown()
		
	def activateSelectPointByCtrlLeftDown(self):
		self.cameraManager.cameraWindow.appendToTodoOnCtrlLeftDown( \
			self.selectPointByCtrlLeftDown)
	
	def changeTiming(self, time):
		"""
		@param time: Time to stay at each trap.
		@type time: Float"""
		self.times[:] = time
		self.updateTrajectory()
	
	def generate3x3Grid(self, distance, time, intensity):
		coords = [[0.0,1.0,1.0,0.0,-1.0,-1.0,-1.0,0.0,1.0],\
			[0.0,0.0,-1.0,-1.0,-1.0,0.0,1.0,1.0,1.0]]	
		coords = N.array(coords).reshape(2, 9)
		coords *= distance
		iLookUp = [N.array([0.197, 0.1765, 0.166, 0.1785, 0.1755, 0.199,\
								 0.2, 0.1985, 0.1825]),
					  N.array([0.191, 0.192, 0.1945, 0.1915, 0.189, 0.187, \
											0.1805, 0.182, 0.1795]),
					  N.array([0.187, 0.1795, 0.1715, 0.1765, 0.1785, \
								0.1925, 0.198, 0.2, 0.192]),
					  N.array([0.187, 0.182, 0.174, 0.179, 0.181, \
									0.193, 0.2, 0.1985, 0.192]),
					  N.array([0.1895, 0.1845, 0.1785, 0.1825, 0.184, \
									0.1915, 0.1985, 0.195, 0.191]),
					  N.array([0.1925, 0.1895, 0.1865, 0.1885, 0.1905, \
									0.1975, 0.2, 0.1985, 0.1965]),
					  N.array([0.1945, 0.194, 0.1895, 0.192, 0.1935, \
								0.1965, 0.2, 0.199, 0.196])]
		
#		if distance == 10e-6:
#			self.intensities = iLookUp[0]
			
#		elif distance == 5e-6:
#			self.intensities = iLookUp[1]

		
#		elif distance == 4e-6:
#			self.intensities = iLookUp[2]


#		elif distance == 3e-6:
#			self.intensities = iLookUp[3]


#		elif distance == 2e-6:
#			self.intensities = iLookUp[4]


#		elif distance == 1.5e-6:
#			self.intensities = iLookUp[5]

			
#		elif distance == 1e-6:
#			self.intensities = iLookUp[6]

#		else:
		self.intensities = N.repeat([intensity],9)
			
		self.coords = coords
		self.times = N.repeat([time],9)
		self.updateTrajectory()

	def clearMultiTrap(self, positionerName):
		"""MultiTrap class now knows his positioner"""
		self.trajectoryController.stopTrajectoryOutput(positionerName)
		self.clearCrosses()
		del(self.trajectory)
		self.coords = N.zeros((2, 0))
		self.times = N.zeros((1,0))
		self.intensities = N.zeros((1,0))
		
	def generateCrosses(self):
		"""Generates Crosses at each MultiTrap Point and moves them"""	
		for i in range(self.coords.shape[1]):
			self.cameraManager.cameraWindow.generateCross \
			(self.cameraManager.camera.coordinatesToVtkIndices\
			(self.coords[:,i].reshape((2,1))),10,"Cross_"+str(i))
			
	def clearCrosses(self):
		for item in self.cameraManager.cameraWindow.lines.keys():
			if 'Cross' in item:
				self.cameraManager.cameraWindow.showLine(item,False)
				self.cameraManager.cameraWindow.lines.pop(item)
				
def generateCircularMultiTrap(center, length, times, sampleRate, clockwise = False):

	"""Generate a polygon with n - edges based on a circel.

	@param center: Center of the circel respectively the polygon 
	in meters.
	@type center: [Float, Float]
	
	@param length: Side length of the n - edge polygon in meters.
	@type length: Float

	@param times: Times is an array and defines the duration in seconds
	at ever point(i) of the n - edge polygon. The array has the 
	dimension n.
	@type time: Array[1,2,3,...,n-1,n]
		
	@param clockwise: defines the orientation of the n - edges polygon. 
	The n - points keep their times.
	@type clockwise: Bool
	
	@param sampleRate: Defines the discretization of the trajectory. 
	Points per second.
	@type sampleRate: Float
	
	@return: A L{Wave.Wave} object that represents a 
	triangle trajectory.
	@rtype: 2D-Wave"""		

	radius = length / (2 * N.sin(N.pi / len(times)))

	if len(times) == 4:
			phase = N.pi/4
	else:
			phase = N.pi/2


	angles = N.linspace(0 + phase,  2 *  N.pi + phase, len(times), endpoint = False)
	times = N.array(times)
	if clockwise:
		angles = angles[::-1]
		times = times[::-1]
		
	p = radius * N.array((N.cos(angles), N.sin(angles)))

	nPoints = N.round(times * sampleRate).astype(N.int)

	points = N.repeat(p, nPoints, 1)
	
	return  Wave.Wave(points, ['x', 'y'], [0], [1.0/sampleRate], ['t(s)'])
	
def generateMultiTrap(coords, times, intensities, sampleRate, power2):
	x, y = coords
	Is22 = N.ones(shape = intensities.shape)
	Is22[:] = power2
	nPoints = sampleRate * times
	xs = []
	ys = []
	Is = []
	Is2 = [] 
	
	for i in range(0, len(times), 1):
		xs = N.append(xs, N.repeat(float(x[i]), int(nPoints[i])))
		ys = N.append(ys, N.repeat(float(y[i]), int(nPoints[i])))
		Is = N.append(Is, N.repeat(float(intensities[i]), int(nPoints[i])))
		Is2 = N.append(Is2, N.repeat(float(Is22[i]), int(nPoints[i])))

	points = N.vstack((xs,ys))
	pointsWithPower = N.vstack((points,Is)) 
	pointsAll = N.vstack((pointsWithPower,Is2))   
	
	return Wave.Wave(pointsAll, ['x', 'y', 'I', 'Uavg'], [0], [1/float(sampleRate)], \
		['t'], copy = False)

class onLineEval:
	"""Online evaluation for MultiTrap."""
	def __init__(self, numberOfTraps = 9, \
							radius = 311.5e-6,	temperature = 298, \
								timePerTrap = 20e-6, pntsToFit = 10):
				
		self.multiTrapSetup = {'numberOfSamples' : 10,'numberOfTraps' :\
									 numberOfTraps, 'selection': [],
   						'radius' : radius, 'temperature': temperature,\
	 				 'timePerTrap': timePerTrap, 'pntsToFit': pntsToFit}
		
		
	def generateMultitrapCorrelations(self, recentData):   
		
		self.multiTrapResults ={'Tau': []}
		self.trajectories = self.arrangeData(recentData)
		self.xValues = Wave.waveGetCoordinates\
			(self.trajectories)[0,:self.multiTrapSetup['pntsToFit'],0]
		self.trajectories_corr = Wave.easyWave\
			(shape=self.trajectories.data.shape, x0=self.trajectories.x0,\
				 dx=self.trajectories.dx ,coordinateLabels=self.\
				 	trajectories.coordinateLabels, \
				 		dataLabels=self.trajectories.dataLabels, copy=True)
		self.trajectories_corr_fit = Wave.easyWave\
			(shape=self.trajectories.data.shape, x0=self.trajectories.x0,\
				 dx=self.trajectories.dx ,coordinateLabels=self.\
				 	trajectories.coordinateLabels, \
				 		dataLabels=self.trajectories.dataLabels, copy=True)
		for i in range(len(self.multiTrapSetup['selection'])):
			for j in range(self.multiTrapSetup['numberOfTraps']): 
				self.trajectories_corr.data[i,:-1,j] = \
						self.autoCorrelation(self.trajectories.data[i,:,j])
				taus, fitValues = Theory.exponentialFit\
					(self.xValues,self.trajectories_corr.data\
									[i,:self.multiTrapSetup['pntsToFit'],j],\
										 startValues = [0.0, 1,1e-3])   
				self.trajectories_corr_fit.data[i,:self.multiTrapSetup\
					['pntsToFit'],j] = Theory.exponential\
													(fitValues, self.xValues)			
				self.multiTrapResults['Tau'].append(taus)


	def autoCorrelation(self, array):
		"""A fast way to calculate the autoCorrelation of real-valued
		 data"""
		array_mean = array - P.mean(array)
		array_corr = N.fft.rfft(array_mean)
		array_corr = N.abs(array_corr)
		array_corr *= array_corr
		result = N.fft.irfft(array_corr).real\
										/N.fft.irfft(array_corr).real[0]   
		return result 
	
	def arrangeData(self, tempWave):
			#~ Cuts temp_Wave at the end that its numberOfSamples 
			#~ fits to an integer multiple of numberOfPeriods and constructs an array
			#~ with 3Dimensions ['periodNumber', 'trapNumber', 't']
			# take care, that the chanel name is ch0. ch_0 is also possible
		selection = []
		if ("ch0" in tempWave.dataLabels):
			selection.append(tempWave.dataLabels.index("ch0"))
		if ("ch1" in tempWave.dataLabels):
			selection.append(tempWave.dataLabels.index("ch1"))
		if ("ch2" in tempWave.dataLabels):
			selection.append(tempWave.dataLabels.index("ch2"))
		self.multiTrapSetup["selection"] = selection
		dx = self.multiTrapSetup['numberOfTraps']*self.multiTrapSetup['timePerTrap']
		
		tempWave.x0[0] = 0
		samplesPerTrap = N.round(self.multiTrapSetup['timePerTrap']\
																	 / tempWave.dx[0])
#		samplesPerPeriod = self.multiTrapSetup['numberOfTraps'] \
#																	* samplesPerTrap
			#~ 8 Punkte kommen aus dem konstanten Offset von 8us zwischen AOD SIGNAL und
			# Trajektorie bei 
		"""Die Wave faengt bei Punkt 8 an und wird auf ein Vielfache der Periode pntsPerPeriod gekuerzt"""

		dataToKill = N.round((tempWave.data.shape[1]-8) % \
					(self.multiTrapSetup["numberOfTraps"]*samplesPerTrap))
		tempWave2 = tempWave.data[:,8:tempWave.data.shape[1]-dataToKill]
		
		"""Die wave Information wird verfolstaendigt"""
		
		"""Zerstueckeln der Wave in Haeppchen zur Mittelwertbildung
   		shape = (a,b,c,d)
   		 mit a = 3 fuer x,y,z
				  b = wavepnts/9/20
	   		 c = numberOfTraps
				 d = pnts per Trap"""
		shape = (tempWave.data.shape[0],int(tempWave2.shape[1]/self.multiTrapSetup["numberOfTraps"]/samplesPerTrap),self.multiTrapSetup["numberOfTraps"],samplesPerTrap)
		tempWave2 = tempWave2.reshape(shape)

		""" Wie mit Mittelwertbildung machen"""
		value = samplesPerTrap/2
		tempData = tempWave2[:,:,:,value] 

		trajectories = Wave.easyWave(data=tempData,\
			x0=[0.0,0.0],dx=[dx,dx],coordinateLabels = \
						["t","#bead"],dataLabels = tempWave.dataLabels )
		return trajectories

	def chacoIt(self):
		from MicroscopyPython.Displays.Chaco import Wave1dContainerWindow 
		dx = self.trajectories.dx[0]										
		xValues = N.arange(start = 0, stop = self\
						.multiTrapSetup['pntsToFit']*dx ,step = dx)
		
		if (0 in self.multiTrapSetup['selection']):
		
			self.win0 = Wave1dContainerWindow((0,0),(900,900),"ch0")
			self.win0.setContainer(3,3)
			

			for i in range(self.multiTrapSetup['numberOfTraps']):
				self.win0.setDataLabels("time (s)", "normalized corr-data", i)
				self.win0.setData(xValues, self.trajectories_corr\
								.data[0,:self.multiTrapSetup['pntsToFit'],i])
				self.win0.addTrace("scatter", "red", [i,0])  
				self.win0.setData(self.xValues, self.trajectories_corr_fit\
								.data[0,:self.multiTrapSetup['pntsToFit'],i])
				self.win0.addTrace("line", "black",(i,1))
				self.win0.addTextToPlot(str(self.multiTrapResults['Tau']\
											[i]*1e3)[:4]+"ms", i, align = "ur")
				
		if (1 in self.multiTrapSetup['selection']):
			self.win1 = Wave1dContainerWindow((0,0),(900,900),"ch1")
			self.win1.setContainer(3,3)
			for i in range(self.multiTrapSetup['numberOfTraps']):
				self.win1.setDataLabels("time (s)", "normalized corr-data", i)
				self.win1.setData(xValues, self.trajectories_corr\
								.data[0,:self.multiTrapSetup['pntsToFit'],i])
				self.win1.addTrace("scatter", "red", [i,0])
				self.win1.setData(self.xValues, self.trajectories_corr_fit\
								.data[0,:self.multiTrapSetup['pntsToFit'],i])
				self.win1.addTrace("line", "black",(i,1))
				self.win1.addTextToPlot(str(self.multiTrapResults['Tau']\
											[9+i]*1e3)[:4]+"ms", i, align = "ur")

		if (2 in self.multiTrapSetup['selection']):		
			self.win2 = Wave1dContainerWindow((0,0),(900,900),"ch2")
			self.win2.setContainer(3,3)
			for i in range(self.multiTrapSetup['numberOfTraps']):
				self.win2.setDataLabels("time (s)", "normalized corr-data", i)
				self.win2.setData(xValues, self.trajectories_corr\
								.data[0,:self.multiTrapSetup['pntsToFit'],i])
				self.win2.addTrace("scatter", "red", [i,0])  
				self.win2.setData(self.xValues, self.trajectories_corr_fit\
								.data[0,:self.multiTrapSetup['pntsToFit'],i])
				self.win2.addTrace("line", "black",(i,1))
				self.win2.addTextToPlot(str(self.multiTrapResults['Tau']\
										[18+i]*1e3)[:4]+"ms", i, align = "ur")
		
	def chacoUpdateIt(self):
		
		if (0 in self.multiTrapSetup['selection']):
			for i in range(self.multiTrapSetup['numberOfTraps']):
				self.win0.fastDataUpdate(self.trajectories_corr.data[0,\
					:self.multiTrapSetup['pntsToFit'],i], "scatter", [i,0])
				self.win0.fastDataUpdate(self.trajectories_corr_fit.data[0,\
						:self.multiTrapSetup['pntsToFit'],i], "line", [i,1])
				help = self.win0.subContainerList[i].components[0].overlays[0]
				help.text = str(self.multiTrapResults['Tau']\
							[i]*1e3)[:4]+"ms"
		
		if (1 in self.multiTrapSetup['selection']):
			for i in range(self.multiTrapSetup['numberOfTraps']):
				self.win1.fastDataUpdate(self.trajectories_corr.data[1,\
					:self.multiTrapSetup['pntsToFit'],i], "scatter", [i,0])
				self.win1.fastDataUpdate(self.trajectories_corr_fit.data[1,\
						:self.multiTrapSetup['pntsToFit'],i], "line", [i,1])
				help = self.win1.subContainerList[i].components[0].overlays[0]
				help.text = str(self.multiTrapResults['Tau']\
							[i+9]*1e3)[:4]+"ms"
		
		if (2 in self.multiTrapSetup['selection']):
			for i in range(self.multiTrapSetup['numberOfTraps']):
				self.win2.fastDataUpdate(self.trajectories_corr.data[2,\
					:self.multiTrapSetup['pntsToFit'],i], "scatter", [i,0])
				self.win2.fastDataUpdate(self.trajectories_corr_fit.data[2,\
						:self.multiTrapSetup['pntsToFit'],i], "line", [i,1])
				help = self.win2.subContainerList[i].components[0].overlays[0]
				help.text = str(self.multiTrapResults['Tau']\
							[i+18]*1e3)[:4]+"ms"
				
	def showACs(self):
		from MicroscopyPython.Displays.Chaco import Wave1dContainerWindow 
		
		dataTau = N.array(self.multiTrapResults["Tau"])
		nubs = len(self.multiTrapSetup['selection'])	
		try: 
			self.win4
			
			for i in range(nubs):
				if(i==0):
					self.win4.fastDataUpdate(dataTau[:9], "scatter", [i,0])
				if(i==1):
					self.win4.fastDataUpdate(dataTau[9:18], "scatter", [i,0])			
				if(i==2):
					self.win4.fastDataUpdate(dataTau[18:27], "scatter", [i,0])
		except:	
			self.win4 = Wave1dContainerWindow((80,0),(300,300*nubs),"AC's")
			self.win4.setContainer(nubs,1)
			xValues = N.arange(start = 1, stop = self\
					.multiTrapSetup['numberOfTraps']+1 ,step = 1)
			for i in range(nubs):
				if(i == 0):
					self.win4.setData(xValues, dataTau[:self\
					.multiTrapSetup['numberOfTraps']])
					self.win4.addTrace("scatter", "red", [i,0])
				if(i==1):
					self.win4.setData(xValues, dataTau[self\
					.multiTrapSetup['numberOfTraps']:2*self\
					.multiTrapSetup['numberOfTraps']])
					self.win4.addTrace("scatter", "red", [i,0])
				if(i==2):
					self.win4.setData(xValues, dataTau[2*self\
					.multiTrapSetup['numberOfTraps']:3*self\
					.multiTrapSetup['numberOfTraps']])
					self.win4.addTrace("scatter", "red", [i,0])
