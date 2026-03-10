import cv2 
import tkinter
import os
cam1 = cv2.VideoCapture(1)
cam2 = cv2.VideoCapture(2)
nm = 1

os.mkdir("fotograflar/")

def onClick():
    global nm
    print(nm)
    frame = cam1.read()
    frameR = cam2.read()
    
    nameL = "fotograflar/left" + str(nm) + ".jpg"
    nameR = "fotograflar/right" + str(nm) + ".jpg"

    cv2.imwrite(nameL, frame[1])
    cv2.imwrite(nameR, frameR[1])

    cv2.destroyAllWindows()
   
    nm+=1


    
    


scr = tkinter.Tk()

scr.geometry("500x500+700+200")

btn = tkinter.Button(text="take photo", command=onClick)   

btn.pack()

scr.mainloop()