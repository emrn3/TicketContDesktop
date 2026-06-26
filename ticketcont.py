import customtkinter as ctk
import gspread
from google.oauth2.service_account import Credentials
from tkinter import messagebox
from collections import defaultdict

# ------------------ Google Sheets Ayarları ------------------
SERVICE_ACCOUNT_FILE = "JsonDosyası.json"
SHEET_ID = "SheetId"
SHEET_NAME = "Sayfa1"

scopes = ["https://www.googleapis.com/auth/spreadsheets"]
creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=scopes)
gc = gspread.authorize(creds)
sheet = gc.open_by_key(SHEET_ID).worksheet(SHEET_NAME)

# ------------------ Login Credentials ------------------
ADMIN_USERNAME = "ydt25"
ADMIN_PASSWORD = "yaraticidrama2025"

# ------------------ Yardımcı Fonksiyonlar ------------------
def oyun_listesini_getir():
    try:
        header = sheet.row_values(1)
        return header[1:]  # A sütunu koltuk numaraları
    except Exception:
        return []

def oyun_listesini_yenile():
    oyunlar = oyun_listesini_getir()
    if not oyunlar:
        oyunlar = ["(Oyun Yok)"]
    try:
        oyun_menu.configure(values=oyunlar)
        oyun_menu.set(oyunlar[0])
    except Exception:
        pass
    try:
        oyun_sil_menu.configure(values=oyunlar)
        oyun_sil_menu.set(oyunlar[0])
    except Exception:
        pass

# ------------------ Tooltip ------------------
tooltip_label = None
def show_tooltip(event, text):
    global tooltip_label
    if not text:
        return
    if tooltip_label is None:
        tooltip_label = ctk.CTkLabel(root, text=text, font=("Arial", 10), fg_color="gray85", text_color="black", corner_radius=6)
        x = event.x_root - root.winfo_rootx() + 12
        y = event.y_root - root.winfo_rooty() + 12
        tooltip_label.place(x=x, y=y)

def hide_tooltip(event=None):
    global tooltip_label
    if tooltip_label:
        tooltip_label.destroy()
        tooltip_label = None

# ------------------ Koltuk Satış / İptal ------------------
def koltuk_tikla(satir, oyun, button):
    try:
        data = sheet.get_all_values()
        header = data[0]
        oyun_col_idx = header.index(oyun) + 1
    except Exception as e:
        messagebox.showerror("Hata", f"Sheet okuma hatası:\n{e}")
        return

    mevcut_deger = sheet.cell(satir, oyun_col_idx).value
    if mevcut_deger and mevcut_deger.strip() != "":
        cevap = messagebox.askyesno("Satışı İptal Et", "Bu koltuk zaten satılmış. Satışı iptal etmek istiyor musunuz?")
        if cevap:
            try:
                sheet.update_cell(satir, oyun_col_idx, "")
            except Exception as e:
                messagebox.showerror("Hata", f"Sheet güncellenemedi:\n{e}")
                return
            button.configure(fg_color="green", hover=True)
            try:
                button.unbind("<Enter>")
                button.unbind("<Leave>")
            except Exception:
                pass
            messagebox.showinfo("Başarılı", "Bilet satışı iptal edildi, koltuk tekrar boş.")
        return

    popup = ctk.CTkToplevel(root)
    popup.title("Bilet Bilgileri")
    popup.geometry("360x380")
    popup.grab_set()

    ctk.CTkLabel(popup, text="İsim Soyisim:", font=("Arial", 12, "bold")).pack(pady=(12,4))
    isim_entry = ctk.CTkEntry(popup, width=320)
    isim_entry.pack(pady=4)

    ctk.CTkLabel(popup, text="Ödeme Türü:", font=("Arial", 12, "bold")).pack(pady=(12,4))
    odeme_var = ctk.StringVar(value="IBAN")
    odeme_menu_popup = ctk.CTkOptionMenu(popup, values=["IBAN", "Nakit"], variable=odeme_var, width=200)
    odeme_menu_popup.pack(pady=4)

    ctk.CTkLabel(popup, text="Extra Not:", font=("Arial", 12, "bold")).pack(pady=(12,4))
    not_entry = ctk.CTkEntry(popup, width=320)
    not_entry.pack(pady=4)

    def onayla():
        isim = isim_entry.get().strip()
        odeme = odeme_var.get()
        not_text = not_entry.get().strip()
        if not isim:
            messagebox.showwarning("Uyarı", "İsim soyisim girilmesi zorunlu!")
            return
        deger = f"isim: {isim}\nödeme: {odeme}\nextra not: {not_text}"
        try:
            sheet.update_cell(satir, oyun_col_idx, deger)
        except Exception as e:
            messagebox.showerror("Hata", f"Sheet güncellenemedi:\n{e}")
            return
        button.configure(fg_color="red", hover=False)
        button.bind("<Enter>", lambda e, txt=deger: show_tooltip(e, txt))
        button.bind("<Leave>", lambda e: hide_tooltip(e))
        popup.destroy()
        messagebox.showinfo("Başarılı", "Koltuk başarıyla satıldı!")

    ctk.CTkButton(popup, text="Onayla", width=140, height=42, corner_radius=12, command=onayla).pack(pady=16)
    ctk.CTkButton(popup, text="İptal", width=100, height=36, corner_radius=12, command=popup.destroy).pack()

