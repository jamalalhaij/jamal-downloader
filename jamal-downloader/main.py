import flet as ft
import yt_dlp
import threading
import os

# مجلد الحفظ
DOWNLOAD_DIR = "/storage/emulated/0/Download/Videos"
if not os.path.exists(DOWNLOAD_DIR):
    DOWNLOAD_DIR = os.path.join(os.path.expanduser("~"), "Downloads", "Videos")
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)


def main(page: ft.Page):
    page.title = "محمّل جمال نت"
    page.rtl = True
    page.theme_mode = ft.ThemeMode.DARK
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO

    url_input = ft.TextField(
        label="رابط الفيديو (يوتيوب أو فيسبوك)",
        hint_text="https://...",
        prefix_icon=ft.icons.LINK,
        border_radius=12,
    )

    formats_dropdown = ft.Dropdown(
        label="اختر الجودة",
        hint_text="اضغط 'جلب الجودات' أولاً",
        visible=False,
        border_radius=12,
    )

    status_text = ft.Text("جاهز للتحميل...", size=14, color=ft.colors.GREY_400)
    progress_bar = ft.ProgressBar(value=0, visible=False, color=ft.colors.BLUE_ACCENT)

    download_btn = ft.ElevatedButton(
        text="بدء التحميل",
        icon=ft.icons.DOWNLOAD,
        visible=False,
        width=float("inf"),
        height=48,
        style=ft.ButtonStyle(
            bgcolor=ft.colors.GREEN_700,
            color=ft.colors.WHITE,
            shape=ft.RoundedRectangleBorder(radius=12),
        ),
    )

    def fetch_formats(e):
        url = url_input.value.strip()
        if not url:
            status_text.value = "⚠️ الرجاء وضع رابط الفيديو أولاً."
            status_text.color = ft.colors.AMBER
            page.update()
            return

        status_text.value = "⏳ جاري جلب الجودات المتاحة..."
        status_text.color = ft.colors.BLUE_300
        formats_dropdown.visible = False
        download_btn.visible = False
        page.update()

        def worker():
            try:
                ydl_opts = {"quiet": True, "no_warnings": True}
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=False)
                    formats = info.get("formats", [])

                options = [
                    ft.dropdown.Option(key="mp3", text="🎵 صوت فقط (MP3)")
                ]
                seen = set()

                for f in formats:
                    ext = f.get("ext")
                    height = f.get("height")
                    vcodec = f.get("vcodec")
                    fid = f.get("format_id")

                    if vcodec != "none" and height and ext in ["mp4", "webm"]:
                        label = f"🎬 {height}p ({ext}) - ID: {fid}"
                        if label not in seen:
                            seen.add(label)
                            options.append(ft.dropdown.Option(key=fid, text=label))

                formats_dropdown.options = options
                formats_dropdown.value = options[1].key if len(options) > 1 else "mp3"
                formats_dropdown.visible = True
                download_btn.visible = True
                status_text.value = f"✅ تم العثور على الفيديو: {info.get('title', '')[:40]}..."
                status_text.color = ft.colors.GREEN_400
            except Exception as err:
                status_text.value = f"❌ خطأ: {str(err)[:100]}"
                status_text.color = ft.colors.RED_400
            page.update()

        threading.Thread(target=worker, daemon=True).start()

    def progress_hook(d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 1
            downloaded = d.get("downloaded_bytes", 0)
            pct = downloaded / total
            progress_bar.value = pct
            status_text.value = f"⬇️ جاري التحميل... {pct * 100:.1f}%"
            page.update()
        elif d["status"] == "finished":
            progress_bar.value = 1
            status_text.value = "⚙️ جاري دمج الصوت والفيديو..."
            page.update()

    def start_download(e):
        url = url_input.value.strip()
        choice = formats_dropdown.value
        if not url or not choice:
            return

        progress_bar.visible = True
        progress_bar.value = 0
        download_btn.disabled = True
        status_text.value = "🚀 بدء التحميل..."
        page.update()

        def worker():
            try:
                if choice == "mp3":
                    ydl_opts = {
                        "format": "bestaudio/best",
                        "outtmpl": os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s"),
                        "postprocessors": [
                            {
                                "key": "FFmpegExtractAudio",
                                "preferredcodec": "mp3",
                                "preferredquality": "192",
                            }
                        ],
                        "progress_hooks": [progress_hook],
                    }
                else:
                    ydl_opts = {
                        "format": f"{choice}+bestaudio/{choice}",
                        "merge_output_format": "mp4",
                        "outtmpl": os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s"),
                        "progress_hooks": [progress_hook],
                    }

                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])

                status_text.value = f"✅ تم الحفظ في: {DOWNLOAD_DIR}"
                status_text.color = ft.colors.GREEN_400
            except Exception as err:
                status_text.value = f"❌ فشل التحميل: {str(err)[:100]}"
                status_text.color = ft.colors.RED_400
            finally:
                download_btn.disabled = False
                page.update()

        threading.Thread(target=worker, daemon=True).start()

    fetch_btn = ft.ElevatedButton(
        text="جلب الجودات",
        icon=ft.icons.SEARCH,
        on_click=fetch_formats,
        width=float("inf"),
        height=48,
        style=ft.ButtonStyle(
            bgcolor=ft.colors.BLUE_700,
            color=ft.colors.WHITE,
            shape=ft.RoundedRectangleBorder(radius=12),
        ),
    )

    download_btn.on_click = start_download

    page.add(
        ft.Text("محمّل الفيديوهات (Flet)", size=24, weight=ft.FontWeight.BOLD),
        ft.Text("يدعم يوتيوب وفيسبوك مع اختيار الجودة أو MP3", size=13, color=ft.colors.GREY_400),
        ft.Divider(height=15, color=ft.colors.TRANSPARENT),
        url_input,
        ft.Container(height=6),
        fetch_btn,
        ft.Container(height=10),
        formats_dropdown,
        ft.Container(height=10),
        download_btn,
        ft.Container(height=15),
        progress_bar,
        status_text,
    )


ft.app(target=main)
