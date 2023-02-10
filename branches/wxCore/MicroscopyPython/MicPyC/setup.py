from distutils.core import setup, Extension

module1 = Extension('MicPyC', sources = ['MicPyCmodule.c'])

setup (name = 'MicPyC',
	version = '1.0',
	description = 'C extension for MicroscopyPython',
	ext_modules = [module1])