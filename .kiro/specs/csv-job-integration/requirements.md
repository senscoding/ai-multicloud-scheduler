# Requirements Document

## Introduction

This feature modifies the existing multi-cloud AI scheduler system to use real job data from the CSV file (`data/job_info_df.csv`) instead of generating synthetic jobs. The system should extract, process, and schedule actual job traces while maintaining all existing functionality and performance characteristics.

## Glossary

- **Job_Loader**: Component responsible for loading job data from CSV files
- **Real_Jobs**: Actual job data extracted from the CSV file with authentic resource requirements and characteristics
- **CSV_Parser**: Module that reads and processes the job information CSV file
- **Job_Classifier**: Component that analyzes and categorizes loaded jobs based on their characteristics
- **Scheduler_System**: The complete multi-cloud scheduling system including AI and baseline schedulers
- **Resource_Requirements**: CPU, memory, GPU, and duration specifications from real job data

## Requirements

### Requirement 1

**User Story:** As a system administrator, I want to load real job data from the CSV file, so that the scheduler can process authentic workloads instead of synthetic ones.

#### Acceptance Criteria

1. WHEN the system starts, THE Job_Loader SHALL read job data from the CSV file at `data/job_info_df.csv`
2. WHEN loading jobs, THE CSV_Parser SHALL extract all required fields including job_name, organization, gpu_model, cpu_request, gpu_request, worker_num, submit_time, duration, and job_type
3. WHEN processing CSV data, THE Job_Loader SHALL handle missing or invalid data gracefully without system failure
4. WHEN a user specifies a job count limit, THE Job_Loader SHALL return exactly that number of jobs or all available jobs if fewer exist
5. WHEN jobs are loaded successfully, THE Job_Loader SHALL provide feedback indicating the number of jobs loaded

### Requirement 2

**User Story:** As a scheduler, I want to receive properly formatted job objects with all necessary attributes, so that I can make informed scheduling decisions.

#### Acceptance Criteria

1. WHEN jobs are loaded from CSV, THE Job_Loader SHALL convert each row into a standardized job dictionary format
2. WHEN creating job objects, THE Job_Loader SHALL derive missing fields like memory_request, deadline, budget, and priority from available data
3. WHEN estimating derived fields, THE Job_Loader SHALL use realistic algorithms based on job characteristics and industry patterns
4. WHEN job objects are created, THE Job_Loader SHALL ensure all required fields are present and have valid data types
5. WHEN jobs have GPU requirements, THE Job_Loader SHALL properly map GPU model information to resource requests

### Requirement 3

**User Story:** As a workload classifier, I want to analyze real job characteristics, so that I can provide accurate job categorization for scheduling optimization.

#### Acceptance Criteria

1. WHEN receiving real jobs, THE Job_Classifier SHALL analyze actual resource requirements instead of generating synthetic patterns
2. WHEN classifying job size, THE Job_Classifier SHALL base decisions on actual duration and resource requirements from CSV data
3. WHEN determining job intensity, THE Job_Classifier SHALL use real CPU, memory, and GPU ratios from the job data
4. WHEN assigning urgency levels, THE Job_Classifier SHALL consider actual job_type and organization information
5. WHEN calculating complexity scores, THE Job_Classifier SHALL use authentic resource and duration values

### Requirement 4

**User Story:** As a scheduler system, I want to maintain all existing functionality while processing real jobs, so that performance comparisons remain valid and accurate.

#### Acceptance Criteria

1. WHEN processing real jobs, THE Scheduler_System SHALL maintain compatibility with all existing baseline schedulers (FCFS, Round Robin, Min-Min, Random, Deadline)
2. WHEN executing AI scheduling, THE Scheduler_System SHALL use real job characteristics for cloud selection and resource allocation decisions
3. WHEN comparing schedulers, THE Scheduler_System SHALL process identical sets of real jobs for fair performance evaluation
4. WHEN displaying results, THE Scheduler_System SHALL show metrics based on actual job execution rather than synthetic estimates
5. WHEN monitoring performance, THE Scheduler_System SHALL track real resource utilization and costs based on authentic job requirements

### Requirement 5

**User Story:** As a system user, I want the interface to work seamlessly with real job data, so that I can analyze actual workload performance without changing my workflow.

#### Acceptance Criteria

1. WHEN using the Streamlit interface, THE System SHALL display real job statistics and characteristics instead of synthetic data
2. WHEN loading jobs through the UI, THE System SHALL show actual job counts and types from the CSV file
3. WHEN viewing results, THE System SHALL present authentic scheduling metrics based on real job execution
4. WHEN resetting the system, THE System SHALL properly clear real job data and reload fresh data from CSV
5. WHEN errors occur during CSV processing, THE System SHALL provide clear error messages and fallback options
6. when load real data show me the live processing result of jobs like which jobs are assigned which clouds also show their cpu, memory and job status (pending, runnable, completed). 