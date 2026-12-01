from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.filechooser import FileChooserIconView
from kivy.clock import Clock
import os
from PIL import Image

# متغیرهای سراسری برای نگهداری مسیر عکس‌ها
selected_path = None
compressed_path = None

# ================= صفحه اول (ورود) =================
class WelcomeScreen(Screen):
    def __init__(self, **kwargs):
        super(WelcomeScreen, self).__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=50, spacing=30)
        
        # عنوان بزرگ (مهندس حسین زارع)
        title = Label(
            text="مهندس حسین زارع", 
            font_size='28sp', 
            bold=True, 
            halign='center',
            color=(0.2, 0.2, 0.2, 1)
        )
        layout.add_widget(title)
        
        # کلید ورود به برنامه
        btn_enter = Button(
            text="ورود به برنامه", 
            font_size='18sp', 
            bold=True,
            background_color=(0.1, 0.6, 0.3, 1),
            size_hint=(1, 0.3)
        )
        btn_enter.bind(on_press=self.go_to_main)
        layout.add_widget(btn_enter)
        
        self.add_widget(layout)

    def go_to_main(self, instance):
        self.manager.current = 'main'

# ================= صفحه دوم (خانه و انتخاب عکس) =================
class MainScreen(Screen):
    def __init__(self, **kwargs):
        super(MainScreen, self).__init__(**kwargs)
        self.layout = BoxLayout(orientation='vertical', padding=30, spacing=20)
        
        # عنوان صفحه
        header = Label(
            text="سیستم کاهش حجم عکس", 
            font_size='20sp', 
            bold=True, 
            size_hint=(1, 0.1),
            color=(0.2, 0.2, 0.2, 1)
        )
        self.layout.add_widget(header)
        
        # خانه مربعی شکل برای انتخاب عکس (به صورت دکمه)
        self.btn_select = Button(
            text="برای کاهش حجم عکس‌تان کلیک کنید", 
            font_size='16sp',
            background_color=(1, 1, 1, 1),
            color=(0.3, 0.3, 0.3, 1)
        )
        self.btn_select.bind(on_press=self.open_file_chooser)
        self.layout.add_widget(self.btn_select)
        
        # کلید شروع عملیات
        btn_start = Button(
            text="شروع عملیات", 
            font_size='16sp', 
            bold=True,
            background_color=(0.1, 0.4, 0.8, 1),
            size_hint=(1, 0.2)
        )
        btn_start.bind(on_press=self.start_compression)
        self.layout.add_widget(btn_start)
        
        # کلید بازگشت به صفحه اصلی
        btn_back = Button(
            text="بازگشت به صفحه اصلی", 
            font_size='14sp',
            background_color=(0.6, 0.6, 0.6, 1),
            size_hint=(1, 0.15)
        )
        btn_back.bind(on_press=self.go_to_welcome)
        self.layout.add_widget(btn_back)
        
        self.add_widget(self.layout)

    def open_file_chooser(self, instance):
        self.manager.current = 'chooser'

    def start_compression(self, instance):
        global selected_path, compressed_path
        if not selected_path or not os.path.exists(selected_path):
            self.btn_select.text = "⚠️ لطفاً ابتدا عکسی انتخاب کنید!"
            return

        try:
            # فشرده‌سازی عکس با کتابخانه Pillow
            img = Image.open(selected_path)
            base_path, ext = os.path.splitext(selected_path)
            compressed_path = f"{base_path}_compressed.jpg"
            
            # ذخیره با کیفیت ۷۰ درصد
            img.convert("RGB").save(compressed_path, "JPEG", quality=70)
            
            # انتقال به صفحه نتیجه
            self.manager.current = 'result'
        except Exception as e:
            self.btn_select.text = f"خطا: {str(e)}"

    def go_to_welcome(self, instance):
        global selected_path
        selected_path = None
        self.btn_select.text = "برای کاهش حجم عکس‌تان کلیک کنید"
        self.manager.current = 'welcome'

    def on_enter(self):
        global selected_path
        if selected_path:
            file_name = os.path.basename(selected_path)
            self.btn_select.text = f"عکس انتخاب شده:\n{file_name}"

# ================= صفحه انتخاب فایل (FileChooser) =================
class ChooserScreen(Screen):
    def __init__(self, **kwargs):
        super(ChooserScreen, self).__init__(**kwargs)
        layout = BoxLayout(orientation='vertical')
        
        # ویجت انتخاب فایل حافظه
        self.file_chooser = FileChooserIconView(
            filters=['*.png', '*.jpg', '*.jpeg', '*.bmp'],
            path="/sdcard/"  # پوشه حافظه داخلی گوشی
        )
        layout.add_widget(self.file_chooser)
        
        # کلید تأیید انتخاب
        btn_confirm = Button(
            text="تأیید و بازگشت", 
            size_hint=(1, 0.15),
            background_color=(0.1, 0.6, 0.3, 1),
            bold=True
        )
        btn_confirm.bind(on_press=self.select_file)
        layout.add_widget(btn_confirm)
        
        self.add_widget(layout)

    def select_file(self, instance):
        global selected_path
        if self.file_chooser.selection:
            selected_path = self.file_chooser.selection[0]
        self.manager.current = 'main'

# ================= صفحه سوم (دریافت عکس فشرده شده) =================
class ResultScreen(Screen):
    def __init__(self, **kwargs):
        super(ResultScreen, self).__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=50, spacing=30)
        
        self.lbl_status = Label(
            text="✅ عکس با موفقیت فشرده شد!", 
            font_size='20sp', 
            bold=True,
            color=(0.1, 0.6, 0.3, 1)
        )
        layout.add_widget(self.lbl_status)
        
        # کلید دریافت (ذخیره نهایی)
        btn_download = Button(
            text="دریافت (ذخیره در گوشی)", 
            font_size='16sp', 
            bold=True,
            background_color=(0.1, 0.6, 0.3, 1),
            size_hint=(1, 0.3)
        )
        btn_download.bind(on_press=self.save_image)
        layout.add_widget(btn_download)
        
        # کلید بازگشت به صفحه اصلی
        btn_back = Button(
            text="بازگشت به صفحه اصلی", 
            font_size='14sp',
            background_color=(0.6, 0.6, 0.6, 1),
            size_hint=(1, 0.25)
        )
        btn_back.bind(on_press=self.go_to_main)
        layout.add_widget(btn_back)
        
        self.add_widget(layout)

    def save_image(self, instance):
        global compressed_path
        if compressed_path and os.path.exists(compressed_path):
            self.lbl_status.text = f"فایل ذخیره شد در:\n{compressed_path}"
        else:
            self.lbl_status.text = "فایلی برای دریافت وجود ندارد!"

    def go_to_main(self, instance):
        self.manager.current = 'main'

# ================= مدیریت کلی اپلیکیشن =================
class ImageCompressorApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(WelcomeScreen(name='welcome'))
        sm.add_widget(MainScreen(name='main'))
        sm.add_widget(ChooserScreen(name='chooser'))
        sm.add_widget(ResultScreen(name='result'))
        return sm

if __name__ == '__main__':
    ImageCompressorApp().run()

0

