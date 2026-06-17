import io
import webbrowser
import requests
from tkinter import *
from PIL import ImageTk, Image


class NewsApp:

    def __init__(self):

        self.api_url = "https://newsapi.org/v2/top-headlines?country=us&apiKey=c5edd967b3b642b5be6abde98092148a"

        try:
            response = requests.get(self.api_url, timeout=10)
            self.data = response.json()

            print("Status:", response.status_code)
            print("Total Articles:", len(self.data.get("articles", [])))

            if (
                self.data.get("status") != "ok"
                or "articles" not in self.data
                or len(self.data["articles"]) == 0
            ):
                print("No news articles found.")
                print(self.data)
                return

        except Exception as e:
            print("API Error:", e)
            return

        self.load_gui()
        self.load_news_item(0)

        self.root.mainloop()

    def load_gui(self):

        self.root = Tk()
        self.root.geometry("350x650")
        self.root.resizable(False, False)
        self.root.title("Mera News App")
        self.root.configure(bg="black")

    def clear(self):

        for widget in self.root.winfo_children():
            widget.destroy()

    def load_news_item(self, index):

        if index < 0 or index >= len(self.data["articles"]):
            return

        self.clear()

        article = self.data["articles"][index]

        # ==========================
        # IMAGE
        # ==========================
        try:

            img_url = article.get("urlToImage")
            print("Image URL:", img_url)

            if not img_url:
                raise Exception("No image URL found")

            response = requests.get(img_url, timeout=10)

            if response.status_code != 200:
                raise Exception(
                    f"Failed to download image ({response.status_code})"
                )

            raw_data = response.content

            im = Image.open(io.BytesIO(raw_data))
            im = im.resize((350, 250))

            self.photo = ImageTk.PhotoImage(im)

        except Exception as e:

            print("Image Error:", e)

            try:
                placeholder = Image.new("RGB", (350, 250), color="gray")
                self.photo = ImageTk.PhotoImage(placeholder)

            except Exception as img_error:
                print("Placeholder Error:", img_error)
                return

        image_label = Label(
            self.root,
            image=self.photo,
            bg="black"
        )
        image_label.pack()

        # ==========================
        # TITLE
        # ==========================
        heading = Label(
            self.root,
            text=article.get("title", "No Title Available"),
            bg="black",
            fg="white",
            wraplength=330,
            justify="center",
            font=("Verdana", 14, "bold")
        )
        heading.pack(pady=(10, 15))

        # ==========================
        # DESCRIPTION
        # ==========================
        description = article.get("description")

        if not description:
            description = "No Description Available"

        details = Label(
            self.root,
            text=description,
            bg="black",
            fg="white",
            wraplength=330,
            justify="center",
            font=("Verdana", 11)
        )
        details.pack(pady=(0, 20))

        # ==========================
        # BUTTON FRAME
        # ==========================
        frame = Frame(self.root, bg="black")
        frame.pack(side=BOTTOM, pady=15)

        if index > 0:
            prev_btn = Button(
                frame,
                text="Prev",
                width=10,
                command=lambda: self.load_news_item(index - 1)
            )
            prev_btn.pack(side=LEFT, padx=5)

        read_btn = Button(
            frame,
            text="Read More",
            width=12,
            command=lambda: self.open_link(
                article.get("url", "")
            )
        )
        read_btn.pack(side=LEFT, padx=5)

        if index < len(self.data["articles"]) - 1:
            next_btn = Button(
                frame,
                text="Next",
                width=10,
                command=lambda: self.load_news_item(index + 1)
            )
            next_btn.pack(side=LEFT, padx=5)

    def open_link(self, url):

        if url:
            webbrowser.open(url)


if __name__ == "__main__":
    NewsApp()
