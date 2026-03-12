import numpy as np
import time

class SimulatedCloud:
    """Simulates cloud providers with dynamic resources."""
    
    def __init__(self, cloud_name):
        self.name = cloud_name
        self.reset_resources()
        
    def reset_resources(self):
        """Reset cloud resources to initial state."""
        # Different clouds have different characteristics
        if self.name == "AWS":
            self.total_cpu = 100
            self.total_memory = 512  # GB
            self.total_gpu = 16
            self.cost_per_cpu_hour = 0.048
            self.cost_per_memory_hour = 0.005
            self.cost_per_gpu_hour = 0.526
            self.performance_factor = 1.0  # Baseline performance
            self.region = "us-east-1"
            
        elif self.name == "Azure":
            self.total_cpu = 80
            self.total_memory = 384  # GB
            self.total_gpu = 12
            self.cost_per_cpu_hour = 0.044
            self.cost_per_memory_hour = 0.0048
            self.cost_per_gpu_hour = 0.498
            self.performance_factor = 0.95  # Slightly slower
            self.region = "east-us"
            
        elif self.name == "GCP":
            self.total_cpu = 90
            self.total_memory = 448  # GB
            self.total_gpu = 14
            self.cost_per_cpu_hour = 0.047
            self.cost_per_memory_hour = 0.0049
            self.cost_per_gpu_hour = 0.512
            self.performance_factor = 1.05  # Slightly faster
            self.region = "us-central1"
        
        # Current usage
        self.used_cpu = 0
        self.used_memory = 0
        self.used_gpu = 0
        self.running_jobs = []
        self.completed_jobs = []
        self.total_cost = 0
        self.total_execution_time = 0
        
    def can_allocate(self, cpu, memory, gpu=0):
        """Check if resources can be allocated."""
        return (self.used_cpu + cpu <= self.total_cpu and
                self.used_memory + memory <= self.total_memory and
                self.used_gpu + gpu <= self.total_gpu)
    
    def allocate_resources(self, job_id, cpu, memory, gpu=0):
        """Allocate resources for a job."""
        if self.can_allocate(cpu, memory, gpu):
            self.used_cpu += cpu
            self.used_memory += memory
            self.used_gpu += gpu
            
            job_record = {
                'job_id': job_id,
                'cpu': cpu,
                'memory': memory,
                'gpu': gpu,
                'start_time': time.time(),
                'estimated_duration': 0,
                'actual_duration': 0,
                'cost': 0
            }
            self.running_jobs.append(job_record)
            return True
        return False
    
    def release_resources(self, job_id):
        """Release resources after job completion."""
        for i, job in enumerate(self.running_jobs):
            if job['job_id'] == job_id:
                self.used_cpu -= job['cpu']
                self.used_memory -= job['memory']
                self.used_gpu -= job['gpu']
                
                # Calculate actual duration and cost
                actual_duration = time.time() - job['start_time']
                job['actual_duration'] = actual_duration
                
                # Calculate cost
                hours = actual_duration / 3600
                cpu_cost = job['cpu'] * self.cost_per_cpu_hour * hours
                memory_cost = job['memory'] * self.cost_per_memory_hour * hours
                gpu_cost = job['gpu'] * self.cost_per_gpu_hour * hours
                job['cost'] = cpu_cost + memory_cost + gpu_cost
                
                self.total_cost += job['cost']
                self.total_execution_time += actual_duration
                
                # Move to completed jobs
                completed_job = self.running_jobs.pop(i)
                self.completed_jobs.append(completed_job)
                return completed_job
        return None
    
    def get_utilization(self):
        """Get current resource utilization."""
        return {
            'cpu_util': round(self.used_cpu / self.total_cpu * 100, 2),
            'memory_util': round(self.used_memory / self.total_memory * 100, 2),
            'gpu_util': round(self.used_gpu / self.total_gpu * 100, 2) if self.total_gpu > 0 else 0
        }
    
    def get_status(self):
        """Get current cloud status."""
        util = self.get_utilization()
        return {
            'name': self.name,
            'available_cpu': round(self.total_cpu - self.used_cpu, 2),
            'available_memory': round(self.total_memory - self.used_memory, 2),
            'available_gpu': round(self.total_gpu - self.used_gpu, 2),
            'cpu_utilization': util['cpu_util'],
            'memory_utilization': util['memory_util'],
            'gpu_utilization': util['gpu_util'],
            'running_jobs': len(self.running_jobs),
            'completed_jobs': len(self.completed_jobs),
            'total_cost': round(self.total_cost, 2),
            'performance_factor': self.performance_factor,
            'cost_per_cpu': self.cost_per_cpu_hour
        }