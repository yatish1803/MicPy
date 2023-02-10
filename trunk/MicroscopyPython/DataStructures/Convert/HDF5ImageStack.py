from MicroscopyPython.DataStructures import HDF5ImageStack
from MicroscopyPython.Core import info
from MicroscopyPython.DataStructures.TiffFolder import TiffFolder
from MicroscopyPython.Utilities import store, load
import os
import tables

def hdf5ImageStackToTiffSequence(filename, numberOfFrames = -1, \
	suffix = '-tifs'):
	import threading
	def _hdf5ImageStacktoTiffSequence():
		folder = filename + suffix
		info('Starting conversion of {0}.h5 to folder {1}...'.format(filename, \
			folder))
		file = tables.openFile(filename+'.h5', mode='r')
		os.mkdir(folder)
		n = 0
		for image in file.root.channel0.iterrows():
			name = filename + ' ' + str(n).zfill(5)
			store(image, os.path.join('.', folder, name), format = 'TIFF')
			n += 1
		file.close()
		info('Conversion finished.')
	th = threading.Thread(target = _hdf5ImageStacktoTiffSequence)
	th.start()

def tiffFolderToHDF5ImageStack(folder, name=None):
	if name==None:
		name = folder
	folderGen = TiffFolder(folder)
	firstImage = load(folderGen.filenames[0].rsplit('.',1)[0], 'TIFF')
	shape = firstImage.shape
	h = HDF5ImageStack.HDF5ImageStack(name, shape)
	for im in folderGen.iterTiffs():
		h.append(im)
	h.close()
