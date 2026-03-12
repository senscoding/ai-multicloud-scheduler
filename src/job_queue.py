import heapq
from collections import deque
import time
from typing import Dict, List, Optional

class JobQueue:
    """Manages job queue with multiple priority schemes and scheduler interfaces."""
    
    def __init__(self):
        self.queues = {
            'pending': deque(),      # Jobs waiting to be scheduled
            'scheduled': {},         # Jobs scheduled by each scheduler
            'completed': {},         # Jobs completed by each scheduler
            'failed': {}             # Jobs failed by each scheduler
        }
        self.jobs = {}               # All jobs by ID
        self.scheduler_jobs = {}     # Jobs assigned to each scheduler
        self.next_job_id = 1
        
    def add_classified_jobs(self, classified_jobs: List[Dict]):
        """Add classified jobs to the pending queue."""
        for job in classified_jobs:
            job_id = f"job_{self.next_job_id}"
            self.next_job_id += 1
            
            # Create job record
            job_record = job.copy()
            job_record['job_id'] = job_id
            job_record['queue_time'] = time.time()
            job_record['status'] = 'pending'
            job_record['queue_position'] = len(self.queues['pending'])
            
            # Store in jobs dict
            self.jobs[job_id] = job_record
            
            # Add to pending queue
            self.queues['pending'].append(job_id)
        
        print(f"✅ Added {len(classified_jobs)} jobs to pending queue")
    
    def get_jobs_for_scheduler(self, scheduler_name: str, count: Optional[int] = None) -> List[Dict]:
        """
        Get jobs from pending queue for a specific scheduler.
        
        Args:
            scheduler_name: Name of the scheduler
            count: Number of jobs to retrieve (None for all)
            
        Returns:
            List of job dictionaries
        """
        if scheduler_name not in self.scheduler_jobs:
            self.scheduler_jobs[scheduler_name] = []
            self.queues['scheduled'][scheduler_name] = []
            self.queues['completed'][scheduler_name] = []
            self.queues['failed'][scheduler_name] = []
        
        jobs_to_schedule = []
        jobs_retrieved = 0
        
        # Calculate how many jobs to get
        if count is None:
            count = len(self.queues['pending'])
        
        # Get jobs from pending queue
        while self.queues['pending'] and jobs_retrieved < count:
            job_id = self.queues['pending'].popleft()
            job = self.jobs[job_id].copy()
            
            # Mark as scheduled by this scheduler
            job['scheduled_by'] = scheduler_name
            job['scheduled_time'] = time.time()
            job['status'] = 'scheduled'
            
            # Store in scheduler's job list
            self.scheduler_jobs[scheduler_name].append(job_id)
            self.queues['scheduled'][scheduler_name].append(job_id)
            
            # Update job record
            self.jobs[job_id].update(job)
            
            jobs_to_schedule.append(job)
            jobs_retrieved += 1
        
        print(f"📋 Scheduler '{scheduler_name}' retrieved {len(jobs_to_schedule)} jobs from queue")
        return jobs_to_schedule
    
    def update_job_status(self, job_id: str, status: str, scheduler_name: str, 
                         execution_result: Optional[Dict] = None):
        """
        Update job status after execution.
        
        Args:
            job_id: Job ID
            status: New status ('completed', 'failed', 'running')
            scheduler_name: Name of the scheduler
            execution_result: Execution results dictionary
        """
        if job_id in self.jobs:
            job = self.jobs[job_id]
            job['status'] = status
            job['completion_time'] = time.time() if status in ['completed', 'failed'] else None
            
            if execution_result:
                job.update({
                    'actual_duration': execution_result.get('duration'),
                    'execution_cost': execution_result.get('cost'),
                    'assigned_cloud': execution_result.get('cloud'),
                    'success': execution_result.get('success', False)
                })
            
            # Move to appropriate queue
            if scheduler_name in self.queues['scheduled'] and job_id in self.queues['scheduled'][scheduler_name]:
                self.queues['scheduled'][scheduler_name].remove(job_id)
                
                if status == 'completed':
                    self.queues['completed'][scheduler_name].append(job_id)
                elif status == 'failed':
                    self.queues['failed'][scheduler_name].append(job_id)
    
    def get_queue_stats(self) -> Dict:
        """Get statistics about queued jobs."""
        stats = {
            'total_jobs': len(self.jobs),
            'pending_jobs': len(self.queues['pending']),
            'scheduled_jobs': sum(len(q) for q in self.queues['scheduled'].values()),
            'completed_jobs': sum(len(q) for q in self.queues['completed'].values()),
            'failed_jobs': sum(len(q) for q in self.queues['failed'].values()),
            'scheduler_stats': {}
        }
        
        # Stats per scheduler
        for scheduler_name in self.scheduler_jobs:
            stats['scheduler_stats'][scheduler_name] = {
                'total': len(self.scheduler_jobs.get(scheduler_name, [])),
                'scheduled': len(self.queues['scheduled'].get(scheduler_name, [])),
                'completed': len(self.queues['completed'].get(scheduler_name, [])),
                'failed': len(self.queues['failed'].get(scheduler_name, []))
            }
        
        return stats
    
    def get_jobs_by_status(self, status: str, scheduler_name: Optional[str] = None) -> List[Dict]:
        """Get jobs by status and optionally by scheduler."""
        jobs_list = []
        
        if status == 'pending':
            for job_id in self.queues['pending']:
                jobs_list.append(self.jobs[job_id])
        elif scheduler_name:
            if status == 'scheduled':
                queue = self.queues['scheduled'].get(scheduler_name, [])
            elif status == 'completed':
                queue = self.queues['completed'].get(scheduler_name, [])
            elif status == 'failed':
                queue = self.queues['failed'].get(scheduler_name, [])
            else:
                return []
            
            for job_id in queue:
                jobs_list.append(self.jobs[job_id])
        
        return jobs_list
    
    def clear_queue(self):
        """Clear all jobs from queue."""
        self.queues = {
            'pending': deque(),
            'scheduled': {},
            'completed': {},
            'failed': {}
        }
        self.jobs.clear()
        self.scheduler_jobs.clear()
        self.next_job_id = 1
    
    def get_all_jobs(self) -> List[Dict]:
        """Get all jobs in the system."""
        return list(self.jobs.values())