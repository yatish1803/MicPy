import matplotlib.pyplot as plt
import numpy as N
from External import fitEllipse
from PIL import Image, ImageFilter
from scipy import ndimage


frame = plt.imread('D:\\Yatish\\test1.tif')
#frame = Image.open('D:\\Yatish\\test1.tif')
#blurFrame = frame.filter(ImageFilter.GaussianBlur(5))

#plt.figure()
#plt.imshow(frame)
#plt.show()

frameMask = frame > 0.3 * N.max(frame)
#frameMask = ndimage.sobel(ndimage.binary_fill_holes(frameMask))
ptList = N.where(frameMask != 0)

[z, a, b, alpha] = fitEllipse.fitellipse(ptList, 'linear')

X,Y = fitEllipse.calcEllipse(z,a,b,alpha,Nb=50)

plt.figure()
plt.imshow(frameMask)
plt.plot(Y,X, 'w')
plt.plot(X,Y, 'wo-')
plt.xlim(0,frame.shape[0])
plt.ylim(0,frame.shape[1])
plt.title('$\delta z = $' + str("%0.2f" %z[0])+ ', ' + str("%0.2f" %z[1]))
plt.show()