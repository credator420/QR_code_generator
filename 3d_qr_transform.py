import cv2
import numpy as np

# A dummy callback function required by OpenCV trackbars
def on_trackbar(val):
    pass

# 1. Load the image
img_path = 'temp_qr.png' # <-- Change this if your file is named differently
img = cv2.imread(img_path)

if img is None:
    print(f"Error: Could not load image. Make sure '{img_path}' is in the same folder.")
    exit()

# Resize large phone photos so they fit on your screen
h, w = img.shape[:2]
scale = 800 / max(h, w)
img = cv2.resize(img, (int(w * scale), int(h * scale)))
h, w = img.shape[:2]

# 2. Set up the interactive window
window_name = 'Cylindrical Unwarp (Press Q to quit)'
cv2.namedWindow(window_name)

# Create sliders to adjust the math in real-time
# Arguments: Name, Window, Default Value, Max Value, Callback
cv2.createTrackbar('Radius (f)', window_name, 400, 2000, on_trackbar)
cv2.createTrackbar('Center X', window_name, w // 2, w, on_trackbar)
cv2.createTrackbar('Center Y', window_name, h // 2, h, on_trackbar)

# 3. Create the destination coordinate grid (u, v)
u, v = np.meshgrid(np.arange(w), np.arange(h))

print("Window opened! Adjust the sliders to unwarp the QR code.")
print("Focus on making the three corner squares of the QR code perfectly square.")
print("Press 'q' when you are done to save and exit.")

# 4. The real-time processing loop
while True:
    # Read the current values from the sliders
    f = cv2.getTrackbarPos('Radius (f)', window_name)
    cx = cv2.getTrackbarPos('Center X', window_name)
    cy = cv2.getTrackbarPos('Center Y', window_name)
    
    # Prevent math errors if the radius slider hits 0
    if f == 0:
        f = 1

    # Apply the mathematical projections
    theta = (u - cx) / f
    map_x = f * np.tan(theta) + cx
    map_y = (v - cy) / np.cos(theta) + cy

    # Convert mapping arrays to float32 (OpenCV requirement)
    map_x = map_x.astype(np.float32)
    map_y = map_y.astype(np.float32)

    # Execute the pixel remapping
    unwarped = cv2.remap(img, map_x, map_y, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)

    # Display the result
    cv2.imshow(window_name, unwarped)

    # Wait 1ms and check if 'q' was pressed
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        # Save the flattened image to your folder
        cv2.imwrite('unwarped_qr.jpg', unwarped)
        print("Saved final result as 'unwarped_qr.jpg'")
        break

# Clean up and close
cv2.destroyAllWindows()