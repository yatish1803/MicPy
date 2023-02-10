from MicroscopyPython import Definitions
import MicroscopyPython
import numpy as N


class TIFFStackWriter:
	
	def __init__(self, filename, shape, dx, dtype = N.uint16):
		"""Constructor.
		
		@param shape:
		@type shape: (nx, ny)

		@param dx: discretization
		@type dx: (dx, dy)
		
		@type dtype: N.uint16, N.uint32, N.int16, N.int32, N.float32
		"""
		
		
		self.shape = N.array(shape)
		self.dataAdress = 0
		# initPart is needed only once per file
		defs = Definitions.TIFF
		initPart = N.int8(defs.LittleEndian).tostring()
		initPart += N.int8(defs.LittleEndian).tostring()
		initPart += N.uint16(42).tostring()
		#address of first header
		initPart += N.int32(8).tostring()
		self.initPart = initPart

		# constantPart is the same for every frame
		hE = self.generateTIFFHeaderElement
		#number of elements in the header:
		constantPart =  N.uint16(9).tostring()	  
		constantPart += hE(defs.ImageWidth, shape[1])	   #E1
		constantPart += hE(defs.ImageLength, shape[0])	  #E2
		if hasattr(N, 'float96'):
			bitsPerSample = {N.uint16 :16,N.uint32 : 32, N.int16 : 16, N.int32 : 32,\
					N.float32 :32, N.float64 : 64, N.float96 : 96}[dtype]		
		else:
			bitsPerSample = {N.uint16 :16,N.uint32 : 32, N.int16 : 16, N.int32 : 32,\
					N.float32 :32, N.float64 : 64}[dtype]		
		constantPart += hE(defs.BitsPerSample, bitsPerSample)#E3
		# 0 for white image, 1 for black image :
		constantPart += hE(defs.PhotometricInterpretation, 1)   #E4
		constantPart += hE(defs.RowsPerStrip, shape[0])				#E5
		bytes = shape[0] * shape[1] * bitsPerSample / 8
		constantPart += hE(defs.StripByteCounts, bytes)		 #E6
		self.bytesPerFrame = bytes
		constantPart += hE(defs.SamplesPerPixel, 1)			 #E7
		
		#1 for unsigned Integer, 2 for signed Integer, 3 for floating Point Numbers	
		if hasattr(N, 'float96'):
			SampleFormat = {N.uint16 :1,N.uint32 : 1, N.int16 : 2, N.int32 : 2,\
					 N.float32 :3, N.float64 :3, N.float96 :3}[dtype]
		else:
			SampleFormat = {N.uint16:1, N.uint32:1, N.int16:2, N.int32:2, \
						N.float32:3, N.float64:3}[dtype]
		constantPart += hE(defs.SampleFormat, SampleFormat)#E8
		self.constantPart = constantPart
		
		self.outfile = MicroscopyPython.getApp().openCheckOverwrite( \
			filename + '.tif', 'wb')
		self.outfile.write(initPart)
		self.dataAdress += len(self.initPart)
		self.numberOfFrames = 0
		# The buffer is used to ensure that the nextHeaderAddress
		# of the last header can be set to zero.
		self.buffer = ['', '']
			
	def addFrame(self, data):
		assert (N.array(data.shape) == self.shape).all()
		
		self.outfile.write(self.buffer[0])
		self.outfile.write(self.buffer[1])
		# write the data from the last frame:
		# for element in self.buffer:
		#	self.outfile.write(element)
		
		
		#freeing the allocated memory:
		del self.buffer
		
		self.buffer = ['', '']
		
		# write the part of the header that is constant
		# for every frame:
		self.outfile.write(self.constantPart)
		
		# generate the part of the header that is
		# different for every frame:		
		hE = self.generateTIFFHeaderElement
		defs = Definitions.TIFF
		self.dataAdress += len(self.constantPart)
		# framePart has 12 bytes for dataAddress + 
		# 4 bytes for next header address:
		self.dataAdress += 12 + 4
		self.outfile.write(hE(defs.StripOffset, self.dataAdress))	  #E9
		
		
		nextHeaderAdress = self.dataAdress + self.bytesPerFrame
		self.dataAdress += self.bytesPerFrame
		
		self.buffer[0] = N.uint32(nextHeaderAdress).tostring()
		self.buffer[1] = data.tostring()
		
		self.numberOfFrames += 1
		
	def generateTIFFHeaderElement(self, code, data):
		code = N.short(code)
		maxShort = 2**15 - 1
		if data > maxShort:
			typeCode = N.short(4)
			data = N.int32(data).tostring()
		else:
			typeCode = N.short(3)
			data = N.short(data).tostring()
			data += N.short(0).tostring()
		length = N.int32(1)

		output = ''
		for d in (code, typeCode, length):
			output += d.tostring()
		return output + data

	def close(self):
		self.outfile.write(N.uint32(0).tostring())
		self.outfile.write(self.buffer[1])
		self.outfile.close()
