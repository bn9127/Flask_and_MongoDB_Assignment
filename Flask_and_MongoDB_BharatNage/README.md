# Flask & MongoDB Atlas — DevOps Assignment

**Author:** Bharat Nage  
**GitHub Repository:** https://github.com/bn9127/Flask_and_MongoDB_Assignment

## Project Structure
- `app.py`: Main Flask application containing `/api` (JSON file response), `/` (frontend form + MongoDB Atlas insert), and `/success` routes.
- `data.json`: Backend JSON data file read and served by the `/api` endpoint.
- `templates/index.html`: Frontend submission form with inline error display on failure.
- `templates/success.html`: Confirmation page displaying `"Data submitted successfully"` after redirect.
- `requirements.txt`: Python dependencies (`Flask`, `pymongo[srv]`, `python-dotenv`).
- `.env.example`: Environment variable template for MongoDB Atlas connection string.
- `Flask_and_MongoDB_Assignment_Documentation.docx`: Complete assignment documentation with screenshots, commands, and explanations.

## How to Run Locally
```bash
python -m venv venv
# Windows: venv\Scripts\activate | Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your real MongoDB Atlas connection string
python app.py
```
- Form URL: http://127.0.0.1:5000/
- JSON API URL: http://127.0.0.1:5000/api
