from datetime import datetime
import io
import json
import os
import uuid
from PIL import Image, ImageEnhance, ImageOps
import streamlit as st

UPLOAD_DIR = "uploads"
DATA_DIR = "data"
DATA_FILE = os.path.join(DATA_DIR, "artworks.json")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)


def load_artworks():
  if not os.path.exists(DATA_FILE):
    return []
  with open(DATA_FILE, "r", encoding="utf-8") as f:
    try:
      return json.load(f)
    except json.JSONDecodeError:
      return []


def save_artworks(artworks):
  with open(DATA_FILE, "w", encoding="utf-8") as f:
    json.dump(artworks, f, indent=2)


def save_edited_to_gallery(pil_img, title, style, medium, date_created, notes):
  filename = f"{uuid.uuid4().hex[:10]}.png"
  file_path = os.path.join(UPLOAD_DIR, filename)
  pil_img.save(file_path, format="PNG")

  artworks = load_artworks()
  artworks.insert(
      0,
      {
          "id": uuid.uuid4().hex[:8],
          "title": title.strip(),
          "style": style.strip() or "Edited Study",
          "medium": medium.strip(),
          "date": str(date_created),
          "notes": notes.strip(),
          "image_path": file_path.replace("\\", "/"),
      },
  )
  save_artworks(artworks)


st.title("🎛️ Image Editor")

uploaded = st.file_uploader("Upload an image to edit", type=["png", "jpg", "jpeg"])

if uploaded is not None:
  img = Image.open(uploaded).convert("RGB")
  # Respect phone/camera EXIF orientation tags automatically
  img = ImageOps.exif_transpose(img)

  col_a, col_b = st.columns(2)
  with col_a:
    rotate_angle = st.selectbox("Rotate", [0, 90, 180, 270], format_func=lambda a: f"{a}°")
    mirror_h = st.checkbox("Flip horizontally (mirror check)", value=False)
    grayscale = st.checkbox("Grayscale", value=False)
  with col_b:
    brightness = st.slider("Brightness", 0.5, 1.5, 1.0, 0.05)
    contrast = st.slider("Contrast", 0.5, 1.5, 1.0, 0.05)

  # Apply rotation first so crop dimensions reflect the rotated orientation
  edited = img.rotate(-rotate_angle, expand=True) if rotate_angle != 0 else img.copy()

  # Edge-trim crop controls (percentage from each edge)
  with st.expander("✂️ Crop Edges", expanded=False):
    c1, c2 = st.columns(2)
    with c1:
      crop_left = st.slider("Trim Left (%)", 0, 45, 0)
      crop_top = st.slider("Trim Top (%)", 0, 45, 0)
    with c2:
      crop_right = st.slider("Trim Right (%)", 0, 45, 0)
      crop_bottom = st.slider("Trim Bottom (%)", 0, 45, 0)

    w, h = edited.size
    left_px = int(w * crop_left / 100)
    top_px = int(h * crop_top / 100)
    right_px = int(w * (100 - crop_right) / 100)
    bottom_px = int(h * (100 - crop_bottom) / 100)

    if right_px > left_px and bottom_px > top_px:
      edited = edited.crop((left_px, top_px, right_px, bottom_px))

  if mirror_h:
    edited = ImageOps.mirror(edited)
  edited = ImageEnhance.Brightness(edited).enhance(brightness)
  edited = ImageEnhance.Contrast(edited).enhance(contrast)
  if grayscale:
    edited = edited.convert("L").convert("RGB")

  st.caption(f"Output size: {edited.width} × {edited.height} px")
  st.image(edited, use_container_width=True)

  # Direct download button
  buf = io.BytesIO()
  edited.save(buf, format="PNG")
  st.download_button(
      "⬇️ Download Edited PNG",
      data=buf.getvalue(),
      file_name="edited_artwork.png",
      mime="image/png",
  )

  st.subheader("Save Edited Image to Art Gallery")
  with st.form("save_edited_form"):
    title = st.text_input("Title*", placeholder="e.g., Cropped Portrait Study")
    style = st.text_input("Style*", value="Study")
    medium = st.text_input("Medium", placeholder="e.g., Digital edit / Graphite prep")
    date_created = st.date_input("Date", value=datetime.today())
    notes = st.text_area(
        "Notes",
        value=(
            f"Rotate {rotate_angle}°, Crop L/T/R/B={crop_left}/{crop_top}/{crop_right}/{crop_bottom}%, "
            f"Brightness {brightness:.2f}, Contrast {contrast:.2f}"
        ),
    )

    if st.form_submit_button("Save to Gallery"):
      if not title.strip():
        st.error("Please enter a title before saving.")
      else:
        save_edited_to_gallery(edited, title, style, medium, date_created, notes)
        st.success(f"Saved **'{title.strip()}'** to `uploads/` and `artworks.json`.")