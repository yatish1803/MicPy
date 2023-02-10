Tutorial Sphinx Documentation
=============================
In this chapter you'll see the main syntax in order to set up a chapter 
in the Sphinx documentation using reStructuredText elements.

First steps
-----------
Subtitles are set with '-' and are required to have the same length 
of the subtitle itself, just like titles.

Lists can be unnumbered like:

 * Item Foo
 * Item Bar

Or automatically numbered:

 #. Item 1
 #. Item 2
 
Creating Subtitle
+++++++++++++++++

Here one can add some...

How a docstring should look like
--------------------------------

A docstring contains all the information about a function, module, class that 
can be found after the definition. Here is an example: ::

	def debyeLength(eps_r, T, I):
		"""This function returns the Debye length in meters.

		Parameters
		----------
		eps_r :	float
			relative permitivity
		T : float
			absolute temperature
		I : float
			ionic strength in mol / m^3
   	        
		Returns
		-------
		out : float
			Debye length in meters
    	
		See Also
		--------
		vanDerWaalsPotential : similar function that calculates another value
		
		Notes
		-----
		Notes about the implementation algorithm (if needed).

		This can have multiple paragraphs.

		You may include some math:

		.. math:: X(e^{j\omega } ) = x(n)e^{ - j\omega n}

		And even use a greek symbol like :math:`\omega` inline.
	
		Examples
		--------
		Convert a list into an array:

		>>> a = [1, 2]
		>>> np.asarray(a)
		array([1, 2])
	
		"""
	
		res = Constants['eps_0'] * eps_r * Constants['k_b'] * T
		res /= 2 * Constants['N_A'] * (Constants['e_charge'] ** 2) * I
		return N.sqrt(res)
	

Additional information
----------------------
Words can have *emphasis in italics* or be **bold** and you can define
code samples with back quotes, like when you talk about a command: ``sudo`` 
gives you super user powers! 

This is a paragraph that contains a link to the `Sphinx Documenation`_.

.. _Sphinx Documenation: http://sphinx-doc.org/index.html

**Here you can find another example that shows the convention for docstrings in NumPy:**

https://github.com/numpy/numpy/blob/master/doc/example.py

Other helpful links:

https://github.com/numpy/numpy/blob/master/doc/HOWTO_DOCUMENT.rst.txt
