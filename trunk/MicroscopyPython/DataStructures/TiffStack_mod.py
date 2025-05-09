from MicroscopyPython import Definitions
import MicroscopyPython
import numpy as N
from Definitions import TIFF

class TIFFStackWriter:
	def __init__(self, filename, shape, dx, dtype=N.uint16):
		"""
		Constructor for 3D TIFF stack writer.
		
		@param shape: (nx, ny, nz)
		@type shape: tuple
		
		@param dx: discretization
		@type dx: (dx, dy, dz)
		
		@param dtype: N.uint16, N.uint32, N.int16, N.int32, N.float32
		"""
		self.shape = N.array(shape)
		self.dataAdress = 0
		self.bytesPerFrame = None
		self.numberOfFrames = 0
		self.buffer = ['', '']
		
		# Initialize the TIFF file
		defs = TIFF
		self.initPart = (
			N.int8(defs.LittleEndian).tobytes() +
			N.int8(defs.LittleEndian).tobytes() +
			N.uint16(42).tobytes() +
			N.int32(8).tobytes()
		)
		
		# Determine bytes per frame based on shape and dtype
		nx, ny, nz = shape
		if hasattr(N, 'float96'):
		bitsPerSample = {
			N.uint16: 16, N.uint32: 32, N.int16: 16, N.int32: 32,
			N.float32: 32, N.float64: 64, N.float96: 96
		}[dtype]
		else:
		    bitsPerSample = {
		        N.uint16: 16, N.uint32: 32, N.int16: 16, N.int32: 32,
		        N.float32: 32, N.float64: 64
		    }[dtype]
		
		bytesPerSlice = nx * ny * bitsPerSample // 8
		self.bytesPerFrame = bytesPerSlice
		self.dataAdress += len(self.initPart)
		
		# Set constant part of the header
		hE = self.generateTIFFHeaderElement
		self.constantPart = (
		    N.uint16(9).tobytes() +  # Number of header elements
		    hE(defs.ImageWidth, ny) +
		    hE(defs.ImageLength, nx) +
		    hE(defs.BitsPerSample, bitsPerSample) +
		    hE(defs.PhotometricInterpretation, 1) +  # Black is zero
		    hE(defs.RowsPerStrip, nx) +
		    hE(defs.StripByteCounts, bytesPerSlice) +
		    hE(defs.SamplesPerPixel, 1) +
		    hE(defs.SampleFormat, {N.uint16: 1, N.uint32: 1, N.int16: 2, N.int32: 2,
		                            N.float32: 3, N.float64: 3}[dtype])
		)
		
		# Open output file
		self.outfile = MicroscopyPython.getApp().openCheckOverwrite(
		    filename + '.tif', 'wb'
		)
		self.outfile.write(self.initPart)
			
	def addFrame(self, data):
		"""
		Add a 2D frame or multiple 2D frames (slices) to the stack.

		@param data: A 3D numpy array of shape (nx, ny, nz) or 2D frame (nx, ny).
		"""
		assert len(data.shape) in (2, 3), "Data must be 2D or 3D"
		if len(data.shape) == 3:
			nz = data.shape[2]
		else:
			nz = 1
			data = data[:, :, N.newaxis]

		for z in range(nz):
			slice_data = data[:, :, z]
			assert (N.array(slice_data.shape) == self.shape[:2]).all()

			self.outfile.write(self.buffer[0])
			self.outfile.write(self.buffer[1])

			# Free buffer and write constant part
			self.buffer = ['', '']
			self.outfile.write(self.constantPart)

			# Generate and write slice-specific header elements
			hE = self.generateTIFFHeaderElement
			defs = TIFF
			self.dataAdress += len(self.constantPart)
			self.dataAdress += 12 + 4  # Data address and next header address

			self.outfile.write(hE(defs.StripOffset, self.dataAdress))
			nextHeaderAdress = self.dataAdress + self.bytesPerFrame
			self.dataAdress += self.bytesPerFrame

			self.buffer[0] = N.uint32(nextHeaderAdress).tobytes()
			self.buffer[1] = slice_data.tobytes()

			self.numberOfFrames += 1
		
	def generateTIFFHeaderElement(self, code, data):
		"""
		Generate a TIFF header element.
		
		@param code: TIFF tag code.
		@param data: Value or array for the header element.
		"""
		code = N.short(code)
		maxShort = 2**15 - 1
		is_array = hasattr(data, "__len__")  # Check if data is iterable
		
		if is_array:
			# For array data, use typeCode 4 (long), and calculate the array length
			typeCode = N.short(4)
			length = N.int32(len(data))
			dataBytes = b''.join(N.int32(d).tobytes() for d in data)  # Convert all to bytes
		else:
			if data > maxShort:
				typeCode = N.short(4)  # Type 4 (long)
				dataBytes = N.int32(data).tobytes()
			else:
				typeCode = N.short(3)  # Type 3 (short)
				dataBytes = N.short(data).tobytes() + N.short(0).tobytes()
				length = N.int32(1)
		
		# Construct the header element
		output = b''.join([
		code.tobytes(),
		typeCode.tobytes(),
		length.tobytes()
		])
		
		return output + dataBytes
	
	def close(self):
		"""
		Finalize the TIFF stack by writing the last header and closing the file.
		"""
		# Write 0 for the nextHeaderAddress of the last frame
		self.outfile.write(N.uint32(0).tobytes())
		# Write remaining data from the buffer
		self.outfile.write(self.buffer[1])
		# Close the output file
		self.outfile.close()
