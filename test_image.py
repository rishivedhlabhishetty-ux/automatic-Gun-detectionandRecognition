import numpy as np
import cv2
import datetime

# Load the cascade classifier
gun_cascade = cv2.CascadeClassifier('cascadef2.xml')

# Load the test image
image_path = 'Training_Object.jpg'
img = cv2.imread(image_path)

if img is None:
    print(f"Error: Could not load image from {image_path}")
    exit(1)

print(f"Image loaded successfully. Shape: {img.shape}")

# Detect guns in the image
guns = gun_cascade.detectMultiScale(img, 1.15, 5)

print(f"\nNumber of guns detected: {len(guns)}")

if len(guns) > 0:
    print("✓ GUN DETECTED!")
    print(f"Detection coordinates: {guns}")
    
    # Draw rectangles around detected guns
    for i, (x, y, w, h) in enumerate(guns):
        cv2.rectangle(img, (x, y), (x+w, y+h), (0, 0, 255), 2)
        cv2.putText(img, f"Weapon {i+1}", (x+15, y-5), 
                    cv2.FONT_HERSHEY_COMPLEX_SMALL, 1, (20, 20, 255), 2)
    
    # Add timestamp
    cv2.putText(img, datetime.datetime.now().strftime("%A %d %B %Y %I:%M:%S%p"),
                (10, img.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
    
    # Save the result
    output_path = 'detection_result.jpg'
    cv2.imwrite(output_path, img)
    print(f"\nResult saved to: {output_path}")
    
    # Display the result
    cv2.imshow("Gun Detection Result", img)
    print("\nPress any key to close the window...")
    cv2.waitKey(0)
    cv2.destroyAllWindows()
else:
    print("✗ No gun detected in the image")
    cv2.imshow("Original Image", img)
    print("\nPress any key to close the window...")
    cv2.waitKey(0)
    cv2.destroyAllWindows()
