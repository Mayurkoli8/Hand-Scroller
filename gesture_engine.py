import time
import math

class GestureEngine:
    """
    Analyzes hand landmarks to detect gestures.
    """
    def __init__(self):
        self.tip_ids = [4, 8, 12, 16, 20]
        self.history = [] # For dynamic gestures
        self.history_length = 10

    def determine_gesture(self, lm_list, fingers):
        """
        Determines the current gesture based on finger states and landmarks.
        """
        if not lm_list:
            return "None"

        # Count fingers up
        count = fingers.count(1)

        # 1. Open Palm (All fingers up, or at least 4)
        if count >= 4:
            return "Open Palm"

        # 2. Pointing (Index UP, others DOWN)
        if fingers[1] == 1 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 0:
            # Check for Pinch (Click) within Pointing
            x1, y1 = lm_list[4][1], lm_list[4][2]
            x2, y2 = lm_list[8][1], lm_list[8][2]
            length = math.hypot(x2 - x1, y2 - y1)
            
            # Pinch Threshold
            if length < 60: 
                return "Pinch"
            return "Pointing"

        # 3. Middle & Ring Closed (Scroll Trigger)
        # Key differentiator: Pinky is UP.
        if fingers[1] == 1 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 1:
             return "MiddleRingDown"
        
        return "Unknown"

    def detect_dynamic_gesture(self, lm_list):
        """
        Detects swipes based on history of hand position (wrist or center).
        """
        if not lm_list:
            return None

        # Track wrist position (landmark 0) or center of palm (approx 9)
        cx, cy = lm_list[0][1], lm_list[0][2]
        self.history.append((cx, cy, time.time()))

        if len(self.history) > self.history_length:
            self.history.pop(0)

        # Simple swipe detection: check movement over last N frames
        if len(self.history) >= 5:
            start_x, start_y, start_t = self.history[0]
            end_x, end_y, end_t = self.history[-1]
            
            dx = end_x - start_x
            dy = end_y - start_y
            dt = end_t - start_t

            velocity_x = dx / dt if dt > 0 else 0
            velocity_y = dy / dt if dt > 0 else 0

            # Relaxed thresholds
            # Use ratio to determine directionality instead of strict absolute limits
            # Horizontal: dx should be significantly larger than dy (e.g. 1.5x)
            # Vertical: dy should be significantly larger than dx
            
            min_dist = 30 # Reduced from 50
            min_velocity = 200 # Reduced from 300
            ratio_threshold = 1.5 # Reduced from 2.0
            
            if abs(dx) > min_dist and abs(dx) > ratio_threshold * abs(dy): # Predominantly horizontal
                if velocity_x > min_velocity:
                    return "Swipe Right"
                elif velocity_x < -min_velocity:
                    return "Swipe Left"
            
            elif abs(dy) > min_dist and abs(dy) > ratio_threshold * abs(dx): # Predominantly vertical
                if velocity_y > min_velocity:
                    return "Swipe Down"
                elif velocity_y < -min_velocity:
                    return "Swipe Up"
        
        return None
