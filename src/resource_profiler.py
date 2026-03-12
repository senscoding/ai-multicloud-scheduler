class ResourceProfiler:
    """Interface to simulated cloud environment."""
    
    def __init__(self, cloud_manager):
        self.cloud_manager = cloud_manager
    
    def get_available_resources(self):
        """Get available resources from all clouds."""
        clouds = self.cloud_manager.get_all_clouds()
        resources = {}
        
        for cloud_name, cloud in clouds.items():
            status = cloud.get_status()
            resources[cloud_name] = {
                'cpu': status['available_cpu'],
                'memory': status['available_memory'],
                'gpu': status['available_gpu'],
                'cost_per_cpu': status['cost_per_cpu'],
                'performance': status['performance_factor'],
                'current_util': {
                    'cpu': status['cpu_utilization'],
                    'memory': status['memory_utilization']
                }
            }
        
        return resources
    
    def get_cloud_performance_metrics(self):
        """Get performance metrics for all clouds."""
        clouds = self.cloud_manager.get_all_clouds()
        metrics = {}
        
        for cloud_name, cloud in clouds.items():
            status = cloud.get_status()
            metrics[cloud_name] = {
                'performance_score': status['performance_factor'] * 100,
                'cost_efficiency': 100 / (status['cost_per_cpu'] * 10),  # Higher is better
                'availability_score': 100 - status['cpu_utilization'],  # Lower util = higher availability
                'reliability_score': 95.0  # Simulated reliability
            }
        
        return metrics
    
    def find_suitable_clouds(self, job_requirements):
        """
        Find clouds that can accommodate job requirements.
        
        Args:
            job_requirements: Dict with cpu, memory, gpu requirements
            
        Returns:
            List of suitable cloud names
        """
        resources = self.get_available_resources()
        suitable_clouds = []
        
        for cloud_name, cloud_res in resources.items():
            if (cloud_res['cpu'] >= job_requirements.get('cpu', 0) and
                cloud_res['memory'] >= job_requirements.get('memory', 0) and
                cloud_res['gpu'] >= job_requirements.get('gpu', 0)):
                suitable_clouds.append(cloud_name)
        
        return suitable_clouds