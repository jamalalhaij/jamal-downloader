import threading
import flet as ft
import yt_dlp


def main(page: ft.Page):
    page.title = "Jamal Downloader"
    page.rtl = True
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO

    # ===== العناصر =====
    url_input = ft.TextField(
        label="رابط الفيديو (YouTube / Facebook)",
        hint_text="الصق الرابط هنا...",
        prefix_icon="link",
        expand=True,
    )

    status_text = ft.Text(
        "جاهز للتحميل...",
        size=14,
        color="grey",
    )

    progress_bar = ft.ProgressBar(value=0, visible=False)
    formats_dropdown = ft.Dropdown(
        label="اختر الجودة",
        hint_text="اضغط على جلب الجودات أولاً",
        options=[],
        visible=False,
        expand=True,
    )

    download_btn = ft.ElevatedButton(
        "تحميل الفيديو",
        icon="download",
        visible=False,
        on_click=lambda e: start_download(),
    )

    # ===== دالة تحديث شريط التقدم =====
    def progress_hook(d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded = d.get("downloaded_bytes", 0)
            if total > 0:
                progress_bar.value = downloaded / total
                percent = (downloaded / total) * 100
                status_text.value = f"جاري التحميل... {percent:.1f}%"
            else:
                status_text.value = "جاري التحميل..."
            page.update()
        elif d["status"] == "finished":
            progress_bar.value = 1
            status_text.value = "اكتمل التحميل بنجاح!"
            page.update()

    # ===== جلب الجودات =====
    def fetch_formats(e):
        url = url_input.value.strip()
        if not url:
            status_text.value = "يرجى إدخال رابط الفيديو أولاً."
            status_text.color = "red"
            page.update()
            return

        fetch_btn.disabled = True
        download_btn.visible = False
        formats_dropdown.visible = False
        progress_bar.visible = True
        progress_bar.value = None
        status_text.value = "جاري جلب الجودات المتاحة..."
        status_text.color = "amber"
        page.update()

        def worker():
            try:
                ydl_opts = {
                    "quiet": True,
                    "no_warnings": True,
                }
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=False)
                    formats = info.get("formats", [])

                options = [
                    ft.dropdown.Option(key="best", text="أفضل جودة متاحة (فيديو + صوت)"),
                    ft.dropdown.Option(key="bestaudio/best", text="صوت فقط (MP3 / M4A)"),
                ]

                seen = set()
                for f in formats:
                    height = f.get("height")
                    ext = f.get("ext", "")
                    fid = f.get("format_id", "")
                    vcodec = f.get("vcodec", "none")
                    if height and vcodec != "none" and ext in ("mp4", "webm"):
                        label = f"{height}p ({ext})"
                        if label not in seen:
                            seen.add(label)
                            options.append(
                                ft.dropdown.Option(
                                    key=f"{fid}+bestaudio/best",
                                    text=label,
                                )
                            )

                formats_dropdown.options = options
                formats_dropdown.value = "best"
                formats_dropdown.visible = True
                download_btn.visible = True
                status_text.value = f"تم العثور على: {info.get('title', 'فيديو')}"
                status_text.color = "green"
            except Exception as ex:
                status_text.value = f"خطأ أثناء جلب الجودات: {ex}"
                status_text.color = "red"
            finally:
                fetch_btn.disabled = False
                progress_bar.visible = False
                page.update()

        threading.Thread(target=worker, daemon=True).start()

    # ===== بدء التحميل =====
    def start_download():
        url = url_input.value.strip()
        selected_format = formats_dropdown.value or "best"

        download_btn.disabled = True
        fetch_btn.disabled = True
        progress_bar.visible = True
        progress_bar.value = 0
        status_text.value = "جاري بدء التحميل..."
        status_text.color = "amber"
        page.update()

        def worker():
            try:
                ydl_opts = {
                    "format": selected_format,
                    "outtmpl": "/storage/emulated/0/Download/Jamal_%(id)s.%(ext)s",
                    "restrictfilenames": True,
                    "progress_hooks": [progress_hook],
                    "quiet": True,
                    "no_warnings": True,
                }
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])

                status_text.value = "تم الحفظ في مجلد Download بنجاح!"
                status_text.color = "green"
            except Exception as ex:
                status_text.value = f"فشل التحميل: {ex}"
                status_text.color = "red"
            finally:
                download_btn.disabled = False
                fetch_btn.disabled = False
                page.update()

        threading.Thread(target=worker, daemon=True).start()

    fetch_btn = ft.ElevatedButton(
        "جلب الجودات",
        icon="search",
        on_click=fetch_formats,
    )

    # ===== ترتيب الواجهة =====
    page.add(
        ft.Text("Jamal Downloader", size=24, weight=ft.FontWeight.BOLD),
        ft.Text("تحميل فيديوهات YouTube و Facebook بسهولة", size=13, color="grey"),
        ft.Divider(),
        url_input,
        fetch_btn,
        progress_bar,
        status_text,
        formats_dropdown,
        download_btn,
    )


if __name__ == "__main__":
    ft.app(target=main)
