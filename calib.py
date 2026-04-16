import cv2
import numpy as np
import glob
import time as t
import os
# ===============================
# 1. CHECKERBOARD TANIMI
# ===============================

# iç köşe sayısı (satranç tahtası)
CHECKERBOARD = (9,6)

# köşe tespiti için kalite ayarı
criteria = (cv2.TERM_CRITERIA_EPS +
            cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)

print("adım 1")

# ===============================
# 2. GERÇEK DÜNYA NOKTALARI
# ===============================
print("adım 2")

# checkerboard köşelerinin 3D koordinatları
objp = np.zeros((CHECKERBOARD[0] * CHECKERBOARD[1], 3), np.float32)

# X ve Y koordinatlarını oluştur
objp[:,:2] = np.mgrid[0:CHECKERBOARD[0],
                      0:CHECKERBOARD[1]].T.reshape(-1,2)



# ===============================
# 3. NOKTA LİSTELERİ
# ===============================

print("adım 3")


folders = ["fotograflar3", "f5", "f6","fotograflar2", ]

pairs = []

def get_index(path):
    return int(''.join(filter(str.isdigit, os.path.basename(path))))

print("🔍 Fotoğraflar eşleştiriliyor...")

# ===============================
# 4. DOĞRU ÇİFT OLUŞTURMA
# ===============================

for folder in folders:
    left_images = glob.glob(f"{folder}/left*.jpg")

    for left_path in left_images:
        idx = get_index(left_path)
        right_path = f"{folder}/right{idx}.jpg"

        if os.path.exists(right_path):
            pairs.append((left_path, right_path))
        else:
            print(f"❌ EŞLEŞME YOK: {left_path}")

print(f"Toplam eşleşen çift: {len(pairs)}")


valid_pairs = []

for left_path, right_path in pairs:

    imgL = cv2.imread(left_path)
    imgR = cv2.imread(right_path)

    grayL = cv2.cvtColor(imgL, cv2.COLOR_BGR2GRAY)
    grayR = cv2.cvtColor(imgR, cv2.COLOR_BGR2GRAY)

    retL, cornersL = cv2.findChessboardCorners(grayL, CHECKERBOARD, None)
    retR, cornersR = cv2.findChessboardCorners(grayR, CHECKERBOARD, None)

    # 🔥 YANLIŞ ÇİFT TESPİTİ
    if not (retL and retR):
        print(f"❌ KÖŞE BULUNAMADI: {left_path} | {right_path}")
        continue

    # 🔥 EKSTRA FİLTRE (çok önemli)
    # Köşe sayısı farklıysa at
    if len(cornersL) != len(cornersR):
        print(f"❌ NOKTA SAYISI FARKLI: {left_path}")
        continue

    valid_pairs.append((left_path, right_path, cornersL, cornersR))

print(f"✔ Geçerli çift sayısı: {len(valid_pairs)}")

# ===============================
# 5. NOKTALARI DOLDUR
# ===============================

objpoints = []
imgpoints_left = []
imgpoints_right = []

for left_path, right_path, cornersL, cornersR in valid_pairs:

    imgL = cv2.imread(left_path)
    imgR = cv2.imread(right_path)

    grayL = cv2.cvtColor(imgL, cv2.COLOR_BGR2GRAY)
    grayR = cv2.cvtColor(imgR, cv2.COLOR_BGR2GRAY)

    cornersL = cv2.cornerSubPix(
        grayL, cornersL, (11,11), (-1,-1), criteria)

    cornersR = cv2.cornerSubPix(
        grayR, cornersR, (11,11), (-1,-1), criteria)

    objpoints.append(objp.copy())
    imgpoints_left.append(cornersL)
    imgpoints_right.append(cornersR)

print("🎯 Kalibrasyon için hazır veri sayısı:", len(objpoints))

