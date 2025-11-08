import os
import time
# Import the main components from Flask
from flask import Flask, render_template, request, send_file, after_this_request
# Import the core library for browser control
from playwright.sync_api import sync_playwright 

# --- FLASK SETUP ---
app = Flask(__name__)
# Directory for temporary files; essential for handling multiple conversions
TEMP_DIR = 'temp_pdfs' 

if not os.path.exists(TEMP_DIR):
    os.makedirs(TEMP_DIR)

# --- CORE CONVERSION LOGIC ---

def gemini_share_to_pdf(url: str, output_filename: str) -> bool:
    """
    Converts a Gemini share link URL into a PDF file using a headless browser.
    Returns True on success, False on failure.
    """
    try:
        # Using a context manager ensures the browser is closed even if an error occurs
        with sync_playwright() as p:
            # 1. Launch a headless Chrome browser
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            # 2. Navigate to the URL and wait for the network to settle
            page.goto(url, wait_until="networkidle")

            # 3. Wait for the main story content element to ensure the text is loaded dynamically
            # We use a 30-second timeout here, as loading can sometimes be slow.
            page.wait_for_selector('div[role="main"]', timeout=30000) 

            # 4. Generate the PDF, including background styles and margins
            page.pdf(
                path=output_filename, 
                format="A4",
                print_background=True,
                margin={'top': '1cm', 'bottom': '1cm', 'left': '1cm', 'right': '1cm'}
            )

            browser.close()
            return True

    except Exception as e:
        print(f"❌ Error during PDF generation for URL {url}: {e}")
        return False

# --- FLASK ROUTES (Web Interface) ---

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        gemini_url = request.form.get('gemini_url')
        
        # Basic validation
        if not gemini_url or not gemini_url.startswith('https://gemini.google.com/share/'):
            return render_template('index.html', error="Please enter a valid Gemini share link (starting with https://gemini.google.com/share/).")

        # Generate a unique temporary filename
        timestamp = int(time.time())
        output_filename = os.path.join(TEMP_DIR, f'story_{timestamp}.pdf')
        
        # Call the conversion function
        if gemini_share_to_pdf(gemini_url, output_filename):

            # Use after_this_request to automatically delete the file
            # after Flask has sent it to the user. This keeps the server clean.
            @after_this_request
            def remove_file(response):
                try:
                    os.remove(output_filename)
                except Exception as e:
                    app.logger.error(f"Error removing temp file {output_filename}: {e}")
                return response

            # Serve the generated PDF file for the user to download
            return send_file(
                output_filename, 
                as_attachment=True, 
                download_name='Gemini_Story_Converted.pdf',
                mimetype='application/pdf'
            )
        else:
            return render_template('index.html', error="Conversion failed. The link might be protected, broken, or the content took too long to load.")
            
    # Display the HTML form on a GET request
    return render_template('index.html')

if __name__ == '__main__':
    # Use this only for local testing.
    # Production servers (like Render) will use gunicorn and the 'startCommand'.
    print("Running Flask app locally. Access at http://127.0.0.1:5000/")
    app.run(debug=True)