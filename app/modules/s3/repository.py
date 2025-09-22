import boto3
from botocore.exceptions import ClientError
import logging
from typing import Optional, BinaryIO, Union
from app.core.config import settings
from app.modules.s3.path_builder import S3PathBuilder
from app.modules.s3.exceptions import (
    S3FileNotFoundError, 
    S3UploadError, 
    S3DownloadError, 
    S3DeleteError,
    S3PathValidationError
)

class S3Repository:
    def __init__(self, path_builder: S3PathBuilder):
        """
        Inicializa a conexão com o S3
        
        Args:
            path_builder: Instância de S3PathBuilder para construção de caminhos
        """
        self.path_builder = path_builder
        self.bucket_name = path_builder.bucket_name
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
            region_name=settings.aws_region
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"S3Repository initialized with bucket: {self.bucket_name}")
    
    def save_file(self, entity_name: str, entity_id: str, filename: str, file_content: Union[bytes, BinaryIO]) -> str:
        """
        Salva um arquivo no S3
        
        Args:
            entity_id: ID da entidade (para construir o caminho)
            filename: Nome do arquivo
            file_content: Conteúdo do arquivo em bytes ou file-like object
            
        Returns:
            O caminho completo do arquivo no S3
        """
        s3_key = self.path_builder.build_file_path(entity_name, entity_id, filename)
        self.logger.info(f"Saving file to S3, key: {s3_key}")
        
        try:
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=s3_key,
                Body=file_content
            )
            self.logger.info(f"File saved successfully: {s3_key}")
            return s3_key
        except ClientError as e:
            self.logger.error(f"Error saving file to S3: {str(e)}")
            raise S3UploadError(s3_key, str(e))
    
    def get_file(self, s3_key: str) -> bytes:
        """
        Recupera um arquivo do S3
        
        Args:
            s3_key: Caminho completo do arquivo no S3
            
        Returns:
            Conteúdo do arquivo em bytes
            
        Raises:
            FileNotFoundError: Se o arquivo não existir
        """
        self.logger.info(f"Getting file from S3, key: {s3_key}")
        
        try:
            response = self.s3_client.get_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            content = response['Body'].read()
            self.logger.info(f"File retrieved successfully: {s3_key}, size: {len(content)} bytes")
            return content
        except ClientError as e:
            if e.response['Error']['Code'] == 'NoSuchKey':
                self.logger.warning(f"File not found: {s3_key}")
                raise S3FileNotFoundError(s3_key)
            self.logger.error(f"Error retrieving file from S3: {str(e)}")
            raise S3DownloadError(s3_key, str(e))
    
    def file_exists(self, s3_key: str) -> bool:
        """
        Verifica se um arquivo existe no S3
        
        Args:
            s3_key: Caminho completo do arquivo no S3
            
        Returns:
            True se o arquivo existir, False caso contrário
        """
        self.logger.info(f"Checking if file exists in S3, key: {s3_key}")
        
        try:
            self.s3_client.head_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            self.logger.info(f"File exists: {s3_key}")
            return True
        except ClientError as e:
            if e.response['Error']['Code'] == '404':
                self.logger.info(f"File does not exist: {s3_key}")
                return False
            self.logger.error(f"Error checking file existence: {str(e)}")
            raise
    
    def delete_file(self, s3_key: str) -> None:
        """
        Remove um arquivo do S3
        
        Args:
            s3_key: Caminho completo do arquivo no S3
            
        Raises:
            FileNotFoundError: Se o arquivo não existir
        """
        self.logger.info(f"Deleting file from S3, key: {s3_key}")
        
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            self.logger.info(f"File deleted successfully: {s3_key}")
        except ClientError as e:
            self.logger.error(f"Error deleting file from S3: {str(e)}")
            raise S3DeleteError(s3_key, str(e))
    
    def get_original_filename(self, s3_key: str) -> Optional[str]:
        """
        Extrai o nome original do arquivo (sem o ID da entidade) de uma chave S3
        
        Args:
            s3_key: Caminho completo do arquivo no S3
            
        Returns:
            Nome original do arquivo sem o ID da entidade
        """
        return self.path_builder.extract_filename_from_path(s3_key)
    
    def get_file_url(self, s3_key: str, expiration: int = 3600) -> str:
        """
        Gera uma URL pré-assinada para o arquivo
        
        Args:
            s3_key: Caminho completo do arquivo no S3
            expiration: Tempo de expiração da URL em segundos (padrão: 1 hora)
            
        Returns:
            URL pré-assinada para o arquivo
            
        Raises:
            FileNotFoundError: Se o arquivo não existir
        """
        self.logger.info(f"Generating presigned URL for file, key: {s3_key}, expiration: {expiration}s")
        
        if not self.file_exists(s3_key):
            self.logger.warning(f"Cannot generate URL, file does not exist: {s3_key}")
            raise S3FileNotFoundError(s3_key)
        
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': s3_key
                },
                ExpiresIn=expiration
            )
            self.logger.info(f"Presigned URL generated successfully for: {s3_key}")
            return url
        except ClientError as e:
            self.logger.error(f"Error generating URL for file: {str(e)}")
            raise

