"""
GiftMatch Flask Web App
"""

from flask import Flask, render_template, request, jsonify
from modules.pipeline import recommend_gifts_dynamic

app = Flask(__name__)


@app.route('/')
def home():
    """Render the main page."""
    return render_template('index.html')


@app.route('/api/recommend', methods=['POST'])
def api_recommend():
    """API endpoint for gift recommendations."""
    data = request.json
    
    # Recipient info from form
    recipient_info = {
        'name': data.get('name', 'Gift Recipient'),
        'age': data.get('age', ''),
        'gender': data.get('gender', ''),
        'location': data.get('location', ''),
        'hobbies': data.get('hobbies', ''),
        'food_preferences': data.get('food_preferences', []),
        'preferred_colors': data.get('preferred_colors', []),
        'preferred_sizes': data.get('preferred_sizes', []),
        'min_rating': float(data.get('min_rating', 0)),
        'max_shipping_days': int(data.get('max_shipping_days', 14)) if data.get('max_shipping_days') else 14,
    }
    
    # Gift parameters
    occasion = data.get('occasion', 'birthday')
    budget_min = float(data.get('budget_min', 0))
    budget_max = float(data.get('budget_max', 100))
    
    result = recommend_gifts_dynamic(
        recipient_info=recipient_info,
        occasion=occasion,
        budget_min=budget_min,
        budget_max=budget_max
    )
    
    if result.success:
        recommendations = []
        for rec in result.output.recommendations:
            recommendations.append({
                'rank': rec.rank,
                'name': rec.product_name,
                'price': rec.price,
                'retailer': rec.retailer,
                'url': rec.url,
                'rationale': rec.rationale,
                'highlights': rec.match_highlights,
                'delivery': rec.delivery_estimate,
                'confidence': rec.confidence.value
            })
        
        return jsonify({
            'success': True,
            'summary': result.output.summary,
            'recommendations': recommendations
        })
    else:
        return jsonify({
            'success': False,
            'error': result.error_message
        })


if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
