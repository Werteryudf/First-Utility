import requests
import base64
import sys
import io
import os
from PIL import ImageGrab, Image
import tkinter as tk
from dotenv import load_dotenv


load_dotenv()


API_KEY = os.getenv("IMGBB_API_KEY")
UPLOAD_URL = "https://api.imgbb.com/1/upload"


class ScreenshotSelector:
    def __init__(self):
        self.root = tk.Tk()
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-alpha', 0.2)
        self.root.configure(bg='black')
        self.root.attributes('-topmost', True)

        self.canvas = tk.Canvas(self.root, cursor="cross", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.start_x = None
        self.start_y = None
        self.rect = None
        self.selection = None

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.root.bind("<Escape>", lambda e: self.cancel())


        instruction = tk.Label(
            self.root,
            text="Выделите область мышью | ESC - отмена",
            bg='yellow',
            fg='black',
            font=('Arial', 14, 'bold'),
            padx=10,
            pady=5
        )
        instruction.place(relx=0.5, rely=0.02, anchor='n')

    def on_press(self, event):
        self.start_x = event.x
        self.start_y = event.y

        if self.rect:
            self.canvas.delete(self.rect)

        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y,
            outline='blue', width=3
        )

    def on_drag(self, event):
        cur_x = event.x
        cur_y = event.y

        self.canvas.coords(self.rect, self.start_x, self.start_y, cur_x, cur_y)

    def on_release(self, event):
        end_x = event.x
        end_y = event.y

        x1 = min(self.start_x, end_x)
        y1 = min(self.start_y, end_y)
        x2 = max(self.start_x, end_x)
        y2 = max(self.start_y, end_y)

        self.selection = (x1, y1, x2, y2)
        self.root.withdraw()
        self.root.after(100, self.root.quit)

    def cancel(self):
        self.selection = None
        self.root.quit()

    def get_selection(self):
        self.root.mainloop()
        self.root.destroy()
        return self.selection


def capture_area(bbox):

    if not bbox or bbox[2] - bbox[0] < 10 or bbox[3] - bbox[1] < 10:
        return None

    screenshot = ImageGrab.grab(bbox=bbox)
    return screenshot


def upload_image(image):


    print(" Загружаю изображение...")

    try:

        buffer = io.BytesIO()
        image.save(buffer, format='PNG')
        image_data = base64.b64encode(buffer.getvalue()).decode('utf-8')


        payload = {
            "key": API_KEY,
            "image": image_data,
        }

        response = requests.post(UPLOAD_URL, data=payload, timeout=30)

        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                url = data["data"]["url"]
                delete_url = data["data"]["delete_url"]

                print("\n Изображение успешно загружено!")
                print(f" Ссылка: {url}")
                print(f" Удалить: {delete_url}")


                try:
                    import pyperclip
                    pyperclip.copy(url)
                    print(" Ссылка скопирована в буфер обмена!")
                except:
                    pass

                return url
            else:
                print(f" Ошибка API: {data.get('error', {}).get('message', 'Неизвестная ошибка')}")
        else:
            print(f" Ошибка HTTP {response.status_code}")

    except Exception as e:
        print(f" Ошибка: {e}")

    return None


def main():
    print("=" * 50)
    print("   Скриншот области → Ссылка")
    print("=" * 50)

    if not API_KEY:
        print("\n  Внимание! Не установлен API ключ")
        print("1. Зарегистрируйтесь на https://api.imgbb.com/")
        print("2. Получите бесплатный API ключ")
        print("3. Создайте файл .env в той же папке со скриптом")
        print("4. Добавьте в него: IMGBB_API_KEY=ваш_ключ_здесь\n")
        return

    print("\n Инструкция:")
    print("  1. Откроется полупрозрачный экран")
    print("  2. Нажмите и тяните мышью для выделения области")
    print("  3. Отпустите кнопку мыши")
    print("  4. Получите ссылку на изображение\n")

    input("Нажмите Enter для начала...")


    selector = ScreenshotSelector()
    bbox = selector.get_selection()

    if not bbox:
        print("\n Отменено")
        return


    print(f"\n Захватываю область {bbox[2] - bbox[0]}x{bbox[3] - bbox[1]} пикселей...")
    image = capture_area(bbox)

    if not image:
        print(" Не удалось сделать скриншот")
        return


    local_file = "screenshot.png"
    image.save(local_file)
    print(f" Сохранено локально: {local_file}")


    upload_image(image)


if __name__ == "__main__":
    main()