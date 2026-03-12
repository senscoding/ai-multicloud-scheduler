import time
import pandas as pd
from collections import defaultdict

class Monitor:
    """Monitors system metrics and performance."""
    
    def __init__(self):
        self.metrics_history = []
        self.job_history = []
        self.start_time = time.time()
        
    def record_metrics(self, metrics):
        """Record system metrics at a point in time."""
        timestamp = time.time() - self.start_time
        
        record = {
            'timestamp': round(timestamp, 2),
            'timestamp_readable': time.strftime('%H:%M:%S', time.gmtime(timestamp))
        }
        record.update(metrics)
        
        self.metrics_history.append(record)
        return record
    
    def record_job_completion(self, job_result):
        """Record job completion metrics."""
        job_record = job_result.copy()
        job_record['completion_timestamp'] = time.time() - self.start_time
        self.job_history.append(job_record)
        
        return job_record
    
    def get_current_metrics(self):
        """Get current aggregated metrics."""
        if not self.job_history:
            return {
                'total_jobs': 0,
                'completed_jobs': 0,
                'avg_duration': 0,
                'avg_cost': 0,
                'total_cost': 0
            }
        
        df = pd.DataFrame(self.job_history)
        
        return {
            'total_jobs': len(df),
            'completed_jobs': len(df[df.get('success', False) == True]),
            'avg_duration': round(df['duration'].mean(), 2) if 'duration' in df.columns else 0,
            'avg_cost': round(df['cost'].mean(), 2) if 'cost' in df.columns else 0,
            'total_cost': round(df['cost'].sum(), 2) if 'cost' in df.columns else 0,
            'success_rate': round(len(df[df.get('success', False) == True]) / len(df) * 100, 2)
        }
    
    def get_scheduler_comparison(self, scheduler_results):
        """Compare performance of different schedulers."""
        comparison = {}
        
        for scheduler_name, jobs in scheduler_results.items():
            if not jobs:
                continue
                
            # Filter completed jobs
            completed_jobs = [j for j in jobs if j.get('status') == 'completed']
            
            if not completed_jobs:
                continue
                
            # Calculate metrics
            total_cost = sum(j.get('execution_cost', 0) for j in completed_jobs)
            total_duration = sum(j.get('actual_duration', j.get('duration', 0)) for j in completed_jobs)
            avg_duration = total_duration / len(completed_jobs)
            avg_cost = total_cost / len(completed_jobs)
            
            # Count cloud distribution
            cloud_dist = defaultdict(int)
            for job in completed_jobs:
                cloud = job.get('assigned_cloud', 'unknown')
                cloud_dist[cloud] += 1
            
            comparison[scheduler_name] = {
                'jobs_completed': len(completed_jobs),
                'total_cost': round(total_cost, 2),
                'avg_duration': round(avg_duration, 2),
                'avg_cost': round(avg_cost, 2),
                'cloud_distribution': dict(cloud_dist),
                'success_rate': 100.0  # All completed jobs are successful in simulation
            }
        
        return comparison
    
    def get_real_time_monitoring(self):
        """Get data for real-time monitoring dashboard."""
        recent_metrics = self.metrics_history[-10:] if self.metrics_history else []
        recent_jobs = self.job_history[-20:] if self.job_history else []
        
        return {
            'metrics_history': recent_metrics,
            'recent_jobs': recent_jobs,
            'current_stats': self.get_current_metrics(),
            'uptime': round(time.time() - self.start_time, 2)
        }
    
    def clear_history(self):
        """Clear monitoring history."""
        self.metrics_history.clear()
        self.job_history.clear()
        self.start_time = time.time()