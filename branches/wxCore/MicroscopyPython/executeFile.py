#!/usr/bin/python

# This file is a stand-alone python application. It is not imported by
# MicroscopyPython. It can be used by a source code editor to execute
# python scripts (.pys). This file will send the file name to a
# socket. The MicroscopyPython-program listens on this socket and
# executes the script with the passed filename.
import socket as S
import sys

def sendSocket(msg, port):
	"""Send a message to a port.
	
	This function will send the string in msg to port of the
	loopback device 127.0.0.1. This function can be used for
	inter process communication (IPC)."""
	
	maxLen = 256
	assert len(msg) <= maxLen
	# fill up with blanks:
	msg = msg.ljust(maxLen)	
	
	sock = S.socket(S.AF_INET, S.SOCK_STREAM)
	sock.connect(('127.0.0.1', port))
	
	totalsent = 0
	while totalsent < maxLen:
		# try to send complete message:
		sent = sock.send(msg[totalsent:])
		if sent == 0:
			raise RuntimeError, \
				"socket connection broken"
		totalsent += sent


path = sys.argv[1]
path = path.replace('\\', '/')

sendSocket('exe:' + path, 25137)
