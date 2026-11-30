import streamlit as st

st.set_page_config(page_title="My Art Studio", layout="wide")

gallery_page = st.Page(
    "views/gallery.py", title="Art Gallery", icon="🎨", default=True
)
upload_page = st.Page("views/add_artwork.py", title="Add Artwork", icon="➕")
grid_page = st.Page(
    "views/grid_maker.py", title="Reference Grid Maker", icon="📐"
)
editor_page = st.Page(
    "views/image_editor.py", title="Image Editor", icon="🎛️"
)

pg = st.navigation({
    "Portfolio": [gallery_page, upload_page],
    "Studio Tools": [grid_page, editor_page],
})
pg.run()
         
    
    





        