"""

# ===============================
# 4. FOTOĞRAFLARI YÜKLE
# ===============================

objpoints = []
imgpoints_left = []
imgpoints_right = []

images_left = glob.glob("fotograflar3/left*.jpg")
images_right = glob.glob("fotograflar3/right*.jpg")

#images_left.extend(glob.glob("left*.jpg"))
#images_right.extend(glob.glob("right*.jpg"))

images_left.extend(glob.glob("f5/left*.jpg"))
images_right.extend(glob.glob("f5/right*.jpg"))

images_left.extend(glob.glob("f6/left*.jpg"))
images_right.extend(glob.glob("f6/right*.jpg"))

images_left.extend(glob.glob("fotograflar2/left*.jpg"))
images_right.extend(glob.glob("fotograflar2/right*.jpg"))

images_left = sorted(images_left)
images_right = sorted(images_right)

print

'''
for i in range(1,26):
    fName = "left" + str(i) + ".jpg"
    fNameR = "right" + str(i) + ".jpg"
    images_left = np.append(arr=["left1.jpg"], values=glob.glob(fName))
    images_right = np.append(arr=["right1.jpg"],values=glob.glob(fNameR))
    print(i)

print("adım 4", images_left, images_right)
'''

# ===============================
# 5. HER FOTOĞRAFTA KÖŞELERİ BUL
# ===============================


for imgL_path, imgR_path in zip(images_left, images_right):

    imgL = cv2.imread(imgL_path)
    imgR = cv2.imread(imgR_path)


    grayL = cv2.cvtColor(imgL, cv2.COLOR_BGR2GRAY)
    grayR = cv2.cvtColor(imgR, cv2.COLOR_BGR2GRAY)

    print(grayL)

    # checkerboard köşelerini bul
    retL, cornersL = cv2.findChessboardCorners(grayL, CHECKERBOARD, None)
    retR, cornersR = cv2.findChessboardCorners(grayR, CHECKERBOARD, None)

    print(retL, retR)

    # eğer iki kamerada da bulunduysa
    if retL and retR:
        print("iki kosede bulundu")
        objpoints.append(objp.copy())  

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
    print("adım 5")



cv2.destroyAllWindows()

"""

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

calib =f"""
        ===== SONUÇLAR =====
    Rotation Matrix (R):
 {R} 
    Translation Vector (T):
 {T} 
    Essential Matrix:
 {E}
    Fundamental Matrix:
 {F} """

try:
    os.mkdir("kalibrasyonSonuc")
    print("Kalibrasyon sonucu klasoru olustu")
    with open("kalibrasyonSonuc\kalibrasyon.txt", "w") as file:
        file.write(calib)

except FileExistsError:
    print("Hali hazırda dosya var. Eğer gelen input'a yes yazarsan mevcut klasoru silip üstüne yazacak. no dersen kaydetme işlemi gerçekleşmeyecek")
    sit = input("yes/no: ")
    if sit == "yes":
        os.remove("kalibrasyonSonuc/kalibrasyon.txt")
        os.rmdir("kalibrasyonSonuc")
        os.mkdir("kalibrasyonSonuc")
        print("Kalibrasyon sonucu klasoru olustu")
        with open("kalibrasyonSonuc\kalibrasyon.txt", "w") as file:
            file.write(calib)

        


mapLx, mapLy = cv2.initUndistortRectifyMap(
    mtxL, distL, R1, P1, image_size, cv2.CV_32FC1)

mapRx, mapRy = cv2.initUndistortRectifyMap(
    mtxR, distR, R2, P2, image_size, cv2.CV_32FC1)

stereo = cv2.StereoSGBM_create(
    minDisparity=0,
    numDisparities=16*12,
    blockSize=6,   
    P1=8*3*9**2,
    P2=32*3*9**2,
    uniquenessRatio=10,   
    speckleWindowSize=100, 
    speckleRange=16
)

def mouse(event,x,y,flags,param):

    if event == cv2.EVENT_LBUTTONDOWN:

        distance = points_3D[y][x][2]

        print("Mesafe:", distance, "mm")



capL = cv2.VideoCapture(2)
capR = cv2.VideoCapture(1)

while True:

    retL, frameL = capL.read()
    retR, frameR = capR.read()

    rectL = cv2.remap(frameL, mapLx, mapLy, cv2.INTER_LINEAR)
    rectR = cv2.remap(frameR, mapRx, mapRy, cv2.INTER_LINEAR)

    combined = np.hstack((rectL, rectR))

    for i in range(0, combined.shape[0], 30):
        cv2.line(combined, (0, i), (combined.shape[1], i), (0,255,0), 1)

    cv2.imshow("rectified_check", combined)

    grayL = cv2.cvtColor(rectL, cv2.COLOR_BGR2GRAY)
    grayR = cv2.cvtColor(rectR, cv2.COLOR_BGR2GRAY)

    disparity = stereo.compute(grayL, grayR).astype(np.float32) / 16

    disparity = cv2.medianBlur(disparity, 5)

    points_3D = cv2.reprojectImageTo3D(disparity, Q)

    disp_norm = cv2.normalize(disparity, None, 0, 255, cv2.NORM_MINMAX)
    disp_norm = np.uint8(disp_norm)

    cv2.imshow("depth", disp_norm)



    if cv2.waitKey(1) == ord("z"):
        break

capL.release()
capR.release()

cv2.destroyAllWindows()