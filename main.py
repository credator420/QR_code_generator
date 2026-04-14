import customtkinter as ctk
import qrcode
import os
from PIL import Image, ImageDraw, ImageFont

class QRGeneratorApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("QR GENERATORRR")
        self.geometry("400x650") # Increased height to fit the QR code
        ctk.set_appearance_mode("dark")

        # --- UI Elements ---
        self.label = ctk.CTkLabel(self, text="Link here", font=("Arial", 16))
        self.label.pack(pady=(20, 10))

        self.entry_link = ctk.CTkEntry(self, width=300, placeholder_text="https://example.com")
        self.entry_link.pack(pady=10)

        self.entry_text = ctk.CTkEntry(self, width=300, placeholder_text="Center Text (Max 4-6 chars):", font=("Arial", 14))
        self.entry_text.pack(pady=(10))

        self.button = ctk.CTkButton(self, text="Generate QR Code", command=self.generate_qr)
        self.button.pack(pady=20)

        # This is where the image will appear
        self.qr_display = ctk.CTkLabel(self, text="") 
        self.qr_display.pack(pady=20)

    def generate_qr(self):
        link_data = self.entry_link.get()
        center_text = self.entry_text.get()

        if link_data:
            # 1. Create QR with High Error Correction
            qr = qrcode.QRCode(
                version=5,  # Increased from 1 to 5
                error_correction=qrcode.constants.ERROR_CORRECT_H, 
                box_size=10,
                border=4
            )
            qr.add_data(link_data)
            qr.make(fit=True)

            # Create the base QR image
            img = qr.make_image(fill_color="black", back_color="white").convert('RGB')
            
            if center_text:
                draw = ImageDraw.Draw(img)
                w, h = img.size
                
                # 1. Load the font (Try size 40 or 45 first)
                try:
                    font = ImageFont.truetype("font.ttf", 45) 
                except:
                    font = ImageFont.load_default()

                # 2. Get the exact size of the text
                # bbox is (left, top, right, bottom)
                bbox = draw.textbbox((0, 0), center_text, font=font, anchor="rb")
                text_w = bbox[2] - bbox[0]
                text_h = bbox[3] - bbox[1]

                # 3. Settings for positioning
                padding = 15    # Space inside the black box
                buffer = 10     # The white "Quiet Zone" around the box
                margin = 10     # Distance from the QR edge
                border_px = qr.border * qr.box_size

                # Anchor Point (Bottom-Right corner of the black box)
                x2 = w - border_px - margin
                y2 = h - border_px - margin
                
                # Box corners
                x1 = x2 - text_w - (padding * 2)
                y1 = y2 - text_h - (padding * 2)

                # 4. DRAW THE WHITE BUFFER (This saves the QR scan!)
                # We make this slightly larger than the black box
                draw.rectangle([x1 - buffer, y1 - buffer, x2 + buffer, y2 + buffer], fill="white")
                
                # 5. DRAW THE BLACK BOX
                draw.rectangle([x1, y1, x2, y2], fill="black")
                
                # 6. DRAW THE TEXT
                # Position it inside the black box using the padding
                draw.text((x2 - padding, y2 - padding), center_text, fill="white", font=font, anchor="rb")

            # 2. Save and Display
            img_path = "temp_qr.png"
            img.save(img_path)
            
            # Convert PIL image to CustomTkinter compatible image
            ctk_img = ctk.CTkImage(light_image=Image.open(img_path),
                                   dark_image=Image.open(img_path),
                                   size=(250, 250))
            
            # Update the label with the image
            self.qr_display.configure(image=ctk_img)
            self.qr_display.image = ctk_img # This reference prevents the image from disappearing

if __name__ == "__main__":
    app = QRGeneratorApp()
    app.mainloop()