let sentimentChart, keywordsChart, comparisonChart;

document.getElementById('rating').addEventListener('input', (e) => {
    document.getElementById('ratingValue').textContent = e.target.value;
});

async function uploadFile() {
    const fileInput = document.getElementById('fileInput');
    const files = fileInput.files;
    
    if (files.length === 0) {
        alert('Please select at least one file');
        return;
    }
    
    const statusDiv = document.getElementById('uploadStatus');
    statusDiv.innerHTML = `<span style="color: #667eea;">Uploading ${files.length} file(s)...</span>`;
    
    let totalProcessed = 0;
    let successCount = 0;
    let failCount = 0;
    
    for (let i = 0; i < files.length; i++) {
        const formData = new FormData();
        formData.append('file', files[i]);
        
        try {
            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (data.success) {
                successCount++;
                totalProcessed += parseInt(data.message.match(/\d+/)[0]);
            } else {
                failCount++;
            }
        } catch (error) {
            failCount++;
            console.error('Error:', error);
        }
    }
    
    if (failCount === 0) {
        statusDiv.innerHTML = `<span style="color: #4caf50;">✓ Successfully processed ${totalProcessed} reviews from ${files.length} file(s)</span>`;
    } else {
        statusDiv.innerHTML = `<span style="color: #ff9800;">⚠ Processed ${successCount} file(s), ${failCount} failed</span>`;
    }
    
    fileInput.value = '';
    loadProducts();
    loadAnalytics();
    loadComparison();
}

async function addProduct() {
    const productName = document.getElementById('newProductName').value.trim();
    if (!productName) return;
    
    try {
        const response = await fetch('/api/products', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({name: productName})
        });
        
        const data = await response.json();
        if (data.success) {
            document.getElementById('newProductName').value = '';
            loadProducts();
        } else {
            alert(data.error);
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

async function loadProducts() {
    try {
        const response = await fetch('/api/products');
        const data = await response.json();
        
        const productsList = document.getElementById('productsList');
        const productSelect = document.getElementById('productSelect');
        const analyticsProduct = document.getElementById('analyticsProduct');
        
        productsList.innerHTML = data.products.map(p => 
            `<span class="product-tag">${p}</span>`
        ).join('');
        
        productSelect.innerHTML = '<option value="">-- Choose Product --</option>' + 
            data.products.map(p => `<option value="${p}">${p}</option>`).join('');
        
        analyticsProduct.innerHTML = '<option value="">All Products</option>' + 
            data.products.map(p => `<option value="${p}">${p}</option>`).join('');
        
        loadComparison();
    } catch (error) {
        console.error('Error:', error);
    }
}

document.getElementById('reviewForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const reviewText = document.getElementById('reviewText').value;
    const rating = parseInt(document.getElementById('rating').value);
    const product = document.getElementById('productSelect').value;
    
    if (!product) {
        alert('Please select a product');
        return;
    }
    
    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({review: reviewText, rating: rating, product: product})
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayResult(data.analysis);
            document.getElementById('reviewForm').reset();
            document.getElementById('ratingValue').textContent = '3';
            loadAnalytics();
            loadComparison();
        } else {
            alert(data.error);
        }
    } catch (error) {
        console.error('Error:', error);
    }
});

function displayResult(analysis) {
    const container = document.getElementById('resultsContainer');
    const sentimentClass = `sentiment-${analysis.sentiment}`;
    
    const resultHTML = `
        <div class="result-item">
            <div>
                <strong>Product:</strong> ${analysis.product} | 
                <span class="sentiment-badge ${sentimentClass}">${analysis.sentiment.toUpperCase()}</span>
                <strong>Rating:</strong> ${analysis.rating}/5 ⭐
                <strong>Polarity:</strong> ${analysis.polarity}
            </div>
            <p style="margin-top: 10px; color: #555;">${analysis.text}</p>
            <div class="keywords">
                <strong>Keywords:</strong>
                ${analysis.keywords.map(k => `<span class="keyword-tag">${k}</span>`).join('')}
            </div>
        </div>
    `;
    
    container.innerHTML = resultHTML + container.innerHTML;
}

