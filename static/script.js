/* ═══════════════════════════════════════════
   SentimentScope — Interactive Frontend
   ═══════════════════════════════════════════ */

// ── Particle Background ──
class ParticleSystem {
    constructor(canvas) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.particles = [];
        this.resize();
        window.addEventListener('resize', () => this.resize());
        this.init();
        this.animate();
    }

    resize() {
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight;
    }

    init() {
        const count = Math.min(60, Math.floor(window.innerWidth / 25));
        for (let i = 0; i < count; i++) {
            this.particles.push({
                x: Math.random() * this.canvas.width,
                y: Math.random() * this.canvas.height,
                size: Math.random() * 2 + 0.5,
                speedX: (Math.random() - 0.5) * 0.4,
                speedY: (Math.random() - 0.5) * 0.3,
                opacity: Math.random() * 0.4 + 0.1,
                hue: Math.random() > 0.5 ? 40 : 260 // gold or purple
            });
        }
    }

    animate() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

        this.particles.forEach(p => {
            p.x += p.speedX;
            p.y += p.speedY;

            if (p.x < 0) p.x = this.canvas.width;
            if (p.x > this.canvas.width) p.x = 0;
            if (p.y < 0) p.y = this.canvas.height;
            if (p.y > this.canvas.height) p.y = 0;

            this.ctx.beginPath();
            this.ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
            this.ctx.fillStyle = `hsla(${p.hue}, 80%, 70%, ${p.opacity})`;
            this.ctx.fill();
        });

        // Draw connections
        for (let i = 0; i < this.particles.length; i++) {
            for (let j = i + 1; j < this.particles.length; j++) {
                const dx = this.particles[i].x - this.particles[j].x;
                const dy = this.particles[i].y - this.particles[j].y;
                const dist = Math.sqrt(dx * dx + dy * dy);

                if (dist < 120) {
                    this.ctx.beginPath();
                    this.ctx.moveTo(this.particles[i].x, this.particles[i].y);
                    this.ctx.lineTo(this.particles[j].x, this.particles[j].y);
                    this.ctx.strokeStyle = `rgba(139, 92, 246, ${0.06 * (1 - dist / 120)})`;
                    this.ctx.lineWidth = 0.5;
                    this.ctx.stroke();
                }
            }
        }

        requestAnimationFrame(() => this.animate());
    }
}

// ── Typing Effect ──
class TypeWriter {
    constructor(element, text, speed = 40) {
        this.element = element;
        this.text = text;
        this.speed = speed;
        this.index = 0;
        this.type();
    }

    type() {
        if (this.index < this.text.length) {
            this.element.textContent += this.text.charAt(this.index);
            this.index++;
            setTimeout(() => this.type(), this.speed);
        }
    }
}

// ── Counter Animation ──
function animateCounters() {
    const counters = document.querySelectorAll('[data-count]');
    counters.forEach(counter => {
        const target = parseInt(counter.getAttribute('data-count'));
        const duration = 2000;
        const start = performance.now();

        function update(now) {
            const elapsed = now - start;
            const progress = Math.min(elapsed / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            const current = Math.floor(eased * target);

            if (target >= 1000) {
                counter.textContent = current.toLocaleString();
            } else {
                counter.textContent = current;
            }

            if (progress < 1) requestAnimationFrame(update);
        }

        requestAnimationFrame(update);
    });
}

// ── Chart.js Config ──
const chartDefaults = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: {
            labels: {
                color: '#94a3b8',
                font: { family: 'Inter', size: 12 },
                padding: 16
            }
        },
        tooltip: {
            backgroundColor: 'rgba(17, 24, 39, 0.9)',
            titleColor: '#f1f5f9',
            bodyColor: '#94a3b8',
            borderColor: 'rgba(255,255,255,0.1)',
            borderWidth: 1,
            cornerRadius: 8,
            padding: 12,
            titleFont: { family: 'Outfit', weight: '600' },
            bodyFont: { family: 'Inter' }
        }
    },
    scales: {
        x: {
            ticks: { color: '#64748b', font: { family: 'Inter', size: 11 } },
            grid: { color: 'rgba(255,255,255,0.03)' }
        },
        y: {
            ticks: { color: '#64748b', font: { family: 'Inter', size: 11 } },
            grid: { color: 'rgba(255,255,255,0.03)' },
            suggestedMin: 0,
            suggestedMax: 1
        }
    }
};

// ── Color Palette ──
const colors = {
    bow: { bg: 'rgba(99, 102, 241, 0.7)', border: '#6366f1' },        // indigo
    tfidf: { bg: 'rgba(245, 158, 11, 0.7)', border: '#f59e0b' },       // amber
    precision: { bg: 'rgba(14, 165, 233, 0.7)', border: '#0ea5e9' },   // sky
    recall: { bg: 'rgba(249, 115, 22, 0.7)', border: '#f97316' },       // orange
    positive: '#22c55e',
    negative: '#ef4444'
};

