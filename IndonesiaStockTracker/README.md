# IDX News Analyzer - Web Application

A modern web-based application for scraping and analyzing news related to IDX (Indonesian Stock Exchange) companies. This application provides a beautiful, responsive interface built with HTML, CSS, JavaScript, and Python Flask backend.

## Features

- **Modern Web Interface**: Beautiful, responsive design with Bootstrap 5
- **Real-time Scraping**: Scrape news from CNBC Indonesia and IDN Financials
- **Smart Analysis**: Analyze news content for keywords and stock mentions
- **Interactive Charts**: Visualize data with Chart.js
- **Advanced Filtering**: Filter results by stocks, keywords, and date ranges
- **Real-time Progress**: See scraping progress in real-time
- **Mobile Responsive**: Works on all devices

## Installation

1. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Or using uv** (recommended):
   ```bash
   uv add flask flask-cors requests beautifulsoup4 pandas trafilatura plotly
   ```

## Running the Application

### Option 1: Flask Web App (Recommended)
```bash
python web_app.py
```
Then open your browser and go to: **http://localhost:5000**

### Option 2: Direct HTML (Demo Mode)
Simply open `index.html` in your web browser. This will run in demo mode with sample data.

### Option 3: Python HTTP Server
```bash
python -m http.server 8000
```
Then open: **http://localhost:8000**

## Usage

1. **Configure Search Parameters**:
   - Choose search type (Stocks and Keywords, Stocks Only, or Keywords Only)
   - Enter stock symbols (one per line)
   - Enter keywords (one per line)
   - Select date range
   - Choose news sources

2. **Scrape and Analyze**:
   - Click "Scrape and Analyze News"
   - Watch real-time progress
   - View results in interactive charts and tables

3. **Filter Results**:
   - Use the filter dropdowns to narrow down results
   - Filter by specific stocks or keywords

## File Structure

- `index.html` - Main HTML interface
- `app.js` - Frontend JavaScript logic
- `web_app.py` - Flask backend server
- `scraper.py` - News scraping functionality
- `analyzer.py` - News analysis engine
- `utils.py` - Utility functions
- `requirements.txt` - Python dependencies

## API Endpoints

- `POST /api/scrape` - Scrape and analyze news
- `GET /api/data` - Get existing data
- `GET /api/stats` - Get statistics
- `GET /api/filter` - Filter data

## Customization

### Adding New News Sources
1. Add scraping function in `scraper.py`
2. Update the news sources selection in `index.html`
3. Add the source to the API endpoint in `web_app.py`

### Modifying the UI
- Edit `index.html` for structure changes
- Modify CSS in the `<style>` section
- Update `app.js` for functionality changes

### Styling
The application uses:
- Bootstrap 5 for responsive layout
- Custom CSS for gradients and animations
- Font Awesome for icons
- Chart.js for data visualization

## Troubleshooting

### Port Already in Use
If port 5000 is busy, modify `web_app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8080)  # Change port number
```

### Missing Dependencies
Ensure all requirements are installed:
```bash
pip install -r requirements.txt
```

### CORS Issues
The Flask app includes CORS support, but if you encounter issues, check that `flask-cors` is properly installed.

## Browser Compatibility

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## License

This project is for educational and research purposes. Please respect the terms of service of the news sources you're scraping.

## Support

For issues or questions:
1. Check the browser console for JavaScript errors
2. Check the Flask server logs for Python errors
3. Ensure all dependencies are properly installed
4. Verify that the news sources are accessible
