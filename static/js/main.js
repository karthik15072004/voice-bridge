// ==========================================================================
// Voice Bridge AI: Frontend Controller
// ==========================================================================

document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const dropZone = document.getElementById('drop-zone');
    const videoFileInput = document.getElementById('video-file');
    const fileInfo = document.getElementById('file-info');
    const btnTranslate = document.getElementById('btn-translate');
    const uploadForm = document.getElementById('upload-form');
    
    // Input Mode Tab Elements
    const tabVideoMode = document.getElementById('tab-video-mode');
    const tabTextMode = document.getElementById('tab-text-mode');
    const tabVoiceMode = document.getElementById('tab-voice-mode');
    const videoInputContainer = document.getElementById('video-input-container');
    const textInputContainer = document.getElementById('text-input-container');
    const voiceInputContainer = document.getElementById('voice-input-container');
    const englishTextInput = document.getElementById('english-text-input');
    const btnRecordToggle = document.getElementById('btn-record-toggle');
    const recordIndicator = document.getElementById('record-indicator');
    const micStatus = document.getElementById('mic-status');
    
    // Players
    const playerOriginal = document.getElementById('player-original');
    const playerTranslated = document.getElementById('player-translated');
    const videoPlaceholder = document.getElementById('video-placeholder');
    
    // Modal & Progress
    const loaderModal = document.getElementById('loader-modal');
    const progressBar = document.getElementById('pipeline-progress-bar');
    const modalStatusText = document.getElementById('modal-status-text');
    
    // Results
    const summaryCard = document.getElementById('summary-card');
    const summaryEnglish = document.getElementById('summary-english');
    const summaryTelugu = document.getElementById('summary-telugu');
    const nerTagsList = document.getElementById('ner-tags-list');
    const nerContainer = document.getElementById('summary-ner-container');
    const avgBleuVal = document.getElementById('avg-bleu-val');
    
    // Inspector & Tabs
    const nlpInspector = document.getElementById('nlp-inspector');
    const sentenceSelect = document.getElementById('sentence-select');
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabPanes = document.querySelectorAll('.tab-pane');
    
    // Tab contents
    const posTableBody = document.getElementById('pos-table-body');
    const morphCardsContainer = document.getElementById('morph-cards-container');
    const svoFlow = document.getElementById('svo-flow');
    const sovFlow = document.getElementById('sov-flow');
    const sentenceBleuVal = document.getElementById('sentence-bleu-val');
    const bleuCircle = document.getElementById('bleu-circle');
    const referencesList = document.getElementById('references-list');
    
    // Demo button
    const btnDemoHello = document.getElementById('btn-demo-hello');

    // Pipeline Steps indicators
    const stepsElements = document.querySelectorAll('.pipeline-step');

    let currentPipelineData = null;
    let progressTimer = null;
    let currentInputMode = 'video'; // 'video', 'text', or 'voice'

    // Recording variables
    let mediaRecorder = null;
    let audioChunks = [];
    let recordedAudioBlob = null;

    // ----------------------------------------------------------------------
    // Input Mode Toggle Handlers
    // ----------------------------------------------------------------------
    if (tabVideoMode && tabTextMode && tabVoiceMode) {
        tabVideoMode.addEventListener('click', () => {
            tabVideoMode.classList.add('active');
            tabTextMode.classList.remove('active');
            tabVoiceMode.classList.remove('active');
            videoInputContainer.classList.remove('hide');
            textInputContainer.classList.add('hide');
            voiceInputContainer.classList.add('hide');
            currentInputMode = 'video';
            btnTranslate.disabled = !videoFileInput.files.length;
        });

        tabTextMode.addEventListener('click', () => {
            tabTextMode.classList.add('active');
            tabVideoMode.classList.remove('active');
            tabVoiceMode.classList.remove('active');
            textInputContainer.classList.remove('hide');
            videoInputContainer.classList.add('hide');
            voiceInputContainer.classList.add('hide');
            currentInputMode = 'text';
            btnTranslate.disabled = !englishTextInput.value.trim().length;
        });

        tabVoiceMode.addEventListener('click', () => {
            tabVoiceMode.classList.add('active');
            tabVideoMode.classList.remove('active');
            tabTextMode.classList.remove('active');
            voiceInputContainer.classList.remove('hide');
            videoInputContainer.classList.add('hide');
            textInputContainer.classList.add('hide');
            currentInputMode = 'voice';
            btnTranslate.disabled = !recordedAudioBlob;
        });

        englishTextInput.addEventListener('input', () => {
            if (currentInputMode === 'text') {
                btnTranslate.disabled = !englishTextInput.value.trim().length;
            }
        });

        // Microphone Recording Handlers
        btnRecordToggle.addEventListener('click', () => {
            if (mediaRecorder && mediaRecorder.state === 'recording') {
                // Stop recording
                mediaRecorder.stop();
            } else {
                // Start recording
                audioChunks = [];
                navigator.mediaDevices.getUserMedia({ audio: true })
                .then(stream => {
                    mediaRecorder = new MediaRecorder(stream);
                    mediaRecorder.ondataavailable = (event) => {
                        audioChunks.push(event.data);
                    };
                    mediaRecorder.onstop = () => {
                        recordedAudioBlob = new Blob(audioChunks, { type: 'audio/webm' });
                        micStatus.textContent = `Recording finished successfully! (${(recordedAudioBlob.size / 1024).toFixed(1)} KB)`;
                        
                        btnRecordToggle.classList.remove('recording');
                        btnRecordToggle.innerHTML = '<i class="fa-solid fa-microphone"></i> Start Recording';
                        recordIndicator.classList.add('hide');
                        
                        btnTranslate.disabled = false;
                        
                        // Stop all tracks to release microphone lock
                        stream.getTracks().forEach(track => track.stop());
                    };
                    
                    mediaRecorder.start();
                    btnRecordToggle.classList.add('recording');
                    btnRecordToggle.innerHTML = '<i class="fa-solid fa-stop"></i> Stop Recording';
                    recordIndicator.classList.remove('hide');
                    micStatus.textContent = 'Speaking... Speak clearly in English';
                    btnTranslate.disabled = true;
                })
                .catch(err => {
                    alert('Error: Microphone access denied or not available. ' + err.message);
                    console.error(err);
                });
            }
        });
    }

    // ----------------------------------------------------------------------
    // Drag & Drop Handlers
    // ----------------------------------------------------------------------
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            dropZone.classList.add('dragover');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            dropZone.classList.remove('dragover');
        }, false);
    });

    dropZone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length) {
            handleVideoSelect(files[0]);
        }
    });

    dropZone.addEventListener('click', () => {
        videoFileInput.click();
    });

    videoFileInput.addEventListener('change', (e) => {
        if (e.target.files.length) {
            handleVideoSelect(e.target.files[0]);
        }
    });

    function handleVideoSelect(file) {
        if (file.type !== 'video/mp4') {
            alert('Please select an MP4 video file.');
            return;
        }
        fileInfo.textContent = `${file.name} (${(file.size / (1024 * 1024)).toFixed(2)} MB)`;
        btnTranslate.disabled = false;
        
        // Load original video into player
        const objectURL = URL.createObjectURL(file);
        playerOriginal.src = objectURL;
        playerOriginal.load();
    }

    // ----------------------------------------------------------------------
    // Tab Switching
    // ----------------------------------------------------------------------
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetTab = btn.getAttribute('data-tab');
            
            // Toggle active buttons
            tabBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            // Toggle active panes
            tabPanes.forEach(pane => {
                if (pane.id === `tab-${targetTab}`) {
                    pane.classList.add('active');
                } else {
                    pane.classList.remove('active');
                }
            });
        });
    });

    // ----------------------------------------------------------------------
    // Form Submission & Progress Simulation
    // ----------------------------------------------------------------------
    uploadForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const targetLang = document.getElementById('target-lang') ? document.getElementById('target-lang').value : 'te';

        if (currentInputMode === 'video') {
            const file = videoFileInput.files[0];
            if (!file) return;
            const formData = new FormData();
            formData.append('video', file);
            formData.append('target_lang', targetLang);
            runPipelineAPI('/translate', formData);
        } else if (currentInputMode === 'text') {
            const text = englishTextInput.value.trim();
            if (!text) return;
            const formData = new FormData();
            formData.append('text', text);
            formData.append('target_lang', targetLang);
            runPipelineAPI('/translate_text', formData);
        } else {
            if (!recordedAudioBlob) return;
            const formData = new FormData();
            formData.append('audio', recordedAudioBlob, 'microphone_speech.webm');
            formData.append('target_lang', targetLang);
            runPipelineAPI('/translate_audio', formData);
        }
    });

    btnDemoHello.addEventListener('click', () => {
        const targetLang = document.getElementById('target-lang') ? document.getElementById('target-lang').value : 'te';
        const formData = new FormData();
        formData.append('target_lang', targetLang);
        runPipelineAPI('/translate_demo', formData);
    });

    function getTargetLangName(code) {
        const names = {
            'te': 'Telugu',
            'hi': 'Hindi',
            'ta': 'Tamil',
            'ml': 'Malayalam'
        };
        return names[code] || 'Telugu';
    }

    function runPipelineAPI(url, body) {
        const targetLang = document.getElementById('target-lang') ? document.getElementById('target-lang').value : 'te';
        const langName = getTargetLangName(targetLang);

        // Reset steps UI
        stepsElements.forEach(step => {
            step.className = 'pipeline-step';
            step.querySelector('.step-status').className = 'step-status status-pending';
            step.querySelector('.step-status').textContent = 'Pending';
        });

        // Update Module 13 Label dynamically in the stepper
        const module13El = document.getElementById('module-13-label');
        if (module13El) {
            module13El.textContent = `Module 13: ${langName} Gen & Morphology`;
        }

        // Open modal
        loaderModal.classList.add('show');
        progressBar.style.width = '0%';
        modalStatusText.textContent = 'Uploading files & preparing video...';

        // Simulate progress intervals
        let progress = 0;
        let stages;
        if (currentInputMode === 'text') {
            stages = [
                { percent: 20, msg: 'Normalizing & Preprocessing text...', step: 4 },
                { percent: 40, msg: 'Tokenizing sentences (NLTK word_tokenize)...', step: 5 },
                { percent: 60, msg: 'Applying trained Brill POS Tagger & Corrective Rules...', step: 6 },
                { percent: 75, msg: 'Performing WordNet Lemmatization & Morphological Analysis...', step: 9 },
                { percent: 85, msg: 'Running SVO to SOV sentence reordering...', step: 12 },
                { percent: 92, msg: `Synthesizing ${langName} text (gTTS API)...`, step: 14 },
                { percent: 98, msg: `Compiling translated voice into output video backdrop...`, step: 15 }
            ];
            // Mark steps 2 and 3 as skipped
            updateStepUI(2, 'skipped', 'Skipped');
            updateStepUI(3, 'skipped', 'Skipped');
        } else if (currentInputMode === 'voice') {
            stages = [
                { percent: 15, msg: 'Transcribing recorded microphone speech (SpeechRecognition)...', step: 3 },
                { percent: 30, msg: 'Normalizing & Preprocessing text...', step: 4 },
                { percent: 45, msg: 'Tokenizing sentences (NLTK word_tokenize)...', step: 5 },
                { percent: 60, msg: 'Applying trained Brill POS Tagger & Corrective Rules...', step: 6 },
                { percent: 75, msg: 'Performing WordNet Lemmatization & Morphological Analysis...', step: 9 },
                { percent: 85, msg: 'Running SVO to SOV sentence reordering...', step: 12 },
                { percent: 92, msg: `Synthesizing ${langName} text (gTTS API)...`, step: 14 },
                { percent: 98, msg: `Compiling translated voice into output video backdrop...`, step: 15 }
            ];
            // Mark step 2 as skipped
            updateStepUI(2, 'skipped', 'Skipped');
        } else {
            stages = [
                { percent: 10, msg: 'Extracting English audio tracks (MoviePy)...', step: 2 },
                { percent: 25, msg: 'Transcribing speech to text (SpeechRecognition)...', step: 3 },
                { percent: 40, msg: 'Normalizing & Preprocessing text...', step: 4 },
                { percent: 50, msg: 'Tokenizing sentences (NLTK word_tokenize)...', step: 5 },
                { percent: 60, msg: 'Applying trained Brill POS Tagger & Corrective Rules...', step: 6 },
                { percent: 70, msg: 'Performing WordNet Lemmatization & Morphological Analysis...', step: 9 },
                { percent: 80, msg: 'Running SVO to SOV sentence reordering...', step: 12 },
                { percent: 90, msg: `Synthesizing ${langName} text (gTTS API)...`, step: 14 },
                { percent: 95, msg: `Merging ${langName} voice track with original video (MoviePy)...`, step: 15 }
            ];
        }

        let currentStageIndex = 0;
        progressTimer = setInterval(() => {
            if (currentStageIndex < stages.length) {
                const stage = stages[currentStageIndex];
                if (progress < stage.percent) {
                    progress += 1;
                    progressBar.style.width = `${progress}%`;
                } else {
                    modalStatusText.textContent = stage.msg;
                    updateStepUI(stage.step, 'processing', 'In Progress');
                    currentStageIndex++;
                }
            } else {
                if (progress < 98) {
                    progress += 0.2;
                    progressBar.style.width = `${progress}%`;
                }
            }
        }, 120);

        // Make AJAX call to Flask
        fetch(url, {
            method: 'POST',
            body: body
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('Server responded with an error');
            }
            return response.json();
        })
        .then(data => {
            clearInterval(progressTimer);
            progressBar.style.width = '100%';
            modalStatusText.textContent = 'Translation Complete!';
            
            setTimeout(() => {
                loaderModal.classList.remove('show');
                if (data.status === 'success') {
                    displayResults(data);
                } else {
                    alert('Error: ' + data.error);
                }
            }, 600);
        })
        .catch(err => {
            clearInterval(progressTimer);
            loaderModal.classList.remove('show');
            alert('An error occurred during translation: ' + err.message);
            console.error(err);
        });
    }

    function updateStepUI(stepNum, status, statusText) {
        // Complete previous steps
        for(let i = 1; i < stepNum; i++) {
            const stepEl = document.querySelector(`.pipeline-step[data-step="${i}"]`);
            if (currentInputMode === 'text' && (i === 2 || i === 3)) {
                if (stepEl && !stepEl.classList.contains('skipped')) {
                    stepEl.className = 'pipeline-step skipped';
                    const statusEl = stepEl.querySelector('.step-status');
                    statusEl.className = 'step-status status-skipped';
                    statusEl.textContent = 'Skipped';
                }
                continue;
            }
            if (currentInputMode === 'voice' && i === 2) {
                if (stepEl && !stepEl.classList.contains('skipped')) {
                    stepEl.className = 'pipeline-step skipped';
                    const statusEl = stepEl.querySelector('.step-status');
                    statusEl.className = 'step-status status-skipped';
                    statusEl.textContent = 'Skipped';
                }
                continue;
            }
            if (stepEl && !stepEl.classList.contains('completed')) {
                stepEl.className = 'pipeline-step completed';
                const statusEl = stepEl.querySelector('.step-status');
                statusEl.className = 'step-status status-completed';
                statusEl.textContent = 'Completed';
            }
        }

        // Set current step active/processing
        const currentStepEl = document.querySelector(`.pipeline-step[data-step="${stepNum}"]`);
        if (currentStepEl) {
            currentStepEl.className = `pipeline-step active`;
            const statusEl = currentStepEl.querySelector('.step-status');
            statusEl.className = `step-status status-${status}`;
            statusEl.textContent = statusText;
        }
    }

    // ----------------------------------------------------------------------
    // Results Rendering
    // ----------------------------------------------------------------------
    function displayResults(data) {
        currentPipelineData = data;
        const targetLang = document.getElementById('target-lang') ? document.getElementById('target-lang').value : 'te';
        const langName = getTargetLangName(targetLang);

        // 1. Update steps indicators
        stepsElements.forEach(step => {
            const stepNum = parseInt(step.getAttribute('data-step'));
            if (currentInputMode === 'text' && (stepNum === 2 || stepNum === 3)) {
                step.className = 'pipeline-step skipped';
                const statusEl = step.querySelector('.step-status');
                statusEl.className = 'step-status status-skipped';
                statusEl.textContent = 'Skipped';
            } else if (currentInputMode === 'voice' && stepNum === 2) {
                step.className = 'pipeline-step skipped';
                const statusEl = step.querySelector('.step-status');
                statusEl.className = 'step-status status-skipped';
                statusEl.textContent = 'Skipped';
            } else {
                step.className = 'pipeline-step completed';
                const statusEl = step.querySelector('.step-status');
                statusEl.className = 'step-status status-completed';
                statusEl.textContent = 'Completed';
            }
        });

        // Update Module 13 Label dynamically in the stepper
        const module13El = document.getElementById('module-13-label');
        if (module13El) {
            module13El.textContent = `Module 13: ${langName} Gen & Morphology`;
        }

        // 2. Load video paths
        videoPlaceholder.classList.add('hide');
        if (data.web_original_video) {
            playerOriginal.classList.remove('hide');
            playerOriginal.src = data.web_original_video;
            playerOriginal.load();
            const origPlaceholder = document.getElementById('original-placeholder');
            if (origPlaceholder) origPlaceholder.remove();
        } else {
            playerOriginal.classList.add('hide');
            let origPlaceholder = document.getElementById('original-placeholder');
            if (!origPlaceholder) {
                origPlaceholder = document.createElement('div');
                origPlaceholder.id = 'original-placeholder';
                origPlaceholder.className = 'no-video-placeholder';
                origPlaceholder.innerHTML = currentInputMode === 'voice' 
                    ? '<i class="fa-solid fa-microphone"></i><p>Not applicable: microphone audio input</p>'
                    : '<i class="fa-solid fa-font"></i><p>Not applicable: custom text mode</p>';
                playerOriginal.parentNode.appendChild(origPlaceholder);
            }
        }
        
        playerTranslated.src = data.web_translated_video + "?t=" + new Date().getTime(); // cache buster
        playerTranslated.load();

        // 3. Populate Summary Box
        summaryCard.classList.remove('hide');
        summaryEnglish.textContent = data.transcription;
        summaryTelugu.textContent = data.full_telugu;
        summaryTelugu.setAttribute('lang', targetLang);

        const translatedLabel = document.getElementById('translated-player-label');
        if (translatedLabel) {
            translatedLabel.textContent = `Translated ${langName} Speech`;
        }

        const outputLangLabel = document.getElementById('output-lang-label');
        if (outputLangLabel) {
            outputLangLabel.textContent = `${langName} Output:`;
        }

        // Render NER Tags
        nerTagsList.innerHTML = '';
        if (data.entities && data.entities.length > 0) {
            nerContainer.classList.remove('hide');
            data.entities.forEach(ent => {
                const tag = document.createElement('span');
                const lowerLabel = ent.label.toLowerCase();
                let typeClass = 'ner-other';
                let iconClass = 'fa-tag';
                
                if (lowerLabel.includes('person')) {
                    typeClass = 'ner-person';
                    iconClass = 'fa-user';
                } else if (lowerLabel.includes('location') || lowerLabel.includes('gpe') || lowerLabel.includes('facility')) {
                    typeClass = 'ner-location';
                    iconClass = 'fa-location-dot';
                } else if (lowerLabel.includes('org')) {
                    typeClass = 'ner-org';
                    iconClass = 'fa-building';
                }
                
                tag.className = `ner-tag ${typeClass}`;
                tag.innerHTML = `<i class="fa-solid ${iconClass}"></i> ${ent.entity} (${ent.label})`;
                nerTagsList.appendChild(tag);
            });
        } else {
            nerContainer.classList.add('hide');
        }

        // 4. Calculate and display average BLEU score
        let totalBleu = 0;
        let bleuCount = 0;
        data.sentences.forEach(s => {
            if (s.references && s.references.length > 0) {
                totalBleu += s.bleu_score;
                bleuCount++;
            }
        });
        const averageBleu = bleuCount > 0 ? (totalBleu / bleuCount).toFixed(1) : null;
        if (averageBleu !== null) {
            avgBleuVal.textContent = `${averageBleu}%`;
            document.getElementById('bleu-metric-container').classList.remove('hide');
        } else {
            avgBleuVal.textContent = '--';
            document.getElementById('bleu-metric-container').classList.add('hide');
        }

        // 5. Populate Sentence Dropdown in Inspector
        sentenceSelect.innerHTML = '';
        data.sentences.forEach((s, idx) => {
            const opt = document.createElement('option');
            opt.value = idx;
            opt.textContent = `Sentence ${idx + 1}: ${s.english.substring(0, 45)}...`;
            sentenceSelect.appendChild(opt);
        });

        // Show Inspector card
        nlpInspector.classList.remove('hide');

        // Render first sentence details
        renderSentenceDetails(0);
        
        // Setup change listener
        sentenceSelect.onchange = (e) => {
            renderSentenceDetails(parseInt(e.target.value));
        };
    }

        function renderSentenceDetails(index) {
        if (!currentPipelineData || !currentPipelineData.sentences[index]) return;
        
        const sentence = currentPipelineData.sentences[index];
        const targetLang = document.getElementById('target-lang') ? document.getElementById('target-lang').value : 'te';
        const langName = getTargetLangName(targetLang);

        // Update eval reference label in DOM
        const evalRefLabel = document.getElementById('eval-ref-label');
        if (evalRefLabel) {
            evalRefLabel.textContent = `Reference ${langName} Translations (from test_sentences.json):`;
        }

        // 1. POS Tag Table
        posTableBody.innerHTML = '';
        sentence.pos_tags.forEach(pt => {
            const row = document.createElement('tr');
            
            const explanation = getPosExplanation(pt.original_tag, pt.simplified_tag);
            const badgeClass = `tag-${pt.simplified_tag.toLowerCase()}`;
            
            row.innerHTML = `
                <td style="font-weight: 700;">${pt.word}</td>
                <td><code style="background: rgba(0,0,0,0.2); padding: 2px 6px; border-radius: 4px; color: #a855f7;">${pt.original_tag}</code></td>
                <td><span class="tag-badge ${badgeClass}">${pt.simplified_tag}</span></td>
                <td style="color: var(--text-secondary);">${explanation}</td>
            `;
            posTableBody.appendChild(row);
        });

        // 2. Morphology Grid
        morphCardsContainer.innerHTML = '';
        sentence.morphology.forEach(m => {
            const card = document.createElement('div');
            card.className = 'morph-card';
            
            const prefixVal = m.decomposition.prefix ? `<span class="morph-decomp">${m.decomposition.prefix}</span>` : '<span class="morph-label">-</span>';
            const suffixVal = m.decomposition.suffix ? `<span class="morph-decomp">${m.decomposition.suffix}</span>` : '<span class="morph-label">-</span>';
            const featureVal = m.feature ? `<span style="color:#10b981; font-weight:700;">${m.feature}</span>` : '<span class="morph-label">None</span>';
            
            card.innerHTML = `
                <div class="morph-card-header">
                    <h5>${m.word}</h5>
                </div>
                <div class="morph-details">
                    <div class="morph-row"><span class="morph-label">Stem:</span><span class="morph-val">${m.stem}</span></div>
                    <div class="morph-row"><span class="morph-label">Lemma:</span><span class="morph-val">${m.lemma}</span></div>
                    <div class="morph-row"><span class="morph-label">Prefix:</span><span>${prefixVal}</span></div>
                    <div class="morph-row"><span class="morph-label">Root:</span><span class="morph-val" style="color:#3b82f6;">${m.decomposition.root}</span></div>
                    <div class="morph-row"><span class="morph-label">Suffix:</span><span>${suffixVal}</span></div>
                    <div class="morph-row"><span class="morph-label">Features:</span><span>${featureVal}</span></div>
                </div>
            `;
            morphCardsContainer.appendChild(card);
        });

        // 3. Reordering SVO -> SOV Flow
        svoFlow.innerHTML = '';
        sentence.pos_tags.forEach(pt => {
            const tok = document.createElement('div');
            tok.className = 'flow-token';
            tok.innerHTML = `<span class="tok">${pt.word}</span><span class="tg">${pt.simplified_tag}</span>`;
            svoFlow.appendChild(tok);
        });

        sovFlow.innerHTML = '';
        if (sentence.is_greeting) {
            const tok = document.createElement('div');
            tok.className = 'flow-token';
            tok.style.borderColor = 'var(--accent-purple)';
            tok.innerHTML = `<span class="tok" style="color:#a855f7;">${sentence.telugu}</span><span class="tg">Greeting (Direct Map)</span>`;
            sovFlow.appendChild(tok);
        } else {
            // Reordered flow (English words rearranged)
            sentence.reordered_tokens.forEach(tokStr => {
                const originalPt = sentence.pos_tags.find(p => p.word.toLowerCase() === tokStr.toLowerCase());
                const tagStr = originalPt ? originalPt.simplified_tag : 'Other';
                
                const tok = document.createElement('div');
                tok.className = 'flow-token';
                tok.innerHTML = `<span class="tok">${tokStr}</span><span class="tg">${tagStr}</span>`;
                sovFlow.appendChild(tok);
            });
            
            // Add translation output label
            const resultArrow = document.createElement('div');
            resultArrow.className = 'reorder-arrow';
            resultArrow.innerHTML = '<i class="fa-solid fa-right-to-bracket"></i>';
            sovFlow.appendChild(resultArrow);
            
            const tokFinal = document.createElement('div');
            tokFinal.className = 'flow-token';
            tokFinal.style.borderColor = 'var(--accent-blue)';
            tokFinal.innerHTML = `<span class="tok" style="color:#38bdf8; font-size:1.1rem;">${sentence.telugu}</span><span class="tg">Final Inflected ${langName}</span>`;
            sovFlow.appendChild(tokFinal);
        }

        // 4. BLEU Score Circle & references
        if (sentence.references && sentence.references.length > 0) {
            sentenceBleuVal.textContent = sentence.bleu_score.toFixed(1);
            // Calculate Conic Gradient degree: score is 0-100, maps to 0-360 degrees
            const deg = (sentence.bleu_score / 100) * 360;
            bleuCircle.style.setProperty('--deg', `${deg}deg`);
            
            // References list
            referencesList.innerHTML = '';
            sentence.references.forEach(ref => {
                const li = document.createElement('li');
                li.textContent = ref;
                referencesList.appendChild(li);
            });
        } else {
            sentenceBleuVal.textContent = '0.0';
            bleuCircle.style.setProperty('--deg', `0deg`);
            referencesList.innerHTML = '<li style="border-left-color:var(--color-pending); color:var(--text-secondary);">No reference translation matches found in database.</li>';
        }
    }

    function getPosExplanation(ptag, simpleTag) {
        const explanations = {
            'PRP': 'Personal pronoun (e.g. I, she, they)',
            'PRP$': 'Possessive pronoun (e.g. my, her, their)',
            'NN': 'Noun, singular or mass (e.g. book, school)',
            'NNS': 'Noun, plural (e.g. books, schools)',
            'NNP': 'Proper noun, singular (e.g. Sachin, Chennai)',
            'VB': 'Verb, base form (e.g. eat, read, play)',
            'VBD': 'Verb, past tense (e.g. ate, read, played)',
            'VBG': 'Verb, gerund or present participle (e.g. eating, reading)',
            'VBN': 'Verb, past participle (e.g. eaten, read)',
            'VBP': 'Verb, non-3rd person singular present',
            'VBZ': 'Verb, 3rd person singular present (e.g. eats, reads)',
            'MD': 'Modal verb (e.g. can, will, should)',
            'JJ': 'Adjective (e.g. good, beautiful)',
            'RB': 'Adverb (e.g. quickly, slowly)',
            'IN': 'Preposition or subordinating conjunction',
            'TO': 'to preposition or infinitive marker',
            'DT': 'Determiner / Article (e.g. a, an, the)',
            'CC': 'Coordinating conjunction (e.g. and, but)'
        };
        return explanations[ptag] || `${simpleTag} tag (${ptag})`;
    }
});
