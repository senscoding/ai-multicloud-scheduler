import pandas as pd
import numpy as np

class Evaluator:
    """Evaluates and compares scheduler performance."""
    
    def __init__(self, monitor):
        self.monitor = monitor
    
    def generate_comparison_report(self, scheduler_results):
        """Generate comprehensive comparison report."""
        comparison = self.monitor.get_scheduler_comparison(scheduler_results)
        
        if not comparison:
            return None
        
        # Create DataFrame for analysis
        records = []
        for scheduler, metrics in comparison.items():
            record = {
                'Scheduler': scheduler,
                'Jobs Completed': metrics['jobs_completed'],
                'Total Cost ($)': metrics['total_cost'],
                'Avg Duration (s)': metrics['avg_duration'],
                'Avg Cost ($)': metrics['avg_cost'],
                'Success Rate (%)': metrics['success_rate']
            }
            records.append(record)
        
        df = pd.DataFrame(records)
        
        # Calculate improvement percentages (AI vs baselines)
        ai_metrics = comparison.get('AI', {})
        report = {
            'comparison_table': df.to_dict('records'),
            'ai_metrics': ai_metrics,
            'improvements': {}
        }
        
        # Calculate AI improvement over each baseline
        if ai_metrics:
            for baseline, baseline_metrics in comparison.items():
                if baseline != 'AI' and baseline_metrics['jobs_completed'] > 0:
                    # Cost improvement (lower is better)
                    if baseline_metrics['avg_cost'] > 0:
                        cost_improvement = ((baseline_metrics['avg_cost'] - ai_metrics['avg_cost']) / 
                                           baseline_metrics['avg_cost'] * 100)
                    else:
                        cost_improvement = 0
                    
                    # Duration improvement (lower is better)
                    if baseline_metrics['avg_duration'] > 0:
                        duration_improvement = ((baseline_metrics['avg_duration'] - ai_metrics['avg_duration']) / 
                                                baseline_metrics['avg_duration'] * 100)
                    else:
                        duration_improvement = 0
                    
                    # Success rate improvement (higher is better)
                    success_improvement = ai_metrics['success_rate'] - baseline_metrics['success_rate']
                    
                    report['improvements'][baseline] = {
                        'cost_improvement': round(cost_improvement, 2),
                        'duration_improvement': round(duration_improvement, 2),
                        'success_improvement': round(success_improvement, 2)
                    }
        
        # Overall AI advantage score
        if report['improvements']:
            avg_cost_improvement = np.mean([v['cost_improvement'] for v in report['improvements'].values()])
            avg_duration_improvement = np.mean([v['duration_improvement'] for v in report['improvements'].values()])
            
            report['overall_ai_advantage'] = {
                'avg_cost_reduction': round(avg_cost_improvement, 2),
                'avg_time_reduction': round(avg_duration_improvement, 2),
                'total_improvement_score': round((avg_cost_improvement + avg_duration_improvement) / 2, 2)
            }
        
        return report
    
    def generate_percentage_output(self, report):
        """Generate percentage-based summary output."""
        if not report or 'improvements' not in report:
            return "No comparison data available."
        
        output = []
        output.append("📊 **AI Scheduler Performance Summary**\n")
        output.append("="*50)
        
        # Overall advantage
        if 'overall_ai_advantage' in report:
            advantage = report['overall_ai_advantage']
            output.append(f"\n✅ **Overall AI Advantage:**")
            output.append(f"   • Average Cost Reduction: {advantage['avg_cost_reduction']}%")
            output.append(f"   • Average Time Reduction: {advantage['avg_time_reduction']}%")
            output.append(f"   • Total Improvement Score: {advantage['total_improvement_score']}%")
        
        # Individual comparisons
        output.append(f"\n🔍 **Comparison with Baseline Schedulers:**")
        
        for baseline, improvements in report['improvements'].items():
            output.append(f"\n**vs {baseline}:**")
            output.append(f"   • Cost Improvement: {improvements['cost_improvement']}%")
            output.append(f"   • Time Improvement: {improvements['duration_improvement']}%")
            output.append(f"   • Success Rate Change: {improvements['success_improvement']:+}%")
        
        # AI-specific metrics
        if 'ai_metrics' in report:
            ai_metrics = report['ai_metrics']
            output.append(f"\n🎯 **AI Scheduler Performance:**")
            output.append(f"   • Jobs Completed: {ai_metrics['jobs_completed']}")
            output.append(f"   • Average Cost: ${ai_metrics['avg_cost']}")
            output.append(f"   • Average Duration: {ai_metrics['avg_duration']}s")
            output.append(f"   • Success Rate: {ai_metrics['success_rate']}%")
        
        return "\n".join(output)
    
    def generate_graph_data(self, report):
        """Generate data for visualization graphs."""
        if not report or 'comparison_table' not in report:
            return None
        
        df = pd.DataFrame(report['comparison_table'])
        
        # Prepare data for different chart types
        graph_data = {
            'bar_chart': {
                'schedulers': df['Scheduler'].tolist(),
                'avg_costs': df['Avg Cost ($)'].tolist(),
                'avg_durations': df['Avg Duration (s)'].tolist(),
                'success_rates': df['Success Rate (%)'].tolist()
            },
            'improvement_chart': {}
        }
        
        # Improvement data
        if 'improvements' in report:
            improvements = report['improvements']
            graph_data['improvement_chart'] = {
                'baselines': list(improvements.keys()),
                'cost_improvements': [v['cost_improvement'] for v in improvements.values()],
                'time_improvements': [v['duration_improvement'] for v in improvements.values()]
            }
        
        # Cloud distribution for AI scheduler
        if 'ai_metrics' in report and 'cloud_distribution' in report['ai_metrics']:
            cloud_dist = report['ai_metrics']['cloud_distribution']
            graph_data['cloud_distribution'] = {
                'clouds': list(cloud_dist.keys()),
                'job_counts': list(cloud_dist.values())
            }
        
        return graph_data