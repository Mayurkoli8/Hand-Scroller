import cv2
import time
import numpy as np
try:
    from hand_detector import HandDetector
    from gesture_engine import GestureEngine
    from controller import Controller
    from interface import Interface
except ImportError as e:
    print(f"Error: {e}")
    print("It seems some dependencies are missing or incompatible.")
    print("NOTE: MediaPipe currently supports Python 3.7 to 3.11. If you are on 3.12, please downgrade.")
    input("Press Enter to exit...")
    exit()

def main():
    # Camera Setup
    wCam, hCam = 640, 480
    cap = cv2.VideoCapture(0)
    cap.set(3, wCam)
    cap.set(4, hCam)

    detector = HandDetector(detection_con=0.7, max_hands=1)
    engine = GestureEngine()
    controller = Controller()
    interface = Interface()

    pTime = 0
    mode = "Idle"
    gesture = "None"
    
    print("Starting Gesture Control Interface...")
    print("Press 'Esc' to exit.")

    # State variables
    previous_gesture = "None"

    while True:
        success, img = cap.read()
        if not success:
            break
        
        # Mirror image for natural interaction
        img = cv2.flip(img, 1)

        # 1. Find Hand Landmarks
        img = detector.find_hands(img, draw=True) 
        lm_list, bbox = detector.find_position(img, draw=False)

        # 2. Get Finger Status
        if len(lm_list) != 0:
            fingers = detector.fingers_up(lm_list)
            
            # 3. Determine Gesture
            gesture = engine.determine_gesture(lm_list, fingers)
            
            # 4. Logic & Actions
            
            # Pointing & Clicking
            if gesture == "Pointing":
                mode = "Cursor"
                x1, y1 = lm_list[8][1], lm_list[8][2]
                controller.move_mouse(x1, y1, wCam, hCam)
            
            elif gesture == "Pinch":
                mode = "Click"
                x1, y1 = lm_list[8][1], lm_list[8][2]
                controller.move_mouse(x1, y1, wCam, hCam)
                controller.click() 
            
            # Scrolling Logic (State Transitions)
            elif gesture == "MiddleRingDown":
                mode = "Ready to Scroll"
                if previous_gesture == "Open Palm":
                    # Transition: Open -> Closed = Swipe Down
                    controller.scroll("down")
                    mode = "Scrolled Down"
            
            elif gesture == "Open Palm":
                mode = "Idle"
                if previous_gesture == "MiddleRingDown":
                    # Transition: Closed -> Open = Swipe Up
                    controller.scroll("up")
                    mode = "Scrolled Up"
            
            else:
                mode = "Unknown"

            previous_gesture = gesture

        else:
            gesture = "None"
            mode = "Idle"
            previous_gesture = "None"

        # 5. Frame Rate
        cTime = time.time()
        fps = 1 / (cTime - pTime)
        pTime = cTime
        
        # 6. Draw Interface
        # Pass fingers for debug info
        if 'fingers' in locals():
             img = interface.draw_overlay(img, fps, mode, gesture, fingers)
        else:
             img = interface.draw_overlay(img, fps, mode, gesture)

        # 7. Display
        cv2.imshow("Gesture Interface", img)
        
        # Fail-Safe
        if cv2.waitKey(1) & 0xFF == 27: # Esc key
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
