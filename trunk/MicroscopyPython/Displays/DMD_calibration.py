#import sys
#sys.path.append('C:\\Programming\\eclipse_workspace_robert\\MicPy\\trunk')
from MicroscopyPython import Settings
from MicroscopyPython.wxGlade.WxCore import LogWindow ,MicPyWxApplication

from MicroscopyPython.Cameras.UEyeCamera import UEyeUI3881
#from MicroscopyPython.Devices.LaserCobolt import CoboltRS232
import MicroscopyPython as M
import numpy as np
import scipy.io
from time import sleep
#import pyglet
from pyglet.gl import *
from ctypes import *
#import math, time

logWindow = LogWindow(pos=(2340,445))
logWindow.SetSize((475, 225))# ***** setup scatter cam *****
#uEye = UEyeUI3881(Settings.Cameras.UEyeLabB4, 0.5e-3, region = [3088/2-1024, 3088/2+1024, 2076/2-1024, 2076/2+1024])
uEye = UEyeUI3881(Settings.Cameras.UEyeLabB4, 0.5e-3, region = [3088/2-64, 3088/2+64, 2076/2-64, 2076/2+64])

uEye.open()
uEye.setExpTime(0.02)
   

window = pyglet.window.Window(1920, 1080, "OpenGL")
platform = pyglet.window.get_platform()
display = platform.get_default_display()
screens = display.get_screens()
window.set_fullscreen(fullscreen=True, screen = screens[2])
               
vertexSource = """
#version 130
in vec2 position;
in vec2 texcoord;
out vec2 Texcoord;
void main() {
    Texcoord = texcoord;
    gl_Position = vec4(position, 0.0, 1.0);
}
"""
fragmentSource = """
#version 130
#define PI 3.14159265359
in vec2 Texcoord;
uniform float Frame;
uniform float pos;
uniform float q;
out vec4 outColor;
uniform sampler2D tex;
uniform sampler2D tex1;

vec3 hue(float h){return (.5 + .5 * cos(h * 6.28 + vec3(0, 2.093124, 4.18248)));}

float read(vec2 psi, int bit){
    vec2 rg = texture(tex,vec2((427.5+psi.x*427.)/855.,(427.5+psi.y*427.)/855.)).rg;
    int p = int(rg.r*255)+int(rg.g*65280);
    return float((p&(1<<bit))==(1<<bit));
}

vec2 psi(vec2 uv, int i){
        float t = Frame/60.;
        float stpxy = 11.;
        float posx = mod(pos,stpxy)/stpxy-0.5;
        float posy = floor(pos/stpxy)/stpxy-0.5;
        vec2 os = 2.*vec2(posx,posy);
        float p = 2.*PI*q/3.+0.*texture(tex1,os+vec2(0.475)).r*2.3085;
        vec2 tst = -vec2(length(uv-vec2(1.))<0.05)+vec2(length(uv-vec2(-1.))<0.05);
        return tst*0.+(vec2(length(uv)<0.05)+vec2(cos(p),sin(p))*float(length(uv-os)<0.05))/2.;
        
}

void main() {
    vec2 uv = (Texcoord-vec2(960,540))/1080.;
    vec2 csp = uv+vec2(0,2)/1080.; // top left pixel in center superpixel is 0,0
    float cnt = floor(mod((csp.x+csp.y*4.)*1080.,16.));
    
    vec2 spc = floor((uv*1080.+vec2(2))/4.)/134;
    
    vec2 field = psi(spc,int(Frame));
    //float pattern = read(0.5*field,int(cnt));
    //outColor = vec4(pattern);

    vec3 rgbPattern = vec3(0);
    for(int i = 0; i<8; i++){
        rgbPattern += float(1<<(i))/255.*vec3(read(psi(spc,i),int(cnt)),read(psi(spc,i+8),int(cnt)),read(psi(spc,i+16),int(cnt)));
    }
    outColor = vec4(rgbPattern,1);

    //vec2 tst = vec2(0);
    //for(int b = 0; b<16; b++){
    //    float angle = 2*PI*float(b)/16.;
    //    tst += read(0.5*field,b)*vec2(cos(angle),sin(angle));
    //}
    //outColor = vec4(hue(atan(tst.y,tst.x)/2./PI)*length(tst)*0.2,1);
}
"""


# Vertex Input
## Vertex Array Objects
vao = GLuint()
glGenVertexArrays(1, pointer(vao))
glBindVertexArray(vao)

## Vertex Buffer Object
vbo = GLuint()
glGenBuffers(1, pointer(vbo)) # Generate 1 buffer

##          Position    Color          Texcoords
vertices = [-1.0,  1.0, 1.0, 0.0, 0.0, 0.0, 1080.0, # Top-left
             1.0,  1.0, 0.0, 1.0, 0.0, 1920.0, 1080.0, # Top-right
             1.0, -1.0, 0.0, 0.0, 1.0, 1920.0, 0.0, # Bottom-right
            -1.0, -1.0, 1.0, 1.0, 1.0, 0.0, 0.0]  # Bottom-left

