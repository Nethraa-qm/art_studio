import json
import os
import streamlit as st

DATA_FILE = os.path.join("data", "artworks.json")


def save_artworks(artworks):
  with open(DATA_FILE, "w", encoding="utf-8") as f:
    json.dump(artworks, f, indent=2)


def update_artwork(artworks, target_id, new_title, new_style, new_medium, new_notes):
  for item in artworks:
    if item.get("id") == target_id:
      item["title"] = new_title.strip() or item.get("title", "Untitled")
      item["style"] = new_style.strip() or item.get("style", "Other")
      item["medium"] = new_medium.strip()
      item["notes"] = new_notes.strip()
      break
  save_artworks(artworks)


def delete_artwork(artworks, target_art):
  target_id = target_art.get("id")
  img_path = target_art.get("image_path", "")

  if img_path and os.path.exists(img_path):
    os.remove(img_path)

  updated = [item for item in artworks if item.get("id") != target_id]
  save_artworks(updated)


st.title("🎨 Art Gallery")

if not os.path.exists(DATA_FILE):
  st.info(
      "No artworks saved yet. Use **Add Artwork** in the sidebar to upload your"
      " first piece."
  )
else:
  with open(DATA_FILE, "r", encoding="utf-8") as f:
    try:
      artworks = json.load(f)
    except json.JSONDecodeError:
      artworks = []

  if not artworks:
    st.info(
        "Your catalog is empty. Use **Add Artwork** in the sidebar to add"
        " pieces."
    )
  else:
    styles = sorted({item.get("style", "Other") for item in artworks})
    selected_style = st.selectbox("Filter by Style", ["All"] + styles)

    filtered = (
        artworks
        if selected_style == "All"
        else [a for a in artworks if a.get("style") == selected_style]
    )

    cols = st.columns(3)
    for idx, art in enumerate(filtered):
      art_id = art.get("id", f"idx_{idx}")
      with cols[idx % 3]:
        img_path = art.get("image_path", "")
        if img_path and os.path.exists(img_path):
          st.image(img_path, use_container_width=True)
        st.subheader(art.get("title", "Untitled"))
        st.caption(f"{art.get('style', 'Other')} • {art.get('date', '')}")
        if art.get("medium"):
          st.write(f"**Medium:** {art['medium']}")
        if art.get("notes"):
          st.write(art["notes"])

        with st.expander("✏️ Edit Details"):
          with st.form(key=f"edit_form_{art_id}"):
            edited_title = st.text_input("Title", value=art.get("title", ""))
            edited_style = st.text_input("Style", value=art.get("style", ""))
            edited_medium = st.text_input("Medium", value=art.get("medium", ""))
            edited_notes = st.text_area("Notes", value=art.get("notes", ""))

            if st.form_submit_button("Save Changes"):
              update_artwork(
                  artworks,
                  art_id,
                  edited_title,
                  edited_style,
                  edited_medium,
                  edited_notes,
              )
              st.rerun()

        if st.button("🗑️ Delete", key=f"del_{art_id}"):
          delete_artwork(artworks, art)
          st.rerun()