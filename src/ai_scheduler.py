import numpy as np
import time
import random
import pickle
import os

class AIScheduler:
    """RL-based scheduler using Q-Learning for intelligent job scheduling."""
    
    def __init__(self, resource_profiler, job_queue):
        self.resource_profiler = resource_profiler
        self.job_queue = job_queue
        
        # RL Parameters
        self.q_table = {}
        self.learning_rate = 0.1
        self.discount_factor = 0.9
        self.epsilon = 0.2  # Exploration rate
        self.epsilon_decay = 0.995
        self.min_epsilon = 0.01
        
        # Actions (cloud choices)
        self.actions = ['AWS', 'Azure', 'GCP']
        
        # Performance tracking
        self.episode_rewards = []
        self.total_jobs_processed = 0
        
        # Load existing Q-table if available
        self._load_q_table()
        
    def schedule_jobs(self, scheduler_name="AI"):
        """
        Schedule jobs using RL Q-Learning algorithm.
        
        Returns:
            List of scheduled jobs with results
        """
        # Get pending jobs from queue
        pending_jobs = self.job_queue.get_jobs_for_scheduler(scheduler_name)
        scheduled_jobs = []
        episode_reward = 0
        
        for job in pending_jobs:
            # Get current state
            state = self._get_state(job)
            
            # Choose action using epsilon-greedy policy
            action = self._choose_action(state)
            
            # Schedule job with chosen action
            scheduled_job = self._schedule_job_with_action(job, action, scheduler_name)
            
            # Execute the job
            result = self._execute_scheduled_job(scheduled_job, scheduler_name)
            
            # Calculate reward based on execution result
            reward = self._calculate_reward(job, result)
            episode_reward += reward
            
            # Get next state (for learning)
            next_state = self._get_next_state()
            
            # Update Q-table with RL learning
            self._update_q_value(state, action, reward, next_state)
            
            # Update job with execution results
            scheduled_job.update(result)
            
            # Update job in queue
            self.job_queue.update_job_status(
                job['job_id'], 
                result['status'], 
                scheduler_name, 
                result
            )
            
            scheduled_jobs.append(scheduled_job)
            self.total_jobs_processed += 1
        
        # Track episode performance
        self.episode_rewards.append(episode_reward)
        
        # Decay exploration rate
        self.epsilon = max(self.min_epsilon, self.epsilon * self.epsilon_decay)
        
        # Save Q-table periodically
        if self.total_jobs_processed % 100 == 0:
            self._save_q_table()
        
        return scheduled_jobs
    
    def _get_state(self, job):
        """
        Get current state representation for RL.
        
        Returns:
            Tuple representing the current state
        """
        # Get cloud resource status
        cloud_resources = self.resource_profiler.get_available_resources()
        
        # Job characteristics
        job_size = job.get('size', 'medium')
        job_intensity = job.get('intensity', 'balanced')
        job_urgency = 'high' if job.get('urgency', 0.5) > 0.7 else 'medium' if job.get('urgency', 0.5) > 0.4 else 'low'
        job_type = job.get('job_type', 'REG')
        
        # Cloud load levels (simplified)
        aws_load = 'high' if cloud_resources.get('AWS', {}).get('cpu', 100) < 30 else 'medium' if cloud_resources.get('AWS', {}).get('cpu', 100) < 60 else 'low'
        azure_load = 'high' if cloud_resources.get('Azure', {}).get('cpu', 80) < 24 else 'medium' if cloud_resources.get('Azure', {}).get('cpu', 80) < 48 else 'low'
        gcp_load = 'high' if cloud_resources.get('GCP', {}).get('cpu', 90) < 27 else 'medium' if cloud_resources.get('GCP', {}).get('cpu', 90) < 54 else 'low'
        
        return (job_size, job_intensity, job_urgency, job_type, aws_load, azure_load, gcp_load)
    
    def _choose_action(self, state):
        """
        Choose action using epsilon-greedy policy.
        
        Returns:
            Selected cloud name (action)
        """
        if random.random() < self.epsilon:
            # Exploration: random action
            return random.choice(self.actions)
        else:
            # Exploitation: best known action
            return self._get_best_action(state)
    
    def _get_best_action(self, state):
        """
        Get the best action for given state based on Q-values.
        
        Returns:
            Best action (cloud name)
        """
        q_values = []
        for action in self.actions:
            q_value = self.q_table.get((state, action), 0.0)
            q_values.append(q_value)
        
        # Return action with highest Q-value
        best_action_idx = np.argmax(q_values)
        return self.actions[best_action_idx]
    
    def _schedule_job_with_action(self, job, action, scheduler_name):
        """
        Schedule job with specific action (cloud choice).
        
        Returns:
            Scheduled job dictionary
        """
        # Create scheduled job record
        scheduled_job = job.copy()
        scheduled_job.update({
            'selected_cloud': action,
            'scheduler': scheduler_name,
            'scheduling_time': time.time(),
            'rl_action': action,
            'rl_epsilon': self.epsilon,
            'status': 'scheduled'
        })
        
        return scheduled_job
    
    def _calculate_reward(self, job, execution_result):
        """
        Calculate reward for RL learning based on execution result.
        
        Returns:
            Reward value (higher is better)
        """
        if not execution_result.get('success', False):
            return -10  # Heavy penalty for failed jobs
        
        # Base reward for successful execution
        reward = 10
        
        # Cost efficiency reward (lower cost = higher reward)
        cost = execution_result.get('cost', 1.0)
        budget = job.get('budget', 10.0)
        if cost <= budget:
            cost_efficiency = (budget - cost) / budget
            reward += cost_efficiency * 5  # Up to 5 bonus points
        else:
            reward -= 3  # Penalty for exceeding budget
        
        # Execution time reward (faster = better)
        actual_duration = execution_result.get('duration', job.get('duration', 3600))
        expected_duration = job.get('duration', 3600)
        if actual_duration <= expected_duration:
            time_efficiency = (expected_duration - actual_duration) / expected_duration
            reward += time_efficiency * 3  # Up to 3 bonus points
        else:
            reward -= 2  # Penalty for taking longer than expected
        
        # Priority job bonus
        if job.get('job_type') == 'HP':
            reward += 2  # Bonus for handling high priority jobs well
        
        # GPU job handling bonus
        if job.get('gpu_request', 0) > 0 and execution_result.get('success'):
            reward += 1  # Bonus for successfully handling GPU jobs
        
        return reward
    
    def _get_next_state(self):
        """
        Get next state (simplified - current system state).
        
        Returns:
            Next state tuple
        """
        # For simplicity, return a generic next state
        # In a more complex implementation, this would be the actual next system state
        return ('next_state',)
    
    def _update_q_value(self, state, action, reward, next_state):
        """
        Update Q-value using Q-learning algorithm.
        """
        # Get current Q-value
        current_q = self.q_table.get((state, action), 0.0)
        
        # Get maximum Q-value for next state
        next_q_values = []
        for next_action in self.actions:
            next_q = self.q_table.get((next_state, next_action), 0.0)
            next_q_values.append(next_q)
        
        max_next_q = max(next_q_values) if next_q_values else 0.0
        
        # Q-learning update rule
        new_q = current_q + self.learning_rate * (
            reward + self.discount_factor * max_next_q - current_q
        )
        
        # Update Q-table
        self.q_table[(state, action)] = new_q
    
    def _execute_scheduled_job(self, scheduled_job, scheduler_name):
        """Execute a scheduled job with realistic simulation."""
        selected_cloud = scheduled_job['selected_cloud']
        
        # Get cloud-specific performance factors
        cloud_factors = {
            'AWS': {'performance': 1.0, 'cost_multiplier': 1.0, 'reliability': 0.95},
            'Azure': {'performance': 0.95, 'cost_multiplier': 0.92, 'reliability': 0.93},
            'GCP': {'performance': 1.05, 'cost_multiplier': 0.98, 'reliability': 0.96}
        }
        
        cloud_factor = cloud_factors.get(selected_cloud, cloud_factors['AWS'])
        
        # Calculate execution metrics
        base_duration = scheduled_job.get('duration', 3600000) / 1000  # Convert to seconds
        actual_duration = base_duration / cloud_factor['performance']
        
        # Add some randomness
        actual_duration *= np.random.uniform(0.9, 1.1)
        
        # Calculate cost
        cost = self._estimate_cost(scheduled_job, selected_cloud, {}) * cloud_factor['cost_multiplier']
        
        # Determine success based on cloud reliability and job characteristics
        success_probability = cloud_factor['reliability']
        
        # Adjust success rate based on job complexity
        complexity = scheduled_job.get('complexity', 1.0)
        if complexity > 3.0:
            success_probability *= 0.9  # Complex jobs more likely to fail
        
        success = np.random.random() < success_probability
        
        result = {
            'success': success,
            'job_id': scheduled_job['job_id'],
            'cloud': selected_cloud,
            'duration': actual_duration,
            'cost': cost if success else 0,
            'completion_time': time.time(),
            'status': 'completed' if success else 'failed'
        }
        
        return result
    
    def _estimate_cost(self, job, cloud_name, cloud_resources):
        """Estimate execution cost based on cloud pricing."""
        duration_hours = job.get('duration', 3600000) / 3600000  # Convert to hours
        
        # Cloud-specific pricing
        pricing = {
            'AWS': {'cpu': 0.048, 'memory': 0.005, 'gpu': 0.526},
            'Azure': {'cpu': 0.044, 'memory': 0.0048, 'gpu': 0.498},
            'GCP': {'cpu': 0.047, 'memory': 0.0049, 'gpu': 0.512}
        }
        
        rates = pricing.get(cloud_name, pricing['AWS'])
        
        cpu_cost = job.get('cpu_request', 1) * rates['cpu'] * duration_hours
        memory_cost = job.get('memory_request', 2) * rates['memory'] * duration_hours
        gpu_cost = job.get('gpu_request', 0) * rates['gpu'] * duration_hours
        
        return cpu_cost + memory_cost + gpu_cost
    
    def _save_q_table(self):
        """Save Q-table to disk for persistence."""
        try:
            os.makedirs('rl_models', exist_ok=True)
            with open('rl_models/q_table.pkl', 'wb') as f:
                pickle.dump({
                    'q_table': self.q_table,
                    'epsilon': self.epsilon,
                    'total_jobs': self.total_jobs_processed
                }, f)
        except Exception as e:
            print(f"Warning: Could not save Q-table: {e}")
    
    def _load_q_table(self):
        """Load Q-table from disk if available."""
        try:
            if os.path.exists('rl_models/q_table.pkl'):
                with open('rl_models/q_table.pkl', 'rb') as f:
                    data = pickle.load(f)
                    self.q_table = data.get('q_table', {})
                    self.epsilon = data.get('epsilon', self.epsilon)
                    self.total_jobs_processed = data.get('total_jobs', 0)
                    print(f"Loaded Q-table with {len(self.q_table)} entries, processed {self.total_jobs_processed} jobs")
        except Exception as e:
            print(f"Warning: Could not load Q-table: {e}")
    
    def get_rl_stats(self):
        """Get RL learning statistics."""
        return {
            'q_table_size': len(self.q_table),
            'epsilon': self.epsilon,
            'total_jobs_processed': self.total_jobs_processed,
            'avg_recent_reward': np.mean(self.episode_rewards[-10:]) if self.episode_rewards else 0,
            'learning_rate': self.learning_rate,
            'discount_factor': self.discount_factor
        }