# ------------------ Koltukları Göster ------------------
def koltuklari_goster():
    global koltuk_buttons
    oyun = oyun_menu.get().strip()
    if not oyun or oyun == "(Oyun Yok)":
        messagebox.showwarning("Uyarı", "Lütfen bir oyun seçin!")
        return

    try:
        data = sheet.get_all_values()
        header = data[0]
    except Exception as e:
        messagebox.showerror("Hata", f"Sheet okunamadı:\n{e}")
        return

    if oyun not in header:
        messagebox.showerror("Hata", f"{oyun} adlı oyun bulunamadı!")
        return

    oyun_col_idx = header.index(oyun)
    for btn in koltuk_buttons:
        try:
            btn.destroy()
        except Exception:
            pass
    koltuk_buttons.clear()

    harf_gruplari = defaultdict(list)
    for i, row in enumerate(data[1:], start=2):
        koltuk_no = row[0].strip() if len(row) > 0 else ""
        durum_cell = row[oyun_col_idx] if len(row) > oyun_col_idx else ""
        durum = durum_cell.strip() if durum_cell else ""
        color = "green" if durum == "" else "red"
        if koltuk_no:
            harf_gruplari[koltuk_no[0].upper()].append((koltuk_no, color, i, durum))

    current_row = 0
    col_counter = 0
    first_row_limit = 22
    other_row_limit = 24

    for harf in sorted(harf_gruplari.keys()):
        for koltuk_no, color, satir, durum_text in harf_gruplari[harf]:
            btn = ctk.CTkButton(
                frame_koltuklar,
                text=koltuk_no,
                width=30,
                height=20,
                corner_radius=5,
                fg_color=color,
                font=("Arial", 8)
            )
            btn.configure(command=lambda s=satir, b=btn: koltuk_tikla(s, oyun, b))
            if durum_text != "":
                btn.bind("<Enter>", lambda e, txt=durum_text: show_tooltip(e, txt))
                btn.bind("<Leave>", lambda e: hide_tooltip(e))
            btn.grid(row=current_row, column=col_counter, padx=2, pady=2)
            koltuk_buttons.append(btn)

            col_counter += 1
            # Satır limitini belirle
            limit = first_row_limit if current_row == 0 else other_row_limit
            if col_counter >= limit:
                col_counter = 0
                current_row += 1
        # Harf grubundan sonra alt satıra geç
        col_counter = 0
        current_row += 1



# ------------------ Oyun Ekle / Sil ------------------
def sidebar_oyun_ekle():
    yeni_oyun = entry_yeni_oyun.get().strip()
    if not yeni_oyun:
        messagebox.showwarning("Uyarı", "Lütfen eklenecek oyun adını girin!")
        return
    try:
        data = sheet.get_all_values()
        header = data[0]
    except Exception as e:
        messagebox.showerror("Hata", f"Sheet okunamadı:\n{e}")
        return
    if yeni_oyun in header:
        messagebox.showwarning("Uyarı", "Bu oyun zaten mevcut!")
        return
    new_col_index = len(header) + 1
    try:
        sheet.add_cols(1)
        sheet.update_cell(1, new_col_index, yeni_oyun)
    except Exception as e:
        messagebox.showerror("Hata", f"Oyun eklenemedi:\n{e}")
        return
    messagebox.showinfo("Başarılı", f"'{yeni_oyun}' adlı oyun eklendi!")
    entry_yeni_oyun.delete(0, 'end')
    oyun_listesini_yenile()

def sidebar_oyun_sil():
    silinecek_oyun = oyun_sil_menu.get().strip()
    if not silinecek_oyun or silinecek_oyun == "(Oyun Yok)":
        messagebox.showwarning("Uyarı", "Lütfen bir oyun seçin!")
        return
    try:
        data = sheet.get_all_values()
        header = data[0]
    except Exception as e:
        messagebox.showerror("Hata", f"Sheet okunamadı:\n{e}")
        return
    if silinecek_oyun not in header:
        messagebox.showerror("Hata", f"{silinecek_oyun} bulunamadı!")
        return

    col_index = header.index(silinecek_oyun) + 1
    toplam_satir = len(data)

    # Google Sheets API tek seferde tüm hücreleri temizle
    col_letter = gspread.utils.rowcol_to_a1(1, col_index)[:-1]  # A1, B1, ... -> sütun harfi
    range_str = f"{col_letter}1:{col_letter}{toplam_satir}"
    values = [[""] for _ in range(toplam_satir)]
    
    try:
        sheet.update(range_str, values)
    except Exception as e:
        messagebox.showerror("Hata", f"Sütun temizlenemedi:\n{e}")
        return

    messagebox.showinfo("Başarılı", f"{silinecek_oyun} silindi!")
    oyun_listesini_yenile()


