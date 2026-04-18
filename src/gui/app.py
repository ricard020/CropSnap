import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser
from tkinterdnd2 import DND_FILES
from PIL import Image, ImageTk, ImageGrab
import os
import ctypes
import sys

# Local imports
from src.gui.widgets import RoundedButton
from src.utils.resources import get_resource_path
from src.utils.clipboard import copy_image_to_clipboard, ClipboardError, DependencyError

class ImageCropperApp:
    """
    Herramienta para el recorte preciso y rápido de imágenes.
    """
    HANDLE_SIZE = 10 

    def __init__(self, root):
        self.root = root
        self.root.title('CropSnap | Herramienta para el recorte preciso y rápido de imágenes con un solo clic')
        
        try:
            myappid = 'ricardo.software.cropsnap.1.0'
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
        except Exception:
            pass

        try:
            icon_path = get_resource_path('assets/logo/logo-ico.ico')
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception as e:
            print(f"No se pudo cargar icono: {e}")

        self.root.state('zoomed')
        self.root.configure(bg='#f0f2f5')
        
        self.icons = {}
        self.load_icons()

        self.btn_font = ('Segoe UI', 11)
        self.label_font = ('Segoe UI', 12, 'bold')

        self.image = None
        self.tk_image = None
        self.zoom_scale = 1.0
        self.img_x_offset = 0
        self.img_y_offset = 0
        
        self.crop_color = '#007bff'
        self.crop_rect_original = None 
        
        self.rect_id = None
        self.handles = {}
        self.active_handle = None
        self.move_mode = False
        
        self.start_x = None
        self.start_y = None
        self.last_mouse_x = None
        self.last_mouse_y = None
        
        self.cropped_image = None
        self.tk_preview = None
        
        # Variables de Info
        self.original_res_var = tk.StringVar(value="-")
        self.crop_res_var = tk.StringVar(value="-")
        
        # Variables para tamaño manual
        self.manual_w_var = tk.StringVar()
        self.manual_h_var = tk.StringVar()

        self.btn_copy_ref = None

        self._init_ui()
        self._setup_bindings()
        
        try:
            self.root.drop_target_register(DND_FILES)
            self.root.dnd_bind('<<Drop>>', self.drop_image)
        except Exception as e:
            print(f"Error DnD: {e}")

    def load_icons(self):
        img_path = get_resource_path('assets/images')
        
        icon_files = {
            'open': 'open-image.png',
            'paste': 'paste.png',
            'save': 'save.png',
            'clear': 'clear.png',
            'copy': 'copy.png',
            'zoom_in': 'zoom-in.png',
            'zoom_out': 'zoom-out.png',
            'zoom_reset': 'zoom-reset.png',
            'color': 'color-cut.png',
            'color_bg': 'color-background.png'
        }

        for key, filename in icon_files.items():
            full_path = os.path.join(img_path, filename)
            if os.path.exists(full_path):
                try:
                    pil_img = Image.open(full_path)
                    pil_img = pil_img.resize((24, 24), Image.Resampling.LANCZOS)
                    self.icons[key] = ImageTk.PhotoImage(pil_img)
                except Exception as e:
                    self.icons[key] = None
            else:
                self.icons[key] = None

    def validate_entry(self, P):
        if P == "": return True
        return P.isdigit()

    def _init_ui(self):
        toolbar = tk.Frame(self.root, bg='white', pady=10, padx=10, relief='groove', bd=2)
        toolbar.pack(side='top', fill='x', padx=10, pady=10)

        primary_color = '#0056b3'
        hover_color = '#004494'
        text_color = 'white'

        def create_rbtn(parent, text, icon_key, command, bg=primary_color, state='normal', width=140, h_color=None):
            icon = self.icons.get(icon_key)
            target_hover = h_color if h_color else hover_color
            btn = RoundedButton(parent, width=width, height=45, corner_radius=10, padding=0,
                                color=bg, text_color=text_color, text=text, 
                                command=command, image=icon, hover_color=target_hover)
            if state == 'disabled':
                btn.set_state('disabled')
            return btn

        create_rbtn(toolbar, " Abrir", 'open', self.open_file, width=130).pack(side='left', padx=4)
        create_rbtn(toolbar, " Pegar", 'paste', self.paste_clipboard, width=130).pack(side='left', padx=4)
        
        tk.Frame(toolbar, width=2, height=35, bg='#e0e0e0').pack(side='left', padx=8)

        create_rbtn(toolbar, " Zoom", 'zoom_in', self.zoom_in, width=130).pack(side='left', padx=4)
        create_rbtn(toolbar, " Zoom", 'zoom_out', self.zoom_out, width=130).pack(side='left', padx=4)
        create_rbtn(toolbar, " Restaurar", 'zoom_reset', self.reset_zoom, width=130).pack(side='left', padx=4)

        tk.Frame(toolbar, width=2, height=35, bg='#e0e0e0').pack(side='left', padx=8)
        
        create_rbtn(toolbar, "Recorte", 'color', self.choose_color, width=130).pack(side='left', padx=4)
        create_rbtn(toolbar, "Fondo", 'color_bg', self.choose_bg_color, width=130).pack(side='left', padx=4)

        tk.Frame(toolbar, width=2, height=35, bg='#e0e0e0').pack(side='left', padx=8)

        create_rbtn(toolbar, " Guardar", 'save', self.save_cropped, width=130).pack(side='left', padx=4)
        self.btn_copy_ref = create_rbtn(toolbar, " Copiar", 'copy', self.copy_cropped, state='disabled', width=130)
        self.btn_copy_ref.pack(side='left', padx=4)

        create_rbtn(toolbar, " Limpiar", 'clear', self.clear_all, bg='#b02a37', width=130, h_color='#841e26').pack(side='right', padx=4)

        main = tk.Frame(self.root, bg='#f0f2f5')
        main.pack(fill='both', expand=True, padx=20, pady=20)

        left_panel = tk.Frame(main, bg='white', bd=1, relief='solid')
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 20))

        # INFO LEFT
        info_left = tk.Frame(left_panel, bg='#f8f9fa', padx=20, pady=8)
        info_left.pack(side='top', fill='x')
        
        # Resolución Original
        res_orig_frame = tk.Frame(info_left, bg='#f8f9fa')
        res_orig_frame.pack(side='left')
        tk.Label(res_orig_frame, text="Resolución Original:", bg='#f8f9fa', fg='#666666', font=self.label_font).pack(side='left')
        tk.Label(res_orig_frame, textvariable=self.original_res_var, bg='#f8f9fa', fg='black', font=self.label_font, padx=10).pack(side='left')
        
        # Tamaño Manual
        manual_inputs = tk.Frame(info_left, bg='#f8f9fa')
        manual_inputs.pack(side='right')
        
        tk.Label(manual_inputs, text="Tamaño Recorte:", bg='#f8f9fa', font=('Segoe UI', 10, 'bold'), fg='#555').pack(side='left', padx=(0,10))
        
        vcmd = (self.root.register(self.validate_entry), '%P')

        tk.Label(manual_inputs, text="Ancho:", bg='#f8f9fa', font=('Segoe UI', 9)).pack(side='left', padx=(0, 5))
        entry_w = tk.Entry(manual_inputs, textvariable=self.manual_w_var, width=6, font=('Segoe UI', 10), relief='solid', bd=1, validate='key', validatecommand=vcmd)
        entry_w.pack(side='left', padx=(0, 10))
        
        tk.Label(manual_inputs, text="Alto:", bg='#f8f9fa', font=('Segoe UI', 9)).pack(side='left', padx=(0, 5))
        entry_h = tk.Entry(manual_inputs, textvariable=self.manual_h_var, width=6, font=('Segoe UI', 10), relief='solid', bd=1, validate='key', validatecommand=vcmd)
        entry_h.pack(side='left', padx=(0, 15))
        
        self.btn_apply_manual = RoundedButton(manual_inputs, width=130, height=32, corner_radius=6, padding=0,
                                             color='#6c757d', text_color='white', text="Aplicar", 
                                             command=self.apply_manual_size, hover_color='#5a6268')
        self.btn_apply_manual.pack(side='left')

        tk.Frame(left_panel, height=1, bg='#dee2e6').pack(side='top', fill='x')

        self.canvas_cont = tk.Frame(left_panel, bg='#e9ecef')
        self.canvas_cont.pack(side='top', fill='both', expand=True)

        self.v_scroll = tk.Scrollbar(self.canvas_cont, orient='vertical')
        self.h_scroll = tk.Scrollbar(self.canvas_cont, orient='horizontal')
        self.canvas = tk.Canvas(self.canvas_cont, bg='#e9ecef', highlightthickness=0,
                                xscrollcommand=self.h_scroll.set, yscrollcommand=self.v_scroll.set)
        
        self.v_scroll.config(command=self.canvas.yview)
        self.h_scroll.config(command=self.canvas.xview)
        
        self.v_scroll.pack(side='right', fill='y')
        self.h_scroll.pack(side='bottom', fill='x')
        self.canvas.pack(side='left', fill='both', expand=True)

        # RIGHT PANEL
        right_panel = tk.Frame(main, bg='white', bd=1, relief='solid', width=450)
        right_panel.pack(side='right', fill='y')
        right_panel.pack_propagate(False)

        info_right = tk.Frame(right_panel, bg='#f8f9fa', pady=15)
        info_right.pack(side='top', fill='x')
        cont_right = tk.Frame(info_right, bg='#f8f9fa')
        cont_right.pack(anchor='center')
        tk.Label(cont_right, text="Resolución Recorte:", bg='#f8f9fa', fg='#666666', font=('Segoe UI', 13, 'bold')).pack(side='left')
        tk.Label(cont_right, textvariable=self.crop_res_var, bg='#f8f9fa', fg='black', font=('Segoe UI', 13, 'bold'), padx=10).pack(side='left')
        tk.Frame(right_panel, height=1, bg='#dee2e6').pack(side='top', fill='x', pady=5)

        self.preview_label = tk.Label(right_panel, text="Sin recorte activo", bg='#f8f9fa', fg='#aaa', font=('Segoe UI', 10))
        self.preview_label.pack(side='top', fill='both', expand=True, padx=20, pady=20)

        status = tk.Label(self.root, text="Controles: Click y Arrastrar para seleccionar | Espacio para mover selección | Rueda del mouse para Zoom",
                          bd=0, relief='flat', anchor='w', padx=20, pady=8, bg='#343a40', fg='white', font=('Segoe UI', 10))
        status.pack(side='bottom', fill='x')

    def _setup_bindings(self):
        self.canvas.bind('<ButtonPress-1>', self.on_button_press)
        self.canvas.bind('<B1-Motion>', self.on_move_press)
        self.canvas.bind('<ButtonRelease-1>', self.on_button_release)
        self.canvas.bind('<Motion>', self.on_mouse_move)
        
        self.root.bind('<space>', self.toggle_move_mode)
        self.root.bind('<Control-v>', lambda e: self.paste_clipboard())
        self.root.bind('<Control-V>', lambda e: self.paste_clipboard())
        
        self.canvas.bind('<Control-MouseWheel>', self.on_mouse_wheel)
        self.canvas.bind('<MouseWheel>', self.on_vertical_scroll)
        self.canvas.bind('<Shift-MouseWheel>', self.on_horizontal_scroll)
        self.canvas.bind('<Configure>', self.on_canvas_configure)

    def on_canvas_configure(self, event):
        if self.image:
            if not hasattr(self, '_last_canvas_size'):
                self._last_canvas_size = (event.width, event.height)
            elif self._last_canvas_size != (event.width, event.height):
                self._last_canvas_size = (event.width, event.height)
                self.redraw_image()

    # --- Funcionalidad Core ---

    def apply_manual_size(self):
        if not self.image:
            messagebox.showwarning("Aviso", "Primero carga una imagen.")
            return
        
        try:
            w = int(self.manual_w_var.get())
            h = int(self.manual_h_var.get())
        except ValueError:
            messagebox.showerror("Error", "Ingresa números válidos para el tamaño.")
            return
            
        img_w, img_h = self.image.size
        
        if w <= 0 or h <= 0:
            messagebox.showerror("Error", "El tamaño debe ser mayor a 0.")
            return
            
        if w > img_w or h > img_h:
            messagebox.showwarning("Aviso", f"El tamaño especificado es mayor que la imagen ({img_w}x{img_h}). Se ajustará al máximo posible.")
            w = min(w, img_w)
            h = min(h, img_h)

        if self.crop_rect_original:
            x1, y1, _, _ = self.crop_rect_original
        else:
            x1 = (img_w - w) // 2
            y1 = (img_h - h) // 2
            
        if x1 + w > img_w: x1 = img_w - w
        if y1 + h > img_h: y1 = img_h - h
        
        self.crop_rect_original = (x1, y1, x1 + w, y1 + h)
        
        if self.rect_id:
            self.canvas.delete(self.rect_id)
            for h_id in self.handles.values():
                self.canvas.delete(h_id)
        
        self.redraw_image()
        self.update_preview()
        if self.btn_copy_ref: self.btn_copy_ref.set_state('normal')
        self.root.focus_set()

    def load_image(self, image):
        self.clear_all()
        self.image = image
        self.zoom_scale = 1.0
        
        w, h = self.image.size
        self.original_res_var.set(f"{w} x {h}")
        
        screen_h = self.root.winfo_height()
        if screen_h < 100: screen_h = 800

        avail_h = screen_h - 250
        if h > avail_h:
            self.zoom_scale = avail_h / h

        self.redraw_image()

    def redraw_image(self):
        if not self.image: return
        
        w, h = self.image.size
        new_w = int(w * self.zoom_scale)
        new_h = int(h * self.zoom_scale)
        
        resized = self.image.resize((new_w, new_h), Image.Resampling.LANCZOS)
        self.tk_image = ImageTk.PhotoImage(resized)
        
        self.canvas.update_idletasks()
        canvas_w = self.canvas.winfo_width()
        canvas_h = self.canvas.winfo_height()
        
        self.img_x_offset = max(0, (canvas_w - new_w) // 2)
        self.img_y_offset = max(0, (canvas_h - new_h) // 2)

        self.canvas.delete('all')
        self.canvas.config(scrollregion=(0, 0, max(canvas_w, new_w), max(canvas_h, new_h)))
        self.canvas.create_image(self.img_x_offset, self.img_y_offset, anchor='nw', image=self.tk_image)
        
        if self.crop_rect_original:
            x1, y1, x2, y2 = self.crop_rect_original
            zx1, zy1 = x1 * self.zoom_scale + self.img_x_offset, y1 * self.zoom_scale + self.img_y_offset
            zx2, zy2 = x2 * self.zoom_scale + self.img_x_offset, y2 * self.zoom_scale + self.img_y_offset
            self.rect_id = self.canvas.create_rectangle(zx1, zy1, zx2, zy2, outline=self.crop_color, width=2, dash=(5, 3))
            self.create_handles()

    def update_cropped_info(self):
        if self.cropped_image:
            w, h = self.cropped_image.size
            self.crop_res_var.set(f"{w} x {h}")
        else:
            self.crop_res_var.set("-")

    def update_preview(self):
        if not self.crop_rect_original or not self.image: 
            self.preview_label.config(image='', text="Sin recorte activo")
            return
        
        x1, y1, x2, y2 = self.crop_rect_original
        ix, iy = self.image.size
        x1 = max(0, x1); y1 = max(0, y1)
        x2 = min(ix, x2); y2 = min(iy, y2)
        
        if x2 <= x1 or y2 <= y1: return
        
        self.cropped_image = self.image.crop((x1, y1, x2, y2))
        self.update_cropped_info()
        
        preview_w = self.preview_label.winfo_width()
        preview_h = self.preview_label.winfo_height()
        if preview_w < 50: preview_w = 400
        if preview_h < 50: preview_h = 400
        
        img_copy = self.cropped_image.copy()
        img_copy.thumbnail((preview_w, preview_h))
        self.tk_preview = ImageTk.PhotoImage(img_copy)
        
        self.preview_label.config(image=self.tk_preview, text="")

    # --- Zoom / View ---

    def on_mouse_wheel(self, event):
        if event.delta > 0: self.zoom_in()
        else: self.zoom_out()
        
    def on_vertical_scroll(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
    def on_horizontal_scroll(self, event):
        self.canvas.xview_scroll(int(-1*(event.delta/120)), "units")

    def zoom_in(self):
        self._zoom(1.1)

    def zoom_out(self):
        self._zoom(0.9)

    def reset_zoom(self):
        if not self.image: return
        
        # Forzar actualización de dimensiones del canvas
        self.canvas.update_idletasks()
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        
        # Fallback por si el canvas no ha sido renderizado aún
        if cw < 50: cw = self.root.winfo_width() - 400
        if ch < 50: ch = self.root.winfo_height() - 250
        
        iw, ih = self.image.size
        
        # Calculamos la escala para que la imagen ocupe el 90% del canvas (el "alejado")
        scale_w = (cw * 0.9) / iw
        scale_h = (ch * 0.9) / ih
        
        # Elegimos la escala más pequeña para que quepa toda la imagen
        self.zoom_scale = min(scale_w, scale_h)
        
        # Si la imagen es muy pequeña, no la ampliamos más de su tamaño original
        if self.zoom_scale > 1.0:
            self.zoom_scale = 1.0
            
        self.redraw_image()

    def _zoom(self, factor):
        if not self.image: return
        self.zoom_scale *= factor
        if self.zoom_scale < 0.05: self.zoom_scale = 0.05
        if self.zoom_scale > 20.0: self.zoom_scale = 20.0
        self.redraw_image()

    # --- Mouse Interaction ---

    def to_original(self, cx, cy):
        return (cx - getattr(self, 'img_x_offset', 0)) / self.zoom_scale, (cy - getattr(self, 'img_y_offset', 0)) / self.zoom_scale

    def clamp_canvas_coords(self, cx, cy):
        if not self.image: return cx, cy
        img_w, img_h = self.image.size
        min_x = self.img_x_offset
        min_y = self.img_y_offset
        max_x = self.img_x_offset + img_w * self.zoom_scale
        max_y = self.img_y_offset + img_h * self.zoom_scale
        return max(min_x, min(max_x, cx)), max(min_y, min(max_y, cy))

    def on_button_press(self, event):
        self.root.focus_set()
        if not self.image: return
        cx = self.canvas.canvasx(event.x)
        cy = self.canvas.canvasy(event.y)
        self.last_mouse_x = cx
        self.last_mouse_y = cy

        if self.crop_rect_original:
            for key, h_id in self.handles.items():
                if self.is_over_handle(cx, cy, h_id):
                    self.active_handle = key
                    return

        if self.move_mode and self.rect_id: return

        self.start_x, self.start_y = self.clamp_canvas_coords(cx, cy)
        
        if self.rect_id:
            self.canvas.delete(self.rect_id)
            for h in self.handles.values(): self.canvas.delete(h)
            self.handles = {}
            self.crop_rect_original = None
        
        self.rect_id = self.canvas.create_rectangle(cx, cy, cx, cy, outline=self.crop_color, width=2, dash=(5, 3))
        self.cropped_image = None
        self.update_cropped_info()

    def on_move_press(self, event):
        if not self.image: return
        cx = self.canvas.canvasx(event.x)
        cy = self.canvas.canvasy(event.y)
        cx, cy = self.clamp_canvas_coords(cx, cy)

        if self.rect_id and self.move_mode:
            c = self.canvas.coords(self.rect_id)
            dx = cx - self.last_mouse_x
            dy = cy - self.last_mouse_y
            
            # Predecir nueva posición para validar límites
            nx1, ny1, nx2, ny2 = c[0] + dx, c[1] + dy, c[2] + dx, c[3] + dy
            ix1, iy1 = self.img_x_offset, self.img_y_offset
            ix2 = ix1 + self.image.width * self.zoom_scale
            iy2 = iy1 + self.image.height * self.zoom_scale
            
            if nx1 < ix1: dx = ix1 - c[0]
            if ny1 < iy1: dy = iy1 - c[1]
            if nx2 > ix2: dx = ix2 - c[2]
            if ny2 > iy2: dy = iy2 - c[3]

            self.canvas.move(self.rect_id, dx, dy)
            self.move_handles(dx, dy)
            self.save_selection_to_orig()
            self.last_mouse_x = cx
            self.last_mouse_y = cy
            return

        if self.rect_id and self.active_handle:
            x1, y1, x2, y2 = self.canvas.coords(self.rect_id)
            if self.active_handle == 'nw': self.canvas.coords(self.rect_id, cx, cy, x2, y2)
            elif self.active_handle == 'ne': self.canvas.coords(self.rect_id, x1, cy, cx, y2)
            elif self.active_handle == 'sw': self.canvas.coords(self.rect_id, cx, y1, x2, cy)
            elif self.active_handle == 'se': self.canvas.coords(self.rect_id, x1, y1, cx, cy)
            elif self.active_handle == 'n': self.canvas.coords(self.rect_id, x1, cy, x2, y2)
            elif self.active_handle == 's': self.canvas.coords(self.rect_id, x1, y1, x2, cy)
            elif self.active_handle == 'w': self.canvas.coords(self.rect_id, cx, y1, x2, y2)
            elif self.active_handle == 'e': self.canvas.coords(self.rect_id, x1, y1, cx, y2)
            self.update_handles_pos()
            
        elif self.rect_id and self.start_x is not None:
            self.canvas.coords(self.rect_id, self.start_x, self.start_y, cx, cy)

    def on_button_release(self, event):
        if not self.image or not self.rect_id: return
        
        c = self.canvas.coords(self.rect_id)
        x1, y1, x2, y2 = min(c[0], c[2]), min(c[1], c[3]), max(c[0], c[2]), max(c[1], c[3])
        self.canvas.coords(self.rect_id, x1, y1, x2, y2)

        if x2 - x1 > 5 and y2 - y1 > 5:
            self.save_selection_to_orig()
            self.create_handles()
            self.update_preview()
            if self.btn_copy_ref: self.btn_copy_ref.set_state('normal')
        else:
            self.canvas.delete(self.rect_id)
            self.rect_id = None
            self.crop_rect_original = None
            self.handles = {}
            if self.btn_copy_ref: self.btn_copy_ref.set_state('disabled')
        
        self.active_handle = None
        self.start_x = None

    def save_selection_to_orig(self):
        if not self.rect_id: return
        c = self.canvas.coords(self.rect_id)
        x1, y1 = self.to_original(c[0], c[1])
        x2, y2 = self.to_original(c[2], c[3])
        self.crop_rect_original = (x1, y1, x2, y2)
        self.update_manual_inputs()

    def create_handles(self):
        for h in self.handles.values(): self.canvas.delete(h)
        if not self.rect_id: return
        c = self.canvas.coords(self.rect_id)
        mx = (c[0] + c[2]) / 2
        my = (c[1] + c[3]) / 2
        self.handles = {
            'nw': self._mk_handle(c[0], c[1]), 
            'n':  self._mk_handle(mx,   c[1]),
            'ne': self._mk_handle(c[2], c[1]),
            'w':  self._mk_handle(c[0], my),
            'e':  self._mk_handle(c[2], my),
            'sw': self._mk_handle(c[0], c[3]), 
            's':  self._mk_handle(mx,   c[3]),
            'se': self._mk_handle(c[2], c[3])
        }

    def _mk_handle(self, x, y):
        s = self.HANDLE_SIZE
        return self.canvas.create_rectangle(x-s, y-s, x+s, y+s, fill='white', outline=self.crop_color, width=2)

    def update_handles_pos(self):
        if not self.handles or not self.rect_id: return
        c = self.canvas.coords(self.rect_id)
        s = self.HANDLE_SIZE
        mx = (c[0] + c[2]) / 2
        my = (c[1] + c[3]) / 2
        self.canvas.coords(self.handles['nw'], c[0]-s, c[1]-s, c[0]+s, c[1]+s)
        self.canvas.coords(self.handles['n'],  mx-s,   c[1]-s, mx+s,   c[1]+s)
        self.canvas.coords(self.handles['ne'], c[2]-s, c[1]-s, c[2]+s, c[1]+s)
        self.canvas.coords(self.handles['w'],  c[0]-s, my-s,   c[0]+s, my+s)
        self.canvas.coords(self.handles['e'],  c[2]-s, my-s,   c[2]+s, my+s)
        self.canvas.coords(self.handles['sw'], c[0]-s, c[3]-s, c[0]+s, c[3]+s)
        self.canvas.coords(self.handles['s'],  mx-s,   c[3]-s, mx+s,   c[3]+s)
        self.canvas.coords(self.handles['se'], c[2]-s, c[3]-s, c[2]+s, c[3]+s)

    def move_handles(self, dx, dy):
        for h in self.handles.values(): self.canvas.move(h, dx, dy)

    def is_over_handle(self, x, y, h_id):
        c = self.canvas.coords(h_id)
        return c[0] <= x <= c[2] and c[1] <= y <= c[3]

    def on_mouse_move(self, event):
        if not self.image: return
        cx, cy = self.canvas.canvasx(event.x), self.canvas.canvasy(event.y)
        if self.rect_id:
            for key, h in self.handles.items():
                if self.is_over_handle(cx, cy, h):
                    cursor = 'hand2'
                    if key in ['n', 's']: cursor = 'size_ns'
                    elif key in ['w', 'e']: cursor = 'size_we'
                    elif key in ['nw', 'se']: cursor = 'size_nw_se'
                    elif key in ['ne', 'sw']: cursor = 'size_ne_sw'
                    self.canvas.config(cursor=cursor)
                    return
        self.canvas.config(cursor='fleur' if self.move_mode and self.rect_id else 'cross')

    def open_file(self):
        fp = filedialog.askopenfilename(filetypes=[('Imágenes', '*.png *.jpg *.jpeg *.bmp')])
        if fp: self.load_image(Image.open(fp))

    def paste_clipboard(self):
        try:
            img = ImageGrab.grabclipboard()
            if isinstance(img, Image.Image): self.load_image(img)
            else: messagebox.showerror('Error', 'No hay imagen en el portapapeles')
        except Exception as e: messagebox.showerror('Error', str(e))

    def toggle_move_mode(self, e=None):
        if self.crop_rect_original:
            self.move_mode = not self.move_mode
            self.canvas.config(cursor='fleur' if self.move_mode else 'cross')

    def save_cropped(self):
        if self.cropped_image:
            fp = filedialog.asksaveasfilename(defaultextension='.png', filetypes=[('PNG', '*.png'), ('JPEG', '*.jpg')])
            if fp:
                self.cropped_image.save(fp)
                messagebox.showinfo('Guardado', 'Imagen guardada correctamente')
        else:
            messagebox.showwarning('Aviso', 'No hay imagen recortada')

    def clear_all(self):
        self.canvas.delete('all')
        self.image = None
        self.tk_image = None
        self.crop_rect_original = None
        self.rect_id = None
        self.handles = {}
        self.active_handle = None
        self.cropped_image = None
        self.tk_preview = None
        self.move_mode = False
        self.zoom_scale = 1.0
        
        self.original_res_var.set("-")
        self.crop_res_var.set("-")
        self.manual_w_var.set("")
        self.manual_h_var.set("")
        self.preview_label.config(image='', text="Sin recorte activo")
        if self.btn_copy_ref: self.btn_copy_ref.set_state('disabled')

    def copy_cropped(self):
        if not self.cropped_image: return
        
        try:
            copy_image_to_clipboard(self.cropped_image)
            messagebox.showinfo('Copiado', 'Copiado al portapapeles')
        except DependencyError:
             messagebox.showerror('Error', 'Librería pywin32 no instalada')
        except ClipboardError as e:
            messagebox.showerror('Error', f'Error: {e}')
        except Exception as e:
            messagebox.showerror('Error', f'Error inesperado: {str(e)}')

    def choose_color(self):
        color = colorchooser.askcolor(title="Seleccionar color de recorte", color=self.crop_color)
        if color[1]:
            self.crop_color = color[1]
            self.redraw_image()

    def choose_bg_color(self):
        current_bg = self.canvas.cget('bg')
        color = colorchooser.askcolor(title="Seleccionar color de fondo", color=current_bg)
        if color[1]:
            self.canvas.config(bg=color[1])
            self.canvas_cont.config(bg=color[1])

    def update_manual_inputs(self):
        if not self.crop_rect_original: return
        x1, y1, x2, y2 = self.crop_rect_original
        w = round(abs(x2 - x1))
        h = round(abs(y2 - y1))
        self.manual_w_var.set(str(w))
        self.manual_h_var.set(str(h))

    def drop_image(self, event):
        files = self.root.tk.splitlist(event.data)
        if files:
            fp = files[0]
            try:
                self.load_image(Image.open(fp))
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar la imagen: {e}")
