## AWS S3 Terraform State Bucket – Security Best Practices

1. **Block Public Access: ON**
   - Enable all S3 Block Public Access settings.
   - Ensure the bucket is never publicly accessible or internet-exposed.

2. **Bucket Policy**
   - Allow access only to authorized CI/CD and engineer IAM roles.
   - Deny non-HTTPS requests using the `aws:SecureTransport` condition.

3. **IAM Policy – Least Privilege**
   - Grant only the minimum required permissions.
   - Restrict access to the specific Terraform state bucket and required state objects.
   - Avoid unnecessary permissions.

4. **Encryption at Rest**
   - Enable encryption for all Terraform state files.
   - Prefer AWS KMS encryption (SSE-KMS) when centralized key management and access controls are required.

5. **Versioning: ON**
   - Enable S3 bucket versioning.
   - Recover previous versions in case of accidental overwrites or deletions.

6. **MFA Delete**
   - Enable MFA Delete to provide additional protection against permanent version deletion.
   - Requires MFA authentication for protected version deletion operations.

7. **Cross-Region Replication (Optional)**
   - Configure Cross-Region Replication (CRR) for disaster recovery.
   - Maintain a replicated copy of the Terraform state in another AWS region.

### Expected Outcome

- Protect Terraform state files from unauthorized access.
- Prevent accidental public exposure.
- Maintain state recovery capabilities.
- Enforce encryption and least-privilege access.
- Improve disaster recovery and production infrastructure security.