## Convert the verteces array to a GLfloat array, usable by glBufferData
vertices_ctype = (GLfloat * len(vertices))(*vertices)

## Upload data to GPU
glBindBuffer(GL_ARRAY_BUFFER, vbo)
glBufferData(GL_ARRAY_BUFFER, sizeof(vertices_ctype), vertices_ctype, GL_STATIC_DRAW)


# Compile shaders and combining them into a program
## Create and compile the vertex shader
count = len(vertexSource)
src = (c_char_p * count)(*vertexSource)
vertexShader = glCreateShader(GL_VERTEX_SHADER)
glShaderSource(vertexShader, count, cast(pointer(src), POINTER(POINTER(c_char))), None)
glCompileShader(vertexShader)

## Create and compile the fragment shader
count = len(fragmentSource)
src = (c_char_p * count)(*fragmentSource)
fragmentShader = glCreateShader(GL_FRAGMENT_SHADER)
glShaderSource(fragmentShader, count, cast(pointer(src), POINTER(POINTER(c_char))), None)
glCompileShader(fragmentShader)

## Link the vertex and fragment shader into a shader program
shaderProgram = glCreateProgram()
glAttachShader(shaderProgram, vertexShader)
glAttachShader(shaderProgram, fragmentShader)
glBindFragDataLocation(shaderProgram, 0, "outColor")
glLinkProgram(shaderProgram)
glUseProgram(shaderProgram)


# Element array
ebo = GLuint()
glGenBuffers(1, pointer(ebo))

elements = [0, 1, 2,
            0, 3, 2]
elements_ctype = (GLuint * len(elements))(*elements)

glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ebo)
glBufferData(GL_ELEMENT_ARRAY_BUFFER, sizeof(elements_ctype), elements_ctype, GL_STATIC_DRAW)

# Making the link between vertex data and attributes
posAttrib = glGetAttribLocation(shaderProgram, "position")
glEnableVertexAttribArray(posAttrib)
glVertexAttribPointer(posAttrib, 2, GL_FLOAT, GL_FALSE, 7 * sizeof(GLfloat), 0)

texAttrib = glGetAttribLocation(shaderProgram, "texcoord")
glEnableVertexAttribArray(texAttrib)
glVertexAttribPointer(texAttrib, 2, GL_FLOAT, GL_FALSE, 7 * sizeof(GLfloat), 5 * sizeof(GLfloat))


# Load texture
textures = [0] * 2
textures_ctype = (GLuint * len(textures))(*textures)
glGenTextures(2, textures_ctype)

glActiveTexture(GL_TEXTURE0)
glBindTexture(GL_TEXTURE_2D, textures_ctype[0])

image = pyglet.image.load("Y:\Yatish\Stuff from others\From Robert\My PhaseCal\rgLUT.png")
width, height = image.width, image.height
image = image.get_data('RGBA', width * 4)
glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, image)

glUniform1i(glGetUniformLocation(shaderProgram, "tex"), 0)

glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)

glActiveTexture(GL_TEXTURE1)
glBindTexture(GL_TEXTURE_2D, textures_ctype[1])

image = pyglet.image.load("Y:\Yatish\Stuff from others\From Robert\My PhaseCal\phase.png")
width, height = image.width, image.height
image = image.get_data('RGBA', width * 4)
glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, image)

glUniform1i(glGetUniformLocation(shaderProgram, "tex1"), 1)

glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)




@window.event
def on_draw():
    q = 0
    pos = 0
    s = 11*11*3
    tst = np.zeros(shape=(128,128,s))
    while not window.has_exit:
        #pyglet.clock.tick()
        window.dispatch_events()
        glUseProgram(shaderProgram)
        location = glGetUniformLocation(shaderProgram, "q")
        glUniform1f(location, float(q))
        location = glGetUniformLocation(shaderProgram, "pos")
        glUniform1f(location, float(pos))        
        glClearColor(0.0, 0.0, 0.0, 1.0)
        glClear(GL_COLOR_BUFFER_BIT)
        glDrawElements(GL_TRIANGLES, 6, GL_UNSIGNED_INT, 0)
        #pyglet.image.get_buffer_manager().get_color_buffer().save('screenshot.png')
        glUseProgram(0)
        window.flip()
        sleep(0.1)
    
        uEye.acquireFrame()
        uEye.waitForAcquisition()
        a = uEye.getData()
        i = pos*3+q
        if i<s:
            tst[:,:,i] = np.asarray(a)
        else:
            scipy.io.savemat('Y:\Yatish\Stuff from others\From Robert\My PhaseCal\tst1.mat', mdict={'phasesa': np.asarray(tst)})
            window.close()
        q=(q+1)%3
        if(q==0):
            print(pos)
            pos+=1
        #print 'FPS is %f' % pyglet.clock.get_fps()'''

        

@window.event
def on_key_press(symbol, modifiers):
    pass

@window.event
def on_key_release(symbol, modifiers):
    pass

def update(dt):
    pass
pyglet.clock.schedule(update)


pyglet.app.run()
