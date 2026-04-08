import sagemaker
from sagemaker.tensorflow import TensorFlowModel
import os

def deploy_model(model_path, role_arn, region='us-east-1'):
    """
    Deploy the model to SageMaker
    
    Args:
        model_path: Path to the saved model file
        role_arn: AWS IAM role ARN with SageMaker permissions
        region: AWS region to deploy to
    """
    # Initialize SageMaker session
    sagemaker_session = sagemaker.Session()
    
    # Create model
    model = TensorFlowModel(
        model_data=f's3://{sagemaker_session.default_bucket()}/model/model.tar.gz',
        role=role_arn,
        framework_version='2.15.0',
        entry_point='inference.py',
        source_dir='.',
        env={
            'SAGEMAKER_TFS_DEFAULT_MODEL_NAME': 'model',
            'SAGEMAKER_TFS_NGINX_LOG_LEVEL': 'info',
            'SAGEMAKER_BATCH': 'true',
            'SAGEMAKER_MAX_PAYLOAD_IN_MB': '6',
            'SAGEMAKER_TFS_ENABLE_BATCHING': 'true',
            'SAGEMAKER_TFS_MAX_BATCH_SIZE': '8',
            'SAGEMAKER_TFS_BATCH_TIMEOUT_MICROS': '500000'
        }
    )
    
    # Deploy the model
    predictor = model.deploy(
        initial_instance_count=1,
        instance_type='ml.g4dn.xlarge',  # GPU instance for better performance
        endpoint_name='violence-detection-endpoint'
    )
    
    return predictor

if __name__ == '__main__':
    # Replace these with your actual values
    MODEL_PATH = 'violence_detection_model.h5'
    ROLE_ARN = 'your-role-arn'  # Get this from AWS IAM
    
    predictor = deploy_model(MODEL_PATH, ROLE_ARN)
    print(f"Model deployed successfully! Endpoint name: {predictor.endpoint_name}") 