import tkinter as tk

class RoundedButton(tk.Canvas):
    def __init__(self, parent, width, height, corner_radius, padding, color, text_color, text, command=None, image=None, hover_color=None):
        tk.Canvas.__init__(self, parent, borderwidth=0, relief="flat", highlightthickness=0, bg=parent.cget("bg"))
        self.command = command
        self.color = color
        self.hover_color = hover_color if hover_color else color
        self.text_color = text_color
        self.width = width
        self.height = height
        self.corner_radius = corner_radius
        self.padding = padding
        self.text = text
        self.image = image
        self.state = 'normal'

        self.listbox = None # To prevent unintended reference errors if any
        
        self.configure(width=width, height=height)

        self.rect_id = None
        self.text_id = None
        self.image_id = None

        if self.corner_radius > 0.5 * min(self.width, self.height):
            self.corner_radius = 0.5 * min(self.width, self.height)

        self.bind_events()
        self.draw()

    def bind_events(self):
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def draw(self, event=None):
        self.delete("all")
        r = self.corner_radius
        w = self.width
        h = self.height
        c = self.color if self.state == 'normal' else '#cccccc'
        
        self.rect_id = self._round_rect(0, 0, w, h, r, fill=c, outline=c)

        center_x = w / 2
        center_y = h / 2
        
        text_offset_x = 0
        if self.image:
             self.image_id = self.create_image(center_x - 35, center_y, image=self.image, anchor='center')
             text_offset_x = 15

        self.text_id = self.create_text(center_x + text_offset_x, center_y, text=self.text, fill=self.text_color, font=('Segoe UI', 11, 'bold'))

    def _round_rect(self, x, y, w, h, r, **kwargs):
        points = (x+r, y, x+r, y, x+w-r, y, x+w-r, y, x+w, y, x+w, y+r, x+w, y+r, x+w, y+h-r, x+w, y+h-r, x+w, y+h, x+w-r, y+h, x+w-r, y+h, x+r, y+h, x+r, y+h, x, y+h, x, y+h-r, x, y+h-r, x, y+r, x, y+r, x, y)
        return self.create_polygon(points, **kwargs, smooth=True)

    def _on_press(self, event):
        if self.state == 'disabled': return
        self.move(self.text_id, 1, 1)
        if self.image_id: self.move(self.image_id, 1, 1)

    def _on_release(self, event):
        if self.state == 'disabled': return
        self.move(self.text_id, -1, -1)
        if self.image_id: self.move(self.image_id, -1, -1)
        if self.command:
            self.command()

    def _on_enter(self, event):
        if self.state == 'disabled': return
        self.itemconfig(self.rect_id, fill=self.hover_color, outline=self.hover_color)
        self.config(cursor='hand2')

    def _on_leave(self, event):
        if self.state == 'disabled': return
        self.itemconfig(self.rect_id, fill=self.color, outline=self.color)
        self.config(cursor='arrow')

    def set_state(self, state):
        self.state = state
        self.draw()
