document.addEventListener('DOMContentLoaded', () => {
    const navButtons = document.querySelectorAll('.nav-btn');
    const sectionTitle = document.getElementById('section-title');
    const sectionDesc = document.getElementById('section-desc');
    const textInputContainer = document.getElementById('text-input-container');
    const fileUploadContainer = document.getElementById('file-upload-container');
    const fileTypeHint = document.getElementById('file-type-hint');
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('file-input');
    const analyzeTextBtn = document.getElementById('analyze-text-btn');
    const analyzeFileBtn = document.getElementById('analyze-file-btn');
    const resultsArea = document.getElementById('results-area');
    const loader = document.getElementById('loader');

    let currentType = 'text';
    const API_BASE_URL = 'http://localhost:8000/api/v1';

    // Navigation Logic
    navButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            navButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            currentType = btn.dataset.type;
            updateUIForType(currentType);
            resultsArea.style.display = 'none';
        });
    });

    function updateUIForType(type) {
        const config = {
            text: {
                title: 'Text AI Detection',
                desc: 'Analyze documents, articles, and snippets for AI-generated patterns.',
                input: 'text'
            },
            image: {
                title: 'Image AI Detection',
                desc: 'Upload images to detect synthetic artifacts and GAN-generated faces.',
                input: 'file',
                hint: 'Supported formats: JPG, PNG, WEBP'
            },
            audio: {
                title: 'Audio AI Detection',
                desc: 'Detect deepfake voices and synthetic rhythmic patterns in audio files.',
                input: 'file',
                hint: 'Supported formats: MP3, WAV, M4A'
            },
            video: {
                title: 'Video AI Detection',
                desc: 'Frame-by-frame analysis to detect temporal inconsistencies in deepfakes.',
                input: 'file',
                hint: 'Supported formats: MP4, MOV, AVI'
            }
        };

        const c = config[type];
        sectionTitle.textContent = c.title;
        sectionDesc.textContent = c.desc;

        if (c.input === 'text') {
            textInputContainer.classList.add('active');
            fileUploadContainer.classList.remove('active');
        } else {
            textInputContainer.classList.remove('active');
            fileUploadContainer.classList.add('active');
            fileTypeHint.textContent = c.hint;
            analyzeFileBtn.disabled = !fileInput.files.length;
        }
    }

    // Dropzone Logic
    dropzone.addEventListener('click', () => fileInput.click());
    
    dropzone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropzone.classList.add('active');
    });

    dropzone.addEventListener('dragleave', () => dropzone.classList.remove('active'));

    dropzone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropzone.classList.remove('active');
        if (e.dataTransfer.files.length) {
            fileInput.files = e.dataTransfer.files;
            handleFileSelect();
        }
    });

    fileInput.addEventListener('change', handleFileSelect);

    function handleFileSelect() {
        if (fileInput.files.length) {
            const fileName = fileInput.files[0].name;
            dropzone.querySelector('h3').textContent = `Selected: ${fileName}`;
            analyzeFileBtn.disabled = false;
        }
    }

    // API Interaction Logic
    analyzeTextBtn.addEventListener('click', async () => {
        const text = document.getElementById('text-to-detect').value.trim();
        if (text.length < 50) {
            alert('Please enter at least 50 characters for a reliable analysis.');
            return;
        }

        const formData = new FormData();
        formData.append('text', text);

        await performAnalysis('text', formData);
    });

    analyzeFileBtn.addEventListener('click', async () => {
        if (!fileInput.files.length) return;

        const formData = new FormData();
        formData.append('file', fileInput.files[0]);

        await performAnalysis(currentType, formData);
    });

    async function performAnalysis(type, body) {
        showLoader(true);
        resultsArea.style.display = 'none';

        try {
            const response = await fetch(`${API_BASE_URL}/detect/${type}`, {
                method: 'POST',
                body: body
            });

            if (!response.ok) throw new Error('API request failed');

            const result = await response.json();
            displayResults(result);
        } catch (error) {
            console.error('Analysis failed:', error);
            alert('Error connecting to backend server. Make sure it is running on port 8000.');
        } finally {
            showLoader(false);
        }
    }

    function showLoader(show) {
        loader.style.display = show ? 'flex' : 'none';
    }

    function displayResults(data) {
        resultsArea.style.display = 'block';
        
        const label = document.getElementById('result-label');
        const indicator = document.getElementById('status-indicator');
        const confidenceVal = document.getElementById('confidence-val');
        const progressFill = document.getElementById('progress-fill');
        const explanationText = document.getElementById('explanation-text');
        const modelName = document.getElementById('model-name');
        const sentenceBox = document.getElementById('sentence-analysis-box');
        const sentenceBreakdown = document.getElementById('sentence-breakdown');

        const aiScore = data.ai_percentage || data.ai_score || (data.is_ai_generated ? 100 : 0);
        const humanScore = data.human_percentage || data.human_score || (data.is_ai_generated ? 0 : 100);

        if (data.is_ai_generated) {
            label.textContent = `Result: AI Generated (${aiScore}%)`;
            indicator.className = 'status-indicator ai';
        } else {
            label.textContent = `Result: Human Created (${humanScore}%)`;
            indicator.className = 'status-indicator human';
        }

        confidenceVal.textContent = `AI: ${aiScore}% | Human: ${humanScore}%`;
        progressFill.style.width = `${aiScore}%`;
        progressFill.style.backgroundColor = 'var(--accent-primary)';

        explanationText.textContent = data.summary || data.explanation;
        modelName.textContent = data.model_used;

        // Chart integration
        const chartContainer = document.getElementById('chart-container');
        if (data.chart_config) {
            chartContainer.style.display = 'block';
            const ctx = document.getElementById('analysis-chart').getContext('2d');
            
            if (window.analysisChart) {
                window.analysisChart.destroy();
            }
            
            window.analysisChart = new Chart(ctx, {
                type: data.chart_config.type,
                data: data.chart_config.data,
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                color: '#ccc'
                            }
                        }
                    }
                }
            });
        } else {
            chartContainer.style.display = 'none';
        }

        // Sentence-by-sentence analysis
        if (data.sentence_analysis && data.sentence_analysis.length > 0) {
            sentenceBox.style.display = 'block';
            sentenceBreakdown.innerHTML = '';
            
            data.sentence_analysis.forEach(sentence => {
                const span = document.createElement('span');
                span.textContent = sentence.text + ' ';
                span.style.padding = '2px 4px';
                span.style.borderRadius = '4px';
                span.style.marginRight = '2px';
                span.title = `AI Score: ${sentence.ai_score}%`;
                
                if (sentence.label === 'AI') {
                    // Highlight AI generated sentences with a red/orange hue
                    const opacity = Math.max(0.2, sentence.ai_score / 100);
                    span.style.backgroundColor = `rgba(255, 75, 75, ${opacity})`;
                    span.style.color = '#fff';
                } else {
                    // Minimal styling for human sentences to keep UI clean
                    span.style.backgroundColor = 'rgba(75, 255, 125, 0.1)';
                    span.style.color = 'var(--text-primary)';
                }
                
                sentenceBreakdown.appendChild(span);
            });
        } else {
            sentenceBox.style.display = 'none';
        }

        // Scroll to results
        resultsArea.scrollIntoView({ behavior: 'smooth' });
    }
});
