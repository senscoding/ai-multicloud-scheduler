import random
import numpy as np
import time

class BaselineSchedulers:
    """Implements traditional scheduling algorithms that collect jobs from queue."""
    
    def __init__(self, cloud_manager, job_queue):
        self.cloud_manager = cloud_manager
        self.job_queue = job_queue
    
    def fcfs_schedule(self, scheduler_name="FCFS"):
        """First-Come-First-Served scheduling from queue."""
        # Get all pending jobs from queue
        pending_jobs = self.job_queue.get_jobs_for_scheduler(scheduler_name)
        scheduled_jobs = []
        
        for job in pending_jobs:
            # Simple round-robin cloud assignment
            clouds = list(self.cloud_manager.get_all_clouds().keys())
            cloud_idx = len(scheduled_jobs) % len(clouds)
            selected_cloud = clouds[cloud_idx]
            
            # Execute the job
            result = self.cloud_manager.execute_job(job, selected_cloud)
            
            # Update job in queue
            if result['success']:
                status = 'completed'
            else:
                status = 'failed'
            
            self.job_queue.update_job_status(
                job['job_id'], 
                status, 
                scheduler_name, 
                result
            )
            
            # Create result record
            result_record = job.copy()
            result_record.update({
                'selected_cloud': selected_cloud,
                'scheduler': scheduler_name,
                'scheduling_time': time.time(),
                'status': status,
                'actual_duration': result.get('duration'),
                'execution_cost': result.get('cost'),
                'assigned_cloud': selected_cloud if result['success'] else None
            })
            
            scheduled_jobs.append(result_record)
        
        return scheduled_jobs
    
    def round_robin_schedule(self, scheduler_name="RoundRobin"):
        """Round Robin scheduling from queue."""
        pending_jobs = self.job_queue.get_jobs_for_scheduler(scheduler_name)
        scheduled_jobs = []
        clouds = list(self.cloud_manager.get_all_clouds().keys())
        
        for i, job in enumerate(pending_jobs):
            # Round robin through clouds
            cloud_idx = i % len(clouds)
            selected_cloud = clouds[cloud_idx]
            
            # Execute the job
            result = self.cloud_manager.execute_job(job, selected_cloud)
            
            # Update job in queue
            if result['success']:
                status = 'completed'
            else:
                status = 'failed'
            
            self.job_queue.update_job_status(
                job['job_id'], 
                status, 
                scheduler_name, 
                result
            )
            
            # Create result record
            result_record = job.copy()
            result_record.update({
                'selected_cloud': selected_cloud,
                'scheduler': scheduler_name,
                'scheduling_time': time.time(),
                'status': status,
                'actual_duration': result.get('duration'),
                'execution_cost': result.get('cost'),
                'assigned_cloud': selected_cloud if result['success'] else None
            })
            
            scheduled_jobs.append(result_record)
        
        return scheduled_jobs
    
    def min_min_schedule(self, scheduler_name="MinMin"):
        """Min-Min scheduling from queue."""
        pending_jobs = self.job_queue.get_jobs_for_scheduler(scheduler_name)
        scheduled_jobs = []
        clouds = self.cloud_manager.get_all_clouds()
        cloud_names = list(clouds.keys())
        
        for job in pending_jobs:
            # Select cloud with minimum estimated completion time
            best_cloud = None
            best_time = float('inf')
            
            for cloud_name, cloud in clouds.items():
                est_time = job['duration'] / cloud.performance_factor
                if est_time < best_time:
                    best_time = est_time
                    best_cloud = cloud_name
            
            selected_cloud = best_cloud or cloud_names[0]
            
            # Execute the job
            result = self.cloud_manager.execute_job(job, selected_cloud)
            
            # Update job in queue
            if result['success']:
                status = 'completed'
            else:
                status = 'failed'
            
            self.job_queue.update_job_status(
                job['job_id'], 
                status, 
                scheduler_name, 
                result
            )
            
            # Create result record
            result_record = job.copy()
            result_record.update({
                'selected_cloud': selected_cloud,
                'scheduler': scheduler_name,
                'scheduling_time': time.time(),
                'status': status,
                'actual_duration': result.get('duration'),
                'execution_cost': result.get('cost'),
                'assigned_cloud': selected_cloud if result['success'] else None
            })
            
            scheduled_jobs.append(result_record)
        
        return scheduled_jobs
    
    def random_schedule(self, scheduler_name="Random"):
        """Random scheduling from queue."""
        pending_jobs = self.job_queue.get_jobs_for_scheduler(scheduler_name)
        scheduled_jobs = []
        clouds = list(self.cloud_manager.get_all_clouds().keys())
        
        for job in pending_jobs:
            selected_cloud = random.choice(clouds)
            
            # Execute the job
            result = self.cloud_manager.execute_job(job, selected_cloud)
            
            # Update job in queue
            if result['success']:
                status = 'completed'
            else:
                status = 'failed'
            
            self.job_queue.update_job_status(
                job['job_id'], 
                status, 
                scheduler_name, 
                result
            )
            
            # Create result record
            result_record = job.copy()
            result_record.update({
                'selected_cloud': selected_cloud,
                'scheduler': scheduler_name,
                'scheduling_time': time.time(),
                'status': status,
                'actual_duration': result.get('duration'),
                'execution_cost': result.get('cost'),
                'assigned_cloud': selected_cloud if result['success'] else None
            })
            
            scheduled_jobs.append(result_record)
        
        return scheduled_jobs
    
    def deadline_based_schedule(self, scheduler_name="Deadline"):
        """Earliest Deadline First scheduling from queue."""
        # Get all pending jobs
        pending_jobs = self.job_queue.get_jobs_for_scheduler(scheduler_name)
        
        # Sort by deadline
        pending_jobs.sort(key=lambda x: x.get('deadline', float('inf')))
        
        scheduled_jobs = []
        clouds = list(self.cloud_manager.get_all_clouds().keys())
        clouds_data = self.cloud_manager.get_all_clouds()
        
        for job in pending_jobs:
            # Select appropriate cloud based on deadline tightness
            deadline_tightness = job.get('deadline_tightness', 'moderate')
            
            if deadline_tightness == 'tight':
                # For tight deadlines, choose fastest cloud
                fastest_cloud = None
                fastest_speed = 0
                
                for cloud_name in clouds:
                    cloud = clouds_data[cloud_name]
                    if cloud.performance_factor > fastest_speed:
                        fastest_speed = cloud.performance_factor
                        fastest_cloud = cloud_name
                
                selected_cloud = fastest_cloud or clouds[0]
            else:
                # For normal deadlines, choose cheapest cloud
                selected_cloud = random.choice(clouds)  # Simplified
            
            # Execute the job
            result = self.cloud_manager.execute_job(job, selected_cloud)
            
            # Update job in queue
            if result['success']:
                status = 'completed'
            else:
                status = 'failed'
            
            self.job_queue.update_job_status(
                job['job_id'], 
                status, 
                scheduler_name, 
                result
            )
            
            # Create result record
            result_record = job.copy()
            result_record.update({
                'selected_cloud': selected_cloud,
                'scheduler': scheduler_name,
                'scheduling_time': time.time(),
                'status': status,
                'actual_duration': result.get('duration'),
                'execution_cost': result.get('cost'),
                'assigned_cloud': selected_cloud if result['success'] else None
            })
            
            scheduled_jobs.append(result_record)
        
        return scheduled_jobs
    
    def execute_all_baselines(self):
        """Execute all baseline schedulers with fresh cloud states."""
        results = {}
        
        schedulers = [
            ('FCFS', self.fcfs_schedule),
            ('RoundRobin', self.round_robin_schedule),
            ('MinMin', self.min_min_schedule),
            ('Random', self.random_schedule),
            ('Deadline', self.deadline_based_schedule)
        ]
        
        for scheduler_name, scheduler_func in schedulers:
            # Reset clouds for fair comparison
            self._reset_clouds_for_scheduler()
            
            # Execute scheduler (gets jobs from queue)
            scheduled_jobs = scheduler_func(scheduler_name)
            results[scheduler_name] = scheduled_jobs
        
        return results
    
    def _reset_clouds_for_scheduler(self):
        """Reset all clouds to initial state."""
        clouds = self.cloud_manager.get_all_clouds()
        for cloud in clouds.values():
            cloud.reset_resources()