// ── Sample Reviews ──
const sampleReviews = [
    "This movie was absolutely incredible! The performances were breathtaking, the cinematography was stunning, and the story kept me captivated from start to finish. A true masterpiece that deserves every award it receives.",
    "What a terrible waste of time. The plot made no sense, the acting was wooden, and I found myself checking my watch every five minutes. I can't believe they spent millions making this disaster.",
    "A solid film with great character development. While the pacing was a bit slow in the middle, the powerful ending made it all worth it. The lead actor delivered one of the best performances of the year.",
    "Boring, predictable, and completely devoid of any originality. Every plot twist could be seen from a mile away. Save your money and skip this one.",
    "An emotional rollercoaster that left me in tears. Beautiful storytelling combined with an incredible soundtrack creates an unforgettable cinematic experience."
];

// ══════════════════════════
// MAIN APP
// ══════════════════════════
document.addEventListener('DOMContentLoaded', () => {
    // Initialize particles
    new ParticleSystem(document.getElementById('particles-canvas'));

    // Typing effect
    setTimeout(() => {
        new TypeWriter(
            document.getElementById('hero-subtitle'),
            'Analyzing 20,000+ IMDB reviews using Naive Bayes, Logistic Regression & SVM models.',
            35
        );
    }, 1200);

    // Counter animation
    setTimeout(animateCounters, 800);

    // Navbar scroll effect
    const navbar = document.getElementById('navbar');
    window.addEventListener('scroll', () => {
        navbar.classList.toggle('scrolled', window.scrollY > 50);
    });

    // Mobile nav toggle
    const toggle = document.getElementById('nav-toggle');
    const navLinks = document.querySelector('.nav-links');
    toggle.addEventListener('click', () => {
        navLinks.classList.toggle('active');
    });

    // Close mobile nav on link click
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', () => navLinks.classList.remove('active'));
    });

    // Scroll reveal for overview cards
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('revealed');
            }
        });
    }, { threshold: 0.1 });

    document.querySelectorAll('.reveal-card').forEach(card => observer.observe(card));

    // ── PREDICTOR ──
    const reviewInput = document.getElementById('review-input');
    const wordCount = document.getElementById('word-count');
    const analyzeBtn = document.getElementById('analyze-btn');
    const clearBtn = document.getElementById('clear-btn');
    const sampleBtn = document.getElementById('sample-btn');
    const resultPlaceholder = document.getElementById('result-placeholder');
    const resultContent = document.getElementById('result-content');

    // Word count
    reviewInput.addEventListener('input', () => {
        const words = reviewInput.value.trim().split(/\s+/).filter(w => w.length > 0);
        wordCount.textContent = `${words.length} word${words.length !== 1 ? 's' : ''}`;
    });

    // Clear button
    clearBtn.addEventListener('click', () => {
        reviewInput.value = '';
        wordCount.textContent = '0 words';
        resultPlaceholder.style.display = '';
        resultContent.style.display = 'none';
    });

    // Sample review
    sampleBtn.addEventListener('click', () => {
        const sample = sampleReviews[Math.floor(Math.random() * sampleReviews.length)];
        reviewInput.value = sample;
        reviewInput.dispatchEvent(new Event('input'));
    });

    // Analyze button
    analyzeBtn.addEventListener('click', async () => {
        const review = reviewInput.value.trim();
        if (!review) return;

        analyzeBtn.classList.add('loading');
        analyzeBtn.disabled = true;

        try {
            const res = await fetch('/api/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ review })
            });

            if (!res.ok) throw new Error('Prediction failed');

            const data = await res.json();
            displayResult(data);
        } catch (err) {
            console.error('Prediction error:', err);
            alert('Could not connect to the server. Make sure the Flask app is running.');
        } finally {
            analyzeBtn.classList.remove('loading');
            analyzeBtn.disabled = false;
        }
    });

    function displayResult(data) {
        resultPlaceholder.style.display = 'none';
        resultContent.style.display = '';

        const sentimentDiv = document.getElementById('result-sentiment');
        const emoji = document.getElementById('sentiment-emoji');
        const label = document.getElementById('sentiment-label');

        sentimentDiv.className = 'result-sentiment ' + data.sentiment;
        emoji.textContent = data.sentiment === 'positive' ? '😊' : '😞';
        label.textContent = data.sentiment === 'positive' ? 'Positive' : 'Negative';

        document.getElementById('confidence-value').textContent = data.confidence + '%';

        // Animate confidence bar
        setTimeout(() => {
            document.getElementById('confidence-fill').style.width = data.confidence + '%';
        }, 100);

        // Probability bars
        setTimeout(() => {
            document.getElementById('pos-bar').style.width = data.positive_probability + '%';
            document.getElementById('neg-bar').style.width = data.negative_probability + '%';
        }, 200);

        document.getElementById('pos-value').textContent = data.positive_probability + '%';
        document.getElementById('neg-value').textContent = data.negative_probability + '%';

        document.getElementById('meta-words').textContent = data.word_count;
        document.getElementById('meta-processed').textContent = data.processed_word_count;
    }

    // Also support Ctrl+Enter
    reviewInput.addEventListener('keydown', (e) => {
        if (e.ctrlKey && e.key === 'Enter') {
            analyzeBtn.click();
        }
    });

    // ── LOAD RESULTS & BUILD DASHBOARD ──
    loadResults();
});


