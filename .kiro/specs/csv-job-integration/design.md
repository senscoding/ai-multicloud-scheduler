# Design Document

## Overview

The CSV Job Integration feature transforms the multi-cloud AI scheduler from using synthetic job generation to processing real job traces from the provided CSV file. This design maintains the existing system architecture while enhancing the JobLoader, WorkloadClassifier, and related components to handle authentic job data with proper field mapping, data validation, and error handling.

## Architecture

The system maintains its existing layered architecture with enhanced data processing capabilities:

```
CSV File (data/job_info_df.csv)
    ↓
Enhanced JobLoader (CSV parsing & validation)
    ↓
Enhanced WorkloadClassifier (Real data analysis)
    ↓
JobQueue (Unchanged interface)
    ↓
Schedulers (AI + Baselines - Enhanced with real data)
    ↓
MultiCloudManager (Unchanged)
    ↓
Results & Monitoring (Enhanced metrics)
```

## Components and Interfaces

### Enhanced JobLoader
- **Purpose**: Load and process real job data from CSV file
- **Key Methods**:
  - `load_jobs(num_jobs=None)`: Load specified number of real jobs from CSV
  - `_parse_csv_row(row)`: Convert CSV row to standardized job dictionary
  - `_estimate_memory(row)`: Derive memory requirements from job characteristics
  - `_calculate_deadline(row)`: Calculate realistic deadlines based on duration
  - `_estimate_budget(row)`: Estimate job budget from resource requirements
  - `_assign_priority(row)`: Assign priority based on job_type and characteristics
  - `_validate_job_data(job)`: Ensure job data integrity and completeness

### Enhanced WorkloadClassifier
- **Purpose**: Classify real jobs based on authentic characteristics
- **Key Methods**:
  - `classify_jobs(jobs)`: Analyze real job data for classification
  - `_classify_size(job)`: Determine job size from actual duration and resources
  - `_classify_intensity(job)`: Analyze CPU/GPU/memory intensity patterns
  - `_calculate_urgency(job)`: Derive urgency from job_type and organization
  - `_assess_complexity(job)`: Calculate complexity from real resource requirements

### CSV Data Mapping
- **job_name** → job_id (string identifier)
- **organization** → organization (for priority and classification)
- **gpu_model** → gpu_type (for resource matching)
- **cpu_request** → cpu_request (direct mapping)
- **gpu_request** → gpu_request (direct mapping)
- **worker_num** → worker_count (for distributed jobs)
- **submit_time** → submit_time (for scheduling order)
- **duration** → duration (actual execution time)
- **job_type** → job_type (HP/REG for priority classification)

## Data Models

### Real Job Object Structure
```python
{
    'job_id': str,              # From job_name in CSV
    'organization': str,        # Direct from CSV
    'gpu_model': str,          # Direct from CSV
    'cpu_request': float,      # Direct from CSV
    'gpu_request': float,      # Direct from CSV
    'worker_num': int,         # Direct from CSV
    'submit_time': int,        # Direct from CSV
    'duration': int,           # Direct from CSV (milliseconds)
    'job_type': str,           # Direct from CSV (HP/REG)
    
    # Derived fields
    'memory_request': float,   # Estimated from job characteristics
    'deadline': int,           # Calculated from submit_time + duration * slack
    'budget': float,           # Estimated from resource requirements
    'priority': int,           # Derived from job_type (1=high, 2=medium, 3=low)
    
    # Classification fields (added by WorkloadClassifier)
    'size': str,               # small/medium/large based on real duration
    'intensity': str,          # cpu-intensive/gpu-intensive/memory-intensive/balanced
    'urgency': float,          # 0.0-1.0 based on job_type and characteristics
    'complexity': float,       # Calculated from actual resource requirements
    'deadline_tightness': str  # tight/moderate/loose based on duration patterns
}
```

### CSV Field Validation Rules
- **job_name**: Must be non-empty string, used as unique identifier
- **cpu_request**: Must be positive float, defaults to 1.0 if invalid
- **gpu_request**: Must be non-negative float, defaults to 0.0 if invalid
- **duration**: Must be positive integer, defaults to 3600000 (1 hour) if invalid
- **job_type**: Must be string, defaults to 'REG' if empty
- **organization**: Must be string, defaults to 'unknown' if empty

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

Property 1: CSV field extraction completeness
*For any* valid CSV row with job data, parsing should extract all required fields (job_name, organization, gpu_model, cpu_request, gpu_request, worker_num, submit_time, duration, job_type) into the resulting job dictionary
**Validates: Requirements 1.2**

