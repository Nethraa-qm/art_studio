from datetime import datetime
import json
import os
import uuid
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


st.title("➕ Add New Artwork")

with st.form("artwork_form", clear_on_submit=True):
  title = st.text_input("Artwork Title*", placeholder="e.g., Monsoon Courtyard")

  col1, col2 = st.columns(2)
  with col1:
    style = st.selectbox(
        "Style Category*",
        [
            "Portrait",
            "Watercolor",
            "Pichwai / Traditional",
            "Pencil / Graphite Study",
            "Landscape",
            "Other",
        ],
    )
    custom_style = st.text_input(
        "Custom Style (overrides dropdown if filled)",
        placeholder="e.g., Charcoal, Ink Wash",
    )
  with col2:
    medium = st.text_input(
        "Medium / Materials",
        placeholder="e.g., Watercolor on cold-press paper",
    )
    date_created = st.date_input("Date Completed", value=datetime.today())

  notes = st.text_area(
      "Artist Notes / Reflections",
      placeholder="Palette notes, reference details, or observations...",
  )
  uploaded_art = st.file_uploader(
      "Upload Artwork Image*", type=["png", "jpg", "jpeg"]
  )

  submitted = st.form_submit_button("Save to Repository")

if submitted:
  if not title.strip() or uploaded_art is None:
    st.error("Please enter a title and upload an artwork image.")
  else:
    ext = os.path.splitext(uploaded_art.name)[1].lower()
    unique_filename = f"{uuid.uuid4().hex[:10]}{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    with open(file_path, "wb") as f:
      f.write(uploaded_art.getbuffer())

    final_style = custom_style.strip() if custom_style.strip() else style

    new_entry = {
        "id": uuid.uuid4().hex[:8],
        "title": title.strip(),
        "style": final_style,
        "medium": medium.strip(),
        "date": str(date_created),
        "notes": notes.strip(),
        "image_path": file_path.replace("\\", "/"),
    }

    artworks = load_artworks()
    artworks.insert(0, new_entry)
    save_artworks(artworks)

    st.success(f"Saved **'{title.strip()}'** under **{final_style}**.")