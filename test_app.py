#!/usr/bin/env python3
"""
Test script to verify the Multi-Cloud AI Scheduler application works correctly.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_job_loader():
    """Test the JobLoader functionality."""
    print("🧪 Testing JobLoader...")
    
    from job_loader import JobLoader
    
    # Test CSV loading
    loader = JobLoader("data/job_info_df.csv")
    total_jobs = loader.get_job_count()
    print(f"✅ Total jobs in CSV: {total_jobs}")
    
    # Test loading a small sample
    jobs = loader.load_jobs(10)
    print(f"✅ Successfully loaded {len(jobs)} sample jobs")
    
    if jobs:
        sample_job = jobs[0]
        print(f"✅ Sample job fields: {list(sample_job.keys())}")
    
    return True

def test_workload_classifier():
    """Test the WorkloadClassifier functionality."""
    print("\n🧪 Testing WorkloadClassifier...")
    
    from job_loader import JobLoader
    from workload_classifier import WorkloadClassifier
    
    # Load some jobs
    loader = JobLoader("data/job_info_df.csv")
    jobs = loader.load_jobs(5)
    
    # Classify them
    classifier = WorkloadClassifier()
    classified_jobs = classifier.classify_jobs(jobs)
    
    print(f"✅ Successfully classified {len(classified_jobs)} jobs")
    
    if classified_jobs:
        sample_classified = classified_jobs[0]
        classification_fields = ['size', 'intensity', 'urgency', 'complexity']
        for field in classification_fields:
            if field in sample_classified:
                print(f"✅ Classification field '{field}': {sample_classified[field]}")
    
    return True

def test_job_queue():
    """Test the JobQueue functionality."""
    print("\n🧪 Testing JobQueue...")
    
    from job_loader import JobLoader
    from workload_classifier import WorkloadClassifier
    from job_queue import JobQueue
    
    # Load and classify jobs
    loader = JobLoader("data/job_info_df.csv")
    jobs = loader.load_jobs(3)
    
    classifier = WorkloadClassifier()
    classified_jobs = classifier.classify_jobs(jobs)
    
    # Test queue operations
    queue = JobQueue()
    queue.add_classified_jobs(classified_jobs)
    
    stats = queue.get_queue_stats()
    print(f"✅ Queue stats: {stats}")
    
    # Test getting jobs for scheduler
    scheduler_jobs = queue.get_jobs_for_scheduler("AI", 2)
    print(f"✅ Retrieved {len(scheduler_jobs)} jobs for AI scheduler")
    
    return True

def main():
    """Run all tests."""
    print("🚀 Starting Multi-Cloud AI Scheduler Tests")
    print("=" * 50)
    
    try:
        # Test core components
        test_job_loader()
        test_workload_classifier()
        test_job_queue()
        
        print("\n" + "=" * 50)
        print("✅ All tests passed! The application is ready to run.")
        print("\n🎯 To start the Streamlit app, run:")
        print("   streamlit run streamlit_app.py")
        print("\n📊 Features available:")
        print("   • Load up to 5000 real jobs from CSV")
        print("   • Beautiful glassmorphism UI design")
        print("   • Real-time job queue table")
        print("   • Performance comparison charts")
        print("   • AI improvement analysis")
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    main()