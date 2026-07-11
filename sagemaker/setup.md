aws ec2 describe-vpcs   --filters "Name=isDefault,Values=true"   --query "Vpcs[0].VpcId"   --output text   --region us-east-1




aws ec2 describe-subnets \
   --filters "Name=vpc-id,Values=<DEFAULT_VPC_ID>" \
   --query "Subnets[].SubnetId" \
   --output text \
   --region aws ec2 describe-subnets \
   --filters "Name=vpc-id,Values=<DEFAULT_VPC_ID>" \
   --query "Subnets[].SubnetId" \
   --output text \
   --region us-east-1




aws iam create-role \
  --role-name SageMakerDomainExecutionRole \
  --assume-role-policy-document file://trust.json



aws iam get-role --role-name SageMakerDomainExecutionRole --query "Role.Arn" --output text



aws sagemaker create-domain \
  --domain-name mlops-demo-domain \
  --auth-mode IAM \
  --vpc-id vpc-120e1470 \
  --subnet-ids subnet-4ca19d38 subnet-9bee6897 \
  --app-network-access-type VpcOnly \
  --default-user-settings "{
      \"ExecutionRole\": \"arn:aws:iam::781974994627:role/SageMakerDomainExecutionRole\"
   }" \
  --region us-east-1



aws sagemaker create-user-profile \
  --domain-id d-sfgtfhm27ubc \
  --user-profile-name hplearn-profile \
  --tags Key=studiouserid,Value=hplearn \
  --region us-east-1


aws iam tag-user \
  --user-name hplearn \
  --tags Key=studiouserid,Value=hplearn

aws sagemaker create-user-profile \
  --domain-id d-sfgtfhm27ubc \
  --user-profile-name alice-profile \
  --tags Key=studiouserid,Value=alice123 \
  --region us-east-1


ermission issue detected. You may not be able to open any applications.
To ensure full functionality, please coordinate with your administrator to update the permissions of your execution role to include: sagemaker:listSpaces, sagemaker:listApps, sagemaker:describeApp Read more
aws iam create-policy \
  --policy-name SageMaker-Studio-ABAC \
  --policy-document file://sagemaker-abac.json



aws iam detach-user-policy --user-name hplearn --policy-arn arn:aws:iam::781974994627:policy/SageMaker-Studio-ABAC

aws iam delete-policy --policy-arn --policy-arn arn:aws:iam::781974994627:policy/SageMaker-Studio-ABAC


aws iam attach-user-policy \
  --user-name hplearn \
  --policy-arn arn:aws:iam::781974994627:policy/SageMaker-Studio-ABAC