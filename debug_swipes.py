import cv2
import time
from hand_detector import HandDetector
from gesture_engine import GestureEngine

def main():
    cap = cv2.VideoCapture(0)
    detector = HandDetector(detection_con=0.7, max_hands=1)
    engine = GestureEngine()
    
    print("Swipe Debugger Started. Perform swipes to see metrics.")
    print("Press 'Esc' to exit.")
    
    while True:
        success, img = cap.read()
        if not success:
            break
            
        img = cv2.flip(img, 1)
        img = detector.find_hands(img, draw=True)
        lm_list, bbox = detector.find_position(img, draw=False)
        
        if len(lm_list) != 0:
            # Manually check history for debug printing
            cx, cy = lm_list[0][1], lm_list[0][2]
            engine.history.append((cx, cy, time.time()))
            if len(engine.history) > engine.history_length:
                engine.history.pop(0)
                
            if len(engine.history) >= 5:
                start_x, start_y, start_t = engine.history[0]
                end_x, end_y, end_t = engine.history[-1]
                
                dx = end_x - start_x
                dy = end_y - start_y
                dt = end_t - start_t
                
                velocity_x = dx / dt if dt > 0 else 0
                velocity_y = dy / dt if dt > 0 else 0
                
                # Only print if there is some movement
                if abs(dx) > 20 or abs(dy) > 20:
                    print(f"dx: {dx:.1f}, dy: {dy:.1f}, vx: {velocity_x:.1f}, vy: {velocity_y:.1f}")
                    
            gesture = engine.detect_dynamic_gesture(lm_list)
            if gesture:
                print(f"DETECTED: {gesture}")
                cv2.putText(img, gesture, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)

        cv2.imshow("Swipe Debugger", img)
        if cv2.waitKey(1) & 0xFF == 27:
            break
            
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
