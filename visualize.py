"""
Generate interactive HTML visualization of Iris classifier predictions
"""
import joblib
import numpy as np
from sklearn.datasets import load_iris
import webbrowser
import os

def create_visualization():
    """Create interactive HTML visualization"""
    
    # Load model and data
    model = joblib.load('model.joblib')
    scaler = joblib.load('scaler.joblib')
    iris = load_iris()
    
    # Generate predictions for all samples
    X_scaled = scaler.transform(iris.data)
    predictions = model.predict(X_scaled)
    probabilities = model.predict_proba(X_scaled)
    
    # Create HTML
    html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Iris Classifier - Interactive Visualization</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        header {
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }
        h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        .subtitle {
            font-size: 1.1em;
            opacity: 0.9;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            text-align: center;
        }
        .stat-card h3 {
            color: #667eea;
            margin-bottom: 10px;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .stat-value {
            font-size: 2em;
            font-weight: bold;
            color: #333;
        }
        .charts {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .chart-container {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .chart-title {
            font-size: 1.2em;
            font-weight: bold;
            color: #333;
            margin-bottom: 15px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            background: white;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        thead {
            background: #667eea;
            color: white;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #eee;
        }
        tbody tr:hover {
            background: #f5f5f5;
        }
        .correct {
            background: #d4edda;
            color: #155724;
            font-weight: bold;
        }
        .incorrect {
            background: #f8d7da;
            color: #721c24;
            font-weight: bold;
        }
        .prob-bar {
            display: inline-block;
            height: 20px;
            background: #667eea;
            border-radius: 4px;
            min-width: 20px;
            text-align: center;
            color: white;
            font-size: 0.8em;
        }
        .footer {
            text-align: center;
            color: white;
            margin-top: 40px;
            padding: 20px;
            opacity: 0.8;
        }
        .species {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.9em;
            font-weight: bold;
        }
        .setosa {
            background: #ff6b6b;
            color: white;
        }
        .versicolor {
            background: #4ecdc4;
            color: white;
        }
        .virginica {
            background: #45b7d1;
            color: white;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🌸 Iris Classifier - Interactive Visualization</h1>
            <p class="subtitle">Random Forest Classification Results</p>
        </header>
        
        <div class="stats">
            <div class="stat-card">
                <h3>Total Samples</h3>
                <div class="stat-value">150</div>
            </div>
            <div class="stat-card">
                <h3>Accuracy</h3>
                <div class="stat-value" id="accuracy">--</div>
            </div>
            <div class="stat-card">
                <h3>Model Type</h3>
                <div class="stat-value" style="font-size: 1em;">Random Forest</div>
            </div>
            <div class="stat-card">
                <h3>Features</h3>
                <div class="stat-value">4</div>
            </div>
        </div>
        
        <div class="charts">
            <div class="chart-container">
                <div class="chart-title">📊 Predictions Distribution</div>
                <div id="predictionChart"></div>
            </div>
            <div class="chart-container">
                <div class="chart-title">🎯 Confidence Distribution</div>
                <div id="confidenceChart"></div>
            </div>
        </div>
        
        <div style="background: white; padding: 20px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
            <div class="chart-title" style="margin-bottom: 20px;">📋 Detailed Predictions</div>
            <table>
                <thead>
                    <tr>
                        <th>#</th>
                        <th>Sepal Length</th>
                        <th>Sepal Width</th>
                        <th>Petal Length</th>
                        <th>Petal Width</th>
                        <th>True Species</th>
                        <th>Predicted Species</th>
                        <th>Confidence</th>
                        <th>Result</th>
                    </tr>
                </thead>
                <tbody id="dataTable">
                </tbody>
            </table>
        </div>
        
        <div class="footer">
            <p>✨ Interactive Iris Classifier Visualization</p>
            <p style="font-size: 0.9em; margin-top: 10px;">Generated from trained Random Forest model</p>
        </div>
    </div>
    
    <script>
        const data = """ + str({
            'features': iris.data.tolist(),
            'true_labels': iris.target.tolist(),
            'predictions': predictions.tolist(),
            'probabilities': probabilities.tolist(),
            'target_names': iris.target_names.tolist()
        }).replace("'", '"') + """;
        
        // Calculate accuracy
        let correct = 0;
        for (let i = 0; i < data.true_labels.length; i++) {
            if (data.true_labels[i] === data.predictions[i]) {
                correct++;
            }
        }
        const accuracy = (correct / data.true_labels.length * 100).toFixed(2);
        document.getElementById('accuracy').textContent = accuracy + '%';
        
        // Prediction distribution chart
        const speciesCounts = [0, 0, 0];
        data.predictions.forEach(p => speciesCounts[p]++);
        
        const predTrace = {
            x: data.target_names,
            y: speciesCounts,
            type: 'bar',
            marker: {
                color: ['#ff6b6b', '#4ecdc4', '#45b7d1']
            }
        };
        
        Plotly.newPlot('predictionChart', [predTrace], {
            title: '',
            xaxis: { title: 'Species' },
            yaxis: { title: 'Count' },
            margin: { l: 40, r: 40, t: 40, b: 40 }
        }, { responsive: true });
        
        // Confidence distribution
        const confidences = data.probabilities.map((p, i) => p[data.predictions[i]]);
        const confidenceTrace = {
            x: confidences,
            type: 'histogram',
            nbinsx: 20,
            marker: { color: '#667eea' }
        };
        
        Plotly.newPlot('confidenceChart', [confidenceTrace], {
            title: '',
            xaxis: { title: 'Confidence' },
            yaxis: { title: 'Frequency' },
            margin: { l: 40, r: 40, t: 40, b: 40 }
        }, { responsive: true });
        
        // Populate table
        const tbody = document.getElementById('dataTable');
        for (let i = 0; i < Math.min(150, data.true_labels.length); i++) {
            const row = document.createElement('tr');
            const prediction = data.predictions[i];
            const trueLabel = data.true_labels[i];
            const isCorrect = prediction === trueLabel;
            const confidence = (data.probabilities[i][prediction] * 100).toFixed(1);
            
            row.innerHTML = `
                <td>${i + 1}</td>
                <td>${data.features[i][0].toFixed(1)}</td>
                <td>${data.features[i][1].toFixed(1)}</td>
                <td>${data.features[i][2].toFixed(1)}</td>
                <td>${data.features[i][3].toFixed(1)}</td>
                <td><span class="species ${data.target_names[trueLabel].toLowerCase()}">${data.target_names[trueLabel]}</span></td>
                <td><span class="species ${data.target_names[prediction].toLowerCase()}">${data.target_names[prediction]}</span></td>
                <td>${confidence}%</td>
                <td class="${isCorrect ? 'correct' : 'incorrect'}">${isCorrect ? '✓ CORRECT' : '✗ WRONG'}</td>
            `;
            tbody.appendChild(row);
        }
    </script>
</body>
</html>
"""
    
    # Save HTML
    with open('visualization.html', 'w') as f:
        f.write(html)
    
    print("✓ HTML visualization created: visualization.html")
    print("Opening in Chrome...")
    
    # Open in Chrome
    file_path = os.path.abspath('visualization.html')
    webbrowser.open('file://' + file_path)

if __name__ == "__main__":
    create_visualization()
