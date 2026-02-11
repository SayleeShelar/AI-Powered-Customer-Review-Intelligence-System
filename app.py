from flask import Flask, render_template, request, jsonify
from textblob import TextBlob
from collections import Counter
import re
from datetime import datetime
import json
import pandas as pd
import io

app = Flask(__name__)

products_data = {}
reviews_data = []

def analyze_sentiment(text, rating):
    text_lower = text.lower()
    
    negations = ['not', 'no', 'never', 'nothing', 'nowhere', 'neither', 'nobody', 'none', "n't", 'hardly', 'barely', 'scarcely']
    positive_words = ['good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'love', 'best', 'perfect', 'awesome', 'nice', 'happy', 'satisfied']
    negative_words = ['bad', 'terrible', 'awful', 'horrible', 'worst', 'hate', 'poor', 'disappointing', 'useless', 'waste', 'broken', 'defective', 'issue', 'problem']
    
    has_negation = any(neg in text_lower for neg in negations)
    has_positive = any(pos in text_lower for pos in positive_words)
    has_negative = any(neg in text_lower for neg in negative_words)
    
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    
    if rating <= 2:
        sentiment = 'negative'
        polarity = min(polarity, -0.2)
    elif rating >= 4:
        sentiment = 'positive'
        polarity = max(polarity, 0.2)
    else:
        if 'not bad' in text_lower or 'not great' in text_lower:
            sentiment = 'neutral'
            polarity = 0.0
        elif has_negation and has_positive:
            sentiment = 'negative'
            polarity = -0.3
        elif has_negative and not has_positive:
            sentiment = 'negative'
            polarity = min(polarity, -0.1)
        elif has_positive and not has_negative:
            sentiment = 'positive'
            polarity = max(polarity, 0.1)
        else:
            sentiment = 'neutral'
            polarity = 0.0
    
    return sentiment, round(polarity, 3)

def extract_keywords(text):
    words = re.findall(r'\b[a-z]{3,}\b', text.lower())
    stop_words = {'this', 'that', 'with', 'from', 'have', 'been', 'were', 'their', 'would', 'there', 'about', 'which', 'when', 'them', 'than', 'these', 'very', 'much', 'more', 'some', 'such', 'will', 'your', 'into', 'just', 'like', 'only', 'over', 'also', 'back', 'after', 'well', 'even', 'most', 'made', 'many'}
    filtered = [w for w in words if w not in stop_words]
    return Counter(filtered).most_common(5)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'success': False, 'error': 'No file uploaded'})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'success': False, 'error': 'No file selected'})
    
    try:
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.StringIO(file.stream.read().decode('utf-8')))
        elif file.filename.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(file)
        else:
            return jsonify({'success': False, 'error': 'Invalid file format. Use CSV or Excel'})
        
        required_cols = ['product', 'review', 'rating']
        if not all(col in df.columns for col in required_cols):
            return jsonify({'success': False, 'error': f'File must have columns: {required_cols}'})
        
        processed = 0
        for _, row in df.iterrows():
            product_name = str(row['product']).strip()
            review_text = str(row['review']).strip()
            rating = int(row['rating'])
            
            if product_name not in products_data:
                products_data[product_name] = {
                    'name': product_name,
                    'reviews': [],
                    'created': datetime.now().isoformat()
                }
            
            sentiment, polarity = analyze_sentiment(review_text, rating)
            keywords = extract_keywords(review_text)
            
            review_obj = {
                'id': len(reviews_data) + 1,
                'product': product_name,
                'text': review_text,
                'rating': rating,
                'sentiment': sentiment,
                'polarity': round(polarity, 3),
                'keywords': [k[0] for k in keywords],
                'timestamp': datetime.now().isoformat()
            }
            
            reviews_data.append(review_obj)
            products_data[product_name]['reviews'].append(review_obj)
            processed += 1
        
        return jsonify({
            'success': True,
            'message': f'Processed {processed} reviews from {len(products_data)} products'
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/products', methods=['GET', 'POST'])
def manage_products():
    if request.method == 'POST':
        data = request.json
        product_name = data.get('name', '').strip()
        if product_name and product_name not in products_data:
            products_data[product_name] = {
                'name': product_name,
                'reviews': [],
                'created': datetime.now().isoformat()
            }
            return jsonify({'success': True, 'product': product_name})
        return jsonify({'success': False, 'error': 'Product exists or invalid name'})
    
    return jsonify({'products': list(products_data.keys())})

@app.route('/api/analyze', methods=['POST'])
def analyze_review():
    data = request.json
    text = data.get('review', '')
    rating = data.get('rating', 3)
    product_name = data.get('product', '')
    
    if not product_name or product_name not in products_data:
        return jsonify({'success': False, 'error': 'Invalid product'})
    
    sentiment, polarity = analyze_sentiment(text, rating)
    keywords = extract_keywords(text)
    
    review_obj = {
        'id': len(reviews_data) + 1,
        'product': product_name,
        'text': text,
        'rating': rating,
        'sentiment': sentiment,
        'polarity': round(polarity, 3),
        'keywords': [k[0] for k in keywords],
        'timestamp': datetime.now().isoformat()
    }
    
    reviews_data.append(review_obj)
    products_data[product_name]['reviews'].append(review_obj)
    
    return jsonify({
        'success': True,
        'analysis': review_obj
    })

@app.route('/api/analytics')
def get_analytics():
    product_name = request.args.get('product')
    
    if product_name and product_name in products_data:
        product_reviews = products_data[product_name]['reviews']
    else:
        product_reviews = reviews_data
    
    if not product_reviews:
        return jsonify({'error': 'No data available'})
    
    sentiments = Counter([r['sentiment'] for r in product_reviews])
    avg_rating = sum(r['rating'] for r in product_reviews) / len(product_reviews)
    
    all_keywords = []
    for r in product_reviews:
        all_keywords.extend(r['keywords'])
    top_keywords = Counter(all_keywords).most_common(10)
    
    return jsonify({
        'product': product_name,
        'total_reviews': len(product_reviews),
        'sentiments': dict(sentiments),
        'avg_rating': round(avg_rating, 2),
        'top_keywords': [{'word': k[0], 'count': k[1]} for k in top_keywords],
        'recent_reviews': product_reviews[-5:][::-1]
    })

@app.route('/api/products/compare')
def compare_products():
    comparison = []
    for product_name, product_data in products_data.items():
        reviews = product_data['reviews']
        if reviews:
            sentiments = Counter([r['sentiment'] for r in reviews])
            avg_rating = sum(r['rating'] for r in reviews) / len(reviews)
            comparison.append({
                'product': product_name,
                'total_reviews': len(reviews),
                'avg_rating': round(avg_rating, 2),
                'positive': sentiments.get('positive', 0),
                'negative': sentiments.get('negative', 0),
                'neutral': sentiments.get('neutral', 0)
            })
    return jsonify({'comparison': comparison})

@app.route('/api/reviews')
def get_reviews():
    product_name = request.args.get('product')
    
    if product_name and product_name in products_data:
        product_reviews = products_data[product_name]['reviews']
        return jsonify({'reviews': product_reviews[::-1]})
    
    return jsonify({'reviews': reviews_data[::-1]})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
