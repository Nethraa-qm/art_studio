from PIL import Image, ImageDraw
import io
import streamlit as st
st.title("📐 Reference Grid Maker")
#create the file upload utton on the frontend
uploaded_file = st.file_uploader("Choose a reference photo", type = ["jpg","jpeg","png"])
if uploaded_file is not None:
    image = Image.open(uploaded_file) 
    st.image(image, caption = "Original Reference", use_container_width = True )
    base_image = image.convert("RGB")
    width, height = base_image.size
    #user to choose number of columns
    cols = st.slider("Columns(squares across width)", min_value = 2, max_value = 30, value = 7)
    #cell size in pixels based on width and chosen columns
    cell_size = width/cols
    #square cells which fit the height
    rows = max(1, round(height/cell_size))
    #desired minimal cropping dimensions for gridded image
    desired_width = cols* cell_size
    desired_height = rows* cell_size
    #miniml cropping, never exceed the original size
    crop_w = min(width, desired_width)
    crop_h = min(height,desired_height)
    #if height is less than ideal height
    if desired_height > height and rows > 1:
        rows -= 1
        crop_h = int(round(rows*cell_size))
    #cropping both sides
    left = (width - crop_w)//2
    top = (height - crop_h)//2
    right = left + crop_w
    bottom = top + crop_h
    cropped_image = base_image.crop((left, top, right, bottom))
    grayscale_mode = st.checkbox("Grayscale(value_study)",value = False)
    if grayscale_mode:
         working_image = cropped_image.convert("L").convert("RGB")
    else :
         working_image = cropped_image
    col1, col2 = st.columns(2)
    with col1:
         line_color = st.color_picker("Grid Line Color", value = "#FFFFFF")
    with col2:
         line_width = st.slider(
            "Grid Line Thickness", min_value = 1, max_value = 8, value = 2
         )
    gridded_image = working_image.copy()
    draw = ImageDraw.Draw(gridded_image)
    cropped_w, cropped_h = gridded_image.size
    actual_cell_w = cropped_w / cols
    actual_cell_h = cropped_h / rows
    for c in range(1,cols):
        x = int(round(c*actual_cell_w))
        draw.line([(x,0),(x,cropped_h)],fill= line_color, width = line_width)
    for r in range(1,rows):
            y = int(round(r*actual_cell_h))
            draw.line([(0,y),(cropped_w,y)],fill= line_color, width = line_width)   
    trimmed_w = width - cropped_w
    trimmed_h = height - cropped_h
    st.caption(
         f"Grid: {cols} cols*{rows} rows (square cells)|"
         )
    st.image(
        gridded_image,
        caption = "Square-Gridded Reference",
        use_container_width = True,
        output_format = "PNG")
    buf = io.BytesIO()
    gridded_image.save(buf, format = "PNG")
    buf.seek(0)
    st.download_button(
        label = "Download Gridded Reference (PNG)",
        data = buf,
        file_name = "gridded_reference.png",
        mime = "image/png"
    )