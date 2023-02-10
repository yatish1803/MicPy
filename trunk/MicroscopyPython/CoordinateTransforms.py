#!/usr/bin/python

#===============================================================================
# CoordinateTransforms.py
# 
# This file contains functions for the transformation of camera-based coordinates 
# (i.e. frame- and global-coordinates) to window-based coordinates (i.e. wx- and
# vtk-coordinates) and vice versa.
#
# Each function takes a camera, a cameraWindow, and the coordinates that need to
# be transformed as an argument and converts them into the corresponding target
# coordinate system. 
#
# Compared to the equivalent functions in the camera class these functions
# take into account the scaling factor of the corresponding cameraWindow
# when allowing the dynamical resize of the cameraWindow.
# In the long run these functions should replace the corresponding functions
# in the camera class. For the moment they are still kept for backward 
# compatibility.
#===============================================================================

from MicroscopyPython.Core import info
import numpy as N

def vtkIndicesToFrameIndices(cam, camWin, vtkIndices):
	"""
	Convert vtk indices to frame indices.
	So far only the magnification of the first image-pipeline of the
	cameraWindow will be considered. 
	
	@param cam: camera
	@type cam: camera object
	@param camWin: cameraWindow
	@type camWin: VTK2dWindow 
	@param vtkIndices: vtkIndices
	@type vtkIndices: list or numpy array
	
	TOTEST!!
	"""
	
	winMag = camWin.getMagnification()
	if len(winMag)>1:
		info("CoordinateTransform: CameraWindow has more than 1 imagePipeline, \
			only the first will be considered.")
	winMag = float(winMag[0])
			
	sizeVertical = cam.getFrameSize()[0]
	numpyIndices = N.array(vtkIndices)
	if len(numpyIndices.shape) == 1:
		return N.round(N.array([ \
			sizeVertical - numpyIndices[1]/winMag, numpyIndices[0]/winMag])).astype(int)
	elif len(numpyIndices.shape) == 2:
		temp = N.roll(N.round(numpyIndices/winMag), 1, 0).astype(int)
		temp[0,:] = sizeVertical - temp[0,:]
		return temp

def frameIndicesToVtkIndices(cam, camWin, frameIndices):
	"""
	Convert frame indices to vtk indices.
	So far only the magnification of the first image-pipeline of the
	cameraWindow will be considered. 
	
	@param cam: camera
	@type cam: camera object
	@param camWin: cameraWindow
	@type camWin: VTK2dWindow 
	@param frameIndices: frameIndices
	@type frameIndices: list or numpy array
	
	TOTEST!!
	"""
	winMag = camWin.getMagnification()
	if len(winMag)>1:
		info("CoordinateTransform: CameraWindow has more than 1 imagePipeline, \
			only the first will be considered.")
	winMag = float(winMag[0])
	
	sizeVertical = cam.getFrameSize()[0]
	numpyIndices = N.array(frameIndices)[:2]
	if len(numpyIndices.shape) == 1:
		return N.round(N.array([ \
			numpyIndices[1], sizeVertical - numpyIndices[0]])*winMag).astype(int)
	elif len(numpyIndices.shape) == 2:
		temp = N.roll(numpyIndices, 1, 0)
		temp[1,:] = N.round((sizeVertical - temp[1,:])*winMag).astype(int)
		temp[0,:] = N.round(temp[0,:]*winMag).astype(int)
		return temp


def wxIndicesToFrameIndices(cam, camWin, wxIndices):
	"""
	Convert wx indices to frame indices.
	So far only the magnification of the first image-pipeline of the
	cameraWindow will be considered. 
	
	@param cam: camera
	@type cam: camera object
	@param camWin: cameraWindow
	@type camWin: VTK2dWindow 
	@param wxIndices: wxIndices
	@type wxIndices: list or numpy array
	
	TOTEST!!
	"""
	
	winMag = camWin.getMagnification()
	if len(winMag)>1:
		info("CoordinateTransform: CameraWindow has more than 1 imagePipeline, \
			only the first will be considered.")
	winMag = float(winMag[0])
	
	numpyArray = N.array(wxIndices)
	if len(numpyArray.shape) == 1:
		return N.roll(N.round(numpyArray/winMag).astype(int), 1)
	elif len(numpyArray.shape) == 2:
		return N.roll(N.round(numpyArray/winMag).astype(int), 1, 0)