# ------------------ Sidebar Toggle ------------------
blur_overlay = None
menu_open = False
sidebar_width = 300

def animate_value(start, end, duration_ms, callback):
    """Smooth animation helper"""
    steps = 20
    step_duration = duration_ms / steps
    step_size = (end - start) / steps
    
    def step(current_step):
        if current_step <= steps:
            value = start + (step_size * current_step)
            callback(value)
            root.after(int(step_duration), lambda: step(current_step + 1))
    
    step(0)

def show_blur_overlay():
    global blur_overlay
    blur_overlay = ctk.CTkFrame(root, fg_color="#DBE6E6")
    blur_overlay.place(x=0, y=0, relwidth=1, relheight=1)
    blur_overlay.bind("<Button-1>", lambda e: hide_sidebar())
    blur_overlay._canvas.itemconfig("background_parts", fill="#d8d8d8", stipple="white10")
    blur_overlay.tkraise()
    sidebar.tkraise()
    hamburger_btn.tkraise()

def remove_blur_overlay():
    global blur_overlay
    if blur_overlay:
        try:
            blur_overlay.destroy()
        except Exception:
            pass
        blur_overlay = None

def toggle_sidebar():
    global menu_open
    if not menu_open:
        menu_open = True
        sidebar.place(x=-sidebar_width, y=0, relheight=1)
        show_blur_overlay()
        
        def move_sidebar(x_pos):
            try:
                sidebar.place(x=int(x_pos), y=0, relheight=1)
                sidebar.tkraise()
                hamburger_btn.tkraise()
            except:
                pass
        
        animate_value(-sidebar_width, 0, 300, move_sidebar)
    else:
        hide_sidebar()

def hide_sidebar():
    global menu_open
    if not menu_open:
        return
    
    def move_sidebar(x_pos):
        try:
            sidebar.place(x=int(x_pos), y=0, relheight=1)
        except:
            pass
    
    def finish_close():
        try:
            sidebar.place_forget()
        except:
            pass
        remove_blur_overlay()
    
    animate_value(0, -sidebar_width, 300, move_sidebar)
    root.after(300, finish_close)
    menu_open = False

# ------------------ Login Sistemi ------------------
def login_kontrol():
    username = username_entry.get().strip()
    password = password_entry.get().strip()
    
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        # Giriş başarılı - login ekranını kaldır, ana uygulamayı göster
        login_frame.destroy()
        ana_uygulama_goster()
    else:
        messagebox.showerror("Giriş Başarısız", "Kullanıcı adı veya şifre yanlış!")
        password_entry.delete(0, 'end')

