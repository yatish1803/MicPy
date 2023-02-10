from MicroscopyPython.DataStructures import Wave
import numpy as N
import enthought.mayavi.sources.array_source
from enthought.tvtk.api import tvtk


def waveToArraySource(wave, dataSelect, setOrigin):
	if setOrigin:
		origin = 1e6 * wave.x0
	else:
		origin = N.zeros(3)
	
	source = enthought.mayavi.sources.array_source.ArraySource( \
		spacing = 1e6 * wave.dx, origin = origin)
	
	source.scalar_data, _ = \
		Wave.waveGetData(wave, dataSelect)
	return source

def waveToVectorArraySource(wave, setOrigin):
	if setOrigin:
		origin = 1e6 * wave.x0
	else:
		origin = N.zeros(3)
	
	source = enthought.mayavi.sources.array_source.ArraySource( \
			spacing = 1e6 * wave.dx, origin = origin)
	
	source.vector_data = wave.data.transpose(1, 2, 3, 0)
	return source

def waveToScalarVTKFile(wave, dataSelect, filename, \
	setOrigin = False):
	src = waveToArraySource(wave, dataSelect, setOrigin)
	writer = tvtk.XMLImageDataWriter(input = src.image_data, \
		file_name = filename + '.vti', data_mode = 'binary')
	writer.write()

def waveToVectorVTKFile(wave, filename, setOrigin = False):
	src = waveToVectorArraySource(wave, setOrigin)
	writer = tvtk.XMLImageDataWriter(input = src.image_data, \
		file_name = filename + '.vti', data_mode = 'binary')
	writer.write()
