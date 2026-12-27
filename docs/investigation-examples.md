# Investigation Examples

Historical examples from controlled lab tests.
These are human-reviewed summaries of model-generated reports.
They do not describe a currently running cluster.

## Example 1: Healthy Workload Baseline

### Evidence
- All 11 application Pods were Running.
- All reported containers were Ready, with zero restarts.
- Each Deployment had one desired, updated and available replica.
- The collected warning Events list was empty.

### Assessment
No workload availability deficit was observed in the snapshot.
No infrastructure recovery action was indicated.

### Limitations
Readiness and replica counts do not prove successful business
transactions. An empty Events list does not prove no failures
occurred outside the retained collection window.

### Recorded model usage
- Input tokens: 3,462
- Output tokens: 857
- Report completed normally.

## Example 2: Payment Image Pull Failure

### Fault
The payment Deployment was deliberately changed to reference
the nonexistent image tag `missing-test`.

### Evidence
- The replacement payment Pod was Pending.
- Its container reported ImagePullBackOff.
- The waiting message indicated the image reference was not found.
- The previous payment Pod remained Running and Ready using v0.1.0.
- The Deployment reported one desired, updated and available replica.

### Assessment
The replacement failed to start, blocking the rollout.
An older available replica preserved the Deployment's minimum
availability. Successful request processing was not independently
verified by this evidence.

### Recommended Recovery
Restore the verified working image tag or publish and deploy a
valid replacement image.

### Operator Verification
The working image was restored manually and Kubernetes reported
successful rollout completion.

### Recorded model usage
- Input tokens: 4,428
- Output tokens: 506
- Report completed normally.

## Human Review Findings

The original model reports used phrases such as “fully operational”
and “processing requests.” Those conclusions exceeded the collected
evidence, which established workload readiness and availability,
not end-to-end application success.

Model recommendations require operator review.
No automated remediation was performed.
