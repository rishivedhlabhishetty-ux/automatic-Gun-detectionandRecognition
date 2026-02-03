let selectedFile = null;

// Get DOM elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const previewSection = document.getElementById('previewSection');
const preview = document.getElementById('preview');
const analyzeBtn = document.getElementById('analyzeBtn');
const loading = document.getElementById('loading');
const resultsSection = document.getElementById('resultsSection');
const resultContent = document.getElementById('resultContent');
const alertModal = document.getElementById('alertModal');
const successModal = document.getElementById('successModal');
const alertMessage = document.getElementById('alertMessage');

// Drag and drop handlers
uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('drag-over');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
});

uploadArea.addEventListener('click', () => {
    fileInput.click();
});

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        handleFile(e.target.files[0]);
    }
});

function handleFile(file) {
    selectedFile = file;

    // Show preview
    preview.innerHTML = '';
    const fileURL = URL.createObjectURL(file);

    if (file.type.startsWith('image/')) {
        const img = document.createElement('img');
        img.src = fileURL;
        preview.appendChild(img);
    } else if (file.type.startsWith('video/')) {
        const video = document.createElement('video');
        video.src = fileURL;
        video.controls = true;
        preview.appendChild(video);
    }

    previewSection.style.display = 'block';
    resultsSection.style.display = 'none';
}

analyzeBtn.addEventListener('click', async () => {
    if (!selectedFile) return;

    // Show loading
    loading.style.display = 'block';
    previewSection.style.display = 'none';
    resultsSection.style.display = 'none';

    // Create form data
    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        // Hide loading
        loading.style.display = 'none';

        if (data.success) {
            displayResults(data);
        } else {
            alert('Error: ' + (data.error || 'Unknown error occurred'));
        }
    } catch (error) {
        loading.style.display = 'none';
        alert('Error uploading file: ' + error.message);
    }
});

function displayResults(data) {
    const { result_file, detection_info } = data;

    // Show results section
    resultsSection.style.display = 'block';

    // Display result image/video
    resultContent.innerHTML = '';

    if (selectedFile.type.startsWith('image/')) {
        const img = document.createElement('img');
        img.src = `/results/${result_file}`;
        resultContent.appendChild(img);
    } else if (selectedFile.type.startsWith('video/')) {
        const video = document.createElement('video');
        video.src = `/results/${result_file}`;
        video.controls = true;
        video.style.width = '100%';
        resultContent.appendChild(video);
    }

    // Display detection info
    const infoDiv = document.createElement('div');
    infoDiv.className = 'detection-info';

    if (detection_info.detected) {
        // Show alert modal
        if (selectedFile.type.startsWith('image/')) {
            alertMessage.textContent = `${detection_info.count} weapon(s) detected in the image!`;
        } else {
            alertMessage.textContent = `Weapons detected in ${detection_info.detection_frames.length} frame(s) out of ${detection_info.total_frames} total frames!`;
        }
        alertModal.style.display = 'block';

        // Add info
        infoDiv.innerHTML = `
            <h3>⚠️ Detection Summary</h3>
            ${selectedFile.type.startsWith('image/') ?
                `<p><strong>Weapons Detected:</strong> ${detection_info.count}</p>` :
                `<p><strong>Total Frames:</strong> ${detection_info.total_frames}</p>
                 <p><strong>Frames with Detections:</strong> ${detection_info.detection_frames.length}</p>
                 <p><strong>Total Detections:</strong> ${detection_info.total_detections}</p>`
            }
        `;
    } else {
        // Show success modal
        successModal.style.display = 'block';

        infoDiv.innerHTML = `
            <h3>✅ No Threats Detected</h3>
            <p>The analysis is complete. No weapons were found.</p>
        `;
    }

    resultContent.appendChild(infoDiv);
}

function closeModal() {
    alertModal.style.display = 'none';
}

function closeSuccessModal() {
    successModal.style.display = 'none';
}

// Close modal when clicking outside
window.addEventListener('click', (e) => {
    if (e.target === alertModal) {
        closeModal();
    }
    if (e.target === successModal) {
        closeSuccessModal();
    }
});
