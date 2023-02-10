'''
Created on Dec 12, 2014

@author: leo
'''
import MicroscopyPython as M
import numpy as N
import chaco.api as C
import wx
from enable.wx.image import Window

class chacoPlotRGB(wx.Frame):
    def __init__(self, updateRate, timeToDisplay, channels=[0,1,2], pos=(-1,-1), size=(-1,-1), title='TrapStiffness'):
        wx.Frame.__init__(self, parent = M.getShell(), \
            size = size, pos = pos, title = title, style = wx.CAPTION | \
            wx.MINIMIZE_BOX | wx.SYSTEM_MENU | wx.RESIZE_BORDER)
        
        timestep = 1/updateRate
        self.size = timeToDisplay/timestep
        x = N.linspace(0, timestep*(self.size-1), self.size)
        self.dimension = N.size(channels)+1
        i = 1
        self.iterator = 0
                
        self.data = N.empty([self.dimension, self.size])
        self.data[0] = x
        while i<self.dimension:
            y = N.zeros(self.size)
            self.data[i] = y
            i = i+1
        
        """      
        x = N.linspace(-14, 14, 100)
        y = N.sin(x)*x**3
        y2 = y+500
        y3 = y-1000
        """
        plotdata = C.ArrayPlotData(x=self.data[0], y1=self.data[1], y2=self.data[2], y3=self.data[3])
        self.plot=C.Plot(plotdata)

        self.plot.plot(("x", "y1"), type="line", color="red")
        self.plot.plot(("x","y2"), type="line", color="green")
        self.plot.plot(("x", "y3"), type="line", color="blue") 

        sizer = wx.BoxSizer(wx.VERTICAL)
        plotWindow = Window(parent = self, component = self.plot)
        sizer.Add(plotWindow.control, 1, flag = wx.EXPAND)
        self.SetSizer(sizer)  
        self.Show()
        
    def reset(self):
        self.iterator = 0
        i= 1
        while i<self.dimension:
            y = N.zeros(self.size)
            self.data[i] = y
            i = i+1
    
    def getmean(self):
        mean = N.zeros(self.dimension)        
        i = 1
        while i<self.dimension:
            mean[i] = N.mean(self.data[i])
            i = i+1
            
        return mean
    
    def getstd(self):
        std = N.zeros(self.dimension)        
        i = 1
        while i<self.dimension:
            std[i] = N.std(self.data[i])            
            i = i+1        
        return std            
    
    def setDataPoint(self, values):
        i = 1
        while i<self.dimension:
            self.data[i][self.iterator] = values[i-1]
            i = i+1
        if self.iterator == self.size-1:
            self.iterator = 0
        else:
            self.iterator = self.iterator+1
    
    def update(self):
        i = 1
        while i<self.dimension:
            name = 'y'+str(i)
            self.plot.data.set_data(name, self.data[i])
            i = i+1
        #self.plot.data.set_data('y1', self.data[1])
        #self.plot.data.set_data('y2', self.data[2])
        #self.plot.data.set_data('y3', self.data[3])
        #self.Show()
        

        

             

        