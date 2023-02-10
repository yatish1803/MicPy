import wx

from MicroscopyPython import Utilities

def setupTodoItemsListCtrl(listCtrl):
	listCtrl._imageList = wx.ImageList(16, 16)
	listCtrl.uncheckImage = \
		listCtrl._imageList.Add(Utilities.getUncheckBitmap())
	listCtrl.checkImage = \
		listCtrl._imageList.Add(Utilities.getCheckBitmap())
	listCtrl.SetImageList(listCtrl._imageList, wx.IMAGE_LIST_SMALL)

