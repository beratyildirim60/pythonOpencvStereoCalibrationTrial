import cv2
import numpy as np
import glob

# ===============================
# 1. CHECKERBOARD TANIMI
# ===============================

# iç köşe sayısı (satranç tahtası)
CHECKERBOARD = (10,9)

# köşe tespiti için kalite ayarı
criteria = (cv2.TERM_CRITERIA_EPS +
            cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)


# ===============================
# 2. GERÇEK DÜNYA NOKTALARI
# ===============================

# checkerboard köşelerinin 3D koordinatları
objp = np.zeros((CHECKERBOARD[0] * CHECKERBOARD[1], 3), np.float32)

# X ve Y koordinatlarını oluştur
objp[:,:2] = np.mgrid[0:CHECKERBOARD[0],
                      0:CHECKERBOARD[1]].T.reshape(-1,2)


# ===============================
# 3. NOKTA LİSTELERİ
# ===============================

objpoints = []       # gerçek dünya noktaları
imgpoints_left = []  # sol kamera köşeleri
imgpoints_right = [] # sağ kamera köşeleri


# ===============================
# 4. FOTOĞRAFLARI YÜKLE
# ===============================

images_left = sorted(glob.glob('left/*.jpg'))
images_right = sorted(glob.glob('right/*.jpg'))


# ===============================
# 5. HER FOTOĞRAFTA KÖŞELERİ BUL
# ===============================

for imgL_path, imgR_path in zip(images_left, images_right):

    imgL = cv2.imread(imgL_path)
    imgR = cv2.imread(imgR_path)

    grayL = cv2.cvtColor(imgL, cv2.COLOR_BGR2GRAY)
    grayR = cv2.cvtColor(imgR, cv2.COLOR_BGR2GRAY)

    # checkerboard köşelerini bul
    retL, cornersL = cv2.findChessboardCorners(grayL, CHECKERBOARD, None)
    retR, cornersR = cv2.findChessboardCorners(grayR, CHECKERBOARD, None)

    # eğer iki kamerada da bulunduysa
    if retL and retR:

        objpoints.append(objp)

        # köşeleri daha hassas hesapla
        cornersL = cv2.cornerSubPix(
            grayL, cornersL, (11,11), (-1,-1), criteria)

        cornersR = cv2.cornerSubPix(
            grayR, cornersR, (11,11), (-1,-1), criteria)

        imgpoints_left.append(cornersL)
        imgpoints_right.append(cornersR)

        # köşeleri ekranda göster
        cv2.drawChessboardCorners(imgL, CHECKERBOARD, cornersL, retL)
        cv2.drawChessboardCorners(imgR, CHECKERBOARD, cornersR, retR)

        cv2.imshow("Left", imgL)
        cv2.imshow("Right", imgR)

        cv2.waitKey(500)

cv2.destroyAllWindows()


# ===============================
# 6. TEK KAMERA KALİBRASYONU
# ===============================

print("Sol kamera kalibre ediliyor...")

retL, mtxL, distL, rvecsL, tvecsL = cv2.calibrateCamera(
    objpoints,
    imgpoints_left,
    grayL.shape[::-1],
    None,
    None
)

print("Sağ kamera kalibre ediliyor...")

retR, mtxR, distR, rvecsR, tvecsR = cv2.calibrateCamera(
    objpoints,
    imgpoints_right,
    grayR.shape[::-1],
    None,
    None
)


# ===============================
# 7. STEREO KALİBRASYON
# ===============================

print("Stereo kalibrasyon yapılıyor...")

flags = cv2.CALIB_FIX_INTRINSIC

criteria_stereo = (cv2.TERM_CRITERIA_MAX_ITER +
                   cv2.TERM_CRITERIA_EPS,
                   30, 1e-6)

retStereo, _, _, _, _, R, T, E, F = cv2.stereoCalibrate(
    objpoints,
    imgpoints_left,
    imgpoints_right,
    mtxL,
    distL,
    mtxR,
    distR,
    grayL.shape[::-1],
    criteria=criteria_stereo,
    flags=flags
)

image_size = grayL.shape[::-1]

R1, R2, P1, P2, Q, roi1, roi2 = cv2.stereoRectify(
    mtxL,
    distL,
    mtxR,
    distR,
    image_size,
    R,
    T
)

# ===============================
# 8. SONUÇLAR
# ===============================

print("\n===== SONUÇLAR =====")

print("\nRotation Matrix (R):")
print(R)

print("\nTranslation Vector (T):")
print(T)

print("\nEssential Matrix:")
print(E)

print("\nFundamental Matrix:")
print(F)




mapLx, mapLy = cv2.initUndistortRectifyMap(
    mtxL, distL, R1, P1, image_size, cv2.CV_32FC1)

mapRx, mapRy = cv2.initUndistortRectifyMap(
    mtxR, distR, R2, P2, image_size, cv2.CV_32FC1)

stereo = cv2.StereoSGBM_create(
    minDisparity=0,
    numDisparities=16*6,
    blockSize=7
)

rectL = cv2.remap(imgL, mapLx, mapLy, cv2.INTER_LINEAR)
rectR = cv2.remap(imgR, mapRx, mapRy, cv2.INTER_LINEAR)

grayL = cv2.cvtColor(rectL, cv2.COLOR_BGR2GRAY)
grayR = cv2.cvtColor(rectR, cv2.COLOR_BGR2GRAY)

disparity = stereo.compute(grayL, grayR).astype(np.float32) / 16

points_3D = cv2.reprojectImageTo3D(disparity, Q)






def mouse(event,x,y,flags,param):

    if event == cv2.EVENT_LBUTTONDOWN:

        distance = points_3D[y][x][2]

        print("Mesafe:", distance, "mm")

cv2.setMouseCallback("frame", mouse)


'''capL = cv2.VideoCapture(0)
capR = cv2.VideoCapture(1)

while True:

    retL, frameL = capL.read()
    retR, frameR = capR.read()

    rectL = cv2.remap(frameL, mapLx, mapLy, cv2.INTER_LINEAR)
    rectR = cv2.remap(frameR, mapRx, mapRy, cv2.INTER_LINEAR)

    grayL = cv2.cvtColor(rectL, cv2.COLOR_BGR2GRAY)
    grayR = cv2.cvtColor(rectR, cv2.COLOR_BGR2GRAY)

    disparity = stereo.compute(grayL, grayR).astype(np.float32) / 16

    points_3D = cv2.reprojectImageTo3D(disparity, Q)

    cv2.imshow("depth", disparity)

    if cv2.waitKey(1) == ord("q"):
        break

capL.release()
capR.release()
cv2.destroyAllWindows()'''