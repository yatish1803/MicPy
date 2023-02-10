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
    def __init__(self, timeToDisplay, channels=[0,1,2], scaling = 10**6, updateRate = 10, pos=(-1,-1), size=(400,400), title='TrapStiffness', ytitle='missing', xtitle='missing'):
        wx.Frame.__init__(self, parent = M.getShell(), \
            size = size, pos = pos, title = title, style = wx.CAPTION | \
            wx.MINIMIZE_BOX | wx.SYSTEM_MENU | wx.RESIZE_BORDER)
        
        self.decrementor = 5
        
        self.lastTrueValue = N.array([20., 20., 20.])
        
        self.scaling = scaling
        
        timestep = 1/float(updateRate)
        #timestep2 = timestep/self.decrementor
        self.size = int(timeToDisplay/timestep+1)
        self.size2 = int(self.size/self.decrementor+1)
        self.x = N.linspace(0, timeToDisplay, self.size)
        sx = N.linspace(0, timeToDisplay, self.size2)
        self.dimension = N.size(channels)
        if self.dimension>3:
            return
        self.iterator = 0
        #self.stdexec = [False, False, False]
        #self.oldmean = [0, 0, 0]
                
        self.data = N.empty([self.dimension, self.size])
        self.data2 = N.empty([self.dimension, self.size2])
        zeros = N.zeros(self.size2-1)
        self.data3 = N.empty([self.dimension+1, 1])
        #zeros[self.size2-1]=0.0
        #self.data[:] = N.NAN
        #self.data2[:] = N.nan
        i = 0
        y = N.zeros(self.size)
        y2 = N.zeros(self.size2)
        while i<self.dimension:
            self.data[i] = y
            self.data2[i] = y2
            self.data3[i] = [0.0]
            i = i+1
        self.data3[3] = [0.0]
        plotdata = C.ArrayPlotData(x1=self.x, y0=self.data[0], y1=self.data[1], y2=self.data[2], \
                                   x2=sx, meany0=self.data2[0], meany1=self.data2[1], meany2=self.data2[2], \
                                  zero=zeros, bigy0 = self.data3[0], bigy1 =self.data3[1], bigy2 = self.data3[2],\
                                  x3 = self.data3[3] )
        
        self.plot=C.Plot(plotdata)
        x_axis = C.PlotAxis(orientation = 'bottom', title=xtitle, mapper = self.plot.x_mapper)
        self.plot.underlays.append(x_axis)
        y_axis = C.PlotAxis(orientation = 'left', title=ytitle, mapper = self.plot.y_mapper)
        self.plot.underlays.append(y_axis)
        colors = ["red", "green", "blue"]
        i=0
        while i<self.dimension:
            self.plot.plot(("x1", "y"+str(i)), type="scatter", color=colors[i], marker = "cross", marker_size=4)
            self.plot.plot(("x2", "meany"+str(i)), type="line", color=colors[i], line_width =1.5)
            self.plot.plot(('x3', 'bigy'+str(i)), type='scatter', color=colors[i], marker = 'circle', marker_size=5)
            i = i+1
        self.plot.plot(("x2", "zero"), type="scatter", color="grey", marker_size=0, y_title = "test") 
        sizer = wx.BoxSizer(wx.VERTICAL)
        plotWindow = Window(parent = self, component = self.plot)
        sizer.Add(plotWindow.control, 1, flag = wx.EXPAND)
        self.SetSizer(sizer)  
        self.Show()
        
    def reInit(self, updateRate, timeToDisplay):
        timestep = 1/float(updateRate)
        self.size = int(timeToDisplay/timestep+1)
        self.size2 = int(self.size/self.decrementor+1)
        self.data = N.empty([self.dimension, self.size])
        self.data2 = N.empty([self.dimension, self.size2])
        self.reset()
        
    def reset(self):
        self.iterator = 0
        i= 0
        self.data3 = N.empty([self.dimension+1, 1])
        y = N.zeros(self.size)
        y2 = N.zeros(self.size2)
        while i<self.dimension:
            self.data[i] = y
            self.data2[i] = y2
            i = i+1
        #self.stdexec=[False, False, False]
        self.update()
    
    def getmean(self):
        mean = N.zeros(self.dimension)        
        i = 0
        while i<self.dimension:
            mean[i] = N.mean(self.data[i])
            i = i+1            
        return mean
    
    def getstd(self):
        std = N.zeros(self.dimension)        
        i = 0
        while i<self.dimension:
            std[i] = N.std(self.data[i])            
            i = i+1        
        return std            
    
    def setDataPoint(self, values):
        i = 0
        self.data3[3] = [self.x[self.iterator]]
        while i<self.dimension:
            self.data[i][self.iterator] = values[i]
            self.data3[i] = [values[i]*self.scaling] 
            if self.iterator==0:
                self.data2[i][self.iterator] = values[i]
            elif (self.iterator)%self.decrementor == 0:
                    self.data2[i][(self.iterator)/self.decrementor] = self.smean(i)
                    #self.data2[i][self.iterator] = values[i]
                    #self.stdexec[i]=True
            i = i+1   
        if self.iterator == self.size-1:
            self.iterator = 0
            #self.stdexec=[False, False, False]
        else:
            self.iterator = self.iterator+1
            
    def smean(self, index):
        mean = N.zeros(self.decrementor)
        i = 0
        while i<self.decrementor:
            mean[i]=self.data[index][self.iterator-i]
            i = i+1
            
        result = N.mean(mean)
        self.lastTrueValue[index] = result       
        return result
    
    def update(self):
        i = 0
        while i<self.dimension:
            name = 'y'+str(i)
            data = self.data[i]*self.scaling
            self.plot.data.set_data(name, data)
            name = 'meany'+str(i)
            data2 = self.data2[i]*self.scaling            
            self.plot.data.set_data(name, data2)
            name = 'bigy'+str(i)
            data3 = self.data3[i]         
            self.plot.data.set_data(name, data3)          
            i = i+1
        self.plot.data.set_data('x3', self.data3[3])
        
    def lastTrueValues(self):
        result = self.lastTrueValue
        return result
    
    def setTrueValues(self, values):
        self.lastTrueValue = values

             

        