def ana_uygulama_goster():
    global hamburger_btn, sidebar, sidebar_inner, entry_yeni_oyun, oyun_sil_menu
    global frame_oyun, oyun_menu, frame_koltuklar, koltuk_buttons
    
    # HEADER: hamburger + başlık
    header_frame = ctk.CTkFrame(root, fg_color="transparent")
    header_frame.pack(fill="x", pady=10, padx=10)

    hamburger_btn = ctk.CTkButton(
        header_frame, 
        text="☰", 
        width=50, 
        height=50, 
        corner_radius=10, 
        font=("Arial", 20, "bold"),
        command=toggle_sidebar
    )
    hamburger_btn.pack(side="left", padx=(0, 15))

    ctk.CTkLabel(header_frame, text="🎫 Bilet Kontrol", font=("Arial", 24, "bold")).pack(side="left")

    # SIDEBAR
    sidebar = ctk.CTkFrame(root, width=sidebar_width, fg_color="#A7B3B3", corner_radius=0)

    sidebar_inner = ctk.CTkScrollableFrame(sidebar, fg_color="transparent")
    sidebar_inner.pack(fill="both", expand=True, padx=15, pady=15)

    ctk.CTkLabel(sidebar_inner, text="🎮 Oyun Yönetimi", font=("Arial", 20, "bold"), text_color="white").pack(pady=(10, 20))

    # Oyun Ekleme
    ctk.CTkLabel(sidebar_inner, text="Yeni Oyun Adı:", font=("Arial", 14, "bold"), text_color="white").pack(pady=(15, 5), anchor="w")
    entry_yeni_oyun = ctk.CTkEntry(sidebar_inner, width=250, height=40, corner_radius=10, font=("Arial", 13))
    entry_yeni_oyun.pack(pady=5)
    ctk.CTkButton(
        sidebar_inner, 
        text="➕ Oyun Ekle", 
        width=200, 
        height=40, 
        corner_radius=10, 
        font=("Arial", 13, "bold"),
        fg_color="#1f6aa5",
        hover_color="#144870",
        command=sidebar_oyun_ekle
    ).pack(pady=10)

    # Ayırıcı çizgi
    separator = ctk.CTkFrame(sidebar_inner, height=2, fg_color="#444444")
    separator.pack(fill="x", pady=20)

    # Oyun Silme
    ctk.CTkLabel(sidebar_inner, text="Oyun Sil:", font=("Arial", 14, "bold"), text_color="white").pack(pady=(15, 5), anchor="w")
    oyun_sil_menu = ctk.CTkOptionMenu(
        sidebar_inner, 
        values=["(Yükleniyor...)"], 
        width=250, 
        height=40,
        corner_radius=10,
        font=("Arial", 13)
    )
    oyun_sil_menu.pack(pady=5)
    ctk.CTkButton(
        sidebar_inner, 
        text="🗑️ Oyun Sil", 
        width=200, 
        height=40, 
        corner_radius=10, 
        font=("Arial", 13, "bold"),
        fg_color="#c41e3a",
        hover_color="#8b1528",
        command=sidebar_oyun_sil
    ).pack(pady=10)

    # ------------------ Oyun seçimi ve koltuk alanı ------------------
    frame_oyun = ctk.CTkFrame(root, fg_color="transparent")
    frame_oyun.pack(pady=15)

    ctk.CTkLabel(frame_oyun, text="Oyun Seç:", font=("Arial", 15, "bold")).grid(row=0, column=0, padx=10)
    oyun_menu = ctk.CTkOptionMenu(frame_oyun, values=["(Yükleniyor...)"], width=200, height=40, corner_radius=10, font=("Arial", 13))
    oyun_menu.grid(row=0, column=1, padx=10)
    ctk.CTkButton(
        frame_oyun, 
        text="🎭 Koltukları Göster", 
        width=80, 
        height=40, 
        corner_radius=10, 
        font=("Arial", 13, "bold"),
        command=koltuklari_goster
    ).grid(row=0, column=2, padx=10)

    frame_koltuklar = ctk.CTkScrollableFrame(root, width=950, height=450)
    frame_koltuklar.pack(pady=15, padx=20, fill="both", expand=True)

    koltuk_buttons = []

    # Başlangıçta listeyi yükle
    oyun_listesini_yenile()

# ------------------ GUI Başlangıç ------------------
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")
root = ctk.CTk()
root.title("🎭 Bilet Kontrol - Giriş")
root.geometry("850x650")
root.resizable(True, True)

# LOGIN EKRANI
login_frame = ctk.CTkFrame(root, fg_color="transparent")
login_frame.pack(expand=True, fill="both", padx=40, pady=40)

# Logo / Başlık
ctk.CTkLabel(
    login_frame, 
    text="🎭", 
    font=("Arial", 60)
).pack(pady=(20, 10))

ctk.CTkLabel(
    login_frame, 
    text="Bilet Kontrol Sistemi", 
    font=("Arial", 26, "bold")
).pack(pady=(0, 10))

ctk.CTkLabel(
    login_frame, 
    text="Giriş Yapın", 
    font=("Arial", 18)
).pack(pady=(10, 30))

# Kullanıcı Adı
ctk.CTkLabel(
    login_frame, 
    text="Kullanıcı Adı:", 
    font=("Arial", 14, "bold")
).pack(pady=(10, 5), anchor="center")

username_entry = ctk.CTkEntry(
    login_frame, 
    width=350, 
    height=45, 
    corner_radius=10, 
    font=("Arial", 14),
    placeholder_text="Kullanıcı adınızı girin"
)
username_entry.pack(pady=5)

# Şifre
ctk.CTkLabel(
    login_frame, 
    text="Şifre:", 
    font=("Arial", 14, "bold")
).pack(pady=(15, 5), anchor="center")

password_entry = ctk.CTkEntry(
    login_frame, 
    width=350, 
    height=45, 
    corner_radius=10, 
    font=("Arial", 14),
    placeholder_text="Şifrenizi girin",
    show="●"
)
password_entry.pack(pady=5)

# Enter tuşu ile giriş
password_entry.bind("<Return>", lambda e: login_kontrol())

# Giriş Butonu
ctk.CTkButton(
    login_frame, 
    text="🔐 Giriş Yap", 
    width=350, 
    height=50, 
    corner_radius=10, 
    font=("Arial", 16, "bold"),
    fg_color="#1f6aa5",
    hover_color="#144870",
    command=login_kontrol
).pack(pady=30)

root.mainloop()