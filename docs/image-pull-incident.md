# Incident Report: Payment Service Image Pull Failure

## Summary
A controlled failure was introduced by updating the payment
Deployment to reference a nonexistent image tag, `missing-test`.
The new Pod could not start, blocking the rollout. The previous
healthy Pod remained available.

## Evidence
- The replacement Pod entered ImagePullBackOff.
- The previous payment Pod remained Running and Ready.
- The Deployment could not complete the update.

## Impact
Deployment of the new version was blocked. An available payment
replica remained throughout the experiment. End-to-end checkout
was not independently verified during the failure.

## Detection
The BoutiqueImagePullFailure Prometheus alert was configured
to detect image-pull failures persisting for two minutes.
Observed alert transition: [Firing].

## Recovery
Restored the previous Deployment revision:

kubectl rollout undo deployment/paymentservice -n boutique

Checked rollout completion:

kubectl rollout status deployment/paymentservice -n boutique

## Verification
- The Deployment recovered successfully.
- Confirm the failed Pod was removed and payment returned to 1/1.
- Record whether the alert returned to Inactive.

## Learning
A failed rollout does not necessarily cause a service outage.
Kubernetes preserved the previous healthy replica while the
replacement failed. Image-pull alerts complement availability
alerts by detecting deployment failures before availability drops.
