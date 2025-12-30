import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import filedialog, messagebox
import qrcode
import cv2
from PIL import Image, ImageTk
import os
import numpy as np
import webbrowser


class QRApp:
    def __init__(self, root):
        self.root = root
        self.root.title("QR Kod App")

        self.root.geometry("420x620")
        self.root.resizable(False, False)


        self.main_frame = ttk.Frame(self.root, padding="20")
        self.main_frame.pack(fill=BOTH, expand=True)


        self.generator_frame = ttk.LabelFrame(self.main_frame, text="QR Kod Oluştur", padding="15")
        self.generator_frame.pack(fill=X, pady=10)

        self.lbl_entry = ttk.Label(self.generator_frame, text="Metin veya Link Girin:")
        self.lbl_entry.pack(fill=X, pady=(0, 5))

        self.entry_text = ttk.Entry(self.generator_frame, width=40)
        self.entry_text.pack(fill=X, pady=5)


        self.btn_generate = ttk.Button(self.generator_frame, text="Oluştur",
                                       command=self.generate_qr, bootstyle="success")
        self.btn_generate.pack(pady=10, fill=X)

        self.lbl_qr_image = ttk.Label(self.generator_frame)
        self.lbl_qr_image.pack(pady=10)
        self.qr_image_tk = None


        ttk.Separator(self.main_frame, orient='horizontal').pack(fill='x', pady=15)

        self.reader_frame = ttk.LabelFrame(self.main_frame, text="QR Kod Okuyucu", padding="15")
        self.reader_frame.pack(fill=X, pady=10)


        self.btn_read = ttk.Button(self.reader_frame, text="Resimden QR Kod Oku",
                                   command=self.read_qr, bootstyle="primary-outline")
        self.btn_read.pack(pady=10, fill=X)

        self.lbl_result_info = ttk.Label(self.reader_frame, text="Okunan Metin:")
        self.lbl_result_info.pack(pady=(5, 0))


        self.lbl_result = ttk.Label(self.reader_frame, text="---", wraplength=380, bootstyle="default")
        self.lbl_result.pack(pady=5)

        self.current_link = ""
        self.lbl_result.bind("<Button-1>", self.open_link)

    def open_link(self, event):

        if self.current_link:
            try:
                webbrowser.open_new(self.current_link)
            except Exception as e:
                messagebox.showerror("Hata", f"Link açılırken bir hata oluştu: {e}")
        else:
            print("Tıklanacak bir link bulunmuyor.")

    def generate_qr(self):

        text_to_encode = self.entry_text.get()
        if not text_to_encode:
            messagebox.showwarning("Uyarı", "Lütfen QR kod oluşturmak için bir metin girin.")
            return

        try:
            qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=4)
            qr.add_data(text_to_encode)
            qr.make(fit=True)
            img_pil = qr.make_image(fill_color="black", back_color="white")
            img_pil_resized = img_pil.resize((200, 200), Image.LANCZOS)
            self.qr_image_tk = ImageTk.PhotoImage(img_pil_resized)
            self.lbl_qr_image.config(image=self.qr_image_tk)
            self.lbl_qr_image.image = self.qr_image_tk
        except Exception as e:
            messagebox.showerror("Hata", f"QR kod oluşturulurken bir hata oluştu: {e}")

    def read_qr(self):

        file_path = filedialog.askopenfilename(
            title="QR Kod içeren bir resim seçin",
            filetypes=[("Resim Dosyaları", "*.png *.jpg *.jpeg *.bmp *.gif")]
        )

        if file_path and os.path.exists(file_path):
            try:
                with open(file_path, "rb") as f:
                    file_bytes = np.asarray(bytearray(f.read()), dtype=np.uint8)
                img_cv = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

                if img_cv is None:
                    messagebox.showerror("Hata", "Görüntü dosyası okunamadı. Dosya bozuk olabilir.")
                    return

                detector = cv2.QRCodeDetector()
                decoded_text, points, _ = detector.detectAndDecode(img_cv)

                if points is not None and decoded_text:
                    self.lbl_result.configure(text=decoded_text)


                    if decoded_text.startswith("http://") or decoded_text.startswith("https://"):
                        self.lbl_result.configure(bootstyle="info, underline", cursor="hand2")
                        self.current_link = decoded_text
                    else:

                        self.lbl_result.configure(bootstyle="default", cursor="")
                        self.current_link = ""


                else:
                    self.lbl_result.configure(text="Bu resimde bir QR kod bulunamadı.")
                    self.lbl_result.configure(bootstyle="default", cursor="")
                    self.current_link = ""

            except Exception as e:
                messagebox.showerror("Hata", f"QR kod okunurken bir hata oluştu: {e}")



if __name__ == "__main__":
    root = ttk.Window(themename="flatly")
    app = QRApp(root)
    root.mainloop()

