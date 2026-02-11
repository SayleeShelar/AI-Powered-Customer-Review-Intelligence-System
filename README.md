# 🤖 AI-Powered Customer Review Intelligence System

A professional-grade web application that leverages AI and Natural Language Processing to analyze customer reviews, extract insights, and provide actionable intelligence through an intuitive dashboard.

## ✨ Features

- **Sentiment Analysis**: Automatically classifies reviews as positive, negative, or neutral
- **Keyword Extraction**: Identifies the most important topics and themes
- **Real-time Analytics**: Interactive dashboard with live statistics
- **Visual Insights**: Beautiful charts showing sentiment distribution and keyword frequency
- **Rating System**: Integrated 1-5 star rating with reviews
- **Responsive Design**: Professional UI that works on all devices

## 🛠️ Technology Stack

- **Backend**: Flask (Python)
- **AI/NLP**: TextBlob for sentiment analysis
- **Frontend**: HTML5, CSS3, JavaScript
- **Visualization**: Chart.js
- **Design**: Modern gradient UI with responsive layout

## 📋 Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

## 🚀 Installation

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Download TextBlob Corpora** (First time only)
   ```bash
   python -m textblob.download_corpora
   ```

## ▶️ Running the Application

1. **Start the Server**
   ```bash
   python app.py
   ```

2. **Access the Application**
   - Open your browser and navigate to: `http://localhost:5000`

## 📊 How to Use

1. **Submit a Review**
   - Enter customer review text in the text area
   - Adjust the rating slider (1-5 stars)
   - Click "Analyze Review"

2. **View Analytics**
   - Monitor total reviews and average rating
   - Check sentiment distribution (positive/negative percentages)
   - Explore visual charts for deeper insights

3. **Review History**
   - See recent analysis results with keywords
   - Browse all submitted reviews with sentiment labels

## 🎯 API Endpoints

- `GET /` - Main dashboard interface
- `POST /api/analyze` - Analyze a new review
- `GET /api/analytics` - Get aggregated analytics data
- `GET /api/reviews` - Retrieve all reviews

## 🏗️ Project Structure

```
AI-Powered Customer Review Intelligence System/
├── app.py                 # Flask application & AI logic
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html        # Main dashboard template
├── static/
│   ├── css/
│   │   └── style.css     # Professional styling
│   └── js/
│       └── app.js        # Interactive functionality
└── README.md             # Documentation
```

## 🔍 AI Capabilities

- **Sentiment Polarity**: Scores from -1 (negative) to +1 (positive)
- **Keyword Extraction**: Filters stop words and identifies meaningful terms
- **Topic Analysis**: Aggregates keywords across all reviews
- **Statistical Insights**: Calculates averages and distributions

## 🎨 Design Highlights

- Modern gradient color scheme (purple/blue)
- Card-based layout for organized content
- Responsive grid system
- Interactive charts and visualizations
- Smooth animations and transitions
- Professional typography

## 📈 Future Enhancements

- Multi-language support
- Advanced topic modeling
- Export reports (PDF/CSV)
- User authentication
- Database integration
- Comparative analysis
- Trend detection over time

## 📝 License

This project is open-source and available for educational and commercial use.

## 👨‍💻 Author

Professional AI-Powered Review Intelligence System
Built with Flask, TextBlob, and modern web technologies.