Property 2: Graceful error handling
*For any* malformed or invalid CSV data, the Job_Loader should handle the error without system failure and continue processing remaining valid data
**Validates: Requirements 1.3**

Property 3: Job count limiting accuracy
*For any* specified job count limit and available CSV data, the Job_Loader should return exactly the requested number of jobs when sufficient data exists, or all available jobs when fewer exist
**Validates: Requirements 1.4**

Property 4: Load feedback consistency
*For any* successful job loading operation, the system should provide feedback that accurately reflects the actual number of jobs loaded
**Validates: Requirements 1.5**

Property 5: Job dictionary format standardization
*For any* CSV row processed, the resulting job object should conform to the standardized dictionary format with all required fields present
**Validates: Requirements 2.1**

Property 6: Derived field completeness
*For any* job created from CSV data, all derived fields (memory_request, deadline, budget, priority) should be present and have valid non-null values
**Validates: Requirements 2.2**

Property 7: Data type validation
*For any* job object created, all required fields should have the correct data types (strings for IDs, floats for resources, integers for counts)
**Validates: Requirements 2.4**

Property 8: GPU mapping consistency
*For any* job with GPU requirements, the GPU model information should be properly mapped to numeric resource requests
**Validates: Requirements 2.5**

Property 9: Real data classification
*For any* job processed by the classifier, the classification results should be derived from actual job characteristics rather than synthetic patterns
**Validates: Requirements 3.1**

Property 10: Size classification accuracy
*For any* job classified for size, the size category should correlate with the actual duration and resource requirements from the CSV data
**Validates: Requirements 3.2**

Property 11: Intensity classification consistency
*For any* job classified for intensity, the intensity category should be based on actual CPU, memory, and GPU ratios from the job data
**Validates: Requirements 3.3**

Property 12: Urgency assignment correlation
*For any* job assigned an urgency level, the urgency should correlate with the actual job_type and organization information from the CSV
**Validates: Requirements 3.4**

Property 13: Complexity calculation authenticity
*For any* job with a calculated complexity score, the score should be derived from authentic resource and duration values from the CSV data
**Validates: Requirements 3.5**

Property 14: Scheduler compatibility preservation
*For any* set of real jobs, all existing baseline schedulers (FCFS, Round Robin, Min-Min, Random, Deadline) should be able to process them without errors
**Validates: Requirements 4.1**

Property 15: AI scheduling real data usage
*For any* job processed by the AI scheduler, the cloud selection and resource allocation decisions should be based on real job characteristics from the CSV
**Validates: Requirements 4.2**

Property 16: Scheduler input consistency
*For any* performance comparison, all schedulers should process identical sets of real jobs to ensure fair evaluation
**Validates: Requirements 4.3**

Property 17: Authentic metrics display
*For any* scheduling results displayed, the metrics should be based on actual job execution data rather than synthetic estimates
**Validates: Requirements 4.4**

Property 18: Real resource monitoring
*For any* performance monitoring, resource utilization and cost tracking should be based on authentic job requirements from the CSV
**Validates: Requirements 4.5**

Property 19: System reset completeness
*For any* system reset operation, all real job data should be properly cleared and fresh data should be reloaded from the CSV file
**Validates: Requirements 5.4**

Property 20: Error message clarity
*For any* error during CSV processing, the system should provide clear error messages and appropriate fallback options
**Validates: Requirements 5.5**

## Error Handling

### CSV File Access Errors
- **File Not Found**: Provide clear error message and offer to create sample data
- **Permission Denied**: Display permission error and suggest file location alternatives
- **Corrupted File**: Attempt partial recovery and report which rows were skipped

### Data Validation Errors
- **Missing Required Fields**: Use default values and log warnings
- **Invalid Data Types**: Convert when possible, use defaults for invalid values
- **Out of Range Values**: Clamp to valid ranges and log adjustments

### Memory and Performance Errors
- **Large File Handling**: Implement streaming for files larger than available memory
- **Processing Timeouts**: Provide progress indicators and allow cancellation
- **Resource Exhaustion**: Implement graceful degradation with reduced functionality

## Testing Strategy

### Unit Testing Approach
- Test CSV parsing with various file formats and edge cases
- Validate data type conversions and default value assignments
- Verify error handling for malformed data
- Test job classification algorithms with real data samples
- Validate scheduler compatibility with real job objects

### Property-Based Testing Approach
- Generate random CSV data to test parsing robustness
- Test job count limiting with various dataset sizes
- Verify field derivation algorithms across different job types
- Test scheduler consistency with identical job sets
- Validate error handling with malformed input data

The testing strategy will use **pytest** for unit tests and **Hypothesis** for property-based testing, with a minimum of 100 iterations per property test to ensure thorough coverage of the input space.