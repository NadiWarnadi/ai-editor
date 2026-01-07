// Main JavaScript for AI Editor Frontend

document.addEventListener('DOMContentLoaded', function() {
    // Navigation Toggle for Mobile
    const navToggle = document.getElementById('navToggle');
    const navMenu = document.querySelector('.nav-menu');
    
    if (navToggle) {
        navToggle.addEventListener('click', () => {
            navMenu.classList.toggle('active');
        });
    }
    
    // Close mobile menu when clicking outside
    document.addEventListener('click', (e) => {
        if (!e.target.closest('.nav-container')) {
            navMenu.classList.remove('active');
        }
    });
    
    // File Upload Handling
    const dropArea = document.getElementById('dropArea');
    const fileInput = document.getElementById('fileInput');
    const filePreview = document.getElementById('filePreview');
    const processBtn = document.getElementById('processBtn');
    const progressContainer = document.getElementById('progressContainer');
    const progressFill = document.getElementById('progressFill');
    const progressPercent = document.getElementById('progressPercent');
    const progressMessage = document.getElementById('progressMessage');
    const resultContainer = document.getElementById('resultContainer');
    const resultPreview = document.getElementById('resultPreview');
    const downloadBtn = document.getElementById('downloadBtn');
    
    let selectedFiles = [];
    let selectedOperation = null;
    
    // Prevent default drag behaviors
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, preventDefaults, false);
    });
    
    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }
    
    // Highlight drop area when item is dragged over it
    ['dragenter', 'dragover'].forEach(eventName => {
        dropArea.addEventListener(eventName, highlight, false);
    });
    
    ['dragleave', 'drop'].forEach(eventName => {
        dropArea.addEventListener(eventName, unhighlight, false);
    });
    
    function highlight() {
        dropArea.style.borderColor = '#667eea';
        dropArea.style.backgroundColor = 'rgba(102, 126, 234, 0.05)';
    }
    
    function unhighlight() {
        dropArea.style.borderColor = '#cbd5e0';
        dropArea.style.backgroundColor = '';
    }
    
    // Handle dropped files
    dropArea.addEventListener('drop', handleDrop, false);
    
    function handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFiles(files);
    }
    
    // Handle file input change
    fileInput.addEventListener('change', function() {
        handleFiles(this.files);
    });
    
    function handleFiles(files) {
        selectedFiles = [...files];
        updateFilePreview();
        updateProcessButton();
    }
    
    function updateFilePreview() {
        filePreview.innerHTML = '';
        
        selectedFiles.forEach((file, index) => {
            const fileItem = document.createElement('div');
            fileItem.className = 'file-item';
            
            if (file.type.startsWith('image/')) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    const img = document.createElement('img');
                    img.src = e.target.result;
                    fileItem.appendChild(img);
                };
                reader.readAsDataURL(file);
            } else {
                fileItem.innerHTML = `
                    <i class="fas fa-film" style="font-size: 3rem; color: #667eea; margin-bottom: 0.5rem;"></i>
                `;
            }
            
            const fileName = document.createElement('div');
            fileName.textContent = file.name.length > 20 ? 
                file.name.substring(0, 20) + '...' : file.name;
            fileName.style.fontSize = '0.9rem';
            fileName.style.marginBottom = '0.25rem';
            
            const fileSize = document.createElement('div');
            fileSize.textContent = formatFileSize(file.size);
            fileSize.style.fontSize = '0.8rem';
            fileSize.style.color = '#718096';
            
            const removeBtn = document.createElement('button');
            removeBtn.innerHTML = '<i class="fas fa-times"></i>';
            removeBtn.style.position = 'absolute';
            removeBtn.style.top = '5px';
            removeBtn.style.right = '5px';
            removeBtn.style.background = '#e53e3e';
            removeBtn.style.color = 'white';
            removeBtn.style.border = 'none';
            removeBtn.style.borderRadius = '50%';
            removeBtn.style.width = '24px';
            removeBtn.style.height = '24px';
            removeBtn.style.cursor = 'pointer';
            removeBtn.addEventListener('click', () => {
                selectedFiles.splice(index, 1);
                updateFilePreview();
                updateProcessButton();
            });
            
            fileItem.style.position = 'relative';
            fileItem.appendChild(fileName);
            fileItem.appendChild(fileSize);
            fileItem.appendChild(removeBtn);
            filePreview.appendChild(fileItem);
        });
    }
    
    function formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
    
    // Operation selection
    const optionCards = document.querySelectorAll('.option-card');
    optionCards.forEach(card => {
        card.addEventListener('click', () => {
            // Remove active class from all cards
            optionCards.forEach(c => c.classList.remove('active'));
            // Add active class to clicked card
            card.classList.add('active');
            selectedOperation = card.dataset.operation;
            updateProcessButton();
        });
    });
    
    function updateProcessButton() {
        if (selectedFiles.length > 0 && selectedOperation) {
            processBtn.disabled = false;
        } else {
            processBtn.disabled = true;
        }
    }
    
    // Process button click
    processBtn.addEventListener('click', async () => {
        if (selectedFiles.length === 0 || !selectedOperation) {
            alert('Please select a file and an operation');
            return;
        }
        
        // Show progress container
        progressContainer.style.display = 'block';
        progressFill.style.width = '0%';
        progressPercent.textContent = '0%';
        progressMessage.textContent = 'Starting upload...';
        
        try {
            // Upload each file
            for (let i = 0; i < selectedFiles.length; i++) {
                const file = selectedFiles[i];
                await uploadAndProcessFile(file, selectedOperation, i);
            }
            
            progressMessage.textContent = 'All files processed successfully!';
            
            // Show result container after a delay
            setTimeout(() => {
                progressContainer.style.display = 'none';
                showResultContainer();
            }, 1000);
            
        } catch (error) {
            console.error('Processing error:', error);
            progressMessage.textContent = `Error: ${error.message}`;
            progressMessage.style.color = '#e53e3e';
        }
    });
    
    async function uploadAndProcessFile(file, operation, index) {
        const formData = new FormData();
        formData.append('file', file);
        
        // Update progress
        const progress = (index / selectedFiles.length) * 100;
        progressFill.style.width = `${progress}%`;
        progressPercent.textContent = `${Math.round(progress)}%`;
        progressMessage.textContent = `Uploading ${file.name}...`;
        
        // Step 1: Upload file
        const uploadResponse = await fetch('/api/v1/upload', {
            method: 'POST',
            body: formData
        });
        
        if (!uploadResponse.ok) {
            throw new Error(`Upload failed: ${uploadResponse.statusText}`);
        }
        
        const uploadResult = await uploadResponse.json();
        
        // Update progress
        const progressAfterUpload = (index + 0.5) / selectedFiles.length * 100;
        progressFill.style.width = `${progressAfterUpload}%`;
        progressPercent.textContent = `${Math.round(progressAfterUpload)}%`;
        progressMessage.textContent = `Processing ${file.name}...`;
        
        // Step 2: Process file
        const processResponse = await fetch(`/api/v1/process/${uploadResult.task_id}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: new URLSearchParams({
                operation: operation,
                parameters: JSON.stringify({})
            })
        });
        
        if (!processResponse.ok) {
            throw new Error(`Processing failed: ${processResponse.statusText}`);
        }
        
        const processResult = await processResponse.json();
        
        // Update progress
        const finalProgress = ((index + 1) / selectedFiles.length) * 100;
        progressFill.style.width = `${finalProgress}%`;
        progressPercent.textContent = `${Math.round(finalProgress)}%`;
        
        return processResult;
    }
    
    function showResultContainer() {
        resultContainer.style.display = 'block';
        
        // Show first file as result (for demo)
        if (selectedFiles.length > 0 && selectedFiles[0].type.startsWith('image/')) {
            const reader = new FileReader();
            reader.onload = function(e) {
                const img = document.createElement('img');
                img.src = e.target.result;
                resultPreview.innerHTML = '';
                resultPreview.appendChild(img);
                
                // Set download link
                downloadBtn.href = e.target.result;
                downloadBtn.download = `processed_${selectedFiles[0].name}`;
            };
            reader.readAsDataURL(selectedFiles[0]);
        }
    }
    
    // Process Again button
    const processAgainBtn = document.getElementById('processAgainBtn');
    if (processAgainBtn) {
        processAgainBtn.addEventListener('click', () => {
            resultContainer.style.display = 'none';
            selectedFiles = [];
            selectedOperation = null;
            filePreview.innerHTML = '';
            optionCards.forEach(card => card.classList.remove('active'));
            updateProcessButton();
        });
    }
    
    // Smooth scrolling for navigation links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            
            const targetId = this.getAttribute('href');
            if (targetId === '#') return;
            
            const targetElement = document.querySelector(targetId);
            if (targetElement) {
                window.scrollTo({
                    top: targetElement.offsetTop - 80,
                    behavior: 'smooth'
                });
                
                // Close mobile menu if open
                navMenu.classList.remove('active');
            }
        });
    });
    
    // Initialize API documentation link
    const apiLink = document.querySelector('a[href="/api/docs"]');
    if (apiLink) {
        apiLink.addEventListener('click', (e) => {
            // In development, the API might not be running
            if (!window.location.href.includes('localhost:8000')) {
                e.preventDefault();
                alert('API documentation is available when the backend server is running on port 8000');
            }
        });
    }
    
    // Demo: Simulate some functionality for the portfolio
    console.log('AI Video & Image Editor initialized');
    console.log('Backend API: http://localhost:8000');
    console.log('API Docs: http://localhost:8000/api/docs');
});