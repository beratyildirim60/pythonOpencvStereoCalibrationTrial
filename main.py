import cv2

cam = cv2.VideoCapture(1)

while True:
    frame = cam.read()
    cv2.imshow("Left", frame[1])

    if cv2.waitKey(1) & 0XFF == ord('q'):
        break


cam.release()
cv2.destroyAllWindows()