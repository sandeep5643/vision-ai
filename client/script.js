        // Page navigation
        document.addEventListener('DOMContentLoaded', function() {
            // Page switching functionality
            const pageLinks = document.querySelectorAll('[data-page]');
            const pageContents = document.querySelectorAll('.page-content');
            
            pageLinks.forEach(link => {
                link.addEventListener('click', function(e) {
                    e.preventDefault();
                    
                    // Remove active class from all links and contents
                    pageLinks.forEach(l => l.classList.remove('active'));
                    pageContents.forEach(c => c.classList.remove('active'));
                    
                    // Add active class to clicked link
                    this.classList.add('active');
                    
                    // Show corresponding content
                    const pageName = this.getAttribute('data-page');
                    const targetContent = document.getElementById(`${pageName}-content`);
                    if (targetContent) {
                        targetContent.classList.add('active');
                    }
                    
                    // If switching to restricted area, initialize camera
                    if (pageName === 'restricted') {
                        initializeCamera();
                    } else {
                        // If switching away from restricted area, stop camera
                        stopCamera();
                    }
                });
            });
            
            // Initialize dashboard by default
            document.querySelector('[data-page="dashboard"]').classList.add('active');
            document.getElementById('dashboard-content').classList.add('active');
        });

        // Camera and Intrusion Detection Variables
        let video = null;
        let canvas = null;
        let ctx = null;
        let alertText = null;
        let alarm = null;
        let resetBtn = null;
        let fullscreenBtn = null;
        let stopCameraBtn = null;

        let selecting = false;
        let roi = null;
        let cameraStream = null;
        let detectionInterval = null;

        function initializeCamera() {
            // Initialize elements
            video = document.getElementById("camera");
            canvas = document.getElementById("cameraCanvas");
            ctx = canvas.getContext("2d");
            alertText = document.getElementById("alert");
            alarm = document.getElementById("alarm");
            resetBtn = document.getElementById("resetBtn");
            fullscreenBtn = document.getElementById("fullscreenBtn");
            stopCameraBtn = document.getElementById("stopCameraBtn");

            // Start webcam
            navigator.mediaDevices.getUserMedia({ video: true })
            .then(stream => {
                cameraStream = stream;
                video.srcObject = stream;

                video.onloadedmetadata = () => {
                    canvas.width = video.videoWidth;
                    canvas.height = video.videoHeight;
                    drawLoop();
                    startDetection();
                };
            })
            .catch(err => {
                console.error("Camera access denied:", err);
                if (alertText) {
                    alertText.innerHTML = "❌ Camera access denied. Please allow camera permissions.";
                    alertText.style.color = "red";
                }
            });

            // Event Listeners
            if (canvas) {
                canvas.addEventListener("mousedown", handleMouseDown);
                canvas.addEventListener("mousemove", handleMouseMove);
                canvas.addEventListener("mouseup", handleMouseUp);
            }

            if (resetBtn) {
                resetBtn.addEventListener("click", resetSelection);
            }

            if (fullscreenBtn) {
                fullscreenBtn.addEventListener("click", toggleFullscreen);
            }

            if (stopCameraBtn) {
                stopCameraBtn.addEventListener("click", stopCamera);
            }
        }

        function stopCamera() {
            if (cameraStream) {
                cameraStream.getTracks().forEach(track => track.stop());
                cameraStream = null;
            }
            if (detectionInterval) {
                clearInterval(detectionInterval);
                detectionInterval = null;
            }
            if (alarm) {
                alarm.pause();
                alarm.currentTime = 0;
            }
            if (alertText) {
                alertText.innerHTML = "📷 Camera stopped";
                alertText.style.color = "orange";
            }
        }

        function handleMouseDown(e) {
            selecting = true;
            let rect = canvas.getBoundingClientRect();
            roi = { 
                x1: e.clientX - rect.left, 
                y1: e.clientY - rect.top, 
                x2: e.clientX - rect.left, 
                y2: e.clientY - rect.top 
            };
        }

        function handleMouseMove(e) {
            if (selecting && roi) {
                let rect = canvas.getBoundingClientRect();
                roi.x2 = e.clientX - rect.left;
                roi.y2 = e.clientY - rect.top;
            }
        }

        function handleMouseUp() {
            selecting = false;
            if (roi && Math.abs(roi.x2 - roi.x1) > 10 && Math.abs(roi.y2 - roi.y1) > 10) {
                console.log("ROI selected:", roi);
                if (alertText) {
                    alertText.innerHTML = "✅ Area selected. Monitoring started...";
                    alertText.style.color = "green";
                }
            } else {
                roi = null;
            }
        }

        function resetSelection() {
            roi = null;
            if (alertText) {
                alertText.innerHTML = "🔄 Select a new area to monitor";
                alertText.style.color = "blue";
            }
            if (alarm) {
                alarm.pause();
                alarm.currentTime = 0;
            }
        }

        function toggleFullscreen() {
            if (canvas.requestFullscreen) {
                canvas.requestFullscreen();
            } else if (canvas.webkitRequestFullscreen) {
                canvas.webkitRequestFullscreen();
            } else if (canvas.msRequestFullscreen) {
                canvas.msRequestFullscreen();
            }
        }

        function drawLoop() {
            if (ctx && video && canvas) {
                ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

                if (roi) {
                    ctx.strokeStyle = "red";
                    ctx.lineWidth = 3;
                    ctx.strokeRect(roi.x1, roi.y1, roi.x2 - roi.x1, roi.y2 - roi.y1);

                    ctx.font = "20px Arial";
                    ctx.fillStyle = "red";
                    ctx.fillText("RESTRICTED", roi.x1, roi.y1 - 10);
                }

                requestAnimationFrame(drawLoop);
            }
        }

        function startDetection() {
            detectionInterval = setInterval(async () => {
                if (!roi || !alertText) return;

                // Simulate random intrusion detection
                const randomIntruder = Math.random() < 0.02; // 2% chance for demo

                if (randomIntruder) {
                    alertText.innerHTML = "🚨 INTRUDER DETECTED IN RESTRICTED AREA!";
                    alertText.style.color = "red";
                    
                    // Create beep alarm
                    playBeepAlarm();
                } else {
                    alertText.innerHTML = "✅ Area Secure";
                    alertText.style.color = "green";
                }

            }, 1000);  // Check every second
        }

        function playBeepAlarm() {
            try {
                const context = new (window.AudioContext || window.webkitAudioContext)();
                const oscillator = context.createOscillator();
                const gainNode = context.createGain();
                
                oscillator.connect(gainNode);
                gainNode.connect(context.destination);
                
                oscillator.frequency.value = 800;
                oscillator.type = 'sine';
                
                gainNode.gain.setValueAtTime(0.3, context.currentTime);
                gainNode.gain.exponentialRampToValueAtTime(0.01, context.currentTime + 0.5);
                
                oscillator.start(context.currentTime);
                oscillator.stop(context.currentTime + 0.5);
            } catch (err) {
                console.log("Audio context not supported:", err);
            }
        }
