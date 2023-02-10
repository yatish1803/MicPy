#===============================================================================
# ***** Laser.py *****
#===============================================================================

from MicroscopyPython import NIDAQmx
import numpy as N


class Laser:
	def __init__(self, settings, controlWindow=None, name="powerTask"):
		"""Constructor.

		@param settings: Object with the following members:
		
			outputDevice: The NIDAQ device to use for voltage output.
			nonnegative Integer
			
			outputChannel: The channel of the NIDAQ device to
			use for voltage output. nonnegative Integer
			
			calibration: The power in the focus per volt at the
			reference diode. Float
			
			maxPower: The maximum power the laser can create
			in the focus, in Watts. Float
		
		@param controlWindow: An optional control window class. If not None, 
			an instance of this class is created and used for control."""
		
		self.controlWindow = None
		
		self.calibration = settings.calibration
		self.minPower = settings.minPower
		self.maxPower = settings.maxPower
		self.voltageOffset = settings.voltageOffset
		self.outputChannel = settings.outputChannel
		
		range = [p / self.calibration + self.voltageOffset for p in \
			[self.minPower, self.maxPower]]
		range.sort()
		range[1] = max(0, range[1])
		self.output = NIDAQmx.NIDAQmxImmediateSingleOutputTask( \
			name, settings.outputDevice, \
			[self.outputChannel], [range])
		
		self.setState('off')
		self.setPower(0)
		
		if controlWindow:
			controlWindow(self)

	def setState(self, state):
		"""Switches the Laser on or off
		
		off --> sets the laser.outputVoltage to 0 but keeps the value of
		laser.Power
		on --> Laser is on
		
		@param state: 'on' or 'off'
		@type state: string"""
		
		self.state = state
		if state == "off":
			self.outputVoltage = 0
			self.output.setData(N.ones((1,1)) * self.outputVoltage)
		elif state == "on":
			self.setPower(self.power)
		else:
			raise NotImplementedError
		
		self.updateControlWindow('setState')
	
		
	def setPower(self, power):
		"""Set the output power of the laser.

		This method uses a L{NIDAQmx.NIDAQmxImmediateSingleOutputTask} to
		output a voltage (laser.outputVoltage) that corresponds to the
		given power.

		@param power: The power in Watts
		@type power: Float
		"""
		
		self.power = N.clip(power, self.minPower, self.maxPower)
		if self.state == "on":
			self.outputVoltage = self.power / self.calibration + \
				self.voltageOffset
			self.output.setData(N.ones((1,1)) * self.outputVoltage)
		
		self.updateControlWindow('setPower')
	
	def getPower(self, transmittance=1.0, lambdaHalfAngle=0.0, \
		lambdaHalfOffset=0.0):
		"""Returns the laser power in Watts considering losses in the beam 
		path.
		
		@param transmittance: Constant factor which is usually determined by 
		the total transmittance of the laser beam path.
		@type transmittance: float
		@param lambdaHalfAngle: Radial position of an optional lambda half wave 
		plate which selects a ratio of cos(angle) of the laser power to be taken 
		out of the beam path. Angle in degrees.
		@param lambdaHalfOffset: Angle in degrees.
		"""
		angle = N.pi / 90 * (lambdaHalfAngle + lambdaHalfOffset)
		return self.power * N.cos(angle) * transmittance
		
	def updateControlWindow(self, *args):
		if self.controlWindow:
			self.controlWindow.update(*args)


class LaserUSBPCI(Laser):
	"""Laser class that uses a NI USB device to control the laser power and a PCI
	NI-card to fast switch the laser on and off using a digital output (TTL) signal.
	"""
	def __init__(self, settings, controlWindow=None, name='blanking'):
		"""Constructor.

		@param settings: Object with the following members:
		
			outputDevice: The NIDAQ USB device to use for analog voltage output
							 (laser power).
			nonnegative Integer
			
			outputChannel: The channel of the NIDAQ USB device to
			use for analog output. nonnegative Integer
			
			outputDevicePCI: The NIDAQ device to use for digital voltage output
							 (switch on/off)
			nonnegative integer
			
			outputPortPCI: The port of the NIDAQ device to
			use for digital output. nonnegative Integer
			
			outputLinePCI: the line of the 	NIDAQ device to use for digital 
			output. nonnegative integer
			
			calibration: The power in the focus per volt at the
			reference diode. Float
			
			maxPower: The maximum power the laser can create
			in the focus, in Watts. Float
		
		@param controlWindow: An optional control window class. If not None, 
			an instance of this class is created and used for control."""
		self.outputPortPCI = settings.outputPortPCI
		self.outputLinePCI = settings.outputLinePCI
		self.outputBlanking = NIDAQmx.NIDAQmxDigitalOutputTask(name, \
			settings.outputDevicePCI, settings.outputPortPCI, \
			[settings.outputLinePCI])
		self.outputVoltage = 0
		
		Laser.__init__(self, settings, controlWindow, name+"Power")
		

	def setState(self, state):
		"""Switches the Laser on or off
		
		off --> sets the laser.outputVoltage to 0 but keeps the value of
		laser.Power
		on --> Laser is on
		
		@param state: 'on' or 'off'
		@type state: string"""
		
		self.state = state
		#newData = self.outputBlanking.data.copy()
		newData = N.ones((1,1), dtype = int) * self.outputVoltage
		if state == "off":
			self.outputVoltage = 0
			newData[0] = int(0)
			self.outputBlanking.setData(newData)
		elif state == "on":
			self.outputVoltage = self.power / self.calibration + \
 				self.voltageOffset
			newData[0] = int(1)
			self.outputBlanking.setData(newData)
		else:
			raise NotImplementedError
		
		self.updateControlWindow('setState')
		
	def setPower(self, power):
		"""Set the output power of the laser.

		This method uses a L{NIDAQmx.NIDAQmxImmediateSingleOutputTask} to
		output a voltage (laser.outputVoltage) that corresponds to the
		given power.

		@param power: The power in Watts
		@type power: Float
		"""
		
		self.power = N.clip(power, self.minPower, self.maxPower)
		self.outputVoltage = self.power / self.calibration + \
				self.voltageOffset
		self.output.setData(N.ones((1,1)) * self.outputVoltage)
		if self.state == 'off':
			self.outputVoltage = 0
		
		self.updateControlWindow('setPower')