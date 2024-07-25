#===============================================================================
# This file contains image processing routines which are not available in 
# SciPy or other modules. They should work on NumPy arrays if possible. Before 
# generating new code, a look at scikits.image might safe time.
#===============================================================================

from MicroscopyPython import Core
try:
	# from Python(x,y) v.2.7.2.2 on
	import skimage.io as skimageio #@UnresolvedImport
except:
	try:
		import scikits.image.io as skimageio #@Reimport
	except:
		Core.warning('Warning: Could not import scikits-image!')
import numpy as N
import scipy.ndimage as ndimage
import threading

def removeOutliers(image, size, threshold, mode = 'hot'):
	"""Replaces a pixel by the median of the pixels in the surrounding if it 
	deviates from the median by more than a certain value (the threshold). 
	
	@param image: the input image to remove the outliers from
	@type image: numpy array
	
	@param size: size in pixels of the area to calculate the median from. E.g. 
				 size = 3 means a 3x3 array for a 2d image.
	@type size: integer
	
	@param threshold: determinates by how much the pixel must deviate from the 
	 				  median to get replaced, in raw (uncalibrated) units
	 				  
	@param mode: whether 'hot' or 'dark' pixels should be removed
	@type mode: string"""
	intermImage = ndimage.filters.median_filter(image, size = size)
	if mode == 'hot':
		finalImage = N.where(image >= (intermImage + threshold), intermImage, \
							image)
	elif mode == 'dark':
		finalImage = N.where(image <= (intermImage - threshold), intermImage, \
							image)
	else:
		print 'unknown mode'
	return finalImage

def flatfieldCorrection(A, sigma):
	# Calculate shading using Gaussian filter
	shading = ndimage.gaussian_filter(A, sigma=sigma, mode='nearest')
	
	# Calculate mean value ignoring NaNs	
	# Perform flatfield correction
	B = A * N.nanmean(A) / shading
	
	return B

def getContrast(image):
	"""Calculates the contrast of an image. More precise but slower than 
	'getContrastFast'
	
	@param image: input image
	@type image: 2d numpy array  """

	roll1 = N.roll(image, 1, axis=0)
	roll2 = N.roll(image, 1, axis=1)
	roll3 = N.roll(N.roll(image, 1, axis=0), 1, axis = 1)
	roll4 = N.roll(N.roll(image, 1, axis=0), -1, axis = 1)

	diff1 = (image - roll1)**2
	diff2 = (image - roll2)**2
	diff3 = (image - roll3)**2
	diff4 = (image - roll4)**2

	sharpness = diff1[1:-1,1:-1].sum() + diff2[1:-1,1:-1].sum() + \
				diff3[1:-1,1:-1].sum() + diff4[1:-1,1:-1].sum()
	
	return sharpness

def getContrastFast(image):
	"""Simple calculation of the contrast of an image
	
	@param image: input image
	@type image: 2d numpy array """
	# This currently needs 13 ms for a 1024 x 1344 pixel image (in my script).
	# In the camera manager it seems to take much more time.....
	#  
	# A more elaborate version would also calculate the derivatives along two 
	# diagonals and would not omit any data points. But it would be even slower.
	
	diff0 = N.diff(image, 1, 0)
	diff1 = N.diff(image, 1, 1)
	
	sharpness = (diff0[::5,::5]**2).sum() + (diff1[::5,::5]**2).sum()
	
	return sharpness

def highlightAnnotations(image, colorChannel=0, thickness=1, value=255):
	"""Improves the visibility of any non-grey feature of an RGB image.
	
	@param colorChannel: 0 for red, 1 for green, 2 for blue.
	@param: thickness: Number of pixels a feature is enlarged.
	@param value: Intensity value a feature is set to.
	"""
	out = image.copy()
	out_ch = out[:,:,colorChannel]
	struct = ndimage.generate_binary_structure(2, 1)
	mask = N.sum(N.abs(N.diff(image, axis=2)), axis=2) != 0
	mask = ndimage.binary_dilation(mask, structure=struct, iterations=thickness)
	out_ch[mask] = value
	return out

def highlightAnnotationsCollection(filepattern='.\\*', colorChannel=0, \
	thickness=1, value=255):
	"""Applies highlightAnnotation() to every image in an ImageCollection.
	
	This method changes these files!
	
	@param filepattern: File pattern in glob module style describing  
	ImageCollection, e.g. ".\\01 measurement\\*" for every file in 
	folder "01 measurement".
	"""
	Core.info('Highlighting annotations in "' + filepattern + '" ...')
	def batch():
		c = skimageio.ImageCollection(filepattern)
		for image, fname in zip(c, c.files):
			out = highlightAnnotations(image, colorChannel, thickness, value)
			skimageio.imsave(fname, out)
		Core.info('Finished highlighting.')
	threading.Thread(target=batch).start() 