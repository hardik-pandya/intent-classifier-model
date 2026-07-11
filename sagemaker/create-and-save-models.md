## Create Bucket to store model
aws s3 mb s3://my-sagemaker-demo-bucket-hp

## Create Role
aws iam create-role \
  --role-name SageMakerDemoExecutionRole \
  --assume-role-policy-document file://trust.json

## Attach Role Policy to allow Sage Maker Full Access
aws iam attach-role-policy \
  --role-name SageMakerDemoExecutionRole \
  --policy-arn arn:aws:iam::aws:policy/AmazonSageMakerFullAccess

## Attach Role Policy to allow Sage Maker to have Full Access to s3
aws iam attach-role-policy \
  --role-name SageMakerDemoExecutionRole \
  --policy-arn arn:aws:iam::aws:policy/AmazonS3FullAccess

## Find Default VPC + Default Subnets

aws ec2 describe-vpcs --filters Name=isDefault,Values=true \
  --query "Vpcs[0].VpcId" --output text


aws ec2 describe-subnets --filters Name=vpc-id,Values=vpc-120e1470 \
  --query "Subnets[*].SubnetId" --output text


aws sagemaker create-domain \
  --domain-name demo-domain \
  --auth-mode IAM \
  --default-user-settings "ExecutionRole=arn:aws:iam::781974994627:role/SageMakerDemoExecutionRole" \
  --vpc-id <VPC_ID> \
  --subnet-ids <SUBNET_ID_1> <SUBNET_ID_2>


 aws sagemaker create-user-profile \
  --domain-id d-p3urul89fptc \
  --user-profile-name demo-user