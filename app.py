import os
import logging
from flask import Flask, render_template, request, redirect, url_for
from pathlib import Path
import pandas as pd
from docling.document_converter import DocumentConverter

# Setup logging
logging.basicConfig(level=logging.INFO)
_log = logging.getLogger(__name__)

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize Docling Converter once for efficiency
doc_converter = DocumentConverter()

@app.route('/', methods=['GET', 'POST'])
def index():
    tables_data = []
    
    if request.method == 'POST':
        if 'file' not in request.files:
            return redirect(request.url)
        
        file = request.files['file']
        if file.filename == '':
            return redirect(request.url)

        if file:
            # Save file temporarily
            file_path = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(file_path)

            # Process with Docling
            _log.info(f"Processing file: {file_path}")
            conv_res = doc_converter.convert(file_path)
            
            # Extract tables to pass to the frontend
            for table_ix, table in enumerate(conv_res.document.tables):
                df = table.export_to_dataframe(doc=conv_res.document)
                # Convert dataframe to HTML table for easy rendering
                tables_data.append({
                    "id": table_ix + 1,
                    "html": df.to_html(classes='table table-striped', index=False)
                })
            
            # Clean up: remove the uploaded file after processing
            os.remove(file_path)

    return render_template('index.html', tables=tables_data)

if __name__ == '__main__':
    # Use the PORT environment variable provided by Render, default to 5000
    port = int(os.environ.get("PORT", 5000))
    
    # Bind to 0.0.0.0 to make it accessible to the external network
    app.run(host='0.0.0.0', port=port)