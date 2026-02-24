from collections import defaultdict
import threading

import cvzone
import cv2
import math
from ultralytics import YOLO
from cvzone.SerialModule import SerialObject

import os

import time

arduino = SerialObject()

on = 1
off = 0

x_left = 90
x_right = 550
offset = 30

allowed_cls = [2,3,5,7]

first_touch = defaultdict(int)
last_touch = defaultdict(int)

wait_down = 0
wait_up = 0
transit = 0
transit_time_start = None
transit_time_end = None
time_till_now = None
current = ["", ""]
Caught_counter = 0

def entire_process(cam, model, down):
    
    global wait_down; global wait_up; global transit
    global first_touch; global last_touch
    global transit_time_start; global transit_time_end; global time_till_now
    global current

    while True:
        success, img = cam.read()
        
        if success:  

            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

            results = model.track(rgb, persist=True, stream=True, tracker="bytetrack.yaml")
            results = list(results)
            
            if transit_time_start != None:
                transit_time_end = time.time()
                time_till_now = transit_time_end - transit_time_start
                print(time_till_now)

                if time_till_now <= 20:
                    if current[0] ==  "Green":
                        arduino.sendData([1])
                    else:
                        arduino.sendData([2])
                else:
                    if current[0] == "Green" and wait_up == 0 and wait_down > 0:
                        transit_time_start = None
                    elif current[1] == "Green" and wait_up > 0 and wait_down == 0:
                        transit_time_start = None
                    else:
                        arduino.sendData([0])
                        current[0] = "Red"
                        current[1] = "Red"

            elif wait_up == 0  and wait_down == 0 and transit == 0:
                arduino.sendData([0])
                current[0] = "Red"
                current[1] = "Red"
 
            elif wait_down > 0 and transit == 0 and (current[0] != "Green" or wait_up == 0):
                arduino.sendData([1])
                current[0] = "Green"
                current[1] = "Red"
                if transit_time_start == None:
                    transit_time_start = time.time()
            
            elif wait_up > 0 and transit == 0 and (current[1] != "Green" or wait_down == 0):
                arduino.sendData([2])
                current[0] = "Red"
                current[1] = "Green"
                if transit_time_start == None:
                    transit_time_start = time.time()
            
            print(current)
            
            if results[0].boxes.id != None:
                
                track_ids = results[0].boxes.id.int().cpu().tolist()
                boxes = results[0].boxes.xyxy.cpu() 
                cls = results[0].boxes.cls.int().cpu().tolist()
                conf = results[0].boxes.conf

                for box, track_id, cls, con in zip(boxes, track_ids, cls, conf):
                    
                    if cls in allowed_cls:
                        
                        conf = math.ceil((con*100))/100
                        if conf > 0.7:
                           
                            x1, y1, x2, y2  = box   
                            
                            cx = int((x1+x2)/2)
                            
                            status = None
                            
                            if down == False:
                                track_id -= 1000
                            
                            track_id = str(track_id)

                            if  cx < (x_right + offset) and cx > (x_right - offset):
                                
                                if track_id in first_touch:
                                    track = first_touch[track_id]
                                    if track != x_right and track_id not in last_touch:
                                        status = status_right(track,down)
                                        last_touch[track_id] = x_right
                                else:
                                    first_touch[track_id] = x_right
                                    track = x_right
                                    status = status_right(track,down)
                            
                            elif cx < (x_left + offset) and cx > (x_left - offset):
                                
                                if track_id in first_touch:
                                    track = first_touch[track_id]
                                    if first_touch[track_id] != x_left and track_id not in last_touch: 
                                        status = status_left(track, down)
                                        last_touch[track_id] = x_left
                                else:
                                    first_touch[track_id] = x_left
                                    track = x_left
                                    status = status_left(track, down)

                            if status != None:
                                y = jumper(status, down)
                                if y == "Caught":
                                    crop = img[int(y1):int(y2),int(x1):int(x2)]
                                    image_save(crop)
                                if down == True:
                                    wait_down, transit = cal(wait_down, transit, status)
                                else: 
                                    wait_up, transit = cal(wait_up, transit, status)
                    
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
            
            print(wait_down, wait_up, transit)
        else:
            cv2.destroyAllWindows()

def image_save(img):
    global Caught_counter

    Caught_counter += 1
    filename = "%s.png" % Caught_counter
    cv2.imwrite(os.path.join(r"./jumper_image", filename), img)

def status_left(history, down = True):
    global transit_time_start
    global transit_time_end
    global time_till_now

    if history == x_right:
        if down == True:
            return "gone"
        else:
            return "transit"
    else:
        if down == True:
            return "waiting"
        else:
            transit_time_start = None
            transit_time_end = None
            time_till_now = None
            return "going"

def status_right(history, down = True):

    global transit_time_start
    global transit_time_end
    global time_till_now


    if history == x_left:
        if down == True:
            return "transit"
        else:
            return "gone"
    else:
        if down == True:
            transit_time_start = None
            transit_time_end = None
            time_till_now = None
            return "going"

        else:
            return "waiting"

def cal(w, t, s):
    
    if s == "transit":
        w -= 1
        t += 1

    elif s == "waiting":
        w += 1

    elif s == "going":
        t -= 1
    
    return w, t

def jumper(s, down = True):
    if down == True:
        if current[0] == "Red" and s == "transit": 
            return "Caught"
    else:
        if current[1] == "Red" and s == "transit": 
             return "Caught"

if __name__ == "__main__":
    model = YOLO("./yolo_weights/yolov8l.pt")
    model2 = YOLO('./yolo_weights/yolov8l.pt')

    # Define the video files for the trackers
    cap_down = cv2.VideoCapture(2)
    cap_down.set(3, 640)
    cap_down.set(4, 480)

    cap_up = cv2.VideoCapture(1)
    cap_up.set(3, 640)
    cap_up.set(4, 480)

    down = True
    up_down = False

    # Create the tracker threads
    tracker_thread1 = threading.Thread(target=entire_process, args=(cap_down, model,down ), daemon=True)
    tracker_thread2 = threading.Thread(target=entire_process, args=(cap_up, model2, up_down), daemon=True)

    # Start the tracker threads
    tracker_thread1.start()
    tracker_thread2.start()

    # Wait for the tracker threads to finish
    tracker_thread1.join()
    tracker_thread2.join()

    # Clean up and close windows
    cv2.destroyAllWindows()