async function loadResults() {
    try {
        const res = await fetch('/api/results');
        const data = await res.json();
        buildDashboard(data);
    } catch (err) {
        console.error('Could not load results:', err);
        // Use fallback data structure
    }
}


function buildDashboard(data) {
    const { dataset, results } = data;

    // ── Stats ──
    document.getElementById('stat-total').textContent = dataset.total_reviews.toLocaleString();
    document.getElementById('stat-subset').textContent = dataset.subset_used.toLocaleString();
    document.getElementById('stat-train').textContent = dataset.train_size.toLocaleString();
    document.getElementById('stat-test').textContent = dataset.test_size.toLocaleString();

    // ── Dataset Pie Chart ──
    new Chart(document.getElementById('dataset-chart'), {
        type: 'doughnut',
        data: {
            labels: ['Positive', 'Negative'],
            datasets: [{
                data: [dataset.positive, dataset.negative],
                backgroundColor: [colors.positive, colors.negative],
                borderColor: 'rgba(10, 14, 26, 0.8)',
                borderWidth: 3,
                hoverOffset: 8
            }]
        },
        options: {
            responsive: true,
            cutout: '60%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: '#94a3b8', font: { family: 'Inter', size: 12 }, padding: 20 }
                }
            }
        }
    });

    // ── Results Table ──
    const tbody = document.getElementById('results-tbody');
    let bestF1 = 0;
    let bestIdx = 0;
    results.forEach((r, i) => {
        if (r.f1 > bestF1) { bestF1 = r.f1; bestIdx = i; }
    });

    results.forEach((r, i) => {
        const tr = document.createElement('tr');
        if (i === bestIdx) tr.classList.add('best-row');
        tr.innerHTML = `
            <td>${r.model}${i === bestIdx ? ' 🏆' : ''}</td>
            <td>${r.features}</td>
            <td>${r.accuracy}</td>
            <td>${r.precision}</td>
            <td>${r.recall}</td>
            <td>${r.f1}</td>
        `;
        tbody.appendChild(tr);
    });

    // ── Accuracy Chart ──
    const models = ['Naive Bayes', 'Logistic Regression', 'SVM'];
    const bowAccs = models.map(m => results.find(r => r.model === m && r.features === 'BoW')?.accuracy || 0);
    const tfidfAccs = models.map(m => results.find(r => r.model === m && r.features === 'TF-IDF')?.accuracy || 0);

    new Chart(document.getElementById('accuracy-chart'), {
        type: 'bar',
        data: {
            labels: models,
            datasets: [
                { label: 'BoW', data: bowAccs, backgroundColor: colors.bow.bg, borderColor: colors.bow.border, borderWidth: 1, borderRadius: 6 },
                { label: 'TF-IDF', data: tfidfAccs, backgroundColor: colors.tfidf.bg, borderColor: colors.tfidf.border, borderWidth: 1, borderRadius: 6 }
            ]
        },
        options: {
            ...chartDefaults,
            plugins: {
                ...chartDefaults.plugins,
                tooltip: {
                    ...chartDefaults.plugins.tooltip,
                    callbacks: {
                        label: ctx => `${ctx.dataset.label}: ${(ctx.parsed.y * 100).toFixed(1)}%`
                    }
                }
            },
            scales: {
                ...chartDefaults.scales,
                y: { ...chartDefaults.scales.y, suggestedMax: 1.05, ticks: { ...chartDefaults.scales.y.ticks, callback: v => (v * 100) + '%' } }
            }
        }
    });

    // ── F1 Chart ──
    const bowF1s = models.map(m => results.find(r => r.model === m && r.features === 'BoW')?.f1 || 0);
    const tfidfF1s = models.map(m => results.find(r => r.model === m && r.features === 'TF-IDF')?.f1 || 0);

    new Chart(document.getElementById('f1-chart'), {
        type: 'bar',
        data: {
            labels: models,
            datasets: [
                { label: 'BoW', data: bowF1s, backgroundColor: 'rgba(34, 197, 94, 0.6)', borderColor: '#22c55e', borderWidth: 1, borderRadius: 6 },
                { label: 'TF-IDF', data: tfidfF1s, backgroundColor: 'rgba(239, 68, 68, 0.6)', borderColor: '#ef4444', borderWidth: 1, borderRadius: 6 }
            ]
        },
        options: {
            ...chartDefaults,
            plugins: {
                ...chartDefaults.plugins,
                tooltip: {
                    ...chartDefaults.plugins.tooltip,
                    callbacks: {
                        label: ctx => `${ctx.dataset.label}: ${(ctx.parsed.y * 100).toFixed(1)}%`
                    }
                }
            },
            scales: {
                ...chartDefaults.scales,
                y: { ...chartDefaults.scales.y, suggestedMax: 1.05, ticks: { ...chartDefaults.scales.y.ticks, callback: v => (v * 100) + '%' } }
            }
        }
    });

    // ── Precision vs Recall Chart (TF-IDF only) ──
    const tfidfResults = results.filter(r => r.features === 'TF-IDF');
    const precData = tfidfResults.map(r => r.precision);
    const recData = tfidfResults.map(r => r.recall);

    new Chart(document.getElementById('prec-recall-chart'), {
        type: 'bar',
        data: {
            labels: tfidfResults.map(r => r.model),
            datasets: [
                { label: 'Precision', data: precData, backgroundColor: colors.precision.bg, borderColor: colors.precision.border, borderWidth: 1, borderRadius: 6 },
                { label: 'Recall', data: recData, backgroundColor: colors.recall.bg, borderColor: colors.recall.border, borderWidth: 1, borderRadius: 6 }
            ]
        },
        options: {
            ...chartDefaults,
            scales: {
                ...chartDefaults.scales,
                y: { ...chartDefaults.scales.y, suggestedMax: 1.05, ticks: { ...chartDefaults.scales.y.ticks, callback: v => (v * 100) + '%' } }
            }
        }
    });

    // ── Heatmap (TF-IDF metrics) ──
    const heatmapContainer = document.getElementById('heatmap-container');
    const metrics = ['accuracy', 'precision', 'recall', 'f1'];
    const metricLabels = ['Accuracy', 'Precision', 'Recall', 'F1-Score'];

    let html = '<table class="heatmap-table"><thead><tr><th></th>';
    metricLabels.forEach(m => html += `<th>${m}</th>`);
    html += '</tr></thead><tbody>';

    tfidfResults.forEach(r => {
        html += `<tr><td class="model-label">${r.model}</td>`;
        metrics.forEach(m => {
            const val = r[m];
            const intensity = Math.max(0, (val - 0.7) / 0.3); // normalize 0.7-1.0 range
            const hue = 45 + intensity * 80; // gold to green
            const lightness = 20 + intensity * 15;
            const bg = `hsla(${hue}, 70%, ${lightness}%, 0.4)`;
            const textColor = `hsl(${hue}, 60%, ${60 + intensity * 15}%)`;
            html += `<td style="background:${bg}; color:${textColor}">${val.toFixed(2)}</td>`;
        });
        html += '</tr>';
    });

    html += '</tbody></table>';
    heatmapContainer.innerHTML = html;

    // ── Confusion Matrices ──
    const matricesGrid = document.getElementById('matrices-grid');
    tfidfResults.forEach(r => {
        const cm = r.confusion_matrix;
        const card = document.createElement('div');
        card.className = 'matrix-card glass-card';
        card.innerHTML = `
            <h3>${r.model}</h3>
            <div class="matrix-grid">
                <div class="matrix-corner matrix-header"></div>
                <div class="matrix-header">Pred Neg</div>
                <div class="matrix-header">Pred Pos</div>
                <div class="matrix-header" style="writing-mode: vertical-lr; transform: rotate(180deg);">Neg</div>
                <div class="matrix-cell tn">${cm[0][0]}</div>
                <div class="matrix-cell fp">${cm[0][1]}</div>
                <div class="matrix-header" style="writing-mode: vertical-lr; transform: rotate(180deg);">Pos</div>
                <div class="matrix-cell fn">${cm[1][0]}</div>
                <div class="matrix-cell tp">${cm[1][1]}</div>
            </div>
            <div class="matrix-labels">
                <span>Predicted →</span>
                <span>Actual ↓</span>
            </div>
        `;
        matricesGrid.appendChild(card);
    });
}
