const API_BASE = 'http://localhost:5000/api';
        
        // Load initial data
        document.addEventListener('DOMContentLoaded', function() {
            updateSystemStatus();
            setInterval(updateSystemStatus, 5000); // Update every 5 seconds
        });
        
        // Update system status
        async function updateSystemStatus() {
            try {
                const response = await fetch(`${API_BASE}/status`);
                const data = await response.json();
                
                // Update registered persons count
                document.getElementById('person-count').textContent = data.registered_persons;
                
                // Update today's attendance count
                document.getElementById('attendance-count').textContent = data.today_attendance;
                
                // Update system status indicator
                const statusElement = document.getElementById('system-status');
                if (data.recognition_active) {
                    statusElement.innerHTML = '<span class="status-indicator status-active"></span> Active';
                } else {
                    statusElement.innerHTML = '<span class="status-indicator status-inactive"></span> Inactive';
                }
            } catch (error) {
                console.error('Error fetching system status:', error);
                // Show error state
                document.getElementById('person-count').textContent = '-';
                document.getElementById('attendance-count').textContent = '-';
                document.getElementById('system-status').innerHTML = 
                    '<span class="status-indicator status-inactive"></span> Error';
            }
        }
        
        // Show modals
        function showAddPersonModal() {
            document.getElementById('addPersonModal').style.display = 'flex';
        }
        
        function showAttendance() {
            fetchAttendanceData();
            document.getElementById('attendanceModal').style.display = 'flex';
        }
        
        function closeModal(modalId) {
            document.getElementById(modalId).style.display = 'none';
        }
        
        // Add new person
        async function addPerson() {
            const name = document.getElementById('personName').value.trim();
            const addBtn = document.querySelector('[onclick="addPerson()"]');
            
            if (!name) {
                alert('Please enter a name');
                return;
            }
            
            addBtn.disabled = true;
            addBtn.textContent = 'Adding...';
            
            try {
                const response = await fetch(`${API_BASE}/add-person`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ name })
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    alert(`Person ${name} added successfully! Please stand in front of the camera to capture your face.`);
                    closeModal('addPersonModal');
                    document.getElementById('personName').value = '';
                    updateSystemStatus();
                } else {
                    alert('Error: ' + data.error);
                }
            } catch (error) {
                console.error('Error adding person:', error);
                alert('Failed to add person. Please try again.');
            } finally {
                addBtn.textContent = 'Add Person';
                addBtn.disabled = false;
            }
        }
        
        // Train model
        async function trainModel() {
            const trainBtn = document.querySelector('[onclick="trainModel()"]');
            trainBtn.disabled = true;
            trainBtn.textContent = 'Training...';
            
            try {
                const response = await fetch(`${API_BASE}/train-model`);
                const data = await response.json();
                
                if (response.ok) {
                    alert('Model trained successfully!');
                } else {
                    alert('Error: ' + data.error);
                }
            } catch (error) {
                console.error('Error training model:', error);
                alert('Failed to train model. Please try again.');
            } finally {
                trainBtn.textContent = 'Train Model';
                trainBtn.disabled = false;
            }
        }
        
        // Start recognition
        async function startRecognition() {
            const startBtn = document.querySelector('[onclick="startRecognition()"]');
            startBtn.disabled = true;
            startBtn.textContent = 'Starting...';
            
            try {
                const response = await fetch(`${API_BASE}/start-recognition`);
                const data = await response.json();
                
                if (response.ok) {
                    alert('Recognition started! The system is now tracking attendance.');
                    updateSystemStatus();
                    startBtn.textContent = 'Recognition Active';
                } else {
                    alert('Error: ' + data.error);
                    startBtn.textContent = 'Start Recognition';
                    startBtn.disabled = false;
                }
            } catch (error) {
                console.error('Error starting recognition:', error);
                alert('Failed to start recognition. Please try again.');
                startBtn.textContent = 'Start Recognition';
                startBtn.disabled = false;
            }
        }
        
        // Fetch attendance data
        async function fetchAttendanceData() {
            try {
                const response = await fetch(`${API_BASE}/attendance`);
                const data = await response.json();
                
                let html = `<h3>Attendance for ${data.date}</h3>`;
        
                if (data.attendance && data.attendance.length > 0) {
                    html += `
                        <table class="attendance-table">
                            <thead>
                                <tr>
                                    <th>Name</th>
                                    <th>In Time</th>
                                    <th>Out Time</th>
                                </tr>
                            </thead>
                            <tbody>
                    `;
            
                    data.attendance.forEach(record => {
                        html += `
                            <tr>
                                <td>${record.Name || '-'}</td>
                                <td>${record.In_Time || '-'}</td>
                                <td>${record.Out_Time || '-'}</td>
                            </tr>
                        `;
                    });
            
                    html += `
                            </tbody>
                        </table>
                    `;
                } else {
                    html += `<p>${data.message || 'No attendance records for this date.'}</p>`;
                }
        
                document.getElementById('attendance-data').innerHTML = html;
            } catch (error) {
                console.error('Error fetching attendance data:', error);
                document.getElementById('attendance-data').innerHTML = 
                    '<p class="error">Error loading attendance data. Please try again.</p>';
            }
        }
        
        // Placeholder functions for other features
        function showReports() {
            alert('Reports feature coming soon!');
        }
        
        function showSettings() {
            alert('Settings feature coming soon!');
        }