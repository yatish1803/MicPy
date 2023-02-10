'''
Created on 15.02.2013

@author: Matze
'''

import numpy as N

def maxCoord(array):
	"""Calculates coordinates of the maximum of a 2d-array.
		same as (array.max(1).argmax(0), array.max(0).argmax(1))
		but faster"""
	flat=array.flatten()
	y=flat.argmax()%array.shape[1]
	x=(flat.argmax()-y)/array.shape[1]
	return x,y

def minCoord(array):
	"""Calculates coordinates of the minimum of a 2d-array.
		same as (array.min(1).argmin(0), array.min(0).argmin(1))
		but faster"""
	flat=array.flatten()
	y=flat.argmin()%array.shape[1]
	x=(flat.argmin()-y)/array.shape[1]
	return x,y


def primeFactor(n):
	"""Calculates the prime factors of n."""
	# Code from http://blog.dhananjaynene.com/2009/01/ \
	#			2009-is-not-a-prime-number-a-python-program-to-compute-factors/
	if n == 1:
		return [1]
	i = 2
	limit = n**0.5
	while i <= limit:
		if n % i == 0:
			ret = primeFactor(n/i)
			ret.append(i)
			return ret
		i += 1

	return [n]
		
def primes(liste):
	"""Calculates all common prime factors of the numbers in liste."""
		
	l = [i for i in liste] # makes a copy of liste.
	
	if min(l) == 1:
		return[]
	j = 2
	p = list(N.zeros(len(l)))
	limit = min(l)
	
	while j <= limit: 
		for i in xrange(len(l)):
			p[i]=l[i]%j
		if p.count(0) == len(l):
			l = [i/j for i in l]
			ret = primes(l)
			ret.append(j)
			return ret
		j += 1
	
	return l[len(l):]		
		
def kgV(liste):
	"""Calculates the smallest common multiple of all numbers in liste."""
	# Algorithm from http://www.mathe-lexikon.at/arithmetik/natuerliche-zahlen/ \
	# 				 teilbarkeit/kleinstes-gemeinsames-vielfaches.html
	
	l = [i for i in liste] # makes a copy of liste.
	l.sort()
	primes = []
	for n in l:
		primes.append(primeFactor(n))
	
	out = l.pop(N.size(l) - 1)
	for i in N.arange(len(l)):
		ref = [j for j in primes[len(primes) - 1]]
		for n in primes[i]:
			if n in ref:
				ref.pop(ref.index(n))
			else:
				out *= n
	return out

def ggT(liste):
	"""Calculates the biggest common divisor"""
		
	liste = primes(liste)
	gg = 1
	for i in liste:
		gg *= i
		
	if gg > 0:
		return gg
	else:
		return [1]