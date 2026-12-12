import tkinter as tk
from tkinter import filedialog, messagebox, font
import random
import sys

import os
try:
    from PIL import ImageGrab, Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class PaintApp:
    def __init__(self, root):
        self.root = root
        self.is_macos = sys.platform == "darwin"
        self.root_bg = "#e6e6e6" if self.is_macos else "#d9d9d9"
        self.panel_bg = "#f3f3f3" if self.is_macos else "#f0f0f0"
        self.panel_alt = "#dfe0e5" if self.is_macos else "#d9d9d9"
        self.text_fg = "#1d1d1d" if self.is_macos else "#333333"
        self.root.title("Drawing Tool")
        self.root.geometry("1400x850")
        self.root.minsize(1200, 800)
        self.root.configure(bg=self.root_bg)
        self.root.option_add("*Foreground", self.text_fg)
        self.root.option_add("*Background", self.panel_bg)
        self.root.option_add("*Entry.background", "#ffffff")
        self.root.option_add("*Entry.foreground", "#111111")
        self.root.option_add("*Button.foreground", self.text_fg)
        self.root.option_add("*Button.background", self.panel_bg)
        self.root.option_add("*Button.activeBackground", self.panel_alt)
        self.root.option_add("*Button.activeForeground", self.text_fg)
        self.root.option_add("*Button.highlightThickness", "0")
        self.root.option_add("*Button.borderWidth", "0")
        self.root.option_add("*Label.foreground", self.text_fg)
        self.root.option_add("*Radiobutton.foreground", self.text_fg)
        self.root.option_add("*Radiobutton.selectColor", "#111111")
        self.root.option_add("*Checkbutton.foreground", self.text_fg)
        self.root.option_add("*Checkbutton.selectColor", "#111111")
        self.root.option_add("*Menu.background", "#ffffff")
        self.root.option_add("*Menu.foreground", self.text_fg)
        self.root.option_add("*Menu.activeBackground", self.panel_alt)
        self.root.option_add("*Menu.activeForeground", self.text_fg)

        self.current_color = "#000000"
        self.brush_size = 8
        self.tool = tk.StringVar(value="pencil")
        self.fill_shapes = tk.BooleanVar(value=False)
        self.font_family = tk.StringVar(value="SF Pro Display" if self.is_macos else "Segoe UI")
        self.font_size = tk.IntVar(value=18)
        self.start_x = None
        self.start_y = None
        self.last_x = None
        self.last_y = None
        self.preview_id = None
        self.text_input = None
        self.text_input_window = None
        self.current_action_ids = []
        self.undo_stack = []
        self.selected_items = []
        self.selection_rect = None
        self.copy_buffer = None
        self.selection_dragging = False
        self.selection_drag_start = None
        self.text_frame = None
        self.text_widget = None
        self.text_window = None
        self.text_resizing = False
        self.text_resize_start = None
        self.text_box_orig_size = None
        self.clear_confirming = False
        self.clear_warning_label = None
        self.clear_revert_timer = None
        self.status_messages = [
            "Create something awesome today!",
            "Use Select to move your drawing around.",
            "Text keeps the selected color.",
            "Paste will drop your selection at the top-left.",
            "Try the spray tool for a stippled effect.",
            "Hit Clear Canvas to start fresh. Maybe save first, though.",
            "You can use select to easily delete sections at a time!",
            "Save your art with the Save as PNG button.",
        ]

        self.create_widgets()
        self.attach_events()
        # Confirm before closing the window
        self.root.protocol("WM_DELETE_WINDOW", self.on_close_request)

    def create_widgets(self):
        control_frame = tk.Frame(self.root, bg=self.panel_bg, bd=2, relief="groove")
        control_frame.pack(side="left", fill="y", padx=6, pady=6)
        control_frame.pack_propagate(False)

        title = tk.Label(control_frame, text="Mini Paint", font=(self.font_family.get() or "SF Pro Display", 16, "bold"), bg=self.panel_bg, fg=self.text_fg)
        title.pack(anchor="w", pady=(8, 12), padx=8, fill="x")

        tool_frame = tk.Frame(control_frame, bg=self.panel_bg)
        tool_frame.pack(fill="x", padx=8, pady=(0, 8))

        left_tool_column = tk.Frame(tool_frame, bg=self.panel_bg)
        left_tool_column.pack(side="left", fill="both", expand=True, padx=(0, 4))

        right_tool_column = tk.Frame(tool_frame, bg=self.panel_bg)
        right_tool_column.pack(side="left", fill="both", expand=True, padx=(4, 0))

        tk.Label(left_tool_column, text="Tools", bg=self.panel_bg, fg=self.text_fg, font=(self.font_family.get() or "SF Pro Display", 12, "underline")).pack(anchor="w")
        tools = [
            ("Pencil", "pencil"),
            ("Brush", "brush"),
            ("Spray", "spray"),
            ("Eraser", "eraser"),
        ]
        for text, value in tools:
            tk.Radiobutton(
                left_tool_column,
                text=text,
                value=value,
                variable=self.tool,
                bg=self.panel_bg,
                fg=self.text_fg,
                anchor="w",
                width=15,
                selectcolor=self.panel_alt,
            ).pack(padx=4, pady=2, anchor="w")

        tk.Label(right_tool_column, text="Tools", bg=self.panel_bg, fg=self.text_fg, font=(self.font_family.get() or "SF Pro Display", 12, "underline")).pack(anchor="w")
        tools2 = [
            ("Select", "select"),
            ("Line", "line"),
            ("Rectangle", "rect"),
            ("Circle", "oval"),
            ("Text", "text"),
        ]
        for text, value in tools2:
            tk.Radiobutton(
                right_tool_column,
                text=text,
                value=value,
                variable=self.tool,
                bg=self.panel_bg,
                fg=self.text_fg,
                anchor="w",
                width=15,
                selectcolor=self.panel_alt,
            ).pack(padx=4, pady=2, anchor="w")

        tk.Checkbutton(
            control_frame,
            text="Fill shapes",
            variable=self.fill_shapes,
            bg=self.panel_bg,
            fg=self.text_fg,
            anchor="w",
            width=15,
            selectcolor=self.panel_alt,
        ).pack(padx=8, pady=(6, 10), anchor="w")

        tk.Label(control_frame, text="Thickness", bg=self.panel_bg, fg=self.text_fg, font=(self.font_family.get() or "SF Pro Display", 12, "underline")).pack(anchor="w", padx=8)
        self.size_slider = tk.Scale(
            control_frame,
            from_=1,
            to=50,
            orient="horizontal",
            bg=self.panel_bg,
            fg=self.text_fg,
            command=self.update_thickness,
        )
        self.size_slider.set(self.brush_size)
        self.size_slider.pack(fill="x", padx=8, pady=(0, 10))

        tk.Label(control_frame, text="Color", bg=self.panel_bg, fg=self.text_fg, font=(self.font_family.get() or "SF Pro Display", 12, "underline")).pack(anchor="w", padx=8)
        preset_colors = [
            "#000000",
            "#FF0000",
            "#00A000",
            "#0000FF",
            "#FFFF00",
            "#FF00FF",
            "#00FFFF",
            "#8B4513",
            "#FF8C00",
            "#808080",
        ]
        palette_frame = tk.Frame(control_frame, bg=self.panel_bg)
        palette_frame.pack(padx=8, pady=(4, 10), fill="x")
        for color in preset_colors:
            swatch = tk.Label(
                palette_frame,
                bg=color,
                width=4,
                height=1,
                bd=0,
                highlightthickness=0,
                relief="flat",
                padx=0,
                pady=0,
            )
            swatch.bind("<Button-1>", lambda event, c=color: self.set_color(c))
            swatch.pack(side="left", padx=2, pady=2)

        hex_frame = tk.Frame(control_frame, bg=self.panel_bg)
        hex_frame.pack(fill="x", padx=8, pady=(0, 10))
        self.hex_entry = tk.Entry(hex_frame, width=10, font=(self.font_family.get() or "SF Pro Display", 11), bg="#ffffff", fg="#111111")
        self.hex_entry.insert(0, self.current_color)
        self.hex_entry.pack(side="left", expand=True, fill="x")
        set_btn = tk.Button(hex_frame, text="Set", command=self.apply_hex_color)
        self.configure_button(set_btn, bg="#e8ebf0", fg=self.text_fg, active_bg="#dfe3ec", active_fg=self.text_fg)
        set_btn.pack(side="left", padx=(6, 0))

        self.color_preview = tk.Label(control_frame, text="      ", bg=self.current_color, bd=2, relief="sunken", fg=self.text_fg)
        self.color_preview.pack(padx=8, pady=(0, 10), fill="x")

        tk.Label(control_frame, text="Font", bg=self.panel_bg, fg=self.text_fg, font=(self.font_family.get() or "SF Pro Display", 12, "underline")).pack(anchor="w", padx=8)
        font_choices = ["SF Pro Display", "Helvetica Neue", "Arial", "Courier", "Times New Roman", "Verdana"] if self.is_macos else ["Segoe UI", "Arial", "Courier", "Times New Roman", "Verdana"]
        font_frame = tk.Frame(control_frame, bg=self.panel_bg)
        font_frame.pack(fill="x", padx=8, pady=(4, 10))
        option_menu = tk.OptionMenu(font_frame, self.font_family, *font_choices)
        option_menu.config(bg=self.panel_bg, fg=self.text_fg, activebackground=self.panel_alt, activeforeground=self.text_fg)
        option_menu.pack(fill="x")
        tk.Spinbox(
            font_frame,
            from_=8,
            to=72,
            textvariable=self.font_size,
            width=5,
            font=(self.font_family.get() or "SF Pro Display", 10),
            bg="#ffffff",
            fg=self.text_fg,
        ).pack(pady=(4, 0), anchor="w")

        save_btn = tk.Button(control_frame, text="Save as PNG", command=self.save_as_png, width=16)
        self.configure_button(save_btn, bg="#e8ebf0", fg=self.text_fg, active_bg="#dfe3ec", active_fg=self.text_fg)
        save_btn.pack(padx=8, pady=(4, 6))

        self.clear_button = tk.Button(
            control_frame,
            text="Clear Canvas",
            command=self.on_clear_click,
            width=16,
        )
        self.configure_button(self.clear_button, bg="#e8ebf0", fg=self.text_fg, active_bg="#dfe3ec", active_fg=self.text_fg)
        self.clear_button.pack(padx=8, pady=(0, 6))

        self.status_label = tk.Label(
            control_frame,
            text=random.choice(self.status_messages),
            wraplength=220,
            justify="left",
            bg=self.panel_bg,
            fg=self.text_fg,
        )
        self.status_label.pack(padx=8, pady=(10, 4), anchor="w", fill="x")

        self.canvas = tk.Canvas(self.root, bg="white", bd=2, relief="sunken")
        self.canvas.pack(side="right", expand=True, fill="both", padx=6, pady=6)

    def attach_events(self):
        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_paint)
        self.canvas.bind("<ButtonRelease-1>", self.on_button_release)
        self.root.bind("<Control-z>", lambda event: self.undo())
        self.root.bind("<Control-Z>", lambda event: self.undo())
        self.root.bind("<Control-c>", lambda event: self.copy_selection())
        self.root.bind("<Control-C>", lambda event: self.copy_selection())
        self.root.bind("<Control-v>", lambda event: self.paste_selection())
        self.root.bind("<Control-V>", lambda event: self.paste_selection())
        self.root.bind("<Delete>", lambda event: self.delete_selection())
        self.root.bind("<BackSpace>", lambda event: self.delete_selection())
        self.hex_entry.bind("<Return>", lambda event: self.apply_hex_color())

    def configure_button(self, button, *, bg, fg=None, active_bg=None, active_fg=None):
        if fg is None:
            fg = self.text_fg
        if active_bg is None:
            active_bg = bg
        if active_fg is None:
            active_fg = fg
        button.configure(
            bg=bg,
            fg=fg,
            activebackground=active_bg,
            activeforeground=active_fg,
            highlightbackground=bg,
            highlightcolor=bg,
            highlightthickness=0,
            borderwidth=0,
            relief="flat",
            bd=0,
            padx=0,
            pady=0,
        )

    def update_thickness(self, value):
        self.brush_size = int(value)

    def set_color(self, color):
        self.current_color = color
        self.hex_entry.delete(0, tk.END)
        self.hex_entry.insert(0, color)
        self.color_preview.configure(bg=color)

    def apply_hex_color(self):
        text = self.hex_entry.get().strip()
        if text and (text.startswith("#") and len(text) in (4, 7)):
            try:
                self.root.winfo_rgb(text)
                self.set_color(text)
            except tk.TclError:
                messagebox.showwarning("Invalid Color", "Enter a valid hex color like #FF0000.")

    def clear_canvas(self):
        self.canvas.delete("all")

    def on_clear_click(self):
        if not self.clear_confirming:
            self.clear_confirming = True
            self.configure_button(
                self.clear_button,
                bg="#ff4d4d",
                fg="white",
                active_bg="#ff6666",
                active_fg="white",
            )
            self.clear_button.config(text="Confirm?")
            if self.clear_warning_label is None:
                self.clear_warning_label = tk.Label(
                    self.clear_button.master,
                    text="You might want to save it before deletion!",
                    fg="#cc0000",
                    bg=self.panel_bg,
                    font=(self.font_family.get() or "SF Pro Display", 10, "bold"),
                    anchor="w",
                )
                self.clear_warning_label.pack(padx=8, pady=(0, 8), anchor="w")
            if self.clear_revert_timer is not None:
                self.root.after_cancel(self.clear_revert_timer)
            self.clear_revert_timer = self.root.after(5000, self.revert_clear_state)
        else:
            self.canvas.delete("all")
            self.revert_clear_state()

    def revert_clear_state(self):
        if self.clear_revert_timer is not None:
            self.root.after_cancel(self.clear_revert_timer)
            self.clear_revert_timer = None
        self.clear_confirming = False
        button_bg = "#e8ebf0" if self.is_macos else "SystemButtonFace"
        self.clear_button.config(text="Clear Canvas")
        self.configure_button(self.clear_button, bg=button_bg, fg=self.text_fg, active_bg="#dfe3ec", active_fg=self.text_fg)
        if self.clear_warning_label is not None:
            self.clear_warning_label.destroy()
            self.clear_warning_label = None


    def on_button_press(self, event):
        tool = self.tool.get()
        self.start_x = event.x
        self.start_y = event.y
        self.last_x = event.x
        self.last_y = event.y
        self.current_action_ids = []
        if self.text_widget and not self.is_click_within_text_box(event.x, event.y):
            self.place_text()
        if tool == "text":
            if self.text_widget:
                if self.is_click_within_text_box(event.x, event.y):
                    return
                self.open_text_input(event.x, event.y)
            else:
                self.open_text_input(event.x, event.y)
            return
        if tool == "select":
            if self.selected_items and self.is_point_in_selection(event.x, event.y):
                self.selection_dragging = True
                self.selection_drag_start = (event.x, event.y)
            else:
                self.clear_selection()
                self.show_selection_rect(event.x, event.y)
            return
        if tool == "spray":
            self.spray_at(event.x, event.y)
        elif tool == "eraser":
            self.draw_line(event.x, event.y, event.x, event.y, fill="white", width=self.brush_size)
        elif tool == "pencil":
            self.draw_line(event.x, event.y, event.x, event.y, fill=self.current_color, width=max(1, self.brush_size // 2))
        elif tool == "brush":
            self.draw_line(event.x, event.y, event.x, event.y, fill=self.current_color, width=self.brush_size)

    def on_paint(self, event):
        tool = self.tool.get()
        if tool == "spray":
            self.spray_at(event.x, event.y)
        elif tool == "eraser":
            self.draw_line(self.last_x, self.last_y, event.x, event.y, fill="white", width=self.brush_size)
        elif tool == "pencil":
            self.draw_line(self.last_x, self.last_y, event.x, event.y, fill=self.current_color, width=max(1, self.brush_size // 2))
        elif tool == "brush":
            self.draw_line(self.last_x, self.last_y, event.x, event.y, fill=self.current_color, width=self.brush_size, capstyle="round")
        elif tool == "select":
            if self.selection_dragging and self.selected_items:
                dx = event.x - self.selection_drag_start[0]
                dy = event.y - self.selection_drag_start[1]
                if dx or dy:
                    self.move_selection_by(dx, dy)
                    self.selection_drag_start = (event.x, event.y)
            else:
                self.show_selection_rect(event.x, event.y)
        elif tool in ("line", "rect", "oval"):
            self.show_preview(event.x, event.y)
        self.last_x = event.x
        self.last_y = event.y

    def on_button_release(self, event):
        tool = self.tool.get()
        if tool == "select":
            if self.selection_dragging:
                self.selection_dragging = False
                self.selection_drag_start = None
            else:
                self.finish_selection(event.x, event.y)
        else:
            if tool == "line":
                item = self.canvas.create_line(
                    self.start_x,
                    self.start_y,
                    event.x,
                    event.y,
                    fill=self.current_color,
                    width=self.brush_size,
                    capstyle="round",
                )
                self.push_action([item])
            elif tool == "rect":
                item = self.canvas.create_rectangle(
                    self.start_x,
                    self.start_y,
                    event.x,
                    event.y,
                    outline=self.current_color,
                    fill=self.current_color if self.fill_shapes.get() else "",
                    width=self.brush_size,
                )
                self.push_action([item])
            elif tool == "oval":
                item = self.canvas.create_oval(
                    self.start_x,
                    self.start_y,
                    event.x,
                    event.y,
                    outline=self.current_color,
                    fill=self.current_color if self.fill_shapes.get() else "",
                    width=self.brush_size,
                )
                self.push_action([item])
            elif tool in ("pencil", "brush", "eraser", "spray"):
                if self.current_action_ids:
                    self.push_action(list(self.current_action_ids))
            self.remove_preview()
        self.start_x = None
        self.start_y = None
        self.last_x = None
        self.last_y = None

    def show_preview(self, x, y):
        self.remove_preview()
        tool = self.tool.get()
        if tool == "line":
            self.preview_id = self.canvas.create_line(
                self.start_x,
                self.start_y,
                x,
                y,
                fill=self.current_color,
                width=self.brush_size,
                dash=(4, 2),
            )
        elif tool == "rect":
            self.preview_id = self.canvas.create_rectangle(
                self.start_x,
                self.start_y,
                x,
                y,
                outline=self.current_color,
                dash=(4, 2),
            )
        elif tool == "oval":
            self.preview_id = self.canvas.create_oval(
                self.start_x,
                self.start_y,
                x,
                y,
                outline=self.current_color,
                dash=(4, 2),
            )

    def show_selection_rect(self, x, y):
        self.remove_selection_rect()
        self.selection_rect = self.canvas.create_rectangle(
            self.start_x,
            self.start_y,
            x,
            y,
            outline="black",
            dash=(3, 3),
            width=1,
        )

    def remove_selection_rect(self):
        if self.selection_rect is not None:
            self.canvas.delete(self.selection_rect)
            self.selection_rect = None

    def remove_preview(self):
        if self.preview_id is not None:
            self.canvas.delete(self.preview_id)
            self.preview_id = None

    def draw_line(self, x1, y1, x2, y2, **options):
        item = self.canvas.create_line(x1, y1, x2, y2, smooth=True, **options)
        self.current_action_ids.append(item)

    def spray_at(self, x, y):
        area = self.brush_size * 2
        for _ in range(self.brush_size * 3):
            offset_x = random.randint(-area, area)
            offset_y = random.randint(-area, area)
            distance = offset_x * offset_x + offset_y * offset_y
            if distance <= area * area:
                item = self.canvas.create_oval(
                    x + offset_x,
                    y + offset_y,
                    x + offset_x + 1,
                    y + offset_y + 1,
                    fill=self.current_color,
                    outline=self.current_color,
                )
                self.current_action_ids.append(item)

    def open_text_input(self, x, y):
        self.cancel_text_input()
        self.text_frame = tk.Frame(self.root, bd=1, relief="solid", bg="white")
        self.text_widget = tk.Text(
            self.text_frame,
            wrap="word",
            undo=True,
            font=(self.font_family.get(), self.font_size.get()),
            bd=0,
            highlightthickness=0,
        )
        self.text_widget.pack(expand=True, fill="both")
        grip = tk.Label(self.text_frame, text="◢", cursor="size_nw_se", bg="#e0e0e0")
        grip.pack(side="bottom", anchor="se")
        grip.bind("<ButtonPress-1>", self.start_text_resize)
        grip.bind("<B1-Motion>", self.resize_text_box)
        grip.bind("<ButtonRelease-1>", self.stop_text_resize)
        self.text_window = self.canvas.create_window(x, y, anchor="nw", window=self.text_frame, width=260, height=140)
        self.text_widget.focus_set()
        self.text_widget.bind("<Escape>", lambda event: self.cancel_text_input())
        self.text_widget.bind("<FocusOut>", lambda event: self.place_text())

    def place_text(self):
        if not self.text_widget:
            return
        text = self.text_widget.get("1.0", "end-1c")
        if text.strip():
            x, y = self.canvas.coords(self.text_window)
            width = self.canvas.itemcget(self.text_window, "width")
            try:
                width = int(float(width))
            except Exception:
                width = None
            item = self.canvas.create_text(
                x,
                y,
                text=text,
                fill=self.current_color,
                anchor="nw",
                font=(self.font_family.get(), self.font_size.get()),
                width=width,
            )
            self.push_action([item])
        self.cancel_text_input()

    def cancel_text_input(self):
        if self.text_window is not None:
            try:
                self.canvas.delete(self.text_window)
            except tk.TclError:
                pass
            self.text_window = None
        if self.text_frame is not None:
            self.text_frame.destroy()
            self.text_frame = None
        if self.text_widget is not None:
            self.text_widget = None
        self.text_resizing = False
        self.text_resize_start = None
        self.text_box_orig_size = None

    def is_click_within_text_box(self, x, y):
        if self.text_window is None:
            return False
        coords = self.canvas.coords(self.text_window)
        if not coords or len(coords) < 2:
            return False
        x0, y0 = coords[0], coords[1]
        width = self.canvas.itemcget(self.text_window, "width")
        height = self.canvas.itemcget(self.text_window, "height")
        try:
            width = int(float(width))
            height = int(float(height))
        except Exception:
            return False
        return x0 <= x <= x0 + width and y0 <= y <= y0 + height

    def start_text_resize(self, event):
        if self.text_window is None:
            return
        self.text_resizing = True
        self.text_resize_start = (event.x_root, event.y_root)
        width = self.canvas.itemcget(self.text_window, "width")
        height = self.canvas.itemcget(self.text_window, "height")
        try:
            width = int(float(width))
            height = int(float(height))
        except Exception:
            width, height = 260, 140
        self.text_box_orig_size = (width, height)

    def resize_text_box(self, event):
        if not self.text_resizing or self.text_window is None or self.text_box_orig_size is None:
            return
        dx = event.x_root - self.text_resize_start[0]
        dy = event.y_root - self.text_resize_start[1]
        new_width = max(80, self.text_box_orig_size[0] + dx)
        new_height = max(40, self.text_box_orig_size[1] + dy)
        self.canvas.itemconfig(self.text_window, width=new_width, height=new_height)

    def stop_text_resize(self, event):
        self.text_resizing = False
        self.text_resize_start = None
        self.text_box_orig_size = None

    def save_as_png(self):
        if not PIL_AVAILABLE:
            messagebox.showwarning(
                "Pillow Missing",
                "Pillow is required to save PNG files. Install it with `pip install pillow`.",
            )
            return

        self.root.update_idletasks()
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png")],
            title="Save as PNG",
        )
        if not path:
            return
        try:
            image = self.canvas_to_image()
            image.save(path, "PNG")
            messagebox.showinfo("Saved", f"Canvas saved to {path}")
        except Exception as exc:
            messagebox.showerror("Save Error", f"Could not save image:\n{exc}")

    def canvas_to_image(self):
        # Render the tkinter canvas drawing to a PIL Image (canvas-only, not a screen grab)
        self.root.update_idletasks()
        w = max(1, self.canvas.winfo_width())
        h = max(1, self.canvas.winfo_height())
        image = Image.new("RGBA", (w, h), "WHITE")
        draw = ImageDraw.Draw(image)

        def pil_font_from_size(size):
            # Try common system fonts, fall back to default bitmap font
            try:
                if os.name == 'nt':
                    possible = [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
                else:
                    possible = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/freefont/FreeSans.ttf"]
                for p in possible:
                    if os.path.exists(p):
                        return ImageFont.truetype(p, size)
            except Exception:
                pass
            return ImageFont.load_default()

        # Iterate canvas items in stacking order
        for item_id in self.canvas.find_all():
            item_type = self.canvas.type(item_id)
            try:
                item_data = self.capture_item(item_id)
            except Exception:
                item_data = None
            if not item_data:
                continue
            coords = item_data.get("coords", [])
            opts = item_data.get("options", {})

            if item_type == "line":
                if len(coords) >= 4:
                    line_coords = [(coords[i], coords[i+1]) for i in range(0, len(coords), 2)]
                    fill = opts.get("fill") or opts.get("outline") or "#000000"
                    width = int(float(opts.get("width", 1))) if opts.get("width") not in (None, "") else 1
                    draw.line(line_coords, fill=fill, width=width)
            elif item_type == "rectangle":
                if len(coords) >= 4:
                    x1, y1, x2, y2 = coords[0], coords[1], coords[2], coords[3]
                    fill = opts.get("fill") if opts.get("fill") not in (None, "") else None
                    outline = opts.get("outline") or opts.get("fill")
                    width = int(float(opts.get("width", 1))) if opts.get("width") not in (None, "") else 1
                    if fill:
                        draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)
                    else:
                        # simulate stroke width by drawing multiple rectangles if needed
                        draw.rectangle([x1, y1, x2, y2], outline=outline)
            elif item_type == "oval":
                if len(coords) >= 4:
                    x1, y1, x2, y2 = coords[0], coords[1], coords[2], coords[3]
                    fill = opts.get("fill") if opts.get("fill") not in (None, "") else None
                    outline = opts.get("outline") or opts.get("fill")
                    if fill:
                        draw.ellipse([x1, y1, x2, y2], fill=fill, outline=outline)
                    else:
                        draw.ellipse([x1, y1, x2, y2], outline=outline)
            elif item_type == "text":
                if len(coords) >= 2:
                    x, y = coords[0], coords[1]
                    text = opts.get("text") or ""
                    fill = opts.get("fill") or "#000000"
                    # choose font size from stored options or fall back
                    try:
                        fs = int(self.font_size.get())
                    except Exception:
                        fs = 12
                    font = pil_font_from_size(fs)
                    draw.text((x, y), text, fill=fill, font=font)

        return image

    def push_action(self, item_ids, deleted_items=None):
        if item_ids:
            self.undo_stack.append({
                "items": item_ids,
                "deleted_items": deleted_items,
            })

    def undo(self):
        if not self.undo_stack:
            return
        action = self.undo_stack.pop()
        if action.get("deleted_items"):
            for saved in action["deleted_items"]:
                self.restore_item(saved)
        for item_id in action["items"]:
            try:
                self.canvas.delete(item_id)
            except tk.TclError:
                pass

    def delete_selection(self):
        if not self.selected_items:
            return
        deleted_items = [self.capture_item(item_id) for item_id in self.selected_items if self.canvas.type(item_id)]
        self.push_action(self.selected_items.copy(), deleted_items=deleted_items)
        for item_id in self.selected_items:
            try:
                self.canvas.delete(item_id)
            except tk.TclError:
                pass
        self.clear_selection()

    def copy_selection(self):
        if not self.selected_items:
            return
        self.copy_buffer = [self.capture_item(item_id) for item_id in self.selected_items if self.canvas.type(item_id)]
        self.clear_selection()

    def paste_selection(self):
        if not self.copy_buffer:
            return
        min_x, min_y = None, None
        for item_data in self.copy_buffer:
            if item_data:
                for i, coord in enumerate(item_data["coords"]):
                    if i % 2 == 0:
                        min_x = coord if min_x is None else min(min_x, coord)
                    else:
                        min_y = coord if min_y is None else min(min_y, coord)
        if min_x is None or min_y is None:
            return

        dx = 10 - min_x
        dy = 10 - min_y
        pasted_ids = []
        for item_data in self.copy_buffer:
            if item_data:
                new_id = self.create_item_from_data(item_data, dx, dy)
                if new_id:
                    pasted_ids.append(new_id)
        if pasted_ids:
            self.push_action(pasted_ids)
            self.selected_items = pasted_ids
            self.update_selection_rect_from_items()

    def capture_item(self, item_id):
        if not self.canvas.type(item_id):
            return None
        item_type = self.canvas.type(item_id)
        coords = self.canvas.coords(item_id)
        options = {}
        for key, value in self.canvas.itemconfig(item_id).items():
            option_name = key.lstrip("-")
            options[option_name] = value[-1] if isinstance(value, tuple) else value
        return {"type": item_type, "coords": coords, "options": options}

    def create_item_from_data(self, item_data, dx=0, dy=0):
        item_type = item_data["type"]
        coords = [coord + (dx if i % 2 == 0 else dy) for i, coord in enumerate(item_data["coords"])]
        options = item_data["options"].copy()
        options.pop("activefill", None)
        options.pop("disabledfill", None)
        options.pop("state", None)
        options.pop("tags", None)
        if item_type == "line":
            return self.canvas.create_line(*coords, **options)
        elif item_type == "rectangle":
            return self.canvas.create_rectangle(*coords, **options)
        elif item_type == "oval":
            return self.canvas.create_oval(*coords, **options)
        elif item_type == "text":
            return self.canvas.create_text(*coords, **options)
        return None

    def restore_item(self, item_data):
        item_type = item_data["type"]
        coords = item_data["coords"]
        options = item_data["options"].copy()
        # Remove internal-only keys
        options.pop("activefill", None)
        options.pop("disabledfill", None)
        options.pop("state", None)
        options.pop("tags", None)
        if item_type == "line":
            self.canvas.create_line(*coords, **options)
        elif item_type == "rectangle":
            self.canvas.create_rectangle(*coords, **options)
        elif item_type == "oval":
            self.canvas.create_oval(*coords, **options)
        elif item_type == "text":
            self.canvas.create_text(*coords, **options)
        elif item_type == "image":
            pass

    def clear_selection(self):
        self.selected_items = []
        self.remove_selection_rect()

    def is_point_in_selection(self, x, y):
        if not self.selection_rect:
            return False
        x1, y1, x2, y2 = self.canvas.coords(self.selection_rect)
        x1, x2 = sorted((x1, x2))
        y1, y2 = sorted((y1, y2))
        return x1 <= x <= x2 and y1 <= y <= y2

    def move_selection_by(self, dx, dy):
        if not self.selected_items:
            return
        for item_id in self.selected_items:
            try:
                self.canvas.move(item_id, dx, dy)
            except tk.TclError:
                pass
        self.update_selection_rect_from_items()

    def update_selection_rect_from_items(self):
        if not self.selected_items:
            self.remove_selection_rect()
            return
        x1 = y1 = float('inf')
        x2 = y2 = float('-inf')
        for item_id in self.selected_items:
            coords = self.canvas.bbox(item_id)
            if not coords:
                continue
            ix1, iy1, ix2, iy2 = coords
            x1 = min(x1, ix1)
            y1 = min(y1, iy1)
            x2 = max(x2, ix2)
            y2 = max(y2, iy2)
        if x1 == float('inf') or y1 == float('inf'):
            self.remove_selection_rect()
            return
        if self.selection_rect:
            self.canvas.coords(self.selection_rect, x1, y1, x2, y2)
        else:
            self.selection_rect = self.canvas.create_rectangle(
                x1,
                y1,
                x2,
                y2,
                outline="black",
                dash=(3, 3),
                width=1,
            )

    def finish_selection(self, x, y):
        self.remove_selection_rect()
        if self.start_x is None or self.start_y is None:
            return
        x1, x2 = sorted((self.start_x, x))
        y1, y2 = sorted((self.start_y, y))
        self.selection_rect = self.canvas.create_rectangle(
            x1,
            y1,
            x2,
            y2,
            outline="black",
            dash=(3, 3),
            width=1,
        )
        self.selected_items = []
        for item_id in self.canvas.find_all():
            if item_id == self.selection_rect:
                continue
            coords = self.canvas.bbox(item_id)
            if not coords:
                continue
            ix1, iy1, ix2, iy2 = coords
            if ix1 >= x1 and iy1 >= y1 and ix2 <= x2 and iy2 <= y2:
                self.selected_items.append(item_id)

    def on_close_request(self):
        dlg = tk.Toplevel(self.root)
        dlg.title("Confirm Exit?")
        dlg.transient(self.root)
        dlg.resizable(False, False)
        dlg.grab_set()

        message = tk.Label(dlg, text="Make sure to save your work before you close the window!", wraplength=360, justify="left")
        message.pack(padx=16, pady=(12, 8))

        btn_frame = tk.Frame(dlg)
        btn_frame.pack(padx=16, pady=(0, 12))

        confirm_btn = tk.Button(
            btn_frame,
            text="Confirm? This will delete your work if not saved!",
            bg="#ff4d4d",
            fg="white",
            activebackground="#ff6666",
            activeforeground="white",
            highlightbackground="#d62828",
            highlightcolor="#d62828",
            bd=1,
            relief="raised",
            command=lambda: self.root.destroy(),
        )
        confirm_btn.pack(side="left", padx=(0, 8))

        cancel_btn = tk.Button(btn_frame, text="Never mind, I'll keep working.", command=dlg.destroy)
        self.configure_button(cancel_btn, bg="#f2f2f2", fg=self.text_fg, active_bg="#e3e3e3", active_fg=self.text_fg)
        cancel_btn.pack(side="left")

        # Center dialog over main window
        self.root.update_idletasks()
        dlg.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - dlg.winfo_width()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - dlg.winfo_height()) // 2
        dlg.geometry(f"+{x}+{y}")
        dlg.protocol("WM_DELETE_WINDOW", dlg.destroy)
        dlg.wait_window()


if __name__ == "__main__":
    root = tk.Tk()
    PaintApp(root)
    root.mainloop()