async function loadAnalytics() {
    try {
        const product = document.getElementById('analyticsProduct').value;
        const url = product ? `/api/analytics?product=${product}` : '/api/analytics';
        const response = await fetch(url);
        const data = await response.json();
        
        if (data.error) {
            document.getElementById('totalReviews').textContent = '0';
            document.getElementById('avgRating').textContent = '0.0';
            document.getElementById('positivePercent').textContent = '0%';
            document.getElementById('negativePercent').textContent = '0%';
            return;
        }
        
        document.getElementById('totalReviews').textContent = data.total_reviews;
        document.getElementById('avgRating').textContent = data.avg_rating;
        
        const total = data.total_reviews;
        const positive = data.sentiments.positive || 0;
        const negative = data.sentiments.negative || 0;
        
        document.getElementById('positivePercent').textContent = 
            `${Math.round(positive/total*100)}%`;
        document.getElementById('negativePercent').textContent = 
            `${Math.round(negative/total*100)}%`;
        
        updateCharts(data);
    } catch (error) {
        console.error('Error:', error);
    }
}

function updateCharts(data) {
    const sentimentData = {
        labels: ['Positive', 'Negative', 'Neutral'],
        datasets: [{
            data: [
                data.sentiments.positive || 0,
                data.sentiments.negative || 0,
                data.sentiments.neutral || 0
            ],
            backgroundColor: ['#4caf50', '#f44336', '#ff9800']
        }]
    };
    
    if (sentimentChart) sentimentChart.destroy();
    
    sentimentChart = new Chart(document.getElementById('sentimentChart'), {
        type: 'doughnut',
        data: sentimentData,
        options: {
            responsive: true,
            plugins: {
                legend: {position: 'bottom'},
                title: {display: true, text: 'Sentiment Distribution'}
            }
        }
    });
    
    const keywordLabels = data.top_keywords.slice(0, 8).map(k => k.word);
    const keywordCounts = data.top_keywords.slice(0, 8).map(k => k.count);
    
    if (keywordsChart) keywordsChart.destroy();
    
    keywordsChart = new Chart(document.getElementById('keywordsChart'), {
        type: 'bar',
        data: {
            labels: keywordLabels,
            datasets: [{
                label: 'Frequency',
                data: keywordCounts,
                backgroundColor: '#667eea'
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {display: false},
                title: {display: true, text: 'Top Keywords'}
            },
            scales: {
                y: {beginAtZero: true}
            }
        }
    });
}

async function loadComparison() {
    try {
        const response = await fetch('/api/products/compare');
        const data = await response.json();
        
        const container = document.getElementById('comparisonContainer');
        
        if (data.comparison.length === 0) {
            container.innerHTML = '<p style="color: #999;">No products with reviews yet.</p>';
            return;
        }
        
        container.innerHTML = `
            <table>
                <thead>
                    <tr>
                        <th>Product</th>
                        <th>Total Reviews</th>
                        <th>Avg Rating</th>
                        <th>Positive</th>
                        <th>Negative</th>
                        <th>Neutral</th>
                    </tr>
                </thead>
                <tbody>
                    ${data.comparison.map(p => `
                        <tr>
                            <td><strong>${p.product}</strong></td>
                            <td>${p.total_reviews}</td>
                            <td>${p.avg_rating} ⭐</td>
                            <td><span class="sentiment-badge sentiment-positive">${p.positive}</span></td>
                            <td><span class="sentiment-badge sentiment-negative">${p.negative}</span></td>
                            <td><span class="sentiment-badge sentiment-neutral">${p.neutral}</span></td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
        
        const products = data.comparison.map(p => p.product);
        const avgRatings = data.comparison.map(p => p.avg_rating);
        
        if (comparisonChart) comparisonChart.destroy();
        
        comparisonChart = new Chart(document.getElementById('comparisonChart'), {
            type: 'bar',
            data: {
                labels: products,
                datasets: [{
                    label: 'Average Rating',
                    data: avgRatings,
                    backgroundColor: '#667eea'
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {display: true, text: 'Product Rating Comparison'}
                },
                scales: {
                    y: {beginAtZero: true, max: 5}
                }
            }
        });
    } catch (error) {
        console.error('Error:', error);
    }
}

loadProducts();
loadAnalytics();
