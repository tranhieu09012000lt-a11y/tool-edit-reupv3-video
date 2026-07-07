import streamlit as st
import os
import subprocess
import tempfile
import shutil
import zipfile
import yt_dlp
import concurrent.futures
import gc
import random
import time
import cv2
import numpy as np
from pathlib import Path

# ---------- CÀI ĐẶT TRANG ----------
st.set_page_config(
    page_title="🎬 Ultimate Media Processor Pro",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------- CSS SIÊU ĐẸP (CapCut Pro Style) ----------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    * { font-family: 'Inter', sans-serif; box-sizing: border-box; }
    .stApp { background-color: #0d0d0d; color: #ffffff; padding: 0; }
    .main-header {
        background: linear-gradient(135deg, #1a1a1a 0%, #2a2a2a 100%);
        padding: 1.5rem 2rem;
        border-radius: 0 0 24px 24px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.6);
        margin-bottom: 2rem;
        border-bottom: 2px solid #00ffcc;
    }
    .main-header h1 {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(90deg, #00ffcc, #00b3ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        display: inline-block;
    }
    .main-header p { color: #aaa; margin: 0.2rem 0 0 0; font-size: 1rem; }
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background-color: #1a1a1a;
        border-radius: 16px;
        padding: 6px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.5);
        margin-bottom: 1.5rem;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 12px;
        padding: 0.6rem 1.4rem;
        font-weight: 500;
        color: #aaa;
        transition: all 0.2s;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #00ffcc, #0099ff);
        color: #000 !important;
        font-weight: 600;
        box-shadow: 0 4px 16px rgba(0, 255, 204, 0.3);
    }
    .stButton>button {
        background: linear-gradient(135deg, #1a1a1a, #2a2a2a);
        color: white;
        border: 1px solid #00ffcc;
        border-radius: 12px;
        padding: 0.6rem 1.8rem;
        font-weight: 600;
        transition: all 0.25s;
        box-shadow: 0 4px 12px rgba(0, 255, 204, 0.15);
        width: 100%;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0, 255, 204, 0.4);
        background: #1f1f1f;
    }
    .stFileUploader>div>div {
        border: 2px dashed #00ffcc !important;
        border-radius: 16px !important;
        background: #141414 !important;
        padding: 2rem !important;
    }
    .stFileUploader>div>div:hover {
        border-color: #00b3ff !important;
        background: #1a1a1a !important;
    }
    .stProgress > div > div {
        background: linear-gradient(90deg, #00ffcc, #0099ff) !important;
        border-radius: 12px;
    }
    .stAlert { border-radius: 12px; border-left: 6px solid #00ffcc; }
    .stSelectbox > div > div, .stTextInput > div > div > input {
        background-color: #1a1a1a !important;
        color: white !important;
        border-radius: 12px;
        border: 1px solid #333;
    }
    .stSelectbox > div > div:focus, .stTextInput > div > div > input:focus {
        border-color: #00ffcc !important;
        box-shadow: 0 0 0 2px rgba(0,255,204,0.2);
    }
    .stCheckbox > label { color: #ddd; font-weight: 500; }
    .stCheckbox > label > div { border-radius: 6px; }
    .download-btn {
        background: #00ffcc !important;
        color: #000 !important;
        border: none !important;
        font-weight: 700;
        border-radius: 40px;
        padding: 0.5rem 1.5rem;
    }
    .download-btn:hover {
        background: #00e6b8 !important;
        box-shadow: 0 4px 20px rgba(0, 255, 204, 0.4);
    }
    .video-preview {
        border-radius: 16px;
        overflow: hidden;
        box-shadow: 0 8px 30px rgba(0,0,0,0.7);
        border: 1px solid #333;
    }
    .footer {
        margin-top: 3rem;
        text-align: center;
        color: #555;
        font-size: 0.9rem;
        border-top: 1px solid #1f1f1f;
        padding-top: 1.5rem;
    }
    @media (max-width: 768px) {
        .main-header h1 { font-size: 1.6rem; }
        .stTabs [data-baseweb="tab"] { padding: 0.4rem 0.8rem; font-size: 0.85rem; }
    }
</style>
""", unsafe_allow_html=True)

# ---------- TIÊU ĐỀ ----------
st.markdown("""
<div class="main-header">
    <h1>🎬 Ultimate Media Processor Pro</h1>
    <p>⚡ Tối ưu video hàng loạt · Giữ nguyên chất lượng · Tương thích iPhone</p>
</div>
""", unsafe_allow_html=True)

# ---------- SESSION STATE (không cần mật khẩu, có log_messages) ----------
if 'source_files' not in st.session_state:
    st.session_state.source_files = []
if 'processed_files' not in st.session_state:
    st.session_state.processed_files = []
if 'apply_random' not in st.session_state:
    st.session_state.apply_random = True
if 'remove_logo' not in st.session_state:
    st.session_state.remove_logo = False
if 'template' not in st.session_state:
    st.session_state.template = "none"
if 'log_messages' not in st.session_state:
    st.session_state.log_messages = []   # <--- ĐÃ THÊM DÒNG NÀY

# ---------- HÀM GHI LOG ----------
def add_log(msg, level="info"):
    st.session_state.log_messages.append((time.strftime("%H:%M:%S"), msg, level))

# ---------- TẢI VIDEO TỪ URL (có retry) ----------
def download_video(url, output_path, retries=2):
    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': output_path,
        'quiet': True,
        'no_warnings': True,
        'ignoreerrors': True,
        'extract_audio': False,
        'postprocessors': [{'key': 'FFmpegVideoConvertor', 'preferedformat': 'mp4'}],
        'merge_output_format': 'mp4',
    }
    for attempt in range(retries + 1):
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            if os.path.exists(output_path):
                add_log(f"✅ Tải thành công: {os.path.basename(output_path)}", "success")
                return output_path
        except Exception as e:
            add_log(f"⚠️ Lần thử {attempt+1} thất bại: {str(e)[:80]}", "warning")
            time.sleep(1)
    add_log("❌ Không thể tải video sau nhiều lần thử", "error")
    return None

# ---------- PHÁT HIỆN LOGO ----------
def detect_logo_region(video_path):
    try:
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return None
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if total_frames < 10:
            cap.release()
            return None
        frame_id = min(total_frames // 2, total_frames - 1)
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_id)
        ret, frame = cap.read()
        cap.release()
        if not ret:
            return None
        h, w = frame.shape[:2]
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        lower_white = np.array([0, 0, 200])
        upper_white = np.array([180, 30, 255])
        mask = cv2.inRange(hsv, lower_white, upper_white)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        best_rect = None
        best_score = 0
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < 100 or area > 0.1 * w * h:
                continue
            x, y, cw, ch = cv2.boundingRect(cnt)
            cx = x + cw/2
            cy = y + ch/2
            score = (cx / w) - (cy / h)
            if score > best_score:
                best_score = score
                best_rect = (x, y, cw, ch)
        if best_rect:
            return best_rect
        return (int(0.8*w), 0, int(0.2*w), int(0.15*h))
    except Exception as e:
        add_log(f"⚠️ Lỗi detect logo: {str(e)}", "warning")
        return None

# ---------- TEMPLATE UNIVERSAL (9:16) ----------
def apply_universal_template(input_path, output_path):
    try:
        probe = subprocess.run([
            'ffprobe', '-v', 'error', '-select_streams', 'v:0',
            '-show_entries', 'stream=width,height', '-of', 'csv=p=0', input_path
        ], capture_output=True, text=True, timeout=10)
        if probe.returncode != 0:
            add_log("❌ Không đọc được kích thước video", "error")
            return None
        w, h = map(int, probe.stdout.strip().split(','))
        target_w, target_h = 1080, 1920
        scale = min(target_w / w, target_h / h)
        new_w = int(w * scale)
        new_h = int(h * scale)
        factor = max(target_w / w, target_h / h)
        bg_w = int(w * factor)
        bg_h = int(h * factor)
        cmd = [
            'ffmpeg', '-i', input_path,
            '-filter_complex',
            f'[0:v]scale={bg_w}:{bg_h},boxblur=20[bg];[0:v]scale={new_w}:{new_h}[fg];[bg][fg]overlay=(main_w-overlay_w)/2:(main_h-overlay_h)/2',
            '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.0', '-crf', '18',
            '-preset', 'medium', '-c:a', 'aac', '-b:a', '128k', '-ar', '44100',
            '-movflags', '+faststart',
            '-metadata:g', 'encoder="Apple iOS 17.5.1 QuickTime"',
            '-metadata:g', 'handler_name="VideoHandler"',
            output_path
        ]
        subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=300)
        add_log("✅ Universal template áp dụng thành công", "success")
        return output_path
    except subprocess.TimeoutExpired:
        add_log("⏰ Xử lý quá lâu, bỏ qua", "error")
        return None
    except Exception as e:
        add_log(f"❌ Lỗi universal: {str(e)[:100]}", "error")
        return None

# ---------- XỬ LÝ VIDEO CHÍNH ----------
def process_video(input_path, output_path, settings):
    try:
        if settings.get('template') == 'universal':
            return apply_universal_template(input_path, output_path)

        vf = []
        af = []

        if settings.get('apply_random', True):
            speed = random.uniform(1.025, 1.045)
            vf.append(f"setpts={1.0/speed}*PTS")
            af.append(f"atempo={speed}")
            for freq in [100, 300, 1000, 3000, 8000]:
                gain = random.uniform(-0.5, 0.5)
                if gain != 0:
                    af.append(f"aequalizer={freq}:width={freq*0.2}:gain={gain:.2f}")
            shift_x = random.randint(1, 2)
            shift_y = random.randint(1, 2)
            probe = subprocess.run([
                'ffprobe', '-v', 'error', '-select_streams', 'v:0',
                '-show_entries', 'stream=width,height', '-of', 'csv=p=0', input_path
            ], capture_output=True, text=True, timeout=10)
            if probe.returncode == 0:
                w, h = map(int, probe.stdout.strip().split(','))
                crop_w = w - shift_x
                crop_h = h - shift_y
                vf.append(f"crop={crop_w}:{crop_h}:{shift_x}:{shift_y}")
                vf.append(f"pad={w}:{h}:0:0")
            angle = random.uniform(0.1, 0.3) * (1 if random.choice([True, False]) else -1)
            if angle != 0:
                vf.append(f"rotate={angle:.4f}*PI/180:fillcolor=black")
            noise = random.uniform(0, 0.01)
            if noise > 0:
                vf.append(f"noise=alls={noise*100:.2f}:allf=t")

        if settings.get('remove_logo', False):
            region = detect_logo_region(input_path)
            if region:
                x, y, w, h = region
                vf.append(f"delogo=x={x}:y={y}:w={w}:h={h}:show=0")
                add_log("🔍 Đã xóa logo động", "info")

        template = settings.get('template')
        if template == 'cinematic':
            vf.append("colorchannelmixer=0.4:0.4:0.2:0:0.3:0.5:0.2:0:0.1:0.1:0.6:0")
            vf.append("vignette=angle=PI/4")
            vf.append("unsharp=5:5:1.0:5:5:0.0")
            add_log("🎞️ Áp dụng template Cinematic", "info")
        elif template == 'affiliate':
            vf.append("eq=contrast=1.2:saturation=1.1")
            try:
                probe = subprocess.run([
                    'ffprobe', '-v', 'error', '-select_streams', 'v:0',
                    '-show_entries', 'stream=width,height', '-of', 'csv=p=0', input_path
                ], capture_output=True, text=True, timeout=10)
                if probe.returncode == 0:
                    w, h = map(int, probe.stdout.strip().split(','))
                    fontfile = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
                    if os.path.exists(fontfile):
                        vf.append(
                            f"drawtext=text='Mua ngay tại Shopee':fontcolor=white:fontsize={int(h*0.05)}:"
                            f"x=(w-text_w)/2:y=h-text_h-10:box=1:boxcolor=black@0.7:boxborderw=5"
                        )
            except:
                pass
            add_log("🛒 Áp dụng template Affiliate", "info")

        cmd = ['ffmpeg', '-i', input_path]
        if vf:
            cmd.extend(['-vf', ",".join(vf)])
        if af:
            cmd.extend(['-af', ",".join(af)])
        cmd.extend([
            '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.0',
            '-crf', '18', '-preset', 'medium',
            '-c:a', 'aac', '-b:a', '128k', '-ar', '44100',
            '-movflags', '+faststart',
            '-metadata:g', 'encoder="Apple iOS 17.5.1 QuickTime"',
            '-metadata:g', 'handler_name="VideoHandler"',
            output_path
        ])
        subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=300)
        add_log(f"✅ Xử lý thành công: {os.path.basename(output_path)}", "success")
        return output_path

    except subprocess.TimeoutExpired:
        add_log("⏰ Xử lý quá thời gian (>5 phút)", "error")
        return None
    except subprocess.CalledProcessError as e:
        err = e.stderr[:150] if e.stderr else "Không có chi tiết"
        add_log(f"❌ Lỗi FFmpeg: {err}", "error")
        return None
    except Exception as e:
        add_log(f"❌ Lỗi không xác định: {str(e)[:100]}", "error")
        return None

# ---------- XỬ LÝ SONG SONG ----------
def process_videos_parallel(input_paths, settings, output_dir):
    processed = []
    total = len(input_paths)
    progress_bar = st.progress(0)
    status_text = st.empty()
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        futures = {executor.submit(process_video, path, 
                                   os.path.join(output_dir, f"{Path(path).stem}_processed.mp4"), 
                                   settings): idx for idx, path in enumerate(input_paths)}
        for idx, future in enumerate(concurrent.futures.as_completed(futures)):
            status_text.text(f"🔄 Đang xử lý {idx+1}/{total}...")
            progress_bar.progress((idx+1)/total)
            try:
                result = future.result()
                if result:
                    processed.append(result)
                else:
                    add_log(f"⚠️ Bỏ qua file {Path(futures[future]).name}", "warning")
            except Exception as e:
                add_log(f"❌ Lỗi luồng: {str(e)[:80]}", "error")
            gc.collect()
    progress_bar.empty()
    status_text.empty()
    return processed

# ---------- TẠO ZIP ----------
def create_zip(file_paths, zip_name):
    zip_path = os.path.join(tempfile.gettempdir(), zip_name)
    with zipfile.ZipFile(zip_path, 'w') as zipf:
        for f in file_paths:
            zipf.write(f, os.path.basename(f))
    return zip_path

# ---------- GIAO DIỆN ----------
tabs = st.tabs(["📥 Tải & Xử lý", "⚙️ Biến thiên", "🧹 Khử Logo", "🎞️ Templates", "📖 Hướng dẫn"])

with tabs[0]:
    st.subheader("📥 Tải xuống tự động & Tối ưu hàng loạt")
    col1, col2 = st.columns([2, 1])
    with col1:
        url = st.text_input("🔗 Nhập URL video (YouTube, TikTok, Douyin):", placeholder="https://...")
    with col2:
        st.write("")
        uploaded_files = st.file_uploader("📂 Hoặc tải lên video", accept_multiple_files=True,
                                          type=['mp4', 'mov', 'avi', 'mkv', 'flv', 'webm'],
                                          label_visibility="collapsed")

    btn_process = st.button("🚀 Bắt đầu xử lý", use_container_width=True)
    btn_clear = st.button("🗑️ Xóa danh sách", use_container_width=True)

    if btn_clear:
        st.session_state.source_files = []
        st.session_state.processed_files = []
        st.session_state.log_messages = []
        st.rerun()

    if btn_process:
        temp_dir = tempfile.mkdtemp()
        source_paths = []

        if url.strip():
            with st.spinner("⏳ Đang tải video từ URL..."):
                url_filename = f"downloaded_{int(time.time())}.mp4"
                url_output = os.path.join(temp_dir, url_filename)
                downloaded = download_video(url.strip(), url_output)
                if downloaded and os.path.exists(downloaded):
                    source_paths.append(downloaded)
                else:
                    st.error("❌ Không tải được URL. Kiểm tra đường dẫn hoặc thử lại.")

        if uploaded_files:
            for file in uploaded_files:
                file_path = os.path.join(temp_dir, file.name)
                with open(file_path, "wb") as f:
                    f.write(file.getbuffer())
                source_paths.append(file_path)
            st.success(f"✅ Đã tải lên {len(uploaded_files)} file.")

        if not source_paths:
            st.warning("⚠️ Chưa có video nào để xử lý. Hãy nhập URL hoặc tải file lên.")
        else:
            settings = {
                'apply_random': st.session_state.apply_random,
                'remove_logo': st.session_state.remove_logo,
                'template': st.session_state.template,
            }
            output_dir = tempfile.mkdtemp()
            add_log(f"📦 Bắt đầu xử lý {len(source_paths)} video...", "info")
            processed = process_videos_parallel(source_paths, settings, output_dir)

            if processed:
                st.session_state.processed_files = processed
                st.success(f"✅ Xử lý thành công {len(processed)}/{len(source_paths)} video.")
                zip_path = create_zip(processed, "processed_videos.zip")
                with open(zip_path, "rb") as f:
                    st.download_button("📦 Tải xuống tất cả (ZIP)", data=f,
                                       file_name="processed_videos.zip", mime="application/zip",
                                       use_container_width=True)
                for p in processed:
                    with open(p, "rb") as f:
                        st.download_button(f"⬇️ {os.path.basename(p)}", data=f,
                                           file_name=os.path.basename(p), mime="video/mp4",
                                           use_container_width=True)
                if len(processed) == 1:
                    st.video(processed[0], format="video/mp4", start_time=0)
            else:
                st.error("❌ Không có video nào được xử lý thành công. Kiểm tra log bên dưới.")

    # ---------- LOG ----------
    if st.session_state.log_messages:
        with st.expander("📋 Xem chi tiết quá trình xử lý", expanded=False):
            for t, msg, lvl in st.session_state.log_messages:
                if lvl == "error":
                    st.error(f"[{t}] {msg}")
                elif lvl == "warning":
                    st.warning(f"[{t}] {msg}")
                else:
                    st.info(f"[{t}] {msg}")

with tabs[1]:
    st.subheader("⚙️ Lõi biến thiên kỹ thuật số")
    on = st.checkbox("✅ Bật chế độ biến thiên ngẫu nhiên (phá vân tay AI)", value=st.session_state.apply_random)
    st.session_state.apply_random = on
    if on:
        st.success("Mỗi video sẽ có tốc độ, pixel shift, xoay, nhiễu khác nhau – giữ nguyên chất lượng gốc.")
    else:
        st.info("Tắt biến thiên, video được xử lý tiêu chuẩn.")

with tabs[2]:
    st.subheader("🧹 Khử Logo động AI Inpainting")
    on = st.checkbox("Bật xóa logo (dành cho dichvideo, Douyin)", value=st.session_state.remove_logo)
    st.session_state.remove_logo = on
    if on:
        st.warning("⚠️ Hệ thống sẽ cố gắng xóa logo, nhưng không ảnh hưởng đến phụ đề gốc.")

with tabs[3]:
    st.subheader("🎞️ Smart Templates")
    template = st.selectbox(
        "Chọn template:",
        ["none", "cinematic", "affiliate", "universal"],
        format_func=lambda x: {
            "none": "Không áp dụng",
            "cinematic": "🎬 Review Phim (Cinematic + Vignette)",
            "affiliate": "🛒 Affiliate Shopee/TikTok",
            "universal": "📱 Universal Canvas (9:16)"
        }[x]
    )
    st.session_state.template = template
    if template == "universal":
        st.info("📱 Chuyển mọi video về tỷ lệ 9:16 với nền mờ, phù hợp TikTok, YouTube Shorts.")
    elif template == "cinematic":
        st.info("🎞️ Lọc màu điện ảnh, mờ viền, tăng độ sắc nét.")
    elif template == "affiliate":
        st.info("🛍️ Tăng tương phản, hiển thị sản phẩm nổi bật, chèn text CTA.")

with tabs[4]:
    st.subheader("📖 Hướng dẫn sử dụng")
    st.markdown("""
    **✨ Hướng dẫn nhanh**
    1. **Tải video** – nhập URL (YouTube, TikTok, Douyin) hoặc chọn file từ máy.
    2. **Cài đặt** – bật/tắt biến thiên, khử logo, chọn template.
    3. **Xử lý** – bấm "Bắt đầu xử lý", đợi vài phút.
    4. **Tải về** – bấm vào tên video để lưu, hoặc ZIP để tải tất cả.
    5. **Trên iPhone**: nhấn giữ nút tải → chọn "Lưu vào Ảnh".
    **⚠️ Lưu ý**
    - Video quá lớn (>200MB) có thể bị timeout.
    - Định dạng đầu ra luôn là `.mp4` (H.264/AAC), tương thích iOS.
    - Nếu gặp lỗi, xem chi tiết ở phần Log bên dưới.
    """)

# ---------- FOOTER ----------
st.markdown("""
<div class="footer">
    🚀 Ultimate Media Processor Pro v3.0 · 0đ · Mạnh mẽ · Ổn định tuyệt đối
</div>
""", unsafe_allow_html=True)