def frameIndicesToWxIndices(cam, camWin, frameIndices):
	"""
	Convert frame indices to wx indices.
	So far only the magnification of the first image-pipeline of the
	cameraWindow will be considered. 
	
	@param cam: camera
	@type cam: camera object
	@param camWin: cameraWindow
	@type camWin: VTK2dWindow 
	@param frameIndices: frameIndices
	@type frameIndices: list or numpy array
	
	TOTEST!!
	"""
	
	winMag = camWin.getMagnification()
	if len(winMag)>1:
		info("CoordinateTransform: CameraWindow has more than 1 imagePipeline, \
			only the first will be considered.")
	winMag = float(winMag[0])
	
	numpyArray = N.array(frameIndices)
	if len(numpyArray.shape) == 1:
		return N.roll(N.round(numpyArray*winMag).astype(int), 1)
	elif len(numpyArray.shape) == 2:
		return N.roll(N.round(numpyArray*winMag).astype(int), 1, 0)
	
	
def vtkIndicesToCoordinates(cam, camWin, indices):
	"""Convert indices from vtk to global coordinates. The 
	indices have to be a list [x,y] or a numpy array of shape
	[[x1,x1,...],[y1,y2,...]]. The list is mainly meant to be used 
	for the position argument of a wxWindow event. 
	
	@param indices: wxWindow indices to be converted
	@type indices: either a built-in list of two values or a 2D 
	numpy array
	
	Warning: self.flipped is not considered.
	
	@param cam: camera
	@type cam: camera object
	@param camWin: cameraWindow
	@type camWin: VTK2dWindow 
	@param indices: vtkIndices
	@type indices: list or numpy array
	"""
	return cam.frameIndicesToCoordinates( \
		vtkIndicesToFrameIndices(cam, camWin, indices))

def coordinatesToVtkIndices(cam, camWin, coords):
	"""Convert global coordinates to vtk indices.
	
	@param cam: camera
	@type cam: camera object
	@param camWin: cameraWindow
	@type camWin: VTK2dWindow 
	@param coords: global coordinates to be converted
	@type coords: either a built-in list of two 
	float values or 2D numpy array.
	
	Warning: self.flipped is not considered."""
	return  frameIndicesToVtkIndices( cam, camWin, \
		cam.coordinatesToFrameIndices(coords))

def wxIndicesToCoordinates(cam, camWin, indices):
	"""Convert indices from wxWindow to global coordinates. The 
	indices have to be a list [x,y] or a numpy array of shape
	[[x1,x1,...],[y1,y2,...]]. The list is mainly meant to be used 
	for the position argument of a wxWindow event. 
	
	@param indices: wxWindow indices to be converted
	@type indices: either a built-in list of to values or a 2D 
	numpy array
	
	Warning: self.flipped is not considered.
	
	@param cam: camera
	@type cam: camera object
	@param camWin: cameraWindow
	@type camWin: VTK2dWindow 
	@param indices: wxIndices
	@type indices: list or numpy array"""
	return cam.frameIndicesToCoordinates( \
		wxIndicesToFrameIndices(cam, camWin, indices))

def coordinatesToWxIndices(cam, camWin, coords):
	"""Convert global coordinates to wxWindow indices.
	
	@param cam: camera
	@type cam: camera object
	@param camWin: cameraWindow
	@type camWin: VTK2dWindow
	@param coordinates: global coordinates to be converted
	@type coordinates: either a built-in list of two 
	float values or 2D numpy array.
	
	Warning: self.flipped is not considered"""
	return  frameIndicesToWxIndices( cam, camWin, \
		cam.coordinatesToFrameIndices(coords))