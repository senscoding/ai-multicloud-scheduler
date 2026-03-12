import pandas as pd
import numpy as np
from datetime import datetime
import os
import logging

class JobLoader:
    """Loads real job data from CSV file without creating synthetic jobs."""
    
    # Required CSV fields for job processing
    REQUIRED_FIELDS = [
        'job_name', 'organization', 'gpu_model', 'cpu_request', 
        'gpu_request', 'worker_num', 'submit_time', 'duration', 'job_type'
    ]
    
    def __init__(self, csv_path="data/job_info_df.csv"):
        self.csv_path = csv_path
        self.jobs = []
        self.load_errors = []
        self.logger = logging.getLogger(__name__)
        
    def load_jobs(self, num_jobs=None):
        """
        Load real jobs from CSV file with robust error handling.
        
        Args:
            num_jobs: Number of jobs to load (None for all)
            
        Returns:
            List of job dictionaries
        """
        self.jobs = []
        self.load_errors = []
        
        try:
            # Validate file exists and is readable
            if not os.path.exists(self.csv_path):
                error_msg = f"CSV file not found at {self.csv_path}"
                self.logger.error(error_msg)
                print(f"❌ Error: {error_msg}")
                return []
            
            # Read CSV file with error handling
            try:
                df = pd.read_csv(self.csv_path)
                print(f"📊 CSV loaded: {len(df)} rows, {len(df.columns)} columns")
            except pd.errors.EmptyDataError:
                error_msg = "CSV file is empty"
                self.logger.error(error_msg)
                print(f"❌ Error: {error_msg}")
                return []
            except pd.errors.ParserError as e:
                error_msg = f"CSV parsing error: {str(e)}"
                self.logger.error(error_msg)
                print(f"❌ Error: {error_msg}")
                return []
            
            # Validate required columns exist
            missing_fields = [field for field in self.REQUIRED_FIELDS if field not in df.columns]
            if missing_fields:
                error_msg = f"Missing required CSV fields: {missing_fields}"
                self.logger.warning(error_msg)
                print(f"⚠️ Warning: {error_msg}")
                # Continue processing with available fields
            
            # Select requested number of jobs
            total_available = len(df)
            if num_jobs and num_jobs < total_available:
                df = df.sample(n=num_jobs, random_state=42)
                print(f"📋 Selected {num_jobs} jobs from {total_available} available")
            else:
                print(f"📋 Processing all {total_available} available jobs")
            
            # Process each row with individual error handling
            successful_jobs = 0
            for idx, row in df.iterrows():
                try:
                    job = self._parse_csv_row(row, idx)
                    if job and self._validate_job_data(job):
                        self.jobs.append(job)
                        successful_jobs += 1
                except Exception as e:
                    error_msg = f"Error processing row {idx}: {str(e)}"
                    self.load_errors.append(error_msg)
                    self.logger.warning(error_msg)
            
            # Provide comprehensive feedback
            if self.load_errors:
                print(f"⚠️ {len(self.load_errors)} rows had errors and were skipped")
                if len(self.load_errors) <= 5:  # Show first few errors
                    for error in self.load_errors[:5]:
                        print(f"   • {error}")
                else:
                    print(f"   • First 5 errors shown, {len(self.load_errors) - 5} more...")
                    for error in self.load_errors[:5]:
                        print(f"   • {error}")
            
            print(f"✅ Successfully loaded {successful_jobs} real jobs from {self.csv_path}")
            return self.jobs
            
        except Exception as e:
            error_msg = f"Unexpected error loading jobs: {str(e)}"
            self.logger.error(error_msg)
            print(f"❌ Error: {error_msg}")
            return []
    
    def _parse_csv_row(self, row, row_idx):
        """
        Parse a single CSV row into a standardized job dictionary.
        
        Args:
            row: Pandas Series representing a CSV row
            row_idx: Row index for error reporting
            
        Returns:
            Dictionary representing a job, or None if parsing fails
        """
        try:
            # Extract and validate core fields with type conversion
            job_id = self._safe_string_convert(row.get('job_name', f'job_{row_idx}'))
            if not job_id or job_id.strip() == '':
                job_id = f'job_{row_idx}'
            
            organization = self._safe_string_convert(row.get('organization', 'unknown'))
            gpu_model = self._safe_string_convert(row.get('gpu_model', 'none'))
            job_type = self._safe_string_convert(row.get('job_type', 'REG'))
            
            # Convert numeric fields with validation
            cpu_request = self._safe_float_convert(row.get('cpu_request', 1.0), 1.0, min_val=0.1)
            gpu_request = self._safe_float_convert(row.get('gpu_request', 0.0), 0.0, min_val=0.0)
            worker_num = self._safe_int_convert(row.get('worker_num', 1), 1, min_val=1)
            submit_time = self._safe_int_convert(row.get('submit_time', 0), 0, min_val=0)
            duration = self._safe_int_convert(row.get('duration', 3600000), 3600000, min_val=1000)  # Default 1 hour
            
            # Create job dictionary with direct mappings
            job = {
                'job_id': job_id,
                'organization': organization,
                'gpu_model': gpu_model,
                'cpu_request': cpu_request,
                'gpu_request': gpu_request,
                'worker_num': worker_num,
                'submit_time': submit_time,
                'duration': duration,
                'job_type': job_type,
                
                # Derived fields
                'memory_request': self._estimate_memory(row),
                'deadline': self._calculate_deadline(row),
                'budget': self._estimate_budget(row),
                'priority': self._assign_priority(row)
            }
            
            return job
            
        except Exception as e:
            raise Exception(f"Failed to parse row data: {str(e)}")
    
    def _validate_job_data(self, job):
        """
        Validate that a job dictionary has all required fields with correct types.
        
        Args:
            job: Job dictionary to validate
            
        Returns:
            Boolean indicating if job is valid
        """
        required_fields = [
            'job_id', 'organization', 'gpu_model', 'cpu_request', 'gpu_request',
            'worker_num', 'submit_time', 'duration', 'job_type',
            'memory_request', 'deadline', 'budget', 'priority'
        ]
        
        # Check all required fields are present
        for field in required_fields:
            if field not in job:
                self.logger.warning(f"Job missing required field: {field}")
                return False
        
        # Validate data types and ranges
        try:
            assert isinstance(job['job_id'], str) and len(job['job_id']) > 0
            assert isinstance(job['cpu_request'], (int, float)) and job['cpu_request'] > 0
            assert isinstance(job['gpu_request'], (int, float)) and job['gpu_request'] >= 0
            assert isinstance(job['memory_request'], (int, float)) and job['memory_request'] > 0
            assert isinstance(job['duration'], int) and job['duration'] > 0
            assert isinstance(job['worker_num'], int) and job['worker_num'] > 0
            assert isinstance(job['priority'], int) and 1 <= job['priority'] <= 3
            return True
        except AssertionError:
            self.logger.warning(f"Job failed validation: {job['job_id']}")
            return False
    
    def _safe_string_convert(self, value, default=''):
        """Safely convert value to string."""
        if pd.isna(value) or value is None:
            return default
        return str(value).strip()
    
    def _safe_float_convert(self, value, default, min_val=None, max_val=None):
        """Safely convert value to float with bounds checking."""
        try:
            if pd.isna(value) or value is None:
                return float(default)
            
            result = float(value)
            if min_val is not None and result < min_val:
                return float(default)
            if max_val is not None and result > max_val:
                return float(default)
            return result
        except (ValueError, TypeError):
            return float(default)
    
    def _safe_int_convert(self, value, default, min_val=None, max_val=None):
        """Safely convert value to int with bounds checking."""
        try:
            if pd.isna(value) or value is None:
                return int(default)
            
            result = int(float(value))  # Handle float strings
            if min_val is not None and result < min_val:
                return int(default)
            if max_val is not None and result > max_val:
                return int(default)
            return result
        except (ValueError, TypeError):
            return int(default)

    def _estimate_memory(self, row):
        """Estimate memory requirement based on job characteristics."""
        cpu = self._safe_float_convert(row.get('cpu_request', 1), 1.0, min_val=0.1)
        gpu = self._safe_float_convert(row.get('gpu_request', 0), 0.0, min_val=0.0)
        job_type = self._safe_string_convert(row.get('job_type', 'REG'))
        
        # Memory estimation based on Alibaba/Google trace patterns
        base_memory = 2.0  # GB
        
        # GPU jobs typically need more memory
        if gpu > 0:
            gpu_memory = base_memory + (gpu * 4)  # 4GB per GPU
            # High-end GPUs need even more memory
            gpu_model = self._safe_string_convert(row.get('gpu_model', ''))
            if 'A100' in gpu_model or 'A800' in gpu_model:
                gpu_memory += gpu * 2  # Additional 2GB for high-end GPUs
            return gpu_memory
        
        # High CPU jobs need proportional memory
        elif cpu > 8:
            return base_memory + (cpu * 0.5)
        
        # High priority jobs might need more memory
        elif 'HP' in job_type:
            return base_memory + (cpu * 0.4)
        
        # Regular jobs
        else:
            return base_memory + (cpu * 0.25)
    
    def _calculate_deadline(self, row):
        """Calculate deadline based on submit time and duration."""
        submit_time = self._safe_int_convert(row.get('submit_time', 0), 0, min_val=0)
        duration = self._safe_int_convert(row.get('duration', 3600000), 3600000, min_val=1000)
        job_type = self._safe_string_convert(row.get('job_type', 'REG'))
        
        # Determine slack factor based on job characteristics
        if 'HP' in job_type:
            # High priority jobs get tighter deadlines
            slack_factor = np.random.uniform(1.2, 2.0)
        elif duration < 600000:  # Jobs under 10 minutes
            # Short jobs get moderate slack
            slack_factor = np.random.uniform(1.5, 2.5)
        else:
            # Long jobs get more slack
            slack_factor = np.random.uniform(2.0, 3.5)
        
        return submit_time + int(duration * slack_factor)
    
    def _estimate_budget(self, row):
        """Estimate budget based on resource requirements."""
        cpu = self._safe_float_convert(row.get('cpu_request', 1), 1.0, min_val=0.1)
        gpu = self._safe_float_convert(row.get('gpu_request', 0), 0.0, min_val=0.0)
        duration = self._safe_int_convert(row.get('duration', 3600000), 3600000, min_val=1000)
        memory = self._estimate_memory(row)
        job_type = self._safe_string_convert(row.get('job_type', 'REG'))
        
        # Convert duration to hours
        duration_hours = duration / 3600000  # Duration is in milliseconds
        
        # Cost model based on cloud pricing patterns
        cpu_cost_per_hour = 0.048  # AWS-like pricing
        memory_cost_per_hour = 0.005  # Per GB
        gpu_cost_per_hour = 0.526  # GPU pricing
        
        # Calculate base cost
        cpu_cost = cpu * cpu_cost_per_hour * duration_hours
        memory_cost = memory * memory_cost_per_hour * duration_hours
        gpu_cost = gpu * gpu_cost_per_hour * duration_hours
        
        base_cost = cpu_cost + memory_cost + gpu_cost
        
        # Apply job type multipliers
        if 'HP' in job_type:
            # High priority jobs might use premium resources
            multiplier = np.random.uniform(1.1, 1.3)
        else:
            # Regular jobs
            multiplier = np.random.uniform(0.9, 1.1)
        
        return base_cost * multiplier
    
    def _assign_priority(self, row):
        """Assign priority based on job characteristics."""
        job_type = self._safe_string_convert(row.get('job_type', 'REG'))
        duration = self._safe_int_convert(row.get('duration', 3600000), 3600000, min_val=1000)
        organization = self._safe_string_convert(row.get('organization', 'unknown'))
        gpu_request = self._safe_float_convert(row.get('gpu_request', 0), 0.0, min_val=0.0)
        
        # Priority assignment based on multiple factors
        if 'HP' in job_type:
            # High Priority jobs
            return 1
        elif gpu_request > 0 and duration < 1800000:  # GPU jobs under 30 minutes
            # Short GPU jobs get high priority
            return 1
        elif duration < 600000:  # Jobs under 10 minutes
            # Short jobs get medium priority
            return 2
        elif organization in ['4', '7', '13']:  # Specific high-priority organizations
            # Important organizations get medium priority
            return 2
        else:
            # Long jobs and regular organizations get low priority
            return 3
    
    def get_job_count(self):
        """Get total number of jobs in CSV."""
        try:
            if not os.path.exists(self.csv_path):
                return 0
            df = pd.read_csv(self.csv_path)
            return len(df)
        except Exception as e:
            self.logger.warning(f"Error counting jobs: {str(e)}")
            return 0
    
    def get_load_statistics(self):
        """Get statistics about the last load operation."""
        return {
            'total_jobs_loaded': len(self.jobs),
            'load_errors': len(self.load_errors),
            'error_rate': len(self.load_errors) / (len(self.jobs) + len(self.load_errors)) if (len(self.jobs) + len(self.load_errors)) > 0 else 0,
            'csv_path': self.csv_path,
            'recent_errors': self.load_errors[-5:] if self.load_errors else []
        }
    
    def get_job_summary(self):
        """Get summary statistics of loaded jobs."""
        if not self.jobs:
            return {}
        
        # Calculate summary statistics
        cpu_requests = [job['cpu_request'] for job in self.jobs]
        gpu_requests = [job['gpu_request'] for job in self.jobs if job['gpu_request'] > 0]
        durations = [job['duration'] for job in self.jobs]
        job_types = [job['job_type'] for job in self.jobs]
        
        return {
            'total_jobs': len(self.jobs),
            'cpu_stats': {
                'min': min(cpu_requests) if cpu_requests else 0,
                'max': max(cpu_requests) if cpu_requests else 0,
                'avg': sum(cpu_requests) / len(cpu_requests) if cpu_requests else 0
            },
            'gpu_jobs': len(gpu_requests),
            'gpu_stats': {
                'min': min(gpu_requests) if gpu_requests else 0,
                'max': max(gpu_requests) if gpu_requests else 0,
                'avg': sum(gpu_requests) / len(gpu_requests) if gpu_requests else 0
            },
            'duration_stats': {
                'min': min(durations) if durations else 0,
                'max': max(durations) if durations else 0,
                'avg': sum(durations) / len(durations) if durations else 0
            },
            'job_type_distribution': {
                'HP': job_types.count('HP'),
                'REG': job_types.count('REG'),
                'other': len(job_types) - job_types.count('HP') - job_types.count('REG')
            }
        }