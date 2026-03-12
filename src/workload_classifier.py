import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import pandas as pd
import logging

class WorkloadClassifier:
    """Fast and scalable classifier for job characterization using real CSV data."""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.kmeans = None
        self.feature_columns = ['cpu_norm', 'mem_norm', 'duration_norm', 'gpu_norm']
        self.logger = logging.getLogger(__name__)
        self.classification_stats = {}
        
    def classify_jobs(self, jobs):
        """
        Classify jobs based on real resource requirements from CSV data.
        
        Args:
            jobs: List of job dictionaries with real CSV data
            
        Returns:
            List of classified jobs with labels based on authentic characteristics
        """
        if not jobs:
            self.logger.warning("No jobs provided for classification")
            return []
        
        self.logger.info(f"Classifying {len(jobs)} real jobs from CSV data")
        
        # Validate job data before processing
        valid_jobs = []
        for job in jobs:
            if self._validate_job_for_classification(job):
                valid_jobs.append(job)
            else:
                self.logger.warning(f"Job {job.get('job_id', 'unknown')} failed validation for classification")
        
        if not valid_jobs:
            self.logger.error("No valid jobs for classification")
            return jobs  # Return original jobs without classification
        
        # Extract features from real job data
        features = self._extract_features(valid_jobs)
        
        # Scale features for clustering
        features_scaled = self.scaler.fit_transform(features)
        
        # Apply K-means clustering with dynamic cluster count
        n_clusters = min(max(2, len(valid_jobs) // 10), 6)  # 2-6 clusters based on data size
        self.kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        cluster_labels = self.kmeans.fit_predict(features_scaled)
        
        # Add classification results to jobs
        classified_jobs = []
        valid_job_idx = 0
        
        for job in jobs:
            classified_job = job.copy()
            
            if self._validate_job_for_classification(job):
                # Add cluster label for valid jobs
                classified_job['cluster'] = int(cluster_labels[valid_job_idx])
                
                # Assign meaningful labels based on real data
                classified_job.update(self._assign_labels_from_real_data(
                    job, cluster_labels[valid_job_idx], features[valid_job_idx]
                ))
                
                valid_job_idx += 1
            else:
                # Assign default classification for invalid jobs
                classified_job.update(self._assign_default_labels(job))
            
            classified_jobs.append(classified_job)
        
        # Update classification statistics
        self._update_classification_stats(classified_jobs)
        
        self.logger.info(f"Successfully classified {len(classified_jobs)} jobs")
        return classified_jobs
    
    def _validate_job_for_classification(self, job):
        """Validate that job has required fields for classification."""
        required_fields = ['cpu_request', 'duration', 'job_type']
        return all(field in job and job[field] is not None for field in required_fields)
    
    def _extract_features(self, jobs):
        """Extract numerical features from real job data."""
        features = []
        for job in jobs:
            # Use actual values from CSV data
            cpu = float(job.get('cpu_request', 1.0))
            memory = float(job.get('memory_request', 2.0))
            duration = float(job.get('duration', 3600000)) / 1000  # Convert to seconds
            gpu = float(job.get('gpu_request', 0.0))
            worker_num = float(job.get('worker_num', 1))
            
            # Create feature vector with real characteristics
            feature_vector = [
                cpu,
                memory,
                duration,
                gpu,
                worker_num  # Include worker count as it affects resource needs
            ]
            features.append(feature_vector)
        
        return np.array(features)
    
    def _assign_labels_from_real_data(self, job, cluster_id, feature_vector):
        """Assign human-readable labels based on real CSV data characteristics."""
        cpu = feature_vector[0]
        memory = feature_vector[1]
        duration_seconds = feature_vector[2]
        gpu = feature_vector[3]
        worker_num = feature_vector[4]
        
        # Get real job characteristics from CSV
        job_type = job.get('job_type', 'REG')
        organization = job.get('organization', 'unknown')
        gpu_model = job.get('gpu_model', 'none')
        
        labels = {}
        
        # Size classification based on actual duration and resources
        if duration_seconds < 600:  # Under 10 minutes
            labels['size'] = 'small'
        elif duration_seconds < 3600:  # Under 1 hour
            labels['size'] = 'medium'
        elif duration_seconds < 14400:  # Under 4 hours
            labels['size'] = 'large'
        else:
            labels['size'] = 'xlarge'
        
        # Resource intensity based on real CPU/GPU/memory ratios
        if gpu > 0:
            if 'A100' in gpu_model or 'A800' in gpu_model:
                labels['intensity'] = 'high-gpu-intensive'
            else:
                labels['intensity'] = 'gpu-intensive'
        elif cpu > 16:  # High CPU count
            labels['intensity'] = 'cpu-intensive'
        elif memory > cpu * 4:  # High memory to CPU ratio
            labels['intensity'] = 'memory-intensive'
        elif worker_num > 1:  # Multi-worker jobs
            labels['intensity'] = 'distributed'
        else:
            labels['intensity'] = 'balanced'
        
        # Urgency based on real job_type and organization
        if job_type == 'HP':
            urgency = 0.8 + np.random.uniform(0, 0.2)  # High priority
        elif organization in ['4', '7', '13']:  # Important organizations from CSV
            urgency = 0.6 + np.random.uniform(0, 0.2)  # Medium-high priority
        elif duration_seconds < 300:  # Very short jobs
            urgency = 0.7 + np.random.uniform(0, 0.2)  # Quick turnaround needed
        else:
            urgency = 0.3 + np.random.uniform(0, 0.4)  # Regular priority
        
        labels['urgency'] = round(min(1.0, urgency), 2)
        
        # Deadline tightness based on real characteristics
        if job_type == 'HP':
            labels['deadline_tightness'] = 'tight'
        elif duration_seconds < 1800:  # Jobs under 30 minutes
            labels['deadline_tightness'] = 'moderate'
        else:
            labels['deadline_tightness'] = 'loose'
        
        # Complexity score based on real resource requirements
        # Normalize duration to hours for complexity calculation
        duration_hours = duration_seconds / 3600
        
        complexity = (
            cpu * 0.25 +           # CPU contribution
            memory * 0.15 +        # Memory contribution  
            duration_hours * 0.20 + # Duration contribution
            gpu * 0.30 +           # GPU contribution (weighted higher)
            worker_num * 0.10      # Distribution complexity
        )
        
        # Adjust complexity based on job type
        if job_type == 'HP':
            complexity *= 1.2  # High priority jobs are more complex
        
        labels['complexity'] = round(complexity, 2)
        
        return labels
    
    def _assign_default_labels(self, job):
        """Assign default labels for jobs that couldn't be properly classified."""
        return {
            'cluster': -1,
            'size': 'unknown',
            'intensity': 'unknown',
            'urgency': 0.5,
            'deadline_tightness': 'moderate',
            'complexity': 1.0
        }
    
    def _update_classification_stats(self, classified_jobs):
        """Update statistics about the classification results."""
        if not classified_jobs:
            return
        
        # Count distributions
        size_dist = {}
        intensity_dist = {}
        urgency_levels = []
        complexity_scores = []
        
        for job in classified_jobs:
            size = job.get('size', 'unknown')
            intensity = job.get('intensity', 'unknown')
            urgency = job.get('urgency', 0.5)
            complexity = job.get('complexity', 1.0)
            
            size_dist[size] = size_dist.get(size, 0) + 1
            intensity_dist[intensity] = intensity_dist.get(intensity, 0) + 1
            urgency_levels.append(urgency)
            complexity_scores.append(complexity)
        
        self.classification_stats = {
            'total_jobs': len(classified_jobs),
            'size_distribution': size_dist,
            'intensity_distribution': intensity_dist,
            'urgency_stats': {
                'min': min(urgency_levels) if urgency_levels else 0,
                'max': max(urgency_levels) if urgency_levels else 0,
                'avg': sum(urgency_levels) / len(urgency_levels) if urgency_levels else 0
            },
            'complexity_stats': {
                'min': min(complexity_scores) if complexity_scores else 0,
                'max': max(complexity_scores) if complexity_scores else 0,
                'avg': sum(complexity_scores) / len(complexity_scores) if complexity_scores else 0
            }
        }
    
    def get_classification_stats(self):
        """Get statistics about the last classification operation."""
        return self.classification_stats