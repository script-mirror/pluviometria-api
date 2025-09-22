from app.core.base_service import BaseService
from app.modules.s3.repository import S3Repository
from app.modules.s3.exceptions import S3PathValidationError
import logging
import re


class S3Service(BaseService):
    def __init__(self, repository: S3Repository):
        self.repository = repository
        self.logger = logging.getLogger(__name__)

    def _validate_entity_id(self, entity_id: str) -> None:
        """Valida o ID da entidade"""
        if not entity_id or not isinstance(entity_id, str):
            raise S3PathValidationError("", "entity_id deve ser uma string não vazia")
        if not re.match(r'^[a-zA-Z0-9\-_]+$', entity_id):
            raise S3PathValidationError(entity_id, "entity_id contém caracteres inválidos")

    def _validate_filename(self, filename: str) -> None:
        """Valida o nome do arquivo"""
        if not filename or not isinstance(filename, str):
            raise S3PathValidationError("", "filename deve ser uma string não vazia")
        if len(filename) > 255:
            raise S3PathValidationError(filename, "filename muito longo (máximo 255 caracteres)")
        invalid_chars = '<>:"|?*'
        if any(char in filename for char in invalid_chars):
            raise S3PathValidationError(filename, f"filename contém caracteres inválidos: {invalid_chars}")

    def _validate_s3_key(self, s3_key: str) -> None:
        """Valida a chave S3"""
        if not s3_key or not isinstance(s3_key, str):
            raise S3PathValidationError("", "s3_key deve ser uma string não vazia")
        if len(s3_key) > 1024:
            raise S3PathValidationError(s3_key, "s3_key muito longo (máximo 1024 caracteres)")

    def save_file(self, entity_name: str, entity_id: str, filename: str, file_content) -> str:
        self.logger.info(f"Saving file {entity_name} {entity_id} {filename}")
        
        self._validate_entity_id(entity_id)
        self._validate_filename(filename)
        
        if file_content is None:
            raise S3PathValidationError("", "file_content não pode ser None")
        
        result = self.repository.save_file(entity_name, entity_id, filename, file_content)
        self.logger.debug(f"File saved with path {result}")
        return result

    def get_file(self, s3_key: str) -> bytes:
        self.logger.info(f"Getting file {s3_key}")
        
        self._validate_s3_key(s3_key)
        
        return self.repository.get_file(s3_key)

    def file_exists(self, s3_key: str) -> bool:
        self.logger.info(f"Checking if file exists {s3_key}")
        
        self._validate_s3_key(s3_key)
        
        exists = self.repository.file_exists(s3_key)
        self.logger.debug(f"File exists: {exists}")
        return exists

    def delete_file(self, s3_key: str) -> None:
        self.logger.info(f"Deleting file {s3_key}")
        
        self._validate_s3_key(s3_key)
        
        self.repository.delete_file(s3_key)
        self.logger.debug("File deleted successfully")

    def get_original_filename(self, s3_key: str) -> str:
        """Extrai o nome original do arquivo (sem o ID da entidade) de uma chave S3"""
        self.logger.info(f"Extracting original filename from S3 key: {s3_key}")
        
        self._validate_s3_key(s3_key)
        
        filename = self.repository.get_original_filename(s3_key)
        if not filename:
            raise S3PathValidationError(s3_key, "Não foi possível extrair o nome do arquivo da chave S3")
        
        self.logger.debug(f"Extracted original filename: {filename}")
        return filename

    def get_file_url(self, s3_key: str, expiration: int = 3600) -> str:
        self.logger.info(f"Generating presigned URL for file {s3_key} {expiration}")
        
        self._validate_s3_key(s3_key)
        if not isinstance(expiration, int) or expiration <= 0:
            raise S3PathValidationError("", "expiration deve ser um inteiro positivo")
        
        url = self.repository.get_file_url(s3_key, expiration)
        self.logger.debug("URL generated successfully")
        return url


