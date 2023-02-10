from MicroscopyPython.Utilities import load
import Image
import glob
import numpy as N
import os

class TiffFolder(object):
		
	def __init__(self, path='.\\*.tif'):
		"""Images in a folder can be accessed as NumPy arrays e.g. by
			
			folder = TiffFolder('.\\movie01-tifs\\*')
			
			P.imshow(folder[0])
			
			for image in folfer.iterTiffs():
				P.imshow(image)
		
		@param path: Path of images in glob module style.
		"""
		self.path = path
		dirname = os.path.dirname(path)
		if not os.path.exists(dirname):
			os.mkdir(dirname)
		self.filenames = glob.glob(path)
	
	def __getitem__(self, index):
		return load(self.filenames[index].rsplit('.',1)[0], 'TIFF')
	
	@property
	def name(self):
		"""Returns the name of the folder."""
		return os.path.dirname(self.path)
	
	def updateFilenames(self):
		"""Updates property filenames by reading all files in the folder again."""
		self.filenames = glob.glob(self.path)
	
	def iterTiffs(self):
		"""Returns an iterator object which returns Numpy arrays for all tifs 
		in TiffFolder."""
		for f in self.filenames:
			yield load(f.rsplit('.',1)[0], 'TIFF')
	
	def append(self, filename, array):
		"""Appends a image NumPy array as a Tiff file to TiffFolder."""
		with open(os.path.join(self.path, filename + '.tif'), 'wb') as f:
			if array.dtype == N.dtype('int16'):
				pilFormat = 'I;16'
			elif array.dtype == N.dtype('int8'):
				pilFormat = 'I;8'
			im = Image.fromstring(pilFormat, \
				(array.shape[1], array.shape[0]), array.tostring())
			im.save(f, format = 'TIFF')

	def close(self):
		pass
