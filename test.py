from PIL import Image
import cv2
from ultralytics import YOLO


model = YOLO("./yolo_weights/yolov8n.pt")

cap = cv2.VideoCapture(0)
cap.set(3, 720)
cap.set(4, 480)

if not cap.isOpened():
    print("Camera not found")
else:
    while True:
        success, img = cap.read()
        if not success:
            print("Unable to read frame from camera")
            break

        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = model(rgb, verbose=False)
        annotated = results[0].plot()

        cv2.line(annotated, (90, 0), (90, 1280), (0, 0, 255), 9)
        cv2.line(annotated, (550, 0), (550, 1280), (0, 0, 255), 9)

        cv2.imshow("Result", annotated)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

cap.release()
cv2.destroyAllWindows()

  
# # creating image object
# img = Image.open("s.png")
  
# # using convert method for img1
# img1 = img.convert("L")
# results = model(img1, show=True)
