from MicroscopyPython import Settings
from MicroscopyPython.DataStructures.Convert.MicPyMovie import \
	cameraStreamFileToTiffSequence
from MicroscopyPython.DataStructures.Convert.Tiff import waveToTIFs
from MicroscopyPython.Utilities import getAllFileNames
import os
import subprocess
import time


def imageJopen(filename):
	"""Generates open command for ImageJ scripts.
	
	@param filename: The filename to open.
	@type filename: String
	
	@return: A command that can be used in an ImageJ script.
	@rtype: String"""
	
	return 'open("' + filename + '");\n'

def imageJWriteReadyFile():
	command = 'newImage("Untitled", "8-bit White", 400, 400, 1);\n'
	command += 'run("Save", "save=' + os.getcwd() + '\\ready.tif");\n'
	return command.replace('\\', '\\\\')

def imageJPoll():
	while not os.access('ready.tif', os.F_OK):
		time.sleep(0.5)

def imageJLoadImageSequence(filename, n):
	command = 'run("Image Sequence...", "open='
	command += os.getcwd() + '\\'
	command += filename
	command = command.replace('\\', '\\\\')
	command += ' number=' + repr(n)
	command += ' starting=1 increment=1 scale=100'
	command += ' file=[] or=[] sort");\n'
	return command

def imageJConvertImagesToStack():
	"""Generates a command for ImageJ scripts.
	
	The command will convert the open images to a stack.
	
	@return: The command string.
	@rtype: String"""
	
	return 'run("Convert Images to Stack");\n'

def imageJSave(filename):
	"""Generates save command for ImageJ scripts.
	
	The save command will save in the TIF format.
	
	@param filename: The filename to save to.
	@type filename: String"""
	
	command = 'saveAs("Tiff", "' + os.getcwd() + '\\' + filename
	command = command.replace('\\', '\\\\')
	return command + '");\n'
	

def imageJSaveAsAvi(filename, quality = 90, frameRate = 10):
	"""Generates a save-to-avi command for ImageJ scripts.
	
	The command will save the current stack in a running ImageJ
	application to a jpeg-compressed avi file.
	
	@param filename: The file to save to without .avi extension.
	@type filename: String
	
	@param quality: compression quality 0..100
	@type quality: Integer
	
	@param frameRate: The frame rate in frames per second.
	@type frameRate: Integer"""
	
	assert quality in range(101)
	assert frameRate in range(100)
	
	command = 'run("AVI... ", "compression=JPEG '
	command += 'jpeg=' + repr(quality) + ' '
	command += 'frame=' + repr(frameRate) + ' '
	command += 'save=' + os.getcwd() + '\\' + filename + '.avi'
	command = command.replace('\\', '\\\\')
	command += '");\n'
	return command

def convertTIFsToStack(filenames, outputName):
	"""Reads TIF files and writes one TIF file containing a stack.
	
	This function generates an ImageJ script that opens the given
	filenames, converts them to a stack, and saves the stack under the
	given outputName. The script is then called.
	
	@param filenames: List of filenames without '.tif' ending.
	@type filename: List of Strings
	
	@param outputName: Name of the file that contains the stack. '.tif'
	is added automatically.
	@type outputName: String""" 
	script = ''
	for name in filenames:
		script += imageJopen(name + '.tif')
	script += imageJConvertImagesToStack()
	script += imageJSave(outputName + '.tif')
	imageJRunScript(script)
	
def imageJRunScript(script, macro = False):
	"""Run an ImageJ script.
	
	This function writes the given script to the file 'script.txt' in
	the current directory. If the file already exists, it is
	overwritten. Then, ImageJ is called with a commandline option that
	causes the script to be executed.
	
	@param script: The script commands to run.
	@type script: String
	
	@param macro: Defines, if the script is run in macro or batch mode.
	If macro == True, the ImageJ program will stay open after the macro
	was performed.
	@type macro: Bool"""
	
	if macro:
		mode = '-macro'
	else:
		mode = '-batch'
	
	imageJ = Settings.Theory.imageJpath
	
	s = open('script.txt', 'w')
	s.write(script)
	s.close()
	
	subprocess.call([imageJ, mode, 'script.txt'])

def waveToAvi(wave, filename, quality = 90, frameRate = 10):
	"""Save a 3d Wave to a avi movie.
	
	This function uses L{waveToTIFs} to convert the given Wave to tif
	files in a 'temp' directory. Then ImageJ is used to open these
	files and save them using L{imageJSaveAsAvi}. The tif files and the
	'temp' directory are removed afterwards.
	
	@param wave: The data to save.
	@type wave: L{Wave.Wave}
	
	@param filename: The output filename without .avi extension.
	@type filename: String
	
	@param quality: The compression quality (0..100)
	@type quality: Integer
	
	@param frameRate: The frame rate in frames per second.
	@type frameRate: Integer"""
	waveToTIFs(wave, 'temp')
	os.chdir('temp')
	names = getAllFileNames('.tif')
	script = ''
	script += imageJLoadImageSequence(names[0] + '.tif', len(names))
	script += imageJSaveAsAvi('../' + filename, quality, frameRate)
	script += imageJWriteReadyFile()
	
	imageJRunScript(script)
	
	imageJPoll()
	
	for name in names:
		os.remove(name + '.tif')
	os.remove('script.txt')
	os.remove('ready.tif')
	os.chdir('..')
	os.rmdir('temp')

def tiffDirToAvi(directory, aviFilename, quality = 90, frameRate = 10, \
	deleteDir = False):
	"""Converts a directory with tif files to an avi file."""
	os.chdir(directory)
	names = getAllFileNames('.tif')
	script = ''
	script += imageJLoadImageSequence(names[0] + '.tif', len(names))
	script += imageJSaveAsAvi('../' + aviFilename, quality, frameRate)
	script += imageJWriteReadyFile()
	
	imageJRunScript(script)
	
	imageJPoll()
	
	for name in names:
		os.remove(name + '.tif')
	os.remove('script.txt')
	os.remove('ready.tif')
	os.chdir('..')
	if deleteDir:
		os.rmdir(directory)

def cameraStreamFileToAvi(filename, quality = 90, \
	frameRate = 10, numberOfFrames = -1, deleteTempTiffs = True):
	folderSuffix = '-tifs'
	cameraStreamFileToTiffSequence(filename, numberOfFrames, folderSuffix)
	tiffDirToAvi(filename + folderSuffix, filename, quality, frameRate, \
		deleteDir = deleteTempTiffs)

def allCameraStreamFilesToAvi(folder = '.', quality = 90, \
	frameRate = 10, numberOfFrames = -1, deleteTempTiffs = True):
	files = getAllFileNames('.MicPyMovie', folder)
	for f in files:
		cameraStreamFileToAvi(f, quality, frameRate, numberOfFrames, \
			deleteTempTiffs)