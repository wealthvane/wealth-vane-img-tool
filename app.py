import os
from PIL import Image
import streamlit as st
import io

# 網頁基本設定
st.set_page_config(page_title="Wealth Vane 圖片工具", layout="centered", initial_sidebar_state="expanded")

# 網頁標題
st.title("🖼️ 圖片自動壓縮與浮水印工具")
st.write("上傳圖片後，系統會自動在**右上角加上 Logo**，並將檔案**壓縮至 1MB 以下**。")

# --- 側邊欄控制區 ---
st.sidebar.header("⚙️ 工具參數設定")
max_size_mb = st.sidebar.slider("限制檔案大小 (MB)", 0.5, 5.0, 1.0, 0.1)
logo_scale_ratio = st.sidebar.slider("Logo 縮放比例", 0.05, 0.30, 0.10, 0.01)
margin_ratio = st.sidebar.slider("邊距比例 (越小越貼邊)", 0.005, 0.05, 0.015, 0.005)

st.sidebar.write("---")
st.sidebar.subheader("1. 上傳固定 Logo")
logo_file = st.sidebar.file_uploader("選擇您的 Logo 圖片 (建議去背 PNG)", type=["png", "jpg", "jpeg"])

# --- 主畫面操作區 ---
st.subheader("2. 上傳欲處理的圖片")
uploaded_files = st.file_uploader("可一次拖曳多張圖片進來", type=["jpg", "jpeg", "png", "webp"], accept_multiple_files=True)

# --- 核心處理邏輯 ---
if logo_file and uploaded_files:
    logo = Image.open(logo_file).convert("RGBA")
    max_size_bytes = max_size_mb * 1024 * 1024
    
    st.write("---")
    st.subheader("🚀 處理結果下載")
    
    for uploaded_file in uploaded_files:
        try:
            img = Image.open(uploaded_file)
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            
            img_w, img_h = img.size

            # 1. 縮放 Logo
            logo_w = int(img_w * logo_scale_ratio)
            logo_h = int(logo.size[1] * (logo_w / logo.size[0]))
            current_logo = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)

            # 2. 計算位置 (右上角)
            margin = int(img_w * margin_ratio)
            position_x = img_w - logo_w - margin
            position_y = margin  

            # 3. 合併圖層
            watermark_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            watermark_layer.paste(current_logo, (position_x, position_y), mask=current_logo)
            final_img = Image.alpha_composite(img.convert("RGBA"), watermark_layer).convert("RGB")

            # 4. 動態二分搜尋法壓縮
            low, high = 10, 95
            best_quality = 85
            
            img_buffer = io.BytesIO()
            final_img.save(img_buffer, "JPEG", quality=high)
            
            if img_buffer.tell() > max_size_bytes:
                while low <= high:
                    mid = (low + high) // 2
                    img_buffer = io.BytesIO()
                    final_img.save(img_buffer, "JPEG", quality=mid)
                    file_size = img_buffer.tell()
                    
                    if file_size <= max_size_bytes:
                        best_quality = mid
                        low = mid + 1
                    else:
                        high = mid - 1

                img_buffer = io.BytesIO()
                final_img.save(img_buffer, "JPEG", quality=best_quality)

            final_size_mb = img_buffer.tell() / (1024 * 1024)
            
            # 建立網頁下載列
            col1, col2 = st.columns([3, 1])
            with col1:
                st.success(f"✅ {uploaded_file.name} (壓縮後: {final_size_mb:.2f} MB)")
            with col2:
                st.download_button(
                    label="📥 下載圖片",
                    data=img_buffer.getvalue(),
                    file_name=f"processed_{os.path.splitext(uploaded_file.name)[0]}.jpg",
                    mime="image/jpeg"
                )
        except Exception as e:
            st.error(f"❌ 處理 {uploaded_file.name} 時發生錯誤: {e}")
else:
    st.info("💡 請先在左側欄上傳 Logo，並在中央上傳欲處理的圖片。")