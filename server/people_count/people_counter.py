# import cv2
# import numpy as np
# from collections import defaultdict, deque
# from .models.yolo import PeopleDetector

# class PeopleCounter:
#     def __init__(self):
#         self.entered_count = 0
#         self.exited_count = 0
#         self.current_people = 0
#         self.detector = PeopleDetector()
        
#         # Zone-based tracking - Simpler approach
#         self.tracked_persons = {}
#         self.next_id = 0
        
#         # Define zones (only entry zone)
#         self.entry_zone_top = 100    # Top 100 pixels - Entry zone
#         self.middle_zone = 240       # Middle line
        
#     def process_frame(self, frame):
#         """Process single frame for people detection and counting"""
#         try:
#             # Detect people
#             boxes, confidences = self.detector.detect_people(frame)
            
#             # Track people and update counts using zone-based method
#             tracked_frame, current_count = self.zone_based_counting(frame, boxes)
            
#             self.current_people = current_count
            
#             return tracked_frame, current_count
#         except Exception as e:
#             print(f"Error in process_frame: {e}")
#             return frame, 0
    
#     def zone_based_counting(self, frame, boxes):
#         """Simple zone-based people counting"""
#         height, width = frame.shape[:2]
#         current_count = 0
        
#         for i, box in enumerate(boxes):
#             if len(box) >= 4:
#                 x, y, w, h = box
#                 current_count += 1
                
#                 # Calculate center point
#                 center_x = x + w // 2
#                 center_y = y + h // 2
                
#                 # Draw bounding box with different colors based on position
#                 if center_y < self.middle_zone:
#                     color = (0, 255, 0)  # Green for top zone (potential entry)
#                     status = "TOP ZONE"
#                 else:
#                     color = (0, 165, 255)  # Orange for bottom zone
#                     status = "BOTTOM ZONE"
                
#                 # Draw bounding box
#                 cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
#                 cv2.putText(frame, f'Person {i+1}', (x, y - 10), 
#                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                
#                 # Draw center point and line to show movement
#                 cv2.circle(frame, (center_x, center_y), 5, (255, 255, 255), -1)
#                 cv2.line(frame, (center_x, center_y), (center_x, self.middle_zone), color, 1)
                
#                 # Simple counting logic
#                 self.simple_movement_counting(center_x, center_y, i)
        
#         # Draw zones instead of lines
#         self.draw_zones(frame, height, width)
        
#         # Display counts on frame
#         self.display_counts(frame)
        
#         return frame, current_count
    
#     def simple_movement_counting(self, center_x, center_y, person_id):
#         """Very simple counting logic - only entry counting"""
#         # Track person's previous position
#         if person_id not in self.tracked_persons:
#             self.tracked_persons[person_id] = center_y
#             return
        
#         previous_y = self.tracked_persons[person_id]
#         self.tracked_persons[person_id] = center_y
        
#         # Movement threshold to avoid false counts
#         movement_threshold = 50
        
#         # If person moved significantly upward (entering)
#         if previous_y - center_y > movement_threshold and center_y < self.middle_zone:
#             self.entered_count += 1
#             print(f"🚶 IN detected! Total: {self.entered_count}")
    
#     def draw_zones(self, frame, height, width):
#         """Draw visual zones for better understanding - only entry zone"""
#         # Draw middle separation line
#         cv2.line(frame, (0, self.middle_zone), (width, self.middle_zone), 
#                 (255, 255, 255), 2)
        
#         # Draw entry zone (top)
#         cv2.rectangle(frame, (0, 0), (width, self.entry_zone_top), 
#                      (0, 255, 0), 1)  # Green border
#         cv2.putText(frame, 'ENTRY ZONE', (10, 30), 
#                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
#         # Draw middle zone label
#         cv2.putText(frame, 'MIDDLE', (width - 100, self.middle_zone - 10), 
#                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
#     def display_counts(self, frame):
#         """Display counts on the video frame"""
#         cv2.putText(frame, f'IN: {self.entered_count}', (10, 60), 
#                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
#         cv2.putText(frame, f'OUT: {self.exited_count}', (10, 100), 
#                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
#         cv2.putText(frame, f'INSIDE: {self.current_people}', (10, 140), 
#                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
#     def get_counts(self):
#         """Get current counting statistics"""
#         current_inside = max(0, self.entered_count - self.exited_count)
#         return {
#             "entered": self.entered_count,
#             "exited": self.exited_count,
#             "current_inside": current_inside,
#             "total_count": self.entered_count + self.exited_count
#         }
    
#     def reset_counts(self):
#         """Reset all counts"""
#         self.entered_count = 0
#         self.exited_count = 0
#         self.current_people = 0
#         self.tracked_persons.clear()