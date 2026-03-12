import time
import threading

class MultiCloudManager:
    """Manages multiple cloud providers and job execution."""
    
    def __init__(self):
        self.clouds = {}
        self.execution_threads = {}
        self.initialize_clouds()
    
    def initialize_clouds(self):
        """Initialize all cloud providers."""
        from simulated_cloud import SimulatedCloud
        
        self.clouds = {
            "AWS": SimulatedCloud("AWS"),
            "Azure": SimulatedCloud("Azure"),
            "GCP": SimulatedCloud("GCP")
        }
    
    def start_cloud(self, cloud_name):
        """Start a cloud (reset its resources)."""
        if cloud_name in self.clouds:
            self.clouds[cloud_name].reset_resources()
            return True
        return False
    
    def stop_cloud(self, cloud_name):
        """Stop a cloud (simulate shutdown)."""
        # In simulation, we just reset
        if cloud_name in self.clouds:
            self.clouds[cloud_name].reset_resources()
            return True
        return False
    
    def execute_job(self, job, cloud_name):
        """
        Execute a job on specified cloud.
        
        Args:
            job: Job dictionary
            cloud_name: Name of target cloud
            
        Returns:
            Execution result dictionary
        """
        if cloud_name not in self.clouds:
            return {"success": False, "error": f"Cloud {cloud_name} not found"}
        
        cloud = self.clouds[cloud_name]
        
        # Calculate actual execution time (affected by cloud performance)
        estimated_duration = job['duration']
        actual_duration = estimated_duration / cloud.performance_factor
        
        # Allocate resources
        allocation_success = cloud.allocate_resources(
            job['job_id'],
            job['cpu_request'],
            job['memory_request'],
            job.get('gpu_request', 0)
        )
        
        if not allocation_success:
            return {"success": False, "error": "Insufficient resources"}
        
        # Simulate execution
        job['status'] = 'running'
        job['assigned_cloud'] = cloud_name
        job['start_time'] = time.time()
        
        # In real implementation, this would be async
        time.sleep(min(0.1, actual_duration / 1000))  # Simulated execution
        
        # Release resources
        result = cloud.release_resources(job['job_id'])
        
        if result:
            job['status'] = 'completed'
            job['actual_duration'] = result['actual_duration']
            job['execution_cost'] = result['cost']
            job['completion_time'] = time.time()
            
            return {
                "success": True,
                "job_id": job['job_id'],
                "cloud": cloud_name,
                "duration": result['actual_duration'],
                "cost": result['cost'],
                "completion_time": job['completion_time']
            }
        
        return {"success": False, "error": "Execution failed"}
    
    def get_all_clouds(self):
        """Get all cloud instances."""
        return self.clouds
    
    def get_cloud_status(self, cloud_name=None):
        """Get status of cloud(s)."""
        if cloud_name:
            if cloud_name in self.clouds:
                return self.clouds[cloud_name].get_status()
            return None
        
        status = {}
        for name, cloud in self.clouds.items():
            status[name] = cloud.get_status()
        return status
    
    def get_total_metrics(self):
        """Get total metrics across all clouds."""
        total_cost = 0
        total_jobs = 0
        total_utilization = 0
        cloud_count = 0
        
        for cloud in self.clouds.values():
            status = cloud.get_status()
            total_cost += status['total_cost']
            total_jobs += status['completed_jobs']
            total_utilization += status['cpu_utilization']
            cloud_count += 1
        
        return {
            'total_cost': round(total_cost, 2),
            'total_jobs_completed': total_jobs,
            'avg_utilization': round(total_utilization / cloud_count, 2) if cloud_count > 0 else 0,
            'clouds_active': cloud_count
        }