document.addEventListener('DOMContentLoaded', () => {
    
    const form = document.getElementById('generator-form');
    const emptyState = document.getElementById('empty-state');
    const loadingState = document.getElementById('loading-state');
    const generatedView = document.getElementById('generated-view');
    const generateBtn = document.getElementById('generate-btn');
    
    // UI targets for generated content
    const genImage = document.getElementById('generated-image');
    const suggestionList = document.getElementById('suggestion-list');
    const colorPalette = document.getElementById('color-palette');
    const trendText = document.getElementById('trend-text');

    // --- Helper: Render API response data into the UI ---
    function renderResult(data) {
        // Image (base64 data URI from backend)
        genImage.src = data.image;

        // Suggestions
        suggestionList.innerHTML = '';
        data.suggestions.forEach(sug => {
            const li = document.createElement('li');
            li.textContent = sug;
            suggestionList.appendChild(li);
        });

        // Color Palette
        colorPalette.innerHTML = '';
        data.colors.forEach(hex => {
            const swatch = document.createElement('div');
            swatch.className = 'color-swatch';
            swatch.style.backgroundColor = hex;
            swatch.title = hex;
            colorPalette.appendChild(swatch);
        });

        // Trend Text
        trendText.textContent = data.trend;
    }

    // --- Helper: Show an error state ---
    function showError(message) {
        loadingState.classList.add('hidden');
        emptyState.classList.remove('hidden');
        
        const emptyTitle = emptyState.querySelector('h3');
        const emptyText = emptyState.querySelector('p');
        emptyTitle.textContent = 'Generation Failed';
        emptyText.textContent = message;

        generateBtn.disabled = false;
        generateBtn.innerHTML = '<span>Try Again</span><i data-lucide="arrow-right"></i>';
        lucide.createIcons();
    }

    // --- Helper: Reset empty state text ---
    function resetEmptyState() {
        const emptyTitle = emptyState.querySelector('h3');
        const emptyText = emptyState.querySelector('p');
        emptyTitle.textContent = 'Waiting for your vision...';
        emptyText.textContent = 'Enter your prompts on the left to ignite the AI engine.';
    }

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        // 1. Read input values
        const description = document.getElementById('garment-desc').value.trim();
        const func = document.getElementById('function').value.trim();
        const inspo = document.getElementById('inspo').value.trim();

        // 2. State transition: Empty/Generated -> Loading
        resetEmptyState();
        emptyState.classList.add('hidden');
        generatedView.classList.add('hidden');
        loadingState.classList.remove('hidden');

        // Button visual state
        generateBtn.disabled = true;
        generateBtn.innerHTML = '<i data-lucide="loader-2" class="spin-icon"></i> Generating...';
        lucide.createIcons();

        // Cycle loading steps text animation while waiting for the API
        const steps = document.querySelectorAll('.step');
        let currentStepId = 0;
        const stepInterval = setInterval(() => {
            steps.forEach(s => s.classList.remove('active'));
            currentStepId = (currentStepId + 1) % steps.length;
            steps[currentStepId].classList.add('active');
        }, 1500);

        // 3. Call the backend API
        try {
            const response = await fetch('/api/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ description, function: func, inspo })
            });

            clearInterval(stepInterval);

            if (!response.ok) {
                const errData = await response.json().catch(() => ({}));
                const errMsg = errData.error || `Server error: ${response.status}`;
                showError(errMsg);
                return;
            }

            const data = await response.json();

            // 4. Render results
            renderResult(data);

            // State transition: Loading -> Generated
            loadingState.classList.add('hidden');
            generatedView.classList.remove('hidden');

        } catch (err) {
            clearInterval(stepInterval);
            showError('Could not reach the server. Is the backend running?');
            console.error('Fetch error:', err);
            return;
        }

        // Reset button
        generateBtn.disabled = false;
        generateBtn.innerHTML = '<span>Generate Intelligence</span><i data-lucide="arrow-right"></i>';
        lucide.createIcons();
    });

    // Handle Clear Button
    document.querySelector('.btn-icon').addEventListener('click', (e) => {
        e.preventDefault();
        form.reset();
        resetEmptyState();
        generatedView.classList.add('hidden');
        loadingState.classList.add('hidden');
        emptyState.classList.remove('hidden');
    });
});
